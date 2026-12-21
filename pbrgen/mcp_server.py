"""MCP server (Model Context Protocol) over stdio: the pbrgen commands as tools for an AI agent.

    pbrgen mcp [--library DIR]

Standard library only: JSON-RPC 2.0, one JSON message per line on stdin / stdout (the MCP stdio transport). stdout
carries the protocol and nothing else; logs go to stderr. Every tool ends in the same functions as the CLI
(`cli.build_params`, `cli.generate_one`, `pipeline.run` / `pipeline.export`), so a tool call, `pbrokkr-cli generate` and
the web app's export write the same bytes for the same parameters (tests/test_mcp.py).

Tools (see TOOLS for the full descriptions an agent reads):
  generate, batch, preview            run the pipeline: write the maps, or return a small image to look at
  list_params, describe_param         the parameter schema with the help of params.py / param_help.py (en / pt)
  list_presets, get_preset            bundled presets (read-only examples)
  list_macros, list_profiles          simple-mode macros and engine export profiles
  get_library, list_materials, save_material   the user's library folder (the same one the web app uses)
"""
import base64
import glob
import io
import json
import os
import sys
import tempfile

from . import __version__, cli, macros as macro_lib, pipeline, procedural, profiles, thumbnail
from .library import IMAGE_EXTENSIONS, Library, LibraryError, inside, posix
from .params import GROUPS, Params, TEXPACK_KINDS, describe
from .sheet import contact_sheet, lit_preview

SERVER_NAME = "pbrgen"
PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
PREVIEW_MAX = 1024
MAP_NAMES = ("height", "normal", "ao", "curvature", "cavity", "roughness", "smoothness", "mask", "tone", "slope",
             "packed", "albedo")


class ToolError(Exception):
    """A tool call that cannot be done: returned to the agent as a tool result with isError, not a protocol error."""


# ---------------------------------------------------------------------------------------------------------------
# Shared input schema of the tools that run the pipeline

_RUN_PROPERTIES = {
    "input": {"type": "string", "description":
              "Full path of the source image (PNG, JPG, TGA, TIFF, BMP or WebP; 8 or 16 bit). Leave it out for a "
              "procedural run (kind = procedural or a proc_* preset) or when `material` names a saved material that "
              "has its own source image."},
    "kind": {"type": "string", "enum": ["height", "photo", "normal", "procedural"], "description":
             "What the input is. height: a grey height map (bright = high), used as it is. photo: a colour photo or "
             "albedo, the relief is estimated from it and its seamless version is written as the albedo. normal: a "
             "tangent-space normal map, the height is rebuilt from its slopes. procedural: no image, the height is "
             "generated (bubbles, ropes, billows). Default: the preset's input_kind (height when no preset)."},
    "preset": {"type": "string", "description":
               "Starting point: the name of a bundled preset (see list_presets, e.g. photo_rock, proc_bubbles) or the "
               "full path of a preset / <prefix>_params.json file. A preset sets every parameter; `params` and "
               "`macros` then change it."},
    "material": {"type": "string", "description":
                 "Full path of a material saved in the library (see list_materials). Used as the preset, and its "
                 "stored source image is the input unless `input` is given."},
    "params": {"type": "object", "additionalProperties": True, "description":
               "Parameter overrides by name, with JSON values of the parameter's type, e.g. {\"normal_strength\": 12, "
               "\"seam_mode\": \"periodic\", \"ao_enabled\": false}. See list_params / describe_param for the names, "
               "defaults, ranges and what each one affects. Unknown names and out-of-range values are refused."},
    "macros": {"type": "object", "additionalProperties": True, "description":
               "Simple-mode macros, the same sliders as the web app's simple mode, e.g. {\"relief_depth\": 1.8, "
               "\"roughness\": -0.4, \"seamless\": true}. Each one moves several parameters at once (see "
               "list_macros). Order: preset, then params, then macros, then params again, so an explicit parameter "
               "wins over a macro."},
    "size": {"type": "integer", "minimum": 0, "description":
             "Output size in pixels (square). 0 or omitted keeps the input size (1024 for a procedural run)."},
    "profile": {"type": "string", "enum": list(profiles.PROFILE_KEYS), "description":
                "Engine export profile: which files are written, how channels are packed and the normal convention. "
                "standalone (default) writes one PNG per map; unity_urp, unity_hdrp, unreal and godot write that "
                "engine's set plus IMPORT_NOTES.md. See list_profiles."},
}

