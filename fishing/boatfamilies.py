"""Parametric meshes for the twenty-one generated boats (06 §6.4), whole from every side.

The four original boats keep their hand-built meshes in `boatmesh.py`. Every
other boat is built here from its footprint (bow, stern, beam, draft and eye
height in `boats.json`) plus its family: sheer, bow and transom widths, bottom
shape, deck height and accessories. Variants inside a family differ in size,
trim and fittings. The beta reward Golden Rubber Ducky Jet-ski is a runabout-family hull
dressed as a rubber duck, ridden standing at handlebars (`_golden_ducky`).

The meshes are seen from the helm and from the chase camera, so every hull is
closed: transoms and bow plates run down to the bottom and the keel, the stem
rakes up out of the water on a curved forefoot, and the floor and liner stay
inside the hull. Each boat has a helm station (`station`, see helm.py) where the
Skipper stands at a wheel or tiller, or sits at the oars or with a paddle; the
wheel, tiller, oars and paddle are built where the station's paws are.

Coordinates are eye-local, like the hand-built boats: x to starboard, y up with
the water at -eye_height, z forward to the bow. The same faces, moved into the
world, serve NPC boats (`npc_faces`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np

from . import boatmesh, helm
from .boat import BOATS
from .data import paint_rgb
from .outboard import MOUNT_OFFSET, OUTBOARD_SCALE
from .weather import wind_at
from .world import Face

STATIONS = 10  # hull cross-sections from transom to stem
STAR = 1.0  # night-emission strength of starlight fittings
STEEL = (0.66, 0.70, 0.72)
DARK = (0.12, 0.13, 0.14)
ROPE = (0.70, 0.60, 0.40)
GLASS = (0.34, 0.46, 0.54)
WOOD = (0.62, 0.45, 0.27)


@dataclass(frozen=True)
class HullSpec:
    sheer: float  # gunwale height above the water amidships, m
    bow_rise: float  # extra gunwale height at the stem, m
    bow_width: float  # gunwale half-width at the stem, as a fraction of the beam
    stern_width: float  # transom half-width fraction; 0 is a double-ender
    bottom: float  # chine half-width as a fraction of the gunwale; low values make a V
    deck: float  # cockpit floor height above the water, m
    hull: tuple  # material colour when the hull is left unpainted
    inner: tuple  # liner colour
    deck_color: tuple
    rail: tuple = (0.62, 0.66, 0.68)


# Each boat's hull. Families share their fittings; these numbers set the trim.
SPECS = {
    "log_raft": HullSpec(0.20, 0.0, 1.0, 1.0, 1.0, 0.20, (0.47, 0.33, 0.20), (0.40, 0.28, 0.17), (0.52, 0.37, 0.22)),
    "birch_skiff": HullSpec(0.30, 0.16, 0.0, 0.0, 0.45, 0.06, (0.86, 0.82, 0.70), (0.66, 0.50, 0.32), (0.58, 0.44, 0.28),
                           (0.42, 0.30, 0.18)),
    "reed_dugout": HullSpec(0.26, 0.06, 0.14, 0.18, 0.55, 0.05, (0.36, 0.25, 0.15), (0.48, 0.34, 0.20), (0.44, 0.31, 0.19),
                           (0.30, 0.21, 0.13)),
    "dory": HullSpec(0.52, 0.24, 0.0, 0.34, 0.50, 0.10, (0.90, 0.88, 0.80), (0.84, 0.80, 0.66), (0.62, 0.47, 0.30), (0.20, 0.42, 0.30)),
    "flat_skiff": HullSpec(0.40, 0.08, 0.58, 0.86, 0.90, 0.08, (0.42, 0.53, 0.58), (0.74, 0.74, 0.68), (0.56, 0.44, 0.30)),
    "river_runner": HullSpec(0.44, 0.10, 0.62, 0.94, 0.88, 0.10, (0.84, 0.86, 0.84), (0.70, 0.72, 0.72), (0.62, 0.64, 0.62)),
    "duck_jon": HullSpec(0.46, 0.10, 0.64, 0.94, 0.88, 0.10, (0.36, 0.38, 0.24), (0.40, 0.36, 0.24), (0.46, 0.42, 0.30)),
    "marsh_runner": HullSpec(0.48, 0.12, 0.50, 0.90, 0.80, 0.16, (0.78, 0.80, 0.74), (0.82, 0.82, 0.78), (0.70, 0.70, 0.66)),
    "deepv_skiff": HullSpec(0.62, 0.22, 0.0, 0.80, 0.25, 0.22, (0.16, 0.30, 0.52), (0.86, 0.86, 0.84), (0.74, 0.74, 0.72)),
    "coastal_craft": HullSpec(0.70, 0.30, 0.10, 0.84, 0.30, 0.26, (0.88, 0.88, 0.84), (0.86, 0.86, 0.82), (0.66, 0.68, 0.66)),
    "mahogany_runabout": HullSpec(0.56, 0.16, 0.0, 0.78, 0.30, 0.20, (0.44, 0.20, 0.10), (0.78, 0.70, 0.56), (0.52, 0.26, 0.13), (0.82, 0.80, 0.74)),
    "fiberglass_cruiser": HullSpec(0.74, 0.26, 0.0, 0.82, 0.30, 0.28, (0.93, 0.93, 0.90), (0.84, 0.82, 0.76), (0.60, 0.46, 0.30)),
    "lake_taxi": HullSpec(0.64, 0.18, 0.20, 0.90, 0.40, 0.24, (0.92, 0.74, 0.20), (0.90, 0.88, 0.80), (0.62, 0.48, 0.32)),
    "small_sloop": HullSpec(0.60, 0.22, 0.0, 0.60, 0.35, 0.18, (0.90, 0.90, 0.86), (0.82, 0.80, 0.72), (0.56, 0.40, 0.24)),
    "tug_skiff": HullSpec(0.72, 0.26, 0.38, 0.80, 0.60, 0.26, (0.20, 0.38, 0.30), (0.74, 0.66, 0.50), (0.48, 0.36, 0.24), (0.86, 0.80, 0.64)),
    "party_barge": HullSpec(0.70, 0.0, 1.0, 1.0, 1.0, 0.70, (0.84, 0.86, 0.86), (0.80, 0.80, 0.76), (0.52, 0.44, 0.34)),
    "houseboat": HullSpec(0.72, 0.0, 1.0, 1.0, 1.0, 0.72, (0.86, 0.84, 0.76), (0.82, 0.80, 0.72), (0.50, 0.40, 0.30)),
    "steam_barge": HullSpec(0.62, 0.10, 0.62, 0.90, 0.85, 0.40, (0.30, 0.20, 0.44), (0.40, 0.30, 0.54), (0.34, 0.28, 0.42), (0.86, 0.72, 0.38)),
    "nebula_cruiser": HullSpec(0.58, 0.18, 0.0, 0.70, 0.30, 0.22, (0.30, 0.62, 0.70), (0.30, 0.34, 0.46), (0.24, 0.26, 0.36), (0.72, 0.84, 0.92)),
    "celestial_flagship": HullSpec(0.80, 0.24, 0.30, 0.90, 0.60, 0.42, (0.36, 0.26, 0.56), (0.42, 0.36, 0.60), (0.32, 0.30, 0.46), (0.90, 0.80, 0.50)),
    "golden_ducky": HullSpec(0.40, 0.12, 0.10, 0.80, 0.35, 0.30, (0.98, 0.76, 0.14), (0.99, 0.86, 0.40), (0.20, 0.20, 0.22),
                             (0.98, 0.80, 0.30)),
}
# The Golden Rubber Ducky's head: centre height above the deck, centre z, and radii (x, y, z), metres.
DUCK_HEAD = (0.50, 0.95, (0.23, 0.24, 0.26))
BEAK = (0.98, 0.52, 0.10)
# How far actors.pose_state turns the helm arms about the hub at full steer, radians: the
# jet-ski's handlebars turn with them, so the paws stay on the grips.
HANDLEBAR_TURN = 0.55


class _Mesh:
    """Quads in eye-local space, with optional night emission.

    `figure` is True when the Skipper's own figure is drawn aboard (a view off the eye), so the
    oars and paddle it holds are built in its paws; otherwise they rest where they are stowed.
    `lean` builds round parts with fewer sides, for NPC boats seen from across the water, whose
    GPU slot holds fewer quads than the player's boat buffer.
    """

    def __init__(self, figure: bool = False, lean: bool = False):
        self.faces: list[Face] = []
        self.figure = figure
        self.lean = lean

    def quad(self, points, color, normal=None, emissive=None):
        points = np.asarray(points, np.float32)
        if len(points) == 3:
            points = np.vstack([points, points[-1]])
        n = (np.cross(points[1] - points[0], points[2] - points[0]) if normal is None
             else np.asarray(normal, np.float32))
        n = n / (np.linalg.norm(n) + 1e-8)
        self.faces.append(Face(points, n.astype(np.float32), np.asarray(color, np.float32), "cam", emissive))

    def face(self, points, color, outward, emissive=None):
        """A planar quad (or triangle) whose normal is its own, turned to agree with `outward`."""
        points = np.asarray(points, np.float32)
        if len(points) == 4:
            # The cross of the diagonals: a planar quad's normal, and a fair one for a slightly warped quad.
            n = np.cross(points[2] - points[0], points[3] - points[1])
        else:
            n = np.cross(points[1] - points[0], points[2] - points[0])
        if float(np.linalg.norm(n)) < 1e-9:
            return
        if float(n @ np.asarray(outward, np.float32)) < 0:
            n = -n
        self.quad(points, color, n, emissive)

    def box(self, centre, size, color, emissive=None, bottom=False):
        x, y, z = centre
        a, b, d = np.asarray(size, np.float32) * 0.5
        q = self.quad
        q([(x-a, y+b, z-d), (x+a, y+b, z-d), (x+a, y+b, z+d), (x-a, y+b, z+d)], color, (0, 1, 0), emissive)
        if bottom:
            q([(x-a, y-b, z-d), (x-a, y-b, z+d), (x+a, y-b, z+d), (x+a, y-b, z-d)], color, (0, -1, 0), emissive)
        q([(x-a, y-b, z-d), (x+a, y-b, z-d), (x+a, y+b, z-d), (x-a, y+b, z-d)], color, (0, 0, -1), emissive)
        q([(x-a, y-b, z+d), (x-a, y+b, z+d), (x+a, y+b, z+d), (x+a, y-b, z+d)], color, (0, 0, 1), emissive)
        q([(x-a, y-b, z-d), (x-a, y+b, z-d), (x-a, y+b, z+d), (x-a, y-b, z+d)], color, (-1, 0, 0), emissive)
        q([(x+a, y-b, z-d), (x+a, y-b, z+d), (x+a, y+b, z+d), (x+a, y+b, z-d)], color, (1, 0, 0), emissive)

    def tube(self, a, b, r, color, sides=6, emissive=None, caps=False):
        if self.lean:
            sides = min(sides, 6 if r > 0.1 else 4 if r > 0.02 else 3)
        a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
        axis = b - a
        axis = axis / (np.linalg.norm(axis) + 1e-8)
        ref = np.array([0, 1, 0] if abs(axis[1]) < 0.9 else [1, 0, 0], np.float32)
        u = np.cross(axis, ref)
        u = u / (np.linalg.norm(u) + 1e-8)
        v = np.cross(axis, u)
        ring = [math.cos(i * math.tau / sides) * u + math.sin(i * math.tau / sides) * v for i in range(sides)]
        for i in range(sides):
            n, m = ring[i], ring[(i + 1) % sides]
            self.quad([a + n * r, b + n * r, b + m * r, a + m * r], color, n + m, emissive)
        if caps:
            for end, out in ((a, -axis), (b, axis)):
                for i in range(0, sides, 2):
                    pts = [end] + [end + ring[(i + k) % sides] * r for k in range(3)]
                    self.face(pts, color, out, emissive)

    def ring(self, centre, radius, r, color, segments=10, axis="z"):
        cx, cy, cz = centre
        for i in range(segments):
            a, b = i * math.tau / segments, (i + 1) * math.tau / segments
            if axis == "z":
                p = (cx + math.cos(a) * radius, cy + math.sin(a) * radius, cz)
                q = (cx + math.cos(b) * radius, cy + math.sin(b) * radius, cz)
            else:
                p = (cx + math.cos(a) * radius, cy, cz + math.sin(a) * radius)
                q = (cx + math.cos(b) * radius, cy, cz + math.sin(b) * radius)
            self.tube(p, q, r, color, 4)

    def disc(self, centre, u, v, radius, color, normal, segments=8, emissive=None):
        """A flat polygon of `segments` sides in the plane of unit vectors u, v, facing `normal`."""
        c = np.asarray(centre, np.float32)
        u, v = np.asarray(u, np.float32), np.asarray(v, np.float32)
        pts = [c + (u * math.cos(i * math.tau / segments) + v * math.sin(i * math.tau / segments)) * radius
               for i in range(segments)]
        for i in range(0, segments, 2):
            self.face([c, pts[i], pts[(i + 1) % segments], pts[(i + 2) % segments]], color, normal, emissive)

    def ball(self, centre, radii, color, rings=5, segments=8, emissive=None):
        """A closed ellipsoid of quads, with triangles at the poles, every face turned outward."""
        if self.lean:
            rings, segments = min(rings, 4), min(segments, 6)
        centre = np.asarray(centre, np.float32)
        rx, ry, rz = radii

        def point(i, j):
            lat = -math.pi / 2 + math.pi * i / rings
            lon = math.tau * j / segments
            return centre + np.array((rx * math.cos(lat) * math.cos(lon), ry * math.sin(lat),
                                      rz * math.cos(lat) * math.sin(lon)), np.float32)

        for i in range(rings):
            for j in range(segments):
                a, b, c, d = point(i, j), point(i, j + 1), point(i + 1, j + 1), point(i + 1, j)
                points = [a, c, d] if i == 0 else [a, b, c] if i == rings - 1 else [a, b, c, d]
                self.face(points, color, np.mean(points, axis=0) - centre, emissive)

    def extend(self, faces):
        self.faces.extend(faces)


# --- the shared hull ---------------------------------------------------------

def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


class _Hull:
    """One boat's sections: half-widths and heights at each station, eye-local.

    The bottom is flat (or a V) aft and sweeps up toward the stem over the forward part of the
    hull (`rocker`), while its foot rakes aft (`bottom_z`), so the bow stands clear of the water.
    """

    def __init__(self, model, spec):
        self.model, self.spec = model, spec
        self.water = -model.eye_height
        self.t = np.linspace(0.0, 1.0, STATIONS)
        self.z = model.stern + self.t * model.length
        self.vee = spec.bottom < 0.5
        self.pointed = spec.bow_width < 0.2
        self.rake = min(0.55, model.length * (0.10 if self.pointed else 0.05))

    def width(self, t):
        s = self.spec
        if t < 0.4:
            fraction = s.stern_width + (1 - s.stern_width) * _smooth(t / 0.4)
        else:
            fraction = 1 - (1 - s.bow_width) * ((t - 0.4) / 0.6) ** 1.7
        return self.model.half_beam * fraction

    def gunwale(self, t):
        return self.water + self.spec.sheer + self.spec.bow_rise * t ** 2.2

    def rocker(self, t):
        return _smooth((t - 0.58) / 0.42)

    def chine_y(self, t=0.5):
        base = self.water - self.model.draft * (0.35 if self.vee else 0.85)
        lift = self.water + (0.02 if self.vee else min(0.04, self.spec.deck - 0.03))
        return base + (lift - base) * self.rocker(t)

    def keel_y(self, t=0.5):
        if not self.vee:
            return self.chine_y(t)
        base = self.water - self.model.draft
        return base + (self.water - 0.06 - base) * self.rocker(t)

    def bottom_z(self, t):
        return self.model.stern + t * self.model.length - self.rake * self.rocker(t) ** 1.5

    def deck_y(self):
        return self.water + self.spec.deck

    def at(self, z):
        t = (z - self.model.stern) / self.model.length
        return self.width(t), self.gunwale(t)

    def side_x(self, t, y):
        """The hull's outside half-width at height `y` in the section at `t`."""
        w, g, cy = self.width(t), self.gunwale(t), self.chine_y(t)
        c = w * self.spec.bottom
        if y >= cy:
            return c + (w - c) * min(1.0, (y - cy) / max(g - cy, 1e-6))
        ky = self.keel_y(t)
        return c * max(0.0, (y - ky) / max(cy - ky, 1e-6))

    def inner_x(self, z, y):
        """Half-width just inside the liner at height `y` and station `z`: room for a thwart's end."""
        t = (z - self.model.stern) / self.model.length
        w, g = self.width(t), self.gunwale(t)
        floor = self.deck_y()
        fw = self._floor_w(t)
        k = min(1.0, max(0.0, (y - floor) / max(g - floor, 1e-6)))
        return fw + (w * 0.93 - fw) * k

    def _floor_w(self, t):
        return max(0.0, min(self.side_x(t, self.deck_y()) - 0.03, self.width(t) * 0.92))

    def stem_z(self, y):
        """z of the stem (or the raked bow plate) at height `y`."""
        g, cy = self.gunwale(1.0), self.chine_y(1.0)
        k = min(1.0, max(0.0, (y - cy) / max(g - cy, 1e-6)))
        return self.bottom_z(1.0) + (self.model.bow - self.bottom_z(1.0)) * k


