"""The complete parameter schema. One JSON preset (flat keys, see Params) fully defines a run.

Pixel-sized parameters (blur sigmas, radii) are in pixels at `reference_size` pixels across and are scaled with the
actual image width, so a preset gives the same look at 512, 1024 or 4096.
"""
import json
from dataclasses import MISSING, asdict, dataclass, field, fields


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
    input_channel: str = _p("luma", "How a colour input becomes height.",
                            ("luma", "average", "r", "g", "b", "a"))
    # TODO(step 2): input_seamless / input_seam_blend for pipeline.make_input_seamless.
    # TODO(step 3): height_source = "photo" for pipeline.estimate_height_from_photo.

    # Height (the master map) ---------------------------------------------------------------------------------------
    height_invert: bool = _p(False, "Dark is high (e.g. holes or gaps in a light surface).")
    height_highpass: float = _p(0.0, "Remove features larger than this Gaussian sigma (px), e.g. a photo's uneven "
                                     "lighting. 0 = off.")
    height_blur: float = _p(0.0, "Gaussian blur sigma (px) to soften the height. 0 = off.")
    height_normalize: str = _p("percentile", "Range mapping: percentile stretch, histogram equalisation, or none.",
                               ("percentile", "equalize", "none"))
    height_low_percentile: float = _p(0.5, "Percentile mapped to 0 when height_normalize = percentile.")
    height_high_percentile: float = _p(99.5, "Percentile mapped to 1 when height_normalize = percentile.")
    height_levels_low: float = _p(0.0, "Levels input black point, after normalisation.")
    height_levels_high: float = _p(1.0, "Levels input white point, after normalisation.")
    height_contrast: float = _p(1.0, "Contrast around 0.5. 1 = unchanged.")
    height_gamma: float = _p(1.0, "Gamma (height ** gamma). > 1 sharpens peaks and widens valleys.")
    height_bits: int = _p(16, "Bit depth of the saved height. 8 bits terrace smooth slopes.", (8, 16))

    # Normal --------------------------------------------------------------------------------------------------------
    normal_enabled: bool = _p(True, "Write the normal map.")
    normal_strength: float = _p(4.0, "Slope multiplier (height units per pixel at reference_size).")
    normal_convention: str = _p("opengl", "opengl: green up (Unity, Blender). directx: green down (Unreal).",
                                ("opengl", "directx"))
    normal_method: str = _p("sobel", "Gradient filter: sobel (smoother) or central differences (sharper).",
                            ("sobel", "central"))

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
    mask_enabled: bool = _p(False, "Write a threshold mask of the highest parts of the height.")
    mask_coverage: float = _p(0.5, "Share of the area that is white.")
    mask_softness: float = _p(0.02, "Anti-aliasing width, in height units.")

    # Channel packing -----------------------------------------------------------------------------------------------
    metallic: float = _p(0.0, "Constant metallic value, available to packing as 'metallic'.")
    pack_enabled: bool = _p(True, "Write a packed RGBA texture.")
    pack_suffix: str = _p("MaskMap", "File suffix of the packed texture.")
    pack_r: str = _p("metallic", "Source of R: a map name, 'normal.x', a constant like '0.5', '1-<map>'.")
    pack_g: str = _p("ao", "Source of G.")
    pack_b: str = _p("1", "Source of B (detail mask in a Unity mask map).")
    pack_a: str = _p("1-roughness", "Source of A (smoothness in a Unity mask map).")

    # ---------------------------------------------------------------------------------------------------------------
    def validate(self):
        for f in fields(self):
            choices = f.metadata.get("choices")
            value = getattr(self, f.name)
            if choices and value not in choices:
                raise ValueError(f"{f.name} = {value!r}; expected one of {choices}")
        if not 0.0 <= self.mask_coverage <= 1.0:
            raise ValueError("mask_coverage must be in [0, 1]")
        if self.roughness_min > self.roughness_max:
            raise ValueError("roughness_min must not exceed roughness_max")
        return self

    def pixel_scale(self, width):
        """Factor applied to pixel-sized parameters for an image `width` pixels across."""
        return width / float(self.reference_size) if self.reference_size else 1.0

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
        return cls(**data).validate()


def defaults():
    return Params()


def describe():
    """{key: {"default", "doc", "choices"}} for every parameter, e.g. for generating a UI later."""
    out = {}
    for f in fields(Params):
        default = f.default if f.default is not MISSING else f.default_factory()
        out[f.name] = {"default": default, "doc": f.metadata["doc"], "choices": f.metadata.get("choices")}
    return out


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    data.pop("$comment", None)
    return Params.from_dict(data)


def save_json(params, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(params.to_dict(), fh, indent=2)
        fh.write("\n")
