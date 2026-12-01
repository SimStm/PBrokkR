"""Round 3, step 4: tone and slope maps, physical scale, the two-channel pack and EXR heights."""
import json
import os
import struct
import sys
import tempfile

import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import exr, filters, io, pipeline, png16, synthetic  # noqa: E402
from pbrgen.params import Params  # noqa: E402


def sine_height(size=256, cycles=1):
    x = np.arange(size, dtype=np.float64) / size
    row = 0.5 + 0.25 * np.sin(2 * np.pi * cycles * x)
    return np.tile(row, (size, 1)).astype(np.float32)


def _manifest(written):
    with open(written["manifest"], encoding="utf-8") as fh:
        manifest = json.load(fh)
    return {row["map"]: row for row in manifest["files"]}, manifest


# ---------------------------------------------------------------------------------------------------------------
# EXR

def test_exr_round_trip_and_header():
    height = synthetic.bumps_and_noise(96, seed=2)[:80]  # not square: width and height must not swap
    with tempfile.TemporaryDirectory() as tmp:
        for pixel, compression in (("float", "zip"), ("float", "none"), ("half", "zip")):
            path = os.path.join(tmp, f"h_{pixel}_{compression}.exr")
            exr.write_exr(path, height, pixel, compression)
            back = exr.read_exr(path)
            assert back.shape == height.shape
            tolerance = 0.0 if pixel == "float" else 2.0 ** -11  # half: 11-bit mantissa on [0, 1]
            assert np.abs(back - height).max() <= tolerance, (pixel, compression)
            with open(path, "rb") as fh:
                data = fh.read()
            assert data[:4] == b"\x76\x2f\x31\x01" and struct.unpack("<i", data[4:8])[0] == 2
            attributes, _ = exr.read_header(data)
            assert exr.channels_of(attributes["channels"][1]) == [("R", 2 if pixel == "float" else 1)]
            assert struct.unpack("<iiii", attributes["dataWindow"][1]) == (0, 0, 95, 79)
            assert attributes["displayWindow"] == attributes["dataWindow"]
            assert attributes["compression"][1] == bytes([3 if compression == "zip" else 0])
            for name in ("lineOrder", "pixelAspectRatio", "screenWindowCenter", "screenWindowWidth"):
                assert name in attributes


def test_height_format_exr_and_the_godot_profile():
    height = synthetic.bumps_and_noise(64, seed=3)
    with tempfile.TemporaryDirectory() as tmp:
        p = Params(output_prefix="H", height_format="exr_half")
        written = pipeline.write_outputs(pipeline.run_array(p, height), tmp, p)
        assert written["height"].endswith("H_Height.exr")
        rows, _ = _manifest(written)
        assert rows["height"]["bit_depth"] == 16 and "OpenEXR half" in rows["height"]["format"]
        maps = pipeline.run_array(p, height)
        assert np.abs(exr.read_exr(written["height"]) - maps["height"]).max() <= 2.0 ** -11
        g = Params(output_prefix="G", export_profile="godot")
        written = pipeline.write_outputs(pipeline.run_array(g, height), tmp, g)
        assert written["height"].endswith("G_height.exr")
        assert np.array_equal(exr.read_exr(written["height"]), pipeline.run_array(g, height)["height"])


# ---------------------------------------------------------------------------------------------------------------
# Tone

def test_tone_is_band_limited_tileable_and_written():
    rng = np.random.default_rng(5)
    photo = np.dstack([filters.gaussian_blur(rng.random((192, 192)).astype(np.float32), 3.0)] * 3)
    photo = np.clip((photo - photo.mean()) * 6 + 0.5, 0, 1).astype(np.float32)
    p = Params(input_kind="photo", tone_enabled=True, reference_size=0)
    maps = pipeline.run_array(p, photo)
    tone = maps["tone"]
    assert tone.shape == (192, 192) and tone.min() >= 0.0 and tone.max() <= 1.0
    assert filters.seam_ratio(tone) < 1.3  # a tileable input gives a tileable tone
    # No large blotches: almost nothing of the tone survives a 32 px blur.
    assert filters.gaussian_blur(tone, 32.0).std() < 0.2 * tone.std()
    assert "tone" not in pipeline.run_array(Params(input_kind="photo"), photo)


# ---------------------------------------------------------------------------------------------------------------
# Slope and physical scale

