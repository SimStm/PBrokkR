"""CLI tests. Run with `python -m pytest` or `python tests/test_cli.py`."""
import contextlib
import io as std_io
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, io, synthetic  # noqa: E402

MAPS = ("Height", "Normal", "AO", "Curvature", "Cavity", "Roughness", "MaskMap")


def _run(argv):
    """Runs the CLI in-process; returns (exit code, stdout, stderr)."""
    out, err = std_io.StringIO(), std_io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = cli.main(argv)
        except SystemExit as exc:  # argparse errors
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def _height_png(folder, name="bumps", size=128, seed=1):
    path = os.path.join(folder, f"{name}.png")
    io.save_png(path, synthetic.bumps_and_noise(size, seed=seed), 16)
    return path


def test_generate_writes_expected_files():
    with tempfile.TemporaryDirectory() as tmp:
        source = _height_png(tmp)
        out_dir = os.path.join(tmp, "out")
        code, stdout, stderr = _run(["generate", source, "-o", out_dir, "--sheet"])
        assert code == 0, stderr
        for suffix in MAPS:
            assert os.path.isfile(os.path.join(out_dir, f"bumps_{suffix}.png")), suffix
        assert os.path.isfile(os.path.join(out_dir, "bumps_params.json"))
        assert os.path.isfile(os.path.join(out_dir, "bumps_sheet.png"))
        assert "time: derive" in stdout


def test_set_overrides_land_in_params_json():
    with tempfile.TemporaryDirectory() as tmp:
        source = _height_png(tmp)
        out_dir = os.path.join(tmp, "out")
        code, _, stderr = _run(["generate", source, "-o", out_dir, "-p", "foam_mat",
                                "--set", "normal_strength=7.5", "--set", "ao_radii=1,2,3",
                                "--set", "smoothness_enabled=true", "--set", "normal_convention=directx",
                                "--size", "64"])
        assert code == 0, stderr
        with open(os.path.join(out_dir, "bumps_params.json"), encoding="utf-8") as fh:
            saved = json.load(fh)
        assert saved["normal_strength"] == 7.5
        assert saved["ao_radii"] == [1.0, 2.0, 3.0]
        assert saved["smoothness_enabled"] is True
        assert saved["normal_convention"] == "directx"
        assert saved["resize"] == 64
        assert saved["seam_mode"] == "offset_blend"  # from the foam_mat preset
        assert saved["output_prefix"] == "bumps"     # presets do not name outputs
        assert os.path.isfile(os.path.join(out_dir, "bumps_Smoothness.png"))
        assert io.load_image(os.path.join(out_dir, "bumps_Height.png")).shape == (64, 64)


def test_bad_input_exits_non_zero():
    with tempfile.TemporaryDirectory() as tmp:
        source = _height_png(tmp)
        out_dir = os.path.join(tmp, "out")
        cases = [
            (["generate", source, "-o", out_dir, "--set", "normal_strenght=3"], "unknown parameter"),
            (["generate", source, "-o", out_dir, "--set", "seam_mode=magic"], "seam_mode"),
            (["generate", source, "-o", out_dir, "--set", "normal_strength=abc"], "bad value"),
            (["generate", source, "-o", out_dir, "--set", "novalue"], "KEY=VALUE"),
            (["generate", source, "-o", out_dir, "-p", "no_such_preset"], "preset not found"),
            (["generate", os.path.join(tmp, "missing.png"), "-o", out_dir], "input not found"),
            (["batch", os.path.join(tmp, "*.exr"), "-p", "default", "-o", out_dir], "no images"),
        ]
        for argv, expected in cases:
            code, _, stderr = _run(argv)
            assert code == 2, (argv, code)
            assert expected in stderr, (argv, stderr)
        assert not os.path.exists(out_dir)
        code, _, _ = _run(["generate"])  # argparse: missing INPUT
        assert code == 2


def test_rerun_with_saved_params_is_byte_identical():
    with tempfile.TemporaryDirectory() as tmp:
        source = _height_png(tmp)
        first, second = os.path.join(tmp, "first"), os.path.join(tmp, "second")
        code, _, stderr = _run(["generate", source, "-o", first, "-p", "foam_mat",
                                "--set", "height_gamma=1.3", "--set", "normal_strength=9"])
        assert code == 0, stderr
        code, _, stderr = _run(["generate", source, "-o", second, "-p", os.path.join(first, "bumps_params.json")])
        assert code == 0, stderr
        for suffix in ("Height", "Normal", "MaskMap"):
            with open(os.path.join(first, f"bumps_{suffix}.png"), "rb") as a, \
                    open(os.path.join(second, f"bumps_{suffix}.png"), "rb") as b:
                assert a.read() == b.read(), suffix


def test_batch_and_preset_new():
    with tempfile.TemporaryDirectory() as tmp:
        inputs = os.path.join(tmp, "inputs")
        os.makedirs(inputs)
        for i in range(3):
            _height_png(inputs, f"tile{i}", 64, seed=i)
        out_dir = os.path.join(tmp, "out")
        code, stdout, stderr = _run(["batch", inputs, "-p", "default", "-o", out_dir])
        assert code == 0, stderr
        assert "3/3 done" in stdout
        for i in range(3):
            assert os.path.isfile(os.path.join(out_dir, f"tile{i}_Height.png"))

        saved_dir = cli.PRESETS_DIR
        cli.PRESETS_DIR = os.path.join(tmp, "presets")
        try:
            code, _, stderr = _run(["preset", "new", "mine", "--from", os.path.join(saved_dir, "photo_rock.json"),
                                    "--set", "normal_strength=3"])
            assert code == 0, stderr
            with open(os.path.join(cli.PRESETS_DIR, "mine.json"), encoding="utf-8") as fh:
                data = json.load(fh)
            assert data["normal_strength"] == 3.0 and data["input_kind"] == "photo"
            assert "output_prefix" not in data
            code, _, stderr = _run(["preset", "new", "mine"])
            assert code == 2 and "exists" in stderr
            assert _run(["preset", "new", "mine", "--force"])[0] == 0
        finally:
            cli.PRESETS_DIR = saved_dir


def test_params_listing():
    code, stdout, _ = _run(["params", "--json"])
    assert code == 0
    info = json.loads(stdout)
    assert info["seam_mode"]["choices"][0] == "none" and "doc" in info["normal_strength"]
    code, stdout, _ = _run(["params"])
    assert code == 0 and "normal_strength = 4.0" in stdout


def test_module_entry_point():
    result = subprocess.run([sys.executable, "-m", "pbrgen", "--version"], cwd=ROOT, capture_output=True,
                            text=True, timeout=60)
    assert result.returncode == 0 and result.stdout.startswith("pbrgen ")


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
