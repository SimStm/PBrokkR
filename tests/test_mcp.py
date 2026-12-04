"""The MCP server (pbrgen/mcp_server.py): protocol, tool descriptions, and the same bytes as the CLI."""
import base64
import hashlib
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import __version__, cli, io, mcp_server, synthetic  # noqa: E402
from pbrgen.library import Library  # noqa: E402


def _call(library, name, arguments=None, request_id=1):
    response = mcp_server.handle({"jsonrpc": "2.0", "id": request_id, "method": "tools/call",
                                  "params": {"name": name, "arguments": arguments or {}}}, library)
    assert response["id"] == request_id and "result" in response, response
    return response["result"]


def _data(result):
    assert not result["isError"], result["content"]
    return json.loads(next(c["text"] for c in result["content"] if c["type"] == "text"))


def _library(tmp):
    return Library(os.path.join(tmp, "library"), os.path.join(tmp, "config"))


def _height_png(folder, name="bumps", size=96):
    path = os.path.join(folder, name + ".png")
    io.save_png(path, synthetic.bumps_and_noise(size), 16)
    return path


def _hashes(folder):
    return {name: hashlib.sha1(open(os.path.join(folder, name), "rb").read()).hexdigest()
            for name in sorted(os.listdir(folder))}


def test_initialize_and_tool_list_are_documented():
    with tempfile.TemporaryDirectory() as tmp:
        library = _library(tmp)
        hello = mcp_server.handle({"jsonrpc": "2.0", "id": 0, "method": "initialize",
                                   "params": {"protocolVersion": "2025-03-26"}}, library)["result"]
        assert hello["protocolVersion"] == "2025-03-26" and hello["serverInfo"]["version"] == __version__
        assert "tools" in hello["capabilities"] and len(hello["instructions"]) > 100
        assert mcp_server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}, library) is None
        assert mcp_server.handle({"jsonrpc": "2.0", "id": 5, "method": "ping"}, library)["result"] == {}
        assert mcp_server.handle({"jsonrpc": "2.0", "id": 6, "method": "nope"}, library)["error"]["code"] == -32601
        tools = mcp_server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, library)["result"]["tools"]
        assert {t["name"] for t in tools} == set(mcp_server.HANDLERS)
        for tool in tools:
            # An agent only has these texts to go by: every tool and every argument is explained.
            assert len(tool["description"]) >= 150, tool["name"]
            schema = tool["inputSchema"]
            assert schema["type"] == "object" and schema["additionalProperties"] is False
            for key, prop in schema["properties"].items():
                assert len(prop.get("description", "")) >= 25, f"{tool['name']}.{key}"
            assert set(schema.get("required", [])) <= set(schema["properties"])


def test_generate_writes_the_same_bytes_as_the_cli():
    with tempfile.TemporaryDirectory() as tmp:
        source = _height_png(tmp)
        via_cli, via_mcp = os.path.join(tmp, "cli"), os.path.join(tmp, "mcp")
        assert cli.main(["generate", source, "-o", via_cli, "--set", "normal_strength=5", "--macro",
                         "relief_depth=1.5", "--profile", "unity_urp", "--pack", "ground"]) == 0
        result = _data(_call(_library(tmp), "generate", {
            "input": source, "out_dir": via_mcp, "params": {"normal_strength": 5}, "macros": {"relief_depth": 1.5},
            "profile": "unity_urp", "pack": "ground"}))
        assert result["out_dir"] == via_mcp.replace("\\", "/") and "texpack" in result["files"]
        assert _hashes(via_cli) == _hashes(via_mcp) and "bumps.pbrpack" in _hashes(via_mcp)


def test_procedural_generate_defaults_to_the_library_exports_folder():
    with tempfile.TemporaryDirectory() as tmp:
        library = _library(tmp)
        result = _data(_call(library, "generate", {"preset": "proc_bubbles", "size": 64}))
        assert result["out_dir"].endswith("/library/exports/proc_bubbles") and result["input_kind"] == "procedural"
        assert os.path.isfile(result["files"]["height"]) and os.path.isfile(result["files"]["params"])


def test_preview_returns_an_image_and_writes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        library = _library(tmp)
        for view, width in (("lit", 128), ("height", 64), ("sheet", None)):
            result = _call(library, "preview", {"preset": "proc_ropes", "size": 64, "view": view})
            assert not result["isError"], result
            image = next(c for c in result["content"] if c["type"] == "image")
            data = base64.b64decode(image["data"])
            assert image["mimeType"] == "image/png" and data[:8] == b"\x89PNG\r\n\x1a\n"
            if width:
                assert int.from_bytes(data[16:20], "big") == width  # lit is tiled 2x2
            assert _data(result)["size"] == [64, 64]
        assert not os.path.exists(os.path.join(tmp, "library", "exports"))
        missing = _call(library, "preview", {"preset": "proc_ropes", "size": 64, "view": "albedo"})
        assert missing["isError"] and "available" in missing["content"][0]["text"]


