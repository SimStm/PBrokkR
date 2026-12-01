"""Photo -> height lessons from the AWP foam work: periodic seams, tanh normalisation, low cut, flatten fit."""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from pbrgen import filters, height_from_photo, pipeline, seamless  # noqa: E402
from pbrgen.params import Params  # noqa: E402


def half_offset_correlation(a):
    """Correlation of an image with itself rolled by half a tile: duplicated content (offset_blend) spikes it."""
    b = np.roll(np.roll(a, a.shape[0] // 2, axis=0), a.shape[1] // 2, axis=1)
    a, b = a - a.mean(), b - b.mean()
    return float((a * b).mean() / (a.std() * b.std()))


def normal_seam(normal):
    return max(filters.seam_ratio(normal[..., 0]), filters.seam_ratio(normal[..., 1]))


def non_tiling_photo(size=192, seed=4):
    """A crop of a larger periodic texture with a light gradient: neither the values nor the slopes wrap."""
    # Grain (sigma 1.5) plus lumps (sigma 6), like the rock and foam photos: those measured seam ratios of the
    # normal of 0.85 and 1.09 with periodic, and so does this stand-in (a smooth synthetic would exaggerate the kink).
    rng = np.random.default_rng(seed)
    n = 2 * size
    texture = (filters.gaussian_blur(rng.standard_normal((n, n)).astype(np.float32), 1.5)
               + 3.0 * filters.gaussian_blur(rng.standard_normal((n, n)).astype(np.float32), 6.0))
    crop = texture[17:17 + size, 41:41 + size]
    crop = (crop - crop.mean()) / crop.std()
    y, x = np.mgrid[0:size, 0:size] / float(size)
    lit = np.clip(0.45 + 0.12 * crop * (0.75 + 0.5 * x) + 0.1 * x, 0.0, 1.0)
    return np.dstack([lit, lit * 0.95, lit * 0.9]).astype(np.float32)


def test_tanh_normalisation_keeps_the_order_and_leaves_no_plateau():
    rng = np.random.default_rng(1)
    raw = (rng.standard_normal((128, 128)) ** 3).astype(np.float32)  # heavy tails: percentile would clip
    soft = filters.soft_normalize(raw, 1.8)
    order = np.argsort(raw.ravel(), kind="stable")
    assert np.all(np.diff(soft.ravel()[order]) >= 0)  # monotonic: the order of heights is kept
    assert soft.min() == 0.0 and soft.max() == 1.0
    extremes = np.mean((soft <= 1.0 / 65535.0) | (soft >= 1.0 - 1.0 / 65535.0))
    assert extremes < 0.01
    clipped = filters.normalize(raw, 0.5, 99.5)
    assert np.mean((clipped <= 0.0) | (clipped >= 1.0)) >= 0.009  # what tanh avoids: 1 % flat plates
    height = pipeline.make_height(raw, Params(height_normalize="tanh"))
    assert np.allclose(height, soft, atol=1e-6)


def test_periodic_photo_seam_is_about_one_without_duplicated_content():
    photo = non_tiling_photo()
    result = {}
    for mode in ("none", "periodic", "offset_blend"):
        maps = pipeline.run_array(Params(input_kind="photo", seam_mode=mode, height_normalize="tanh"), photo)
        result[mode] = (normal_seam(maps["normal"]), half_offset_correlation(maps["height"]))
    assert result["none"][0] > 1.3
    assert result["periodic"][0] < 1.15
    # No half-offset spike: the periodic pass keeps the image's own self-similarity, offset_blend copies it.
    assert result["periodic"][1] < result["none"][1] + 0.05
    assert result["offset_blend"][1] > result["none"][1] + 0.3


def test_periodic_blend_fixes_a_raw_height_seam_with_little_duplication():
    height = non_tiling_photo()[..., 0]
    result = {}
    for mode in ("none", "periodic", "periodic_blend", "offset_blend"):
        maps = pipeline.run_array(Params(seam_mode=mode, reference_size=0, normal_strength=8.0), height)
        result[mode] = (normal_seam(maps["normal"]), half_offset_correlation(maps["height"]))
    assert result["periodic_blend"][0] < result["periodic"][0] < result["none"][0]
    assert result["periodic_blend"][0] < 1.2
    assert result["periodic_blend"][1] < 0.2  # only fine detail, in a narrow band, is shared
    assert result["offset_blend"][1] > result["periodic_blend"][1] + 0.3


def test_low_cut_removes_a_planted_low_frequency_sinusoid():
    size = 256
    y, x = np.mgrid[0:size, 0:size] / float(size)
    swirl = 0.3 * np.sin(2 * np.pi * x) * np.cos(2 * np.pi * 2 * y)
    detail = filters.high_pass(np.random.default_rng(3).standard_normal((size, size)).astype(np.float32), 2.0) * 0.1
    image = (0.5 + swirl + detail).astype(np.float32)
    out = filters.low_cut(image, 8.0)  # cut-off wavelength 2 pi sigma = 50 px: the swirl (114 px) goes, the detail stays

    def component(a, b):
        return float(((a - a.mean()) * (b - b.mean())).mean() / (b.std() ** 2))

    assert abs(component(out, swirl)) < 0.05      # the swirl is gone
    assert component(out, detail) > 0.95          # the detail stays at full strength
    assert abs(out.mean() - image.mean()) < 1e-4
    assert filters.low_cut(image, 0) is image


def test_flatten_fit_removes_a_light_gradient_and_keeps_the_mean():
    photo = non_tiling_photo()
    size = photo.shape[0]
    y, x = np.mgrid[0:size, 0:size] / float(size)
    lit = np.clip(photo * np.exp(0.8 * (x - 0.5) + 0.3 * (y - 0.5))[..., None], 0.0, 1.0).astype(np.float32)
    flat = height_from_photo.flatten_fit(lit, "plane")

    def slope(image):
        log_l = np.log(image[..., 1] + 1e-3)
        return np.polyfit(x.ravel(), log_l.ravel(), 1)[0]

    # The crop has its own slope; the planted 0.8 comes on top, and the fit takes the whole ramp out.
    assert abs(slope(flat)) < 0.25 * abs(slope(lit))
    assert abs(flat.mean() - lit.mean()) < 0.05
    assert height_from_photo.flatten_fit(lit, "blur") is lit
    maps = pipeline.run_array(Params(input_kind="photo", photo_flatten_mode="poly2", seam_mode="periodic"), lit)
    assert np.isfinite(maps["height"]).all()


def test_seamless_periodic_blend_tiles_and_keeps_the_smooth_part():
    image = non_tiling_photo()[..., 0]
    out = seamless.make_seamless(image, "periodic_blend", detail_sigma=4.0, detail_width=0.05)
    assert filters.seam_ratio(out) < 1.3
    smooth = filters.gaussian_blur(seamless.periodic(image), 4.0)
    assert np.allclose(filters.gaussian_blur(out, 4.0)[48:-48, 48:-48], smooth[48:-48, 48:-48], atol=0.02)
