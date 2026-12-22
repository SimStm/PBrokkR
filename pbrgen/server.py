"""Local web app (PBrokkR): `pbrgen serve [--port 8765] [--open | --app] [--library DIR]`.

Python standard library only (http.server), bound to 127.0.0.1. The browser UI lives in web/; every map it shows
comes from the same pipeline.run_array the CLI uses, and an export goes through the same write_outputs, so an
export and `pbrgen generate` with the same parameters write the same bytes.

API (JSON unless noted)
  GET  /api/params                  schema per parameter: default, doc, help_pt/en, tip_pt/en, affects, choices,
                                    type, group, range (params.describe)
  GET  /api/profiles                export profiles: labels, summaries (pt/en), fixed normal convention, files
  GET  /api/presets                 {"presets": [names]}: the bundled presets (read-only "Examples")
  GET  /api/presets/<name>          the preset's parameters
  GET  /api/settings                the library folder, its default, the settings file, the version
  POST /api/settings                {library: full path or "" for the default} -> the same answer
  GET  /api/draft[?doc=1]           the automatic draft of unsaved work: {exists, saved, name, project[, document]}
  POST /api/draft                   {document, name, project} keeps it; {clear: true} removes it
  GET  /api/apps[?probe=1]          the other SIMSDEV Forge apps found on this computer (pbrgen/interop.py)
  POST /api/apps                    {link: folder or program} | {unlink: slug} -> the same answer
  GET  /api/browse?dir=&ext=        one folder of this computer for the app's own file dialogs
  POST /api/reveal                  {path}: opens the folder in the system's file manager
  GET  /api/library                 saved materials by category, category suggestions, the examples
  POST /api/materials/save          {path | category + name, params, upload_id, overwrite} -> the file, a thumbnail
  POST /api/materials/open          {path | example} -> {params, upload (the material's own input image)}
  GET  /api/thumb?path=|example=    PNG thumbnail of a library material or an example (rendered when stale)
  POST /api/open-image              {path}: an image anywhere on this computer -> the same answer as /api/upload
  GET  /api/layouts                 saved window layouts;  POST /api/layouts {name, layout}
  POST /api/layouts/delete {name};  POST /api/layouts/rename {name, to}
  POST /api/layouts/export {path, layout};  POST /api/layouts/import {path} -> {data}   (files anywhere)
  POST /api/upload                  body: raw image bytes, header X-Filename; -> {id, name, path, width, height,
                                    channels, guess_kind}
  GET  /api/uploads/<id>            the same info for an earlier upload of this server session
  POST /api/run                     {upload_id (not for input_kind procedural), params, preview_size} -> {maps: {name: data URL}, timings, seam,
                                    warnings, files (names the export would write), profile_files (with
                                    "profile_files": true: {file: data URL} of the active profile), ...}
  POST /api/export                  {upload_id, params, out_dir (optional full path)} -> full resolution into
                                    out_dir, default <library>/exports/<prefix>/ -> paths, warnings
  POST /api/export/status           {upload_id, params, out_dir} -> {fresh}: true when that folder already holds
                                    exactly this export (the UI then disables its Export button)
  POST /api/feedback                {key, type, rating, email, name, comment, liked, disliked, locale} -> relayed to
                                    the author's feedback API (pbrgen/feedback.py) -> {status, id}
  POST /api/heartbeat, /api/bye     the page says it is open / closing; with exit_when_closed (the desktop
                                    program) the server stops when its window is gone

User files live in the library folder (pbrgen/library.py), outside the app folder. Absolute paths are allowed
because the server is local and single-user; it answers only local Host and Origin headers.
"""
import base64
import hashlib
import io as std_io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import numpy as np
from PIL import Image