def _shell(m, hull, c, boot=None):
    """Sides, gunwale, liner, floor, bottom, transom and stem for a monohull.

    Args:
        m: The mesh.
        hull: The boat's `_Hull`.
        c: Its colours (hull, inner, deck).
        boot: An optional waterline stripe colour.
    """
    s = hull.spec
    rail = np.asarray(s.rail, np.float32)
    colour, inner, deck = c.hull, c.inner, c.deck
    ts = list(hull.t)
    zs = [float(z) for z in hull.z]
    widths = [hull.width(t) for t in ts]
    tops = [hull.gunwale(t) for t in ts]
    chines = [hull.chine_y(t) for t in ts]
    keels = [hull.keel_y(t) for t in ts]
    bzs = [hull.bottom_z(t) for t in ts]
    floor = hull.deck_y()
    floors = [hull._floor_w(t) for t in ts]
    # The floor and liner stop short of the raked stem at floor height.
    fzs = list(zs)
    fzs[-1] = min(zs[-1], hull.stem_z(floor) - 0.03)
    if widths[-1] < 0.05:
        floors[-1] = 0.0
    last = STATIONS - 1
    for i in range(last):
        z0, z1, w0, w1, g0, g1 = zs[i], zs[i + 1], widths[i], widths[i + 1], tops[i], tops[i + 1]
        c0, c1 = w0 * s.bottom, w1 * s.bottom
        y0, y1, k0, k1, b0, b1 = chines[i], chines[i + 1], keels[i], keels[i + 1], bzs[i], bzs[i + 1]
        f0, f1, fz0, fz1 = floors[i], floors[i + 1], fzs[i], fzs[i + 1]
        for side in (-1, 1):
            m.face([(side*w0, g0, z0), (side*w1, g1, z1), (side*c1, y1, b1), (side*c0, y0, b0)], colour, (side, 0, 0))
            if hull.vee:
                m.face([(side*c0, y0, b0), (side*c1, y1, b1), (0, k1, b1), (0, k0, b0)], colour * 0.8, (side, -1, 0))
            # The liner shows from the helm; it meets the floor inside the hull's own walls.
            m.face([(side*w0*0.93, g0, z0), (side*w1*0.93, g1, z1), (side*f1, floor, fz1), (side*f0, floor, fz0)],
                   inner, (-side, 0.3, 0))
            # A gunwale cap with an outer lip, and a darker rub strip below it.
            m.face([(side*w0*0.92, g0+0.012, z0), (side*(w0+0.015), g0+0.012, z0),
                    (side*(w1+0.015), g1+0.012, z1), (side*w1*0.92, g1+0.012, z1)], rail, (0, 1, 0))
            m.face([(side*(w0+0.015), g0+0.012, z0), (side*(w1+0.015), g1+0.012, z1),
                    (side*(w1+0.015), g1-0.03, z1), (side*(w0+0.015), g0-0.03, z0)], rail * 0.85, (side, 0, 0))
            m.face([(side*w0*0.92, g0+0.012, z0), (side*w1*0.92, g1+0.012, z1),
                    (side*w1*0.92, g1-0.012, z1), (side*w0*0.92, g0-0.012, z0)], rail * 0.75, (-side, 0, 0))
            m.face([(side*w0*1.008, g0-0.06, z0), (side*w1*1.008, g1-0.06, z1),
                    (side*w1*1.008, g1-0.10, z1), (side*w0*1.008, g0-0.10, z0)], colour * 0.62, (side, 0, 0))
            if boot is not None and i < last - 1:
                ya, yb = hull.water + 0.03, hull.water + 0.08
                xa0, xb0 = hull.side_x(ts[i], ya) * 1.006, hull.side_x(ts[i], yb) * 1.006
                xa1, xb1 = hull.side_x(ts[i+1], ya) * 1.006, hull.side_x(ts[i+1], yb) * 1.006
                m.face([(side*xb0, yb, z0), (side*xb1, yb, z1), (side*xa1, ya, z1), (side*xa0, ya, z0)],
                       boot, (side, 0, 0))
        if not hull.vee:
            m.face([(-c0, y0, b0), (-c1, y1, b1), (c1, y1, b1), (c0, y0, b0)], colour * 0.8, (0, -1, 0))
        if f0 > 0.0 or f1 > 0.0:
            m.face([(-f0, floor, fz0), (f0, floor, fz0), (f1, floor, fz1), (-f1, floor, fz1)], deck, (0, 1, 0))
    # The transom: outside down to the chine and keel, a liner face inside, and a cap across the top.
    if widths[0] > 0.05:
        w, g, z = widths[0], tops[0], zs[0]
        cw, cy, ky = w * s.bottom, chines[0], keels[0]
        m.face([(-w, g, z), (w, g, z), (cw, cy, z), (-cw, cy, z)], colour * 0.9, (0, 0, -1))
        if hull.vee:
            m.face([(-cw, cy, z), (cw, cy, z), (0, ky, z)], colour * 0.75, (0, 0, -1))
        zi = z + 0.03
        m.face([(-w*0.93, g, zi), (w*0.93, g, zi), (floors[0], floor, zi), (-floors[0], floor, zi)], inner, (0, 0.2, 1))
        m.face([(-w-0.015, g+0.012, z-0.012), (w+0.015, g+0.012, z-0.012), (w*0.93, g+0.012, zi), (-w*0.93, g+0.012, zi)],
               rail, (0, 1, 0))
        m.face([(-w-0.015, g+0.012, z-0.012), (w+0.015, g+0.012, z-0.012), (w+0.015, g-0.03, z-0.012),
                (-w-0.015, g-0.03, z-0.012)], rail * 0.85, (0, 0, -1))
    else:
        # A double-ender's sternpost.
        m.tube((0, tops[0] + 0.03, zs[0] - 0.01), (0, keels[0], bzs[0] - 0.01), 0.022, rail, 4)
    # The bow: a raked plate on a blunt bow, or a stem post where the sides meet.
    if widths[-1] > 0.05:
        w, g, z = widths[-1], tops[-1], zs[-1]
        cw, cy, ky, bz = w * s.bottom, chines[-1], keels[-1], bzs[-1]
        m.face([(-w, g, z), (w, g, z), (cw, cy, bz), (-cw, cy, bz)], colour * 0.9, (0, -0.2, 1))
        if hull.vee:
            m.face([(-cw, cy, bz), (cw, cy, bz), (0, ky, bz)], colour * 0.75, (0, -0.2, 1))
        zi = z - 0.03
        m.face([(-w*0.93, g, zi), (w*0.93, g, zi), (floors[-1], floor, fzs[-1]), (-floors[-1], floor, fzs[-1])],
               inner, (0, 0.2, -1))
        m.face([(-w-0.015, g+0.012, z+0.012), (w+0.015, g+0.012, z+0.012), (w*0.93, g+0.012, zi), (-w*0.93, g+0.012, zi)],
               rail, (0, 1, 0))
    else:
        g = tops[-1]
        m.tube((0, g + 0.03, zs[-1] + 0.012), (0, chines[-1], bzs[-1] + 0.012), 0.024, rail, 4)
        m.tube((0, chines[-1], bzs[-1] + 0.012), (0, keels[-1] - 0.02, bzs[-1] - 0.02), 0.024, rail, 4)


def _breasthook(m, hull, colour, length=0.45):
    """A small triangular deck where a pointed bow's gunwales meet: a perch and a cap for the bow."""
    colour = np.asarray(colour, np.float32)
    z1 = hull.model.bow
    z0 = z1 - length
    w0, g0 = hull.at(z0)
    g1 = hull.gunwale(1.0)
    m.face([(-w0 * 0.93, g0 + 0.008, z0), (w0 * 0.93, g0 + 0.008, z0), (0, g1 + 0.008, z1)], colour, (0, 1, 0))
    m.face([(-w0 * 0.93, g0 + 0.008, z0), (w0 * 0.93, g0 + 0.008, z0), (w0 * 0.93, g0 - 0.03, z0),
            (-w0 * 0.93, g0 - 0.03, z0)], colour * 0.8, (0, 0, -1))


def _foredeck(m, hull, colour, length):
    """A flat deck over a blunt bow at the gunwale, with a lip facing the cockpit."""
    colour = np.asarray(colour, np.float32)
    z1 = hull.model.bow - 0.03
    z0 = hull.model.bow - length
    w0, g0 = hull.at(z0)
    w1, g1 = hull.at(z1)
    m.face([(-w0 * 0.93, g0 + 0.006, z0), (w0 * 0.93, g0 + 0.006, z0), (w1 * 0.93, g1 + 0.006, z1),
            (-w1 * 0.93, g1 + 0.006, z1)], colour, (0, 1, 0))
    m.face([(-w0 * 0.93, g0 + 0.006, z0), (w0 * 0.93, g0 + 0.006, z0), (w0 * 0.93, g0 - 0.07, z0),
            (-w0 * 0.93, g0 - 0.07, z0)], colour * 0.8, (0, 0, -1))


def _platform(m, hull, c, tubes, radius):
    """Pontoon and barge decks: a flat deck on two or three capped tubes, fenced all round."""
    model = hull.model
    floor = hull.deck_y()
    z0, z1 = model.stern, model.bow
    beam = model.half_beam
    m.box((0, floor - 0.06, (z0 + z1) * 0.5), (beam * 2, 0.12, model.length), c.deck, bottom=True)
    # A fascia band hides the deck's edge.
    for side in (-1, 1):
        m.quad([(side * (beam + 0.01), floor + 0.01, z0), (side * (beam + 0.01), floor + 0.01, z1),
                (side * (beam + 0.01), floor - 0.14, z1), (side * (beam + 0.01), floor - 0.14, z0)],
               c.hull * 0.55, (side, 0, 0))
    y = hull.water - radius * 0.35
    for x in tubes:
        # Cross-members from each tube up to the deck.
        for z in np.linspace(z0 + 0.5, z1 - 0.7, 3 if m.lean else 4):
            m.box((x, (y + radius * 0.8 + floor - 0.12) * 0.5, z), (0.06, floor - 0.12 - y - radius * 0.8 + 0.02, 0.06),
                  (0.42, 0.45, 0.47))
        m.tube((x, y, z0 + 0.12), (x, y, z1 - radius), radius, c.tube, 10)
        m.tube((x, y, z1 - radius), (x, y + radius * 0.4, z1), radius * 0.55, c.tube, 8)
        m.tube((x, y + radius * 0.4, z1), (x, y + radius * 0.4, z1 + 0.01), radius * 0.55, c.tube, 8, caps=True)
        m.disc((x, y, z0 + 0.12), (1, 0, 0), (0, 1, 0), radius, c.tube * 0.8, (0, 0, -1), 10)
        # A darker lifting strake along the outer side of each outboard tube.
        if abs(x) > 0.1:
            side = math.copysign(1.0, x)
            m.tube((x + side * radius * 0.98, y, z0 + 0.2), (x + side * radius * 0.98, y, z1 - radius - 0.1), 0.02,
                   c.tube * 0.6, 4)


