"""Image loading and saving. Arrays in memory are always float32 in [0, 1]; files are 8-bit or 16-bit PNG."""
import os

import numpy as np
from PIL import Image

from . import png16

# Linear-light luminance weights (Rec. 709).
_LUMA_WEIGHTS = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def load_image(path):
    """Loads an 8-bit or 16-bit image, grayscale or colour, as float32 in [0, 1].

    Returns an (H, W) array for grayscale files and an (H, W, C) array (C = 3 or 4) for colour files.
    16-bit RGB, RGBA and grey + alpha PNGs keep their 16 bits (pbrgen/png16.py): Pillow would truncate them to 8.
    """
    if png16.needs_own_decoder(path):
        data = png16.read_png16(path).astype(np.float32) / 65535.0
        return data[..., 0] if data.shape[-1] == 2 else data  # grey + alpha: the grey, as for 8-bit "LA"
    image = Image.open(path)
    mode = image.mode
    if mode in ("I;16", "I;16B", "I;16L", "I;16N"):
        return np.asarray(image, dtype=np.float32) / 65535.0
    if mode == "I":
        # Pillow opens 16-bit grayscale PNGs as 32-bit int in some versions.
        data = np.asarray(image, dtype=np.float64)
        scale = 65535.0 if data.max(initial=0) > 255 or path.lower().endswith(".png") else 255.0
        return np.clip(data / scale, 0.0, 1.0).astype(np.float32)
    if mode == "F":
        data = np.asarray(image, dtype=np.float32)
        return np.clip(data, 0.0, 1.0) if data.max(initial=0) <= 1.0 else data / data.max()
    if mode == "L":
        return np.asarray(image, dtype=np.float32) / 255.0
    if mode == "LA":
        return np.asarray(image.convert("L"), dtype=np.float32) / 255.0
    if mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "A" in mode or "transparency" in image.info else "RGB")
    return np.asarray(image, dtype=np.float32) / 255.0


def srgb_to_linear(rgb):
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4).astype(np.float32)


def to_gray(image, channel="luma"):
    """Reduces an image to one channel.

    channel: "luma" (linear-light luminance from sRGB), "average", or one of "r", "g", "b", "a".
    A grayscale input is returned unchanged.
    """
    if image.ndim == 2:
        return image.astype(np.float32)
    if channel == "luma":
        # Clipped first: a periodic seam pass may push colour slightly outside [0, 1] (NaN in the power).
        return (srgb_to_linear(np.clip(image[..., :3], 0.0, 1.0)) @ _LUMA_WEIGHTS).astype(np.float32)
    if channel == "average":
        return image[..., :3].mean(axis=-1).astype(np.float32)
    index = "rgba".index(channel)
    if index >= image.shape[-1]:
        raise ValueError(f"channel '{channel}' requested but the image has {image.shape[-1]} channels")
    return image[..., index].astype(np.float32)


def resize(image, size):
    """Centre-crops to a square and resizes to size x size (LANCZOS). size 0 keeps the image unchanged."""
    if not size:
        return image
    h, w = image.shape[:2]
    side = min(h, w)
    top, left = (h - side) // 2, (w - side) // 2
    cropped = image[top:top + side, left:left + side]
    channels = [cropped] if cropped.ndim == 2 else [cropped[..., c] for c in range(cropped.shape[-1])]
    # Mode "F" keeps full float precision through the resample.
    out = [np.asarray(Image.fromarray(c.astype(np.float32), "F").resize((size, size), Image.LANCZOS))
           for c in channels]
    return np.clip(out[0] if cropped.ndim == 2 else np.stack(out, axis=-1), 0.0, 1.0).astype(np.float32)


def save_png(path, array, bits=8):
    """Saves a float [0, 1] array as PNG.

    Grayscale (H, W) supports 8 or 16 bits (16-bit uses Pillow mode I;16). Colour (H, W, 3|4) is 8-bit through
    Pillow, or 16-bit through pbrgen/png16.py (Pillow cannot write 16-bit colour PNGs).
    """
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    data = np.clip(np.asarray(array, dtype=np.float64), 0.0, 1.0)
    if data.ndim == 2:
        if bits == 16:
            Image.fromarray((data * 65535.0 + 0.5).astype(np.uint16)).save(path)
        else:
            Image.fromarray((data * 255.0 + 0.5).astype(np.uint8), "L").save(path)
        return
    if bits == 16:
        png16.write_png16(path, (data * 65535.0 + 0.5).astype(np.uint16))
        return
    mode = {3: "RGB", 4: "RGBA"}[data.shape[-1]]
    Image.fromarray((data * 255.0 + 0.5).astype(np.uint8), mode).save(path)
