"""Small, detailed first-person daysailer and pontoon meshes, and the jon's outboard and tiller."""

import math
from dataclasses import dataclass, replace

import numpy as np

from . import helm
from .data import paint_rgb
from .outboard import (_OUTBOARD_PARTS, JON_MOUNT, OUTBOARD_PIVOT, OUTBOARD_YAW, Mount,  # noqa: F401
                       outboard_box, outboard_parts, outboard_reach)
from .world import Face
from .weather import wind_at

HULL_GLOW = 0.55  # night-emission strength of a `glow` hull


def glow_hull(state, faces):
    """A `glow` boat is lit at night. Faces that set their own emission keep it."""
    if "glow" not in state.boat.traits:
        return faces
    return [face if face.emissive is not None else replace(face, emissive=HULL_GLOW) for face in faces]


_PROP = (-1.45, -0.34, 0.11)  # hub y, hub local z, blade radius
_STEEL = np.array((0.55, 0.58, 0.60), np.float32)  # the outboard's clamp, hub and the tiller's knuckle
def _outboard_frame(steer, pivot_z=OUTBOARD_PIVOT[1], yaw_limit=OUTBOARD_YAW):
    """`place(lx, y, lz)` and `turn(nx, ny, nz)` for a part yawed by `steer` about the axis at `pivot_z`."""
    yaw = float(steer) * yaw_limit
    c, s = math.cos(yaw), math.sin(yaw)
    px, pz = OUTBOARD_PIVOT[0], pivot_z

    def place(lx, y, lz):
        # Rotating by +yaw carries an aft (-z) point toward +x.
        return (px + lx * c - lz * s, y, pz + lx * s + lz * c)

    def turn(nx, ny, nz):
        return (nx * c - nz * s, ny, nx * s + nz * c)

    return place, turn, (c, s)


def outboard_faces(steer, cowl_rgb, mount: Mount = JON_MOUNT):
    """An outboard as camera-space faces, yawed about its clamp by `steer` (the jon's by default).

    The GL path tags these like the rest of the boat's hardware, so close up they share
    the hull's sheet-seam detail; at this size that reads as metalwork and is accepted.

    Args:
        steer: The boat's steer, -1..1. Positive turns to starboard, so the lower unit's
            aft end swings to starboard (+x), as a real tiller motor does.
        cowl_rgb: The `motor` paint, 0-1 RGB, for the cowl.
        mount: Where it hangs (`Mount`); the jon's transom by default.

    Returns:
        A list of `Face`s: clamp bracket, cowl and pan, midsection, cavitation plate,
        gearcase, skeg and a three-blade propeller. Each box has outward normals.
    """
    place, turn, _cs = _outboard_frame(steer, mount.pivot_z)
    paints = {"cowl": np.asarray(cowl_rgb, np.float32),
              "leg": np.array([0.20, 0.21, 0.22], np.float32),
              "steel": _STEEL}
    faces = []

    def quad(points, normal, colour):
        faces.append(Face(np.array([place(*p) for p in points], np.float32),
                          np.array(turn(*normal), np.float32), np.asarray(colour, np.float32), "cam"))

    for _name, (x, y, z), (a, b, d), paint in outboard_parts(mount):
        colour = paints[paint]
        quad([(x-a,y+b,z-d),(x+a,y+b,z-d),(x+a,y+b,z+d),(x-a,y+b,z+d)], (0,1,0), colour)
        quad([(x-a,y-b,z+d),(x+a,y-b,z+d),(x+a,y-b,z-d),(x-a,y-b,z-d)], (0,-1,0), colour * 0.7)
        quad([(x-a,y-b,z+d),(x-a,y+b,z+d),(x+a,y+b,z+d),(x+a,y-b,z+d)], (0,0,1), colour * 0.9)
        quad([(x+a,y-b,z-d),(x+a,y+b,z-d),(x-a,y+b,z-d),(x-a,y-b,z-d)], (0,0,-1), colour * 0.85)
        quad([(x-a,y-b,z-d),(x-a,y+b,z-d),(x-a,y+b,z+d),(x-a,y-b,z+d)], (-1,0,0), colour * 0.8)
        quad([(x+a,y-b,z+d),(x+a,y+b,z+d),(x+a,y+b,z-d),(x+a,y-b,z-d)], (1,0,0), colour * 0.8)
    # Three blades round the hub. Each blade is two one-sided quads, the forward one 4 mm
    # ahead so the GL pass, which draws both, never depth-fights them.
    hub_y, hub_z, radius = _PROP
    if mount != JON_MOUNT:
        hub_y, hub_z, radius = mount.water_y - 0.23, -0.34 * mount.scale, 0.11 * mount.scale
    for k in range(3):
        angle = k * math.tau / 3 + 0.3
        tip_x, tip_y = math.cos(angle) * radius, hub_y + math.sin(angle) * radius
        side_x, side_y = -math.sin(angle) * 0.035, math.cos(angle) * 0.035
        blade = [(-side_x, hub_y - side_y), (side_x, hub_y + side_y),
                 (tip_x + side_x, tip_y + side_y), (tip_x - side_x, tip_y - side_y)]
        quad([(bx, by, hub_z) for bx, by in blade], (0, 0, -1), paints["steel"])
        quad([(bx, by, hub_z + 0.004) for bx, by in blade[::-1]], (0, 0, 1), paints["steel"] * 0.8)
    return faces


