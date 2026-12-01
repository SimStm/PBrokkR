"""Engine export profiles: which files an export writes, how their channels are packed and how to import them.

The single source of truth for the CLI (`--profile`, `--set export_profile=...`), the server (`/api/profiles`, the
planned file list of `/api/run`, `/api/export`) and the web UI's Export step. The pipeline is the same for every
profile: only this export layer differs.

    standalone   loose maps, as before (normal convention, maps and height bits chosen by the user)
    unity_urp    Unity 6 URP Lit: BaseMap, Normal (OpenGL), MetallicSmoothness (R metal, A smooth), Occlusion, Height
    unity_hdrp   Unity 6 HDRP Lit: BaseColor, Normal (OpenGL), MaskMap (R metal, G AO, B detail, A smooth), Height
    unreal       Unreal Engine 5: T_<name>_BC, _N (DirectX), _ORM (R AO, G rough, B metal), _H
    godot        Godot 4 StandardMaterial3D / ORMMaterial3D: albedo, normal (OpenGL), orm (R AO, G rough, B metal),
                 height (white = high)

Engine profiles always write their whole set: the per-map *_enabled switches, normal_convention, height_bits and
pack_* only shape the standalone export. The base colour is written for photo inputs (it is the seamless photo).
"""
from dataclasses import dataclass, field

import numpy as np

from . import derive, manifest

PROFILE_KEYS = ("standalone", "unity_urp", "unity_hdrp", "unreal", "godot")
# The maps an engine profile needs from the pipeline, whatever the *_enabled switches say.
ENGINE_MAPS = ("height", "normal", "ao", "roughness")


@dataclass(frozen=True)
class FileSpec:
    role: str            # manifest key: base_color, normal, orm, ...
    suffix: str          # file name: <name><suffix>.png
    source: str          # albedo | normal | height | ao | pack
    channels: object     # "RGB", "gray" or {"R": ..., ...} for packed files
    bits: int
    color_space: str     # sRGB or linear
    texture_type: str    # import setting
    srgb: object         # True, False or a sentence (engines that decide sRGB by usage)
    compression: str
    slot: str            # material slot
    pack: dict = None    # channel sources for source = pack (pbrgen.derive.resolve_channel syntax)
    extension: str = ".png"  # ".exr": one-channel float OpenEXR (pbrgen/exr.py)


@dataclass(frozen=True)
class Profile:
    key: str
    engine: str
    label_en: str
    label_pt: str
    summary_en: str
    summary_pt: str
    normal_convention: str = None  # None: params.normal_convention (standalone)
    name_prefix: str = ""          # Unreal: "T_"
    files: tuple = ()
    material: tuple = ()           # material setup lines for the import notes
    caveats: tuple = field(default_factory=tuple)


_SMOOTHNESS = "1-roughness"

