"""Runs a full derivation from one input and writes the maps.

    params = pbrgen.params.load_json("preset.json")
    maps = pipeline.run(params, "rock.png")
    pipeline.write_outputs(maps, "out/rock", params)
"""
import os
import time

import numpy as np

from . import derive, filters, io
from .params import Params

# Output file suffix per map name. Order is the write order.
OUTPUT_NAMES = {
    "height": "Height",
    "normal": "Normal",
    "ao": "AO",
    "curvature": "Curvature",
    "cavity": "Cavity",
    "roughness": "Roughness",
    "smoothness": "Smoothness",
    "mask": "Mask",
}


def make_input_seamless(image, params):
    """TODO(step 2): make a non-tiling input tile (offset blend, patch-based, ...). Step 1 assumes it tiles."""
    return image


def estimate_height_from_photo(image, params):
    """TODO(step 3): estimate height from a photo (shading, frequency split, ...). Step 1 uses one channel."""
    return io.to_gray(image, params.input_channel)


def make_height(gray, params):
    """Applies the height chain to a single-channel image: invert, high-pass, blur, normalise, levels, contrast,
    gamma. The result is in [0, 1]."""
    scale = params.pixel_scale(gray.shape[1])
    height = filters.invert(gray) if params.height_invert else gray
    height = filters.high_pass(height, params.height_highpass * scale)
    height = filters.gaussian_blur(height, params.height_blur * scale)
    if params.height_normalize == "percentile":
        height = filters.normalize(height, params.height_low_percentile, params.height_high_percentile)
    elif params.height_normalize == "equalize":
        height = filters.equalize(height)
    else:
        height = np.clip(height, 0.0, 1.0)
    if params.height_levels_low != 0.0 or params.height_levels_high != 1.0:
        height = filters.levels(height, params.height_levels_low, params.height_levels_high)
    height = filters.contrast(height, params.height_contrast)
    height = filters.gamma(height, params.height_gamma)
    return height.astype(np.float32)


def run_array(params, image, timings=None):
    """Derives every enabled map from an in-memory image ((H, W) height or (H, W, C) colour, float [0, 1])."""
    params = params if isinstance(params, Params) else Params.from_dict(params)
    params.validate()
    timings = {} if timings is None else timings

    def timed(name, fn, *args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        timings[name] = timings.get(name, 0.0) + time.perf_counter() - start
        return result

    image = timed("resize", io.resize, image, params.resize)
    image = timed("seamless", make_input_seamless, image, params)
    gray = timed("to_gray", estimate_height_from_photo, image, params)
    maps = {"height": timed("height", make_height, gray, params)}
    height = maps["height"]
    scale = params.pixel_scale(height.shape[1])

    needs_cavity = params.cavity_enabled or (params.roughness_enabled and params.roughness_cavity_weight > 0)
    needs_curvature = params.curvature_enabled or (params.roughness_enabled and params.roughness_curvature_weight > 0)

    if params.normal_enabled:
        maps["normal"] = timed("normal", derive.normal_map, height, params.normal_strength,
                               params.normal_convention, params.normal_method, params.reference_size)
    if params.ao_enabled:
        maps["ao"] = timed("ao", derive.ambient_occlusion, height, [r * scale for r in params.ao_radii],
                           params.ao_strength, params.ao_power)
    if needs_curvature:
        maps["curvature"] = timed("curvature", derive.curvature_map, height,
                                  [r * scale for r in params.curvature_radii], params.curvature_strength)
    if needs_cavity:
        maps["cavity"] = timed("cavity", derive.cavity_map, height, params.cavity_radius * scale,
                               params.cavity_strength)
    if params.roughness_enabled or params.smoothness_enabled:
        maps["roughness"] = timed(
            "roughness", derive.roughness_map, maps.get("cavity"), maps.get("curvature"), height,
            params.roughness_cavity_weight, params.roughness_curvature_weight, params.roughness_height_weight,
            params.roughness_min, params.roughness_max, params.roughness_contrast)
        if params.smoothness_enabled:
            maps["smoothness"] = (1.0 - maps["roughness"]).astype(np.float32)
    if params.mask_enabled:
        maps["mask"] = timed("mask", derive.threshold_mask, height, params.mask_coverage, params.mask_softness)
    if params.pack_enabled:
        sources = dict(maps, metallic=np.full(height.shape, params.metallic, dtype=np.float32))
        if "ao" not in sources:
            sources["ao"] = np.ones(height.shape, dtype=np.float32)
        maps["packed"] = timed("pack", derive.pack_channels, sources, params.pack_spec())

    # Maps computed only as inputs for others are not outputs.
    if not params.curvature_enabled:
        maps.pop("curvature", None)
    if not params.cavity_enabled:
        maps.pop("cavity", None)
    if not params.roughness_enabled:
        maps.pop("roughness", None)
    return maps


def run(params, input_path, timings=None):
    """Loads input_path and derives every enabled map. Returns {name: float32 array}."""
    timings = {} if timings is None else timings
    start = time.perf_counter()
    image = io.load_image(input_path)
    timings["load"] = time.perf_counter() - start
    return run_array(params, image, timings)


def write_outputs(maps, out_dir, params):
    """Writes each map as <out_dir>/<prefix>_<Name>.png. Returns {name: path}."""
    os.makedirs(out_dir, exist_ok=True)
    written = {}
    for name, array in maps.items():
        suffix = params.pack_suffix if name == "packed" else OUTPUT_NAMES.get(name, name.capitalize())
        path = os.path.join(out_dir, f"{params.output_prefix}_{suffix}.png")
        io.save_png(path, array, params.height_bits if name == "height" else 8)
        written[name] = path
    return written
