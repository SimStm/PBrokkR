"""Labelled contact sheet of maps, for eyeballing a run."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEFAULT_COLUMNS = ("height", "normal", "ao", "curvature", "cavity", "roughness")


def lit_preview(normal, ao=None, albedo=None, convention="opengl", tiles=2, light=(-0.45, 0.55, 0.70)):
    """Lambert + ambient shading of the normal map, tiled tiles x tiles so seams would show.

    Light direction is in texture space (x right, y up, z out); the default comes from the upper left.
    """
    n = normal[..., :3] * 2.0 - 1.0
    if convention == "directx":
        n = n * np.array([1.0, -1.0, 1.0], dtype=np.float32)
    direction = np.asarray(light, dtype=np.float32)
    direction /= np.linalg.norm(direction)
    shade = 0.2 + 0.8 * np.clip(n @ direction, 0.0, 1.0)
    if ao is not None:
        shade = shade * (0.35 + 0.65 * ao)
    rgb = np.repeat(shade[..., None], 3, axis=-1)
    if albedo is not None:
        # Brightness-normalised albedo, so a dark photo still shows its relief.
        colour = albedo[..., :3]
        rgb = rgb * colour * (0.6 / max(float(colour.mean()), 1e-3))
    return np.tile(np.clip(rgb, 0.0, 1.0), (tiles, tiles, 1)).astype(np.float32)


def _to_rgb8(array, tile):
    data = np.clip(array, 0.0, 1.0)
    if data.ndim == 2:
        data = np.repeat(data[..., None], 3, axis=-1)
    image = Image.fromarray((data[..., :3] * 255.0 + 0.5).astype(np.uint8), "RGB")
    return image.resize((tile, tile), Image.LANCZOS)


def _font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def contact_sheet(rows, path, columns=DEFAULT_COLUMNS, max_width=2048, label_height=26, gap=4):
    """rows: list of (row_label, {map_name: array}). One column per map name; missing maps are left blank."""
    tile = (max_width - gap * (len(columns) + 1)) // len(columns)
    row_height = label_height * 2 + tile
    width = gap * (len(columns) + 1) + tile * len(columns)
    sheet = Image.new("RGB", (width, gap + len(rows) * (row_height + gap)), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    font = _font(16)
    for r, (row_label, maps) in enumerate(rows):
        y = gap + r * (row_height + gap)
        draw.text((gap, y + 4), row_label, fill=(255, 220, 120), font=font)
        for c, name in enumerate(columns):
            x = gap + c * (tile + gap)
            draw.text((x, y + label_height + 4), name, fill=(230, 230, 230), font=font)
            if name in maps:
                sheet.paste(_to_rgb8(maps[name], tile), (x, y + label_height * 2))
    sheet.save(path)
    return path
