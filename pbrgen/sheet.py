"""Labelled contact sheet of maps, for eyeballing a run."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEFAULT_COLUMNS = ("height", "normal", "ao", "curvature", "cavity", "roughness")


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
