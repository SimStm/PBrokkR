"""Web app API tests: a real server on a free port in a thread. Run with pytest or `python tests/test_server.py`."""
import base64
import contextlib
import io as std_io
import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, io, server, synthetic  # noqa: E402


@contextlib.contextmanager
def running_server():
    with tempfile.TemporaryDirectory() as tmp:
        presets = os.path.join(tmp, "presets")
        os.makedirs(presets)
        for name in ("default", "foam_mat"):
            with open(os.path.join(ROOT, "presets", name + ".json"), "rb") as src, \
                    open(os.path.join(presets, name + ".json"), "wb") as dst:
                dst.write(src.read())
        httpd = server.make_server(0, out_root=os.path.join(tmp, "app"), presets_dir=presets)
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{httpd.server_address[1]}", tmp
        finally:
            httpd.shutdown()
            httpd.server_close()


def request(base, path, body=None, headers=None, method=None):
    data = body if isinstance(body, (bytes, type(None))) else json.dumps(body).encode()
    req = urllib.request.Request(base + path, data=data, method=method or ("POST" if data is not None else "GET"),
                                 headers=headers or ({"Content-Type": "application/json"} if data else {}))
    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def get_json(base, path, body=None, **kwargs):
    status, raw = request(base, path, body, **kwargs)
    return status, json.loads(raw)


def upload_synthetic(base, tmp, size=128):
    path = os.path.join(tmp, "bumps.png")
    io.save_png(path, synthetic.bumps_and_noise(size, seed=11), 16)
    with open(path, "rb") as fh:
        status, info = get_json(base, "/api/upload", fh.read(), headers={"X-Filename": "bumps.png"})
    assert status == 200, info
    return path, info


def test_params_and_presets_endpoints():
    with running_server() as (base, _):
        status, schema = get_json(base, "/api/params")
        assert status == 200
        assert schema["normal_strength"]["group"] == "Normal" and schema["normal_strength"]["range"]
        assert schema["seam_mode"]["choices"][0] == "none"
        status, listing = get_json(base, "/api/presets")
        assert status == 200 and listing["presets"] == ["default", "foam_mat"]
        status, preset = get_json(base, "/api/presets/foam_mat")
        assert status == 200 and preset["params"]["seam_mode"] == "none"
        assert get_json(base, "/api/presets/nope")[0] == 404
        assert get_json(base, "/api/presets/..%2Fx")[0] in (400, 404)
        # The bundled presets are read-only examples: there is no route that writes into the app folder.
        assert get_json(base, "/api/presets/mine", {"params": {"normal_strength": 5}})[0] == 404
        status, html = request(base, "/")
        assert status == 200 and b"<canvas" in html
        assert request(base, "/../pbrgen/server.py")[0] == 404


def test_serves_i18n_macros_and_bilingual_help():
    with running_server() as (base, tmp):
        for path, needles in (("/i18n.js", (b"pt:", b"en:", "Profundidade do relevo".encode(), b"Relief depth")),
                              ("/macros.js", (b"export function applyMacros", b"relief_depth")),
                              ("/advanced.js", (b"export class AdvancedPanel",))):
            status, body = request(base, path)
            assert status == 200, path
            for needle in needles:
                assert needle in body, (path, needle)
        schema = get_json(base, "/api/params")[1]
        assert schema["normal_strength"]["help_pt"].startswith("Multiplicador")
        assert schema["normal_strength"]["help_en"].startswith("Slope multiplier")
        assert schema["normal_strength"]["affects"] == ["normal"] and schema["normal_strength"]["tip_pt"]
        _, info = upload_synthetic(base, tmp, size=64)
        assert info["guess_kind"] == "height"


def test_guess_kind():
    import numpy as np
    flat_normal = np.dstack([np.full((8, 8), 0.5), np.full((8, 8), 0.5), np.ones((8, 8))]).astype(np.float32)
    grey_rgb = np.dstack([np.linspace(0, 1, 64).reshape(8, 8)] * 3).astype(np.float32)
    photo = np.random.default_rng(1).random((8, 8, 3)).astype(np.float32)
    assert server.guess_kind(flat_normal) == "normal"
    assert server.guess_kind(grey_rgb) == "height"
    assert server.guess_kind(photo) == "photo"