from . import __version__, feedback, filters, interop, io, pipeline, procedural, profiles, thumbnail
from .library import APP_NAME, IMAGE_EXTENSIONS, Library, LibraryError, inside, is_abs, posix
from .params import Params, describe, strip_meta

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB_DIR = os.path.join(PROJECT_ROOT, "web")
MAX_UPLOAD_BYTES = 256 * 1024 * 1024
_NAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
LOCAL_HOSTS = ("127.0.0.1", "localhost", "::1", "[::1]")
_STATIC_TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
                 ".css": "text/css; charset=utf-8", ".png": "image/png", ".svg": "image/svg+xml",
                 ".json": "application/json", ".ico": "image/x-icon", ".txt": "text/plain; charset=utf-8"}


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


class Presence:
    """When the page last said it was open (POST /api/heartbeat) and whether it said it was closing (/api/bye)."""

    def __init__(self):
        self.started = time.monotonic()
        self.last_beat = None
        self.bye_at = None

    def beat(self):
        self.last_beat, self.bye_at = time.monotonic(), None

    def bye(self):
        self.bye_at = time.monotonic()

    def gone(self, now=None, idle_s=150.0, bye_grace_s=10.0, first_s=180.0):
        """True when no page is left: a goodbye not followed by a heartbeat within bye_grace_s (a reload sends a
        heartbeat at once), no heartbeat for idle_s (background windows throttle timers to about one a minute), or no
        page at all first_s after the start."""
        now = time.monotonic() if now is None else now
        if self.bye_at is not None and now - self.bye_at > bye_grace_s:
            return True
        if self.last_beat is None:
            return now - self.started > first_s
        return now - self.last_beat > idle_s


class AppState:
    """Uploads and per-upload stage caches. One user, local: a lock serialises the runs."""

    def __init__(self, out_root, presets_dir, library=None, config_dir=None):
        self.presets_dir = presets_dir
        # An explicit out_root (tests, scripts) keeps everything under it; else the user's library is used.
        self.library = Library(library or (os.path.join(out_root, "library") if out_root else None),
                               config_dir or (os.path.join(out_root, "config") if out_root else None))
        self.uploads = {}  # id -> {"path", "name", "image", "preview_cache", "export_cache", "thumb_cache"}
        self.lock = threading.Lock()
        self.run_count = 0  # preview runs served (diagnostics, UI smoke test)
        self.export_count = 0  # full-resolution exports written
        self.presence = Presence()
        # Procedural runs have no upload: one shared entry holds their stage caches.
        self.procedural = {"path": None, "name": None, "stem": "proc", "image": None, "preview_cache": {},
                           "export_cache": {}, "thumb_cache": {}}

    @property
    def out_root(self):
        return self.library.root

    @property
    def session_dir(self):
        return self.library.path(".cache", "session")

    @property
    def exports_dir(self):
        return self.library.path("exports")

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
                                    "preview_cache": {}, "export_cache": {}, "thumb_cache": {}}
        return self.upload_info(digest)

    def add_upload_from_path(self, path, name=None):
        """An image anywhere on this computer (the app's file dialog, or a material's own source image)."""
        if not is_abs(path) or not path.lower().endswith(IMAGE_EXTENSIONS):
            raise ApiError(HTTPStatus.BAD_REQUEST, "path must be the full path of an image file")
        try:
            if os.path.getsize(path) > MAX_UPLOAD_BYTES:
                raise ApiError(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "image too large")
            with open(path, "rb") as fh:
                data = fh.read()
        except OSError as exc:
            raise ApiError(HTTPStatus.NOT_FOUND, f"cannot read {path}: {exc.strerror or exc}") from None
        return self.add_upload(data, name or os.path.basename(path))

    def upload_info(self, upload_id):
        entry = self.upload(upload_id)
        image = entry["image"]
        h, w = image.shape[:2]
        return {"id": upload_id, "name": entry["name"], "stem": entry["stem"], "path": os.path.abspath(entry["path"]),
                "width": w, "height": h, "channels": 1 if image.ndim == 2 else image.shape[-1],
                "guess_kind": guess_kind(image)}

    def _restore_upload(self, upload_id):
        """An image of an earlier run of the server: its file is still in the session folder, named after the content
        (the id is the start of the content's SHA-1). True when it is back."""
        if not re.fullmatch(r"[0-9a-f]{16}", str(upload_id or "")) or not os.path.isdir(self.session_dir):
            return False
        for name in os.listdir(self.session_dir):
            stem, ext = os.path.splitext(name)
            if not stem.endswith("_" + upload_id[:8]):
                continue
            try:
                with open(os.path.join(self.session_dir, name), "rb") as fh:
                    data = fh.read()
            except OSError:
                continue
            if hashlib.sha1(data).hexdigest()[:16] == upload_id:
                self.add_upload(data, stem[:-9] + ext)
                return True
        return False

    def upload(self, upload_id):
        entry = self.uploads.get(upload_id)
        if entry is None and self._restore_upload(upload_id):
            entry = self.uploads[upload_id]
        if entry is None:
            raise ApiError(HTTPStatus.NOT_FOUND, f"unknown upload '{upload_id}' (upload the image again)")
        return entry


