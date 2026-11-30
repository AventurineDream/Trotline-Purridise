"""Bounded procedural lake fields built from authored environment parameters."""

from __future__ import annotations

import math
import numpy as np


class LakeFields:
    """Closed-form fields of one generated lake: signed shore distance, depth, ground height.

    Built from a lake's authored ``environment`` (``content_v2/lakes.json``). ``World`` bakes it
    once into grids at load and keeps it as ``world.fields`` for exact lookups (slip radius,
    zone table, ground height). Only generated lakes have one: Cedar (baked from a survey by
    ``scripts/build_cedar.py``) and placeholder lakes do not.

    Coordinates are world metres on the water plane (+X east, +Z north), with the lake centred
    on the origin. ``shore``, ``depth`` and ``ground`` take ``x`` and ``z`` as scalars or
    arrays, broadcast them together as float32, and return a float32 array of the broadcast
    shape; ``radius`` takes a bearing instead. Nothing is random and nothing is cached: the
    same parameters always give the same values, so the baked grids and per-point lookups
    agree.

    Invariants:
        Instances never mutate ``parameters`` or themselves after construction, so one
        instance is safe to share and to call from any thread. The constructor keeps a
        reference to ``parameters`` rather than a copy; callers must not edit that dict
        afterwards (tests pass a ``deepcopy``).
    """

    def __init__(self, parameters):
        """Read the authored parameters of one generated lake.

        Args:
            parameters: The lake's ``environment`` dict. Read here: ``bounds`` ``(x0, z0, x1,
                z1)`` in metres, ``grid`` ``(nx, nz)`` bake samples, ``depths`` ``{zone: (lo,
                hi)}`` in metres, ``zones`` rows ``(zone, cx, cz, radius)``, ``outline`` rows
                ``(degrees, radius)`` increasing from 0 to 360, and optional ``lanes`` (nebula
                currents). Read later by the field methods: ``kind`` (``alpine``, ``caldera``
                or ``nebula``), ``peaks`` rows ``(cx, cz, height, width)``, ``islands`` rows
                ``(cx, cz, rx, rz, height)`` (required by a caldera), ``drifts`` rows ``(cx,
                cz, rx, rz)`` (required by a nebula) and ``rim`` ``(height, rise)`` (required
                by a caldera).

        Returns:
            None.

        Side effects:
            Each nebula lane adds ``current`` zone circles along its points and sets
            ``depths['current']`` on this instance's copy of the depth table; with several
            lanes the last lane's depths apply to all of them.

        Raises:
            KeyError: A key read here is missing. A missing key the field methods need
                raises on first use by ``depth``, ``ground`` or ``bake`` instead.
        """
        self.parameters = parameters
        self.bounds = tuple(parameters['bounds'])
        self.nx, self.nz = parameters['grid']
        self.depths = dict(parameters['depths'])
        zones = [tuple(row) for row in parameters['zones']]
        # A Nebula current lane is a chain of `current` circles along its
        # authored streamline, so every habitat lookup and chart reuses them.
        for lane in parameters.get('lanes', ()):
            self.depths['current'] = tuple(lane['depths'])
            zones.extend(('current', float(x), float(z), float(lane['width'])) for x, z in lane['points'])
        self.zones = tuple(zones)
        points = np.asarray(parameters['outline'], np.float32)
        self.angles = points[:, 0] * np.float32(math.pi/180)
        self.radii = points[:, 1]

    def radius(self, angle):
        """Distance from the lake centre to the main shoreline along a bearing.

        Args:
            angle: Bearing in radians from +X toward +Z, scalar or array; any value, wrapped
                into ``[0, tau)``.

        Returns:
            Radius in metres as float32, linearly interpolated between outline points.
            Islands and drifts are not included.
        """
        return np.interp(np.mod(angle, math.tau), self.angles, self.radii).astype(np.float32)

    def shore(self, x, z):
        """Signed distance to the nearest shore, in metres: positive on land, negative in water.

        The main shoreline term is the radial distance past the outline; each island and lily
        drift is an ellipse whose term grows toward its centre. The result is an approximate
        distance: zero exactly on the waterline, with the correct sign everywhere.

        Args:
            x: East coordinate in metres, scalar or array.
            z: North coordinate in metres, broadcastable with ``x``.

        Returns:
            float32 array of the broadcast shape.
        """
        x, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(z, np.float32))
        result = np.hypot(x, z) - self.radius(np.arctan2(z, x))
        for cx, cz, rx, rz, height in self.parameters.get('islands', ()):
            # Positive on the island, negative in the surrounding water.
            island = (1-np.hypot((x-cx)/rx,(z-cz)/rz))*min(rx,rz)
            result = np.maximum(result,island)
        for cx, cz, rx, rz in self.parameters.get('drifts', ()):
            drift = (1-np.hypot((x-cx)/rx,(z-cz)/rz))*min(rx,rz)
            result = np.maximum(result,drift)
        return result.astype(np.float32)

    def depth(self, x, z):
        """Water depth in metres below the surface; 0 on land, islands and drifts.

        A kind-specific profile falls away from the nearest shore. Inside a zone circle the
        zone's authored ``(lo, hi)`` range replaces it (``hi`` at the centre, ``lo`` at the
        rim, the nearest centre winning where circles overlap), and a narrow gravel margin
        then eases every value to the waterline so depth is continuous at the shore.

        Args:
            x: East coordinate in metres, scalar or array.
            z: North coordinate in metres, broadcastable with ``x``.

        Returns:
            float32 array of the broadcast shape, never negative.
        """
        x, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(z, np.float32))
        sd = self.shore(x, z)
        distance = np.maximum(0, -sd)
        result = .5 + 15 * (1-np.exp(-distance/100))
        if self.parameters['kind'] == 'caldera':
            result = .9 + 61 * (1-np.exp(-distance/70))
        if self.parameters['kind'] == 'nebula':
            # The void bed falls away quickly from every bank and drift.
            result = .9 + 36 * (1-np.exp(-distance/90))
        nearest = np.full(x.shape, np.inf, np.float32)
        for zone, cx, cz, radius in self.zones:
            distance_to_zone = np.hypot(x-cx, z-cz)
            lo, hi = self.depths[zone]
            value = lo + (hi-lo) * np.clip(1-distance_to_zone/radius, 0, 1)
            take = (distance_to_zone <= radius) & (distance_to_zone < nearest)
            result = np.where(take, value, result)
            nearest = np.where(take, distance_to_zone, nearest)
        # A narrow gravel margin meets the actual shoreline continuously.
        edge = np.clip(distance/9, 0, 1)
        result = np.minimum(result, .4+distance*.55) * (1-edge) + result*edge
        return np.where(sd < 0, result, 0).astype(np.float32)

    def ground(self, x, z):
        """Terrain height above the water in metres; 0 in water, at least 0.45 on land.

        Peaks, the caldera rim and cones, nebula dunes and drift mats, and the alpine ridge
        facets are all fixed functions of position (no RNG), so props and the baked height
        grid sample the same terrain.

        Args:
            x: East coordinate in metres, scalar or array.
            z: North coordinate in metres, broadcastable with ``x``.

        Returns:
            float32 array of the broadcast shape.
        """
        x, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(z, np.float32))
        sd = self.shore(x, z)
        inland = np.maximum(sd, 0)
        blend = np.clip((inland-25)/135, 0, 1)
        blend = blend*blend*(3-2*blend)
        height = .45 + inland*.018
        for cx, cz, peak, width in self.parameters['peaks']:
            height += peak * np.exp(-((x-cx)**2+(z-cz)**2)/(2*width**2)) * blend
        if self.parameters['kind'] == 'caldera':
            rim_height,rise = self.parameters['rim']
            outer = np.maximum(0,np.hypot(x,z)-self.radius(np.arctan2(z,x)))
            wall = np.clip(outer/rise,0,1)
            height += rim_height*wall*wall*(3-2*wall)
            for cx,cz,rx,rz,peak in self.parameters['islands']:
                radial = np.hypot((x-cx)/rx,(z-cz)/rz)
                cone = peak*np.power(np.clip(1-radial,0,1),.72)
                height = np.where(radial<=1,np.maximum(.45,cone),height)
        if self.parameters['kind'] == 'nebula':
            # Soft stardust dunes: gentler facets than a mountain ridge.
            height += (np.sin(x*.017+z*.011)*2.5 + np.sin(x*.007-z*.021)*1.5) * blend
            for cx,cz,rx,rz in self.parameters['drifts']:
                # Each lily drift is a low floating mat, highest at its centre.
                radial = np.hypot((x-cx)/rx,(z-cz)/rz)
                mat = .55+.75*np.power(np.clip(1-radial,0,1),.6)
                height = np.where(radial<=1,mat,height)
            return np.where(sd >= 0, np.maximum(.45, height), 0).astype(np.float32)
        # Small ridgeline facets, fixed in world coordinates and independent of RNG.
        height += (np.sin(x*.023+z*.016)*5 + np.sin(x*.009-z*.031)*3) * blend
        return np.where(sd >= 0, np.maximum(.45, height), 0).astype(np.float32)

    def bake(self):
        """Sample the lake onto its authored grid for ``World``'s lookups and rendering.

        Costly (several full-grid passes over every zone); ``World`` calls it once per load.

        Returns:
            ``(shore, depth, coast)``. ``shore`` and ``depth`` are float32 grids of shape
            ``(nz, nx)`` spanning ``bounds`` inclusive, as from :meth:`shore` and
            :meth:`depth`. ``coast`` is a float32 ``(N, 4)`` array of rows ``(x, z, nx,
            nz)``: points on the main shoreline (360 bearings) then on each island and drift
            ellipse (96 each). The last two values are a unit vector from the water toward
            land: radial ``(cos, sin)`` for the shoreline, the inward parametric direction
            ``(-cos, -sin)`` for an ellipse. It is the exact surface normal only for a circle.
        """
        x0, z0, x1, z1 = self.bounds
        x, z = np.meshgrid(np.linspace(x0, x1, self.nx, dtype=np.float32),
                           np.linspace(z0, z1, self.nz, dtype=np.float32))
        angles = np.linspace(0, math.tau, 360, endpoint=False)
        radius = self.radius(angles)
        coast = np.stack((np.cos(angles)*radius, np.sin(angles)*radius,
                          np.cos(angles), np.sin(angles)), axis=1).astype(np.float32)
        rings = [row[:4] for row in self.parameters.get('islands', ())]
        rings += [row[:4] for row in self.parameters.get('drifts', ())]
        for cx,cz,rx,rz in rings:
            ia = np.linspace(0,math.tau,96,endpoint=False)
            island = np.stack((cx+np.cos(ia)*rx,cz+np.sin(ia)*rz,
                               -np.cos(ia),-np.sin(ia)),axis=1).astype(np.float32)
            coast = np.concatenate((coast,island))
        return self.shore(x, z), self.depth(x, z), coast


