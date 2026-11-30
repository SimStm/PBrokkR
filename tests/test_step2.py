"""Step 2 tests: seamless input, height from a photo, height from a normal map.

Run with `python -m pytest` or `python tests/test_step2.py`.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pbrgen import derive, filters, height_from_photo, params, pipeline, seamless, synthetic  # noqa: E402

SIZE = 256


def _seam_is_ordinary(channel):
    """The jump across the wrap-around seam is no larger than the largest jump between two interior lines."""
    for axis in (0, 1):
        wrapped = np.concatenate([channel, np.take(channel, [0], axis=axis)], axis=axis)
        jumps = np.abs(np.diff(wrapped, axis=axis)).mean(axis=1 - axis)
        if jumps[-1] > jumps[:-1].max() * 1.05 + 1e-6:
            return False
    return True


def _corr(a, b):
    a, b = a.ravel() - a.mean(), b.ravel() - b.mean()
    return float((a @ b) / np.sqrt((a @ a) * (b @ b)))


def _photo_like(size=SIZE, seed=2):
    """Non-tiling: band-limited noise (not periodic: cut from a larger field) plus a lighting gradient."""
    rng = np.random.default_rng(seed)
    field = filters.gaussian_blur(rng.standard_normal((size * 2, size * 2)).astype(np.float32), 4.0)
    patch = field[size // 3:size // 3 + size, size // 5:size // 5 + size]
    patch = (patch - patch.mean()) / patch.std() * 0.12 + 0.5
    ramp = np.linspace(-0.15, 0.15, size, dtype=np.float32)
    return np.clip(patch + ramp[None, :] + 0.5 * ramp[:, None], 0.0, 1.0)


def test_seamless_modes_remove_the_seam():
    ramp = np.tile(np.linspace(0, 1, SIZE, dtype=np.float32)[None, :], (SIZE, 1))
    photo = _photo_like()
    assert not _seam_is_ordinary(ramp) and not _seam_is_ordinary(photo)
    for mode in ("offset_blend", "histogram_preserving", "periodic", "mirror"):
        for image in (ramp, photo):
            out = seamless.make_seamless(image, mode, 0.25, 1.0)
            assert out.shape == image.shape
            if mode == "periodic" and image is ramp:
                assert out.std() < 0.01  # a ramp is all "smooth component": periodic removes it entirely
                continue
            assert _seam_is_ordinary(out), mode
            if mode != "histogram_preserving":  # rank-mapping a ramp makes steps; the mean ratio gets noisy
                assert filters.seam_ratio(out) < 1.5, (mode, filters.seam_ratio(out))


def test_seamless_preserves_mean_and_histogram():
    photo = _photo_like()
    for mode in ("offset_blend", "histogram_preserving", "periodic"):
        assert abs(seamless.make_seamless(photo, mode).mean() - photo.mean()) < 0.01, mode
    # Variance-preserving blend keeps the contrast; a plain linear blend would lose it in the band.
    assert seamless.offset_blend(photo).std() > 0.9 * photo.std()
    # Histogram-preserving gives back exactly the source values.
    out = seamless.histogram_preserving(photo)
    assert np.array_equal(np.sort(out.ravel()), np.sort(photo.ravel()))


def test_seamless_width_zero_is_identity():
    photo = _photo_like()
    assert np.allclose(seamless.offset_blend(photo, 0.0), photo, atol=1e-6)
    assert np.allclose(seamless.make_seamless(photo, "none"), photo)
    rgb = np.dstack([photo, photo * 0.5, 1 - photo])
    assert np.allclose(seamless.offset_blend(rgb, 0.0), rgb, atol=1e-6)


def test_blend_mask_shape():
    mask = seamless.blend_mask((64, 64), 0.25, 1.0)
    assert mask[0, 0] < 0.01 and mask[32, 32] == 1.0 and mask.min() >= 0 and mask.max() <= 1
    hard = seamless.blend_mask((64, 64), 0.25, 0.0)
    assert set(np.unique(hard)) <= {0.0, 1.0}


def test_frankot_chellappa_recovers_height():
    height = synthetic.bumps_and_noise(SIZE, noise_amount=0.03, seed=4)
    for convention in ("opengl", "directx"):
        for method in ("central", "sobel"):
            normal = derive.normal_map(height, 6.0, convention, method, reference_size=0)
            recovered = height_from_photo.height_from_normal(normal, convention)
            c = _corr(recovered, height)
            assert c > 0.98, (convention, method, c)
    # Reading a map with the wrong convention gives a clearly wrong height.
    normal = derive.normal_map(height, 6.0, "opengl", reference_size=0)
    assert _corr(height_from_photo.height_from_normal(normal, "directx"), height) < 0.9


def test_photo_estimate_correlates_with_true_height():
    # A shaded "photo": crevices darker (occlusion), plus Lambert shading from above-left, plus a lighting gradient.
    height = synthetic.bumps_and_noise(SIZE, noise_amount=0.05, seed=6)
    n = derive.normal_map(height, 20.0, reference_size=0) * 2.0 - 1.0
    light = np.array([-0.4, 0.5, 0.77])
    lambert = np.clip(n @ (light / np.linalg.norm(light)), 0.0, 1.0)
    x = np.arange(SIZE) / SIZE
    lighting = 0.8 + 0.2 * np.sin(2 * np.pi * x)[None, :]
    photo = (0.25 + 0.5 * height + 0.25 * lambert) * lighting
    rgb = np.dstack([photo * 0.9, photo * 0.8, photo * 0.7]).astype(np.float32)
    raw = height_from_photo.height_from_photo(rgb, delight_sigma=64.0)
    assert _corr(raw, height) > 0.5, _corr(raw, height)
    # Inverted, the estimate is anti-correlated.
    inverted = pipeline.run_array(params.Params(input_kind="photo", height_invert=True), rgb)["height"]
    assert _corr(inverted, height) < -0.5


def test_band_weights_isolate_scales():
    t = np.arange(SIZE, dtype=np.float32) / SIZE
    micro = np.tile(np.sin(2 * np.pi * 80 * t)[None, :], (SIZE, 1))    # 3.2 px wavelength
    medium = np.tile(np.sin(2 * np.pi * 5 * t)[:, None], (1, SIZE))    # 51 px
    large = np.tile(np.sin(2 * np.pi * 1 * (t[None, :] + t[:, None])), (1, 1))  # 256 px, diagonal
    image = (0.5 + 0.06 * (micro + medium + large)).astype(np.float32)
    components = {"micro": micro, "medium": medium, "large": large}
    for group in ("micro", "medium", "large"):
        weights = {g: (1.0 if g == group else 0.0) for g in height_from_photo.BAND_GROUPS}
        raw = height_from_photo.height_from_photo(image, delight_sigma=0.0, weights=weights)
        for name, component in components.items():
            c = _corr(raw, component)
            if name == group:
                assert c > 0.9, (group, name, c)
            else:
                assert abs(c) < 0.25, (group, name, c)


def test_crevice_emphasis_deepens_dark_lines():
    image = np.full((SIZE, SIZE), 0.6, np.float32)
    image[:, 100:102] = 0.2  # a dark crack 2 px wide
    flat_weights = {"micro": 1.0, "fine": 1.0, "medium": 1.0, "large": 1.0}
    base = height_from_photo.height_from_photo(image, delight_sigma=0.0, weights=flat_weights)
    cracked = height_from_photo.height_from_photo(image, delight_sigma=0.0, weights=flat_weights,
                                                  crevice_strength=1.0, crevice_radius=3)
    depth = lambda h: h[:, 140].mean() - h[:, 100].mean()
    assert depth(cracked) > depth(base) > 0


def test_pipeline_input_kinds_tile():
    photo = _photo_like()
    rgb = np.dstack([photo, photo * 0.9, photo * 0.8]).astype(np.float32)
    cases = [
        params.Params(input_kind="photo", seam_mode="offset_blend", albedo_enabled=True),
        params.Params(input_kind="photo", seam_mode="histogram_preserving", seam_target="height"),
        params.Params(input_kind="height", seam_mode="mirror"),
    ]
    for p in cases:
        maps = pipeline.run_array(p, rgb if p.input_kind == "photo" else photo)
        for name, array in maps.items():
            channels = [array] if array.ndim == 2 else [array[..., c] for c in range(array.shape[-1])]
            for channel in channels:
                if channel.std() > 1e-6:
                    assert _seam_is_ordinary(channel), (p.seam_mode, name)
        if p.albedo_enabled:
            assert maps["albedo"].shape == rgb.shape
    # Normal-map input round trip through the pipeline.
    height = synthetic.bumps_and_noise(SIZE, seed=8)
    normal = derive.normal_map(height, 30.0)
    maps = pipeline.run_array(params.Params(input_kind="normal"), normal)
    assert _corr(maps["height"], height) > 0.97


def test_periodic_fixes_values_not_slopes():
    # Documented limitation: the periodic component is continuous across the seam, its slope is not, so a
    # normal map derived from it still shows the seam. Use offset_blend for heights.
    height = filters.normalize(seamless.periodic(_photo_like()))
    assert _seam_is_ordinary(height)
    assert not _seam_is_ordinary(derive.normal_map(height, 8.0)[..., 0])


def test_new_params_validate():
    for bad in ({"seam_mode": "magic"}, {"input_kind": "albedo"}, {"seam_blend_width": 0.7},
                {"photo_octaves": 0}, {"seam_target": "both"}):
        try:
            params.Params.from_dict(bad)
        except (KeyError, ValueError):
            continue
        raise AssertionError(f"accepted {bad}")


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