PROFILES = {
    "standalone": Profile(
        "standalone", "any", "Standalone (loose maps)", "Standalone (mapas soltos)",
        "Loose maps as chosen below: you pick the normal convention, the maps and the height bits.",
        "Mapas soltos como escolhidos abaixo: você escolhe a convenção do normal, os mapas e os bits da altura.",
        material=("Import each map with the colour space listed above: sRGB for the albedo, linear for the rest.",
                  "Normal map: import as a normal map in an engine that matches its convention (see the table)."),
    ),
    "unity_urp": Profile(
        "unity_urp", "Unity 6 URP (Lit)", "Unity 6 URP (Lit)", "Unity 6 URP (Lit)",
        "URP Lit set: BaseMap, Normal (OpenGL), MetallicSmoothness (R metallic, A smoothness), Occlusion, Height.",
        "Conjunto do URP Lit: BaseMap, Normal (OpenGL), MetallicSmoothness (R metálico, A smoothness), Occlusion, "
        "Height.",
        normal_convention="opengl",
        files=(
            FileSpec("base_color", "_BaseMap", "albedo", "RGB", 8, "sRGB", "Default", True,
                     "High Quality (BC7)", "Base Map"),
            FileSpec("normal", "_Normal", "normal", "RGB", 8, "linear", "Normal map", "n/a (Normal map type)",
                     "High Quality (BC5)", "Normal Map"),
            FileSpec("metallic_smoothness", "_MetallicSmoothness", "pack",
                     {"R": "metallic", "G": "0", "B": "0", "A": _SMOOTHNESS}, 8, "linear", "Default", False,
                     "High Quality (BC7), Alpha Source = Input Texture Alpha", "Metallic Map",
                     pack={"R": "metallic", "G": "0", "B": "0", "A": _SMOOTHNESS}),
            FileSpec("occlusion", "_Occlusion", "ao", "gray (URP Lit reads G)", 8, "linear", "Default", False,
                     "Normal Quality (BC1); not Single Channel (URP Lit reads G, which an R8 format leaves at 0)",
                     "Occlusion Map"),
            FileSpec("height", "_Height", "height", "gray (URP Lit reads G)", 16, "linear", "Default", False,
                     "None; keep an RGB(A) format (URP Lit's parallax reads G: R16 / Single Channel leave it at 0)",
                     "Height Map"),
        ),
        material=("Shader Universal Render Pipeline/Lit, Workflow Mode = Metallic.",
                  "Metallic Map = _MetallicSmoothness, Smoothness Source = Metallic Alpha; the Smoothness slider "
                  "multiplies the alpha (leave it at 1).",
                  "Normal Map = _Normal (Texture Type Normal map), Occlusion Map = _Occlusion, "
                  "Height Map = _Height (parallax scale about 0.005 to 0.08)."),
        caveats=("URP Lit's parallax is a single offset step that reads 8 bits of G; the 16-bit height keeps full "
                 "precision for terrain, tessellation or a custom shader that reads R from Format R16.",),
    ),
    "unity_hdrp": Profile(
        "unity_hdrp", "Unity 6 HDRP (Lit)", "Unity 6 HDRP (Lit)", "Unity 6 HDRP (Lit)",
        "HDRP Lit set: BaseColor, Normal (OpenGL), MaskMap (R metallic, G AO, B detail mask, A smoothness), Height.",
        "Conjunto do HDRP Lit: BaseColor, Normal (OpenGL), MaskMap (R metálico, G AO, B máscara de detalhe, "
        "A smoothness), Height.",
        normal_convention="opengl",
        files=(
            FileSpec("base_color", "_BaseColor", "albedo", "RGB", 8, "sRGB", "Default", True,
                     "High Quality (BC7)", "Base Map"),
            FileSpec("normal", "_Normal", "normal", "RGB", 8, "linear", "Normal map", "n/a (Normal map type)",
                     "High Quality (BC5)", "Normal Map (Tangent space)"),
            FileSpec("mask_map", "_MaskMap", "pack", {"R": "metallic", "G": "ao", "B": "1", "A": _SMOOTHNESS}, 8,
                     "linear", "Default", False, "High Quality (BC7)", "Mask Map",
                     pack={"R": "metallic", "G": "ao", "B": "1", "A": _SMOOTHNESS}),
            FileSpec("height", "_Height", "height", "gray", 16, "linear", "Default", False,
                     "None, Format R16 (keeps the 16 bits)", "Height Map"),
        ),
        material=("Shader HDRP/Lit. Base Map = _BaseColor, Mask Map = _MaskMap (the Metallic and Smoothness sliders "
                  "become remap ranges: leave 0..1), Normal Map = _Normal (Tangent space).",
                  "Height Map = _Height with Displacement Mode Pixel (parallax occlusion) or Vertex / Tessellation; "
                  "Parametrization Min / Max (or Amplitude) sets the real depth."),
    ),
    "unreal": Profile(
        "unreal", "Unreal Engine 5", "Unreal Engine 5", "Unreal Engine 5",
        "UE5 set: T_<name>_BC, _N (DirectX, green down), _ORM (R AO, G roughness, B metallic), _H (16-bit).",
        "Conjunto do UE5: T_<nome>_BC, _N (DirectX, verde para baixo), _ORM (R AO, G roughness, B metálico), "
        "_H (16 bits).",
        normal_convention="directx",
        name_prefix="T_",
        files=(
            FileSpec("base_color", "_BC", "albedo", "RGB", 8, "sRGB", "Texture (Compression Default)", True,
                     "Default (DXT1/5, BC1/3) or BC7", "Base Color"),
            FileSpec("normal", "_N", "normal", "RGB", 8, "linear", "Normal map", False,
                     "Normalmap (BC5); Flip Green Channel off (the file is already DirectX)", "Normal"),
            FileSpec("orm", "_ORM", "pack", {"R": "ao", "G": "roughness", "B": "metallic"}, 8, "linear",
                     "Texture (Compression Masks)", False, "Masks (no sRGB)",
                     "R -> Ambient Occlusion, G -> Roughness, B -> Metallic",
                     pack={"R": "ao", "G": "roughness", "B": "metallic"}),
            FileSpec("height", "_H", "height", "gray", 16, "linear", "Texture (Compression Grayscale)", False,
                     "Grayscale (G8/16: a 16-bit source stays G16); or HDR / Single Float for full range",
                     "Displacement (Nanite tessellation) or Bump Offset / Parallax Occlusion Mapping"),
        ),
        material=("Base Color <- T_<name>_BC.RGB; Normal <- T_<name>_N.RGB (sampler type Normal).",
                  "One sampler on T_<name>_ORM with sampler type Masks: R -> Ambient Occlusion, G -> Roughness, "
                  "B -> Metallic.",
                  "T_<name>_H: Displacement input with Nanite tessellation (UE 5.3+), or a Bump Offset / "
                  "ParallaxOcclusionMapping node."),
        caveats=("The Grayscale compression keeping 16 bits for a 16-bit source is how UE5 behaves to the best of "
                 "pbrgen's knowledge: check the texture's Format in the editor (G16) after import.",),
    ),
    "godot": Profile(
        "godot", "Godot 4", "Godot 4 (ORMMaterial3D)", "Godot 4 (ORMMaterial3D)",
        "Godot 4 set: albedo, normal (OpenGL, Godot expects Y+), orm (R AO, G roughness, B metallic), height "
        "(float EXR, white = high).",
        "Conjunto do Godot 4: albedo, normal (OpenGL, o Godot espera Y+), orm (R AO, G roughness, B metálico), "
        "height (EXR float, branco = alto).",
        normal_convention="opengl",
        files=(
            FileSpec("base_color", "_albedo", "albedo", "RGB", 8, "sRGB", "Texture2D",
                     "by usage (the albedo slot reads sRGB)", "VRAM Compressed", "Albedo > Texture"),
            FileSpec("normal", "_normal", "normal", "RGB", 8, "linear", "Texture2D, Normal Map = Enable",
                     "by usage (linear)", "VRAM Compressed (RGTC / BC5 for normal maps)", "Normal Map > Texture"),
            FileSpec("orm", "_orm", "pack", {"R": "ao", "G": "roughness", "B": "metallic"}, 8, "linear",
                     "Texture2D", "by usage (linear)", "VRAM Compressed", "ORM > Texture (ORMMaterial3D)",
                     pack={"R": "ao", "G": "roughness", "B": "metallic"}),
            FileSpec("height", "_height", "height", "R (one-channel EXR)", 32, "linear", "Texture2D",
                     "by usage (linear)", "Lossless (no VRAM compression for heights); 32-bit float OpenEXR",
                     "Height > Texture (Flip Texture off)", extension=".exr"),
        ),
        material=("ORMMaterial3D: Albedo > Texture = _albedo, ORM > Texture = _orm, Normal Map > Texture = _normal.",
                  "Height > Texture = _height with Height enabled and Flip Texture off: Godot 4 reads white as "
                  "high (heightmap_flip_texture turns a Godot 3 depth map, white = deep, around)."),
        caveats=("The height is a 32-bit float OpenEXR (channel R): Godot's PNG importer converts 16-bit PNGs to "
                 "8 bits per channel (drivers/png/png_driver_common.cpp), its EXR importer keeps the float.",),
    ),
}