def _fence(m, hull, c, gate_x=0.45, stern_gate=True, height=0.62, z0=None, z1=None):
    """Fence panels and a top rail round a platform deck, with a gate at the bow (and stern)."""
    model = hull.model
    floor = hull.deck_y()
    z0 = model.stern + 0.06 if z0 is None else z0
    z1 = model.bow - 0.06 if z1 is None else z1
    beam = model.half_beam - 0.04
    panel = c.hull * 0.92
    top = floor + height
    rail = np.asarray(hull.spec.rail, np.float32)
    for side in (-1, 1):
        m.box((side * beam, floor + height * 0.5, (z0 + z1) * 0.5), (0.04, height - 0.08, z1 - z0), panel)
        m.tube((side * beam, top, z0), (side * beam, top, z1), 0.025, rail, 6)
        for z in np.linspace(z0, z1, 4 if m.lean else 5):
            m.tube((side * beam, floor, z), (side * beam, top, z), 0.02, rail, 4)
    for z, gate in ((z1, True), (z0, stern_gate)):
        for side in (-1, 1):
            a, b = side * beam, side * (gate_x if gate else 0.0)
            if abs(a - b) > 0.05:
                m.box(((a + b) * 0.5, floor + height * 0.5, z), (abs(a - b), height - 0.08, 0.04), panel)
                m.tube((a, top, z), (b, top, z), 0.025, rail, 6)
                m.tube((b, floor, z), (b, top, z), 0.025, rail, 4)


# --- fittings -------------------------------------------------------------------

def _thwart(m, hull, z, top, colour, depth=0.24, thick=0.04, post=True):
    """A seat plank across the hull at `top` height, its ends meeting the liner, on a centre post."""
    colour = np.asarray(colour, np.float32)
    half = hull.inner_x(z, top - thick)
    m.box((0, top - thick * 0.5, z), (half * 2, thick, depth), colour, bottom=True)
    if post and top - thick - hull.deck_y() > 0.08:
        m.box((0, (top - thick + hull.deck_y()) * 0.5, z), (0.06, top - thick - hull.deck_y(), 0.06), colour * 0.8)
    return half


def _seat_box(m, hull, z, top, colour, depth=0.36, width=None, x=0.0):
    """A boxed bench from the floor to `top`, liner to liner unless `width` is given, with a cushion."""
    colour = np.asarray(colour, np.float32)
    half = hull.inner_x(z, top) if width is None else width * 0.5
    _block(m, hull, z - depth / 2, z + depth / 2, top - 0.06, colour * 0.85, x - half, x + half)
    cushion = min(half, hull.inner_x(z, top - 0.06) - abs(x)) - 0.01
    m.box((x, top - 0.03, z), (cushion * 2, 0.06, depth - 0.02), colour)
    return half


def _block(m, hull, z0, z1, top, colour, xl=-9.0, xr=9.0, bottom=None, top_colour=None, top_front=None):
    """A solid block from the floor (or `bottom`) up to `top`, between z0 and z1 and xl..xr, its sides
    cut to the liner, so a console, casting deck or bench base never shows through a V-bottom.
    `top_front` slopes the top to that height at z1."""
    colour = np.asarray(colour, np.float32)
    lid = colour if top_colour is None else np.asarray(top_colour, np.float32)
    y0 = hull.deck_y() if bottom is None else bottom
    t0, t1 = top, (top if top_front is None else top_front)

    def edge(z, y):
        w = hull.inner_x(z, y)
        return max(xl, -w), min(xr, w)

    (la0, ra0), (lt0, rt0) = edge(z0, y0), edge(z0, t0)
    (la1, ra1), (lt1, rt1) = edge(z1, y0), edge(z1, t1)
    m.face([(lt0, t0, z0), (rt0, t0, z0), (rt1, t1, z1), (lt1, t1, z1)], lid, (0, 1, 0))
    m.face([(la0, y0, z0), (ra0, y0, z0), (rt0, t0, z0), (lt0, t0, z0)], colour * 0.92, (0, 0, -1))
    m.face([(la1, y0, z1), (ra1, y0, z1), (rt1, t1, z1), (lt1, t1, z1)], colour * 0.92, (0, 0, 1))
    m.face([(la0, y0, z0), (la1, y0, z1), (lt1, t1, z1), (lt0, t0, z0)], colour * 0.85, (-1, 0, 0))
    m.face([(ra0, y0, z0), (ra1, y0, z1), (rt1, t1, z1), (rt0, t0, z0)], colour * 0.85, (1, 0, 0))


def _floorboards(m, hull, colour, t0=0.12, t1=0.78, count=3):
    """Slatted floorboards following the floor's own width from station to station."""
    colour = np.asarray(colour, np.float32)
    y = hull.deck_y() + 0.012
    ts = [t for t in hull.t if t0 <= t <= t1]
    for a, b in zip(ts, ts[1:]):
        za, zb = hull.model.stern + a * hull.model.length, hull.model.stern + b * hull.model.length
        wa, wb = hull._floor_w(a), hull._floor_w(b)
        for k in range(count):
            f = (k + 0.5) / count * 2.0 - 1.0
            h = 0.32 / count
            m.quad([((f - h) * wa, y, za), ((f + h) * wa, y, za), ((f + h) * wb, y, zb), ((f - h) * wb, y, zb)],
                   colour * (0.96 + 0.04 * (k % 2)), (0, 1, 0))


def _seat_back(m, hull, z, seat_top, colour, height=0.30, width=None, x=0.0):
    """A cushioned backrest rising from a bench's rear edge at `z`, leaning a little aft."""
    colour = np.asarray(colour, np.float32)
    y0, y1 = seat_top - 0.02, seat_top + height
    half = (hull.inner_x(z, y1) - 0.02) if width is None else width * 0.5
    a, b, za, zb = x - half, x + half, z, z - 0.06
    t = 0.06
    m.face([(a, y0, za), (b, y0, za), (b, y1, zb), (a, y1, zb)], colour, (0, 0.2, 1))
    m.face([(a, y0, za - t), (b, y0, za - t), (b, y1, zb - t), (a, y1, zb - t)], colour * 0.85, (0, -0.2, -1))
    m.face([(a, y1, zb), (b, y1, zb), (b, y1, zb - t), (a, y1, zb - t)], colour * 0.95, (0, 1, 0))
    for e, n in ((a, -1), (b, 1)):
        m.face([(e, y0, za), (e, y1, zb), (e, y1, zb - t), (e, y0, za - t)], colour * 0.8, (n, 0, 0))


def _cleat(m, x, y, z, along=(0, 0, 1)):
    """A small deck cleat: a base and a bar across it."""
    a = np.asarray(along, np.float32)
    m.box((x, y + 0.012, z), (0.04, 0.024, 0.04), STEEL)
    m.tube(np.array((x, y + 0.03, z)) - a * 0.07, np.array((x, y + 0.03, z)) + a * 0.07, 0.012, STEEL, 4)


def _oarlocks(m, hull, z):
    """Bronze oarlock horns on both gunwales at `z`; returns their (x, y) for the oars."""
    w, g = hull.at(z)
    for side in (-1, 1):
        m.box((side * (w + 0.005), g + 0.025, z), (0.05, 0.03, 0.08), (0.70, 0.56, 0.30))
        for dz in (-0.03, 0.03):
            m.tube((side * (w + 0.005), g + 0.04, z + dz), (side * (w + 0.005), g + 0.09, z + dz), 0.008,
                   (0.70, 0.56, 0.30), 4)
    return w + 0.005, g + 0.065


def _oar(m, handle, lock, water, wood, outboard=1.6, inboard=True):
    """A straight oar from its handle through the oarlock and out to a blade near the water.

    Without `inboard` only the loom outside the lock is built: first person draws the handle in
    the paw itself (skipper.py).
    """
    handle, lock = np.asarray(handle, np.float32), np.asarray(lock, np.float32)
    axis = (lock - handle) / np.linalg.norm(lock - handle)
    if axis[1] < -0.05:
        # Run out until the blade's tip dips in the water, within an oar's length.
        outboard = min(max((float(lock[1]) - (water - 0.02)) / -float(axis[1]), 1.0), 1.8)
    tip = lock + axis * outboard
    if inboard:
        grip_end = handle - axis * 0.06
        m.tube(grip_end, handle + axis * 0.08, 0.019, np.asarray(wood, np.float32) * 0.7, 6)
        m.tube(handle + axis * 0.08, tip - axis * 0.45, 0.022, wood, 6)
    else:
        m.tube(lock - axis * 0.10, tip - axis * 0.45, 0.022, wood, 6)
    across = np.cross(axis, (0.0, 1.0, 0.0))
    across = across / (np.linalg.norm(across) + 1e-8)
    up = np.cross(across, axis)
    root, end = tip - axis * 0.45, tip
    blade = np.asarray(wood, np.float32) * 0.92
    pts = [root + up * 0.03, end + up * 0.075, end - up * 0.075, root - up * 0.03]
    m.face(pts, blade, across)
    m.face(pts[::-1], blade * 0.9, -across)
    # A leather collar where the oar sits in the lock.
    m.tube(lock - axis * 0.05, lock + axis * 0.05, 0.026, (0.34, 0.24, 0.16), 6)


def _held_oars(m, hull, st, lock_z, wood):
    """Both oars from the rowing paws through their locks."""
    lock_x, lock_y = _oarlocks(m, hull, lock_z)
    for side in (-1, 1):
        grip = helm.oar_grip(st, side)
        _oar(m, grip, (side * lock_x, lock_y, lock_z), hull.water, wood)


FP_OAR_GRIP = (0.40, -0.31, 0.80)  # where the first-person paws hold the oars (skipper.py), starboard


def oarlock(model) -> tuple[float, float, float] | None:
    """The starboard oarlock of a generated rowing boat, eye frame; the port one mirrors it. None without oars."""
    st = station(model)
    if st.pose != "row":
        return None
    hull = _Hull(model, SPECS[model.id])
    lock_z = st.z - 0.10
    w, g = hull.at(lock_z)
    return w + 0.005, g + 0.065, lock_z


def _first_person_oars(m, hull, lock_z, wood):
    """The oars' looms outside the locks, on the line from the first-person paws (skipper.py) through them."""
    lock_x, lock_y = _oarlocks(m, hull, lock_z)
    for side in (-1, 1):
        handle = (side * FP_OAR_GRIP[0], FP_OAR_GRIP[1], FP_OAR_GRIP[2])
        _oar(m, handle, (side * lock_x, lock_y, lock_z), hull.water, wood, inboard=False)


def _resting_oars(m, hull, lock_z, wood):
    """Both oars shipped: handles inboard under the thwart line, blades trailing aft above the water."""
    lock_x, lock_y = _oarlocks(m, hull, lock_z)
    for side in (-1, 1):
        handle = (side * lock_x * 0.25, lock_y + 0.05, lock_z + 0.30)
        _oar(m, handle, (side * lock_x, lock_y, lock_z), hull.water, wood, outboard=1.4)


def _held_paddle(m, st, water, wood, blade=None):
    """The paddle in the sitting paws: a T-grip above the high paw, the shaft through both, a blade in the water."""
    top, axis = helm.paddle_line(st)
    blade_colour = np.asarray(wood if blade is None else blade, np.float32)
    grip = top - axis * 0.09
    if axis[1] < -0.05:
        length = (float(top[1]) - (water - 0.30)) / -float(axis[1])
    else:
        length = 1.2
    length = min(max(length, 0.8), 1.6)
    end = top + axis * length
    neck = end - axis * 0.42
    m.tube(grip, neck, 0.016, wood, 6)
    across = np.cross(axis, (0.0, 0.0, 1.0))
    across = across / (np.linalg.norm(across) + 1e-8)
    m.tube(grip - across * 0.05, grip + across * 0.05, 0.016, np.asarray(wood, np.float32) * 0.8, 4)
    face = np.cross(axis, across)
    pts = [neck + across * 0.03, end + across * 0.075, end - across * 0.075, neck - across * 0.03]
    m.face(pts, blade_colour, face)
    m.face(pts[::-1], blade_colour * 0.9, -face)


def _stowed_paddle(m, hull, wood, z=None):
    """A spare paddle lying along the starboard side of the floor."""
    model = hull.model
    z = model.stern * 0.15 if z is None else z
    t = (z - model.stern) / model.length
    x = min(hull._floor_w(t), 0.30) * 0.6
    y = hull.deck_y() + 0.02
    m.tube((x, y, z - 0.55), (x, y, z + 0.30), 0.016, wood, 4)
    pts = [(x - 0.03, y, z + 0.30), (x + 0.03, y, z + 0.30), (x + 0.07, y, z + 0.72), (x - 0.07, y, z + 0.72)]
    m.face(pts, np.asarray(wood, np.float32) * 0.9, (0, 1, 0))


