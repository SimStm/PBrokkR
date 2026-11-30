"""Tileable (wrap-around) filters and tone operations.

The convolutions run in the frequency domain (numpy.fft), which is circular by construction: a pixel on the left
edge sees the right edge as its neighbour, so a tileable input stays tileable after any filter here.
All functions take (H, W) or (H, W, C) float32 arrays; sizes and sigmas are in pixels.
"""
import numpy as np


def _fft2(image):
    return np.fft.fft2(image, axes=(0, 1))


def _ifft2_real(spectrum):
    return np.real(np.fft.ifft2(spectrum, axes=(0, 1))).astype(np.float32)


def _broadcast(transfer, image):
    return transfer[..., None] if image.ndim == 3 else transfer


def gaussian_transfer(shape, sigma):
    """Frequency response of a Gaussian of std sigma (pixels) on a periodic grid of the given (H, W)."""
    h, w = shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    return np.exp(-2.0 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy))


def gaussian_blur(image, sigma):
    """Periodic Gaussian blur. sigma <= 0 returns the input unchanged."""
    if sigma <= 0:
        return image
    return _ifft2_real(_fft2(image) * _broadcast(gaussian_transfer(image.shape, sigma), image))


def _box_transfer_1d(n, radius):
    kernel = np.zeros(n, dtype=np.float64)
    kernel[:radius + 1] = 1.0
    if radius > 0:
        kernel[-radius:] = 1.0
    kernel /= kernel.sum()
    return np.real(np.fft.fft(kernel))  # symmetric kernel: real response


def box_blur(image, radius):
    """Periodic box blur of size (2 * radius + 1) squared. radius is rounded to an integer; 0 is a no-op."""
    radius = int(round(radius))
    if radius <= 0:
        return image
    h, w = image.shape[:2]
    radius = min(radius, (min(h, w) - 1) // 2)
    transfer = _box_transfer_1d(h, radius)[:, None] * _box_transfer_1d(w, radius)[None, :]
    return _ifft2_real(_fft2(image) * _broadcast(transfer, image))


def high_pass(image, sigma, keep_mean=True):
    """Removes features larger than sigma (e.g. uneven lighting of a photo). sigma <= 0 is a no-op."""
    if sigma <= 0:
        return image
    out = image - gaussian_blur(image, sigma)
    if keep_mean:
        out = out + image.mean(axis=(0, 1))
    return out.astype(np.float32)


def invert(image):
    return (1.0 - image).astype(np.float32)


def normalize(image, low_percentile=0.0, high_percentile=100.0):
    """Stretches the [low, high] percentile range to [0, 1] and clips."""
    lo, hi = np.percentile(image, [low_percentile, high_percentile])
    return np.clip((image - lo) / max(hi - lo, 1e-8), 0.0, 1.0).astype(np.float32)


def equalize(image):
    """Uniform histogram (rank transform): a threshold t leaves a share 1 - t of the area above it."""
    flat = image.ravel()
    order = np.argsort(flat, kind="stable")
    ranks = np.empty_like(order)
    ranks[order] = np.arange(flat.size)
    return (ranks.astype(np.float32) / max(flat.size - 1, 1)).reshape(image.shape)


def gamma(image, value):
    """image ** value on [0, 1]. value 1 is a no-op; > 1 darkens the midtones, < 1 brightens them."""
    if value == 1.0:
        return image
    return np.power(np.clip(image, 0.0, 1.0), value).astype(np.float32)


def contrast(image, amount, pivot=0.5):
    if amount == 1.0:
        return image
    return np.clip((image - pivot) * amount + pivot, 0.0, 1.0).astype(np.float32)


def levels(image, in_low=0.0, in_high=1.0, gamma_value=1.0, out_low=0.0, out_high=1.0):
    """Photoshop-style levels: input black/white points, midtone gamma, output range."""
    t = np.clip((image - in_low) / max(in_high - in_low, 1e-8), 0.0, 1.0)
    t = gamma(t, gamma_value)
    return (out_low + t * (out_high - out_low)).astype(np.float32)


def seam_ratio(image):
    """Mean jump across the wrap-around seam divided by the mean neighbour jump inside the image, over both axes.

    About 1 for a tileable image; much larger than 1 when the edges do not match.
    """
    ratios = []
    for axis in (0, 1):
        inner = np.abs(np.diff(image, axis=axis)).mean()
        first = np.take(image, 0, axis=axis)
        last = np.take(image, -1, axis=axis)
        ratios.append(np.abs(first - last).mean() / max(inner, 1e-8))
    return float(max(ratios))
