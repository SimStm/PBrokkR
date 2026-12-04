"""Thumbnails of a material for the library: a small lit swatch computed from the pipeline's own maps.

The picture is the albedo (or a neutral grey) shaded by the normal map under one fixed light and darkened by the AO,
so a thumbnail always matches what the export holds (knowledge/rules/one-pipeline.md): the browser renders nothing.
"""
import io as std_io

import numpy as np
from PIL import Image

SIZE = 256
_LIGHT = np.array([-0.45, 0.55, 0.70], dtype=np.float32) / np.linalg.norm([-0.45, 0.55, 0.70])


def shade(maps, albedo=None, convention="opengl"):
    """float32 RGB in [0, 1] from {"height", "normal"?, "ao"?} and an optional albedo of the same size."""
    height = maps["height"]
    if albedo is not None and albedo.ndim == 3 and albedo.shape[:2] == height.shape:
        colour = albedo[..., :3].astype(np.float32)
    else:
        colour = np.repeat((0.35 + 0.4 * height)[..., None], 3, axis=-1).astype(np.float32)
    light = np.ones(height.shape, dtype=np.float32)
    if "normal" in maps:
        normal = maps["normal"][..., :3] * 2.0 - 1.0
        up = normal[..., 1] if convention == "opengl" else -normal[..., 1]
        light = np.clip(normal[..., 0] * _LIGHT[0] + up * _LIGHT[1] + normal[..., 2] * _LIGHT[2], 0.0, 1.0)
        light = 0.25 + 1.05 * light  # some ambient, a little over-exposure on the lit side
    if "ao" in maps:
        light = light * (0.4 + 0.6 * maps["ao"])
    return np.clip(colour * light[..., None], 0.0, 1.0)


def png_bytes(maps, albedo=None, convention="opengl", size=SIZE):
    image = Image.fromarray((shade(maps, albedo, convention) * 255.0 + 0.5).astype(np.uint8), "RGB")
    if image.size != (size, size):
        image = image.resize((size, size), Image.LANCZOS)
    buffer = std_io.BytesIO()
    image.save(buffer, "PNG", optimize=False, compress_level=6)
    return buffer.getvalue()
