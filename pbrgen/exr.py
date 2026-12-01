"""Single-channel OpenEXR (scanline, one part) writer and reader with numpy + zlib only.

For heights: Godot's PNG importer reduces a 16-bit PNG to 8 bits, while every engine imports EXR at float precision.
The file has one channel "R" (FLOAT 32-bit or HALF 16-bit), ZIP compression (16 scanlines per block, OpenEXR's
byte split + delta predictor before zlib; a block that does not shrink is stored raw, as the format allows) or none.

Layout (OpenEXR 2 file format): magic 76 2f 31 01, version 2, header attributes (channels, compression, dataWindow,
displayWindow, lineOrder, pixelAspectRatio, screenWindowCenter, screenWindowWidth), an end byte, a table of one
uint64 offset per block, then the blocks: int32 first line, int32 data size, data.
"""
import struct
import zlib

import numpy as np

MAGIC = b"\x76\x2f\x31\x01"
_PIXEL_TYPES = {"half": (1, "<f2"), "float": (2, "<f4")}
_COMPRESSION = {"none": (0, 1), "zip": (3, 16)}  # code, scanlines per block


def _attribute(name, kind, value):
    return name.encode() + b"\0" + kind.encode() + b"\0" + struct.pack("<i", len(value)) + value


def _zip_encode(raw):
    data = np.frombuffer(raw, dtype=np.uint8)
    # Byte split: the even-indexed bytes, then the odd ones; then each byte minus the previous one, plus 128.
    split = np.concatenate([data[0::2], data[1::2]]).astype(np.int16)
    split[1:] = (np.diff(split) + 128 + 256) & 0xFF
    return zlib.compress(split.astype(np.uint8).tobytes(), 6)


def _zip_decode(packed, size):
    split = np.frombuffer(zlib.decompress(packed), dtype=np.uint8).astype(np.int64)
    if split.size != size:
        raise ValueError("EXR: ZIP block decodes to the wrong size")
    split[1:] -= 128
    split = (np.cumsum(split) & 0xFF).astype(np.uint8)
    half = (size + 1) // 2
    data = np.empty(size, dtype=np.uint8)
    data[0::2], data[1::2] = split[:half], split[half:]
    return data.tobytes()


def write_exr(path, array, pixel="float", compression="zip"):
    """Writes an (H, W) array as a one-channel ("R") scanline EXR. pixel: float | half; compression: zip | none."""
    data = np.asarray(array, dtype=np.float32)
    if data.ndim != 2:
        raise ValueError("write_exr writes one channel: pass an (H, W) array")
    type_code, dtype = _PIXEL_TYPES[pixel]
    compression_code, lines_per_block = _COMPRESSION[compression]
    height, width = data.shape
    channels = b"R\0" + struct.pack("<iB3xii", type_code, 0, 1, 1) + b"\0"
    box = struct.pack("<iiii", 0, 0, width - 1, height - 1)
    header = (MAGIC + struct.pack("<i", 2)
              + _attribute("channels", "chlist", channels)
              + _attribute("compression", "compression", bytes([compression_code]))
              + _attribute("dataWindow", "box2i", box)
              + _attribute("displayWindow", "box2i", box)
              + _attribute("lineOrder", "lineOrder", b"\0")
              + _attribute("pixelAspectRatio", "float", struct.pack("<f", 1.0))
              + _attribute("screenWindowCenter", "v2f", struct.pack("<ff", 0.0, 0.0))
              + _attribute("screenWindowWidth", "float", struct.pack("<f", 1.0))
              + b"\0")
    rows = data.astype(dtype)
    blocks = []
    for first in range(0, height, lines_per_block):
        raw = rows[first:first + lines_per_block].tobytes()
        if compression_code == 3:
            packed = _zip_encode(raw)
            raw = packed if len(packed) < len(raw) else raw
        blocks.append(struct.pack("<ii", first, len(raw)) + raw)
    offset = len(header) + 8 * len(blocks)
    table = []
    for block in blocks:
        table.append(struct.pack("<Q", offset))
        offset += len(block)
    with open(path, "wb") as fh:
        fh.write(header + b"".join(table) + b"".join(blocks))
    return path


def read_header(data):
    """{attribute name: (type, raw bytes)} and the offset after the header. Checks magic and version."""
    if data[:4] != MAGIC:
        raise ValueError("not an OpenEXR file (bad magic)")
    version = struct.unpack("<i", data[4:8])[0]
    if version & 0xFF != 2:
        raise ValueError(f"unsupported OpenEXR version {version & 0xFF}")
    attributes, position = {}, 8
    while data[position] != 0:
        name_end = data.index(b"\0", position)
        type_end = data.index(b"\0", name_end + 1)
        size = struct.unpack("<i", data[type_end + 1:type_end + 5])[0]
        attributes[data[position:name_end].decode()] = (data[name_end + 1:type_end].decode(),
                                                        data[type_end + 5:type_end + 5 + size])
        position = type_end + 5 + size
    return attributes, position + 1


def channels_of(raw):
    """[(name, pixel type code)] of a chlist attribute."""
    out, position = [], 0
    while raw[position] != 0:
        end = raw.index(b"\0", position)
        type_code = struct.unpack("<i", raw[end + 1:end + 5])[0]
        out.append((raw[position:end].decode(), type_code))
        position = end + 17
    return out


def read_exr(path):
    """Reads what write_exr writes (one channel, scanline, NONE / ZIPS / ZIP). Returns float32 (H, W)."""
    with open(path, "rb") as fh:
        data = fh.read()
    attributes, position = read_header(data)
    channels = channels_of(attributes["channels"][1])
    if len(channels) != 1:
        raise ValueError("read_exr reads one-channel files")
    type_code = channels[0][1]
    dtype = {1: "<f2", 2: "<f4"}[type_code]
    compression = attributes["compression"][1][0]
    lines_per_block = {0: 1, 2: 1, 3: 16}[compression]
    x_min, y_min, x_max, y_max = struct.unpack("<iiii", attributes["dataWindow"][1])
    width, height = x_max - x_min + 1, y_max - y_min + 1
    blocks = -(-height // lines_per_block)
    offsets = struct.unpack(f"<{blocks}Q", data[position:position + 8 * blocks])
    out = np.empty((height, width), dtype=np.float32)
    item = np.dtype(dtype).itemsize
    for offset in offsets:
        first, size = struct.unpack("<ii", data[offset:offset + 8])
        lines = min(lines_per_block, height - (first - y_min))
        expected = lines * width * item
        raw = data[offset + 8:offset + 8 + size]
        if compression in (2, 3) and size < expected:
            raw = _zip_decode(raw, expected)
        row = first - y_min
        out[row:row + lines] = np.frombuffer(raw, dtype=dtype).reshape(lines, width)
    return out