def _tiller_rig(model, hull, st):
    """A tiller for a standing `tiller` station: its grip behind the station's shoulder, on the rail line."""
    from .skipperview import tiller_grip_for
    if model.family == "jon":
        pivot = model.stern - 0.04
        swivel = hull.gunwale(0.0) + 0.165
        root, arm = -0.03, 0.18
    else:
        pivot = model.stern - 0.05
        swivel = hull.gunwale(0.0) + 0.05
        root, arm = 0.0, 0.18
    grip = tiller_grip_for(st)
    knuckle = np.array((0.0, swivel, pivot + arm), np.float32)
    extension = tuple(float(v) for v in (grip - knuckle))
    return boatmesh.TillerRig(pivot, swivel, root, arm, extension)


def outboard_mount(model) -> boatmesh.Mount | None:
    """Where a generated boat's outboard hangs on its transom (boatmesh.Mount), or None without one.

    Its girth is outboard.OUTBOARD_SCALE's, which also sizes the motor's collision box (boat.footprint).
    """
    scale = OUTBOARD_SCALE.get(model.id)
    if scale is None:
        return None
    hull = _Hull(model, SPECS[model.id])
    pivot = model.stern - MOUNT_OFFSET
    if model.family == "pontoon":
        # On a bracket at the deck's aft edge, like the classic pontoon's.
        return boatmesh.Mount(pivot, hull.deck_y() - 0.03, hull.water, scale)
    return boatmesh.Mount(pivot, hull.gunwale(0.0), hull.water, scale)


def _outboard(m, hull, state, motor):
    """The boat's outboard clamped on the transom, yawed with the helm's steer."""
    m.extend(boatmesh.outboard_faces(state.steer, motor, outboard_mount(hull.model)))


def _outboard_well(m, hull, colour):
    """A splashwell box across the transom, inboard of the outboard, as on console boats."""
    model = hull.model
    _w, g = hull.at(model.stern + 0.3)
    _block(m, hull, model.stern + 0.03, model.stern + 0.36, g - 0.05, colour)


def _wheel(m, st, state, spokes=3, colour=DARK, ship=False):
    """The helm wheel at the station's paws, its rim and spokes turned by the steer, and its shaft."""
    hub, axis, radius = helm.wheel(st)
    u = np.cross(axis, (0.0, 1.0, 0.0))
    u = u / np.linalg.norm(u)
    v = np.cross(u, axis)
    spin = state.steer * 0.7
    rim = 0.016 if ship else 0.013
    segments = 8 if m.lean else 12
    for i in range(segments):
        a, b = i * math.tau / segments, (i + 1) * math.tau / segments
        p = hub + (u * math.cos(a) + v * math.sin(a)) * radius
        q = hub + (u * math.cos(b) + v * math.sin(b)) * radius
        m.tube(p, q, rim, colour, 4)
    for k in range(spokes):
        a = spin + k * math.tau / spokes
        d = u * math.cos(a) + v * math.sin(a)
        m.tube(hub, hub + d * (radius * (1.35 if ship else 1.0)), 0.007 if not ship else 0.011,
               STEEL if not ship else colour, 4)
        if ship:
            end = hub + d * radius * 1.35
            m.tube(end, end + d * 0.05, 0.014, colour, 4)
    m.tube(hub - axis * 0.02, hub + axis * 0.09, 0.016, STEEL, 6)
    return hub, axis


def _console(m, hull, st, state, colour, width=0.46, depth=0.40, glass=GLASS, screen=0.26):
    """A helm console just ahead of the station: the wheel on its aft face, a dash, gauges and a windscreen."""
    colour = np.asarray(colour, np.float32)
    hub, axis = _wheel(m, st, state)
    floor = hull.deck_y()
    aft = float(hub[2] + axis[2] * 0.07)
    top = float(hub[1]) + 0.13
    x = st.x
    m.box((x, (floor + top) * 0.5, aft + depth * 0.5), (width, top - floor, depth), colour)
    # A sloped dash on the top, its face toward the helm, with two gauges and a throttle.
    dash_top = top + 0.08
    m.face([(x - width / 2, top, aft), (x + width / 2, top, aft), (x + width / 2, dash_top, aft + 0.16),
            (x - width / 2, dash_top, aft + 0.16)], colour * 0.9, (0, 1, -0.6))
    for side in (-1, 1):
        m.face([(x + side * width / 2, top, aft), (x + side * width / 2, dash_top, aft + 0.16),
                (x + side * width / 2, top, aft + 0.16)], colour * 0.8, (side, 0, 0))
    m.box((x, (top + dash_top) * 0.5, aft + depth * 0.5 + 0.08), (width, dash_top - top, depth - 0.16), colour * 0.9)
    for gx in (-0.10, 0.10):
        centre = np.array((x + gx, top + 0.045, aft + 0.085), np.float32)
        m.disc(centre + np.array((0, 0.004, -0.005), np.float32), (1, 0, 0), (0, 0.45, 0.89), 0.035, DARK,
               (0, 0.89, -0.45))
        m.disc(centre + np.array((0, 0.008, -0.008), np.float32), (1, 0, 0), (0, 0.45, 0.89), 0.022, (0.86, 0.84, 0.74),
               (0, 0.89, -0.45))
    m.box((x + width / 2 + 0.03, top - 0.05, aft + 0.12), (0.05, 0.10, 0.10), DARK)
    m.tube((x + width / 2 + 0.03, top, aft + 0.12), (x + width / 2 + 0.03, top + 0.12, aft + 0.08), 0.01, STEEL, 4)
    m.box((x + width / 2 + 0.03, top + 0.13, aft + 0.08), (0.04, 0.03, 0.03), DARK)
    if screen:
        front = aft + depth - 0.02
        base, rise = dash_top, screen
        pane = [(x - width / 2, base, front), (x + width / 2, base, front), (x + width / 2 - 0.03, base + rise, front - 0.08),
                (x - width / 2 + 0.03, base + rise, front - 0.08)]
        m.face(pane, glass, (0, 0.3, -1))
        m.face(pane[::-1], np.asarray(glass, np.float32) * 0.85, (0, 0.3, 1))
        m.tube((x - width / 2, base + rise, front - 0.08), (x + width / 2, base + rise, front - 0.08), 0.012, STEEL, 4)
        for side in (-1, 1):
            m.tube((x + side * width / 2, base, front), (x + side * (width / 2 - 0.03), base + rise, front - 0.08),
                   0.012, STEEL, 4)
    return aft, top


def _pedestal(m, hull, st, state, colour, ship=True):
    """A binnacle pedestal on the deck with a spoked ship's wheel on its aft face."""
    colour = np.asarray(colour, np.float32)
    hub, axis = _wheel(m, st, state, spokes=6, colour=colour, ship=ship)
    floor = hull.deck_y()
    aft = float(hub[2] + axis[2] * 0.09)
    m.box((st.x, (floor + hub[1] + 0.10) * 0.5, aft + 0.10), (0.20, float(hub[1]) + 0.10 - floor, 0.20), colour)
    m.box((st.x, float(hub[1]) + 0.14, aft + 0.10), (0.26, 0.08, 0.26), colour * 0.8)
    m.disc((st.x, float(hub[1]) + 0.185, aft + 0.10), (1, 0, 0), (0, 0, 1), 0.09, (0.86, 0.74, 0.40), (0, 1, 0), 8)


def _dash(m, hull, st, state, colour, z_front, glass=GLASS, height=0.30):
    """A full-width dashboard across the cockpit, the wheel on its face, sloping forward down to the
    foredeck, with a windshield standing on the deck along its front edge."""
    colour = np.asarray(colour, np.float32)
    hub, axis = _wheel(m, st, state)
    aft = float(hub[2] + axis[2] * 0.07)
    _w, deck = hull.at(z_front)
    top = max(float(hub[1]) + 0.05, deck + 0.04)
    _block(m, hull, aft, z_front, top, colour, top_front=deck + 0.016)
    for k, gx in enumerate((-0.14, -0.05, 0.05)):
        centre = np.array((st.x + gx, top - 0.06, aft - 0.004), np.float32)
        m.disc(centre, (1, 0, 0), (0, 1, 0), 0.03 if k else 0.04, (0.90, 0.88, 0.80), (0, 0, -1))
    _windshield(m, hull, z_front, glass=glass, height=height, base=deck + 0.016)
    return aft, top


def _windshield(m, hull, z, glass=GLASS, height=0.34, base=None):
    """A raked windshield standing on the deck at `z`: its top leans aft toward the helm, glass both ways."""
    w, g = hull.at(z)
    y = g if base is None else base
    a, b = w * 0.86, w * 0.74
    top_z = z - 0.16
    pts = [(-a, y, z), (a, y, z), (b, y + height, top_z), (-b, y + height, top_z)]
    m.face(pts, glass, (0, 0.4, -1))
    m.face(pts[::-1], np.asarray(glass, np.float32) * 0.85, (0, 0.4, 1))
    m.tube((-a, y, z), (-b, y + height, top_z), 0.015, STEEL, 4)
    m.tube((a, y, z), (b, y + height, top_z), 0.015, STEEL, 4)
    m.tube((-b, y + height, top_z), (b, y + height, top_z), 0.015, STEEL, 4)
    m.tube((0, y, z), (0, y + height, top_z), 0.01, STEEL, 4)


def _canopy(m, hull, z0, z1, colour, height=1.95, posts=(0.70, 0.70, 0.72), half=None):
    floor = hull.deck_y()
    w0, _ = hull.at(z0)
    w1, _ = hull.at(z1)
    half = min(w0, w1) * 0.88 if half is None else half
    for z in (z0, z1):
        for side in (-1, 1):
            m.tube((side * half, floor, z), (side * half, floor + height, z), 0.022, posts, 6)
        m.tube((-half, floor + height, z), (half, floor + height, z), 0.02, posts, 4)
    for side in (-1, 1):
        m.tube((side * half, floor + height, z0), (side * half, floor + height, z1), 0.02, posts, 4)
    m.box((0, floor + height + 0.03, (z0 + z1) * 0.5), (half * 2 + 0.1, 0.05, abs(z1 - z0) + 0.2), colour,
          bottom=True)


def _cabin(m, hull, z0, z1, wall, roof, height=1.0, inset=0.88, windows=(0.30, 0.44, 0.50), door=True):
    floor = hull.deck_y()
    w, _ = hull.at((z0 + z1) * 0.5)
    half = w * inset
    centre = ((z0 + z1) * 0.5)
    m.box((0, floor + height * 0.5, centre), (half * 2, height, abs(z1 - z0)), wall)
    m.box((0, floor + height + 0.04, centre), (half * 2 + 0.12, 0.08, abs(z1 - z0) + 0.12), roof, bottom=True)
    # Window bands on both sides, just proud of the walls, with frames.
    for side in (-1, 1):
        x = side * (half + 0.005)
        m.quad([(x, floor+height*0.45, z0+0.15), (x, floor+height*0.45, z1-0.15),
                (x, floor+height*0.80, z1-0.15), (x, floor+height*0.80, z0+0.15)], windows, (side, 0, 0))
        m.quad([(x, floor+height*0.42, z0+0.12), (x, floor+height*0.42, z1-0.12),
                (x, floor+height*0.45, z1-0.12), (x, floor+height*0.45, z0+0.12)], np.asarray(wall) * 0.7, (side, 0, 0))
    for zf, n in ((min(z0, z1) - 0.005, -1), (max(z0, z1) + 0.005, 1)):
        if door and n < 0:
            # A door on the aft face, a window either side of it.
            m.quad([(-0.18, floor + 0.02, zf), (0.18, floor + 0.02, zf), (0.18, floor + height * 0.86, zf),
                    (-0.18, floor + height * 0.86, zf)], np.asarray(wall) * 0.72, (0, 0, -1))
            m.box((0.12, floor + height * 0.45, zf - 0.02), (0.03, 0.03, 0.04), (0.86, 0.74, 0.40))
            for side in (-1, 1):
                xa, xb = side * 0.26, side * half * 0.80
                if abs(xb) - abs(xa) > 0.1:
                    m.quad([(xa, floor+height*0.45, zf), (xb, floor+height*0.45, zf), (xb, floor+height*0.80, zf),
                            (xa, floor+height*0.80, zf)], windows, (0, 0, -1))
        else:
            m.quad([(-half*0.7, floor+height*0.45, zf), (half*0.7, floor+height*0.45, zf),
                    (half*0.7, floor+height*0.80, zf), (-half*0.7, floor+height*0.80, zf)], windows, (0, 0, n))
    return half


def _stars(m, hull, count, colour=(0.96, 0.92, 0.70), seed=0):
    """Small emissive freckles scattered along the sheer, fixed per boat."""
    rng = np.random.default_rng(seed)
    for _ in range(count):
        t = float(rng.uniform(0.05, 0.85))
        side = 1 if rng.uniform() > 0.5 else -1
        z = hull.model.stern + t * hull.model.length
        y = hull.gunwale(t) - float(rng.uniform(0.12, 0.40))
        x = hull.side_x(t, y) * 1.012
        m.quad([(side*x, y, z), (side*x, y+0.04, z), (side*x, y+0.04, z+0.04),
                (side*x, y, z+0.04)], colour, (side, 0, 0), STAR)


