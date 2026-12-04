"""The complete parameter schema. One JSON preset (flat keys, see Params) fully defines a run.

Pixel-sized parameters (blur sigmas, radii) are in pixels at `reference_size` pixels across and are scaled with the
actual image width, so a preset gives the same look at 512, 1024 or 4096.
"""
import json
from dataclasses import MISSING, asdict, dataclass, field, fields

from .param_help import AFFECTS, AFFECTS_BY_GROUP, HELP
from .profiles import PROFILE_KEYS

TEXPACK_KINDS = ("generic", "bark", "leaf", "ground")


def _p(default, doc, choices=None):
    metadata = {"doc": doc}
    if choices:
        metadata["choices"] = tuple(choices)
    if isinstance(default, (list, dict)):
        return field(default_factory=lambda d=default: type(d)(d), metadata=metadata)
    return field(default=default, metadata=metadata)


@dataclass
class Params:
    # General -------------------------------------------------------------------------------------------------------
    reference_size: int = _p(1024, "Width in pixels at which pixel-sized parameters and normal strength are defined. "
                                   "0 disables the scaling (parameters are raw pixels).")
    resize: int = _p(0, "Centre-crop to a square and resize to this size before processing. 0 keeps the input size.")
    output_prefix: str = _p("Texture", "File name prefix: <prefix>_Height.png, <prefix>_Normal.png, ...")

    # Input ---------------------------------------------------------------------------------------------------------
    input_kind: str = _p("height", "What the input is: a height map, a photo / albedo (height is estimated), a "
                                   "tangent-space normal map (height is integrated), or procedural (no input: the "
                                   "height is generated, see the proc_* parameters).",
                         ("height", "photo", "normal", "procedural"))
    input_channel: str = _p("luma", "How a colour input becomes one channel (height and photo inputs).",
                            ("luma", "average", "r", "g", "b", "a"))
    input_normal_convention: str = _p("opengl", "Green convention of a normal-map input.", ("opengl", "directx"))
    albedo_enabled: bool = _p(False, "Also write the (seamless) colour input as <prefix>_Albedo.png.")

    # Procedural (input_kind = procedural) -------------------------------------------------------------------------
    proc_generator: str = _p("bubbles", "Generator of the procedural height (pbrgen/procedural/): packed bubbles or "
                                        "cells, oriented ropes / ridges, or multi-scale soft billows.",
                             ("bubbles", "ropes", "billows"))
    proc_seed: int = _p(1, "Seed: the same seed gives the same height at every size.")
    proc_layers: str = _p("", "Mix of generators instead of proc_generator: 'generator:mode:weight' items separated by "
                              "commas, mode add / max / multiply, e.g. 'billows:add:1, bubbles:max:0.7'. Layer i uses "
                              "seed proc_seed + i. Empty = proc_generator alone.")
    proc_bubble_min_radius: float = _p(6.0, "Smallest bubble radius (px).")
    proc_bubble_max_radius: float = _p(36.0, "Largest bubble radius (px). Radii in between follow foam's "
                                             "inverse-cubic density (many small, few large), placed largest first.")
    proc_bubble_coverage: float = _p(0.8, "Share of the area the bubbles cover (0..1); dart throwing stops there or "
                                          "when no candidate fits.")
    proc_bubble_overlap: float = _p(0.3, "How far two bubbles may press into each other, as a share of the smaller "
                                         "radius (0 = just touching).")
    proc_bubble_profile: str = _p("hemisphere", "Cross-section of a bubble: hemisphere (spherical cap), dome (softer "
                                                "parabola) or flat (a plateau: cells, stones).",
                                  ("hemisphere", "dome", "flat"))
    proc_rope_direction: float = _p(0.0, "Direction the ropes run in, degrees counter-clockwise from +x (v up).")
    proc_rope_jitter: float = _p(0.0, "How far the direction wanders across the tile, degrees (0 = straight).")
    proc_rope_wavelength: float = _p(48.0, "Distance between neighbouring ropes (px).")
    proc_rope_length: float = _p(192.0, "How far a rope runs before it breaks up (px).")
    proc_rope_sharpness: float = _p(0.5, "0 = soft waves, 1 = sharp ridged crests with round troughs.")
    proc_billow_scale: float = _p(256.0, "Size of the largest billows (px).")
    proc_billow_octaves: int = _p(5, "Number of billow scales, each lacunarity times finer.")
    proc_billow_persistence: float = _p(0.5, "Amplitude of each finer scale relative to the previous one.")
    proc_billow_lacunarity: float = _p(2.0, "Frequency step between scales (non-integer values tile too).")
    proc_billow_softness: float = _p(0.5, "tanh shaping of the sum: higher = cottony masses, lower = creased.")

    # Seamless ------------------------------------------------------------------------------------------------------
    seam_mode: str = _p("none", "How a non-tiling input is made to tile (see pbrgen/seamless.py). none assumes it "
                                "already tiles. periodic (Moisan) for photos: no duplicated content, and the height "
                                "estimate smooths the slope kink. periodic_blend for heights: Moisan plus a narrow "
                                "blend of the fine detail only. offset_blend hides any seam but duplicates content "
                                "(ghost clumps).",
                        ("none", "offset_blend", "histogram_preserving", "periodic", "periodic_blend", "mirror"))
    seam_target: str = _p("source", "Apply to the source image before height estimation, or to the estimated "
                                    "height only (the colour stays as it is).", ("source", "height"))
    seam_blend_width: float = _p(0.25, "Width of the band along the edges where the half-offset copy takes over, "
                                       "as a fraction of the size (0..0.5). 0 = identity.")
    seam_mask_softness: float = _p(1.0, "Share of the band that is a smooth ramp (0..1). 0 = hard switch.")
    seam_detail_sigma: float = _p(4.0, "periodic_blend: detail finer than this Gaussian sigma (px) is blended across "
                                       "the edges; coarser shapes keep Moisan's periodic part untouched.")
    seam_detail_width: float = _p(0.05, "periodic_blend: width of the edge band where the detail is blended, as a "
                                        "fraction of the size (0..0.5). Narrow: little duplicated detail.")

    # Height from a photo (input_kind = photo) ----------------------------------------------------------------------
    photo_flatten_mode: str = _p("blur", "Lighting flatten of a photo. blur: only the log-space de-lighting "
                                         "(photo_delight_sigma). plane / poly2: first divide out a fitted plane or "
                                         "quadratic of the log luminance (a light gradient across the photo), before "
                                         "the seam pass, then the de-lighting.", ("blur", "plane", "poly2"))
    photo_delight_sigma: float = _p(128.0, "Remove lighting larger than this sigma (px), as a ratio. 0 = off.")
    photo_local_contrast_sigma: float = _p(32.0, "Neighbourhood (px) of the local contrast normalisation.")
    photo_local_contrast: float = _p(0.0, "Local contrast normalisation amount (0..1). Evens out flat and busy "
                                          "regions.")
    photo_octaves: int = _p(6, "Number of difference-of-Gaussian bands; sigma doubles per band.")
    photo_base_sigma: float = _p(1.0, "Sigma (px) of the finest band split.")
    photo_weight_micro: float = _p(0.25, "Weight of bands up to 1 px: grain, sensor noise.")
    photo_weight_fine: float = _p(0.6, "Weight of bands of 1..4 px: small pores, sand grains.")
    photo_weight_medium: float = _p(1.0, "Weight of bands of 4..16 px: pebbles, cracks, lumps.")
    photo_weight_large: float = _p(0.6, "Weight of bands above 16 px and the residual: overall shape.")
    photo_crevice_strength: float = _p(0.0, "Push dark narrow features down as cracks (0 = off, ~0.5..2).")
    photo_crevice_radius: float = _p(3.0, "Half-width (px) of what counts as narrow for the crevice emphasis.")

    # Height (the master map) ---------------------------------------------------------------------------------------
    height_invert: bool = _p(False, "Dark is high (e.g. holes or gaps in a light surface).")
    height_highpass: float = _p(0.0, "Remove features larger than this Gaussian sigma (px), e.g. a photo's uneven "
                                     "lighting. 0 = off.")
    height_blur: float = _p(0.0, "Gaussian blur sigma (px) to soften the height. 0 = off.")
    height_dequantize_blur: float = _p(0.0, "Gaussian sigma (px) applied to the raw height before the height chain, "
                                            "to hide the steps of an 8-bit source in normals and slopes. 0 = off; "
                                            "about 0.5..2 for an 8-bit height (a run warns with a suggestion).")
    height_bandpass_low_sigma: float = _p(0.0, "Sharp spectral cut of wavelengths longer than 2 pi sigma (px): "
                                               "removes low-frequency swirls and blotches but keeps everything "
                                               "smaller, unlike the gentle height_highpass. 0 = off.")
    height_normalize: str = _p("percentile", "Range mapping: percentile stretch, tanh soft clip (mean +- "
                                             "height_soft_k std, no flat plates), histogram equalisation, or none.",
                               ("percentile", "tanh", "equalize", "none"))
    height_soft_k: float = _p(1.8, "height_normalize = tanh: z-scores are squashed by tanh(z / k), then stretched "
                                   "to 0..1. Smaller k flattens the extremes more; about 1.5..2.5.")
    height_low_percentile: float = _p(0.5, "Percentile mapped to 0 when height_normalize = percentile.")
    height_high_percentile: float = _p(99.5, "Percentile mapped to 1 when height_normalize = percentile.")
    height_levels_low: float = _p(0.0, "Levels input black point, after normalisation.")
    height_levels_high: float = _p(1.0, "Levels input white point, after normalisation.")
    height_contrast: float = _p(1.0, "Contrast around 0.5. 1 = unchanged.")
    height_gamma: float = _p(1.0, "Gamma (height ** gamma). > 1 sharpens peaks and widens valleys.")
    height_bits: int = _p(16, "Bit depth of the saved height. 8 bits terrace smooth slopes.", (8, 16))
    height_format: str = _p("png", "File format of the height (standalone): png (height_bits), exr_float (32-bit "
                                   "float OpenEXR, ZIP) or exr_half (16-bit float). Godot imports a 16-bit PNG as "
                                   "8 bits, an EXR at full precision.", ("png", "exr_float", "exr_half"))

    # Physical scale --------------------------------------------------------------------------------------------
    tile_size_m: float = _p(0.0, "Real-world size of one tile in metres. With height_range_m, the normal and the "
                                 "slope are physical (normal_strength is derived and ignored). 0 = off.")
    height_range_m: float = _p(0.0, "Height difference in metres between white and black in the height. Used with "
                                    "tile_size_m. 0 = off.")

    # Normal --------------------------------------------------------------------------------------------------------
    normal_enabled: bool = _p(True, "Write the normal map.")
    normal_strength: float = _p(4.0, "Slope multiplier (height units per pixel at reference_size).")
    normal_convention: str = _p("opengl", "opengl: green up (Unity, Blender). directx: green down (Unreal).",
                                ("opengl", "directx"))
    normal_method: str = _p("sobel", "Gradient filter: sobel (smoother) or central differences (sharper).",
                            ("sobel", "central"))
    normal_suffix_convention: bool = _p(False, "Name the normal file after its convention: <prefix>_Normal_GL.png "
                                               "or <prefix>_Normal_DX.png (standalone export).")

    # Ambient occlusion ---------------------------------------------------------------------------------------------
    ao_enabled: bool = _p(True, "Write the AO map.")
    ao_radii: list = _p([2.0, 6.0, 16.0], "Gaussian sigmas (px) of the neighbourhoods compared with each pixel.")
    ao_strength: float = _p(3.0, "How dark a given depth below the neighbourhood gets.")
    ao_power: float = _p(1.0, "Gamma applied to the AO. > 1 darkens.")

    # Curvature -----------------------------------------------------------------------------------------------------
    curvature_enabled: bool = _p(True, "Write the curvature map (0.5 flat, bright convex, dark concave).")
    curvature_radii: list = _p([1.0, 4.0], "Scales (px) averaged: small = fine edges, large = broad shapes.")
    curvature_strength: float = _p(8.0, "Contrast of the curvature around 0.5.")

    # Cavity --------------------------------------------------------------------------------------------------------
    cavity_enabled: bool = _p(True, "Write the cavity map (white, dark only in crevices).")
    cavity_radius: float = _p(1.0, "Scale (px) of the crevices.")
    cavity_strength: float = _p(8.0, "How dark the crevices get.")

    # Roughness -----------------------------------------------------------------------------------------------------
    roughness_enabled: bool = _p(True, "Write the roughness map.")
    roughness_min: float = _p(0.35, "Roughness of the smoothest areas (convex, high, open).")
    roughness_max: float = _p(0.85, "Roughness of the roughest areas (crevices).")
    roughness_cavity_weight: float = _p(1.0, "Weight of 1 - cavity (crevices rougher).")
    roughness_curvature_weight: float = _p(0.5, "Weight of 1 - curvature (convex edges smoother).")
    roughness_height_weight: float = _p(0.0, "Weight of 1 - height (low areas rougher).")
    roughness_contrast: float = _p(1.0, "Contrast of the combined term before mapping to [min, max].")
    smoothness_enabled: bool = _p(False, "Also write smoothness = 1 - roughness (Unity's convention).")

    # Threshold mask ------------------------------------------------------------------------------------------------
    # Tone --------------------------------------------------------------------------------------------------------
    tone_enabled: bool = _p(False, "Write <prefix>_Tone.png: brightness variation for the albedo, from the height's "
                                   "own shading plus the source's clump-scale variation and fine grain (the AWP foam "
                                   "mat detail G). Linear, band-limited: no large blotches.")
    tone_height_weight: float = _p(0.55, "Weight of the height detail (height minus a 40 px blur) in the tone.")
    tone_band_weight: float = _p(0.30, "Weight of the source's clump-scale variation (luminance minus a 24 px blur).")
    tone_grain_weight: float = _p(0.15, "Weight of the source's fine grain (luminance minus a 2 px blur).")

    # Slope ---------------------------------------------------------------------------------------------------------
    slope_enabled: bool = _p(False, "Write <prefix>_Slope.png: the baked slope dH/dx (R) and dH/dv (G, v up), signed, "
                                    "16-bit, encoded 0.5 + 0.5 * slope / slope_scale. A shader reads it instead of "
                                    "taking screen derivatives of a filtered height. Units: height units per tile, or "
                                    "metres per metre with the physical scale.")
    slope_scale: float = _p(0.0, "Slope that maps to 0 / 1 in the slope map. 0 = automatic (the largest slope, "
                                 "rounded up); the value used is in the manifest.")
    slope_pack_height: bool = _p(False, "Also write <prefix>_SlopeHeight.png, 16-bit RGBA: R, G slope, B and A height.")

    mask_enabled: bool = _p(False, "Write a threshold mask of the highest parts of the height.")
    mask_coverage: float = _p(0.5, "Share of the area that is white.")
    mask_softness: float = _p(0.02, "Anti-aliasing width, in height units.")

    # Channel packing -----------------------------------------------------------------------------------------------
    metallic: float = _p(0.0, "Constant metallic value, available to packing as 'metallic'.")
    pack_enabled: bool = _p(True, "Write a packed RGBA texture.")
    pack_suffix: str = _p("MaskMap", "File suffix of the packed texture.")
    pack_channels: str = _p("rgba", "rgba: four channels. rg: only R and G (B written as 0, no alpha), for a BC5 "
                                    "two-channel texture, e.g. pack_r = ao, pack_g = tone.", ("rgba", "rg"))
    pack_r: str = _p("metallic", "Source of R: a map name, 'normal.x', a constant like '0.5', '1-<map>'.")
    pack_g: str = _p("ao", "Source of G.")
    pack_b: str = _p("1", "Source of B (detail mask in a Unity mask map).")
    pack_a: str = _p("1-roughness", "Source of A (smoothness in a Unity mask map).")

    # Export --------------------------------------------------------------------------------------------------------
    export_profile: str = _p("standalone", "Files to write (pbrgen/profiles.py): standalone = the loose maps chosen "
                                           "here; unity_urp, unity_hdrp, unreal, godot = that engine's material set "
                                           "with its channel packing, normal convention, 16-bit height, a manifest "
                                           "and import notes.", PROFILE_KEYS)

    # Texture pack (.pbrpack, pbrgen/pack.py) ------------------------------------------------------------------
    texpack_enabled: bool = _p(False, "Also write <prefix>.pbrpack: one file (a zip of the manifest, the PNG maps "
                                      "and a small descriptor) that AskrGarden imports into a PBR Material node in "
                                      "one step.")
    texpack_kind: str = _p("generic", "What the set is for. It only chooses the material defaults the importer "
                                      "applies: bark and ground opaque and one-sided; leaf cut-out (mask, cutoff "
                                      "0.5) and two-sided; generic sets nothing.", TEXPACK_KINDS)
    texpack_name: str = _p("", "Name of the material and of the folder the pack unpacks into (letters, digits, "
                               "'.', '_', '-'). Empty = the output prefix.")
    texpack_alpha_mode: str = _p("auto", "Alpha of the material: opaque, mask (cut-out by the albedo's alpha) or "
                                         "auto (what the kind says).", ("auto", "opaque", "mask"))
    texpack_alpha_cutoff: float = _p(0.5, "Alpha below this is cut away when the alpha mode is mask (0..1).")
    texpack_double_sided: str = _p("auto", "Render both faces: on, off or auto (what the kind says).",
                                   ("auto", "on", "off"))
    texpack_atlas: str = _p("", "Leaf atlas regions: 'u0, v0, u1, v1' rectangles inside 0..1 separated by ';' (v "
                                "down as in glTF, the leaf base at v1), e.g. '0,0,0.5,1; 0.5,0,1,1'. Empty = the "
                                "whole texture is one leaf.")
    texpack_translucency: float = _p(0.0, "How much light passes through the material (leaves), 0..1. 0 = not "
                                          "written.")

    # ---------------------------------------------------------------------------------------------------------------
    def validate(self):
        for f in fields(self):
            choices = f.metadata.get("choices")
            value = getattr(self, f.name)
            if choices and value not in choices:
                raise ValueError(f"{f.name} = {value!r}; expected one of {choices}")
        if not 0.0 <= self.seam_blend_width <= 0.5:
            raise ValueError("seam_blend_width must be in [0, 0.5]")
        if not 0.0 <= self.seam_mask_softness <= 1.0:
            raise ValueError("seam_mask_softness must be in [0, 1]")
        if not 1 <= self.photo_octaves <= 12:
            raise ValueError("photo_octaves must be in [1, 12]")
        if not 0.0 <= self.photo_local_contrast <= 1.0:
            raise ValueError("photo_local_contrast must be in [0, 1]")
        if not 0.0 <= self.mask_coverage <= 1.0:
            raise ValueError("mask_coverage must be in [0, 1]")
        if not 0.0 <= self.proc_bubble_coverage <= 1.0:
            raise ValueError("proc_bubble_coverage must be in [0, 1]")
        if self.proc_bubble_min_radius <= 0 or self.proc_bubble_max_radius <= 0:
            raise ValueError("proc_bubble_min_radius and proc_bubble_max_radius must be > 0")
        if self.proc_rope_wavelength <= 0 or self.proc_rope_length <= 0 or self.proc_billow_scale <= 0:
            raise ValueError("proc_rope_wavelength, proc_rope_length and proc_billow_scale must be > 0")
        if not 1 <= self.proc_billow_octaves <= 12:
            raise ValueError("proc_billow_octaves must be in [1, 12]")
        if self.input_kind == "procedural":
            from .procedural import parse_layers  # validates the syntax of proc_layers
            parse_layers(self.proc_layers)
        if not 0.0 <= self.seam_detail_width <= 0.5:
            raise ValueError("seam_detail_width must be in [0, 0.5]")
        if self.tile_size_m < 0.0 or self.height_range_m < 0.0 or self.slope_scale < 0.0:
            raise ValueError("tile_size_m, height_range_m and slope_scale must be >= 0")
        if self.height_soft_k <= 0.0:
            raise ValueError("height_soft_k must be > 0")
        if self.height_dequantize_blur < 0.0:
            raise ValueError("height_dequantize_blur must be >= 0")
        if self.roughness_min > self.roughness_max:
            raise ValueError("roughness_min must not exceed roughness_max")
        if not 0.0 <= self.texpack_alpha_cutoff <= 1.0 or not 0.0 <= self.texpack_translucency <= 1.0:
            raise ValueError("texpack_alpha_cutoff and texpack_translucency must be in [0, 1]")
        if self.texpack_enabled:
            from . import pack  # PackError is a ValueError: bad name, bad atlas, non-PNG maps
            pack.check(self)
        return self

    def physical(self):
        """True when tile_size_m and height_range_m are both set: normals and slopes in real units."""
        return self.tile_size_m > 0 and self.height_range_m > 0

    def effective_normal_strength(self, width):
        """normal_strength, or the physical one: height_range_m / tile_size_m slope per tile, in the units
        derive.normal_map expects (per pixel at reference_size, or per pixel when reference_size is 0)."""
        if not self.physical():
            return self.normal_strength
        return self.height_range_m / self.tile_size_m * (self.reference_size or width)

    def pack_spec_full(self):
        """The pack spec as written: R, G, B, A, or R, G and B = 0 for pack_channels = rg."""
        if self.pack_channels == "rg":
            return {"R": self.pack_r, "G": self.pack_g, "B": "0"}
        return self.pack_spec()

    def pixel_scale(self, width):
        """Factor applied to pixel-sized parameters for an image `width` pixels across."""
        return width / float(self.reference_size) if self.reference_size else 1.0

    def photo_weights(self):
        return {"micro": self.photo_weight_micro, "fine": self.photo_weight_fine,
                "medium": self.photo_weight_medium, "large": self.photo_weight_large}

    def pack_spec(self):
        return {"R": self.pack_r, "G": self.pack_g, "B": self.pack_b, "A": self.pack_a}

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        known = {f.name for f in fields(cls)}
        unknown = sorted(set(data) - known)
        if unknown:
            raise KeyError(f"unknown parameter(s): {unknown}")
        return cls(**{key: _coerce(key, value) for key, value in data.items()}).validate()