_RUN_NOTE = ("The parameters are resolved exactly like `pbrokkr-cli generate`: defaults, then the preset (or material), then "
             "params, then macros, then params again.")

TOOLS = [
    {
        "name": "generate",
        "description":
            "Generate the tileable PBR maps of ONE image (or of a procedural generator) and write them to a folder. "
            "From a height map, a photo / albedo or a normal map it makes the final height and derives normal, "
            "ambient occlusion, curvature, cavity, roughness and a packed mask map (plus smoothness, threshold mask, "
            "tone and slope maps when enabled, and the seamless albedo of a photo). Every map comes from the same "
            "final height with wrap-around filters, so the set tiles without seams. Also written: "
            "<prefix>_manifest.json (files, sizes, colour spaces), <prefix>_params.json (the exact parameters, "
            "itself a preset that reproduces the run) and, for an engine profile, <prefix>_IMPORT_NOTES.md. "
            "Same result as the CLI `pbrokkr-cli generate` and the web app's Export. " + _RUN_NOTE +
            " Returns the output folder, the written files by role, the pixel size and any input warnings. "
            "Use `preview` first when you want to look at the result before writing full-size files.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": dict(_RUN_PROPERTIES, **{
            "out_dir": {"type": "string", "description":
                        "Full path of the folder to write into (created when missing; existing files with the same "
                        "names are replaced). Default: <library>/exports/<prefix>, the same folder the web app uses."},
            "prefix": {"type": "string", "description":
                       "File name prefix of the outputs (<prefix>_Height.png, <prefix>_Normal.png, ...). Default: the "
                       "input file name without its extension, or the generator name for a procedural run."},
            "pack": {"type": "string", "enum": list(TEXPACK_KINDS), "description":
                     "Also write <prefix>.pbrpack: one file (a zip of the manifest and the PNG maps) that AskrGarden "
                     "imports as a PBR material. The kind chooses the material defaults: generic, bark, leaf "
                     "(cut-out alpha, two-sided) or ground. Needs PNG heights and not the godot profile."},
            "sheet": {"type": "boolean", "description":
                      "Also write <prefix>_sheet.png, a labelled contact sheet of the main maps."},
        })},
    },
    {
        "name": "batch",
        "description":
            "Generate the maps of EVERY image in a folder or matching a glob, with one preset and the same overrides "
            "for all of them (the CLI `pbrokkr-cli batch`). Each image keeps its own file name as prefix, so the outputs "
            "never collide in the shared output folder. One bad image does not stop the others. Returns, per input, "
            "the written files or the error.",
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["inputs", "out_dir"],
                        "properties": {
            "inputs": {"type": "string", "description":
                       "Full path of a folder (every image directly inside it), or a glob such as "
                       "'D:/textures/*_Albedo.jpg' ('**' matches sub-folders)."},
            "out_dir": {"type": "string", "description": "Full path of the folder all the outputs are written into."},
            "preset": _RUN_PROPERTIES["preset"], "kind": _RUN_PROPERTIES["kind"], "params": _RUN_PROPERTIES["params"],
            "macros": _RUN_PROPERTIES["macros"], "size": _RUN_PROPERTIES["size"], "profile": _RUN_PROPERTIES["profile"],
            "pack": {"type": "string", "enum": list(TEXPACK_KINDS),
                     "description": "Also write one <prefix>.pbrpack per image (see generate)."},
            "sheet": {"type": "boolean", "description": "Also write one contact sheet per image."},
        }},
    },
    {
        "name": "preview",
        "description":
            "Run the pipeline at a small size and RETURN AN IMAGE to look at, without writing anything to the output "
            "folders (the web app's live preview). Use it to judge parameters before `generate`: pixel sizes scale "
            "with the image, so a 256 or 512 px preview shows the same proportions as the full-size result. "
            "view = lit (default) is the surface lit from the upper left, with the albedo of a photo, tiled 2x2 so "
            "seams would show; view = sheet is a labelled contact sheet of height, normal, AO, curvature, cavity and "
            "roughness; any map name returns that single map. The text part of the result gives the size, the "
            "input warnings and min / max / mean of the height. " + _RUN_NOTE,
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": dict(
            {k: v for k, v in _RUN_PROPERTIES.items() if k not in ("size", "profile")}, **{
                "size": {"type": "integer", "minimum": 64, "maximum": PREVIEW_MAX, "description":
                         f"Preview size in pixels, 64..{PREVIEW_MAX} (default 256). Never larger than the input."},
                "view": {"type": "string", "enum": ["lit", "sheet", *MAP_NAMES], "description":
                         "What to return: lit (default), sheet, or one map (height, normal, ao, curvature, cavity, "
                         "roughness, smoothness, mask, tone, slope, packed, albedo). A map that is not enabled or "
                         "does not exist for this input (albedo needs a photo) is an error that names the available "
                         "ones."},
            })},
    },
    {
        "name": "list_params",
        "description":
            "List the parameters of the pipeline (about 150), each with its type, default, typical range or choices "
            "and a one-line description: the CLI `pbrokkr-cli params`. They are grouped (General, Input, Seam, Photo, "
            "Height, Normal, AO, Curvature, Cavity, Roughness, Mask, Pack, Export, Physical, Tone, Slope, Procedural, "
            "Texture pack). Filter with `group` and / or `search` to keep the answer short, then call describe_param "
            "for the full help of the ones you will change. Radii, blurs and the normal strength are defined at "
            "reference_size (1024) pixels and scale with the image.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {
            "group": {"type": "string", "enum": [name for name, _ in GROUPS] + ["Other"],
                      "description": "Only the parameters of this group."},
            "search": {"type": "string", "description":
                       "Only parameters whose name or help contains this text (case-insensitive), e.g. 'crevice'."},
            "lang": {"type": "string", "enum": ["en", "pt"],
                     "description": "Language of the descriptions: en (default) or pt (Brazilian Portuguese)."},
        }},
    },
    {
        "name": "describe_param",
        "description":
            "The full help of one parameter: what it does, a practical tip, its type, default, typical range or "
            "choices, its group and which maps it affects. The same single source as the web app's '?' buttons "
            "(pbrgen/params.py and pbrgen/param_help.py).",
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["name"], "properties": {
            "name": {"type": "string", "description": "The parameter name, e.g. normal_strength."},
            "lang": {"type": "string", "enum": ["en", "pt"], "description": "Language of the help text: en (default) or pt (Brazilian Portuguese)."},
        }},
    },
    {
        "name": "list_presets",
        "description":
            "List the bundled presets (read-only examples in presets/): name, input kind and its note. A preset is a "
            "flat JSON object of parameters; pass its name as `preset` to generate / preview / batch. proc_* presets "
            "need no input image.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "get_preset",
        "description":
            "The parameters a preset (bundled name or full path of a JSON file, including a <prefix>_params.json "
            "written by an earlier run or a library material) changes from the defaults, and its notes. Use it to "
            "see what a starting point does before overriding it.",
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["name"], "properties": {
            "name": {"type": "string", "description": "A bundled preset name or the full path of a preset file."},
        }},
    },
    {
        "name": "list_macros",
        "description":
            "List the simple-mode macros (the CLI `pbrokkr-cli macros`): the eight sliders / switches of the web app's "
            "simple mode, each with its type, range and neutral value. A macro moves several parameters together "
            "(for example relief_depth scales the normal, AO, cavity and curvature strengths), which is the quickest "
            "way to steer a result. Pass them as `macros` to generate / preview / batch.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "list_profiles",
        "description":
            "List the engine export profiles: for each one the files it writes (role, suffix, channel packing, bit "
            "depth, colour space) and the normal-map convention it fixes (OpenGL green = +Y for Unity and Godot, "
            "DirectX for Unreal). Pass the key as `profile` to generate / batch.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "get_library",
        "description":
            "Where the user's PBrokkR library folder is (default <Documents>/PBrokkR, or the folder given with "
            "--library) and its sub-folders: materials/<category>/<name>.json (saved materials), exports/<prefix>/ "
            "(exported maps), layouts/, thumbnails/ and .cache/. The web app uses the same folder.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "list_materials",
        "description":
            "List the materials saved in the library, by category (a category is a sub-folder of materials/). Each "
            "has a name and the full path of its JSON file: pass that path as `material` to generate / preview to "
            "re-open it with its own source image.",
        "inputSchema": {"type": "object", "additionalProperties": False, "properties": {}},
    },
    {
        "name": "save_material",
        "description":
            "Save a set of parameters as a material in the library: <library>/materials/<category>/<name>.json, with "
            "a copy of the source image beside it and a 256 px thumbnail, exactly what the web app's 'Save material' "
            "writes. The material then shows in the web app's Library panel and can be re-opened with `material`. "
            "Nothing is exported: call generate for the maps. " + _RUN_NOTE,
        "inputSchema": {"type": "object", "additionalProperties": False, "required": ["name"],
                        "properties": dict({k: v for k, v in _RUN_PROPERTIES.items() if k not in ("size", "profile")}, **{
            "name": {"type": "string", "description":
                     "Material name (also its file name; letters, digits, spaces, '-', '_' and '.')."},
            "category": {"type": "string", "description":
                         "Category = folder inside materials/, created when missing. Free text; the usual ones are "
                         "rock, ground, sand, bark, wood, foliage, metal, fabric, water, foam, procedural. Empty = "
                         "no category."},
            "overwrite": {"type": "boolean", "description":
                          "Replace a material of the same name in that category. Default false: an existing one is "
                          "an error."},
        })},
    },
]


