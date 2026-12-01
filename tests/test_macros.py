"""Simple-mode macros (Python and web/macros.js parity, --macro CLI) and the bilingual parameter help."""
import contextlib
import io as std_io
import json
import os
import shutil
import subprocess
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, io, synthetic  # noqa: E402
from pbrgen.macros import MACROS, apply_macros, effective_params, parse_value  # noqa: E402
from pbrgen.params import Params, describe  # noqa: E402

FIXTURE = os.path.join(ROOT, "tests", "fixtures", "macro_cases.json")
MAP_NAMES = {"height", "normal", "ao", "curvature", "cavity", "roughness", "smoothness", "mask", "packed", "albedo",
             "tone", "slope", "slope_height", "files"}


def _cases():
    with open(FIXTURE, encoding="utf-8") as fh:
        return json.load(fh)["cases"]


def test_python_macros_match_the_fixture():
    for case in _cases():
        assert effective_params(case["base"], case["overrides"], case["macros"]) == case["expected"], case["name"]


def test_js_macros_match_the_fixture():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js not installed: scripts/ui_smoke.py checks macros.js in the browser instead")
    result = subprocess.run([node, os.path.join(ROOT, "tests", "js", "check_macros.mjs")], capture_output=True,
                            text=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr


def test_js_and_python_list_the_same_macros():
    with open(os.path.join(ROOT, "web", "macros.js"), encoding="utf-8") as fh:
        source = fh.read()
    for name, (kind, low, high, _) in MACROS.items():
        assert f'name: "{name}", type: "{kind}"' in source, name
        if kind == "float":
            assert f"min: {low:g}, max: {high:g}" in source, name


def test_neutral_macros_change_nothing():
    base = Params().to_dict()
    neutral = {name: spec[3] for name, spec in MACROS.items() if spec[3] is not None}
    assert apply_macros(base, neutral) == base
    assert apply_macros(base, {}) == base


def test_macro_values_are_validated():
    assert parse_value("seamless", "on") is True and parse_value("relief_depth", "2") == 2.0
    for name, value in (("relief_depth", "9"), ("seamless", "maybe"), ("nope", "1"), ("smooth", "x")):
        with pytest.raises(ValueError):
            parse_value(name, value)
    with pytest.raises(ValueError):
        apply_macros(Params().to_dict(), {"nope": 1})


def test_cli_macro_reproduces_the_ui_mapping():
    with tempfile.TemporaryDirectory() as tmp:
        source = os.path.join(tmp, "bumps.png")
        io.save_png(source, synthetic.bumps_and_noise(64, seed=3), 16)
        out = os.path.join(tmp, "out")
        sink = std_io.StringIO()
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            code = cli.main(["generate", source, "-o", out, "-p", "foam_mat", "--macro", "relief_depth=1.5",
                             "--macro", "seamless=on", "--set", "ao_strength=5"])
        assert code == 0, sink.getvalue()
        with open(os.path.join(out, "bumps_params.json"), encoding="utf-8") as fh:
            saved = json.load(fh)
        with open(os.path.join(ROOT, "presets", "foam_mat.json"), encoding="utf-8") as fh:
            preset = json.load(fh)
        assert saved["normal_strength"] == preset["normal_strength"] * 1.5
        assert saved["seam_mode"] == "periodic_blend"  # the seamless macro on a height
        assert saved["ao_strength"] == 5.0  # --set wins over the macro
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            assert cli.main(["generate", source, "-o", out, "--macro", "relief_depth=99"]) == 2


def test_every_param_has_help_in_both_languages():
    for key, entry in describe().items():
        for field in ("help_en", "help_pt", "tip_en", "tip_pt"):
            assert isinstance(entry[field], str) and len(entry[field]) > 3, (key, field)
        assert entry["help_pt"] != entry["help_en"], key
        assert entry["affects"] and set(entry["affects"]) <= MAP_NAMES, key


def test_params_listing_in_portuguese():
    sink = std_io.StringIO()
    with contextlib.redirect_stdout(sink):
        assert cli.main(["params", "--lang", "pt"]) == 0
    text = sink.getvalue()
    assert "dica:" in text and "afeta:" in text and "Multiplicador da inclinação" in text
