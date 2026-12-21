"""Command line interface.

    pbrokkr-cli generate [INPUT] [-p PRESET] [-o OUT_DIR] [--set KEY=VALUE ...] [--macro NAME=VALUE ...]
                    [--kind height|photo|normal|procedural] [--size N] [--profile PROFILE] [--pack [KIND]]
                    [--sheet]
    pbrokkr-cli batch GLOB_OR_DIR -p PRESET -o OUT_DIR [--set ...] [--macro ...] [--kind ...] [--size N] [--sheet]
    pbrokkr-cli params [--json] [--lang en|pt]
    pbrokkr-cli macros
    pbrokkr-cli preset new NAME [--from PRESET] [--set KEY=VALUE ...] [--macro NAME=VALUE ...] [--force]
    pbrokkr-cli serve [--port 8765] [--open | --app] [--exit-when-closed] [--library DIR]
    pbrokkr-cli mcp [--library DIR]
    pbrokkr-cli manifest                                  the Forge app contract (pbrgen/interop.py): name, version,
    pbrokkr-cli call FEATURE [--args JSON|@FILE]          features; and one feature (an MCP tool) with JSON in and out

PRESET is a path to a JSON file or the name of one in presets/ ("photo_rock" = presets/photo_rock.json).
INPUT may be left out for a procedural run: `pbrokkr-cli generate --kind procedural -p proc_bubbles --size 1024`.
--macro applies a simple-mode macro (see pbrgen/macros.py and `pbrokkr-cli macros`), the same as the web UI's simple
mode: preset, then --set, then the macros, then --set again, so an explicit --set wins over a macro.
Every run writes <prefix>_params.json next to its outputs: the exact parameters used, itself a preset, so
`pbrokkr-cli generate INPUT -p <prefix>_params.json` reproduces the run.

Exit codes: 0 success, 1 the run failed, 2 bad usage (unknown key, bad value, missing input).
"""
import argparse
import glob
import json
import os
import sys
import time
import typing
from dataclasses import fields

from . import __version__, macros as macro_lib, pipeline, procedural
from .params import TEXPACK_KINDS, Params, describe, strip_meta
from .profiles import PROFILE_KEYS
from .sheet import contact_sheet

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESETS_DIR = os.path.join(PROJECT_ROOT, "presets")
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".bmp", ".webp")
_FIELD_TYPES = {f.name: f.type for f in fields(Params)}


class UsageError(Exception):
    """Bad input from the user: reported without a traceback, exit code 2."""


# ---------------------------------------------------------------------------------------------------------------
# Parameters

def _type_of(key):
    hint = _FIELD_TYPES[key]
    if isinstance(hint, str):  # annotations may be strings
        hint = {"int": int, "float": float, "bool": bool, "str": str, "list": list}[hint]
    return typing.get_origin(hint) or hint


def parse_value(key, text):
    """Parses a --set value into the type of parameter `key`."""
    if key not in _FIELD_TYPES:
        raise UsageError(f"unknown parameter '{key}' (see `pbrokkr-cli params`)")
    kind = _type_of(key)
    text = text.strip()
    try:
        if kind is bool:
            lowered = text.lower()
            if lowered in ("1", "true", "yes", "on"):
                return True
            if lowered in ("0", "false", "no", "off"):
                return False
            raise ValueError("expected true/false")
        if kind is int:
            return int(text)
        if kind is float:
            return float(text)
        if kind is list:
            text = text.strip("[]")
            return [float(item) for item in text.split(",") if item.strip()]
        return text
    except ValueError as exc:
        raise UsageError(f"bad value for {key}: '{text}' ({exc})") from None


def parse_overrides(pairs):
    overrides = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise UsageError(f"--set expects KEY=VALUE, got '{pair}'")
        key, value = pair.split("=", 1)
        key = key.strip().replace("-", "_")
        overrides[key] = parse_value(key, value)
    return overrides