def apps_listing(state, probe=False):
    """The other Forge apps and how each was found; probe also asks each one its version. A folder the user chose that
    is wrong is listed with its problem, not hidden."""
    linked = state.library.linked_apps
    apps = []
    for slug in dict.fromkeys([*interop.KNOWN_APPS, *linked]):
        if slug == interop.APP_SLUG:
            continue
        app, by, error = interop.locate(slug, linked.get(slug))
        if app is None:
            if error:
                apps.append({"slug": slug, "name": interop.name_for(slug), "kind": "unknown", "root": linked.get(slug, ""),
                             "found_by": by, "version": None, "contract": None, "features": [], "problem": error})
            continue
        if probe:
            try:
                interop.probe(app)
            except interop.InteropError as exc:
                app.problem = str(exc)
        apps.append(app.public())
    return {"registry": interop.registry_dir().as_posix(), "linked": linked, "apps": apps}


def set_apps(state, body):
    if body.get("unlink"):
        state.library.link_app(str(body["unlink"]).strip().lower(), "")
        return apps_listing(state)
    path = str(body.get("link") or "").strip()
    if not path:
        raise ApiError(HTTPStatus.BAD_REQUEST, "give the app's folder (link) or its id (unlink)")
    try:
        app = interop.probe(interop.recognise(path))
    except interop.InteropError as exc:
        raise ApiError(exc.status, str(exc)) from None
    if app.problem:
        raise ApiError(HTTPStatus.CONFLICT, app.problem)
    if app.slug == interop.APP_SLUG:
        raise ApiError(HTTPStatus.BAD_REQUEST, f"{path} is {APP_NAME} itself")
    state.library.link_app(app.slug, path)
    return dict(apps_listing(state), added=app.public())


def set_draft(state, body):
    if body.get("clear"):
        return state.library.clear_draft()
    return state.library.save_draft(body.get("document"), body.get("name"), body.get("project"))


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


def _export_target(state, body, params):
    """The export folder: body["out_dir"] (a full path chosen in the file dialog) or <library>/exports/<prefix>."""
    if not _NAME_PATTERN.match(params.output_prefix):
        raise ApiError(HTTPStatus.BAD_REQUEST, "output_prefix may only use letters, digits, '_', '-' and '.'")
    out_dir = body.get("out_dir")
    if out_dir:
        if not is_abs(out_dir):
            raise ApiError(HTTPStatus.BAD_REQUEST, "out_dir must be a full path")
        return os.path.abspath(out_dir)
    return os.path.join(state.exports_dir, params.output_prefix)


