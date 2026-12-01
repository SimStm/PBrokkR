"""16-bit colour PNG reading and writing with zlib + numpy (standard library otherwise).

Pillow opens a 16-bit grayscale PNG at full precision (mode I;16), but it reduces 16-bit RGB, RGBA and grey + alpha
PNGs to 8 bits per channel on open. This module decodes those files itself, so a 16-bit colour or normal map input
keeps its precision. It also writes 16-bit PNGs (any channel count), which Pillow cannot do for colour.

Only non-interlaced files are decoded (interlaced 16-bit colour PNGs are rare; Pillow still opens them at 8 bits).
"""
import struct
import zlib

import numpy as np

SIGNATURE = b"\x89PNG\r\n\x1a\n"
# PNG colour type -> channel count.
_CHANNELS = {0: 1, 2: 3, 4: 2, 6: 4}
_COLOUR_TYPES = {1: 0, 2: 4, 3: 2, 4: 6}


def probe(path):
    """(bit_depth, colour_type, interlace) of a PNG file, or None if the file is not a PNG."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != SIGNATURE or head[12:16] != b"IHDR":
        return None
    _, _, bit_depth, colour_type, _, _, interlace = struct.unpack(">IIBBBBB", head[16:29])
    return bit_depth, colour_type, interlace


def needs_own_decoder(path):
    """True for the PNGs Pillow would truncate: 16-bit RGB, RGBA or grey + alpha, not interlaced."""
    info = probe(path)
    return info is not None and info[0] == 16 and info[1] in (2, 4, 6) and info[2] == 0


def _chunks(data):
    position = 8
    while position + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[position:position + 8])
        yield kind, data[position + 8:position + 8 + length]
        position += 12 + length
        if kind == b"IEND":
            return


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = np.abs(p - a), np.abs(p - b), np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))


def _unfilter(filters, raw, bpp):
    """Reverses the PNG scanline filters. raw: (H, W * bpp) uint8 without the filter byte; returns the same shape.

    Rows filtered with None, Sub or Up only are undone row by row with whole-row numpy operations. Average and Paeth
    depend on the decoded pixel to the left, so those images are undone along anti-diagonals: every pixel of one
    diagonal depends only on the diagonals before it, so each diagonal is one vectorised step.
    """
    h, stride = raw.shape
    w = stride // bpp
    if int(filters.max(initial=0)) > 4:
        raise ValueError(f"bad PNG filter type {int(filters.max())}")
    if int(filters.max(initial=0)) <= 2:
        out = np.empty_like(raw)
        previous = np.zeros(stride, dtype=np.uint8)
        for y in range(h):
            row, kind = raw[y], filters[y]
            if kind == 1:
                row = np.cumsum(row.reshape(w, bpp), axis=0, dtype=np.uint8).reshape(stride)
            elif kind == 2:
                row = row + previous  # uint8 wraps modulo 256, as the PNG spec requires
            out[y] = row
            previous = out[y]
        return out
    pixels = raw.reshape(h, w, bpp).astype(np.int16)
    decoded = np.zeros((h + 1, w + 1, bpp), dtype=np.int16)  # one row and column of zeros: no edge cases
    kinds = filters.astype(np.int16)
    for d in range(h + w - 1):
        ys = np.arange(max(0, d - w + 1), min(h - 1, d) + 1)
        xs = d - ys
        a = decoded[ys + 1, xs]
        b = decoded[ys, xs + 1]
        c = decoded[ys, xs]
        kind = kinds[ys][:, None]
        predictor = np.where(kind == 1, a, np.where(kind == 2, b, np.where(
            kind == 3, (a + b) >> 1, np.where(kind == 4, _paeth(a, b, c), 0))))
        decoded[ys + 1, xs + 1] = (pixels[ys, xs] + predictor) & 0xFF
    return decoded[1:, 1:].astype(np.uint8).reshape(h, stride)


def read_png16(path):
    """Decodes a non-interlaced 16-bit PNG. Returns uint16 (H, W) for grey or (H, W, C) for C = 2, 3, 4."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != SIGNATURE:
        raise ValueError(f"{path} is not a PNG file")
    header, idat = None, []
    for kind, body in _chunks(data):
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body[:13])
        elif kind == b"IDAT":
            idat.append(body)
    if header is None:
        raise ValueError(f"{path}: PNG without IHDR")
    width, height, bit_depth, colour_type, _, _, interlace = header
    if bit_depth != 16 or colour_type not in _CHANNELS:
        raise ValueError(f"{path}: expected a 16-bit grey/RGB/RGBA PNG, got bit depth {bit_depth}, "
                         f"colour type {colour_type}")
    if interlace:
        raise ValueError(f"{path}: interlaced 16-bit PNGs are not supported; save it without interlacing")
    channels = _CHANNELS[colour_type]
    bpp = 2 * channels
    stride = width * bpp
    raw = np.frombuffer(zlib.decompress(b"".join(idat)), dtype=np.uint8)
    if raw.size < height * (stride + 1):
        raise ValueError(f"{path}: truncated image data")
    rows = raw[:height * (stride + 1)].reshape(height, stride + 1)
    decoded = _unfilter(rows[:, 0], rows[:, 1:], bpp)
    values = decoded.reshape(height, width * channels * 2).view(">u2").astype(np.uint16)
    return values.reshape(height, width) if channels == 1 else values.reshape(height, width, channels)


def write_png16(path, array):
    """Writes a uint16 array ((H, W) grey, or (H, W, C) with C = 2 grey + alpha, 3 RGB, 4 RGBA) as a 16-bit PNG.

    Every row uses filter 0 (None): simple and deterministic; zlib does the compression.
    """
    data = np.asarray(array)
    if data.dtype != np.uint16:
        raise TypeError("write_png16 expects a uint16 array")
    channels = 1 if data.ndim == 2 else data.shape[-1]
    if channels not in _COLOUR_TYPES:
        raise ValueError(f"cannot write {channels} channels as PNG")
    height, width = data.shape[:2]
    rows = data.astype(">u2").reshape(height, width * channels).view(np.uint8)
    raw = np.concatenate([np.zeros((height, 1), dtype=np.uint8), rows], axis=1).tobytes()

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, height, 16, _COLOUR_TYPES[channels], 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(SIGNATURE + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