def test_slope_map_decodes_to_the_analytic_slope():
    height = sine_height(256)
    with tempfile.TemporaryDirectory() as tmp:
        p = Params(output_prefix="S", slope_enabled=True, slope_pack_height=True, height_normalize="none",
                   normal_method="central")
        written = pipeline.write_outputs(pipeline.run_array(p, height), tmp, p)
        rows, _ = _manifest(written)
        assert rows["slope"]["bit_depth"] == 16 and rows["slope"]["channels"]["R"] == "dH/dx"
        scale = rows["slope"]["slope_scale"]
        assert png16.needs_own_decoder(written["slope"])  # 16-bit RGB on disk
        slope = io.load_image(written["slope"])
        decoded = (slope[..., 0] * 2.0 - 1.0) * scale
        x = np.arange(256) / 256.0
        analytic = 0.25 * 2 * np.pi * np.cos(2 * np.pi * x)  # dH/dx in height units per tile
        assert np.abs(decoded[100] - analytic).max() < 0.01 * np.abs(analytic).max()
        assert np.abs(slope[..., 1] - 0.5).max() < 1e-4  # no slope along v
        assert scale == 1.6  # 1.5708 rounded up to two significant figures
        packed = io.load_image(written["slope_height"])
        assert packed.shape[-1] == 4 and np.allclose(packed[..., 2], packed[..., 3])
        assert np.abs(packed[..., 2] - height).max() < 1e-4


def test_physical_scale_drives_normal_and_slope():
    height = sine_height(128)
    base = dict(height_normalize="none", normal_method="central")
    one = Params(tile_size_m=1.0, height_range_m=0.05, **base)
    two = Params(tile_size_m=2.0, height_range_m=0.05, **base)
    assert one.effective_normal_strength(128) == 0.05 / 1.0 * 1024
    n1 = pipeline.run_array(one, height)["normal"]
    n2 = pipeline.run_array(two, height)["normal"]
    tilt = lambda n: float(np.abs(n[..., 0] - 0.5).max())
    assert tilt(n1) > 1.8 * tilt(n2)  # the same real height on a tile twice as large is half as steep
    # The physical normal is the plain one at the derived strength, and normal_strength no longer matters.
    plain = pipeline.run_array(Params(normal_strength=0.05 * 1024, **base), height)["normal"]
    assert np.allclose(n1, plain)
    assert np.allclose(pipeline.run_array(Params(tile_size_m=1.0, height_range_m=0.05, normal_strength=99.0,
                                                 **base), height)["normal"], n1)
    # Slopes in metres per metre: 0.05 m * 2 pi * 0.25 / 1 m at most.
    with tempfile.TemporaryDirectory() as tmp:
        p = Params(output_prefix="P", slope_enabled=True, tile_size_m=1.0, height_range_m=0.05, **base)
        written = pipeline.write_outputs(pipeline.run_array(p, height), tmp, p)
        rows, manifest = _manifest(written)
        assert manifest["physical_scale"]["normal_strength_effective"] == 51.2
        assert rows["slope"]["slope_units"] == "metres per metre"
        decoded = (io.load_image(written["slope"])[..., 0] * 2.0 - 1.0) * rows["slope"]["slope_scale"]
        assert abs(np.abs(decoded).max() - 0.05 * 2 * np.pi * 0.25) < 0.002


# ---------------------------------------------------------------------------------------------------------------
# Two-channel pack

def test_rg_pack_is_two_channels_for_bc5():
    rng = np.random.default_rng(6)
    photo = np.dstack([filters.gaussian_blur(rng.random((64, 64)).astype(np.float32), 2.0)] * 3).astype(np.float32)
    with tempfile.TemporaryDirectory() as tmp:
        p = Params(output_prefix="D", input_kind="photo", pack_channels="rg", pack_r="ao", pack_g="tone",
                   pack_suffix="Detail")
        maps = pipeline.run_array(p, photo)
        assert "tone" not in maps and maps["packed"].shape == (64, 64, 3)  # tone computed for the pack only
        written = pipeline.write_outputs(maps, tmp, p)
        data = io.load_image(written["packed"])
        assert data.shape == (64, 64, 3) and data[..., 2].max() == 0.0
        assert np.allclose(data[..., 0], maps["packed"][..., 0], atol=0.6 / 255)
        rows, _ = _manifest(written)
        assert rows["packed"]["channels"] == {"R": "ao", "G": "tone", "B": "0"}
        assert "BC5" in rows["packed"]["import"]["compression"]