def parse_macros(pairs):
    values = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise UsageError(f"--macro expects NAME=VALUE, got '{pair}'")
        name, value = pair.split("=", 1)
        name = name.strip().replace("-", "_")
        try:
            values[name] = macro_lib.parse_value(name, value)
        except ValueError as exc:
            raise UsageError(str(exc)) from None
    return values


def resolve_preset_path(name_or_path):
    candidates = [name_or_path, os.path.join(PRESETS_DIR, name_or_path),
                  os.path.join(PRESETS_DIR, name_or_path + ".json")]
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    raise UsageError(f"preset not found: '{name_or_path}' (a JSON path or a name in {PRESETS_DIR})")


def load_preset_dict(name_or_path):
    if not name_or_path:
        return {}
    path = resolve_preset_path(name_or_path)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        raise UsageError(f"preset {path} is not valid JSON: {exc}") from None
    if not isinstance(data, dict):
        raise UsageError(f"preset {path} must hold a JSON object")
    return strip_meta(data)


def build_params(preset=None, overrides=None, default_prefix=None, macros=None):
    """Defaults <- preset <- overrides <- macros <- overrides. The prefix falls back to default_prefix if neither
    the preset nor the overrides set it."""
    data = load_preset_dict(preset)
    data.update(overrides or {})
    if macros:
        try:
            base = Params.from_dict(data).to_dict()
        except (KeyError, ValueError, TypeError) as exc:
            raise UsageError(f"invalid parameters: {exc.args[0] if exc.args else exc}") from None
        data = macro_lib.effective_params(base, overrides, macros)
    # The default prefix "Texture" in a preset means "not chosen": name the outputs after the input instead.
    if default_prefix and data.get("output_prefix", Params.output_prefix) == Params.output_prefix:
        data["output_prefix"] = default_prefix
    try:
        return Params.from_dict(data)
    except (KeyError, ValueError, TypeError) as exc:
        message = exc.args[0] if exc.args else str(exc)
        raise UsageError(f"invalid parameters: {message}") from None


def _common_overrides(args):
    overrides = parse_overrides(args.set)
    if args.kind:
        overrides["input_kind"] = args.kind
    if args.size is not None:
        overrides["resize"] = args.size
    if args.profile:
        overrides["export_profile"] = args.profile
    if getattr(args, "pack", None):
        overrides["texpack_enabled"] = True
        overrides["texpack_kind"] = args.pack
    return overrides


# ---------------------------------------------------------------------------------------------------------------
# Commands

def generate_one(input_path, params, out_dir, sheet=False, out=None):
    out = out or sys.stdout  # resolved per call, so redirected stdout is honoured
    label = input_path or f"procedural:{procedural_stem(params)}"
    if input_path and not os.path.isfile(input_path):
        raise UsageError(f"input not found: {input_path}")
    timings, warnings = {}, []
    start = time.perf_counter()
    try:
        maps = pipeline.run(params, input_path, timings, warnings)
    except (OSError, ValueError) as exc:
        raise UsageError(f"cannot process {input_path}: {exc}") from None
    derive_seconds = time.perf_counter() - start
    start = time.perf_counter()
    written = pipeline.export(maps, out_dir, params)
    if sheet:
        sheet_path = os.path.join(out_dir, f"{params.output_prefix}_sheet.png")
        contact_sheet([(f"{os.path.basename(label)} ({params.input_kind})", maps)], sheet_path)
        written["sheet"] = sheet_path
    write_seconds = time.perf_counter() - start

    height = maps["height"]
    print(f"{os.path.normpath(label) if input_path else label} -> {os.path.normpath(out_dir)}  "
          f"[{params.input_kind}, {height.shape[1]}x{height.shape[0]}]", file=out)
    steps = ", ".join(f"{k} {v:.3f}" for k, v in timings.items() if v >= 0.0005)
    print(f"  time: derive {derive_seconds:.2f} s ({steps}); write {write_seconds:.2f} s", file=out)
    for name in written:
        print(f"  {name:<11} {os.path.normpath(written[name])}", file=out)
    for warning in warnings:
        print(f"warning: {os.path.basename(label)}: {warning['message']}", file=sys.stderr)
    return written