_TYPES = {"int": int, "float": float, "bool": bool, "str": str, "list": list}


def type_name(key):
    hint = {f.name: f.type for f in fields(Params)}[key]
    return hint if isinstance(hint, str) else hint.__name__


def _coerce(key, value):
    """JSON from a UI may send 4 for a float or 512.0 for an int: convert to the field's type, refuse the rest."""
    kind = type_name(key)
    try:
        if kind == "bool" and isinstance(value, bool):
            return value
        if kind == "int" and isinstance(value, (int, float)) and not isinstance(value, bool)                 and float(value).is_integer():
            return int(value)
        if kind == "float" and isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
        if kind == "str" and isinstance(value, str):
            return value
        if kind == "list" and isinstance(value, (list, tuple)):
            return [float(v) for v in value]
    except (TypeError, ValueError):
        pass
    raise ValueError(f"{key} = {value!r}; expected {kind}")


# UI grouping, in display order: the first prefix that matches a key wins.
GROUPS = (
    ("General", ("reference_size", "resize", "output_prefix")),
    ("Input", ("input_", "albedo_")),
    ("Procedural", ("proc_",)),
    ("Seam", ("seam_",)),
    ("Photo", ("photo_",)),
    ("Physical", ("tile_size_m", "height_range_m")),
    ("Height", ("height_",)),
    ("Normal", ("normal_",)),
    ("AO", ("ao_",)),
    ("Curvature", ("curvature_",)),
    ("Cavity", ("cavity_",)),
    ("Roughness", ("roughness_", "smoothness_")),
    ("Tone", ("tone_",)),
    ("Slope", ("slope_",)),
    ("Mask", ("mask_",)),
    ("Pack", ("metallic", "pack_")),
    ("Export", ("export_",)),
    ("Texture pack", ("texpack_",)),
)