def test_parameter_help_comes_from_the_single_source():
    with tempfile.TemporaryDirectory() as tmp:
        library = _library(tmp)
        everything = _data(_call(library, "list_params"))
        assert everything["count"] == len(cli.describe())
        found = _data(_call(library, "list_params", {"search": "crevice"}))
        assert 0 < found["count"] < 10 and all("crevice" in p["name"] or "crevice" in p["help"].lower()
                                               for p in found["params"])
        pack = _data(_call(library, "list_params", {"group": "Texture pack"}))
        assert {p["name"] for p in pack["params"]} >= {"texpack_enabled", "texpack_kind"}
        info = cli.describe()["normal_strength"]
        en = _data(_call(library, "describe_param", {"name": "normal_strength"}))
        pt = _data(_call(library, "describe_param", {"name": "normal-strength", "lang": "pt"}))
        assert en["help"] == info["help_en"] and pt["help"] == info["help_pt"] and pt["tip"] == info["tip_pt"]
        assert en["default"] == info["default"] and "normal" in en["affects"]
        wrong = _call(library, "describe_param", {"name": "normal_strenght"})
        assert wrong["isError"]


def test_presets_macros_profiles():
    with tempfile.TemporaryDirectory() as tmp:
        library = _library(tmp)
        presets = {p["name"]: p for p in _data(_call(library, "list_presets"))["presets"]}
        assert "photo_rock" in presets and presets["proc_bubbles"]["needs_input"] is False
        rock = _data(_call(library, "get_preset", {"name": "photo_rock"}))
        assert rock["changed_from_defaults"]["input_kind"] == "photo"
        assert _call(library, "get_preset", {"name": "no_such_preset"})["isError"]
        macros = {m["name"]: m for m in _data(_call(library, "list_macros"))["macros"]}
        assert set(macros) == set(mcp_server.macro_lib.MACROS) and "normal_strength" in macros["relief_depth"]["moves"]
        profiles = _data(_call(library, "list_profiles"))["profiles"]
        assert profiles["unreal"]["normal_convention"] == "directx"


def test_library_materials_round_trip():
    with tempfile.TemporaryDirectory() as tmp:
        library = _library(tmp)
        source = _height_png(tmp)
        assert _data(_call(library, "get_library"))["library"].endswith("/library")
        saved = _data(_call(library, "save_material", {"name": "Bumpy", "category": "rock", "input": source,
                                                       "params": {"normal_strength": 7}}))
        assert saved["path"].endswith("/materials/rock/Bumpy.json") and saved["source"] == "Bumpy_source.png"
        assert saved["thumbnail"] and os.path.isfile(library.thumb_path(saved["path"]))
        assert _call(library, "save_material", {"name": "Bumpy", "category": "rock", "input": source})["isError"]
        listing = _data(_call(library, "list_materials"))
        assert [(c["name"], [m["name"] for m in c["materials"]]) for c in listing["categories"]] == [("rock", ["Bumpy"])]
        # Re-opened by path: its own parameters and its own copy of the source image.
        out = os.path.join(tmp, "out")
        result = _data(_call(library, "generate", {"material": saved["path"], "out_dir": out}))
        with open(result["files"]["params"], encoding="utf-8") as fh:
            assert json.load(fh)["normal_strength"] == 7


def test_bad_calls_are_tool_errors_not_crashes():
    with tempfile.TemporaryDirectory() as tmp:
        library = _library(tmp)
        for arguments in ({"input": "relative.png"}, {"preset": "photo_rock"}, {"params": {"nope": 1}},
                          {"preset": "proc_bubbles", "params": {"normal_strength": "high"}},
                          {"preset": "proc_bubbles", "macros": {"relief_depth": 99}},
                          {"preset": "proc_bubbles", "colour": "red"},
                          {"preset": "proc_bubbles", "profile": "godot", "pack": "bark"}):
            result = _call(library, "generate", arguments)
            assert result["isError"] and result["content"][0]["text"].startswith("error:"), arguments
        unknown = mcp_server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "x"}}, library)
        assert unknown["error"]["code"] == -32602


def test_stdio_carries_only_the_protocol():
    """`pbrgen mcp` as a real process: one JSON line out per request, nothing else on stdout."""
    with tempfile.TemporaryDirectory() as tmp:
        requests = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                    {"jsonrpc": "2.0", "method": "notifications/initialized"},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                    {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
                        "name": "generate", "arguments": {"preset": "proc_billows", "size": 64,
                                                          "out_dir": os.path.join(tmp, "out")}}}]
        stdin = "".join(json.dumps(r) + "\n" for r in requests) + "not json\n"
        env = dict(os.environ, PYTHONPATH=ROOT, PBROKKR_CONFIG_DIR=os.path.join(tmp, "config"))
        done = subprocess.run([sys.executable, "-m", "pbrgen", "mcp", "--library", os.path.join(tmp, "library")],
                              input=stdin.encode(), capture_output=True, timeout=120, env=env)
        assert done.returncode == 0, done.stderr.decode(errors="replace")
        lines = [json.loads(line) for line in done.stdout.decode("utf-8").splitlines()]
        assert [line.get("id") for line in lines] == [1, 2, 3, None]
        assert lines[2]["result"]["isError"] is False and lines[3]["error"]["code"] == -32700
        assert os.path.isfile(os.path.join(tmp, "out", "proc_billows_Height.png"))
