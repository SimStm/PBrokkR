"""16-bit input precision, the 8-bit height warning, height_dequantize_blur, the manifest and the $output notes."""
import contextlib
import io as std_io
import json
import os
import struct
import sys
import tempfile
import zlib

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import cli, derive, diagnostics, io, params, pipeline, png16, synthetic  # noqa: E402
from pbrgen.params import Params  # noqa: E402


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = np.abs(p - a), np.abs(p - b), np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))


def write_filtered_png16(path, array, filters):
    """A 16-bit PNG whose rows use the given filter types (0..4), as Photoshop or libpng would write them."""
    channels = 1 if array.ndim == 2 else array.shape[-1]
    height, width = array.shape[:2]
    bpp = 2 * channels
    raw = array.astype(">u2").reshape(height, width * channels).view(np.uint8).astype(np.int16)
    left = np.zeros_like(raw)
    left[:, bpp:] = raw[:, :-bpp]
    up = np.zeros_like(raw)
    up[1:] = raw[:-1]
    up_left = np.zeros_like(raw)
    up_left[1:, bpp:] = raw[:-1, :-bpp]
    predictors = {0: np.zeros_like(raw), 1: left, 2: up, 3: (left + up) >> 1, 4: _paeth(left, up, up_left)}
    body = b"".join(bytes([f]) + ((raw[y] - predictors[f][y]) & 0xFF).astype(np.uint8).tobytes()
                    for y, f in enumerate(filters))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    colour_type = {1: 0, 2: 4, 3: 2, 4: 6}[channels]
    with open(path, "wb") as fh:
        fh.write(png16.SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 16, colour_type, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(body)) + chunk(b"IEND", b""))


def _random16(shape, seed=3):
    return np.random.default_rng(seed).integers(0, 65536, size=shape, dtype=np.uint16)


# ---------------------------------------------------------------------------------------------------------------
# 16-bit inputs keep their precision

def test_16bit_grey_png_loads_at_full_precision():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "g16.png")
        ramp = np.linspace(0.0, 1.0, 256 * 256, dtype=np.float64).reshape(256, 256)
        io.save_png(path, ramp, 16)
        loaded = io.load_image(path)
        assert loaded.ndim == 2 and loaded.dtype == np.float32
        assert np.abs(loaded - ramp).max() <= 0.6 / 65535.0
        assert diagnostics.quantization(loaded)[0] > 60000  # not 256 levels


@pytest.mark.parametrize("channels", [3, 4])
def test_16bit_colour_png_loads_at_full_precision(channels):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "c16.png")
        data = _random16((48, 40, channels))
        png16.write_png16(path, data)
        loaded = io.load_image(path)
        assert loaded.shape == (48, 40, channels)
        assert np.array_equal(np.round(loaded * 65535.0).astype(np.uint16), data)
        # Pillow alone would have truncated it: the low byte matters.
        assert len(np.unique(np.round(loaded * 65535.0).astype(np.uint16) & 0xFF)) > 200


@pytest.mark.parametrize("channels", [1, 2, 3, 4])
def test_png16_decoder_undoes_every_filter_type(channels):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "f16.png")
        shape = (37, 29) if channels == 1 else (37, 29, channels)
        data = _random16(shape, seed=channels)
        filters = [y % 5 for y in range(37)]  # None, Sub, Up, Average, Paeth, ...
        write_filtered_png16(path, data, filters)
        assert np.array_equal(png16.read_png16(path), data)
        write_filtered_png16(path, data, [y % 3 for y in range(37)])  # the row-by-row path
        assert np.array_equal(png16.read_png16(path), data)


def test_16bit_grey_alpha_png_loads_the_grey():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "la16.png")
        data = _random16((16, 16, 2))
        png16.write_png16(path, data)
        loaded = io.load_image(path)
        assert loaded.shape == (16, 16)
        assert np.array_equal(np.round(loaded * 65535.0).astype(np.uint16), data[..., 0])


def test_16bit_normal_map_input_runs():
    with tempfile.TemporaryDirectory() as tmp:
        height = synthetic.bumps_and_noise(64, seed=2)
        normal = derive.normal_map(height, 4.0)
        path = os.path.join(tmp, "n16.png")
        png16.write_png16(path, np.round(normal * 65535.0).astype(np.uint16))
        maps = pipeline.run(Params(input_kind="normal", seam_mode="none"), path)
        assert maps["height"].shape == (64, 64) and np.isfinite(maps["height"]).all()


# ---------------------------------------------------------------------------------------------------------------
# 8-bit height warning and height_dequantize_blur

def _ramp(size=128):
    """A gentle slope with bumps: an 8-bit copy of it breaks into wide terraces."""
    y, x = np.mgrid[0:size, 0:size] / float(size)
    return (0.5 + 0.25 * np.sin(2 * np.pi * x) * np.cos(2 * np.pi * y)).astype(np.float32)