def _export_key(body, params):
    """What an export depends on: the program version, the input image (uploads are named by content) and every
    parameter. Two exports with the same key write the same bytes."""
    source = "procedural" if params.input_kind == "procedural" else str(body.get("upload_id"))
    text = json.dumps({"version": __version__, "input": source, "params": params.to_dict()}, sort_keys=True)
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def _export_record(state, out_dir):
    name = hashlib.sha1(os.path.normcase(os.path.abspath(out_dir)).encode("utf-8")).hexdigest()[:16]
    return state.library.path(".cache", "exports", name + ".json")


def export_status(state, body):
    """{"fresh": true} when out_dir already holds exactly this export: same key and every file still there."""
    _, params = _entry_and_params(state, body)
    out_dir = _export_target(state, body, params)
    fresh = False
    try:
        with open(_export_record(state, out_dir), encoding="utf-8") as fh:
            record = json.load(fh)
        fresh = record.get("key") == _export_key(body, params) and \
            all(os.path.isfile(path) for path in record.get("files", {}).values())
    except (OSError, ValueError):
        pass
    return {"fresh": fresh, "out_dir": posix(out_dir)}


def run_export(state, body):
    entry, params = _entry_and_params(state, body)
    out_dir = _export_target(state, body, params)
    timings, warnings = {}, []
    start = time.perf_counter()
    with state.lock:
        maps = pipeline.run_array(params, entry["image"], timings, cache=entry["export_cache"], warnings=warnings)
        try:
            written = pipeline.export(maps, out_dir, params)
        except OSError as exc:
            raise ApiError(HTTPStatus.BAD_REQUEST, f"cannot write to {out_dir}: {exc.strerror or exc}") from None
        state.export_count += 1
    files = {k: os.path.abspath(v) for k, v in written.items()}
    record = {"key": _export_key(body, params), "out_dir": posix(out_dir), "files": files}
    try:
        path = _export_record(state, out_dir)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(record, fh, indent=2)
    except OSError:
        pass  # the record is only an optimisation: without it the next status says "not fresh"
    return {"warnings": warnings, "out_dir": os.path.abspath(out_dir), "files": files,
            "size": int(maps["height"].shape[1]), "total_s": round(time.perf_counter() - start, 3),
            "source_path": entry["path"]}


# ---- library: materials, thumbnails, layouts, file dialogs -----------------------------------------------------

def _thumbnail_bytes(state, entry, params):
    """A 256 px lit swatch of these parameters (pbrgen/thumbnail.py), from the same pipeline as everything else."""
    image = entry["image"]
    full = params.resize or (min(image.shape[:2]) if image is not None else procedural.DEFAULT_SIZE)
    small = Params.from_dict(dict(params.to_dict(), resize=min(thumbnail.SIZE, full), normal_enabled=True,
                                  ao_enabled=True, texpack_enabled=False, export_profile="standalone"))
    extras = {}
    with state.lock:
        maps = pipeline.run_array(small, image, {}, extras, cache=entry["thumb_cache"])
    albedo = extras.get("seamless_source") if params.input_kind == "photo" else None
    return thumbnail.png_bytes(maps, albedo, small.normal_convention)


def _write_thumbnail(state, target, entry, params):
    if not target:
        return False
    try:
        data = _thumbnail_bytes(state, entry, params)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            fh.write(data)
        return True
    except (OSError, ValueError):
        return False  # a thumbnail never fails a save


def library_listing(state):
    return dict(state.library.materials(), examples=list_presets(state)["presets"],
                examples_dir=posix(state.presets_dir))


