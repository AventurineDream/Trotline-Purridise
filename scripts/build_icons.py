#!/usr/bin/env python3
"""Cut the icon art out of its backdrop and write the game's app icons.

    python3 scripts/build_icons.py [NAME]

The icon art lives in art/icons/ as the square JPEGs it was drawn as: a rounded
tile with a dark outline on a white backdrop with a soft shadow. For every
art/icons/*.jpg this writes a 1024 px cutout beside it (*.png, transparent outside
the tile's outline). The icon named NAME (default APP_ICON) then becomes the app
icon:

- fishing/assets/icon/app-icon.png: 256 px, the window icon set at startup. It is
  written unfiltered so fishing/appicon.py can read it without an image library.
- art/icons/app/app-icon.ico: Windows executable icon, 16-256 px.
- art/icons/app/app-icon.icns: macOS executable icon.

To switch the app icon later, run this with another icon's name, for example
`python3 scripts/build_icons.py trotline-purridise`, and commit the results.
Needs Pillow (a build-time tool only; the game and its package do not).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art" / "icons"
OUT = ROOT / "fishing" / "assets" / "icon"
PACKAGE = ART / "app"  # executable icons: used by the package build, not shipped as game assets
APP_ICON = "trotline-purridise-beta"
CUTOUT_PX = 1024
WINDOW_PX = 256
ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)
OUTLINE_SUM = 300  # R+G+B below this is the tile's dark outline


def cutout(source: Path) -> Image.Image:
    """The tile inside its outline on a transparent square, CUTOUT_PX on a side.

    Everything the white backdrop reaches from the image edge without crossing the
    dark outline (backdrop and shadow) becomes transparent. The mask is cut at the
    source's full size and smoothed by the downsample, so the edge is antialiased.
    """
    rgb = Image.open(source).convert("RGB")
    pixels = np.asarray(rgb).astype(np.int32)
    wall = pixels.sum(axis=2) < OUTLINE_SUM
    ys, xs = np.nonzero(wall)
    if not len(xs):
        raise SystemExit(f"{source}: no dark outline found")
    # copy(): an image over a NumPy buffer is read-only and floodfill would do nothing.
    fill = Image.fromarray(np.where(wall, 0, 255).astype(np.uint8)).copy()
    ImageDraw.floodfill(fill, (0, 0), 128)
    inside = np.asarray(fill) != 128
    rgba = np.dstack([pixels.astype(np.uint8), np.where(inside, 255, 0).astype(np.uint8)])
    # Square crop around the outline, centred, so the tile is not squashed.
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = max(x1 - x0, y1 - y0)
    canvas = np.zeros((side, side, 4), np.uint8)
    ox, oy = (side - (x1 - x0)) // 2, (side - (y1 - y0)) // 2
    canvas[oy:oy + y1 - y0, ox:ox + x1 - x0] = rgba[y0:y1, x0:x1]
    # Premultiply before resampling so transparent white never bleeds into the edge.
    image = Image.fromarray(canvas, "RGBA").convert("RGBa")
    return image.resize((CUTOUT_PX, CUTOUT_PX), Image.Resampling.LANCZOS).convert("RGBA")


def write_plain_png(image: Image.Image, path: Path) -> None:
    """Write an 8-bit RGBA PNG whose rows all use filter 0 (what appicon.py reads)."""
    rgba = np.asarray(image.convert("RGBA"), np.uint8)
    height, width = rgba.shape[:2]
    rows = np.concatenate([np.zeros((height, 1), np.uint8), rgba.reshape(height, -1)], axis=1)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                     + chunk(b"IDAT", zlib.compress(rows.tobytes(), 9)) + chunk(b"IEND", b""))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", nargs="?", default=APP_ICON,
                        help=f"which art/icons/<name>.jpg is the app icon (default {APP_ICON})")
    args = parser.parse_args(argv)
    sources = sorted(ART.glob("*.jpg"))
    if not any(source.stem == args.name for source in sources):
        raise SystemExit(f"art/icons/{args.name}.jpg not found")
    for source in sources:
        image = cutout(source)
        image.save(source.with_suffix(".png"), optimize=True)
        print(f"cut out {source.with_suffix('.png').relative_to(ROOT)}")
        if source.stem != args.name:
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        window = image.resize((WINDOW_PX, WINDOW_PX), Image.Resampling.LANCZOS)
        write_plain_png(window, OUT / "app-icon.png")
        PACKAGE.mkdir(parents=True, exist_ok=True)
        image.save(PACKAGE / "app-icon.ico", sizes=[(size, size) for size in ICO_SIZES])
        image.save(PACKAGE / "app-icon.icns")
        for folder in (OUT, PACKAGE):
            (folder / "SOURCE.txt").write_text(
                f"Built by scripts/build_icons.py from art/icons/{source.name}.\n",
                encoding="utf-8")
        print(f"app icon from {source.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
