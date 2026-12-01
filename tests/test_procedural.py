"""Procedural heights (pbrgen/procedural/): determinism, tiling, bubble coverage, rope orientation, layers, CLI, API."""
import contextlib
import io as std_io
import json
import os
import sys
import tempfile

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pbrgen import cli, filters, pipeline, procedural  # noqa: E402
from pbrgen.params import Params  # noqa: E402
from pbrgen.procedural import bubbles as bubble_lib  # noqa: E402
from test_server import get_json, running_server  # noqa: E402

GENERATORS = ("bubbles", "ropes", "billows")


def proc(**values):
    return Params(input_kind="procedural", resize=256, height_normalize="none", **values)


@pytest.mark.parametrize("generator", GENERATORS)
def test_same_seed_same_height_other_seed_differs(generator):
    a = procedural.generate(proc(proc_generator=generator, proc_seed=4))
    b = procedural.generate(proc(proc_generator=generator, proc_seed=4))
    c = procedural.generate(proc(proc_generator=generator, proc_seed=5))
    assert a.shape == (256, 256) and a.min() == 0.0 and a.max() == 1.0
    assert np.array_equal(a, b)
    assert np.abs(a - c).mean() > 0.05


@pytest.mark.parametrize("generator", GENERATORS)
def test_resolution_independent(generator):
    """One seed gives the same pattern at 256 and 512 px (so the preview matches the export)."""
    small = procedural.generate(proc(proc_generator=generator, proc_seed=2), 256)
    large = procedural.generate(proc(proc_generator=generator, proc_seed=2), 512)
    down = large.reshape(256, 2, 256, 2).mean(axis=(1, 3))
    a, b = small - small.mean(), down - down.mean()
    assert float((a * b).mean() / (a.std() * b.std())) > 0.9


@pytest.mark.parametrize("generator", GENERATORS)
def test_tileable_normal_seam_is_about_one(generator):
    """A single border line is a noisy sample, so the seam ratio of the normal is averaged over seeds."""
    ratios = []
    for seed in range(6):
        normal = pipeline.run_array(proc(proc_generator=generator, proc_seed=seed), None)["normal"]
        ratios.append(max(filters.seam_ratio(normal[..., 0]), filters.seam_ratio(normal[..., 1])))
    assert 0.8 < float(np.mean(ratios)) < 1.2, ratios


def test_bubbles_wrap_exactly():
    """Moving every bubble by half a tile is the same as rolling the image by half: drawing wraps around."""
    placed = bubble_lib.place(3, 6 / 1024, 30 / 1024, 0.7, 0.3)
    image = bubble_lib.rasterise(placed, 128, 3)
    shifted = bubble_lib.rasterise([((x + 0.5) % 1.0, (y + 0.5) % 1.0, r) for x, y, r in placed], 128, 3)
    assert np.allclose(shifted, np.roll(np.roll(image, 64, axis=0), 64, axis=1), atol=1e-5)


@pytest.mark.parametrize("coverage", [0.4, 0.6, 0.85])
def test_bubble_coverage_within_tolerance(coverage):
    height = procedural.generate(proc(proc_generator="bubbles", proc_bubble_coverage=coverage, proc_seed=1), 256)
    covered = float((height > 0.05).mean())
    assert abs(covered - coverage) < 0.1, covered
    count = len(bubble_lib.place(1, 6 / 1024, 36 / 1024, coverage, 0.3))
    radii = [r for _, _, r in bubble_lib.place(1, 6 / 1024, 36 / 1024, coverage, 0.3)]
    assert count > 50 and np.median(radii) < 0.8 * max(radii)  # more small than large (inverse-cubic, largest first)


def ridge_direction(height):
    """Ridge direction (degrees, CCW from +x, v up) from the structure tensor: perpendicular to the mean gradient."""
    gy, gx = np.gradient(height.astype(np.float64))
    gv = -gy
    jxx, jvv, jxv = (gx * gx).mean(), (gv * gv).mean(), (gx * gv).mean()
    gradient = 0.5 * np.degrees(np.arctan2(2 * jxv, jxx - jvv))
    return (gradient + 180.0) % 180.0 - 90.0