def _sail(m, hull, state, mast_z, cloth=(0.95, 0.93, 0.84), metal=STEEL):
    """Mast, spreaders, stays, boom, mainsail and jib; the boom swings with the wind when raised."""
    model = hull.model
    deck = hull.deck_y() + 0.25
    top = deck + model.length * 0.95
    m.tube((0, hull.deck_y(), mast_z), (0, top, mast_z), 0.035, metal, 8)
    spreader = deck + (top - deck) * 0.6
    m.tube((-0.32, spreader, mast_z), (0.32, spreader, mast_z), 0.012, metal, 4)
    for side in (-1, 1):
        w, g = hull.at(mast_z - 0.3)
        m.tube((side * w, g, mast_z - 0.3), (side * 0.32, spreader, mast_z), 0.005, (0.56, 0.60, 0.60), 4)
        m.tube((side * 0.32, spreader, mast_z), (0, top, mast_z), 0.005, (0.56, 0.60, 0.60), 4)
        m.box((side * w, g + 0.01, mast_z - 0.3), (0.03, 0.03, 0.05), metal)
    m.tube((0, hull.gunwale(1.0), model.bow), (0, top, mast_z), 0.005, metal, 4)
    m.tube((0, top, mast_z), (0, hull.gunwale(0.0) + 0.05, model.stern + 0.05), 0.004, metal, 4)
    angle = 0.0
    if state.sail_raised:
        wind, _ = wind_at(state.game_minutes + state.minute_acc)
        relative = math.atan2(math.sin(wind - state.yaw), math.cos(wind - state.yaw))
        angle = -math.copysign(min(1.08, 0.25 + abs(relative) * 0.50), relative)
    boom = model.length * 0.42
    tack = (0, deck + 0.40, mast_z)
    clew = (math.sin(angle) * boom, deck + 0.40, mast_z - math.cos(angle) * boom)
    m.tube(tack, clew, 0.026, metal, 6)
    head = (0, top - 0.2, mast_z)
    if state.sail_raised:
        m.quad([tack, clew, head], cloth)
        m.quad([head, clew, tack], cloth)
        for f in (0.3, 0.6):
            a = np.asarray(head) * (1 - f) + np.asarray(tack) * f
            b = np.asarray(head) * (1 - f) + np.asarray(clew) * f
            m.tube(a, b, 0.005, (0.76, 0.76, 0.70), 4)
        stem = (0, hull.gunwale(1.0) + 0.05, model.bow - 0.08)
        jib_head = (0, top - 0.6, mast_z + (model.bow - mast_z) * 0.12)
        jib_clew = (math.sin(angle) * 0.9, deck + 0.35, mast_z - 0.05)
        m.quad([stem, jib_clew, jib_head], cloth)
        m.quad([jib_head, jib_clew, stem], cloth)
        # The mainsheet from the boom's end down to the transom traveller.
        m.tube(clew, (0, hull.gunwale(0.0) + 0.04, model.stern + 0.25), 0.006, (0.66, 0.52, 0.34), 4)
    else:
        m.tube(tack, clew, 0.07, cloth, 8)
        for f in (0.2, 0.5, 0.8):
            p = np.asarray(tack) * (1 - f) + np.asarray(clew) * f
            m.tube(p + np.array((0, -0.08, 0)), p + np.array((0, 0.08, 0)), 0.012, (0.20, 0.36, 0.56), 4)


def _rudder(m, hull, state, colour, blade=0.42, height=None):
    """A transom-hung rudder: stock, pintles and a blade below the water, yawed with steer."""
    model = hull.model
    z = model.stern - 0.05
    top = hull.gunwale(0.0) + 0.05
    bottom = hull.water - (height or model.draft * 0.9 + 0.15)
    yaw = state.steer * boatmesh.OUTBOARD_YAW
    d = np.array((math.sin(yaw), 0.0, -math.cos(yaw)), np.float32)
    root = np.array((0.0, 0.0, z), np.float32)
    m.tube((0, top, z), (0, bottom, z), 0.02, STEEL, 4)
    for y in (hull.gunwale(0.0) - 0.08, hull.water + 0.05):
        m.box((0, y, z + 0.02), (0.06, 0.03, 0.06), STEEL)
    ya, yb = hull.water + 0.10, bottom
    pts = [root + np.array((0, ya, 0)), root + d * blade * 0.7 + np.array((0, ya, 0)),
           root + d * blade + np.array((0, yb + 0.06, 0)), root + np.array((0, yb, 0))]
    m.face(pts, colour, (math.cos(yaw), 0, math.sin(yaw)))
    m.face(pts[::-1], colour * 0.9, (-math.cos(yaw), 0, -math.sin(yaw)))


def _running_gear(m, hull, colour=(0.72, 0.58, 0.30)):
    """An inboard's shaft, strut, propeller and rudder under the stern."""
    model = hull.model
    y = hull.keel_y(0.1) + 0.10
    z = model.stern + 0.35
    m.tube((0, y + 0.10, z + 0.9), (0, y, z), 0.025, colour, 4)
    m.tube((0, y, z + 0.25), (0, hull.keel_y(0.15), z + 0.25), 0.015, colour, 4)
    for k in range(3):
        a = k * math.tau / 3 + 0.4
        m.face([(0, y, z - 0.02), (math.cos(a) * 0.04, y + math.sin(a) * 0.04, z - 0.02),
                (math.cos(a) * 0.14, y + math.sin(a) * 0.14, z - 0.04)], colour, (0, 0, -1))
    m.face([(0, y + 0.18, model.stern + 0.12), (0, y + 0.18, model.stern + 0.28), (0, y - 0.20, model.stern + 0.26),
            (0, y - 0.20, model.stern + 0.14)], colour, (1, 0, 0))


def _bow_light(m, hull, state, z=None):
    """The bow light on a short post; lit at night by the boat's light switch."""
    model = hull.model
    z = model.bow - 0.18 if z is None else z
    _w, g = hull.at(z)
    m.tube((0, g, z), (0, g + 0.14, z), 0.012, STEEL, 4)
    if state.light:
        m.box((0, g + 0.17, z), (0.10, 0.07, 0.08), (0.16, 0.19, 0.19))
    else:
        m.box((0, g + 0.17, z), (0.07, 0.05, 0.06), (0.86, 0.30, 0.24))


def _stern_light(m, hull, x=0.0):
    model = hull.model
    g = hull.gunwale(0.0)
    m.tube((x, g, model.stern + 0.08), (x, g + 0.55, model.stern + 0.08), 0.012, STEEL, 4)
    m.box((x, g + 0.58, model.stern + 0.08), (0.05, 0.06, 0.05), (0.94, 0.92, 0.82))


def _fenders(m, hull, count=3, colour=(0.90, 0.90, 0.86)):
    model = hull.model
    for side in (-1, 1):
        for z in np.linspace(model.stern + 0.8, model.bow - 1.0, count):
            w, g = hull.at(z)
            x = side * (w + 0.06)
            m.tube((side * w, g + 0.01, z), (x, g - 0.10, z), 0.005, ROPE, 4)
            m.tube((x, g - 0.10, z), (x, g - 0.42, z), 0.06, colour, 6, caps=True)


def _lamp(m, hull, state):
    if state.light:
        _w, g = hull.at(hull.model.bow - 0.2)
        m.box((0, g + 0.08, hull.model.bow - 0.25), (0.17, 0.13, 0.16), (0.16, 0.19, 0.19))


def rail_centre(model) -> tuple[float, float, float] | None:
    """The middle of a generated boat's trophy rail, eye-local (V1-37), or None without one."""
    if model.handcrafted or "trophy_rail" not in model.traits:
        return None
    hull = _Hull(model, SPECS[model.id])
    z0 = model.stern + 0.4
    w0, g0 = hull.at(z0)
    return -w0 * 0.8, g0 + 0.12, z0 + 0.5


def _trophy_rail(m, hull, state=None):
    z0, z1 = hull.model.stern + 0.4, hull.model.stern + 1.4
    w0, g0 = hull.at(z0)
    m.tube((-w0 * 0.8, g0 + 0.12, z0), (-w0 * 0.8, g0 + 0.12, z1), 0.018, (0.86, 0.76, 0.42), 4)
    for z in (z0, z1):
        w, g = hull.at(z)
        m.tube((-w0 * 0.8, g0 + 0.12, z), (-w * 0.93, g, z), 0.014, (0.86, 0.76, 0.42), 4)
    # The replicas hung on it (V1-37): shinies and legendaries, facing the cockpit.
    trophies = state.rail_trophies() if hasattr(state, "rail_trophies") else []
    if not trophies:
        return
    from .fishmesh import _species_rows
    from .replica import PLAQUE, RAIL_SLOTS, rail_faces
    known = [(kind, item) for kind, item in trophies if item in _species_rows()][:RAIL_SLOTS]
    for i, (kind, item) in enumerate(known):
        z = z0 + (i + 0.5) * (z1 - z0) / RAIL_SLOTS
        rail_faces(m, kind, item, (-w0 * 0.8 + 0.02, g0 + 0.12 - PLAQUE[1] / 2 - 0.02, z),
                   (0.0, 0.0, 1.0), (1.0, 0.0, 0.0))


# --- helm stations ---------------------------------------------------------------
# Where the Skipper works each generated boat (helm.Station), in the eye frame. Wheel boats stand
# the figure so its paws close on the wheel built there; tiller boats stand it ahead of the grip;
# rowed and paddled boats seat it on a thwart or seat.

# (pose, x, z) per boat; sitting stations add the seat height above the floor.
_STATIONS = {
    "log_raft": ("paddle", 0.46, 0.55),
    "birch_skiff": ("paddle", 0.26, 0.10),
    "reed_dugout": ("paddle", 0.15, 0.10),
    "dory": ("row", 0.0, -0.15),
    "flat_skiff": ("row", 0.0, -0.15),
    "river_runner": ("tiller", 0.24, 1.10),
    "duck_jon": ("tiller", 0.24, 1.10),
    "marsh_runner": ("helm", 0.36, 0.05),
    "deepv_skiff": ("helm", 0.0, 0.10),
    "coastal_craft": ("helm", 0.0, 0.05),
    "mahogany_runabout": ("helm", 0.28, 0.05),
    "fiberglass_cruiser": ("helm", 0.40, 0.20),
    "lake_taxi": ("helm", 0.42, 0.95),
    "small_sloop": ("tiller", 0.30, 0.20),
    "tug_skiff": ("helm", 0.0, 0.05),
    "party_barge": ("helm", 0.42, 0.70),
    "houseboat": ("helm", 0.45, 0.20),
    "steam_barge": ("helm", 0.32, 0.05),
    "nebula_cruiser": ("helm", 0.0, 0.0),
    "celestial_flagship": ("helm", 0.0, 0.0),
    "golden_ducky": ("helm", 0.0, 0.0),
}
TILLER_FACE_IN = -0.2
FOOT_LIFT = 0.02  # standing feet rest just above the deck  # the planted tiller figures face forward and a little inward, like the jon's


def _raft_top(model):
    return -model.eye_height + 0.02 + model.half_beam / 6.0 + 0.03


def _seat_top(model, hull):
    """The thwart or seat height a sitting station rests on."""
    if model.id == "log_raft":
        return _raft_top(model)
    if model.family == "pioneer":
        return hull.deck_y() + 0.10
    _w, g = hull.at(_STATIONS[model.id][2])
    return g - 0.06


def station(model) -> helm.Station:
    """The Skipper's helm station on a generated boat, eye frame (see helm.Station)."""
    pose, x, z = _STATIONS[model.id]
    hull = _Hull(model, SPECS[model.id])
    if pose in ("row", "paddle"):
        return helm.Station(pose, x, _seat_top(model, hull), z)
    if pose == "tiller":
        from .catmesh import POSE_JOINTS
        sx, _sy, sz = POSE_JOINTS["tiller"]["shoulder"]
        c, s = math.cos(TILLER_FACE_IN), math.sin(TILLER_FACE_IN)
        off_x, off_z = sx * c + sz * s, -sx * s + sz * c
        return helm.Station(pose, x - off_x, hull.deck_y() + FOOT_LIFT, z - off_z, TILLER_FACE_IN)
    return helm.Station(pose, x, hull.deck_y() + FOOT_LIFT, z)


def tiller_rig(model) -> boatmesh.TillerRig | None:
    """The tiller a generated boat's standing `tiller` station steers by, or None."""
    st = station(model)
    if st.pose != "tiller":
        return None
    return _tiller_rig(model, _Hull(model, SPECS[model.id]), st)


# --- the eight families ----------------------------------------------------------

