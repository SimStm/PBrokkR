"""Runs a full derivation from one input and writes the maps.

    params = pbrgen.params.load_json("preset.json")
    maps = pipeline.run(params, "rock.png")
    pipeline.write_outputs(maps, "out/rock", params)
"""
import os
import time

from dataclasses import fields

import numpy as np

from . import derive, diagnostics, exr, filters, height_from_photo, io, manifest, pack, procedural, profiles, seamless
from .params import Params, save_json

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
    "albedo": "Albedo",
    "tone": "Tone",
    "slope": "Slope",
    "slope_height": "SlopeHeight",
}


def make_input_seamless(image, params):
    """Makes the image tile with params.seam_mode (see pbrgen/seamless.py). Works on colour, height or normals."""
    out = seamless.make_seamless(image, params.seam_mode, params.seam_blend_width, params.seam_mask_softness,
                                 params.seam_detail_sigma * params.pixel_scale(image.shape[1]),
                                 params.seam_detail_width)
    if params.input_kind == "normal" and params.seam_mode != "none" and out.ndim == 3:
        # Blended normals are shorter than 1: re-normalise the vectors, keep the encoding.
        n = out[..., :3] * 2.0 - 1.0
        n /= np.sqrt((n * n).sum(axis=-1, keepdims=True)) + 1e-8
        out = out.copy()
        out[..., :3] = n * 0.5 + 0.5
    return np.clip(out, 0.0, 1.0).astype(np.float32) if params.seam_mode not in ("periodic", "periodic_blend") \
        else out


def estimate_height_from_photo(image, params):
    """Raw height for the input kind: one channel of a height map, an estimate from a photo, or the integral of a
    normal map. Not normalised (make_height does that)."""
    if params.input_kind == "height":
        return io.to_gray(image, params.input_channel)
    if params.input_kind == "procedural":
        return image
    scale = params.pixel_scale(image.shape[1])
    if params.input_kind == "photo":
        return height_from_photo.height_from_photo(
            image, params.input_channel, params.photo_delight_sigma * scale,
            params.photo_local_contrast_sigma * scale, params.photo_local_contrast, params.photo_octaves,
            params.photo_base_sigma * scale, params.photo_weights(), params.photo_crevice_strength,
            params.photo_crevice_radius * scale, scale)
    if params.input_kind == "normal":
        if image.ndim != 3:
            raise ValueError("input_kind = normal needs an RGB normal map")
        return height_from_photo.height_from_normal(image, params.input_normal_convention)
    raise ValueError(f"unknown input_kind '{params.input_kind}'")


def make_height(gray, params):
    """Applies the height chain to a single-channel image: invert, high-pass, band-pass low cut, blur, normalise,
    levels, contrast, gamma. The result is in [0, 1]."""
    scale = params.pixel_scale(gray.shape[1])
    height = filters.invert(gray) if params.height_invert else gray
    height = filters.high_pass(height, params.height_highpass * scale)
    height = filters.low_cut(height, params.height_bandpass_low_sigma * scale)
    height = filters.gaussian_blur(height, params.height_blur * scale)
    if params.height_normalize == "percentile":
        height = filters.normalize(height, params.height_low_percentile, params.height_high_percentile)
    elif params.height_normalize == "tanh":
        height = filters.soft_normalize(height, params.height_soft_k)
    elif params.height_normalize == "equalize":
        height = filters.equalize(height)
    else:
        height = np.clip(height, 0.0, 1.0)
    if params.height_levels_low != 0.0 or params.height_levels_high != 1.0:
        height = filters.levels(height, params.height_levels_low, params.height_levels_high)
    height = filters.contrast(height, params.height_contrast)
    height = filters.gamma(height, params.height_gamma)
    return height.astype(np.float32)


# Parameters each cached stage depends on (besides the ones of the stages before it).
_SOURCE_KEYS = ("resize",)
_PROCEDURAL_KEYS = tuple(f.name for f in fields(Params) if f.name.startswith("proc_")) + ("reference_size",)
_FLATTEN_KEYS = ("photo_flatten_mode", "input_kind", "input_channel")
_SEAMLESS_KEYS = ("seam_mode", "seam_target", "seam_blend_width", "seam_mask_softness", "seam_detail_sigma",
                  "seam_detail_width", "reference_size", "input_kind")
