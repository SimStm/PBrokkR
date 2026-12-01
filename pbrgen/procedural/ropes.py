"""Oriented ropes / ridges, after Arcade Weather Physics Tools~/foam/make_foam_rope_field.py.

Band-limited noise with an anisotropic spectrum: across the ropes it is a band around 1 / wavelength (ropes about one
wavelength apart), along them a Gaussian of the rope length (how far a rope runs before it breaks). The spectrum is
rotated to `direction` (degrees, counter-clockwise from +x, texture v up). `jitter` mixes three such fields turned by
-jitter, 0, +jitter with smooth periodic weights, so the direction wanders across the tile. `sharpness` blends the
soft field z with ridged noise 1 - |z| (sharp crests, round troughs).
"""
import numpy as np

from . import noise


def oriented_field(size, seed, stream, direction_deg, wavelength, length):
    """Unit-variance field whose ridges run along direction. wavelength and length in tile units."""
    fx, fy = noise.frequencies(size)
    theta = np.deg2rad(direction_deg)
    # Image rows grow downwards: v (up) = -row, so the frequency along v is -fy.
    fv = -fy
    along = fx * np.cos(theta) + fv * np.sin(theta)
    across = -fx * np.sin(theta) + fv * np.cos(theta)
    f0 = 1.0 / max(wavelength, 1e-6)
    band = np.exp(-0.5 * ((np.abs(across) - f0) / (0.35 * f0)) ** 2)
    stretch = np.exp(-0.5 * (along * max(length, 1e-6) / 2.0) ** 2)
    spectrum = noise.white_spectrum(seed, size, stream) * band * stretch
    spectrum[0, 0] = 0.0
    return noise.unit(noise.field(spectrum))


def make_ropes(size, seed, direction_deg, jitter_deg, wavelength, length, sharpness):
    if jitter_deg <= 0:
        z = oriented_field(size, seed, 1, direction_deg, wavelength, length)
    else:
        fields = [oriented_field(size, seed, 1 + i, direction_deg + offset, wavelength, length)
                  for i, offset in enumerate((-jitter_deg, 0.0, jitter_deg))]
        # Smooth periodic weights (a softmax of three large-scale noises) pick where each direction rules.
        fx, fy = noise.frequencies(size)
        blob = np.exp(-0.5 * (fx * fx + fy * fy) / 2.0 ** 2)
        logits = [3.0 * noise.unit(noise.field(noise.white_spectrum(seed, size, 10 + i) * blob)) for i in range(3)]
        weights = np.exp(np.stack(logits))
        weights /= weights.sum(axis=0)
        z = noise.unit(sum(w * f for w, f in zip(weights, fields)))
    soft = 0.5 + 0.18 * z
    ridged = 1.0 - np.abs(np.tanh(0.6 * z))
    return ((1.0 - sharpness) * soft + sharpness * ridged).astype(np.float32)