def get(key):
    if key not in PROFILES:
        raise ValueError(f"unknown export_profile '{key}'; expected one of {PROFILE_KEYS}")
    return PROFILES[key]


def is_engine(params):
    return params.export_profile != "standalone"


def required_maps(params):
    """Maps the export needs whatever the *_enabled switches say (empty for standalone)."""
    if not is_engine(params):
        return ()
    return ENGINE_MAPS + (("albedo",) if params.input_kind == "photo" else ())


def output_convention(params):
    return get(params.export_profile).normal_convention or params.normal_convention


def base_name(params):
    profile = get(params.export_profile)
    name = params.output_prefix
    return name if not profile.name_prefix or name.startswith(profile.name_prefix) else profile.name_prefix + name


def _normal_in(normal, source_convention, target_convention):
    if source_convention == target_convention:
        return normal
    flipped = normal.copy()
    flipped[..., 1] = 1.0 - flipped[..., 1]
    return flipped


_EXR = {"exr_float": ("float", 32), "exr_half": ("half", 16)}


def _standalone(maps, params):
    from .pipeline import output_suffix, slope_fields  # the standalone names stay defined next to OUTPUT_NAMES
    out = []
    slope_scale = None
    for name, array in maps.items():
        extension, bits, extra = ".png", 8, {}
        if name == "height" and params.height_format in _EXR:
            extension, bits = ".exr", _EXR[params.height_format][1]
            extra = {"format": f"OpenEXR {params.height_format[4:]}, channel R, ZIP"}
        elif name == "height":
            bits = params.height_bits
        elif name in ("slope", "slope_height"):
            bits = 16
            if slope_scale is None:
                slope_scale = slope_fields(maps["height"], params)[2]
            extra = {"slope_scale": slope_scale, "decode": "slope = (value * 2 - 1) * slope_scale",
                     "slope_units": "metres per metre" if params.physical() else "height units (0..1) per tile",
                     "import": {"texture_type": "Default", "srgb": False,
                                "compression": "None, 16 bits per channel (RGBA64 / RGBA16 UNorm): never 8-bit"}}
        elif name == "packed" and params.pack_channels == "rg":
            extra = {"import": {"texture_type": "Default", "srgb": False,
                                "compression": "BC5 (two channels: R and G)"}}
        file_name = f"{params.output_prefix}_{output_suffix(name, params)}{extension}"
        out.append((manifest.entry(name, file_name, array, bits, params, extra=extra), array))
    return out


