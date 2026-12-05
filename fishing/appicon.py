"""The game's app icon: read for the window at startup, with no image library.

scripts/build_icons.py writes fishing/assets/icon/app-icon.png as an 8-bit RGBA PNG
with every row unfiltered, so reading it needs only zlib. Anything else (a missing
file, another PNG layout) reads as None and the window keeps the system's icon.
"""

from __future__ import annotations

from pathlib import Path
import struct
import zlib

import numpy as np

ICON_PATH = Path(__file__).resolve().parent / "assets" / "icon" / "app-icon.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_plain_png(data: bytes) -> np.ndarray | None:
    """Decode an unfiltered, non-interlaced 8-bit RGBA PNG to an (h, w, 4) uint8 array."""
    if not data.startswith(PNG_SIGNATURE):
        return None
    offset, header, idat = len(PNG_SIGNATURE), None, []
    while offset + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[offset:offset + 8])
        body = data[offset + 8:offset + 8 + length]
        if len(body) != length:
            return None
        if kind == b"IHDR":
            header = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
        offset += 12 + length
    if header is None or header[2:] != (8, 6, 0, 0, 0):
        return None
    width, height = header[:2]
    try:
        raw = np.frombuffer(zlib.decompress(b"".join(idat)), np.uint8)
    except zlib.error:
        return None
    if raw.size != height * (1 + width * 4):
        return None
    rows = raw.reshape(height, 1 + width * 4)
    if rows[:, 0].any():  # a filtered row: not what build_icons.py writes
        return None
    return rows[:, 1:].reshape(height, width, 4).copy()


def load(path: Path = ICON_PATH) -> np.ndarray | None:
    """The app icon as RGBA pixels, or None when it cannot be read."""
    try:
        return read_plain_png(Path(path).read_bytes())
    except OSError:
        return None
