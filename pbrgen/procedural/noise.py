"""Seeded, tileable, resolution-independent noise spectra.

White noise is drawn once on a BASE x BASE grid (BASE = 1024) and kept in the Fourier domain; a field of another size
takes the same low-frequency coefficients (cropped, or zero-padded above BASE's Nyquist). So one seed gives the same
pattern at 256, 512 or 2048 px: the web preview and the export match, as everywhere else in pbrgen. Detail finer
than one pixel at 1024 is not generated.
"""
import numpy as np

BASE = 1024


def white_spectrum(seed, size, stream=0):
    """fft2 of unit white noise on BASE x BASE, resampled to size x size (scaled to unit variance at size)."""
    rng = np.random.default_rng([int(seed), int(stream)])
    base = np.fft.fft2(rng.standard_normal((BASE, BASE)))
    if size == BASE:
        return base
    keep = min(size, BASE)
    half = keep // 2
    index = np.r_[0:half, -half:0] if keep % 2 == 0 else np.r_[0:half + 1, -half:0]
    out = np.zeros((size, size), dtype=np.complex128)
    out[np.ix_(index % size, index % size)] = base[np.ix_(index % BASE, index % BASE)]
    return out * (size / BASE)  # same per-pixel variance at every size


def frequencies(size):
    """(fx, fy) in cycles per tile; fy grows downwards (image rows)."""
    f = np.fft.fftfreq(size, d=1.0 / size)
    return f[None, :], f[:, None]


def field(spectrum):
    return np.real(np.fft.ifft2(spectrum))


def unit(a):
    """Zero mean, unit standard deviation."""
    a = a - a.mean()
    return a / max(float(a.std()), 1e-12)