def save_material(state, body):
    """Saves the current parameters as a material: body["path"] (a full path from the save dialog) or
    category + name inside the library. The input image is copied beside it and a thumbnail is written."""
    entry, params = _entry_and_params(state, body)
    if body.get("path"):
        path = body["path"]
    else:
        path = state.library.material_path(body.get("category") or "", body.get("name"))
    if inside(path, state.presets_dir):
        raise ApiError(HTTPStatus.FORBIDDEN, "the examples are read-only: save into the library or another folder")
    data = params.to_dict()
    if data["output_prefix"] in (Params.output_prefix, entry["stem"]):
        data.pop("output_prefix")  # same rule as a preset: outputs are named after the input unless told otherwise
    note = state.library.save_material(path, data, entry["path"], bool(body.get("overwrite")))
    thumb = _write_thumbnail(state, state.library.thumb_path(path), entry, params)
    return {"name": note["name"], "path": posix(path), "source": note.get("source"), "thumbnail": thumb,
            "in_library": inside(path, state.library.root)}


def open_material(state, body):
    """A material file anywhere on the computer, or a bundled example: its parameters and, when the file has its
    own input image, that image as an upload."""
    example = body.get("example")
    if example:
        return dict(get_preset(state, example), upload=None, path=None, example=True)
    path = body.get("path")
    if not is_abs(path) or not path.lower().endswith(".json"):
        raise ApiError(HTTPStatus.BAD_REQUEST, "path must be the full path of a .json material or preset")
    data, source, note = Library.read_material(path)
    try:
        params = Params.from_dict(data)  # refuse a file that is not a set of parameters
    except (KeyError, ValueError, TypeError) as exc:
        raise ApiError(HTTPStatus.BAD_REQUEST, f"{os.path.basename(path)} is not a material or a preset: "
                                               f"{exc.args[0] if exc.args else exc}") from None
    upload = state.add_upload_from_path(source) if source and params.input_kind != "procedural" else None
    return {"name": note.get("name") or os.path.basename(path)[:-5], "params": data, "upload": upload,
            "path": posix(path), "example": inside(path, state.presets_dir)}


def thumbnail_png(state, query):
    """PNG bytes of a material's or an example's thumbnail; rendered and stored when missing or older than its
    file. 404 when it cannot be made (a photo preset without an image, a material outside the library)."""
    example = query.get("example", [""])[0]
    if example:
        source_file, target = _preset_path(state, example), state.library.thumb_path(example=example)
    else:
        source_file = query.get("path", [""])[0]
        if not is_abs(source_file):
            raise ApiError(HTTPStatus.BAD_REQUEST, "path must be a full path")
        target = state.library.thumb_path(source_file)
    if not target or not os.path.isfile(source_file):
        raise ApiError(HTTPStatus.NOT_FOUND, "no thumbnail")
    if not os.path.isfile(target) or os.path.getmtime(target) < os.path.getmtime(source_file):
        data, source, _ = Library.read_material(source_file)
        try:
            params = Params.from_dict(data)
        except (KeyError, ValueError, TypeError):
            raise ApiError(HTTPStatus.NOT_FOUND, "no thumbnail") from None
        if params.input_kind == "procedural":
            entry = state.procedural
        elif source:
            entry = {"image": io.load_image(source), "thumb_cache": {}}
        else:
            raise ApiError(HTTPStatus.NOT_FOUND, "no thumbnail (the file has no input image)")
        if not _write_thumbnail(state, target, entry, params):
            raise ApiError(HTTPStatus.NOT_FOUND, "no thumbnail")
    with open(target, "rb") as fh:
        return fh.read()


def settings(state):
    return dict(state.library.describe(), name=APP_NAME, version=__version__, examples=posix(state.presets_dir))


def set_settings(state, body):
    if "library" in body:
        state.library.set_root(body["library"] or state.library.default_root)
    return settings(state)


