"""Synthetic tileable height fields for tests and validation."""
import numpy as np

from . import filters


def bumps_and_noise(size=512, bumps=14, noise_amount=0.06, noise_sigma=3.0, seed=1):
    """A few Gaussian bumps (distances measured on the torus, so they wrap) plus band-limited noise, in [0, 1].

    noise_sigma is in pixels at 512 and scales with size, so the look does not depend on the resolution.
    """
    rng = np.random.default_rng(seed)
    coords = np.arange(size, dtype=np.float32)
    height = np.zeros((size, size), dtype=np.float32)
    for _ in range(bumps):
        cx, cy = rng.uniform(0, size, 2)
        radius = rng.uniform(0.02, 0.08) * size
        amplitude = rng.uniform(0.4, 1.0) * rng.choice([1.0, 1.0, -0.6])
        dx = np.abs(coords[None, :] - cx)
        dy = np.abs(coords[:, None] - cy)
        dx = np.minimum(dx, size - dx)
        dy = np.minimum(dy, size - dy)
        height += amplitude * np.exp(-(dx * dx + dy * dy) / (2.0 * radius * radius))
    noise = filters.gaussian_blur(rng.standard_normal((size, size)).astype(np.float32),
                                  noise_sigma * size / 512.0)
    noise /= max(noise.std(), 1e-8)
    height += noise * noise_amount * height.std()
    return filters.normalize(height)