def larch_gold(state):
    from .calendar import lake_day
    special = lake_day(state.lake_id, state.game_minutes)
    return bool(special and special.id == 'larch_gold')


def alpine_props(world, prop_type):
    from .forest import index_draw, pick_tree
    from .world import in_landing_envelope
    parameters = world.environment
    rng = np.random.default_rng(parameters['seed'])
    result = []
    for index in range(parameters['tree_count'] * 3):
        angle = float(rng.uniform(0, math.tau))
        radius = float(world.fields.radius(angle)) + float(rng.uniform(8, 185))
        x, z = math.cos(angle)*radius, math.sin(angle)*radius
        a, s = world.slip.local(x, z)
        if in_landing_envelope(world.id, a, s):
            continue
        if float(world.sample_height(x, z)) > parameters["snow_line"]-15:
            continue
        kind = pick_tree(world.id, "main", index_draw(index))
        result.append(prop_type(kind, x, z, float(rng.uniform(13, 25)), float(rng.uniform(.82, 1.05))))
        if len(result) == parameters['tree_count']:
            break
    # Dead larch trunks mark the flooded snag habitat. Their footprints enter
    # the same round-obstacle collision table as Briar's stumps.
    for index in range(12):
        x, z = 515 + (index%3)*7, 20 + (index//3)*29
        if float(world.shore_sd(x, z)) < -3:
            result.append(prop_type('stump', x, z, 4.5+(index%4)*.65, .78))
    # Small riprap details live on the dry reef bank, outside boating lanes.
    for angle in np.linspace(4.75, 5.55, 14):
        radius = float(world.fields.radius(angle)) + 4
        result.append(prop_type('rock', math.cos(angle)*radius, math.sin(angle)*radius, .8, .95))
    return result


def chimney_faces(world):
    from .world import _box
    sl = world.slip
    x, z = sl.world(18.8, -1.0)
    return _box((x, 4.55, z), (sl.ix, 0, sl.iz), (0, 1, 0), (sl.sx, 0, sl.sz),
                (.42, 1.65, .42), (.23, .25, .26))


def smoke_faces(state, world):
    from .world import _face
    x, z = world.slip.world(18.8, -1.0)
    phase = 0 if state.v2.get('settings', {}).get('reduced_motion', False) else state.anim
    faces = []
    for index in range(6):
        age = (phase*.22+index/6) % 1
        radius = .16+age*.42
        cx, cy, cz = x+age*1.6, 5.45+age*3.8, z+math.sin(index+age)*.35
        # Six crossed stove-smoke wisps remain visible from either bank.
        # No particle history or retained buffers.
        faces.append(_face([(cx-radius,cy-radius,cz),(cx+radius,cy-radius,cz),
                            (cx+radius,cy+radius,cz),(cx-radius,cy+radius,cz)],
                           (0,0,1), (.48+age*.16,.51+age*.16,.53+age*.16)))
        faces.append(_face([(cx,cy-radius,cz-radius),(cx,cy-radius,cz+radius),
                            (cx,cy+radius,cz+radius),(cx,cy+radius,cz-radius)],
                           (1,0,0), (.48+age*.16,.51+age*.16,.53+age*.16)))
    return faces