_ESTIMATE_KEYS = ("input_kind", "input_channel", "input_normal_convention", "reference_size",
                  "photo_delight_sigma", "photo_local_contrast_sigma", "photo_local_contrast", "photo_octaves",
                  "photo_base_sigma", "photo_weight_micro", "photo_weight_fine", "photo_weight_medium",
                  "photo_weight_large", "photo_crevice_strength", "photo_crevice_radius")


def _stage_key(params, *groups):
    return tuple(getattr(params, key) if not isinstance(getattr(params, key), list) else tuple(getattr(params, key))
                 for group in groups for key in group)


def _cached(cache, stage, key, compute, cached_stages):
    """One entry per stage: reuse it when the key matches, otherwise compute and replace it."""
    if cache is not None:
        entry = cache.get(stage)
        if entry is not None and entry[0] == key:
            cached_stages.append(stage)
            return entry[1]
    value = compute()
    if cache is not None:
        cache[stage] = (key, value)
    return value


def run_array(params, image, timings=None, extras=None, cache=None, warnings=None):
    """Derives every enabled map from an in-memory image ((H, W) height or (H, W, C) colour, float [0, 1]).

    extras, if given, receives intermediate images: "source" (after resize), "seamless_source", "raw_height",
    and "cached_stages" (the stages taken from the cache).
    cache, if given, is a dict owned by the caller for this one image: the resize, seamless and height-estimation
    stages are kept in it and reused while their parameters do not change (e.g. while only derive parameters move).
    The result is identical with or without a cache.
    warnings, if given, is a list that receives the input warnings (pbrgen/diagnostics.py); also in
    extras["warnings"].
    """
    params = params if isinstance(params, Params) else Params.from_dict(params)
    params.validate()
    timings = {} if timings is None else timings
    cached_stages = []

    def timed(name, fn, *args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        timings[name] = timings.get(name, 0.0) + time.perf_counter() - start
        return result

    extras = {} if extras is None else extras
    warnings = [] if warnings is None else warnings
    warning = diagnostics.height_8bit_warning(params, image, cache)
    if warning:
        warnings.append(warning)
    extras["warnings"] = warnings
    source_key = _stage_key(params, _SOURCE_KEYS)
    if params.input_kind == "procedural":
        # No input: the generated height (already tileable, at resize or 1024 px) is the source; no seam pass.
        source_key = source_key + _stage_key(params, _PROCEDURAL_KEYS)
        image = _cached(cache, "procedural", source_key,
                        lambda: timed("procedural", procedural.generate, params), cached_stages)
    else:
        image = _cached(cache, "source", source_key, lambda: timed("resize", io.resize, image, params.resize),
                        cached_stages)
    extras["source"] = image
    flatten_key = source_key + _stage_key(params, _FLATTEN_KEYS)
    if params.input_kind == "photo" and params.photo_flatten_mode != "blur":
        image = _cached(cache, "flatten", flatten_key, lambda: timed(
            "flatten", height_from_photo.flatten_fit, image, params.photo_flatten_mode, params.input_channel),
            cached_stages)
    seamless_key = flatten_key + _stage_key(params, _SEAMLESS_KEYS)
    if params.seam_target == "source" and params.input_kind != "procedural":
        image = _cached(cache, "seamless", seamless_key,
                        lambda: timed("seamless", make_input_seamless, image, params), cached_stages)
    extras["seamless_source"] = image

    def estimate():
        raw_height = timed("estimate_height", estimate_height_from_photo, image, params)
        if params.seam_target == "height" and params.input_kind != "procedural":
            raw_height = timed("seamless", seamless.make_seamless, raw_height, params.seam_mode,
                               params.seam_blend_width, params.seam_mask_softness,
                               params.seam_detail_sigma * params.pixel_scale(raw_height.shape[1]),
                               params.seam_detail_width)
        return raw_height

    raw = _cached(cache, "estimate", seamless_key + _stage_key(params, _ESTIMATE_KEYS), estimate, cached_stages)
    extras["raw_height"] = raw
    extras["cached_stages"] = cached_stages
    if params.input_kind != "height":
        raw = filters.normalize(raw)  # estimates have arbitrary units; the height chain expects 0..1
    if params.height_dequantize_blur > 0:
        raw = filters.gaussian_blur(raw, params.height_dequantize_blur * params.pixel_scale(raw.shape[1]))
    maps = {"height": timed("height", make_height, raw, params)}
    height = maps["height"]
    scale = params.pixel_scale(height.shape[1])

    # An engine export profile needs its maps whatever the *_enabled switches say (profiles.required_maps).
    required = profiles.required_maps(params)
    roughness_on = params.roughness_enabled or params.smoothness_enabled or "roughness" in required
    needs_cavity = params.cavity_enabled or (roughness_on and params.roughness_cavity_weight > 0)
    needs_curvature = params.curvature_enabled or (roughness_on and params.roughness_curvature_weight > 0)

    if params.normal_enabled or "normal" in required:
        # With tile_size_m and height_range_m the strength is physical (Params.effective_normal_strength).
        maps["normal"] = timed("normal", derive.normal_map, height, params.effective_normal_strength(height.shape[1]),
                               params.normal_convention, params.normal_method, params.reference_size)
    if params.ao_enabled or "ao" in required:
        maps["ao"] = timed("ao", derive.ambient_occlusion, height, [r * scale for r in params.ao_radii],
                           params.ao_strength, params.ao_power)
    if needs_curvature:
        maps["curvature"] = timed("curvature", derive.curvature_map, height,
                                  [r * scale for r in params.curvature_radii], params.curvature_strength)
    if needs_cavity:
        maps["cavity"] = timed("cavity", derive.cavity_map, height, params.cavity_radius * scale,
                               params.cavity_strength)
    if roughness_on:
        maps["roughness"] = timed(
            "roughness", derive.roughness_map, maps.get("cavity"), maps.get("curvature"), height,
            params.roughness_cavity_weight, params.roughness_curvature_weight, params.roughness_height_weight,
            params.roughness_min, params.roughness_max, params.roughness_contrast)
        if params.smoothness_enabled:
            maps["smoothness"] = (1.0 - maps["roughness"]).astype(np.float32)
    if params.mask_enabled:
        maps["mask"] = timed("mask", derive.threshold_mask, height, params.mask_coverage, params.mask_softness)
    pack_sources = "".join(params.pack_spec_full().values()) if params.pack_enabled else ""
    if params.tone_enabled or "tone" in pack_sources:
        maps["tone"] = timed("tone", derive.tone_map, height, tone_luminance(extras["seamless_source"], height, params),
                             scale, params.tone_height_weight, params.tone_band_weight, params.tone_grain_weight)
    if params.slope_enabled or params.slope_pack_height:
        slope_x, slope_v, slope_scale = timed("slope", slope_fields, height, params)
        if params.slope_enabled:
            maps["slope"] = derive.slope_map(slope_x, slope_v, slope_scale)
        if params.slope_pack_height:
            encoded = derive.slope_map(slope_x, slope_v, slope_scale)
            maps["slope_height"] = np.dstack([encoded[..., :2], height, height]).astype(np.float32)
    if params.pack_enabled:
        sources = dict(maps, metallic=np.full(height.shape, params.metallic, dtype=np.float32))
        if "ao" not in sources:
            sources["ao"] = np.ones(height.shape, dtype=np.float32)
        packed = timed("pack", derive.pack_channels, sources, params.pack_spec_full())
        maps["packed"] = packed[..., :3] if params.pack_channels == "rg" else packed

    if (params.albedo_enabled or "albedo" in required) and image.ndim == 3 and params.input_kind != "normal":
        maps["albedo"] = np.clip(image, 0.0, 1.0)

    # Maps computed only as inputs for others are not outputs.
    if not params.curvature_enabled:
        maps.pop("curvature", None)
    if not params.cavity_enabled:
        maps.pop("cavity", None)
    if not params.roughness_enabled and "roughness" not in required:
        maps.pop("roughness", None)
    if not params.tone_enabled:
        maps.pop("tone", None)
    return maps


def tone_luminance(source, height, params):
    """The luminance the tone map reads: the (seamless) source, or the height when the source does not tile
    (seam_target = height), is a normal map or has another size."""
    if params.input_kind == "normal" or params.seam_target == "height" or source.shape[:2] != height.shape:
        return height
    return io.to_gray(source, params.input_channel)


def slope_fields(height, params):
    """(dH/dx, dH/dv, scale): slopes per tile, or metres per metre with the physical scale, and the slope_scale
    they are encoded with (params.slope_scale, or the largest slope rounded up)."""
    factor = params.height_range_m / params.tile_size_m if params.physical() else 1.0
    slope_x, slope_v = derive.slopes(height, params.normal_method, factor)
    scale = params.slope_scale or derive.nice_ceiling(max(float(np.abs(slope_x).max()), float(np.abs(slope_v).max())))
    return slope_x, slope_v, scale


def run(params, input_path, timings=None, warnings=None):
    """Loads input_path and derives every enabled map. Returns {name: float32 array}. input_path may be None for
    input_kind = procedural."""
    timings = {} if timings is None else timings
    start = time.perf_counter()
    image = io.load_image(input_path) if input_path else None
    timings["load"] = time.perf_counter() - start
    return run_array(params, image, timings, warnings=warnings)


def output_suffix(name, params):
    if name == "packed":
        return params.pack_suffix
    if name == "normal" and params.normal_suffix_convention:
        return "Normal_GL" if params.normal_convention == "opengl" else "Normal_DX"
    return OUTPUT_NAMES.get(name, name.capitalize())


def write_outputs(maps, out_dir, params):
    """Writes the files of params.export_profile (pbrgen/profiles.py; standalone: <prefix>_<Name>.png per map),
    then <prefix>_manifest.json (what each file holds) and <prefix>_IMPORT_NOTES.md (how to import them).
    Returns {name: path}: map names for standalone, file roles (base_color, orm, ...) for engine profiles, then
    "manifest" and "notes"."""
    os.makedirs(out_dir, exist_ok=True)
    written, rows = {}, []
    for row, array in profiles.outputs(maps, params):
        if row["file"].endswith(".exr"):
            exr.write_exr(os.path.join(out_dir, row["file"]), array, "half" if row["bit_depth"] == 16 else "float")
        else:
            io.save_png(os.path.join(out_dir, row["file"]), array, row["bit_depth"])
        written[row["map"]] = os.path.join(out_dir, row["file"])
        rows.append(row)
    path = os.path.join(out_dir, manifest.manifest_name(params))
    written["manifest"] = manifest.write(path, manifest.build(params, rows, maps["height"].shape,
                                                              params.export_profile))
    written["notes"] = os.path.join(out_dir, profiles.notes_name(params))
    with open(written["notes"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write(profiles.import_notes(params, rows))
    return written


def planned_files(maps, params):
    """The file names an export of these maps writes, in order (the web UI lists them before exporting)."""
    names = [row["file"] for row, _ in profiles.outputs(maps, params, build=False)]
    names += [manifest.manifest_name(params), profiles.notes_name(params), f"{params.output_prefix}_params.json"]
    return names + ([pack.file_name(params)] if params.texpack_enabled else [])


def export(maps, out_dir, params):
    """write_outputs plus <prefix>_params.json (itself a preset, with "$output" notes). The CLI and the web export
    both end here, so they write the same files. With texpack_enabled, also <prefix>.pbrpack (pbrgen/pack.py)."""
    written = write_outputs(maps, out_dir, params)
    written["params"] = os.path.join(out_dir, f"{params.output_prefix}_params.json")
    save_json(params, written["params"],
              manifest.params_meta(params, profiles.output_convention(params), params.export_profile))
    if params.texpack_enabled:
        written["texpack"] = pack.write(written["manifest"], params)
    return written