# Suggested slider ranges (min, max, step) for numeric parameters. Values outside are still accepted.
RANGES = {
    "reference_size": (0, 4096, 256), "resize": (0, 4096, 256),
    "seam_blend_width": (0.0, 0.5, 0.01), "seam_mask_softness": (0.0, 1.0, 0.05),
    "proc_seed": (0, 9999, 1), "proc_bubble_min_radius": (1.0, 64.0, 0.5),
    "proc_bubble_max_radius": (2.0, 128.0, 1.0), "proc_bubble_coverage": (0.1, 1.0, 0.05),
    "proc_bubble_overlap": (0.0, 0.9, 0.05), "proc_rope_direction": (-180.0, 180.0, 1.0),
    "proc_rope_jitter": (0.0, 90.0, 1.0), "proc_rope_wavelength": (4.0, 256.0, 1.0),
    "proc_rope_length": (8.0, 1024.0, 4.0), "proc_rope_sharpness": (0.0, 1.0, 0.05),
    "proc_billow_scale": (16.0, 1024.0, 8.0), "proc_billow_octaves": (1, 8, 1),
    "proc_billow_persistence": (0.1, 0.9, 0.05), "proc_billow_lacunarity": (1.5, 3.0, 0.05),
    "proc_billow_softness": (0.0, 4.0, 0.05),
    "seam_detail_sigma": (0.5, 32.0, 0.5), "seam_detail_width": (0.0, 0.25, 0.01),
    "height_bandpass_low_sigma": (0.0, 128.0, 1.0), "height_soft_k": (0.5, 5.0, 0.05),
    "photo_delight_sigma": (0.0, 512.0, 4.0), "photo_local_contrast_sigma": (2.0, 256.0, 2.0),
    "photo_local_contrast": (0.0, 1.0, 0.05), "photo_octaves": (1, 10, 1), "photo_base_sigma": (0.5, 8.0, 0.25),
    "photo_weight_micro": (0.0, 2.0, 0.05), "photo_weight_fine": (0.0, 2.0, 0.05),
    "photo_weight_medium": (0.0, 2.0, 0.05), "photo_weight_large": (0.0, 2.0, 0.05),
    "photo_crevice_strength": (0.0, 3.0, 0.05), "photo_crevice_radius": (1.0, 12.0, 1.0),
    "height_highpass": (0.0, 512.0, 4.0), "height_blur": (0.0, 16.0, 0.25), "height_dequantize_blur": (0.0, 4.0, 0.05),
    "height_low_percentile": (0.0, 20.0, 0.5), "height_high_percentile": (80.0, 100.0, 0.5),
    "height_levels_low": (0.0, 1.0, 0.01), "height_levels_high": (0.0, 1.0, 0.01),
    "height_contrast": (0.1, 4.0, 0.05), "height_gamma": (0.2, 4.0, 0.05),
    "normal_strength": (0.0, 40.0, 0.25),
    "ao_strength": (0.0, 10.0, 0.1), "ao_power": (0.2, 4.0, 0.05),
    "curvature_strength": (0.0, 40.0, 0.5), "cavity_radius": (0.5, 16.0, 0.5), "cavity_strength": (0.0, 60.0, 0.5),
    "roughness_min": (0.0, 1.0, 0.01), "roughness_max": (0.0, 1.0, 0.01),
    "roughness_cavity_weight": (0.0, 2.0, 0.05), "roughness_curvature_weight": (0.0, 2.0, 0.05),
    "roughness_height_weight": (0.0, 2.0, 0.05), "roughness_contrast": (0.1, 4.0, 0.05),
    "mask_coverage": (0.0, 1.0, 0.01), "mask_softness": (0.001, 0.2, 0.001), "metallic": (0.0, 1.0, 0.01),
    "tile_size_m": (0.0, 20.0, 0.1), "height_range_m": (0.0, 1.0, 0.005), "tone_height_weight": (0.0, 1.0, 0.05),
    "tone_band_weight": (0.0, 1.0, 0.05), "tone_grain_weight": (0.0, 1.0, 0.05), "slope_scale": (0.0, 200.0, 1.0),
    "texpack_alpha_cutoff": (0.0, 1.0, 0.01), "texpack_translucency": (0.0, 1.0, 0.01),
}