def procedural_stem(params):
    return procedural.stem(params)


def cmd_generate(args):
    if args.input:
        stem = os.path.splitext(os.path.basename(args.input))[0]
        params = build_params(args.preset, _common_overrides(args), default_prefix=stem,
                              macros=parse_macros(args.macro))
    else:
        # No INPUT: only a procedural run (input_kind from --kind or the preset) can go on.
        params = build_params(args.preset, _common_overrides(args), macros=parse_macros(args.macro))
        if params.input_kind != "procedural":
            raise UsageError("INPUT is required unless the input kind is procedural (--kind procedural or a "
                             "proc_* preset)")
        stem = procedural_stem(params)
        if params.output_prefix == Params.output_prefix:
            params = Params.from_dict(dict(params.to_dict(), output_prefix=stem))
    out_dir = args.out or os.path.join("out", stem)
    generate_one(args.input, params, out_dir, args.sheet)
    return 0


def find_inputs(pattern):
    if os.path.isdir(pattern):
        paths = [os.path.join(pattern, name) for name in sorted(os.listdir(pattern))]
    else:
        paths = sorted(glob.glob(pattern, recursive=True))
    return [p for p in paths if os.path.isfile(p) and p.lower().endswith(IMAGE_EXTENSIONS)]


def cmd_batch(args):
    inputs = find_inputs(args.inputs)
    if not inputs:
        raise UsageError(f"no images match '{args.inputs}'")
    overrides = _common_overrides(args)
    macros = parse_macros(args.macro)
    failures = 0
    start = time.perf_counter()
    for path in inputs:
        stem = os.path.splitext(os.path.basename(path))[0]
        # Each input gets its own prefix so outputs never collide in the shared out_dir.
        params = build_params(args.preset, dict(overrides, output_prefix=stem), macros=macros)
        try:
            generate_one(path, params, args.out, args.sheet)
        except UsageError as exc:
            failures += 1
            print(f"error: {exc}", file=sys.stderr)
    print(f"batch: {len(inputs) - failures}/{len(inputs)} done in {time.perf_counter() - start:.2f} s")
    return 1 if failures else 0


def cmd_params(args):
    info = describe()
    if args.json:
        print(json.dumps(info, indent=2, default=list))
        return 0
    lang = args.lang
    if hasattr(sys.stdout, "reconfigure"):  # Portuguese help on a cp1252 Windows console
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass
    for key, entry in info.items():
        choices = f"  {{{', '.join(str(c) for c in entry['choices'])}}}" if entry["choices"] else ""
        typical = f"  [{entry['range'][0]} .. {entry['range'][1]}]" if entry["range"] else ""
        print(f"{key} = {json.dumps(entry['default'])}{choices}{typical}")
        print(f"    {entry['help_' + lang]}")
        print(f"    {'dica' if lang == 'pt' else 'tip'}: {entry['tip_' + lang]}")
        print(f"    {'afeta' if lang == 'pt' else 'affects'}: {', '.join(entry['affects'])}")
    return 0


def cmd_macros(args):
    for name, (kind, low, high, neutral) in macro_lib.MACROS.items():
        span = "on/off" if kind == "bool" else f"{low} .. {high}"
        print(f"{name:<13} {span:<12} neutral {json.dumps(neutral)}")
    return 0