# ---------------------------------------------------------------------------------------------------------------
# Tools

def _require_abs(path, what):
    if not isinstance(path, str) or not os.path.isabs(path):
        raise ToolError(f"{what} must be a full (absolute) path, got {path!r}")
    return path


def _resolve(args, default_prefix=True):
    """(input path or None, Params, stem) from the shared arguments, the way cmd_generate does it."""
    preset, input_path = args.get("preset"), args.get("input")
    if args.get("material"):
        if preset:
            raise ToolError("give `preset` or `material`, not both")
        preset = _require_abs(args["material"], "material")
        try:
            _, source, _ = Library.read_material(preset)
        except LibraryError as exc:
            raise ToolError(str(exc)) from None
        input_path = input_path or source
    if input_path:
        _require_abs(input_path, "input")
    overrides = dict(args.get("params") or {})
    unknown = sorted(set(overrides) - set(Params.__dataclass_fields__))
    if unknown:
        raise ToolError(f"unknown parameter(s): {', '.join(unknown)} (see list_params)")
    if args.get("kind"):
        overrides["input_kind"] = args["kind"]
    if args.get("size"):
        overrides["resize"] = int(args["size"])
    if args.get("profile"):
        overrides["export_profile"] = args["profile"]
    if args.get("pack"):
        overrides.update(texpack_enabled=True, texpack_kind=args["pack"])
    if args.get("prefix"):
        overrides["output_prefix"] = args["prefix"]
    macros = {}
    for name, value in (args.get("macros") or {}).items():
        try:
            macros[name] = macro_lib.parse_value(name, str(value))
        except ValueError as exc:
            raise ToolError(str(exc)) from None
    stem = os.path.splitext(os.path.basename(input_path))[0] if input_path else None
    try:
        params = cli.build_params(preset, overrides, default_prefix=stem if default_prefix else None, macros=macros)
    except cli.UsageError as exc:
        raise ToolError(str(exc)) from None
    if not input_path:
        if params.input_kind != "procedural":
            raise ToolError("`input` is required unless the input kind is procedural (kind = procedural or a proc_* "
                            "preset) or `material` has its own source image")
        stem = procedural.stem(params)
        if default_prefix and params.output_prefix == Params.output_prefix:
            params = Params.from_dict(dict(params.to_dict(), output_prefix=stem))
    elif not os.path.isfile(input_path):
        raise ToolError(f"input not found: {input_path}")
    return input_path, params, stem


