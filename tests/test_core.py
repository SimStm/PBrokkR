"""Core tests. Run with `python -m pytest` or `python tests/test_core.py`."""
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pbrgen import derive, filters, io, params, pipeline, synthetic  # noqa: E402

SIZE = 128


def _sine(axis, size=SIZE):
    """One full sine period along axis 1 (x, columns) or 0 (rows): periodic, so it tiles."""
    t = np.arange(size, dtype=np.float32) / size
    wave = 0.5 + 0.5 * np.sin(2.0 * np.pi * t)
    return np.tile(wave[None, :], (size, 1)) if axis == 1 else np.tile(wave[:, None], (1, size))


def test_flat_normal_points_up():
    for convention in ("opengl", "directx"):
        for method in ("sobel", "central"):
            n = derive.normal_map(np.full((SIZE, SIZE), 0.3, np.float32), 10.0, convention, method)
            assert np.allclose(n, [0.5, 0.5, 1.0], atol=1e-6), (convention, method)


def test_slope_direction_x():
    # Height rising to the right at column 0 (sin' > 0): the surface faces left, so red < 0.5.
    n = derive.normal_map(_sine(axis=1), 8.0, "opengl")
    assert n[SIZE // 2, 0, 0] < 0.5
    assert n[SIZE // 2, SIZE // 2, 0] > 0.5  # falling at the middle: faces right
    # X does not depend on the convention.
    assert np.allclose(n[..., 0], derive.normal_map(_sine(axis=1), 8.0, "directx")[..., 0])


def test_slope_direction_y_opengl_vs_directx():
    # Height rising downwards (towards higher rows) at row 0. Texture v points up, so the surface rises towards -v
    # and faces +v: OpenGL green > 0.5, DirectX green < 0.5.
    height = _sine(axis=0)
    gl = derive.normal_map(height, 8.0, "opengl")
    dx = derive.normal_map(height, 8.0, "directx")
    assert gl[0, SIZE // 2, 1] > 0.5
    assert dx[0, SIZE // 2, 1] < 0.5
    assert np.allclose(gl[..., 1], 1.0 - dx[..., 1], atol=1e-6)
    assert np.allclose(gl[..., 0], 0.5, atol=1e-6)


def test_dome_lit_from_top_in_opengl():
    # The upper half of a bump faces up (+v): green above 0.5 there in OpenGL.
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    dome = np.exp(-((x - SIZE / 2) ** 2 + (y - SIZE / 2) ** 2) / (2 * 12.0 ** 2))
    n = derive.normal_map(dome, 8.0, "opengl")
    assert n[SIZE // 2 - 10, SIZE // 2, 1] > 0.51
    assert n[SIZE // 2 + 10, SIZE // 2, 1] < 0.49


def test_ao_of_flat_is_one():
    ao = derive.ambient_occlusion(np.full((SIZE, SIZE), 0.7, np.float32), (2.0, 6.0, 16.0), 3.0)
    assert np.allclose(ao, 1.0, atol=1e-5)


def test_flat_curvature_and_cavity_are_neutral():
    flat = np.full((SIZE, SIZE), 0.4, np.float32)
    assert np.allclose(derive.curvature_map(flat), 0.5, atol=1e-5)
    assert np.allclose(derive.cavity_map(flat), 1.0, atol=1e-5)


def test_curvature_sign():
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    dome = np.exp(-((x - SIZE / 2) ** 2 + (y - SIZE / 2) ** 2) / (2 * 8.0 ** 2))
    assert derive.curvature_map(dome)[SIZE // 2, SIZE // 2] > 0.5      # top of a bump: convex
    assert derive.curvature_map(1.0 - dome)[SIZE // 2, SIZE // 2] < 0.5  # bottom of a pit: concave
    assert derive.cavity_map(1.0 - dome)[SIZE // 2, SIZE // 2] < 1.0


def test_filters_wrap_around():
    # A single hot pixel at the corner must spread to all four corners.
    image = np.zeros((SIZE, SIZE), np.float32)
    image[0, 0] = 1.0
    for blurred in (filters.gaussian_blur(image, 3.0), filters.box_blur(image, 2)):
        assert blurred[-1, -1] > 0 and blurred[0, -1] > 0 and blurred[-1, 0] > 0
        assert abs(blurred.sum() - 1.0) < 1e-4


def _seam_is_ordinary(channel):
    """The jump across the wrap-around seam is no larger than the largest jump between any two interior lines."""
    for axis in (0, 1):
        wrapped = np.concatenate([channel, np.take(channel, [0], axis=axis)], axis=axis)
        jumps = np.abs(np.diff(wrapped, axis=axis)).mean(axis=1 - axis)  # one mean jump per line pair
        if jumps[-1] > jumps[:-1].max() * 1.05 + 1e-6:
            return False
    return True


def test_outputs_tile_seamlessly():
    height = synthetic.bumps_and_noise(256, seed=3)
    assert filters.seam_ratio(height) < 2.0
    maps = pipeline.run_array(params.Params(mask_enabled=True), height)
    for name, array in maps.items():
        channels = [array] if array.ndim == 2 else [array[..., c] for c in range(array.shape[-1])]
        for index, channel in enumerate(channels):
            if channel.std() < 1e-6:
                continue  # constant channel
            assert _seam_is_ordinary(channel), f"{name}[{index}] has a visible seam"
            if name != "mask":  # a near-binary mask makes the mean-based ratio noisy
                assert filters.seam_ratio(channel) < 2.0, f"{name}[{index}] seam ratio"


def test_non_tiling_input_has_visible_seam():
    # Sanity check of the seam metric itself: a ramp does not tile.
    ramp = np.tile(np.linspace(0, 1, SIZE, dtype=np.float32)[None, :], (SIZE, 1))
    assert filters.seam_ratio(ramp) > 10.0
    assert not _seam_is_ordinary(ramp)


def test_io_16bit_roundtrip():
    data = np.linspace(0, 1, 64 * 64, dtype=np.float32).reshape(64, 64)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "h16.png")
        io.save_png(path, data, bits=16)
        back = io.load_image(path)
        assert back.shape == data.shape
        assert np.abs(back - data).max() < 1.0 / 65535.0 + 1e-6
        rgb = np.dstack([data, 1 - data, data * 0.5])
        io.save_png(os.path.join(tmp, "rgb.png"), rgb)
        assert np.abs(io.load_image(os.path.join(tmp, "rgb.png")) - rgb).max() < 1.0 / 255.0


def test_params_json_roundtrip_and_validation():
    p = params.Params(normal_strength=7.5, ao_radii=[1.0, 3.0], pack_b="mask")
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "preset.json")
        params.save_json(p, path)
        assert params.load_json(path) == p
    for bad in ({"not_a_key": 1}, {"normal_convention": "metal"}):
        try:
            params.Params.from_dict(bad)
        except (KeyError, ValueError):
            pass
        else:
            raise AssertionError(f"accepted {bad}")
    assert set(params.describe()) == set(params.Params().to_dict())


def test_pack_channels():
    h = synthetic.bumps_and_noise(64)
    maps = pipeline.run_array(params.Params(metallic=0.25), h)
    packed = maps["packed"]
    assert packed.shape == (64, 64, 4)
    assert np.allclose(packed[..., 0], 0.25)
    assert np.allclose(packed[..., 1], maps["ao"])
    assert np.allclose(packed[..., 2], 1.0)
    assert np.allclose(packed[..., 3], 1.0 - maps["roughness"])


def test_resolution_independent_strength():
    # The same shape at 2x the resolution gives (nearly) the same normals with the same parameters.
    small = synthetic.bumps_and_noise(128, noise_amount=0.0, seed=5)
    large = np.repeat(np.repeat(small, 2, axis=0), 2, axis=1)
    large = filters.gaussian_blur(large, 1.0)
    n_small = derive.normal_map(small, 4.0)
    n_large = derive.normal_map(large, 4.0)[::2, ::2]
    assert np.abs(n_small - n_large).mean() < 0.02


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
