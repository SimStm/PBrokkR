"""Local web app: `pbrgen serve [--port 8765] [--open]`.

Python standard library only (http.server), bound to 127.0.0.1. The browser UI lives in web/; every map it shows
comes from the same pipeline.run_array the CLI uses, and an export goes through the same write_outputs, so an
export and `pbrgen generate` with the same parameters write the same bytes.

API (JSON unless noted)
  GET  /api/params                  schema per parameter: default, doc, help_pt/en, tip_pt/en, affects, choices,
                                    type, group, range (params.describe)
  GET  /api/profiles                export profiles: labels, summaries (pt/en), fixed normal convention, files
  GET  /api/presets                 {"presets": [names]}
  GET  /api/presets/<name>          the preset's parameters
  POST /api/presets/<name>[?overwrite=1]   body: parameters; refuses to overwrite without the flag
  POST /api/upload                  body: raw image bytes, header X-Filename; -> {id, name, path, width, height,
                                    channels, guess_kind}
  GET  /api/uploads/<id>            the same info for an earlier upload of this server session
  POST /api/run                     {upload_id (not for input_kind procedural), params, preview_size} -> {maps: {name: data URL}, timings, seam,
                                    warnings, files (names the export would write), profile_files (with
                                    "profile_files": true: {file: data URL} of the active profile), ...}
  POST /api/export                  {upload_id, params} -> full resolution into out/app/exports/<prefix>/ -> paths,
                                    warnings
"""
import base64
import hashlib
import io as std_io
import json
import os
import re
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np
from PIL import Image