def _generate(library, args):
    input_path, params, _ = _resolve(args)
    out_dir = _require_abs(args["out_dir"], "out_dir") if args.get("out_dir") \
        else library.path("exports", params.output_prefix)
    log = io.StringIO()
    try:
        written = cli.generate_one(input_path, params, out_dir, bool(args.get("sheet")), out=log)
    except cli.UsageError as exc:
        raise ToolError(str(exc)) from None
    return {"out_dir": posix(out_dir), "files": {role: posix(path) for role, path in written.items()},
            "input_kind": params.input_kind, "profile": params.export_profile, "log": log.getvalue().strip()}


def tool_generate(library, args):
    return [_text(_generate(library, args))]


def tool_batch(library, args):
    pattern = _require_abs(args.get("inputs"), "inputs") if not glob.has_magic(str(args.get("inputs"))) \
        else args["inputs"]
    out_dir = _require_abs(args.get("out_dir"), "out_dir")
    inputs = cli.find_inputs(pattern)
    if not inputs:
        raise ToolError(f"no images match '{pattern}'")
    results = []
    for path in inputs:
        one = dict({k: v for k, v in args.items() if k not in ("inputs",)}, input=os.path.abspath(path),
                   prefix=os.path.splitext(os.path.basename(path))[0])
        try:
            results.append({"input": posix(path), "files": _generate(library, one)["files"]})
        except ToolError as exc:
            results.append({"input": posix(path), "error": str(exc)})
    done = sum(1 for r in results if "files" in r)
    return [_text({"out_dir": posix(out_dir), "done": done, "failed": len(results) - done, "results": results})]


