"""Makes a non-tiling image tile.

Modes
  none                  unchanged.
  offset_blend          blends the image with a copy rolled by half a tile on both axes. A smooth mask hands over
                        to the copy along the edges of the original, where its seam is; the copy's own seam lands in
                        the middle, where the original is kept. The blend is variance-preserving (Heitz and Neyret
                        2018), so the mixed band keeps its contrast instead of turning into a washed-out cross.
  histogram_preserving  offset_blend done in a Gaussianised space and mapped back through the source histogram,
                        so the output has exactly the source's value distribution (no new greys in the band).
  periodic              periodic + smooth decomposition (Moisan 2011): removes only the smooth component caused by
                        mismatched edges (e.g. a lighting gradient). No visible blend and no duplicated content, but
                        structures that do not line up across the edge stay misaligned. Values become continuous,
                        slopes do not. On a photo source this is enough: the height estimate (bands of blurs)
                        smooths the kink, the derived normal's seam ratio is about 1 (the AWP foam recipe). On a
                        raw height the kink shows in the normal: use periodic_blend.
  periodic_blend        periodic, then the detail finer than detail_sigma (periodic minus its blur) goes through a
                        narrow offset_blend (detail_width); the smooth part is left as Moisan made it. Fixes the
                        slope kink of a raw height with little duplicated content (only fine detail, in a narrow
                        band). offset_blend, by contrast, duplicates whole shapes in a wide band (ghost clumps).
  mirror                reference only: the 2x2 mirrored tile resized back. Tiles by construction, shows symmetry.

Works on (H, W) and (H, W, C) float arrays; channels are processed independently.
"""
import numpy as np
from PIL import Image

from . import filters

MODES = ("none", "offset_blend", "histogram_preserving", "periodic", "periodic_blend", "mirror")


def _smoothstep(t):
    return t * t * (3.0 - 2.0 * t)


def blend_mask(shape, width, softness=1.0):
    """Weight of the original: 0 on the tile edges, 1 farther than `width` (fraction of the size, 0..0.5) from them.

    softness (0..1) is the share of the band that is a smooth ramp; 0 gives a hard switch at `width`.
    width 0 gives an all-ones mask (identity).
    """
    h, w = shape[:2]
    if width <= 0:
        return np.ones((h, w), dtype=np.float32)
    width = min(width, 0.5)
    ramp_start = width * (1.0 - np.clip(softness, 0.0, 1.0))

    def axis(n):
        t = (np.arange(n, dtype=np.float32) + 0.5) / n
        distance = np.minimum(t, 1.0 - t)  # 0 at the edge, 0.5 in the middle
        ramp = (distance - ramp_start) / max(width - ramp_start, 1e-6)
        return _smoothstep(np.clip(ramp, 0.0, 1.0))

    return np.minimum(axis(h)[:, None], axis(w)[None, :]).astype(np.float32)