def outboard_boxes(steer, mount: Mount = JON_MOUNT):
    """Boat-space occluder boxes for the outboard's cowl and midsection at `steer`.

    Uses the same yaw as `outboard_faces`. Each box is the axis-aligned bound of the
    yawed part, because the lighting shader's boxes cannot rotate.

    Returns:
        [(centre, half size)] as float32 (3,) arrays, eye frame, metres.
    """
    place, _turn, (c, s) = _outboard_frame(steer, mount.pivot_z)
    boxes = []
    for name, centre, (a, b, d), _paint in outboard_parts(mount):
        if name in ("cowl", "midsection"):
            half = (abs(a * c) + abs(d * s), b, abs(a * s) + abs(d * c))
            boxes.append((np.asarray(place(*centre), np.float32), np.asarray(half, np.float32)))
    return boxes


def outboard_mount(model) -> Mount | None:
    """The boat's outboard mount (`Mount`), or None for a boat without one: the jon's, the pontoon's
    bracket, or a generated boat's (boatfamilies.outboard_mount)."""
    if model.id == "jon":
        return JON_MOUNT
    if model.id == "pontoon":
        return PONTOON_MOUNT
    if model.handcrafted:
        return None
    from .boatfamilies import outboard_mount as family_mount
    return family_mount(model)


# The jon's tiller (issue #192): an arm from the outboard's swivel, a universal-joint knuckle
# at its tip, and a straight extension to the grip the Skipper's paw holds. The arm is built
# in `_outboard_frame`, so it yaws with the motor. The extension keeps its eye-frame heading at
# every steer (tiller_joints adds the unrotated TILLER_EXTENSION): the grip moves with the knuckle,
# and the arm's yaw does not turn it. The rod's clearance from the helm figure depends on that heading.
# The swivel sits on the steering axis, 16.5 cm above the rail top (-0.465 m). The arm's root starts
# 3 cm astern of that axis, 1 cm inside the cowl's front face, which lies 2 cm astern of it, so the
# arm meets the motor without a gap.
TILLER_SWIVEL_Y = -0.30  # eye-frame height of the swivel, metres
TILLER_ARM_ROOT_Z = -0.03  # the arm's root, metres astern of the steering axis, inside the cowl
# A short motor arm narrows the grip's sweep while retaining the outboard's full steering yaw.
# Option B (#222): the extension ends short of the planted figure and slightly below its paw.
# Both first-person paws and the off-eye reach use these same joints; the bench is unchanged.
TILLER_ARM_LENGTH = 0.18  # swivel to knuckle at steer 0, metres
TILLER_EXTENSION = (0.40, -0.02, 1.57)  # knuckle to grip, eye-frame metres
TILLER_ARM_HALF = 0.02  # half the side of the arm's square section
# The knuckle is 6 cm across, 1.5 times the arm's 4 cm side, so the joint reads as a joint at the tip.
TILLER_KNUCKLE_HALF = 0.03
TILLER_ROD_HALF = 0.012  # 2.4 cm across: a rod, thinner than the 4 cm arm
# Sized to a paw's hold: the grip is 3.6 cm across, so the 7 cm thick mitt (skipper._paw) closes
# round it, and 12 cm long, under the mitt's 13 cm length.
TILLER_GRIP_HALF, TILLER_GRIP_LENGTH = 0.018, 0.12
_ROD = np.array((0.16, 0.17, 0.18), np.float32)
_GRIP = np.array((0.05, 0.05, 0.06), np.float32)