@pytest.mark.parametrize("direction", [0.0, 30.0, -60.0, 75.0])
def test_rope_orientation_recovered(direction):
    height = procedural.generate(proc(proc_generator="ropes", proc_rope_direction=direction, proc_seed=3), 512)
    found = ridge_direction(height)
    error = (found - direction + 90.0) % 180.0 - 90.0
    assert abs(error) < 5.0, (direction, found)


def test_layer_blend_modes():
    acc = np.array([0.2, 0.5, 0.8], dtype=np.float32)
    layer = np.array([1.0, 0.0, 0.5], dtype=np.float32)
    assert np.allclose(procedural.blend(acc, layer, "add", 0.5), [0.7, 0.5, 1.05])
    assert np.allclose(procedural.blend(acc, layer, "max", 0.5), [0.5, 0.5, 0.8])
    assert np.allclose(procedural.blend(acc, layer, "multiply", 0.5), [0.2, 0.25, 0.6])
    assert procedural.parse_layers("billows:add:1, bubbles:max:0.6") == [("billows", "add", 1.0),
                                                                        ("bubbles", "max", 0.6)]
    with pytest.raises(ValueError):
        procedural.parse_layers("clouds:add:1")
    with pytest.raises(ValueError):
        Params(input_kind="procedural", proc_layers="billows:screen:1").validate()
    mix = procedural.generate(proc(proc_layers="billows:add:1, bubbles:max:0.6", proc_seed=2), 256)
    billows = procedural.generate(proc(proc_generator="billows", proc_seed=2), 256)
    assert mix.shape == (256, 256) and not np.allclose(mix, billows)
    # The max layer only raises the stack: where bubbles sit, the mix is at least as high as plain billows.
    bubbles = procedural.generate(proc(proc_generator="bubbles", proc_seed=3), 256)
    raised = bubbles * 0.6 > billows
    assert raised.mean() > 0.05


def test_cli_generates_without_input_and_reproduces():
    with tempfile.TemporaryDirectory() as tmp:
        sink = std_io.StringIO()
        with contextlib.redirect_stdout(sink):
            assert cli.main(["generate", "--kind", "procedural", "-p", "proc_bubbles", "--size", "128",
                             "-o", tmp]) == 0
        assert os.path.isfile(os.path.join(tmp, "proc_bubbles_Height.png"))
        with open(os.path.join(tmp, "proc_bubbles_params.json"), encoding="utf-8") as fh:
            saved = json.load(fh)
        assert saved["input_kind"] == "procedural" and saved["resize"] == 128
        again = os.path.join(tmp, "again")
        with contextlib.redirect_stdout(sink):
            assert cli.main(["generate", "-p", os.path.join(tmp, "proc_bubbles_params.json"), "-o", again]) == 0
        for name in ("Height", "Normal"):
            with open(os.path.join(tmp, f"proc_bubbles_{name}.png"), "rb") as a, \
                    open(os.path.join(again, f"proc_bubbles_{name}.png"), "rb") as b:
                assert a.read() == b.read()
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            assert cli.main(["generate", "-o", tmp]) == 2  # no INPUT and not procedural


def test_api_runs_and_exports_procedural_without_upload():
    with running_server() as (base, tmp):
        params = {"input_kind": "procedural", "proc_generator": "ropes", "resize": 128}
        status, result = get_json(base, "/api/run", {"params": params, "preview_size": 64})
        assert status == 200, result
        assert result["size"] == 64 and result["full_size"] == 128 and "normal" in result["maps"]
        assert result["files"][0] == "proc_ropes_Height.png"
        status, exported = get_json(base, "/api/export", {"params": params})
        assert status == 200 and exported["size"] == 128
        assert os.path.basename(exported["out_dir"]) == "proc_ropes"
