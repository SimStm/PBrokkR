"""Multi-scale soft billows (cloud or foam relief), after the AWP foam mat notes (rounded billows, tanh-shaped, no
flat plates) and classic billow noise (sum of |noise| octaves).

Octave i is band-limited noise around frequency lacunarity^i / scale (scale in tile units, the size of the largest
billows), with amplitude persistence^i. Each octave contributes 1 - |n| (rounded tops, creased valleys) and the sum
is shaped by tanh(softness * z): higher softness flattens tops into cottony masses, low softness keeps the creases.
Non-integer lacunarity tiles too: the bands live on the FFT grid of the tile.
"""
import numpy as np

from . import noise


def make_billows(size, seed, scale, octaves, persistence, lacunarity, softness):
    fx, fy = noise.frequencies(size)
    radius = np.sqrt(fx * fx + fy * fy)
    total = np.zeros((size, size), dtype=np.float64)
    amplitude = 1.0
    for octave in range(int(octaves)):
        f0 = (lacunarity ** octave) / max(scale, 1e-6)
        if f0 > size / 2:
            break
        band = np.exp(-0.5 * ((radius - f0) / (0.5 * f0)) ** 2)
        n = noise.unit(noise.field(noise.white_spectrum(seed, size, 100 + octave) * band))
        total += amplitude * np.abs(n)  # billow: rounded tops, creases where the noise crosses zero
        amplitude *= persistence
    z = noise.unit(total)
    shaped = np.tanh(softness * z) if softness > 0 else z
    lo, hi = float(shaped.min()), float(shaped.max())
    return ((shaped - lo) / max(hi - lo, 1e-12)).astype(np.float32)