@dataclass(frozen=True)
class TillerRig:
    """A tiller the standing Skipper steers by (the jon's is JON_TILLER), eye frame metres.

    The arm hangs from a swivel on the steering axis at `pivot_z` (an outboard's clamp or a
    rudder's stock) and yaws with it; a knuckle at its tip carries a straight extension, which
    keeps its heading, to the grip the paw holds.
    """

    pivot_z: float
    swivel_y: float
    arm_root_z: float
    arm_length: float
    extension: tuple
    yaw: float = OUTBOARD_YAW


JON_TILLER = TillerRig(OUTBOARD_PIVOT[1], TILLER_SWIVEL_Y, TILLER_ARM_ROOT_Z, TILLER_ARM_LENGTH, TILLER_EXTENSION)
# The daysailer's rudder stock hangs 3 cm astern of its transom; its wooden tiller runs forward over the
# cockpit to an extension whose grip sits where the planted Skipper's paw closes (skipperview.station).
SAIL_RUDDER_Z = -1.06
SAIL_TILLER = TillerRig(SAIL_RUDDER_Z, -0.42, 0.0, 0.18, (0.46, 0.06, 1.755))
# The rowboat's Skipper sits on the stool at the oars; the pontoon's stands at the wheel (helm.Station).
ROWBOAT_STATION = helm.Station("row", 0.0, -0.20, 0.74)
PONTOON_STATION = helm.Station("helm", 0.22, -0.92, 0.67)
PONTOON_MOUNT = Mount(-1.24, -0.95, -1.65, 1.1)  # on a bracket at the deck's aft edge


def tiller_joints(steer, rig: TillerRig = JON_TILLER):
    """The tiller's joints in the eye frame at `steer`.

    Args:
        steer: The boat's steer, -1..1, as for `outboard_faces`.
        rig: The boat's tiller; the jon's by default.

    Returns:
        (swivel, knuckle, grip) as float32 (3,) arrays, metres. The swivel is the joint on the
        steering axis (the jon's arm root sits 3 cm astern of it, inside the cowl; see
        `tiller_parts`), the knuckle is the arm's tip, and the grip is the far end of the
        extension, which the Skipper's paw holds.
    """
    place, _turn, _cs = _outboard_frame(steer, rig.pivot_z, rig.yaw)
    swivel = np.asarray(place(0.0, rig.swivel_y, 0.0), np.float32)
    knuckle = np.asarray(place(0.0, rig.swivel_y, rig.arm_length), np.float32)
    return swivel, knuckle, knuckle + np.asarray(rig.extension, np.float32)


def tiller_grip(steer, rig: TillerRig = JON_TILLER):
    """The grip the Skipper's paw holds at `steer`, eye frame metres: the extension's far end."""
    return tiller_joints(steer, rig)[2]


def _quad(faces, points, normal, colour):
    """Append one planar camera-space quad with its outward `normal`."""
    faces.append(Face(np.array(points, np.float32), np.array(normal, np.float32),
                      np.asarray(colour, np.float32), "cam"))


def _bar(faces, a, b, half, colour, caps=False):
    """A square-section bar from `a` to `b` in the eye frame, `half` metres to a side.

    Its four long sides face outward. With `caps`, its ends are closed too, so a bar whose
    ends are `2 * half` apart is a cube.
    """
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    axis = (b - a) / np.linalg.norm(b - a)
    u = np.cross(axis, (0.0, 1.0, 0.0))
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    ring = [(u + v) * half, (u - v) * half, (-u - v) * half, (-u + v) * half]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        _quad(faces, [a + p, a + q, b + q, b + p], (p + q) / np.linalg.norm(p + q), colour)
    if caps:
        _quad(faces, [a + p for p in ring], -axis, colour)
        _quad(faces, [b + p for p in ring[::-1]], axis, colour)