def _small_run(input_path, params, size):
    image = pipeline.io.load_image(input_path) if input_path else None
    full = params.resize or (min(image.shape[:2]) if image is not None else procedural.DEFAULT_SIZE)
    small = Params.from_dict(dict(params.to_dict(), resize=min(size, full), export_profile="standalone",
                                  texpack_enabled=False, normal_enabled=True, ao_enabled=True))
    extras, warnings = {}, []
    maps = pipeline.run_array(small, image, {}, extras, warnings=warnings)
    albedo = extras.get("seamless_source") if small.input_kind == "photo" else None
    return maps, albedo, small, warnings


def tool_preview(library, args):
    size = max(64, min(PREVIEW_MAX, int(args.get("size") or 256)))
    view = args.get("view") or "lit"
    input_path, params, stem = _resolve(dict(args, size=None), default_prefix=False)
    try:
        maps, albedo, small, warnings = _small_run(input_path, params, size)
    except (OSError, ValueError) as exc:
        raise ToolError(f"cannot process the input: {exc}") from None
    with tempfile.TemporaryDirectory(prefix="pbrgen-mcp-") as folder:
        target = os.path.join(folder, "view.png")
        if view == "lit":
            pipeline.io.save_png(target, lit_preview(maps["normal"], maps.get("ao"), albedo,
                                                     small.normal_convention), 8)
        elif view == "sheet":
            contact_sheet([(f"{stem} ({small.input_kind})", maps)], target)
        else:
            source = dict(maps, albedo=albedo) if albedo is not None else maps
            if source.get(view) is None:
                raise ToolError(f"no '{view}' map for these parameters; available: "
                                f"{', '.join(k for k, v in source.items() if v is not None)}")
            pipeline.io.save_png(target, source[view], 8)
        with open(target, "rb") as fh:
            data = fh.read()
    height = maps["height"]
    info = {"view": view, "size": [int(height.shape[1]), int(height.shape[0])], "input_kind": small.input_kind,
            "maps": sorted(maps), "height": {"min": round(float(height.min()), 4), "max": round(float(height.max()), 4),
                                             "mean": round(float(height.mean()), 4)},
            "warnings": [w["message"] for w in warnings]}
    return [{"type": "image", "data": base64.b64encode(data).decode("ascii"), "mimeType": "image/png"}, _text(info)]