def _pioneer(m, hull, state, c):
    model = hull.model
    st = station(model)
    wood = np.asarray(WOOD, np.float32)
    if model.id == "log_raft":
        logs = 6
        radius = model.half_beam / logs
        y = hull.water + 0.02
        for i in range(logs):
            x = -model.half_beam + radius * (2 * i + 1)
            m.tube((x, y, model.stern - 0.02 * (i % 3)), (x, y, model.bow - 0.04 * (i % 2)), radius * 0.98,
                   c.hull * (0.92 + 0.04 * (i % 2)), 6, caps=True)
        # Rope lashings round the logs, and a slatted deck on cross-battens.
        for z in (model.stern + 0.3, (model.stern + model.bow) * 0.5, model.bow - 0.3):
            m.box((0, y + radius * 0.9, z), (model.half_beam * 2.02, 0.03, 0.06), (0.60, 0.50, 0.34))
            for x in (-model.half_beam - 0.005, model.half_beam + 0.005):
                m.tube((x, y + radius, z), (x, y - radius * 0.8, z), 0.012, ROPE, 4)
        top = _raft_top(model)
        for k in range(5):
            x = -model.half_beam * 0.76 + k * model.half_beam * 0.38
            m.box((x, top - 0.012, (model.stern + model.bow) * 0.5 + 0.1), (model.half_beam * 0.33, 0.024,
                                                                           model.length * 0.80), c.deck, bottom=True)
        # The hammock hangs between two short posts aft, with a little crate beside the paddler.
        hz = model.stern + 0.35
        for x in (-model.half_beam * 0.7, model.half_beam * 0.7):
            m.tube((x, top, hz), (x, top + 0.8, hz), 0.03, c.hull, 4)
            m.tube((x, top + 0.8, hz), (x * 0.4, top + 0.75, hz), 0.006, ROPE, 4)
        sag = top + 0.45
        m.face([(-model.half_beam*0.5, top+0.74, hz-0.07), (model.half_beam*0.5, top+0.74, hz-0.07),
                (model.half_beam*0.2, sag, hz+0.07), (-model.half_beam*0.2, sag, hz+0.07)], (0.80, 0.70, 0.48), (0, 1, 0.2))
        m.face([(-model.half_beam*0.2, sag, hz+0.07), (model.half_beam*0.2, sag, hz+0.07),
                (model.half_beam*0.5, top+0.74, hz-0.07), (-model.half_beam*0.5, top+0.74, hz-0.07)], (0.72, 0.62, 0.42),
               (0, -1, -0.2))
        m.box((-0.35, top + 0.14, model.bow - 0.95), (0.30, 0.28, 0.30), (0.56, 0.42, 0.26))
        m.box((-0.35, top + 0.285, model.bow - 0.95), (0.32, 0.02, 0.32), (0.46, 0.34, 0.20))
        if m.figure:
            _held_paddle(m, st, hull.water, wood)
        elif m.lean:
            _stowed_paddle(m, hull, wood, z=0.0)
        return
    _shell(m, hull, c)
    seat = _seat_top(model, hull)
    if model.id == "birch_skiff":
        # Dark ribs across the pale bark, a cane seat on its frame, and a bow seat for Bot.
        rib = np.asarray((0.52, 0.38, 0.24), np.float32)
        for t in (0.2, 0.32, 0.44, 0.56, 0.68, 0.8):
            z = model.stern + t * model.length
            w, g = hull.at(z)
            fw = hull._floor_w(t)
            for side in (-1, 1):
                # A bent cedar rib inside, and a dark bark seam outside running down to the waterline.
                m.tube((side * w * 0.90, g - 0.01, z), (side * fw * 0.9, hull.deck_y() + 0.01, z), 0.012, rib, 3)
                ya, yb = g - 0.03, hull.water + 0.02
                xa, xb = hull.side_x(t, ya) * 1.01, hull.side_x(t, yb) * 1.01
                m.quad([(side*xa, ya, z-0.012), (side*xa, ya, z+0.012), (side*xb, yb, z+0.012), (side*xb, yb, z-0.012)],
                       (0.24, 0.19, 0.14), (side, 0, 0))
            m.box((0, hull.deck_y() + 0.012, z), (fw * 1.8, 0.024, 0.05), rib)
        _thwart(m, hull, st.z, seat, c.inner, depth=0.30, thick=0.03)
        _thwart(m, hull, model.bow - 0.75, hull.deck_y() + 0.14, c.inner, depth=0.22, thick=0.03)
    else:
        # A low carved seat, and reed bundles lashed at both ends.
        _thwart(m, hull, st.z, seat, c.inner * 0.9, depth=0.32, thick=0.05, post=False)
        for z in (model.bow - 0.5, model.bow - 0.75, model.stern + 0.5):
            m.tube((-0.18, hull.gunwale(0.9) + 0.06, z), (0.18, hull.gunwale(0.9) + 0.06, z), 0.05, (0.62, 0.58, 0.32), 6,
                   caps=True)
            m.tube((0, hull.gunwale(0.9) + 0.06, z - 0.06), (0, hull.gunwale(0.9) + 0.06, z + 0.06), 0.054,
                   ROPE, 4)
    _breasthook(m, hull, c.inner * 0.9, 0.35)
    if m.figure:
        _held_paddle(m, st, hull.water, wood)
    elif m.lean:
        _stowed_paddle(m, hull, wood)


def _rowed(m, hull, state, c):
    model = hull.model
    st = station(model)
    _shell(m, hull, c)
    wood = np.asarray((0.64, 0.46, 0.27), np.float32)
    floor = hull.deck_y()
    # Floorboards along the bottom, a rowing thwart at the station, a stern seat and a bow thwart.
    _floorboards(m, hull, c.deck * 0.9)
    _thwart(m, hull, st.z, st.floor, c.deck, depth=0.26)
    _thwart(m, hull, model.stern + 0.40, hull.gunwale(0.1) - 0.14, c.deck, depth=0.42, post=False)
    _thwart(m, hull, model.bow - 0.85, hull.gunwale(0.8) - 0.14, c.deck, depth=0.24)
    lock_z = st.z - 0.10
    if m.figure:
        _held_oars(m, hull, st, lock_z, wood)
    elif m.lean:
        _resting_oars(m, hull, lock_z, wood)
    else:
        _first_person_oars(m, hull, lock_z, wood)
    _breasthook(m, hull, c.deck, 0.40) if hull.pointed else _foredeck(m, hull, c.deck, 0.40)
    w, g = hull.at(model.bow - 0.2)
    m.box((0, g + 0.01, model.bow - 0.05), (0.04, 0.03, 0.05), STEEL)  # a bow eye for the painter
    m.tube((0, g + 0.01, model.bow - 0.05), (0.12, g + 0.02, model.bow - 0.40), 0.008, ROPE, 4)


def _jon(m, hull, state, c):
    model = hull.model
    st = station(model)
    _shell(m, hull, c)
    floor = hull.deck_y()
    # Aluminium bench seats, ribs across the floor, a front deck and a livewell.
    for z in (model.stern + 0.45, model.bow - 1.05):
        w, g = hull.at(z)
        _thwart(m, hull, z, min(g - 0.10, floor + 0.36), c.hull * 0.92, depth=0.30, thick=0.04, post=False)
        _block(m, hull, z - 0.16, z - 0.14, min(g - 0.10, floor + 0.36) - 0.04, c.hull * 0.85)
    for z in np.linspace(model.stern + 0.8, model.bow - 1.4, 4):
        t = (z - model.stern) / model.length
        m.box((0, floor + 0.01, z), (hull._floor_w(t) * 2, 0.02, 0.04), c.deck * 0.75)
    _foredeck(m, hull, c.hull * 1.05, 0.55)
    m.box((-0.36, floor + 0.17, model.bow - 1.45), (0.36, 0.34, 0.34), (0.74, 0.77, 0.75))
    m.box((-0.36, floor + 0.345, model.bow - 1.45), (0.38, 0.02, 0.36), (0.37, 0.43, 0.42))
    _outboard(m, hull, state, c.motor)
    m.extend(boatmesh.tiller_faces(state.steer, c.motor, _tiller_rig(model, hull, st)))
    _cleat(m, 0.0, hull.gunwale(1.0) + 0.006, model.bow - 0.25)
    if model.id == "duck_jon":
        # A folded grass blind frame along both gunwales, and a camouflage strip of reeds.
        z0, z1 = model.stern + 0.9, model.bow - 0.7
        for side in (-1, 1):
            for z in np.linspace(z0, z1, 4):
                w, g = hull.at(z)
                m.tube((side * w, g, z), (side * w * 1.05, g + 0.42, z), 0.012, (0.40, 0.36, 0.22), 4)
            w0, g0 = hull.at(z0)
            w1, g1 = hull.at(z1)
            m.face([(side*w0*1.05, g0+0.42, z0), (side*w1*1.05, g1+0.42, z1), (side*w1, g1+0.05, z1),
                    (side*w0, g0+0.05, z0)], (0.58, 0.52, 0.30), (side, 0.3, 0))
            m.face([(side*w0*1.04, g0+0.42, z0), (side*w1*1.04, g1+0.42, z1), (side*w1*0.99, g1+0.05, z1),
                    (side*w0*0.99, g0+0.05, z0)], (0.50, 0.46, 0.26), (-side, 0.3, 0))
            for z in np.linspace(z0 + 0.15, z1 - 0.15, 7):
                w, g = hull.at(z)
                m.tube((side * w * 1.06, g + 0.30, z), (side * w * 1.10, g + 0.62, z + 0.05), 0.012,
                       (0.66, 0.60, 0.34), 3)
    else:
        # A rod rack along the starboard liner, and a light bar.
        w, g = hull.at(0.3)
        m.tube((-w * 0.86, g - 0.10, -0.2), (-w * 0.86, g - 0.10, 1.4), 0.012, STEEL, 4)


def _utility(m, hull, state, c):
    model = hull.model
    st = station(model)
    _shell(m, hull, c, boot=c.hull * 0.55 if model.id != "marsh_runner" else None)
    floor = hull.deck_y()
    side_console = st.x != 0.0
    _console(m, hull, st, state, c.hull * 0.95, width=0.42 if side_console else 0.50)
    # A bench (with a cooler under it) behind the helm, a raised casting deck forward, and a splashwell.
    _seat_box(m, hull, st.z - 0.55, floor + 0.36, c.inner, depth=0.34, width=0.70, x=st.x * 0.6)
    _outboard_well(m, hull, c.inner * 0.95)
    deck_z = model.bow - 1.1
    _w, g = hull.at(deck_z)
    deck_top = min(g - 0.12, floor + 0.30)
    _block(m, hull, deck_z, min(model.bow - 0.25, hull.stem_z(deck_top) - 0.05), deck_top, c.inner * 0.95,
           top_colour=c.deck * 0.94)
    # A hatch in the casting deck.
    m.box((0, deck_top + 0.006, deck_z + 0.35), (0.40, 0.012, 0.36), c.deck * 0.8)
    _outboard(m, hull, state, c.motor)
    for side in (-1, 1):
        _cleat(m, side * hull.width(0.06) * 0.80, hull.gunwale(0.06) + 0.012, model.stern + 0.25)
    _cleat(m, 0.0, hull.gunwale(1.0) + 0.012, model.bow - 0.35)
    _bow_light(m, hull, state)
    if model.id == "marsh_runner":
        # A push pole on the port gunwale and a shallow-water anchor stake.
        za, zb = model.stern + 0.3, model.bow - 1.3
        (wa, ga), (wb, gb) = hull.at(za), hull.at(zb)
        x = -min(wa, wb) * 0.84
        m.tube((x, max(ga, gb) + 0.03, za), (x, max(ga, gb) + 0.03, zb), 0.016, (0.86, 0.84, 0.76), 4)
        for z in (za + 0.3, zb - 0.3):
            _w, g = hull.at(z)
            m.box((x, (g + max(ga, gb) + 0.03) * 0.5, z), (0.03, max(ga, gb) + 0.05 - g, 0.03), STEEL)
    if model.id == "coastal_craft":
        _canopy(m, hull, -0.45, 0.95, (0.20, 0.30, 0.38), 1.55, half=0.55)
        _stern_light(m, hull, 0.0)
    elif model.id == "deepv_skiff":
        _stern_light(m, hull, -0.4)
    if "trophy_rail" in model.traits:
        _trophy_rail(m, hull, state)


def _runabout(m, hull, state, c):
    model = hull.model
    st = station(model)
    floor = hull.deck_y()
    if model.id == "mahogany_runabout":
        _shell(m, hull, c, boot=(0.90, 0.88, 0.80))
        aft, _top = _dash(m, hull, st, state, c.hull * 0.85, 0.62, height=0.28)
        # Varnished foredeck planks with pale caulking seams, a covered aft deck and bright fittings.
        z0 = 0.62
        w, g = hull.at(z0)
        gb = hull.gunwale(1.0)
        m.face([(-w * 0.99, g + 0.016, z0), (w * 0.99, g + 0.016, z0), (0.02, gb + 0.016, model.bow),
                (-0.02, gb + 0.016, model.bow)], c.hull * 1.15, (0, 1, 0))
        for x in (-0.25, 0.0, 0.25):
            m.tube((x, g + 0.02, z0 + 0.05), (x * 0.05, gb + 0.02, model.bow - 0.1), 0.004, (0.86, 0.80, 0.62), 4)
        _seat_box(m, hull, -0.55, floor + 0.34, (0.82, 0.78, 0.66), depth=0.46)
        _seat_back(m, hull, -0.76, floor + 0.34, (0.82, 0.78, 0.66))
        za, zb = model.stern + 0.05, -1.00
        wa, ga = hull.at(za)
        wb, gb2 = hull.at(zb)
        m.face([(-wa, ga + 0.016, za), (wa, ga + 0.016, za), (wb, gb2 + 0.016, zb), (-wb, gb2 + 0.016, zb)],
               c.hull * 1.15, (0, 1, 0))
        m.face([(-wb, gb2 + 0.016, zb), (wb, gb2 + 0.016, zb), (wb, floor, zb), (-wb, floor, zb)], c.hull * 0.95,
               (0, 0, 1))
        m.tube((0, ga + 0.02, za + 0.05), (0, ga + 0.55, za - 0.05), 0.01, (0.86, 0.76, 0.42), 4)
        m.face([(0, ga + 0.55, za - 0.05), (0, ga + 0.40, za - 0.05), (0, ga + 0.42, za - 0.30), (0, ga + 0.55, za - 0.30)],
               (0.80, 0.22, 0.20), (1, 0, 0))
        _running_gear(m, hull)
        _cleat(m, 0.0, gb + 0.016, model.bow - 0.3)
        _bow_light(m, hull, state, model.bow - 0.45)
        if "trophy_rail" in model.traits:
            _trophy_rail(m, hull, state)
    elif model.id == "golden_ducky":
        _golden_ducky(m, hull, st, state, c)
    elif model.id == "fiberglass_cruiser":
        _shell(m, hull, c, boot=(0.20, 0.34, 0.52))
        _cabin(m, hull, 1.15, model.bow - 0.7, c.hull, (0.86, 0.86, 0.82), 0.62, 0.80, door=False)
        aft, _top = _dash(m, hull, st, state, c.hull * 0.9, 1.05, height=0.40)
        _seat_box(m, hull, model.stern + 0.6, floor + 0.36, c.inner, depth=0.50)
        # A small galley block opposite the helm, and a swim platform on the transom.
        _block(m, hull, -0.48, 0.08, floor + 0.84, (0.80, 0.76, 0.66), -0.66, -0.24, top_colour=(0.36, 0.30, 0.26))
        m.box((0, hull.water + 0.16, model.stern - 0.18), (hull.width(0.0) * 1.7, 0.05, 0.36), c.deck, bottom=True)
        m.tube((hull.width(0.0) * 0.6, hull.water + 0.19, model.stern - 0.30),
               (hull.width(0.0) * 0.6, hull.gunwale(0.0), model.stern - 0.02), 0.012, STEEL, 4)
        _running_gear(m, hull)
        _fenders(m, hull, 2)
        _stern_light(m, hull, -0.5)
    else:
        _shell(m, hull, c, boot=(0.20, 0.20, 0.22))
        for z in (-1.75, -1.0, -0.25):
            _seat_box(m, hull, z, floor + 0.36, c.inner, depth=0.38)
            _seat_back(m, hull, z - 0.17, floor + 0.36, c.inner * 0.9)
        _seat_box(m, hull, 1.35, floor + 0.36, c.inner, depth=0.38, width=0.62, x=-0.36)
        _console(m, hull, st, state, c.hull * 0.9, width=0.44, screen=0.22)
        _canopy(m, hull, -2.05, 1.85, (0.94, 0.94, 0.90), 1.55)
        _running_gear(m, hull)
        _fenders(m, hull, 3)
        _bow_light(m, hull, state)
        # The taxi's roof sign.
        m.box((0, hull.deck_y() + 1.66, -0.2), (0.62, 0.20, 0.06), (0.96, 0.82, 0.22))
        m.box((0, hull.deck_y() + 1.66, -0.2), (0.50, 0.12, 0.065), (0.20, 0.20, 0.22))
    _lamp(m, hull, state)