def tiller_parts(steer, cowl_rgb, rig: TillerRig = JON_TILLER):
    """A tiller as camera-space faces at `steer`, grouped by part (the jon's by default).

    Both renderers take their tiller from `tiller_faces`, which reads this, so software and GL
    draw the same arm, as they do the outboard.

    Args:
        steer: The boat's steer, -1..1, as for `outboard_faces`.
        cowl_rgb: The arm's colour: the jon's wears its `motor` paint, a rudder's its wood.
        rig: The boat's tiller; the jon's by default.

    Returns:
        A dict of face lists. "arm" runs from its root inside the cowl to the knuckle, in the motor paint.
        "knuckle" is a steel cube at the arm's tip. "rod" is the dark rod from the knuckle to the grip
        sleeve; it has no end caps, its ends sitting inside the knuckle cube and under the sleeve's cap.
        "grip" is that black sleeve, from the sleeve to the grip the Skipper's paw holds.
    """
    place, _turn, _cs = _outboard_frame(steer, rig.pivot_z, rig.yaw)
    root = np.asarray(place(0.0, rig.swivel_y, rig.arm_root_z), np.float32)
    _, knuckle, grip = tiller_joints(steer, rig)
    axis = (grip - knuckle) / np.linalg.norm(grip - knuckle)
    sleeve = grip - axis * TILLER_GRIP_LENGTH
    arm, joint, rod, grip_faces = [], [], [], []
    _bar(arm, root, knuckle, TILLER_ARM_HALF, np.asarray(cowl_rgb, np.float32), caps=True)
    offset = np.array((0.0, 0.0, TILLER_KNUCKLE_HALF), np.float64)
    _bar(joint, knuckle - offset, knuckle + offset, TILLER_KNUCKLE_HALF, _STEEL, caps=True)
    _bar(rod, knuckle, sleeve, TILLER_ROD_HALF, _ROD)
    _bar(grip_faces, sleeve, grip, TILLER_GRIP_HALF, _GRIP, caps=True)
    return {"arm": arm, "knuckle": joint, "rod": rod, "grip": grip_faces}


def tiller_faces(steer, cowl_rgb, rig: TillerRig = JON_TILLER):
    """Every face of a tiller at `steer` (the jon's by default), for `SoftwareRenderer._boat_faces`.

    See `tiller_parts` for the arguments and the parts.
    """
    return [face for part in tiller_parts(steer, cowl_rgb, rig).values() for face in part]