from . import filters, io, pipeline, procedural, profiles
from .params import Params, describe, strip_meta

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB_DIR = os.path.join(PROJECT_ROOT, "web")
MAX_UPLOAD_BYTES = 256 * 1024 * 1024
_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
_STATIC_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                 ".css": "text/css; charset=utf-8", ".png": "image/png", ".svg": "image/svg+xml",
                 ".json": "application/json", ".ico": "image/x-icon", ".txt": "text/plain; charset=utf-8"}


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class AppState:
    """Uploads and per-upload stage caches. One user, local: a lock serialises the runs."""

    def __init__(self, out_root, presets_dir):
        self.out_root = out_root
        self.presets_dir = presets_dir
        self.session_dir = os.path.join(out_root, "session")
        self.exports_dir = os.path.join(out_root, "exports")
        self.uploads = {}  # id -> {"path", "name", "image", "preview_cache", "export_cache"}
        self.lock = threading.Lock()
        self.run_count = 0  # preview runs served (diagnostics, UI smoke test)
        # Procedural runs have no upload: one shared entry holds their stage caches.
        self.procedural = {"path": None, "name": None, "stem": "proc", "image": None, "preview_cache": {},
                           "export_cache": {}}

    def add_upload(self, data, filename):
        if not data:
            raise ApiError(HTTPStatus.BAD_REQUEST, "empty upload")
        digest = hashlib.sha1(data).hexdigest()[:16]
        name = os.path.basename(filename or "input.png")
        stem, ext = os.path.splitext(name)
        ext = ext.lower() if ext.lower() in (".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".bmp", ".webp") \
            else ".png"
        safe_stem = re.sub(r"[^A-Za-z0-9_-]", "_", stem)[:48] or "input"
        os.makedirs(self.session_dir, exist_ok=True)
        path = os.path.join(self.session_dir, f"{safe_stem}_{digest[:8]}{ext}")
        with open(path, "wb") as fh:
            fh.write(data)
        try:
            image = io.load_image(path)
        except Exception as exc:  # noqa: BLE001 - any decoder failure is the client's problem
            os.remove(path)
            raise ApiError(HTTPStatus.BAD_REQUEST, f"not a readable image: {exc}") from None
        with self.lock:
            self.uploads[digest] = {"path": path, "name": name, "stem": safe_stem, "image": image,
                                    "preview_cache": {}, "export_cache": {}}
        return self.upload_info(digest)

    def upload_info(self, upload_id):
        entry = self.upload(upload_id)
        image = entry["image"]
        h, w = image.shape[:2]
        return {"id": upload_id, "name": entry["name"], "stem": entry["stem"], "path": os.path.abspath(entry["path"]),
                "width": w, "height": h, "channels": 1 if image.ndim == 2 else image.shape[-1],
                "guess_kind": guess_kind(image)}

    def upload(self, upload_id):
        entry = self.uploads.get(upload_id)
        if entry is None:
            raise ApiError(HTTPStatus.NOT_FOUND, f"unknown upload '{upload_id}' (upload the image again)")
        return entry


def guess_kind(image):
    """Best guess of the input kind, preselected in the UI until the user picks one: grey -> height, a mostly
    blue-violet image around (0.5, 0.5, 1) -> normal, anything else -> photo."""
    if image.ndim == 2:
        return "height"
    rgb = image[::4, ::4, :3].astype(np.float32)
    if float(np.abs(rgb - rgb.mean(axis=-1, keepdims=True)).mean()) < 0.01:
        return "height"
    mean = rgb.reshape(-1, 3).mean(axis=0)
    if mean[2] > 0.75 and abs(mean[0] - 0.5) < 0.12 and abs(mean[1] - 0.5) < 0.12:
        return "normal"
    return "photo"


def _params_from(body, default_prefix=None):
    data = dict(body.get("params") or {})
    if default_prefix and data.get("output_prefix", Params.output_prefix) == Params.output_prefix:
        data["output_prefix"] = default_prefix
    try:
        return Params.from_dict(data)
    except (KeyError, ValueError, TypeError) as exc:
        raise ApiError(HTTPStatus.BAD_REQUEST, f"invalid parameters: {exc.args[0] if exc.args else exc}") from None


def _png_data_url(array):
    data = np.clip(np.asarray(array, dtype=np.float32), 0.0, 1.0)
    if data.ndim == 3 and data.shape[-1] == 4:
        mode = "RGBA"
    elif data.ndim == 3:
        mode, data = "RGB", data[..., :3]
    else:
        mode = "L"
    buffer = std_io.BytesIO()
    Image.fromarray((data * 255.0 + 0.5).astype(np.uint8), mode).save(buffer, "PNG", compress_level=1)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def _seam(array):
    channel = array if array.ndim == 2 else array[..., 0]
    return round(filters.seam_ratio(channel), 3) if channel.std() > 1e-6 else None


def _entry_and_params(state, body):
    """The upload entry and the parameters of a run. A procedural run needs no upload (upload_id may be missing)."""
    data = dict(body.get("params") or {})
    if data.get("input_kind") == "procedural":
        probe = _params_from({"params": data})
        return state.procedural, _params_from(body, procedural.stem(probe))
    entry = state.upload(body.get("upload_id"))
    return entry, _params_from(body, entry["stem"])


def run_preview(state, body):
    entry, params = _entry_and_params(state, body)
    preview_size = int(body.get("preview_size") or 512)
    image = entry["image"]
    full_size = params.resize or (min(image.shape[:2]) if image is not None else procedural.DEFAULT_SIZE)
    preview = Params.from_dict(dict(params.to_dict(), resize=min(preview_size, full_size)))
    timings, extras = {}, {}
    start = time.perf_counter()
    with state.lock:
        maps = pipeline.run_array(preview, image, timings, extras, cache=entry["preview_cache"])
        state.run_count += 1
    seconds = time.perf_counter() - start
    encode_start = time.perf_counter()
    # The packed map is previewed as RGB: its alpha (smoothness by default) would hide the colours on screen.
    encoded = {name: _png_data_url(array[..., :3] if name in ("packed", "slope_height") else array)
               for name, array in maps.items()}
    if params.input_kind == "photo" and extras["seamless_source"].ndim == 3 and "albedo" not in encoded:
        encoded["albedo"] = _png_data_url(extras["seamless_source"])  # for the viewport, even if not exported
    profile_files = None
    if body.get("profile_files"):
        # The active profile's files as they will be written (packed, flipped green), at preview size, RGB on screen.
        profile_files = {row["file"]: _png_data_url(array[..., :3] if array.ndim == 3 and array.shape[-1] == 4
                                                    else array)
                         for row, array in profiles.outputs(maps, preview)}
    return {
        "maps": encoded,
        "profile_files": profile_files,
        "size": int(maps["height"].shape[1]),
        "full_size": int(full_size),
        "timings": {k: round(v, 4) for k, v in timings.items()},
        "total_s": round(seconds, 4),
        "encode_s": round(time.perf_counter() - encode_start, 4),
        "cached_stages": extras["cached_stages"],
        "warnings": extras["warnings"],
        "files": pipeline.planned_files(maps, params),
        "seam": {name: _seam(array) for name, array in maps.items()},
        "params": params.to_dict(),
    }


def run_export(state, body):
    entry, params = _entry_and_params(state, body)
    if not _NAME_PATTERN.match(params.output_prefix):
        raise ApiError(HTTPStatus.BAD_REQUEST, "output_prefix may only use letters, digits, '_', '-' and '.'")
    out_dir = os.path.join(state.exports_dir, params.output_prefix)
    timings, warnings = {}, []
    start = time.perf_counter()
    with state.lock:
        maps = pipeline.run_array(params, entry["image"], timings, cache=entry["export_cache"], warnings=warnings)
        written = pipeline.export(maps, out_dir, params)
    return {"warnings": warnings, "out_dir": os.path.abspath(out_dir), "files": {k: os.path.abspath(v) for k, v in written.items()},
            "size": int(maps["height"].shape[1]), "total_s": round(time.perf_counter() - start, 3),
            "source_path": entry["path"]}


def list_presets(state):
    if not os.path.isdir(state.presets_dir):
        return {"presets": []}
    return {"presets": sorted(n[:-5] for n in os.listdir(state.presets_dir) if n.endswith(".json"))}


def _preset_path(state, name):
    if not _NAME_PATTERN.match(name) or name.startswith("."):
        raise ApiError(HTTPStatus.BAD_REQUEST, f"bad preset name '{name}'")
    return os.path.join(state.presets_dir, name + ".json")


def get_preset(state, name):
    path = _preset_path(state, name)
    if not os.path.isfile(path):
        raise ApiError(HTTPStatus.NOT_FOUND, f"no preset '{name}'")
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return {"name": name, "params": strip_meta(data)}


def save_preset(state, name, body, overwrite):
    path = _preset_path(state, name)
    if os.path.exists(path) and not overwrite:
        raise ApiError(HTTPStatus.CONFLICT, f"preset '{name}' exists (save with overwrite)")
    params = _params_from(body)
    data = params.to_dict()
    if data["output_prefix"] == Params.output_prefix:
        data.pop("output_prefix")  # same rule as the CLI: a preset does not name outputs unless told to
    os.makedirs(state.presets_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    return {"name": name, "path": os.path.abspath(path)}


class Handler(BaseHTTPRequestHandler):
    server_version = "pbrgen"
    state = None  # set by make_server

    def log_request(self, code="-", size="-"):  # quieter than the default: only errors
        if str(getattr(code, "value", code)).startswith(("4", "5")):
            super().log_request(code, size)

    def _send(self, status, payload, content_type="application/json"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_UPLOAD_BYTES:
            raise ApiError(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "upload too large")
        return self.rfile.read(length) if length else b""

    def _json_body(self):
        raw = self._read_body()
        try:
            return json.loads(raw or b"{}")
        except json.JSONDecodeError as exc:
            raise ApiError(HTTPStatus.BAD_REQUEST, f"bad JSON: {exc}") from None

    def _dispatch(self, method):
        url = urlparse(self.path)
        path = url.path
        state = self.state
        try:
            if method == "GET" and path == "/api/params":
                return self._send(200, describe())
            if method == "GET" and path == "/api/profiles":
                return self._send(200, profiles.describe())
            if method == "GET" and path == "/api/presets":
                return self._send(200, list_presets(state))
            if path.startswith("/api/presets/"):
                name = path[len("/api/presets/"):]
                if method == "GET":
                    return self._send(200, get_preset(state, name))
                overwrite = parse_qs(url.query).get("overwrite", ["0"])[0] in ("1", "true")
                return self._send(200, save_preset(state, name, self._json_body(), overwrite))
            if method == "GET" and path.startswith("/api/uploads/"):
                return self._send(200, state.upload_info(path[len("/api/uploads/"):]))
            if method == "POST" and path == "/api/upload":
                return self._send(200, state.add_upload(self._read_body(), self.headers.get("X-Filename")))
            if method == "POST" and path == "/api/run":
                return self._send(200, run_preview(state, self._json_body()))
            if method == "POST" and path == "/api/export":
                return self._send(200, run_export(state, self._json_body()))
            if method == "GET":
                return self._static(path)
            raise ApiError(HTTPStatus.NOT_FOUND, f"no route {method} {path}")
        except ApiError as exc:
            return self._send(exc.status, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001 - report, keep serving
            return self._send(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"{type(exc).__name__}: {exc}"})

    def _static(self, path):
        relative = "index.html" if path in ("", "/") else path.lstrip("/")
        full = os.path.realpath(os.path.join(WEB_DIR, relative))
        if not full.startswith(os.path.realpath(WEB_DIR) + os.sep) or not os.path.isfile(full):
            raise ApiError(HTTPStatus.NOT_FOUND, f"not found: {path}")
        with open(full, "rb") as fh:
            data = fh.read()
        self._send(200, data, _STATIC_TYPES.get(os.path.splitext(full)[1].lower(), "application/octet-stream"))

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")


def make_server(port=8765, out_root=None, presets_dir=None):
    """Builds (does not start) the server. port 0 picks a free port: see server.server_address."""
    state = AppState(out_root or os.path.join(PROJECT_ROOT, "out", "app"),
                     presets_dir or os.path.join(PROJECT_ROOT, "presets"))
    handler = type("BoundHandler", (Handler,), {"state": state})
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    server.daemon_threads = True
    server.state = state
    return server


def serve(port=8765, open_browser=False):
    server = make_server(port)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"pbrgen web app on {url}  (Ctrl+C to stop; outputs in {server.state.out_root})")
    if open_browser:
        threading.Timer(0.5, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0