def _half_roll(image):
    h, w = image.shape[:2]
    return np.roll(np.roll(image, h // 2, axis=0), w // 2, axis=1)


def offset_blend(image, width=0.25, softness=1.0):
    weight = blend_mask(image.shape, width, softness)
    if image.ndim == 3:
        weight = weight[..., None]
    shifted = _half_roll(image)
    mean = image.mean(axis=(0, 1))
    mixed = image * weight + shifted * (1.0 - weight)
    restore = 1.0 / np.sqrt(weight * weight + (1.0 - weight) * (1.0 - weight))
    return (mean + (mixed - mean) * restore).astype(np.float32)


def _inverse_normal_cdf(p):
    """Acklam's rational approximation of the standard normal quantile (relative error < 1.2e-9)."""
    a = (-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239e+00)
    b = (-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068155288572e+01)
    c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549671010998802e+00,
         4.374664141464968e+00, 2.938163982698783e+00)
    d = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00)
    p = np.clip(np.asarray(p, dtype=np.float64), 1e-12, 1.0 - 1e-12)
    out = np.empty_like(p)
    low, high = p < 0.02425, p > 1.0 - 0.02425
    mid = ~(low | high)
    q = np.sqrt(-2.0 * np.log(p[low]))
    out[low] = ((((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
                ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0))
    q = np.sqrt(-2.0 * np.log(1.0 - p[high]))
    out[high] = -((((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
                  ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0))
    q = p[mid] - 0.5
    r = q * q
    out[mid] = ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q /
                (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0))
    return out


def _histogram_preserving_channel(channel, width, softness):
    flat = channel.ravel()
    order = np.argsort(flat, kind="stable")
    ranks = np.empty(flat.size, dtype=np.float64)
    ranks[order] = (np.arange(flat.size) + 0.5) / flat.size
    gaussian = _inverse_normal_cdf(ranks).reshape(channel.shape).astype(np.float32)
    blended = offset_blend(gaussian, width, softness)
    # Map back: the k-th smallest blended value takes the k-th smallest source value.
    out = np.empty(flat.size, dtype=np.float32)
    out[np.argsort(blended.ravel(), kind="stable")] = flat[order]
    return out.reshape(channel.shape)


def histogram_preserving(image, width=0.25, softness=1.0):
    if image.ndim == 2:
        return _histogram_preserving_channel(image, width, softness)
    return np.stack([_histogram_preserving_channel(image[..., c], width, softness)
                     for c in range(image.shape[-1])], axis=-1)


def _periodic_channel(u):
    h, w = u.shape
    v = np.zeros_like(u, dtype=np.float64)
    v[0, :] += u[-1, :] - u[0, :]
    v[-1, :] += u[0, :] - u[-1, :]
    v[:, 0] += u[:, -1] - u[:, 0]
    v[:, -1] += u[:, 0] - u[:, -1]
    cy = 2.0 * np.cos(2.0 * np.pi * np.arange(h) / h)[:, None]
    cx = 2.0 * np.cos(2.0 * np.pi * np.arange(w) / w)[None, :]
    denominator = cx + cy - 4.0
    denominator[0, 0] = 1.0
    smooth_hat = np.fft.fft2(v) / denominator
    smooth_hat[0, 0] = 0.0
    return (u - np.real(np.fft.ifft2(smooth_hat))).astype(np.float32)


def periodic(image):
    if image.ndim == 2:
        return _periodic_channel(image)
    return np.stack([_periodic_channel(image[..., c]) for c in range(image.shape[-1])], axis=-1)


def periodic_blend(image, detail_sigma=4.0, detail_width=0.05, softness=1.0):
    """Moisan's periodic part, with only its fine detail (finer than detail_sigma px) blended across the edges."""
    base = periodic(image)
    smooth = filters.gaussian_blur(base, detail_sigma)
    return (smooth + offset_blend(base - smooth, detail_width, softness)).astype(np.float32)


def mirror(image):
    h, w = image.shape[:2]
    top = np.concatenate([image, image[:, ::-1]], axis=1)
    tiled = np.concatenate([top, top[::-1]], axis=0)
    channels = [tiled] if tiled.ndim == 2 else [tiled[..., c] for c in range(tiled.shape[-1])]
    out = [np.asarray(Image.fromarray(c.astype(np.float32), "F").resize((w, h), Image.LANCZOS)) for c in channels]
    return (out[0] if tiled.ndim == 2 else np.stack(out, axis=-1)).astype(np.float32)


def make_seamless(image, mode="offset_blend", width=0.25, softness=1.0, detail_sigma=4.0, detail_width=0.05):
    """Returns a tileable version of image. Value range is kept for every mode except periodic and periodic_blend
    (may overshoot slightly; callers clip or normalise)."""
    if mode == "none":
        return image
    if mode == "offset_blend":
        return offset_blend(image, width, softness)
    if mode == "histogram_preserving":
        return histogram_preserving(image, width, softness)
    if mode == "periodic":
        return periodic(image)
    if mode == "periodic_blend":
        return periodic_blend(image, detail_sigma, detail_width, softness)
    if mode == "mirror":
        return mirror(image)
    raise ValueError(f"unknown seam mode '{mode}' {MODES}")