def group_of(key):
    for group, prefixes in GROUPS:
        if any(key == p or (p.endswith("_") and key.startswith(p)) for p in prefixes):
            return group
    return "Other"


def defaults():
    return Params()


def affects_of(key):
    """Output maps a parameter changes (see param_help.AFFECTS)."""
    return list(AFFECTS.get(key) or AFFECTS_BY_GROUP.get(group_of(key), ()))


def describe():
    """Every parameter: {key: {"default", "doc", "help_en", "help_pt", "tip_en", "tip_pt", "affects", "choices",
    "type", "group", "range"}}. The one source for `pbrgen params` and the web UI; help_en is the field doc."""
    out = {}
    for f in fields(Params):
        default = f.default if f.default is not MISSING else f.default_factory()
        help_pt, tip_pt, tip_en = HELP[f.name]
        out[f.name] = {"default": default, "doc": f.metadata["doc"], "help_en": f.metadata["doc"],
                       "help_pt": help_pt, "tip_en": tip_en, "tip_pt": tip_pt, "affects": affects_of(f.name),
                       "choices": f.metadata.get("choices"), "type": type_name(f.name), "group": group_of(f.name),
                       "range": RANGES.get(f.name)}
    return out


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return Params.from_dict(strip_meta(data))


def strip_meta(data):
    """Drops the "$..." keys of a preset or <prefix>_params.json ("$comment", "$output"): notes, not parameters."""
    return {key: value for key, value in data.items() if not str(key).startswith("$")}


def save_json(params, path, meta=None):
    """Writes the parameters (a valid preset). meta, if given, goes first under "$output": notes for a reader
    (normal convention, manifest file) that load_json and every preset reader skip."""
    data = ({"$output": meta} if meta else {}) | params.to_dict()
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
