"""Procedural heights (input_kind = "procedural"): bubbles, ropes, billows, and layered mixes of them.

numpy only, tileable by construction (wrap-around drawing or FFT-grid spectra) and deterministic for a seed. Pixel
sizes (radii, wavelengths, scales) are given in px at reference_size like every other pbrgen parameter and turned
into tile units here, so a preset looks the same at any resolution and the preview matches the export. The result
is a raw height in [0, 1] that feeds the normal height chain.

Layers (proc_layers, e.g. "billows:add:1, bubbles:max:0.7"): each layer is one generator with the shared proc_*
parameters and its own seed (proc_seed + layer index), normalised to [0, 1], then blended onto the stack:
  add       acc + weight * layer          max       max(acc, weight * layer)
  multiply  acc * (1 - weight + weight * layer)
The first layer's mode is ignored (it starts the stack). An empty proc_layers runs proc_generator alone.
"""
import numpy as np

from .billows import make_billows
from .bubbles import make_bubbles
from .ropes import make_ropes

GENERATORS = ("bubbles", "ropes", "billows")
BLEND_MODES = ("add", "max", "multiply")
DEFAULT_SIZE = 1024


def parse_layers(text):
    """"billows:add:1, bubbles:max:0.7" -> [("billows", "add", 1.0), ("bubbles", "max", 0.7)]."""
    layers = []
    for item in (text or "").split(","):
        item = item.strip()
        if not item:
            continue
        parts = [p.strip() for p in item.split(":")]
        generator = parts[0]
        mode = parts[1] if len(parts) > 1 and parts[1] else "add"
        weight = float(parts[2]) if len(parts) > 2 and parts[2] else 1.0
        if generator not in GENERATORS:
            raise ValueError(f"proc_layers: unknown generator '{generator}' (one of {GENERATORS})")
        if mode not in BLEND_MODES:
            raise ValueError(f"proc_layers: unknown blend mode '{mode}' (one of {BLEND_MODES})")
        layers.append((generator, mode, weight))
    return layers


def blend(acc, layer, mode, weight):
    if mode == "add":
        return acc + weight * layer
    if mode == "max":
        return np.maximum(acc, weight * layer)
    if mode == "multiply":
        return acc * (1.0 - weight + weight * layer)
    raise ValueError(f"unknown blend mode '{mode}'")


def _normalise(a):
    lo, hi = float(a.min()), float(a.max())
    return ((a - lo) / max(hi - lo, 1e-12)).astype(np.float32)


def run_generator(name, params, size, seed):
    """One generator at size x size with the shared proc_* parameters."""
    ref = float(params.reference_size or size)  # px at reference_size -> tile units
    if name == "bubbles":
        return make_bubbles(size, seed, params.proc_bubble_min_radius / ref, params.proc_bubble_max_radius / ref,
                       params.proc_bubble_coverage, params.proc_bubble_overlap, params.proc_bubble_profile)
    if name == "ropes":
        return make_ropes(size, seed, params.proc_rope_direction, params.proc_rope_jitter,
                     params.proc_rope_wavelength / ref, params.proc_rope_length / ref, params.proc_rope_sharpness)
    if name == "billows":
        return make_billows(size, seed, params.proc_billow_scale / ref, params.proc_billow_octaves,
                       params.proc_billow_persistence, params.proc_billow_lacunarity, params.proc_billow_softness)
    raise ValueError(f"unknown generator '{name}' (one of {GENERATORS})")


def stem(params):
    """Output name of a procedural run (it has no input file): proc_<generator>, or proc_mix for layers."""
    return "proc_mix" if (params.proc_layers or "").strip() else f"proc_{params.proc_generator}"


def generate(params, size=None):
    """The procedural height for params, size x size (default resize, else 1024)."""
    size = int(size or params.resize or DEFAULT_SIZE)
    layers = parse_layers(params.proc_layers)
    if not layers:
        return _normalise(run_generator(params.proc_generator, params, size, params.proc_seed))
    acc = None
    for index, (name, mode, weight) in enumerate(layers):
        layer = _normalise(run_generator(name, params, size, params.proc_seed + index))
        acc = weight * layer if acc is None else blend(acc, layer, mode, weight)
    return _normalise(acc)
