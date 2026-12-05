"""The outboard's shape in plan and section, without the mesh: shared by boatmesh and the hull footprints.

boat.py builds every boat's collision footprint as it loads, before the meshes (boatmesh,
boatfamilies) can be imported, so the outboard's parts, mounts and reach live here.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# The jon's tiller outboard, eye frame, metres. The clamp bracket straddles the transom
# plane at HULL_STERN (-0.80); the steering axis sits 4 cm astern of it. The cowl rides
# above the rail; the propeller is submerged below the 1.22 m eye-height waterline and the
# skeg stays inside the jon's 0.47 m draft, so it never reaches below what navigation allows.
OUTBOARD_PIVOT = (0.0, -0.84)  # (x, z) of the clamp's steering axis
OUTBOARD_YAW = 0.45  # radians of motor yaw at full steer

# (name, local centre, half size, paint): local -z is astern of the pivot. Stacked parts sink
# into the part above rather than meeting face to face, so no two skins share a plane.
_OUTBOARD_PARTS = (
    ("clamp", (0.0, -0.433, 0.02), (0.10, 0.03, 0.05), "steel"),  # 2-3 mm clear of rail and cowl
    ("cowl", (0.0, -0.24, -0.24), (0.17, 0.16, 0.22), "cowl"),
    ("pan", (0.0, -0.44, -0.225), (0.15, 0.05, 0.19), "leg"),
    ("midsection", (0.0, -0.905, -0.12), (0.055, 0.435, 0.08), "leg"),
    ("plate", (0.0, -1.35, -0.16), (0.13, 0.012, 0.15), "leg"),
    ("gearcase", (0.0, -1.45, -0.16), (0.05, 0.07, 0.16), "leg"),
    ("skeg", (0.0, -1.59, -0.20), (0.012, 0.09, 0.08), "leg"),
    ("hub", (0.0, -1.45, -0.34), (0.035, 0.035, 0.03), "steel"),
)


@dataclass(frozen=True)
class Mount:
    """Where an outboard hangs on a transom, eye frame metres (the jon's is JON_MOUNT).

    Attributes:
        pivot_z: z of the clamp's steering axis, just astern of the transom.
        rail_y: Top of the transom the clamp straddles: the cowl and pan ride above it.
        water_y: The waterline: the cavitation plate, gearcase, skeg and propeller hang below it.
        scale: Girth of the cowl and lower unit, and how far astern they reach: 1 is the jon's motor.
    """

    pivot_z: float
    rail_y: float
    water_y: float
    scale: float = 1.0


JON_MOUNT = Mount(OUTBOARD_PIVOT[1], -0.465, -1.22, 1.0)


def outboard_parts(mount: Mount = JON_MOUNT):
    """The outboard's (name, local centre, half size, paint) boxes for `mount`; the jon's are _OUTBOARD_PARTS.

    Parts above the transom keep their height over the rail, parts below keep their depth under the
    water, and the midsection spans between, so one motor fits a high or a low transom.
    """
    if mount == JON_MOUNT:
        return _OUTBOARD_PARTS
    k, rail, water = mount.scale, mount.rail_y, mount.water_y
    top, bottom = rail - 0.005, water - 0.118
    return (
        ("clamp", (0.0, rail + 0.032, 0.02), (0.10 * k, 0.03, 0.05), "steel"),
        ("cowl", (0.0, rail + 0.065 + 0.16 * k, -0.24 * k), (0.17 * k, 0.16 * k, 0.22 * k), "cowl"),
        ("pan", (0.0, rail + 0.025, -0.225 * k), (0.15 * k, 0.05, 0.19 * k), "leg"),
        ("midsection", (0.0, (top + bottom) / 2, -0.12 * k), (0.055 * k, (top - bottom) / 2, 0.08 * k), "leg"),
        ("plate", (0.0, water - 0.13, -0.16 * k), (0.13 * k, 0.012, 0.15 * k), "leg"),
        ("gearcase", (0.0, water - 0.23, -0.16 * k), (0.05 * k, 0.07, 0.16 * k), "leg"),
        ("skeg", (0.0, water - 0.37, -0.20 * k), (0.012 * k, 0.09, 0.08 * k), "leg"),
        ("hub", (0.0, water - 0.23, -0.34 * k), (0.035 * k, 0.035 * k, 0.03 * k), "steel"),
    )


def outboard_reach(mount: Mount) -> float:
    """How far astern of the transom (metres) any part of the outboard reaches at any steer."""
    reach = 0.0
    for _name, (_x, _y, z), (a, _b, d), _paint in outboard_parts(mount):
        reach = max(reach, math.hypot(abs(z) + d, a))
    return reach


# Girth of each boat's outboard (`Mount.scale`), by boat id; the jon's is JON_MOUNT, and boats not listed
# have none. Every mount's steering axis sits 4 cm astern of its transom.
OUTBOARD_SCALE = {"jon": 1.0, "pontoon": 1.1, "river_runner": 1.0, "duck_jon": 1.0, "marsh_runner": 1.0,
                  "deepv_skiff": 1.1, "coastal_craft": 1.1, "party_barge": 1.1}
MOUNT_OFFSET = 0.04


def outboard_box(mount: Mount) -> tuple[float, float, float]:
    """(aft z, fore z, half width) of a plan-view box holding the outboard at every steer, eye frame."""
    reach = outboard_reach(mount)
    half = max(a for _name, _c, (a, _b, _d), _paint in outboard_parts(mount))
    return (mount.pivot_z - reach, mount.pivot_z + 0.04,
            reach * math.sin(OUTBOARD_YAW) + half * math.cos(OUTBOARD_YAW))


def footprint_box(model) -> tuple[float, float, float] | None:
    """(aft z, fore z, half width) of the plan-view box round a boat's outboard, eye frame, or None."""
    scale = OUTBOARD_SCALE.get(model.id)
    if scale is None:
        return None
    # The plan box depends only on the steering axis and the girth, not the heights.
    return outboard_box(Mount(model.stern - MOUNT_OFFSET, 0.0, -1.0, scale))