def cmd_preset_new(args):
    name = args.name[:-5] if args.name.endswith(".json") else args.name
    if not name or any(c in name for c in "/\\:"):
        raise UsageError(f"preset name must be a plain file name, got '{args.name}'")
    path = os.path.join(PRESETS_DIR, name + ".json")
    if os.path.exists(path) and not args.force:
        raise UsageError(f"preset exists: {path} (use --force to overwrite)")
    overrides = parse_overrides(args.set)
    params = build_params(args.from_preset, overrides, macros=parse_macros(args.macro))
    data = params.to_dict()
    if "output_prefix" not in overrides:
        data.pop("output_prefix")  # a preset is for many inputs: outputs are named after each input
    os.makedirs(PRESETS_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    print(path)
    return 0


def cmd_serve(args):
    from . import server  # imported here: the other commands do not need http.server
    try:
        return server.serve(args.port, args.open, args.app, args.library, args.exit_when_closed)
    except OSError as exc:
        raise UsageError(f"cannot listen on 127.0.0.1:{args.port}: {exc}") from None


# ---------------------------------------------------------------------------------------------------------------

def cmd_mcp(args):
    from . import mcp_server  # imported here: the other commands do not need it
    return mcp_server.serve(args.library)


def _print_json(obj):
    sys.stdout.write(json.dumps(obj, indent=2, ensure_ascii=False, default=list) + "\n")
    sys.stdout.flush()


def cmd_manifest(args):
    """The Forge app manifest: name, version and every feature (the MCP tools) with its input schema."""
    from . import interop, mcp_server
    _print_json(interop.manifest(mcp_server.feature_manifest()))
    return 0


def cmd_call(args):
    """Run one feature (an MCP tool) with JSON arguments and print its JSON result (the Forge app contract)."""
    from . import mcp_server
    raw = args.args
    try:
        if raw.startswith("@"):
            with open(raw[1:], encoding="utf-8") as fh:
                raw = fh.read()
        arguments = json.loads(raw)
    except (OSError, ValueError) as exc:
        _print_json({"error": f"--args: {exc}", "status": 400})
        return 1
    if not isinstance(arguments, dict):
        _print_json({"error": "--args must be a JSON object", "status": 400})
        return 1
    code, out = mcp_server.call_feature(args.name, arguments, args.library)
    _print_json(out)
    if code:
        print(f"{PROG}: {out.get('error')}", file=sys.stderr)
    return code


def _register():
    """Leave this app's entry in the Forge apps registry (pbrgen/interop.py); never fails a command."""
    try:
        from . import interop
        from .library import Library
        interop.register_self(Library(None).root)
    except Exception:  # noqa: BLE001 - the registry is a convenience for other apps
        pass


def _add_run_options(parser):
    parser.add_argument("-o", "--out", help="output directory (generate: default out/<input name>)")
    parser.add_argument("--set", action="append", metavar="KEY=VALUE",
                        help="override a parameter; repeatable; lists as comma-separated numbers")
    parser.add_argument("--macro", action="append", metavar="NAME=VALUE",
                        help="apply a simple-mode macro (see `pbrokkr-cli macros`); repeatable")
    parser.add_argument("--kind", choices=("height", "photo", "normal", "procedural"),
                        help="shortcut for --set input_kind=...")
    parser.add_argument("--size", type=int, help="shortcut for --set resize=N")
    parser.add_argument("--profile", choices=PROFILE_KEYS,
                        help="export profile (engine file set), shortcut for --set export_profile=...")
    parser.add_argument("--pack", nargs="?", const="generic", choices=TEXPACK_KINDS, metavar="KIND",
                        help="also write <prefix>.pbrpack, a texture pack for AskrGarden; KIND is generic (default), "
                             "bark, leaf or ground (shortcut for --set texpack_enabled=true --set texpack_kind=KIND)")
    parser.add_argument("--sheet", action="store_true", help="also write a labelled contact sheet")


PROG = "pbrokkr-cli"  # the program's name; `python -m pbrgen` and the pbrgen launchers run the same parser


def build_parser(prog=PROG):
    parser = argparse.ArgumentParser(prog=prog, description="PBrokkR: tileable PBR maps from a height, photo or "
                                                            "normal map, or from a procedural generator.")
    parser.add_argument("--version", action="version", version=f"PBrokkR {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    generate = commands.add_parser("generate", help="derive the maps of one image")
    generate.add_argument("input", nargs="?", help="input image (omit for --kind procedural)")
    generate.add_argument("-p", "--preset", help="preset JSON path or name in presets/")
    _add_run_options(generate)
    generate.set_defaults(handler=cmd_generate)

    batch = commands.add_parser("batch", help="derive the maps of every image in a folder or glob")
    batch.add_argument("inputs", help="folder, or glob such as 'textures/*_Albedo.jpg'")
    batch.add_argument("-p", "--preset", required=True)
    _add_run_options(batch)
    batch.set_defaults(handler=cmd_batch)

    params_cmd = commands.add_parser("params", help="list every parameter with default, choices and doc")
    params_cmd.add_argument("--json", action="store_true")
    params_cmd.add_argument("--lang", choices=("en", "pt"), default="en", help="language of the help text")
    params_cmd.set_defaults(handler=cmd_params)

    macros_cmd = commands.add_parser("macros", help="list the simple-mode macros (--macro NAME=VALUE)")
    macros_cmd.set_defaults(handler=cmd_macros)

    preset = commands.add_parser("preset", help="manage presets")
    preset_commands = preset.add_subparsers(dest="preset_command", required=True)
    preset_new = preset_commands.add_parser("new", help="write presets/NAME.json")
    preset_new.add_argument("name")
    preset_new.add_argument("--from", dest="from_preset", help="start from this preset instead of the defaults")
    preset_new.add_argument("--set", action="append", metavar="KEY=VALUE")
    preset_new.add_argument("--macro", action="append", metavar="NAME=VALUE")
    preset_new.add_argument("--force", action="store_true", help="overwrite an existing preset")
    preset_new.set_defaults(handler=cmd_preset_new)

    serve = commands.add_parser("serve", help="start the local web app (http://127.0.0.1:PORT)")
    serve.add_argument("--port", type=int, default=8765)
    serve.add_argument("--open", action="store_true", help="open the browser")
    serve.add_argument("--app", action="store_true",
                       help="open in its own window (Edge or Chrome app mode; the default browser if neither is found)")
    serve.add_argument("--exit-when-closed", action="store_true",
                       help="stop the server when its window or tab is closed (what the pbrokkr program does)")
    serve.add_argument("--library", metavar="DIR",
                       help="folder for saved materials, exports and layouts (default: the saved setting, else "
                            "<Documents>/PBrokkR)")
    serve.set_defaults(handler=cmd_serve)

    mcp = commands.add_parser("mcp", help="run the MCP server on stdin / stdout (tools for AI agents)")
    mcp.add_argument("--library", metavar="DIR",
                     help="library folder for saved materials and default exports (default: the saved setting, else "
                          "<Documents>/PBrokkR)")
    mcp.set_defaults(handler=cmd_mcp)

    manifest = commands.add_parser("manifest", help="print this app's manifest: name, version and features (Forge "
                                                    "app contract)")
    manifest.set_defaults(handler=cmd_manifest)
    call = commands.add_parser("call", help="run one feature (an MCP tool) with JSON arguments and print its JSON "
                                            "result (Forge app contract)")
    call.add_argument("name", help="feature name, as `manifest` lists them (for example list_presets)")
    call.add_argument("--args", default="{}", metavar="JSON", help="arguments as a JSON object, or @file.json")
    call.add_argument("--library", metavar="DIR",
                      help="library folder (default: the saved setting, else <Documents>/PBrokkR)")
    call.set_defaults(handler=cmd_call)
    return parser


def main(argv=None, prog=PROG):
    parser = build_parser(prog)
    args = parser.parse_args(argv)
    if args.command == "batch" and not args.out:
        parser.error("batch needs -o OUT_DIR")
    _register()
    try:
        return args.handler(args)
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