def _handlebars(m, st, state, colour, grip=(0.12, 0.11, 0.10)):
    """Jet-ski handlebars at the helm paws: a curved grip round each paw on the wheel's circle,
    and a bar from each grip to the hub, turned with the arms (HANDLEBAR_TURN) by the steer.

    Returns:
        The hub and the unit axis toward the bow, like `_wheel`.
    """
    hub, axis, radius = helm.wheel(st)
    # u, v and the axis are right-handed (v = axis x u), so a turn by +angle in (u, v) is the
    # rig's own right-handed turn of the arms about the axis.
    u = np.cross(axis, (0.0, 1.0, 0.0))
    u = u / np.linalg.norm(u)
    v = np.cross(axis, u)
    turn = HANDLEBAR_TURN * min(max(float(state.steer), -1.0), 1.0)
    for paw in helm.paws(st):
        offset = paw - hub
        angle = math.atan2(float(offset @ v), float(offset @ u)) + turn
        arc = [hub + (u * math.cos(angle + k * 0.12) + v * math.sin(angle + k * 0.12)) * radius
               for k in range(-4, 5)]
        for a, b in zip(arc, arc[1:]):
            m.tube(a, b, 0.016, grip, 4)
        m.tube(hub, arc[4], 0.011, colour, 4)
    m.tube(hub - axis * 0.02, hub + axis * 0.05, 0.022, colour, 6)
    return hub, axis


def _ellipsoid_point(centre, radii, direction):
    """Where `direction` from `centre` meets the ellipsoid's surface, and the surface's unit normal there."""
    d = np.asarray(direction, np.float32)
    r = np.asarray(radii, np.float32)
    p = d / float(np.sqrt(np.sum((d / r) ** 2)))
    n = p / (r * r)
    return np.asarray(centre, np.float32) + p, n / np.linalg.norm(n)


def _golden_ducky(m, hull, st, state, c):
    """The Golden Rubber Ducky Jet-ski: a V-hull jet-ski dressed as a rubber duck, ridden standing.

    The hull is the duck's body; its head and beak rise from the foredeck ahead of the
    handlebars, wings lie along the gunwales and a tail turns up at the stern. Every gold part
    follows the hull paint. No outboard: a jet nozzle sits low on the transom.
    """
    model = hull.model
    deck = hull.deck_y()
    _shell(m, hull, c, boot=(0.96, 0.50, 0.10))
    gold, light = c.hull, np.asarray(c.inner, np.float32)
    beak = np.asarray(BEAK, np.float32)
    # The rider's grip mat runs the deck from the tail to the steering pod.
    _floorboards(m, hull, c.deck, 0.10, 0.48, count=2)
    # Steering pod and column up to the handlebars.
    hub, axis = _handlebars(m, st, state, DARK)
    base = np.array((0.0, deck + 0.12, float(hub[2]) + 0.30), np.float32)
    m.tube(hub + axis * 0.02, base, 0.03, DARK, 6)
    m.ball(base, (0.17, 0.12, 0.18), light)
    # The duck: a neck rising from the foredeck, the head, a two-part beak and two eyes.
    lift, head_z, radii = DUCK_HEAD
    m.ball((0.0, deck + 0.20, head_z - 0.07), (0.26, 0.24, 0.34), gold, 6, 10)
    head = np.array((0.0, deck + lift, head_z), np.float32)
    m.ball(head, radii, gold, 6, 10)
    m.ball(head + np.array((0.0, -0.03, radii[2] * 0.85), np.float32), (0.15, 0.055, 0.14), beak)
    m.ball(head + np.array((0.0, -0.085, radii[2] * 0.75), np.float32), (0.12, 0.035, 0.11), beak * 0.86)
    for side in (-1, 1):
        point, normal = _ellipsoid_point(head, radii, (side * 0.75, 0.35, 0.55))
        across = np.cross(normal, (0.0, 1.0, 0.0))
        across = across / np.linalg.norm(across)
        up = np.cross(across, normal)
        m.disc(point + normal * 0.004, across, up, 0.060, (0.97, 0.96, 0.92), normal)
        m.disc(point + normal * 0.008 + up * 0.008, across, up, 0.034, (0.06, 0.06, 0.07), normal)
        m.disc(point + normal * 0.011 + up * 0.020 + across * 0.010, across, up, 0.011, (1.0, 1.0, 1.0), normal, 6)
    # Wings along the gunwales and an upturned tail.
    w, g = hull.at(-0.05)
    for side in (-1, 1):
        m.ball((side * (w - 0.02), g + 0.03, -0.05), (0.06, 0.09, 0.40), gold * 0.94)
    tail = np.array((0.0, deck + 0.16, model.stern + 0.20), np.float32)
    m.ball(tail, (0.22, 0.10, 0.20), gold)
    # The tail's point: a four-sided spike leaning up and aft from the rump.
    tip = np.array((0.0, deck + 0.46, model.stern - 0.04), np.float32)
    corners = [tail + np.array(offset, np.float32) for offset in
               ((-0.12, 0.04, -0.06), (0.12, 0.04, -0.06), (0.10, 0.06, 0.10), (-0.10, 0.06, 0.10))]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        m.face([a, b, tip], gold * 1.04, (a + b) * 0.5 + tip - 2 * tail)
    # The jet nozzle, low on the transom, and a cleat at the bow for the line.
    m.tube((0.0, hull.water + 0.06, model.stern + 0.02), (0.0, hull.water + 0.04, model.stern - 0.12), 0.06, STEEL, 8)
    m.disc((0.0, hull.water + 0.04, model.stern - 0.121), (1, 0, 0), (0, 1, 0), 0.045, DARK, (0, 0, -1))
    _cleat(m, 0.0, hull.gunwale(1.0) + 0.016, model.bow - 0.25)


def _sail_trawler(m, hull, state, c):
    model = hull.model
    st = station(model)
    floor = hull.deck_y()
    if model.id == "small_sloop":
        _shell(m, hull, c, boot=(0.24, 0.30, 0.46))
        # Side benches along the cockpit, a cabin top forward, the rudder and its tiller.
        for side in (-1, 1):
            z0, z1 = model.stern + 0.35, 0.55
            top = floor + 0.34
            x = hull.inner_x((z0 + z1) * 0.5, top)
            m.box((side * (x - 0.13), (floor + top) * 0.5, (z0 + z1) * 0.5), (0.26, top - floor, z1 - z0), c.deck)
        _cabin(m, hull, 0.70, model.bow - 0.55, c.hull, (0.86, 0.84, 0.78), 0.40, 0.72, door=False)
        _rudder(m, hull, state, c.deck)
        m.extend(boatmesh.tiller_faces(state.steer, c.deck, _tiller_rig(model, hull, st)))
        _sail(m, hull, state, model.stern + model.length * 0.66)
        _bow_light(m, hull, state, model.bow - 0.25)
        for side in (-1, 1):
            _cleat(m, side * hull.width(0.08) * 0.8, hull.gunwale(0.08) + 0.012, model.stern + 0.35)
        if "trophy_rail" in model.traits:
            _trophy_rail(m, hull, state)
    else:
        # A stern wheelhouse behind the open helm, a stack, and fender bumpers along the sheer.
        _shell(m, hull, c, boot=(0.62, 0.20, 0.16))
        _cabin(m, hull, model.stern + 0.45, -0.32, (0.86, 0.80, 0.64), (0.32, 0.20, 0.14), 1.55, 0.86)
        m.tube((0, floor + 1.55, -1.05), (0, floor + 2.25, -1.05), 0.13, (0.16, 0.14, 0.12), 8)
        m.ring((0, floor + 2.0, -1.05), 0.135, 0.02, (0.70, 0.20, 0.14), 8, axis="y")
        _pedestal(m, hull, st, state, (0.46, 0.32, 0.20))
        for side in (-1, 1):
            for z in np.linspace(model.stern + 0.5, model.bow - 0.6, 5):
                w, g = hull.at(z)
                m.tube((side * w * 1.03, g - 0.08, z - 0.14), (side * w * 1.03, g - 0.08, z + 0.14), 0.07,
                       (0.12, 0.12, 0.12), 6, caps=True)
        # A towing bitt and coiled line on the foredeck, and a hatch.
        m.box((0, floor + 0.04, 0.95), (model.half_beam * 1.2, 0.08, 0.9), (0.40, 0.30, 0.20))
        _foredeck(m, hull, c.deck * 0.92, 1.1)
        bw, bg = hull.at(model.bow - 0.55)
        m.tube((0, bg, model.bow - 0.55), (0, bg + 0.22, model.bow - 0.55), 0.05, (0.20, 0.20, 0.20), 6, caps=True)
        m.tube((-0.12, bg + 0.17, model.bow - 0.55), (0.12, bg + 0.17, model.bow - 0.55), 0.025, (0.20, 0.20, 0.20), 4)
        m.ring((0.25, bg + 0.03, model.bow - 0.80), 0.10, 0.02, ROPE, 8, axis="y")
        _running_gear(m, hull)
    _lamp(m, hull, state)


def _pontoon(m, hull, state, c):
    model = hull.model
    st = station(model)
    beam = model.half_beam
    party = model.id == "party_barge"
    tubes = (-beam * 0.72, 0.0, beam * 0.72) if party else (-beam * 0.70, beam * 0.70)
    c.tube = np.asarray(STEEL, np.float32) if party else c.hull
    _platform(m, hull, c, tubes, 0.27 if party else 0.30)
    floor = hull.deck_y()
    if party:
        _fence(m, hull, c, gate_x=0.40)
        _canopy(m, hull, -1.6, 1.6, (0.18, 0.28, 0.40), 1.70, half=beam - 0.10)
        cushion = (0.86, 0.84, 0.76)
        for z in (-1.15, 2.25):
            for side in (-1, 1):
                m.box((side * (beam - 0.38), floor + 0.20, z), (0.62, 0.40, 1.30), (0.30, 0.36, 0.42))
                m.box((side * (beam - 0.38), floor + 0.44, z), (0.60, 0.08, 1.28), cushion)
                m.box((side * (beam - 0.12), floor + 0.62, z), (0.10, 0.40, 1.28), cushion)
        m.box((-(beam - 0.45), floor + 0.45, model.stern + 0.8), (0.5, 0.9, 0.5), (0.74, 0.70, 0.62))  # galley
        m.box((-(beam - 0.45), floor + 0.91, model.stern + 0.8), (0.52, 0.03, 0.52), (0.30, 0.26, 0.22))
        _console(m, hull, st, state, c.hull, width=0.44, screen=0.22)
        _outboard(m, hull, state, c.motor)
    else:
        # The living cabin sits behind the forward helm deck, with a roof rail and a stern porch.
        _fence(m, hull, c, gate_x=0.45, z1=model.bow - 0.06, z0=-0.40)
        half = _cabin(m, hull, model.stern + 0.65, -0.55, (0.86, 0.80, 0.66), (0.42, 0.26, 0.18), 1.90, 0.86)
        roof = floor + 1.98
        for side in (-1, 1):
            m.tube((side * half, roof + 0.30, model.stern + 0.75), (side * half, roof + 0.30, -0.65), 0.02, STEEL, 4)
            for z in np.linspace(model.stern + 0.75, -0.65, 5):
                m.tube((side * half, roof, z), (side * half, roof + 0.30, z), 0.015, STEEL, 4)
        m.tube((0, roof, -1.6), (0, roof + 0.45, -1.6), 0.06, (0.24, 0.22, 0.20), 6, caps=True)
        # A sun deck on the roof: two loungers, a little table under a parasol, and a skylight.
        for x in (-0.55, 0.55):
            m.box((x, roof + 0.10, -2.7), (0.50, 0.12, 1.05), (0.92, 0.90, 0.84))
            m.face([(x - 0.25, roof + 0.16, -3.2), (x + 0.25, roof + 0.16, -3.2), (x + 0.25, roof + 0.48, -3.36),
                    (x - 0.25, roof + 0.48, -3.36)], (0.86, 0.84, 0.78), (0, 0.4, 1))
        m.tube((0, roof, -2.7), (0, roof + 1.15, -2.7), 0.015, STEEL, 4)
        m.face([(-0.6, roof + 1.10, -3.3), (0.6, roof + 1.10, -3.3), (0, roof + 1.32, -2.7)], (0.86, 0.34, 0.26), (0, 1, 0))
        m.face([(0.6, roof + 1.10, -3.3), (0.6, roof + 1.10, -2.1), (0, roof + 1.32, -2.7)], (0.92, 0.88, 0.80), (0, 1, 0))
        m.face([(0.6, roof + 1.10, -2.1), (-0.6, roof + 1.10, -2.1), (0, roof + 1.32, -2.7)], (0.86, 0.34, 0.26), (0, 1, 0))
        m.face([(-0.6, roof + 1.10, -2.1), (-0.6, roof + 1.10, -3.3), (0, roof + 1.32, -2.7)], (0.92, 0.88, 0.80), (0, 1, 0))
        m.box((0.0, roof + 0.03, -1.0), (0.8, 0.06, 0.6), (0.40, 0.56, 0.64))
        for side in (-1, 1):
            m.box((side * 0.55, floor + 0.20, model.stern + 0.30), (0.40, 0.40, 0.40), (0.50, 0.40, 0.30))
        for side in (-1, 1):
            m.box((side * (beam - 0.45), floor + 0.30, 1.6), (0.60, 0.60, 0.60), (0.40, 0.56, 0.40))
            m.box((side * (beam - 0.45), floor + 0.75, 1.6), (0.30, 0.30, 0.30), (0.36, 0.60, 0.34))
        _console(m, hull, st, state, (0.74, 0.66, 0.52), width=0.44, screen=0.24)
        _running_gear(m, hull)
    if "trophy_rail" in model.traits:
        _trophy_rail(m, hull, state)
    _lamp(m, hull, state)