def reveal(body):
    """Shows a folder (or the folder of a file) in the system's file manager."""
    path = body.get("path")
    if not is_abs(path) or not os.path.exists(path):
        raise ApiError(HTTPStatus.NOT_FOUND, f"not found: {path}")
    folder = path if os.path.isdir(path) else os.path.dirname(path)
    try:
        if sys.platform == "win32":
            os.startfile(folder)  # noqa: S606 - a folder, opened by the user's own file manager
        else:
            subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", folder],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError as exc:
        raise ApiError(HTTPStatus.INTERNAL_SERVER_ERROR, f"cannot open the folder: {exc.strerror or exc}") from None
    return {"ok": True, "path": posix(folder)}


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

    def _local(self):
        """Only this computer's own pages may call the API: the routes read and write real paths."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        origin = self.headers.get("Origin")
        return host in LOCAL_HOSTS and (not origin or (urlparse(origin).hostname or "") in LOCAL_HOSTS)

    def _dispatch(self, method):
        url = urlparse(self.path)
        path = url.path
        state = self.state
        query = parse_qs(url.query)
        try:
            if not self._local():
                raise ApiError(HTTPStatus.FORBIDDEN, "this server only answers local requests")
            if method == "GET" and path == "/api/params":
                return self._send(200, describe())
            if method == "GET" and path == "/api/profiles":
                return self._send(200, profiles.describe())
            if method == "GET" and path == "/api/presets":
                return self._send(200, list_presets(state))
            if method == "GET" and path.startswith("/api/presets/"):
                return self._send(200, get_preset(state, path[len("/api/presets/"):]))
            if path == "/api/settings":
                return self._send(200, settings(state) if method == "GET" else set_settings(state, self._json_body()))
            if path == "/api/draft":
                return self._send(200, state.library.draft(query.get("doc", [""])[0] == "1") if method == "GET"
                                  else set_draft(state, self._json_body()))
            if path == "/api/apps":
                return self._send(200, apps_listing(state, query.get("probe", [""])[0] == "1") if method == "GET"
                                  else set_apps(state, self._json_body()))
            if method == "GET" and path == "/api/browse":
                extensions = query.get("ext", [""])[0].split(",")
                return self._send(200, state.library.browse(query.get("dir", [""])[0], extensions, state.presets_dir))
            if method == "POST" and path == "/api/reveal":
                return self._send(200, reveal(self._json_body()))
            if method == "GET" and path == "/api/library":
                return self._send(200, library_listing(state))
            if method == "POST" and path == "/api/materials/save":
                return self._send(200, save_material(state, self._json_body()))
            if method == "POST" and path == "/api/materials/open":
                return self._send(200, open_material(state, self._json_body()))
            if method == "GET" and path == "/api/thumb":
                return self._send(200, thumbnail_png(state, query), "image/png")
            if method == "POST" and path == "/api/open-image":
                return self._send(200, state.add_upload_from_path(self._json_body().get("path")))
            if path == "/api/layouts":
                if method == "GET":
                    return self._send(200, state.library.layouts())
                body = self._json_body()
                return self._send(200, state.library.save_layout(body.get("name"), body.get("layout")))
            if method == "POST" and path == "/api/layouts/delete":
                return self._send(200, state.library.delete_layout(self._json_body().get("name")))
            if method == "POST" and path == "/api/layouts/rename":
                body = self._json_body()
                return self._send(200, state.library.rename_layout(body.get("name"), body.get("to")))
            if method == "POST" and path == "/api/layouts/export":
                body = self._json_body()
                return self._send(200, Library.export_layout(body.get("path"), body.get("layout")))
            if method == "POST" and path == "/api/layouts/import":
                return self._send(200, Library.import_layout(self._json_body().get("path")))
            if method == "POST" and path == "/api/export/status":
                return self._send(200, export_status(state, self._json_body()))
            if method == "GET" and path.startswith("/api/uploads/"):
                return self._send(200, state.upload_info(path[len("/api/uploads/"):]))
            if method == "POST" and path == "/api/upload":
                return self._send(200, state.add_upload(self._read_body(), self.headers.get("X-Filename")))
            if method == "POST" and path == "/api/heartbeat":
                state.presence.beat()
                return self._send(200, {"ok": True})
            if method == "POST" and path == "/api/bye":
                state.presence.bye()
                return self._send(200, {"ok": True})
            if method == "POST" and path == "/api/feedback":
                return self._feedback()
            if method == "POST" and path == "/api/run":
                return self._send(200, run_preview(state, self._json_body()))
            if method == "POST" and path == "/api/export":
                return self._send(200, run_export(state, self._json_body()))
            if method == "GET":
                return self._static(path)
            raise ApiError(HTTPStatus.NOT_FOUND, f"no route {method} {path}")
        except (ApiError, LibraryError) as exc:
            return self._send(exc.status, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001 - report, keep serving
            return self._send(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": f"{type(exc).__name__}: {exc}"})

    def _feedback(self):
        try:
            return self._send(201, feedback.send(self._json_body()))
        except feedback.FeedbackError as exc:
            return self._send(exc.status, {"error": exc.code, "detail": exc.detail, "retry_after": exc.retry_after})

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


def make_server(port=8765, out_root=None, presets_dir=None, library=None, config_dir=None):
    """Builds (does not start) the server. port 0 picks a free port: see server.server_address. With out_root (tests,
    scripts) the library is <out_root>/library; else `library`, the saved setting, or <Documents>/PBrokkR."""
    state = AppState(out_root, presets_dir or os.path.join(PROJECT_ROOT, "presets"), library, config_dir)
    handler = type("BoundHandler", (Handler,), {"state": state})
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    server.daemon_threads = True
    server.state = state
    return server


def find_app_browser():
    """Microsoft Edge or Chrome / Chromium for a chromeless `--app=<url>` window; None when none is installed."""
    candidates = []
    if sys.platform == "win32":
        for variable in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
            base = os.environ.get(variable)
            if base:
                candidates += [os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                               os.path.join(base, "Google", "Chrome", "Application", "chrome.exe")]
    elif sys.platform == "darwin":
        for app in ("Microsoft Edge", "Google Chrome", "Chromium"):
            for base in ("/Applications", os.path.expanduser("~/Applications")):
                candidates.append(f"{base}/{app}.app/Contents/MacOS/{app}")
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    for name in ("msedge", "microsoft-edge", "chrome", "google-chrome", "google-chrome-stable", "chromium",
                 "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def open_app(url, app=False):
    """Opens the UI: its own window (`--app`) when Edge or Chrome is found, else the default browser. Returns
    "app" or "browser". Never installs anything."""
    if app:
        browser = find_app_browser()
        if browser:
            try:
                subprocess.Popen([browser, f"--app={url}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return "app"
            except OSError:
                pass
    webbrowser.open(url)
    return "browser"


def running_instance(port):
    """The URL of a PBrokkR server already answering on this port, else None."""
    import urllib.request
    url = f"http://127.0.0.1:{port}/"
    try:
        with urllib.request.urlopen(url + "api/settings", timeout=2) as response:
            return url if json.loads(response.read()).get("name") == APP_NAME else None
    except (OSError, ValueError):
        return None


def watch_presence(server, period_s=5.0, **limits):
    """Stops the server once its page is gone (Presence.gone); runs in a daemon thread."""
    def loop():
        while not server.state.presence.gone(**limits):
            time.sleep(period_s)
        server.shutdown()
    thread = threading.Thread(target=loop, name="presence", daemon=True)
    thread.start()
    return thread


def serve(port=8765, open_browser=False, app=False, library=None, exit_when_closed=False):
    """Runs the web app. exit_when_closed (the desktop program): stop when the window is closed."""
    server = make_server(port, library=library)
    interop.register_self(server.state.library.root)  # the other Forge apps find this one (pbrgen/interop.py)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    stop = "close the window to stop" if exit_when_closed else "Ctrl+C to stop"
    print(f"{APP_NAME} on {url}  ({stop}; your files are in {server.state.library.root})", flush=True)
    if open_browser or app:
        threading.Timer(0.5, open_app, (url, app)).start()
    if exit_when_closed:
        watch_presence(server)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0
