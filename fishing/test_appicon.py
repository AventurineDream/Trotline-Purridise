"""The app icon: the committed art, its window-icon PNG, and SDL receiving it."""

from __future__ import annotations

import ctypes
import importlib.util
import os
from pathlib import Path
import struct
import unittest
from unittest.mock import patch
import zlib


from . import appicon
from .platform import Platform, SDL_Surface

ROOT = Path(__file__).resolve().parents[1]


def _png(width, height, rows):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (appicon.PNG_SIGNATURE + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


class IconFiles(unittest.TestCase):
    def test_both_icons_are_kept_with_cutouts_and_the_beta_one_is_the_app_icon(self):
        art = ROOT / "art" / "icons"
        for name in ("trotline-purridise", "trotline-purridise-beta"):
            with self.subTest(name=name):
                self.assertTrue((art / f"{name}.jpg").is_file())
                self.assertTrue((art / f"{name}.png").is_file())
        for folder in (ROOT / "fishing" / "assets" / "icon", art / "app"):
            self.assertIn("trotline-purridise-beta.jpg",
                          (folder / "SOURCE.txt").read_text(encoding="utf-8"))
        self.assertTrue((art / "app" / "app-icon.ico").read_bytes().startswith(b"\0\0\1\0"))
        self.assertTrue((art / "app" / "app-icon.icns").read_bytes().startswith(b"icns"))

    def test_the_window_icon_is_a_square_tile_with_see_through_corners(self):
        pixels = appicon.load()
        self.assertIsNotNone(pixels)
        self.assertEqual(pixels.shape, (256, 256, 4))
        for y, x in ((0, 0), (0, 255), (255, 0), (255, 255)):
            self.assertEqual(pixels[y, x, 3], 0)
        self.assertTrue((pixels[64:192, 64:192, 3] == 255).all())
        # No white backdrop left at the rim: the edge is the tile's dark outline.
        edge = pixels[128, :8]
        opaque = edge[edge[:, 3] > 200]
        self.assertTrue(len(opaque) and (opaque[:, :3].astype(int).sum(axis=1) < 300).all())

    def test_the_reader_takes_only_plain_rgba_and_otherwise_gives_none(self):
        plain = bytes([0, 1, 2, 3, 4, 5, 6, 7, 8]) + bytes([0, 9, 10, 11, 12, 13, 14, 15, 16])
        pixels = appicon.read_plain_png(_png(2, 2, plain))
        self.assertEqual(pixels[1, 1].tolist(), [13, 14, 15, 16])
        filtered = bytes([1]) + plain[1:]
        self.assertIsNone(appicon.read_plain_png(_png(2, 2, filtered)))
        self.assertIsNone(appicon.read_plain_png(b"not a png"))
        self.assertIsNone(appicon.read_plain_png(_png(3, 2, plain)))
        self.assertIsNone(appicon.load(ROOT / "no-such-icon.png"))


class WindowIcon(unittest.TestCase):
    def setUp(self):
        environment = patch.dict(os.environ, {"SDL_VIDEODRIVER": "dummy",
                                              "SDL_AUDIODRIVER": "dummy"})
        environment.start()
        self.addCleanup(environment.stop)
        self.platform = Platform(32, 32, graphics=False)  # sets the icon on a real window
        self.addCleanup(self.platform.close)

    def test_sdl_gets_the_icon_with_its_colours_in_the_right_channels(self):
        sdl = self.platform.sdl
        sdl.SDL_GetRGBA.argtypes = [ctypes.c_uint32, ctypes.c_void_p] + [
            ctypes.POINTER(ctypes.c_uint8)] * 4
        seen = []

        def record(window, surface):
            surface = ctypes.cast(surface, ctypes.POINTER(SDL_Surface)).contents
            x = y = 128
            value = ctypes.c_uint32.from_address(surface.pixels + y * surface.pitch + x * 4).value
            channels = [ctypes.c_uint8() for _ in range(4)]
            sdl.SDL_GetRGBA(value, surface.format, *(ctypes.byref(c) for c in channels))
            seen.append((window, surface.w, surface.h, [c.value for c in channels]))

        with patch.object(sdl, "SDL_SetWindowIcon", record, create=True):
            self.platform._set_icon()
        self.assertEqual(len(seen), 1)
        window, width, height, rgba = seen[0]
        self.assertEqual((window, width, height), (self.platform.window, 256, 256))
        self.assertEqual(rgba, appicon.load()[128, 128].tolist())

    def test_no_icon_file_leaves_the_window_alone(self):
        calls = []
        with patch.object(appicon, "load", lambda: None), \
                patch.object(self.platform.sdl, "SDL_SetWindowIcon",
                             lambda *a: calls.append(a), create=True):
            self.platform._set_icon()
        self.assertEqual(calls, [])


class PackageIcon(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location(
            "build_package", ROOT / "scripts" / "build_package.py")
        self.build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.build)

    def test_windows_and_macos_executables_get_the_icon_and_linux_does_not(self):
        for label, suffix in (("windows", ".ico"), ("macos", ".icns"), ("linux", None)):
            with self.subTest(label=label):
                command = self.build.pyinstaller_command([], label)
                if suffix is None:
                    self.assertNotIn("--icon", command)
                    continue
                icon = Path(command[command.index("--icon") + 1])
                self.assertEqual(icon.suffix, suffix)
                self.assertTrue(icon.is_file())


if __name__ == "__main__":
    unittest.main()
