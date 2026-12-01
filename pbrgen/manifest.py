"""What each written file holds: <prefix>_manifest.json, and the "$output" notes of <prefix>_params.json.

The manifest lists, per file: the map, its channels, bit depth, colour space (sRGB for colour, linear for data) and,
for normals, the convention. It names files without folders and carries no time stamp, so the CLI and the web
export write the same bytes (tests/test_server.py).
"""
import json
import os

from . import __version__

GREEN = {"opengl": "+Y (green up: Unity, Blender, Godot, three.js)",
         "directx": "-Y (green down: Unreal, 3ds Max, Substance DirectX)"}

# map -> (channels, colour space, content). The packed map's channels come from the pack_* parameters.
MAP_INFO = {
    "height": ("gray", "linear", "height, white = high"),
    "normal": ("RGB", "linear", "tangent-space normal, n * 0.5 + 0.5"),
    "ao": ("gray", "linear", "ambient occlusion, white = open, dark = occluded"),
    "curvature": ("gray", "linear", "curvature, 0.5 flat, bright convex, dark concave"),
    "cavity": ("gray", "linear", "cavity, white, dark only in crevices"),
    "roughness": ("gray", "linear", "roughness, 1 = rough"),
    "smoothness": ("gray", "linear", "smoothness = 1 - roughness"),
    "mask": ("gray", "linear", "threshold mask, white = the highest parts"),
    "albedo": ("RGB", "sRGB", "seamless colour of the input"),
    "packed": ("RGBA", "linear", "channel-packed texture"),
}


def entry(name, file_name, array, bits, params=None, channels=None, convention=None, content=None, extra=None):
    """One manifest row. channels/content default to MAP_INFO; extra adds keys (e.g. import hints)."""
    default_channels, colour_space, default_content = MAP_INFO.get(name, ("gray", "linear", name))
    if channels is None:
        channels = default_channels
        if name == "albedo" and array.ndim == 3 and array.shape[-1] == 4:
            channels = "RGBA"
        if name == "packed" and params is not None:
            channels = params.pack_spec()
    row = {"map": name, "file": file_name, "channels": channels, "bit_depth": bits, "color_space": colour_space,
           "content": content or default_content}
    if name == "normal":
        row["normal_convention"] = convention or (params.normal_convention if params else "opengl")
        row["green"] = GREEN[row["normal_convention"]]
    if extra:
        row.update(extra)
    return row


def build(params, rows, size, profile="standalone"):
    convention = next((r["normal_convention"] for r in rows if "normal_convention" in r), params.normal_convention)
    return {
        "generator": f"pbrgen {__version__}",
        "profile": profile,
        "output_prefix": params.output_prefix,
        "size": [int(size[1]), int(size[0])],
        "normal_convention": convention,
        "normal_green": GREEN[convention],
        "texture_space": "row 0 is the top of the texture (v = 1); x right, y up",
        "files": rows,
    }


def manifest_name(params):
    return f"{params.output_prefix}_manifest.json"


def write(path, manifest):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    return path


def params_meta(params, convention=None, profile="standalone"):
    """The "$output" block of <prefix>_params.json: how to read the files without opening the manifest."""
    convention = convention or params.normal_convention
    return {"profile": profile, "normal_convention": f"{convention}: {GREEN[convention]}",
            "manifest": os.path.basename(manifest_name(params))}