def _lang(args):
    return "pt" if args.get("lang") == "pt" else "en"


def tool_list_params(library, args):
    lang, group, search = _lang(args), args.get("group"), (args.get("search") or "").lower()
    out = []
    for key, entry in describe().items():
        text = entry[f"help_{lang}"]
        if group and entry["group"] != group:
            continue
        if search and search not in key.lower() and search not in text.lower() and search not in entry["help_en"].lower():
            continue
        row = {"name": key, "group": entry["group"], "type": entry["type"], "default": entry["default"], "help": text}
        if entry["choices"]:
            row["choices"] = list(entry["choices"])
        if entry["range"]:
            row["range"] = list(entry["range"][:2])
        out.append(row)
    return [_text({"count": len(out), "params": out})]


def tool_describe_param(library, args):
    info = describe()
    name = str(args.get("name", "")).strip().replace("-", "_")
    if name not in info:
        close = [k for k in info if name and (name in k or k in name)][:8]
        raise ToolError(f"unknown parameter '{name}'" + (f"; did you mean: {', '.join(close)}" if close else "")
                        + " (see list_params)")
    entry, lang = info[name], _lang(args)
    out = {"name": name, "group": entry["group"], "type": entry["type"], "default": entry["default"],
           "help": entry[f"help_{lang}"], "tip": entry[f"tip_{lang}"], "affects": list(entry["affects"])}
    if entry["choices"]:
        out["choices"] = list(entry["choices"])
    if entry["range"]:
        out["typical_range"] = {"min": entry["range"][0], "max": entry["range"][1], "step": entry["range"][2]}
    return [_text(out)]


def tool_list_presets(library, args):
    out = []
    for name in sorted(os.listdir(cli.PRESETS_DIR)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(cli.PRESETS_DIR, name), encoding="utf-8") as fh:
            data = json.load(fh)
        out.append({"name": name[:-5], "input_kind": data.get("input_kind", Params.input_kind),
                    "note": data.get("$comment", ""), "needs_input": data.get("input_kind") != "procedural"})
    return [_text({"presets": out})]


def tool_get_preset(library, args):
    try:
        path = cli.resolve_preset_path(str(args.get("name", "")))
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
        params = cli.load_preset_dict(path)
        Params.from_dict(params)
    except cli.UsageError as exc:
        raise ToolError(str(exc)) from None
    except (KeyError, ValueError, TypeError) as exc:
        raise ToolError(f"not a valid preset: {exc.args[0] if exc.args else exc}") from None
    defaults = Params().to_dict()
    return [_text({"path": posix(os.path.abspath(path)),
                   "notes": {k: v for k, v in raw.items() if str(k).startswith("$")},
                   "changed_from_defaults": {k: v for k, v in params.items() if defaults.get(k) != v}})]


def tool_list_macros(library, args):
    out = []
    for name, (kind, low, high, neutral) in macro_lib.MACROS.items():
        row = {"name": name, "type": kind, "neutral": neutral}
        if kind != "bool":
            row["range"] = [low, high]
        base = Params().to_dict()
        probe = high if kind != "bool" else True
        moved = macro_lib.apply_macros(dict(base), {name: probe})
        photo = macro_lib.apply_macros(dict(base, input_kind="photo"), {name: probe})
        row["moves"] = sorted({k for k in base if moved.get(k) != base[k]}
                              | {k for k in base if k != "input_kind" and photo.get(k) != base[k]})
        out.append(row)
    return [_text({"macros": out})]


