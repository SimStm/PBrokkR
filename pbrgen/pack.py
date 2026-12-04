"""Texture packs: one <prefix>.pbrpack file (a zip) that AskrGarden imports into a PBR Material node in one step.

A pack is flat: the <prefix>_manifest.json written by the export (byte for byte), every PNG it lists, and a small
descriptor, pbrpack.json, with what a manifest does not say (what the set is for, alpha and two-sided flags, leaf
atlas regions). Format, version 1: knowledge/product/texture-pack.md; the authoritative copy is the "Texture pack"
section of TreeGenerator/knowledge/product/textures-and-materials.md (reader: treegen/texpack.py).

The writer is deterministic: sorted members, 1980-01-01 time stamps, fixed attributes and compression level, so the
CLI and the web export write the same bytes (tests/test_pack.py).
"""
import json
import os
import re
import zipfile

from . import __version__

PACK_FORMAT = "pbrpack"
PACK_VERSION = 1
DESCRIPTOR = "pbrpack.json"
EXTENSION = ".pbrpack"
KINDS = ("generic", "bark", "leaf", "ground")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# The limits AskrGarden's reader enforces; the writer refuses to make a pack it would reject.
MAX_MEMBERS = 64
MAX_MEMBER_BYTES = 64 * 1024 * 1024
MAX_TOTAL_BYTES = 256 * 1024 * 1024
_NAME = re.compile(r"^[A-Za-z0-9._-]{1,80}$")
_ZIP_TIME = (1980, 1, 1, 0, 0, 0)
# What a kind means for the material when texpack_alpha_mode / texpack_double_sided are "auto" (the reader applies
# the same defaults, so "auto" writes nothing).
KIND_DEFAULTS = {"generic": {}, "bark": {"alpha_mode": "opaque", "double_sided": False},
                 "ground": {"alpha_mode": "opaque", "double_sided": False},
                 "leaf": {"alpha_mode": "mask", "alpha_cutoff": 0.5, "double_sided": True}}


class PackError(ValueError):
    """The pack cannot be written (the message says why)."""


def parse_atlas(text):
    """texpack_atlas -> [[u0, v0, u1, v1], ...]. Rectangles are separated by ';', their four numbers by ',' or
    spaces; all inside 0..1 with u1 > u0 and v1 > v0 (v down, as in glTF). Empty text = no atlas."""
    rects = []
    for chunk in (text or "").split(";"):
        if not chunk.strip():
            continue
        try:
            values = [float(v) for v in chunk.replace(",", " ").split()]
        except ValueError:
            raise PackError(f"texpack_atlas: '{chunk.strip()}' is not four numbers") from None
        if len(values) != 4 or not all(0.0 <= v <= 1.0 for v in values) or values[2] <= values[0] \
                or values[3] <= values[1]:
            raise PackError(f"texpack_atlas: '{chunk.strip()}' must be u0, v0, u1, v1 inside 0..1 with u1 > u0 and "
                            "v1 > v0")
        rects.append(values)
    if len(rects) > 64:
        raise PackError("texpack_atlas: at most 64 rectangles")
    return rects


def pack_name(params):
    """The material's name in the pack: texpack_name, or the output prefix."""
    name = params.texpack_name.strip() or params.output_prefix
    if not _NAME.match(name):
        raise PackError(f"texpack_name '{name}' may only use letters, digits, '.', '_' and '-' (at most 80)")
    return name


def file_name(params):
    return params.output_prefix + EXTENSION


def material_block(params):
    """The descriptor's "material" block: only what the user set ("auto" values are left to the kind)."""
    block = {}
    if 0.01 <= params.tile_size_m <= 100.0:
        block["tile_size_m"] = params.tile_size_m
    alpha = params.texpack_alpha_mode
    if alpha != "auto":
        block["alpha_mode"] = alpha
    if (alpha if alpha != "auto" else KIND_DEFAULTS[params.texpack_kind].get("alpha_mode")) == "mask":
        block["alpha_cutoff"] = params.texpack_alpha_cutoff
    if params.texpack_double_sided != "auto":
        block["double_sided"] = params.texpack_double_sided == "on"
    atlas = parse_atlas(params.texpack_atlas)
    if atlas:
        block["atlas"] = atlas
    if params.texpack_translucency > 0.0:
        block["translucency_factor"] = params.texpack_translucency
    return block


def descriptor(params, manifest_file):
    """pbrpack.json as a dict (key order is the file's order)."""
    data = {"format": PACK_FORMAT, "pack_version": PACK_VERSION, "generator": f"pbrgen {__version__}",
            "name": pack_name(params), "kind": params.texpack_kind, "manifest": manifest_file}
    block = material_block(params)
    if block:
        data["material"] = block
    return data


def check(params):
    """Raises PackError when these parameters cannot give a pack (called by Params.validate, so the CLI and the web
    app refuse before running)."""
    pack_name(params)
    parse_atlas(params.texpack_atlas)
    if params.export_profile == "godot" or (params.export_profile == "standalone" and params.height_format != "png"):
        raise PackError("a texture pack holds PNG maps only: use height_format = png and a profile other than godot "
                        "(or turn texpack_enabled off)")


def write(manifest_path, params, out_path=None):
    """Writes <out_dir>/<prefix>.pbrpack from the manifest on disk and the maps it lists (beside it). Returns the
    path. The manifest goes in byte for byte."""
    check(params)
    folder = os.path.dirname(os.path.abspath(manifest_path))
    manifest_file = os.path.basename(manifest_path)
    with open(manifest_path, "rb") as fh:
        members = {manifest_file: fh.read()}
    for row in json.loads(members[manifest_file].decode("utf-8"))["files"]:
        name = row["file"]
        if name != os.path.basename(name) or not name.lower().endswith(".png"):
            raise PackError(f"a texture pack holds PNG maps beside the manifest only, not '{name}'")
        with open(os.path.join(folder, name), "rb") as fh:
            members[name] = fh.read()
        if not members[name].startswith(PNG_SIGNATURE):
            raise PackError(f"{name} is not a PNG file")
    members[DESCRIPTOR] = (json.dumps(descriptor(params, manifest_file), indent=2) + "\n").encode("utf-8")
    if len(members) > MAX_MEMBERS or any(len(data) > MAX_MEMBER_BYTES for data in members.values()) \
            or sum(len(data) for data in members.values()) > MAX_TOTAL_BYTES:
        raise PackError(f"the pack is too large for a reader (at most {MAX_MEMBERS} files, 64 MiB each, 256 MiB)")
    out_path = out_path or os.path.join(folder, file_name(params))
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, _ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3  # the same header bytes on every system
            archive.writestr(info, members[name], compresslevel=6)
    return out_path
