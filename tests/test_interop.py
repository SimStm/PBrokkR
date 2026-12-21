"""The Forge app contract (pbrgen/interop.py, `pbrokkr-cli manifest` / `call`): what AskrGarden and the other Forge
apps rely on to find and run PBrokkR, installed or from source."""
import json
import os
import sys

from pbrgen import __version__, cli, interop, mcp_server


def _run(capsys, argv):
    code = cli.main(argv)
    return code, json.loads(capsys.readouterr().out)


def test_manifest_lists_every_tool_as_a_feature(capsys):
    code, m = _run(capsys, ["manifest"])
    assert code == 0 and m["format"] == "forge-app-manifest" and m["version"] == 1
    assert m["slug"] == "pbrokkr" and m["name"] == "PBrokkR" and m["app_version"] == __version__
    assert [f["name"] for f in m["features"]] == [t["name"] for t in mcp_server.TOOLS]
    gen = next(f for f in m["features"] if f["name"] == "generate")
    assert gen["read_only"] is False and gen["input_schema"]["type"] == "object" and gen["summary"]["en"]


def test_call_runs_a_tool_and_reports_errors(capsys, tmp_path):
    lib = str(tmp_path / "lib")
    code, out = _run(capsys, ["call", "list_presets", "--library", lib])
    assert code == 0 and any(p["name"] == "photo_rock" for p in out["presets"])
    args = tmp_path / "args.json"
    args.write_text(json.dumps({"name": "normal_strength"}))
    code, out = _run(capsys, ["call", "describe_param", "--args", f"@{args}", "--library", lib])
    assert code == 0 and out["name"] == "normal_strength"
    code, out = _run(capsys, ["call", "list_presetz", "--library", lib])
    assert code == 1 and out["status"] == 404 and "list_presets" in out["error"]
    code, out = _run(capsys, ["call", "list_presets", "--args", '{"nope": 1}', "--library", lib])
    assert code == 1 and out["status"] == 400 and "unknown argument" in out["error"]
    code, out = _run(capsys, ["call", "list_presets", "--args", "[1]"])
    assert code == 1 and "JSON object" in out["error"]


def test_call_generate_writes_the_maps(capsys, tmp_path):
    out_dir = tmp_path / "out"
    code, out = _run(capsys, ["call", "generate", "--library", str(tmp_path / "lib"), "--args", json.dumps(
        {"kind": "procedural", "preset": "proc_bubbles", "size": 64, "out_dir": str(out_dir), "prefix": "b"})])
    assert code == 0, out
    assert os.path.isfile(out_dir / "b_manifest.json")


def test_every_cli_run_registers_this_app(capsys, tmp_path, monkeypatch):
    reg = tmp_path / "registry"
    monkeypatch.setenv("FORGE_APPS_DIR", str(reg))
    _run(capsys, ["manifest"])
    entry = json.loads((reg / "pbrokkr.json").read_text(encoding="utf-8"))
    assert entry["format"] == "forge-app-registration" and entry["slug"] == "pbrokkr" and entry["contract"] is True
    assert entry["kind"] == "source" and entry["cli"][1:] == ["-m", "pbrgen"] and entry["app_version"] == __version__
    stamp = entry["updated"]
    _run(capsys, ["manifest"])  # unchanged: not rewritten
    assert json.loads((reg / "pbrokkr.json").read_text(encoding="utf-8"))["updated"] == stamp


def test_recognise_this_checkout_and_call_it(monkeypatch, tmp_path):
    monkeypatch.setattr(interop, "VENV_PYTHONS", (sys.executable,))
    app = interop.recognise(interop.source_root())
    assert app.slug == "pbrokkr" and app.kind == "source" and app.cli[1:] == ["-m", "pbrgen"]
    interop.probe(app)
    assert app.contract is True and app.version == __version__ and "generate" in [f["name"] for f in app.features]
    out = interop.call(app, "list_profiles", {})
    assert "unity_urp" in out["profiles"], out