def tool_list_profiles(library, args):
    return [_text({"profiles": profiles.describe()})]


def tool_get_library(library, args):
    return [_text(dict(library.describe(), name="PBrokkR", version=__version__, examples=posix(cli.PRESETS_DIR)))]


def tool_list_materials(library, args):
    listing = library.materials()
    return [_text({"root": listing["root"], "categories": [
        {"name": c["name"], "materials": [{"name": m["name"], "path": m["path"]} for m in c["materials"]]}
        for c in listing["categories"]], "category_suggestions": listing["suggestions"]})]


def tool_save_material(library, args):
    input_path, params, stem = _resolve(args, default_prefix=False)
    try:
        path = library.material_path(args.get("category") or "", args.get("name"))
        if inside(path, cli.PRESETS_DIR):
            raise ToolError("the examples are read-only: save into the library")
        data = params.to_dict()
        if data["output_prefix"] in (Params.output_prefix, stem):
            data.pop("output_prefix")  # same rule as a preset: outputs are named after the input unless told otherwise
        note = library.save_material(path, data, input_path, bool(args.get("overwrite")))
        target, wrote = library.thumb_path(path), False
        if target:
            maps, albedo, small, _ = _small_run(input_path, params, thumbnail.SIZE)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as fh:
                fh.write(thumbnail.png_bytes(maps, albedo, small.normal_convention))
            wrote = True
    except LibraryError as exc:
        raise ToolError(str(exc)) from None
    except (OSError, ValueError) as exc:
        raise ToolError(f"cannot save the material: {exc}") from None
    return [_text({"name": note["name"], "path": posix(path), "source": note.get("source"), "thumbnail": wrote})]


HANDLERS = {"generate": tool_generate, "batch": tool_batch, "preview": tool_preview, "list_params": tool_list_params,
            "describe_param": tool_describe_param, "list_presets": tool_list_presets, "get_preset": tool_get_preset,
            "list_macros": tool_list_macros, "list_profiles": tool_list_profiles, "get_library": tool_get_library,
            "list_materials": tool_list_materials, "save_material": tool_save_material}


def _text(data):
    return {"type": "text", "text": data if isinstance(data, str) else json.dumps(data, indent=1, default=list)}


# ---------------------------------------------------------------------------------------------------------------
# Protocol

INSTRUCTIONS = (
    "pbrgen (PBrokkR) makes tileable PBR texture maps from one image or from a procedural generator. Typical use: "
    "list_presets, then preview with a preset and a few macros until it looks right, then generate into a folder "
    "(with `profile` for a game engine, `pack` for an AskrGarden texture pack). list_params / describe_param explain "
    "every parameter. Paths are full paths on this computer. Nothing leaves the machine.")


def handle(message, library):
    """One JSON-RPC message in, the response dict out (None for a notification)."""
    method, request_id = message.get("method"), message.get("id")
    if request_id is None:
        return None  # notifications (notifications/initialized, cancelled, ...) get no answer
    params = message.get("params") or {}

    def result(value):
        return {"jsonrpc": "2.0", "id": request_id, "result": value}

    if method == "initialize":
        wanted = params.get("protocolVersion")
        return result({"protocolVersion": wanted if wanted in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0],
                       "capabilities": {"tools": {"listChanged": False}},
                       "serverInfo": {"name": SERVER_NAME, "title": "PBrokkR (pbrgen)", "version": __version__},
                       "instructions": INSTRUCTIONS})
    if method == "ping":
        return result({})
    if method == "tools/list":
        return result({"tools": TOOLS})
    if method == "tools/call":
        name = params.get("name")
        handler = HANDLERS.get(name)
        if not handler:
            return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32602, "message": f"unknown tool: {name}"}}
        arguments = params.get("arguments") or {}
        allowed = set(next(t for t in TOOLS if t["name"] == name)["inputSchema"]["properties"])
        try:
            if not isinstance(arguments, dict):
                raise ToolError("arguments must be a JSON object")
            unknown = sorted(set(arguments) - allowed)
            if unknown:
                raise ToolError(f"unknown argument(s) for {name}: {', '.join(unknown)}; it takes: "
                                f"{', '.join(sorted(allowed)) or 'none'}")
            return result({"content": handler(library, arguments), "isError": False})
        except ToolError as exc:
            return result({"content": [_text(f"error: {exc}")], "isError": True})
        except Exception as exc:  # noqa: BLE001 - a tool must answer, never take the server down
            print(f"pbrgen mcp: {name} failed: {exc!r}", file=sys.stderr)
            return result({"content": [_text(f"error: {type(exc).__name__}: {exc}")], "isError": True})
    if method in ("resources/list", "prompts/list", "resources/templates/list"):
        return result({method.split("/")[0]: []} if method != "resources/templates/list" else {"resourceTemplates": []})
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": f"method not found: {method}"}}