def _cosmic(m, hull, state, c):
    model = hull.model
    st = station(model)
    if model.id == "steam_barge":
        beam = model.half_beam
        c.tube = c.hull
        _platform(m, hull, c, (-beam * 0.7, beam * 0.7), 0.28)
        _fence(m, hull, c, gate_x=0.45, height=0.55)
        floor = hull.deck_y()
        for x in (-0.45, 0.45):
            m.tube((x, floor, model.stern + 1.0), (x, floor + 1.9, model.stern + 1.0), 0.16, (0.20, 0.16, 0.26), 8)
            m.ring((x, floor + 1.95, model.stern + 1.0), 0.17, 0.03, (0.96, 0.86, 0.56), 8, axis="y")
            m.box((x, floor + 2.05, model.stern + 1.0), (0.14, 0.10, 0.14), (0.98, 0.94, 0.72), STAR)
        m.box((0, floor + 0.35, model.stern + 1.0), (1.30, 0.70, 0.60), (0.36, 0.28, 0.48))
        _cabin(m, hull, 0.9, 2.3, (0.42, 0.34, 0.58), (0.86, 0.74, 0.40), 0.60, 0.55)
        _console(m, hull, st, state, (0.42, 0.34, 0.58), width=0.42, screen=0.0)
        # A stern paddlewheel in a starry housing.
        z = model.stern - 0.12
        r = 0.40
        y = hull.water + 0.22
        for x in (-0.62, 0.62):
            m.disc((x, y, z), (0, 0, 1), (0, 1, 0), r + 0.02, (0.30, 0.24, 0.40), (math.copysign(1, x), 0, 0), 8)
        m.tube((-0.66, y, z), (0.66, y, z), 0.04, (0.86, 0.74, 0.40), 6)
        for k in range(8):
            a = k * math.tau / 8 + state.anim * 0.0
            d = np.array((0, math.sin(a), math.cos(a)), np.float32)
            p = np.array((0, y, z), np.float32) + d * r
            m.box(tuple(p), (1.2, 0.04 + 0.12 * abs(d[2]), 0.04 + 0.12 * abs(d[1])), (0.86, 0.74, 0.40))
        for x in (-0.66, 0.66):
            m.tube((x, floor - 0.05, model.stern), (x, y, z), 0.03, (0.30, 0.24, 0.40), 4)
        _stars(m, hull, 10, seed=len(model.id))
    else:
        _shell(m, hull, c, boot=np.asarray(hull.spec.rail, np.float32))
        floor = hull.deck_y()
        # Swept fins aft, each a closed wedge, and a glass windshield ahead of the helm dash.
        for side in (-1, 1):
            z0 = model.stern + 0.15
            w, g = hull.at(z0 + 0.4)
            tip = (side * (w + 0.32), g + 0.32, z0 - 0.15)
            root_a, root_b = (side * w, g - 0.05, z0), (side * w, g - 0.05, z0 + 0.95)
            top_r = (side * w, g + 0.05, z0 + 0.2)
            m.face([root_a, tip, root_b], c.hull * 1.2, (side, 0.4, 0))
            m.face([root_a, root_b, tip], c.hull * 1.05, (side, -0.6, 0))
            m.face([top_r, tip, root_b], c.hull * 1.3, (side, 1, 0))
            m.box((side * (w + 0.30), g + 0.32, z0 - 0.15), (0.06, 0.06, 0.06), (0.86, 0.94, 1.0), STAR)
        aft, top = _dash(m, hull, st, state, c.inner * 1.2, 0.62, glass=(0.58, 0.72, 0.86), height=0.32)
        _seat_box(m, hull, -0.55, floor + 0.34, c.inner * 1.4, depth=0.46)
        _seat_back(m, hull, -0.76, floor + 0.34, c.inner * 1.4)
        # A starlight drive: a glowing ring astern, just above the water.
        z = model.stern - 0.06
        m.ring((0, hull.water + 0.22, z), 0.18, 0.03, (0.70, 0.90, 1.0), 10, axis="z")
        m.disc((0, hull.water + 0.22, z - 0.01), (1, 0, 0), (0, 1, 0), 0.15, (0.80, 0.94, 1.0), (0, 0, -1), 8, STAR)
        if model.id == "celestial_flagship":
            _cabin(m, hull, 1.4, 3.0, (0.50, 0.40, 0.66), (0.90, 0.80, 0.50), 0.90, 0.60, door=False)
            mast_z = 2.6
            top = floor + 4.6
            m.tube((0, floor + 1.0, mast_z), (0, top, mast_z), 0.05, (0.86, 0.80, 0.50), 6)
            m.box((0, top + 0.18, mast_z), (0.20, 0.36, 0.20), (0.86, 0.92, 1.0), STAR)
            m.tube((-0.4, floor + 2.6, mast_z), (0.4, floor + 2.6, mast_z), 0.02, (0.86, 0.80, 0.50), 4)
            _canopy(m, hull, -2.6, -0.8, (0.30, 0.22, 0.46), 1.70)
            for side in (-1, 1):
                _seat_box(m, hull, -1.8, floor + 0.34, c.inner * 1.4, depth=1.2, width=0.55, x=side * 0.85)
            _fenders(m, hull, 3, (0.86, 0.80, 0.50))
        else:
            _foredeck(m, hull, c.hull * 1.1, 1.6) if not hull.pointed else _breasthook(m, hull, c.hull * 1.1, 1.4)
        if "trophy_rail" in model.traits:
            _trophy_rail(m, hull, state)
        _stars(m, hull, 26 if model.id == "celestial_flagship" else 18, seed=len(model.id))
    _bow_light(m, hull, state, model.bow - 0.3)
    _lamp(m, hull, state)


FAMILIES = {
    "pioneer": _pioneer, "rowed": _rowed, "jon": _jon, "utility": _utility,
    "runabout": _runabout, "sail_trawler": _sail_trawler, "pontoon": _pontoon, "cosmic": _cosmic,
}


def _colours(model, look):
    spec = SPECS[model.id]
    hull = (np.asarray(spec.hull, np.float32) if look.get("hull", "aluminum") == "aluminum"
            else np.asarray(paint_rgb("hull", look["hull"]), np.float32))
    deck = (np.asarray(spec.deck_color, np.float32) if look.get("deck", "aluminum") == "aluminum"
            else np.asarray(paint_rgb("deck", look["deck"]), np.float32))
    motor = np.asarray(paint_rgb("motor", look.get("motor", "black")), np.float32)
    return SimpleNamespace(hull=hull, deck=deck, motor=motor, inner=np.asarray(spec.inner, np.float32), tube=hull)


def family_faces(state, figure: bool = False, lean: bool = False) -> list[Face]:
    """The mesh of a generated boat, from its family and paint.

    Args:
        state: The boat's state (boat, look_paint, steer, sail_raised, light, clock).
        figure: True when the Skipper's figure stands aboard (a view off the eye): the oars and
            paddle it holds are built in its paws. Otherwise they lie stowed.
        lean: Fewer sides on round parts, for NPC boats (`npc_faces`).
    """
    model = state.boat
    m = _Mesh(figure, lean)
    FAMILIES[model.family](m, _Hull(model, SPECS[model.id]), state, _colours(model, state.look_paint))
    return m.faces


def perch(model) -> tuple[float, float, float]:
    """Where Bot's feet rest on a generated boat: on the bow's deck or seat, on the centreline."""
    hull = _Hull(model, SPECS[model.id])
    z = model.bow - max(0.6, model.length * 0.16)
    if model.id == "log_raft":
        return 0.0, _raft_top(model) + 0.01, z
    if model.family in ("pontoon",) or model.id == "steam_barge":
        return 0.0, hull.deck_y() + 0.02, z
    if model.id == "birch_skiff":
        return 0.0, hull.deck_y() + 0.15, model.bow - 0.75
    if model.id in ("mahogany_runabout", "small_sloop"):
        w, g = hull.at(z)
        return 0.0, g + 0.04, z
    if model.id == "golden_ducky":
        # On the foredeck just ahead of the duck's beak.
        z = model.bow - 0.58
        _w, g = hull.at(z)
        return 0.0, g + 0.02, z
    _w, g = hull.at(z)
    return 0.0, max(hull.deck_y(), g - 0.12) + 0.02, z


def _rest_spot(model, hull, st):
    """A seat for a cat that is not at the helm: a bench, a hatch or a crate top, eye frame."""
    floor = hull.deck_y()
    family, boat_id = model.family, model.id
    if family == "jon":
        z = model.bow - 1.05
        _w, g = hull.at(z)
        return 0.0, min(g - 0.10, floor + 0.36), z
    if family == "utility":
        return st.x * 0.6, floor + 0.36, st.z - 0.55
    if boat_id in ("mahogany_runabout", "nebula_cruiser", "celestial_flagship"):
        return 0.0, floor + 0.34, -0.55
    if boat_id == "fiberglass_cruiser":
        return 0.0, floor + 0.36, model.stern + 0.6
    if boat_id == "lake_taxi":
        return 0.0, floor + 0.36, -1.0
    if boat_id == "golden_ducky":
        return 0.0, floor + 0.02, -0.55  # astride the deck, clear of the tail
    if boat_id == "small_sloop":
        z = (model.stern + 0.35 + 0.55) * 0.5
        return -(hull.inner_x(z, floor + 0.34) - 0.13), floor + 0.34, z
    if boat_id == "tug_skiff":
        return 0.0, floor + 0.08, 0.9
    if boat_id == "party_barge":
        return -(model.half_beam - 0.38), floor + 0.48, -1.15
    if boat_id == "houseboat":
        return -0.55, floor + 0.40, model.stern + 0.30
    return 0.0, floor + 0.02, -0.9


def seat(model, pose: str = "sit_fish") -> tuple[float, float, float]:
    """Where an NPC cat in `pose` rests on a generated boat, in its eye frame.

    A cat at the helm stands at the boat's wheel or tiller station (or on the floor behind the oars or
    paddle); other cats sit where the Skipper would row or paddle, or on a bench, hatch or crate.
    """
    st = station(model)
    hull = _Hull(model, SPECS[model.id])
    if pose == "helm":
        if st.pose in ("helm", "tiller"):
            return st.x, st.floor, st.z
        if model.id == "log_raft":
            return 0.0, _raft_top(model), st.z - 0.7
        return 0.0, hull.deck_y() + FOOT_LIFT, st.z - 0.55
    if st.pose in ("row", "paddle"):
        return st.x * 0.5, st.floor, st.z
    return _rest_spot(model, hull, st)


def npc_faces(boat_id: str, x: float, z: float, yaw: float, look_paint=None) -> list[Face]:
    """A generated boat moved into the world at (x, z), bow along yaw, for NPC boats."""
    model = BOATS[boat_id]
    if model.handcrafted:
        raise ValueError(f"{boat_id} has a hand-built cockpit mesh; NPC boats use the generated families")
    pose = SimpleNamespace(boat=model, boat_id=boat_id, look_paint=dict(look_paint or {}),
                           steer=0.0, sail_raised=False, light=False, game_minutes=0.0,
                           minute_acc=0.0, yaw=yaw, anim=0.0)
    faces = family_faces(pose, lean=True)
    c, s = math.cos(yaw), math.sin(yaw)
    right, forward = np.array([c, 0, -s], np.float32), np.array([s, 0, c], np.float32)
    origin = np.array([x, model.eye_height, z], np.float32)
    basis = np.stack([right, np.array([0, 1, 0], np.float32), forward])
    return [Face((face.pts @ basis + origin).astype(np.float32), (face.normal @ basis).astype(np.float32),
                 face.color, "world", face.emissive) for face in faces]