def test_8bit_height_warns_with_a_suggestion():
    eight_bit = np.round(_ramp() * 255.0) / 255.0
    warnings = []
    pipeline.run_array(Params(), eight_bit.astype(np.float32), warnings=warnings)
    assert len(warnings) == 1 and warnings[0]["code"] == "height_8bit"
    assert warnings[0]["levels"] <= 256
    assert 0 < warnings[0]["suggest"]["height_dequantize_blur"] <= 8.0
    assert "height_dequantize_blur" in warnings[0]["message"]


def test_no_warning_for_16bit_photo_or_treated_heights():
    for image, p in ((_ramp(), Params()),  # 16-bit (float) source
                     (np.round(_ramp() * 255.0) / 255.0, Params(height_dequantize_blur=8.0)),  # 1 px at 128
                     (np.round(_ramp() * 255.0) / 255.0, Params(reference_size=0, height_blur=1.0)),
                     (np.round(_ramp() * 255.0) / 255.0, Params(normal_enabled=False, curvature_enabled=False,
                                                                cavity_enabled=False, roughness_enabled=False,
                                                                pack_enabled=False))):
        warnings = []
        pipeline.run_array(p, np.asarray(image, dtype=np.float32), warnings=warnings)
        assert warnings == [], p
    photo = np.dstack([np.round(_ramp() * 255.0) / 255.0] * 3).astype(np.float32)
    warnings = []
    pipeline.run_array(Params(input_kind="photo"), photo, warnings=warnings)
    assert warnings == []


def test_cli_prints_the_8bit_warning_on_stderr():
    with tempfile.TemporaryDirectory() as tmp:
        source = os.path.join(tmp, "ramp8.png")
        io.save_png(source, _ramp(), 8)
        out, err = std_io.StringIO(), std_io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(["generate", source, "-o", os.path.join(tmp, "out")])
        assert code == 0
        assert "warning: ramp8.png:" in err.getvalue() and "height_dequantize_blur=" in err.getvalue()
        err = std_io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            cli.main(["generate", source, "-o", os.path.join(tmp, "out2"), "--set", "height_dequantize_blur=8"])
        assert "warning" not in err.getvalue()


def test_dequantize_blur_removes_terraces_from_the_normal():
    eight_bit = (np.round(_ramp(256) * 255.0) / 255.0).astype(np.float32)
    error = {}
    for blur in (0.0, 1.5):
        p = Params(reference_size=0, normal_strength=8.0, height_dequantize_blur=blur)
        # Compare with the same run on the float source: what is left is the quantisation error alone.
        error[blur] = np.abs(pipeline.run_array(p, eight_bit)["normal"] - pipeline.run_array(p, _ramp(256))["normal"])
    assert error[1.5].max() < 0.5 * error[0.0].max()
    assert error[1.5].mean() < 0.5 * error[0.0].mean()


# ---------------------------------------------------------------------------------------------------------------
# Manifest, $output notes, normal suffix

def test_manifest_and_params_notes_describe_every_file():
    with tempfile.TemporaryDirectory() as tmp:
        p = Params(output_prefix="Rock", albedo_enabled=True, input_kind="photo", smoothness_enabled=True)
        photo = np.random.default_rng(4).random((64, 64, 3)).astype(np.float32)
        written = pipeline.export(pipeline.run_array(p, photo), tmp, p)
        with open(written["manifest"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["profile"] == "standalone" and manifest["normal_convention"] == "opengl"
        files = {row["map"]: row for row in manifest["files"]}
        assert set(files) == set(written) - {"manifest", "params", "notes"}
        for name, row in files.items():
            assert os.path.isfile(os.path.join(tmp, row["file"])) and os.sep not in row["file"]
            assert row["color_space"] == ("sRGB" if name == "albedo" else "linear")
        assert files["height"]["bit_depth"] == 16 and files["normal"]["bit_depth"] == 8
        assert files["normal"]["normal_convention"] == "opengl" and files["normal"]["green"].startswith("+Y")
        assert files["packed"]["channels"] == {"R": "metallic", "G": "ao", "B": "1", "A": "1-roughness"}
        with open(written["params"], encoding="utf-8") as fh:
            saved = json.load(fh)
        assert saved["$output"]["normal_convention"].startswith("opengl")
        assert saved["$output"]["manifest"] == "Rock_manifest.json"
        assert params.load_json(written["params"]) == p  # still a preset


def test_normal_suffix_convention_names_the_file():
    height = synthetic.bumps_and_noise(32, seed=1)
    with tempfile.TemporaryDirectory() as tmp:
        for convention, suffix in (("opengl", "Normal_GL"), ("directx", "Normal_DX")):
            p = Params(output_prefix="T", normal_convention=convention, normal_suffix_convention=True)
            written = pipeline.write_outputs(pipeline.run_array(p, height), tmp, p)
            assert os.path.basename(written["normal"]) == f"T_{suffix}.png"
        p = Params(output_prefix="T")
        assert os.path.basename(pipeline.write_outputs(pipeline.run_array(p, height), tmp, p)["normal"]) \
            == "T_Normal.png"