def boat_faces(state, figure=False):
    """The player's boat in the eye frame: the rowboat, daysailer and pontoon here, generated boats from
    boatfamilies. `figure` is True when the Skipper's figure is aboard (a view off the eye)."""
    faces = []
    hull = np.asarray(paint_rgb("hull",state.look_paint["hull"]),np.float32)
    if state.look_paint["hull"]=="aluminum":
        hull = np.array([0.87,0.89,0.86],np.float32)
    deck = np.asarray(paint_rgb("deck",state.look_paint["deck"]),np.float32)
    if state.look_paint["deck"]=="aluminum":
        deck = np.array([0.67,0.65,0.57],np.float32)
    metal = (0.65,0.70,0.73)
    teak = np.array([0.55,0.39,0.23],np.float32)
    blue = (0.14,0.29,0.38)
    motor = np.asarray(paint_rgb("motor",state.look_paint["motor"]),np.float32)

    def quad(points,color,normal=None):
        points = np.asarray(points,np.float32)
        if len(points)==3:
            points = np.vstack([points,points[-1]])
        n = np.cross(points[1]-points[0],points[2]-points[0]) if normal is None else np.array(normal,np.float32)
        n /= np.linalg.norm(n)+1e-8
        faces.append(Face(points,n,np.asarray(color,np.float32),"cam"))

    def box(c,size,color):
        x,y,z = c
        a,b,d = np.asarray(size)*0.5
        quad([(x-a,y+b,z-d),(x+a,y+b,z-d),(x+a,y+b,z+d),(x-a,y+b,z+d)],color,(0,1,0))
        quad([(x-a,y-b,z-d),(x-a,y-b,z+d),(x+a,y-b,z+d),(x+a,y-b,z-d)],color,(0,-1,0))
        quad([(x-a,y-b,z-d),(x+a,y-b,z-d),(x+a,y+b,z-d),(x-a,y+b,z-d)],color,(0,0,-1))
        quad([(x-a,y-b,z+d),(x-a,y+b,z+d),(x+a,y+b,z+d),(x+a,y-b,z+d)],color,(0,0,1))
        quad([(x-a,y-b,z-d),(x-a,y+b,z-d),(x-a,y+b,z+d),(x-a,y-b,z+d)],color,(-1,0,0))
        quad([(x+a,y-b,z-d),(x+a,y-b,z+d),(x+a,y+b,z+d),(x+a,y+b,z-d)],color,(1,0,0))

    def tube(a,b,r,color,sides=8):
        a,b = np.asarray(a,np.float32),np.asarray(b,np.float32)
        direction = b-a
        direction /= np.linalg.norm(direction)+1e-8
        reference = np.array([0,1,0] if abs(direction[1])<0.9 else [1,0,0],np.float32)
        u = np.cross(direction,reference)
        u /= np.linalg.norm(u)+1e-8
        v = np.cross(direction,u)
        for i in range(sides):
            t,s = i*math.tau/sides,(i+1)*math.tau/sides
            n,m = math.cos(t)*u+math.sin(t)*v,math.cos(s)*u+math.sin(s)*v
            quad([a+n*r,b+n*r,b+m*r,a+m*r],color,n+m)

    model = state.boat
    if not model.handcrafted:
        from .boatfamilies import family_faces
        return family_faces(state, figure)
    if state.boat_id=="rowboat":
        beam,bow,stern = model.half_beam,model.bow,model.stern
        # Blue molded shell, cream liner, shallow floor and a blunt transom.
        shell = (np.array([0.08,0.29,0.67],np.float32)
                if state.look_paint.get("hull", "aluminum")=="aluminum"
                else np.asarray(paint_rgb("hull",state.look_paint["hull"]),np.float32))
        cream = (0.84,0.81,0.68)
        dark_blue = tuple(np.asarray(shell)*0.66)
        stations = [(-1.34,0.44),(-1.10,0.57),(-0.58,0.65),
                    (0.48,0.65),(1.08,0.52),(1.62,0.045)]
        for side in (-1,1):
            for (z0,w0),(z1,w1) in zip(stations,stations[1:]):
                inner0,inner1 = w0*0.62,w1*0.62
                # The lower chine tapers in to keep the 10-foot hull shallow.
                lower0,lower1 = max(0.12,w0*0.66),max(0.08,w1*0.66)
                quad([(side*w0,-0.44,z0),(side*w1,-0.44,z1),
                      (side*lower1,-1.53,z1),(side*lower0,-1.53,z0)],
                     shell,(-side,0.08,0))
                quad([(side*inner0,-0.48,z0),(side*inner1,-0.48,z1),
                      (side*w1,-0.44,z1),(side*w0,-0.44,z0)],cream,(0,1,0))
            # Continuous molded blue gunwale and thin dark rub strip.
            for (z0,w0),(z1,w1) in zip(stations,stations[1:]):
                tube((side*w0,-0.405,z0),(side*w1,-0.405,z1),0.035,shell,8)
                tube((side*(w0+0.012),-0.49,z0),(side*(w1+0.012),-0.49,z1),
                     0.012,dark_blue,6)
        quad([(-0.29,-1.53,-1.24),(0.29,-1.53,-1.24),
              (0.31,-1.53,0.80),(-0.31,-1.53,0.80)],shell,(0,-1,0))
        # The transom closes the stern: moulded outside, cream inside, the gunwale carried across.
        tz,tw = stations[0]
        low = max(0.12,tw*0.66)
        quad([(-tw,-0.44,tz),(tw,-0.44,tz),(low,-1.53,tz),(-low,-1.53,tz)],shell*0.9,(0,0,-1))
        quad([(-tw*0.62,-0.48,tz+0.02),(tw*0.62,-0.48,tz+0.02),(0.40,-0.88,tz+0.02),(-0.40,-0.88,tz+0.02)],
             cream,(0,0.3,1))
        quad([(-tw,-0.44,tz),(tw,-0.44,tz),(tw*0.62,-0.48,tz+0.02),(-tw*0.62,-0.48,tz+0.02)],cream,(0,1,0))
        tube((-tw,-0.405,tz),(tw,-0.405,tz),0.035,shell,8)
        for side in (-1,1):
            # The bottom's sides meet the flat bottom and close the run aft.
            quad([(side*low,-1.53,tz),(side*0.29,-1.53,-1.24),(side*0.31,-1.53,0.80)],shell*0.8,(0,-1,0))
        # Cream floor and molded footwells.
        quad([(-0.40,-0.88,-1.12),(0.40,-0.88,-1.12),
              (0.44,-0.88,0.87),(-0.44,-0.88,0.87)],cream,(0,1,0))
        for x in (-0.29,0.29):
            box((x,-0.975,-0.47),(0.055,0.025,0.94),(0.77,0.75,0.61))
        # Two molded benches leave the center seat as a separate backless stool.
        box((0,-0.45,1.12),(1.04,0.18,0.30),cream)
        box((0,-0.79,-1.02),(0.94,0.17,0.32),cream)
        for x in (-0.33,0.33):
            box((x,-0.69,-1.02),(0.25,0.055,0.24),(0.91,0.87,0.73))
        # A plain plastic stool: flat seat and four short legs, with no back.
        stool = (0.96,0.93,0.82)
        box((0,-0.265,0.74),(0.34,0.13,0.36),stool)
        for x in (-0.11,0.11):
            for z in (0.63,0.85):
                tube((x,-0.33,z),(x*1.12,-0.82,z*1.10),0.022,stool,6)
        # Oarlocks and oars remain fitted even if the optional motor is installed.
        for side in (-1,1):
            tube((side*0.55,-0.29,0.96),(side*0.66,-0.29,0.96),0.045,metal,8)
            tube((side*0.59,-0.26,0.96),(side*0.59,-0.39,0.96),0.025,metal,8)
            shipped = state.rowboat_trolling_motor and side > 0
            if figure and not shipped:
                # The seated Skipper's paw holds the handle; the loom runs through the lock to the water.
                handle = helm.oar_grip(ROWBOAT_STATION, side)
                lock = np.array((side*0.59,-0.31,0.96),np.float32)
                axis = (lock-handle)/np.linalg.norm(lock-handle)
                tip = lock+axis*min(1.6,(float(lock[1])+model.eye_height+0.02)/max(-float(axis[1]),0.2))
                tube(handle-axis*0.05,handle+axis*0.07,0.019,teak*0.7,8)
                tube(handle+axis*0.07,tip-axis*0.42,0.024,teak,8)
                across = np.cross(axis,(0.0,1.0,0.0))
                across /= np.linalg.norm(across)
                up = np.cross(across,axis)
                root = tip-axis*0.42
                blade = [root+up*0.03,tip+up*0.075,tip-up*0.075,root-up*0.03]
                quad(blade,(0.62,0.43,0.25),across)
                quad(blade[::-1],(0.56,0.39,0.22),-across)
                continue
            if figure:
                # Shipped along the gunwale while the paw is on the motor's tiller.
                tube((side*0.50,-0.30,0.30),(side*0.66,-0.31,2.0),0.026,teak,8)
                quad([(side*0.61,-0.27,1.55),(side*0.66,-0.27,1.55),(side*0.68,-0.29,2.05),(side*0.63,-0.29,2.05)],
                     (0.62,0.43,0.25),(0,1,0))
                continue
            tube((side*0.59,-0.33,0.96),(side*1.42,-0.46,0.74),0.026,teak,8)
            blade_x = side*1.42
            quad([(blade_x-0.11,-0.38,0.60),(blade_x+0.11,-0.38,0.60),
                  (blade_x+0.12,-0.50,0.88),(blade_x-0.12,-0.50,0.88)],
                 (0.62,0.43,0.25),(0,1,0))
        # Transom motor pad is part of the boat; the electric unit is optional.
        box((0,-0.49,stern-0.02),(0.66,0.16,0.12),dark_blue)
        if state.rowboat_trolling_motor:
            electric = (0.12,0.15,0.17)
            box((0,-0.65,stern-0.11),(0.36,0.32,0.30),electric)
            tube((0,-0.76,stern-0.12),(0,-1.47,stern-0.16),0.035,electric,10)
            tube((0,-1.45,stern-0.16),(-0.11,-1.49,stern-0.16),0.018,metal,8)
            tube((0,-1.45,stern-0.16),(0.11,-1.49,stern-0.16),0.018,metal,8)
            tube((0.12,-0.60,stern-0.08),(0.43,-0.50,stern+0.12),0.018,electric,8)
            if figure:
                # The extension handle runs up to the seated Skipper's starboard paw.
                paw = helm.oar_grip(ROWBOAT_STATION, 1)
                tube((0.43,-0.50,stern+0.12),paw+np.array((0.0,0.0,0.04),np.float32),0.018,electric,8)
                box(tuple(paw),(0.05,0.05,0.12),electric)
            else:
                # A short tiller grip sits within reach from the center stool.
                tube((0.50,-0.31,0.43),(0.50,-0.27,0.88),0.018,electric,8)
                box((0.50,-0.24,0.89),(0.09,0.06,0.16),electric)
            box((0.04,-0.57,stern-0.11),(0.045,0.045,0.045),(0.21,0.72,0.58))
    elif state.boat_id=="sail":
        beam,bow,stern = model.half_beam,model.bow,model.stern
        rim = [(-beam,stern),(-beam,1.25),(-0.56,2.05),(0,bow),(0.56,2.05),(beam,1.25),(beam,stern)]
        quad([(-0.76,-1.00,stern),(0.76,-1.00,stern),(0.76,-1.00,1.12),(-0.76,-1.00,1.12)],deck,(0,1,0))
        for (x,z),(xx,zz) in zip(rim,rim[1:]):
            normal = (zz-z,0,x-xx)
            quad([(x,-1.76,z),(xx,-1.76,zz),(xx,-0.48,zz),(x,-0.48,z)],hull,normal)
            quad([(x,-1.00,z),(x,-0.48,z),(xx,-0.48,zz),(xx,-1.00,zz)],hull*0.86,tuple(-n for n in normal))
            tube((x,-0.43,z),(xx,-0.43,zz),0.025,metal)
        quad([(-0.76,-0.48,1.12),(0.76,-0.48,1.12),(0,-0.48,bow)],hull,(0,1,0))
        # The transom closes the stern: outside to the bottom, a liner face inside, and the rail across;
        # the bottom is a fan under the whole rim.
        quad([(-beam,-1.76,stern),(beam,-1.76,stern),(beam,-0.48,stern),(-beam,-0.48,stern)],hull*0.92,(0,0,-1))
        quad([(-beam,-1.00,stern+0.01),(-beam,-0.48,stern+0.01),(beam,-0.48,stern+0.01),(beam,-1.00,stern+0.01)],
             hull*0.86,(0,0,1))
        tube((-beam,-0.43,stern),(beam,-0.43,stern),0.025,metal)
        middle = (0,-1.76,(stern+bow)*0.5)
        for (x,z),(xx,zz) in zip(rim+rim[:1],rim[1:]+rim[:1]):
            if (x,z)!=(xx,zz):
                quad([middle,(xx,-1.76,zz),(x,-1.76,z)],hull*0.7,(0,-1,0))
        box((0,-0.75,1.15),(1.47,0.12,0.26),teak)
        for side in (-1,1):
            box((side*0.68,-0.73,0.22),(0.20,0.13,1.40),teak)
        box((0,-0.84,0.58),(0.15,0.30,0.86),hull)
        box((0,-0.46,1.82),(0.40,0.06,0.44),blue)
        box((0,-0.422,1.82),(0.30,0.008,0.32),(0.20,0.31,0.34))
        # Mast, shrouds, boom, and a mainsail with visible panel seams.
        mast = (0,-0.42,1.13)
        top = (0,4.05,1.13)
        tube(mast,top,0.032,metal,12)
        for side in (-1,1):
            tube((side*0.76,-0.42,0.85),top,0.005,(0.56,0.60,0.60))
        tube((0,-0.43,bow-.05),top,0.005,metal)
        boom_angle = 0.0
        if state.sail_raised:
            wind,_ = wind_at(state.game_minutes+state.minute_acc)
            relative = math.atan2(math.sin(wind-state.yaw),math.cos(wind-state.yaw))
            boom_angle = -math.copysign(min(1.08,0.25+abs(relative)*0.50),relative)
        clew = (math.sin(boom_angle)*1.85,-0.14,1.13-math.cos(boom_angle)*1.85)
        tack = (0,-0.14,1.13)
        tube(tack,clew,0.022,metal)
        cloth = np.array([0.94,0.92,0.82],np.float32)
        if state.sail_raised:
            # Double faces make the sail visible from either tack and in CPU QA.
            quad([tack,clew,top],cloth)
            quad([top,clew,tack],cloth)
            for t in (0.25,0.50,0.75):
                a = np.asarray(top)*(1-t)+np.asarray(tack)*t
                b = np.asarray(top)*(1-t)+np.asarray(clew)*t
                tube(a,b,0.006,(0.70,0.74,0.71),4)
            tube(clew,(0,-0.80,0.18),0.006,(0.63,0.49,0.30),4)
        else:
            tube(tack,clew,0.068,cloth,10)
        box((-0.38,-0.76,0.46),(0.36,0.38,0.43),(0.73,0.77,0.74))
        box((-0.42,-0.875,0.86),(0.28,0.25,0.20),motor)
        # A transom-hung rudder: stock and pintles astern, the blade yawing with steer below the water,
        # and the tiller over the cockpit to its extension's grip at the standing Skipper's paw.
        rz = SAIL_RUDDER_Z
        tube((0,-0.40,rz),(0,-1.55,rz),0.02,metal,6)
        for y in (-0.60,-1.20):
            box((0,y,rz+0.02),(0.06,0.03,0.06),metal)
        yaw = state.steer*OUTBOARD_YAW
        aft = np.array((math.sin(yaw),0.0,-math.cos(yaw)),np.float32)
        side_n = np.array((math.cos(yaw),0.0,math.sin(yaw)),np.float32)
        root = np.array((0.0,0.0,rz),np.float32)
        blade = [root+(0,-1.20,0),root+aft*0.30+(0,-1.20,0),root+aft*0.34+(0,-1.94,0),root+(0,-2.0,0)]
        quad(blade,teak,side_n)
        quad(blade[::-1],teak*0.9,-side_n)
        faces.extend(tiller_faces(state.steer,teak,SAIL_TILLER))
    else:
        beam,bow,stern = model.half_beam,model.bow,model.stern
        box((0,-1.01,(bow+stern)*0.5),(beam*2,0.18,model.length),deck)
        for i,z in enumerate(np.linspace(stern,bow,27)):
            box((0,-0.909,z),(beam*2-0.08,0.012,0.015),deck*0.76)
        # Twin aluminum pontoons, including tapered noses and end caps.
        for side in (-1,1):
            x = side*0.94
            tube((x,-1.57,stern),(x,-1.57,bow-.26),0.255,metal,16)
            for i in range(16):
                a,b = i*math.tau/16,(i+1)*math.tau/16
                p = (x+math.cos(a)*0.255,-1.57+math.sin(a)*0.255,bow-.26)
                q = (x+math.cos(b)*0.255,-1.57+math.sin(b)*0.255,bow-.26)
                quad([p,q,(x,-1.57,bow)],metal)
            for z in (stern+.35,1.0,bow-.6):
                tube((x-.23,-1.57,z),(x+.23,-1.57,z),0.015,(0.42,0.47,0.49))
            # Solid fence panels below tubular safety rails.
            box((side*(beam-.045),-0.58,(bow+stern)*0.5),(0.055,0.62,model.length-.10),hull)
            tube((side*beam,-0.20,stern),(side*beam,-0.20,bow),0.025,metal)
            for z in np.linspace(stern,bow,8):
                tube((side*beam,-0.88,z),(side*beam,-0.18,z),0.025,metal)
            for a,b in ((-beam,-0.43),(0.43,beam)):
                tube((a,-0.20,bow),(b,-0.20,bow),0.025,metal)
            box((side*0.84,-0.72,2.40),(0.42,0.36,1.10),blue)
            box((side*0.86,-0.45,2.40),(0.39,0.15,1.08),(0.87,0.84,0.72))
            box((side*1.04,-0.22,2.40),(0.15,0.40,1.08),(0.86,0.84,0.73))
        # Steering console, wood fascia, gauges, and an actual wheel rim.
        box((0.22,-0.59,1.27),(0.58,0.63,0.56),hull)
        box((0.22,-0.25,1.02),(0.57,0.18,0.075),teak)
        box((0.22,-0.18,1.33),(0.48,0.07,0.44),(0.14,0.22,0.25))
        for x in (0.08,0.28):
            box((x,-0.24,0.976),(0.10,0.10,0.012),(0.08,0.14,0.17))
            tube((x,-0.245,0.965),(x+.02,-0.22,0.965),0.005,(0.84,0.76,0.46),4)
        # The wheel sits where the standing Skipper's paws hold it (helm.wheel), tilted to its shaft.
        hub,axis,radius = helm.wheel(PONTOON_STATION)
        u = np.cross(axis,(0.0,1.0,0.0))
        u /= np.linalg.norm(u)
        v = np.cross(u,axis)
        for i in range(24):
            a,b = i*math.tau/24,(i+1)*math.tau/24
            tube(hub+(u*math.cos(a)+v*math.sin(a))*radius,hub+(u*math.cos(b)+v*math.sin(b))*radius,
                 .011,(0.13,0.16,0.16),4)
        for angle in (0,math.tau/3,2*math.tau/3):
            angle += state.steer*0.7
            tube(hub,hub+(u*math.cos(angle)+v*math.sin(angle))*radius,.006,metal,4)
        tube(hub-axis*0.02,(0.22,-0.32,1.02),.014,metal,6)
        box((-0.65,-0.62,0.86),(0.46,0.55,0.70),(0.75,0.79,0.74))
        # Navy bimini canopy and stainless uprights frame the upper view.
        for x in (-1.0,1.0):
            for z in (-0.72,1.45):
                tube((x,-0.85,z),(x,1.14,z),0.023,metal)
        box((0,1.18,0.35),(2.18,0.065,2.36),blue)
        for z in (-0.82,0.35,1.53):
            tube((-1.06,1.15,z),(1.06,1.15,z),0.023,metal)
        # A transom bracket across the tubes and the outboard on it, yawed with steer like the jon's.
        box((0,-0.99,stern-0.02),(0.70,0.10,0.10),metal)
        faces.extend(outboard_faces(state.steer,motor,PONTOON_MOUNT))
    if state.light:
        y = -0.36 if state.boat_id=="sail" else -0.16
        box((0,y,model.bow-.15),(0.17,0.13,0.16),(0.16,0.19,0.19))
    return faces