def test_run_returns_maps_and_uses_the_cache():
    with running_server() as (base, tmp):
        _, info = upload_synthetic(base, tmp)
        assert info["width"] == 128 and get_json(base, f"/api/uploads/{info['id']}")[1]["id"] == info["id"]
        body = {"upload_id": info["id"], "params": {"seam_mode": "offset_blend"}, "preview_size": 64}
        status, result = get_json(base, "/api/run", body)
        assert status == 200, result
        assert result["size"] == 64 and result["full_size"] == 128
        for name in ("height", "normal", "ao", "curvature", "cavity", "roughness", "packed"):
            assert result["maps"][name].startswith("data:image/png;base64,")
            base64.b64decode(result["maps"][name].split(",", 1)[1])
        assert result["cached_stages"] == []
        # Only a derive parameter changes: resize, seamless and height estimation come from the cache.
        body["params"]["normal_strength"] = 9.0
        status, second = get_json(base, "/api/run", body)
        assert status == 200 and set(second["cached_stages"]) == {"source", "seamless", "estimate"}
        assert second["maps"]["height"] == result["maps"]["height"]
        assert second["maps"]["normal"] != result["maps"]["normal"]
        # Errors are JSON with a status.
        status, error = get_json(base, "/api/run", {"upload_id": info["id"], "params": {"seam_mode": "magic"}})
        assert status == 400 and "seam_mode" in error["error"]
        assert get_json(base, "/api/run", {"upload_id": "nope", "params": {}})[0] == 404
        assert get_json(base, "/api/upload", b"not an image", headers={"X-Filename": "x.png"})[0] == 400


def test_export_matches_cli_byte_for_byte():
    with running_server() as (base, tmp):
        source, info = upload_synthetic(base, tmp)
        params = {"seam_mode": "offset_blend", "normal_strength": 7.0, "ao_radii": [1.0, 3.0, 9.0],
                  "smoothness_enabled": True, "height_gamma": 1.2}
        status, exported = get_json(base, "/api/export", {"upload_id": info["id"], "params": params})
        assert status == 200, exported
        assert exported["size"] == 128
        cli_out = os.path.join(tmp, "cli")
        sink = std_io.StringIO()
        with contextlib.redirect_stdout(sink):
            code = cli.main(["generate", source, "-o", cli_out, "-p", exported["files"]["params"]])
        assert code == 0
        for name, path in exported["files"].items():
            if name == "params":
                continue
            with open(path, "rb") as a, open(os.path.join(cli_out, os.path.basename(path)), "rb") as b:
                assert a.read() == b.read(), name


def test_export_with_a_texture_pack_matches_the_cli():
    with running_server() as (base, tmp):
        source, info = upload_synthetic(base, tmp)
        params = {"texpack_enabled": True, "texpack_kind": "bark", "tile_size_m": 0.8, "normal_strength": 6.0}
        status, exported = get_json(base, "/api/export", {"upload_id": info["id"], "params": params})
        assert status == 200 and exported["files"]["texpack"].endswith("bumps.pbrpack"), exported
        cli_out = os.path.join(tmp, "cli")
        with contextlib.redirect_stdout(std_io.StringIO()):
            assert cli.main(["generate", source, "-o", cli_out, "--pack", "bark", "--set", "tile_size_m=0.8",
                             "--set", "normal_strength=6"]) == 0
        with open(exported["files"]["texpack"], "rb") as a, open(os.path.join(cli_out, "bumps.pbrpack"), "rb") as b:
            assert a.read() == b.read()
        # The preview lists the pack among the files the export will write.
        result = get_json(base, "/api/run", {"upload_id": info["id"], "params": params, "preview_size": 64})[1]
        assert result["files"][-1] == "bumps.pbrpack"
        # A pack needs PNG maps: the parameters are refused before any work.
        status, error = get_json(base, "/api/run", {"upload_id": info["id"], "preview_size": 64,
                                                    "params": dict(params, height_format="exr_float")})
        assert status == 400 and "PNG" in error["error"]


def test_run_and_export_report_the_8bit_warning():
    with running_server() as (base, tmp):
        path = os.path.join(tmp, "flat8.png")
        io.save_png(path, synthetic.bumps_and_noise(128, seed=5) * 0.3 + 0.35, 8)
        with open(path, "rb") as fh:
            info = get_json(base, "/api/upload", fh.read(), headers={"X-Filename": "flat8.png"})[1]
        status, result = get_json(base, "/api/run", {"upload_id": info["id"], "params": {}, "preview_size": 64})
        assert status == 200 and [w["code"] for w in result["warnings"]] == ["height_8bit"]
        status, exported = get_json(base, "/api/export", {"upload_id": info["id"], "params": {}})
        assert status == 200 and exported["warnings"][0]["suggest"]["height_dequantize_blur"] > 0
        assert "manifest" in exported["files"]
        _, info16 = upload_synthetic(base, tmp)
        assert get_json(base, "/api/run", {"upload_id": info16["id"], "params": {}, "preview_size": 64})[1][
            "warnings"] == []


if __name__ == "__main__":
    failures = 0
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_") and callable(fn)]
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
        except Exception as exc:  # noqa: BLE001 - report every failure, keep going
            failures += 1
            print(f"FAIL {name}: {exc!r}")
    print(f"{len(tests) - failures}/{len(tests)} passed")
    sys.exit(1 if failures else 0)
