"""Checks on a run's input that produce warnings (CLI stderr, API "warnings", a UI badge). They never change a map.

Each warning is a dict: {"code", "message" (English), plus the values the UI needs to show it in pt or en and to offer
the suggestion: "levels", "spacing_px", "suggest": {parameter: value}}.
"""
import numpy as np

from . import io

# A height with at most this many distinct levels is effectively 8-bit.
EIGHT_BIT_LEVELS = 256
# Below this blur (in processed pixels) the steps of an 8-bit height are still visible in the normal.
_TREATED_SIGMA_PX = 0.5


def quantization(gray):
    """(levels, spacing_px) of a single-channel image in [0, 1].

    levels: distinct values on a 16-bit grid. spacing_px: mean distance in pixels between two level changes along
    rows and columns, i.e. the width of the flat terraces an 8-bit slope breaks into (about 1 for noisy data).
    """
    q = np.round(np.clip(gray, 0.0, 1.0) * 65535.0).astype(np.uint16)
    levels = int(np.count_nonzero(np.bincount(q.ravel(), minlength=65536)))
    changes = int(np.count_nonzero(q != np.roll(q, 1, axis=1))) + int(np.count_nonzero(q != np.roll(q, 1, axis=0)))
    return levels, 2.0 * q.size / max(1, changes)


def slope_maps_requested(params):
    """True when a map that differentiates the height (normal, curvature, cavity, roughness) is written. Every
    engine export profile writes a normal."""
    return any((params.export_profile != "standalone", params.normal_enabled, params.curvature_enabled,
                params.cavity_enabled, params.roughness_enabled, params.smoothness_enabled,
                params.pack_enabled and "rough" in "".join(params.pack_spec().values())))


def suggested_dequantize_blur(params, source_side, spacing_px):
    """height_dequantize_blur (px at reference_size) for a blur of about half a terrace, 1..4 source pixels."""
    out_side = params.resize or source_side
    sigma_px = float(np.clip(0.5 * spacing_px, 1.0, 4.0)) * max(1.0, out_side / float(source_side))
    return round(sigma_px / params.pixel_scale(out_side), 2)


def height_8bit_warning(params, image, cache=None):
    """The warning for an 8-bit height source whose normals or slopes are derived, or None.

    cache: the per-image stage cache of pipeline.run_array; the level count is kept in it per input_channel.
    """
    if params.input_kind != "height" or not slope_maps_requested(params):
        return None
    source_side = min(image.shape[:2])
    out_side = params.resize or source_side
    scale = params.pixel_scale(out_side)
    if (params.height_dequantize_blur + params.height_blur) * scale >= _TREATED_SIGMA_PX:
        return None
    entry = cache.get("quantization") if cache is not None else None
    if entry is not None and entry[0] == params.input_channel:
        levels, spacing = entry[1]
    else:
        levels, spacing = quantization(io.to_gray(image, params.input_channel))
        if cache is not None:
            cache["quantization"] = (params.input_channel, (levels, spacing))
    if not 2 <= levels <= EIGHT_BIT_LEVELS:
        return None
    suggestion = suggested_dequantize_blur(params, source_side, spacing)
    return {
        "code": "height_8bit",
        "levels": levels,
        "spacing_px": round(spacing, 2),
        "suggest": {"height_dequantize_blur": suggestion},
        "message": (f"the height source has only {levels} grey levels (8-bit): its steps show as contour lines in "
                    f"the normal and slope maps. Use a 16-bit source, or set height_dequantize_blur={suggestion} "
                    f"(a small blur before the height chain)."),
    }
