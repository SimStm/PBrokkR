"""Tileable (wrap-around) filters and tone operations.

The convolutions run in the frequency domain (numpy.fft), which is circular by construction: a pixel on the left
edge sees the right edge as its neighbour, so a tileable input stays tileable after any filter here.
All functions take (H, W) or (H, W, C) float32 arrays; sizes and sigmas are in pixels.
"""
import numpy as np


def _fft2(image):
    # Real input: the half spectrum (rfft) is enough and about twice as fast as the full complex FFT.
    return np.fft.rfft2(image.astype(np.float32, copy=False), axes=(0, 1))


def _ifft2_real(spectrum, shape):
    return np.fft.irfft2(spectrum, s=shape[:2], axes=(0, 1)).astype(np.float32)


def _broadcast(transfer, image):
    return transfer[..., None] if image.ndim == 3 else transfer


def gaussian_transfer(shape, sigma):
    """Half-spectrum (rfft2 layout, (H, W // 2 + 1)) response of a Gaussian of std sigma on a periodic (H, W) grid."""
    h, w = shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    return np.exp(-2.0 * (np.pi * sigma) ** 2 * (fx * fx + fy * fy)).astype(np.float32)


def gaussian_blur(image, sigma):
    """Periodic Gaussian blur. sigma <= 0 returns the input unchanged."""
    if sigma <= 0:
        return image
    return _ifft2_real(_fft2(image) * _broadcast(gaussian_transfer(image.shape, sigma), image), image.shape)


def gaussian_blur_many(image, sigmas):
    """Blurs at several sigmas sharing one forward FFT. Returns a list in the order of sigmas."""
    spectrum = _fft2(image)
    return [image if sigma <= 0 else
            _ifft2_real(spectrum * _broadcast(gaussian_transfer(image.shape, sigma), image), image.shape)
            for sigma in sigmas]


def _box_kernel(n, radius):
    kernel = np.zeros(n, dtype=np.float64)
    kernel[:radius + 1] = 1.0
    if radius > 0:
        kernel[-radius:] = 1.0
    return kernel / kernel.sum()


def box_blur(image, radius):
    """Periodic box blur of size (2 * radius + 1) squared. radius is rounded to an integer; 0 is a no-op."""
    radius = int(round(radius))
    if radius <= 0:
        return image
    h, w = image.shape[:2]
    radius = min(radius, (min(h, w) - 1) // 2)
    # Symmetric kernels: real responses.
    transfer = np.real(np.fft.fft(_box_kernel(h, radius)))[:, None] * np.real(np.fft.rfft(_box_kernel(w, radius)))[None, :]
    return _ifft2_real(_fft2(image) * _broadcast(transfer.astype(np.float32), image), image.shape)


def high_pass(image, sigma, keep_mean=True):
    """Removes features larger than sigma (e.g. uneven lighting of a photo). sigma <= 0 is a no-op."""
    if sigma <= 0:
        return image
    out = image - gaussian_blur(image, sigma)
    if keep_mean:
        out = out + image.mean(axis=(0, 1))
    return out.astype(np.float32)


def low_cut(image, sigma, order=4):
    """Sharp periodic removal of shapes larger than sigma (px), mean kept. Butterworth response of the given order
    around the frequency 1 / (2 pi sigma): wavelengths a few times sigma and longer go, smaller ones stay at full
    strength (a Gaussian high-pass also weakens the middle). sigma <= 0 is a no-op."""
    if sigma <= 0:
        return image
    h, w = image.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    ratio = np.sqrt(fx * fx + fy * fy) * (2.0 * np.pi * sigma)
    power = ratio ** (2 * order)
    transfer = (power / (1.0 + power)).astype(np.float32)
    out = _ifft2_real(_fft2(image) * _broadcast(transfer, image), image.shape)
    return (out + image.mean(axis=(0, 1))).astype(np.float32)


def soft_normalize(image, k=1.8):
    """tanh soft clip of the z-score, then a min..max stretch to [0, 1] (the AWP foam recipe, tanh(0.55 z) for
    k = 1.8). Monotonic, so the order of heights is kept; unlike a percentile clip it leaves no flat plates."""
    std = float(image.std())
    if std < 1e-12:
        return np.full(image.shape, 0.5, dtype=np.float32)
    squashed = np.tanh((image - image.mean()) / (std * k))
    lo, hi = float(squashed.min()), float(squashed.max())
    return ((squashed - lo) / max(hi - lo, 1e-12)).astype(np.float32)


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
