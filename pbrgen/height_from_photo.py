"""Plausible height from a plain photo or albedo, and height from a normal map. numpy only, all wrap-around.

From a photo (input_kind = "photo")
  1. Luminance, then de-lighting: the log-luminance minus its large-scale blur removes lighting gradients and
     vignetting as a ratio (shadowed and lit areas end up with the same mean). Optional local contrast
     normalisation evens out low- and high-contrast regions.
  2. Band decomposition, difference of Gaussians over octaves (sigma doubles each octave). Each band belongs to one
     named group (micro, fine, medium, large) and is scaled by that group's weight; height is the sum.
  3. Crevice emphasis: dark narrow features (black top-hat = closing - image) are pushed down as cracks.
  The usual height chain (invert, normalise, levels, blur...) runs afterwards in pipeline.make_height.

  This is the "dark is deep, bright is high" heuristic with control over scale: right for rock, ground, bark,
  plaster; wrong where colour does not follow relief (painted patterns, dark bumps). height_invert flips it.

From a normal map (input_kind = "normal")
  Frankot-Chellappa: the least-squares height whose gradient matches the normals, solved in the Fourier domain,
  so it is periodic by construction. The scale is arbitrary (normalised afterwards).
"""
import numpy as np

from . import filters, io

BAND_GROUPS = ("micro", "fine", "medium", "large")


def band_sigmas(octaves, base_sigma):
    return [base_sigma * (2.0 ** k) for k in range(octaves)]


def band_group(sigma, reference_scale=1.0):
    """Group of the band whose upper scale is sigma (pixels at reference size)."""
    s = sigma / reference_scale
    if s <= 1.0 + 1e-6:
        return "micro"
    if s <= 4.0 + 1e-6:
        return "fine"
    if s <= 16.0 + 1e-6:
        return "medium"
    return "large"


def decompose(image, sigmas):
    """Difference-of-Gaussians bands: [image - G(s0), G(s0) - G(s1), ...] plus the residual G(s_last).

    The bands and the residual sum back to the image exactly.
    """
    bands, previous = [], image
    for blurred in filters.gaussian_blur_many(image, sigmas):
        bands.append((previous - blurred).astype(np.float32))
        previous = blurred
    return bands, previous.astype(np.float32)


def flatten_fit(image, mode="plane", channel="luma", eps=1e-3, step=4):
    """Divides out a plane ("plane") or quadratic ("poly2") fitted to the log luminance: a light gradient across a
    photo. Applied to every channel as one ratio, before the seam pass (a fitted ramp is not periodic, so it must
    go before the tile is made seamless). The mean brightness is kept. Other modes return the image unchanged."""
    if mode not in ("plane", "poly2"):
        return image
    # Fitted on the encoded values the ratio is applied to (luma would be linear light: 2.2 times too strong).
    gray = io.to_gray(image, "average" if channel == "luma" else channel)
    log_l = np.log(np.clip(gray, 0.0, None) + eps).astype(np.float64)
    h, w = log_l.shape
    y, x = np.mgrid[0:h, 0:w]
    x = (x + 0.5) / w * 2.0 - 1.0
    y = (y + 0.5) / h * 2.0 - 1.0
    terms = [np.ones_like(x), x, y] + ([x * x, x * y, y * y] if mode == "poly2" else [])
    basis = np.stack([t[::step, ::step].ravel() for t in terms], axis=1)
    coefficients, *_ = np.linalg.lstsq(basis, log_l[::step, ::step].ravel(), rcond=None)
    fit = sum(c * t for c, t in zip(coefficients, terms))
    ratio = np.exp(-(fit - fit.mean())).astype(np.float32)
    out = image * (ratio[..., None] if image.ndim == 3 else ratio)
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def delight(luminance, sigma, eps=1e-3):
    """Removes lighting larger than sigma as a ratio (in log space). sigma <= 0 is a no-op (returns log)."""
    log_l = np.log(np.clip(luminance, 0.0, None) + eps).astype(np.float32)
    if sigma <= 0:
        return log_l
    return (log_l - filters.gaussian_blur(log_l, sigma)).astype(np.float32)