def outputs(maps, params, build=True):
    """[(manifest row, float array or None)] in write order. build=False only plans the names (for the UI)."""
    if not is_engine(params):
        return _standalone(maps, params) if build else [(row, None) for row, _ in _standalone(maps, params)]
    profile = get(params.export_profile)
    name = base_name(params)
    target = output_convention(params)
    shape = maps["height"].shape
    rows = []
    for spec in profile.files:
        if spec.source == "albedo" and "albedo" not in maps:
            continue
        row = {"map": spec.role, "file": f"{name}{spec.suffix}{spec.extension}", "channels": spec.channels,
               "bit_depth": spec.bits, "color_space": spec.color_space, "content": spec.slot,
               "import": {"texture_type": spec.texture_type, "srgb": spec.srgb, "compression": spec.compression,
                          "material_slot": spec.slot}}
        if spec.source == "normal":
            row["normal_convention"] = target
            row["green"] = manifest.GREEN[target]
        array = None
        if build:
            if spec.source == "pack":
                sources = dict(maps, metallic=np.full(shape, params.metallic, dtype=np.float32))
                array = derive.pack_channels(sources, spec.pack)
                if "A" not in spec.pack:
                    array = array[..., :3]
            elif spec.source == "normal":
                array = _normal_in(maps["normal"], params.normal_convention, target)
            else:
                array = maps[spec.source]
        rows.append((row, array))
    return rows


def notes_name(params):
    return f"{params.output_prefix}_IMPORT_NOTES.md"


def _srgb_text(value):
    return "on" if value is True else "off" if value is False else str(value)


def import_notes(params, rows):
    """Markdown with the exact import settings of every written file, for the profile's engine."""
    profile = get(params.export_profile)
    convention = output_convention(params)
    lines = [f"# Import notes: {params.output_prefix} ({profile.label_en})", "",
             f"Written by pbrgen, export profile `{profile.key}`. Normal convention: **{convention}**, green "
             f"{manifest.GREEN[convention]}. Row 0 of every PNG is the top of the texture. Machine-readable: "
             f"`{manifest.manifest_name(params)}`.", ""]
    if profile.files:
        lines += ["| File | Holds | Channels | Bits | Colour space | sRGB | Texture type | Compression | Slot |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for row in rows:
            imp = row["import"]
            channels = row["channels"] if isinstance(row["channels"], str) else \
                ", ".join(f"{c} {s}" for c, s in row["channels"].items())
            lines.append(f"| `{row['file']}` | {row['map']} | {channels} | {row['bit_depth']} | {row['color_space']} "
                         f"| {_srgb_text(imp['srgb'])} | {imp['texture_type']} | {imp['compression']} "
                         f"| {imp['material_slot']} |")
        if not any(row["map"] == "base_color" for row in rows):
            lines += ["", "No base colour file: the input was not a photo (a height or normal map has no colour)."]
    else:
        lines += ["| File | Holds | Channels | Bits | Colour space |", "| --- | --- | --- | --- | --- |"]
        for row in rows:
            channels = row["channels"] if isinstance(row["channels"], str) else \
                ", ".join(f"{c} {s}" for c, s in row["channels"].items())
            lines.append(f"| `{row['file']}` | {row['content']} | {channels} | {row['bit_depth']} "
                         f"| {row['color_space']} |")
    lines += ["", "## Material", ""] + [f"- {line}" for line in profile.material]
    lines += ["", "## Notes", "",
              "- sRGB on only for the base colour; every packed, normal, AO and height file is linear data.",
              "- Heights are 16-bit greyscale PNG or float EXR: keep them uncompressed, in the format the height "
              "row gives."]
    lines += [f"- {line}" for line in profile.caveats]
    return "\n".join(lines) + "\n"


def describe():
    """For /api/profiles and the UI: labels, one-line summaries and the fixed normal convention."""
    return {key: {"engine": p.engine, "label_en": p.label_en, "label_pt": p.label_pt, "summary_en": p.summary_en,
                  "summary_pt": p.summary_pt, "normal_convention": p.normal_convention,
                  "files": [{"role": f.role, "suffix": f.suffix, "channels": f.channels, "bits": f.bits,
                             "color_space": f.color_space} for f in p.files]}
            for key, p in PROFILES.items()}