def feature_manifest():
    """The tools as features of the Forge app manifest (`pbrokkr-cli manifest`, pbrgen/interop.py)."""
    return [{"name": t["name"], "command": t["name"], "group": "mcp", "title": {"en": t["name"], "pt": t["name"]},
             "summary": {"en": t["description"], "pt": t["description"]}, "input_schema": t["inputSchema"],
             "read_only": t["name"] not in ("generate", "batch", "save_material")} for t in TOOLS]


def call_feature(name, arguments, library_dir=None):
    """`pbrokkr-cli call NAME --args JSON`: one tool through the same path as `tools/call`. Answers (0, result) or
    (1, {"error", "status"}). A tool's JSON text becomes the result; images come back in "images" (base64 PNG)."""
    if name not in HANDLERS:
        import difflib
        near = difflib.get_close_matches(str(name), list(HANDLERS), n=3)
        return 1, {"error": f"unknown feature {name!r}" + (f" (did you mean {', '.join(near)}?)" if near else ""),
                   "status": 404}
    library = Library(os.path.abspath(library_dir) if library_dir else None)
    answer = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                     "params": {"name": name, "arguments": arguments}}, library)["result"]
    texts = [c["text"] for c in answer["content"] if c.get("type") == "text"]
    if answer.get("isError"):
        message = " ".join(texts)
        message = message[len("error: "):] if message.startswith("error: ") else message
        return 1, {"error": message, "status": 404 if "not found" in message else 400}
    data = {}
    for text in texts:
        try:
            value = json.loads(text)
        except ValueError:
            value = {"text": text}
        data.update(value if isinstance(value, dict) else {"result": value})
    images = [{"mimeType": c.get("mimeType"), "data": c.get("data")} for c in answer["content"]
              if c.get("type") == "image"]
    if images:
        data["images"] = images
    return 0, data


def serve(library_dir=None, stdin=None, stdout=None):
    """Reads JSON-RPC messages (one per line) until stdin closes. Returns the exit code."""
    stdin = stdin or sys.stdin.buffer
    stdout = stdout or sys.stdout.buffer
    library = Library(os.path.abspath(library_dir) if library_dir else None)
    print(f"PBrokkR MCP {__version__}: library {library.root}", file=sys.stderr)
    real_stdout, sys.stdout = sys.stdout, sys.stderr  # a stray print() can never corrupt the protocol stream
    try:
        for raw in iter(stdin.readline, b""):
            line = raw.strip()
            if not line:
                continue
            try:
                message = json.loads(line.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
            else:
                if isinstance(message, list):  # batches were removed from MCP; answer each request anyway
                    response = [r for r in (handle(m, library) for m in message if isinstance(m, dict)) if r] or None
                elif isinstance(message, dict):
                    response = handle(message, library)
                else:
                    response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}}
            if response is not None:
                stdout.write(json.dumps(response, ensure_ascii=False, default=list).encode("utf-8") + b"\n")
                stdout.flush()
    finally:
        sys.stdout = real_stdout
    return 0