def local_contrast(image, sigma, amount):
    """Mixes in (x - local mean) / local std. amount 0 = off, 1 = fully normalised."""
    if amount <= 0 or sigma <= 0:
        return image
    centred = image - filters.gaussian_blur(image, sigma)
    std = np.sqrt(np.clip(filters.gaussian_blur(centred * centred, sigma), 0.0, None)) + 1e-4
    normalised = centred / std * image.std()
    return ((1.0 - amount) * image + amount * normalised).astype(np.float32)


def _extreme_filter(image, radius, fn):
    radius = int(round(radius))
    out = image
    for axis in (0, 1):
        acc = out
        for offset in range(1, radius + 1):
            acc = fn(acc, fn(np.roll(out, offset, axis=axis), np.roll(out, -offset, axis=axis)))
        out = acc
    return out


def max_filter(image, radius):
    return _extreme_filter(image, radius, np.maximum)


def min_filter(image, radius):
    return _extreme_filter(image, radius, np.minimum)


def black_top_hat(image, radius):
    """Dark features narrower than ~2 * radius: closing (max then min) minus the image, >= 0."""
    if radius < 1:
        return np.zeros_like(image)
    return (min_filter(max_filter(image, radius), radius) - image).astype(np.float32)


def height_from_photo(image, channel="luma", delight_sigma=128.0, local_contrast_sigma=0.0,
                      local_contrast_amount=0.0, octaves=6, base_sigma=1.0, weights=None,
                      crevice_strength=0.0, crevice_radius=3.0, pixel_scale=1.0):
    """Raw (un-normalised) height from a photo. Pixel sizes are already scaled by the caller except where noted:
    pixel_scale is only used to assign bands to groups consistently across resolutions."""
    weights = dict({"micro": 0.25, "fine": 0.6, "medium": 1.0, "large": 0.6}, **(weights or {}))
    luminance = io.to_gray(image, channel)
    signal = delight(luminance, delight_sigma)
    signal = local_contrast(signal, local_contrast_sigma, local_contrast_amount)
    sigmas = band_sigmas(octaves, base_sigma)
    bands, residual = decompose(signal, sigmas)
    height = np.zeros_like(signal)
    for sigma, band in zip(sigmas, bands):
        height += weights[band_group(sigma, pixel_scale)] * band
    height += weights["large"] * (residual - residual.mean())
    if crevice_strength > 0:
        crevices = black_top_hat(signal, crevice_radius)
        height -= crevice_strength * crevices * (height.std() / max(crevices.std(), 1e-6))
    return height.astype(np.float32)


def decode_normal(image, convention="opengl"):
    """Encoded RGB normal map -> unit vectors (x right, y up in texture space, z out), OpenGL convention."""
    n = image[..., :3].astype(np.float32) * 2.0 - 1.0
    if convention == "directx":
        n[..., 1] = -n[..., 1]
    elif convention != "opengl":
        raise ValueError(f"unknown normal convention '{convention}'")
    n /= np.sqrt((n * n).sum(axis=-1, keepdims=True)) + 1e-8
    return n


def height_from_normal(image, convention="opengl", min_z=0.05):
    """Frankot-Chellappa integration of a tangent-space normal map. Returns raw height in pixel units, mean 0.

    The derivative operator is the discrete central difference, i * sin(2 * pi * f), matching how slopes are
    measured from pixels; the Nyquist row/column it cannot see is left at zero.
    """
    n = decode_normal(image, convention)
    nz = np.clip(n[..., 2], min_z, None)
    slope_x = -n[..., 0] / nz       # dh/dx (x to the right)
    slope_row = n[..., 1] / nz      # dh/drow (rows downwards; texture v up means dh/dv = -dh/drow)
    h, w = slope_x.shape
    dx = 1j * np.sin(2.0 * np.pi * np.fft.fftfreq(w))[None, :]
    dy = 1j * np.sin(2.0 * np.pi * np.fft.fftfreq(h))[:, None]
    denominator = np.abs(dx) ** 2 + np.abs(dy) ** 2
    numerator = np.conj(dx) * np.fft.fft2(slope_x) + np.conj(dy) * np.fft.fft2(slope_row)
    spectrum = np.where(denominator > 1e-9, numerator / np.where(denominator > 1e-9, denominator, 1.0), 0.0)
    return np.real(np.fft.ifft2(spectrum)).astype(np.float32)
