"""The Skipper on the shared cat rig: in the boat for views off the eye, and the creator's live preview.

In first person the Skipper is a pair of paws and a reflection (skipper.py). When
the camera leaves the eye (the third-person chase camera, or a staged view such as
a whale or the prologue) the boat would be empty, so `SkipperFigure` puts the
Skipper's own rig in the boat instead: the saved look (skipperlook) at the boat's helm
station (`station`, helm.Station). Wheel boats stand it at the wheel, which keeps its
swing and body lean. Tiller boats (the jon, the daysailer and the generated tiller boats)
stand it planted ahead of the grip, facing forward and slightly inward; its left arm
reaches back to steer and its right paw can wave. Rowing and paddling boats seat it on
the thwart or seat with the oars or paddle in its paws.
Every figure turns its head to the cats nearby and waves back when the boat idles within
hailing range of one. Both renderers draw it through the same actors.pose_state / cat.vert
path as the 52 cats.

`preview` renders the creator's turning card on the CPU raster the portraits use
(catart), animated by the same pose_state, so what the player picks is what the
rig wears on the water.
"""

from __future__ import annotations

import json
import math

import numpy as np

from . import actors, boatmesh, catart, catmesh, catmotion, helm, skipperlook
from .boatmesh import JON_TILLER, PONTOON_STATION, ROWBOAT_STATION, SAIL_TILLER, TillerRig
from .dialogue import HAIL_RANGE_M, HAIL_SPEED_MPS

# Measured eye-local cockpit floors for the four hand-built meshes; generated hulls
# use their authored deck height from boatfamilies.SPECS instead.
FLOOR = {"jon": -0.96, "rowboat": -0.88, "sail": -1.0, "pontoon": -0.92}


def _floor_offset(state) -> float:
    """Feet height in the eye frame, metres: measured for hand-built hulls, authored deck for generated."""
    boat_id = getattr(state, "boat_id", "")
    if boat_id in FLOOR:
        return FLOOR[boat_id]
    model = getattr(state, "boat", None)
    if model is not None:
        from .boatfamilies import SPECS
        if boat_id == "log_raft":
            # Its deck is the top face of six logs, not SPECS["log_raft"].deck.
            return float(model.half_beam / 6.0 + 0.04 - model.eye_height + 0.02)
        spec = SPECS.get(boat_id)
        if spec is not None:
            return float(spec.deck - model.eye_height + 0.02)
    return -0.95
SEED = 0.4242          # the Skipper's idle rhythm (actors seed range 0-1)
WAVE_BACK_M = HAIL_RANGE_M  # close enough to talk is close enough to wave
SHARE_M = 3.0          # cats within a few metres of the nearest share the Skipper's attention
# Eye-frame shoulder (x starboard, z forward), metres, and inward-facing yaw, radians.
# The shortened motor arm narrows the grip sweep and leaves the unchanged bench keep-out clear.
JON_STEER_SHOULDER = (0.24, 0.985)
JON_FACE_IN = -0.2
# The daysailer's planted tiller shoulder, clear of the centreboard trunk and the side benches.
SAIL_STEER_SHOULDER = (0.30, 0.95)


def _cat_to_eye(x: float, z: float, yaw: float) -> tuple[float, float]:
    """Turn a cat-frame offset (metres) into the eye frame at `yaw` radians."""
    c, s = math.cos(yaw), math.sin(yaw)
    return x * c + z * s, -x * s + z * c


def tiller_grip_for(st: helm.Station) -> np.ndarray:
    """Where a standing `tiller` station's paw closes on the grip at zero steer, eye frame.

    The jon's grip sits at this offset from its shoulder (in the cat's own frame) and at this
    height over its floor, so every planted tiller figure reaches the same way.
    """
    grip = boatmesh.tiller_grip(0.0)
    sx, _, sz = catmesh.POSE_JOINTS["tiller"]["shoulder"]
    # The jon's offset, shoulder to grip, turned out of its inward yaw into the cat's frame.
    dx, dz = _cat_to_eye(float(grip[0]) - JON_STEER_SHOULDER[0], float(grip[2]) - JON_STEER_SHOULDER[1],
                         -JON_FACE_IN)
    shoulder = st.to_eye((sx, 0.0, sz))
    turned = st.turn((dx, 0.0, dz))
    return np.array((shoulder[0] + turned[0], st.floor + float(grip[1]) - FLOOR["jon"], shoulder[2] + turned[2]),
                    np.float32)


def station(state) -> helm.Station:
    """The Skipper's helm station aboard `state`'s boat (helm.Station), eye frame."""
    boat_id = getattr(state, "boat_id", "")
    sx, _, sz = catmesh.POSE_JOINTS["tiller"]["shoulder"]
    if boat_id in ("jon", "sail"):
        shoulder = JON_STEER_SHOULDER if boat_id == "jon" else SAIL_STEER_SHOULDER
        off_x, off_z = _cat_to_eye(sx, sz, JON_FACE_IN)
        return helm.Station("tiller", shoulder[0] - off_x, FLOOR[boat_id], shoulder[1] - off_z, JON_FACE_IN)
    if boat_id == "rowboat":
        return ROWBOAT_STATION
    if boat_id == "pontoon":
        return PONTOON_STATION
    model = getattr(state, "boat", None)
    if model is not None and not model.handcrafted:
        from .boatfamilies import station as family_station
        return family_station(model)
    return helm.Station("helm", 0.0, _floor_offset(state), 0.0)


def tiller_rig(state) -> TillerRig | None:
    """The tiller a `tiller` station steers by on `state`'s boat, or None for wheels, oars and paddles."""
    boat_id = getattr(state, "boat_id", "")
    if boat_id == "jon":
        return JON_TILLER
    if boat_id == "sail":
        return SAIL_TILLER
    model = getattr(state, "boat", None)
    if model is not None and not model.handcrafted:
        from .boatfamilies import tiller_rig as family_rig
        return family_rig(model)
    return None


def _reach_angles(steer: float, st: helm.Station | None = None, rig: TillerRig | None = None
                  ) -> tuple[float, float]:
    """Return shoulder/elbow yaw turns (radians) reaching the grip at clamped -1..1 `steer`.

    Solve the two horizontal links with the elbow outboard of the shoulder-paw line,
    rather than folded against the torso. Authored y coordinates hold the mitt just above
    the grip. Out-of-reach targets clamp to the links; geometry tests reject lost contact.
    `st` and `rig` are the boat's tiller station and tiller; the jon's by default.
    """
    joints = catmesh.POSE_JOINTS["tiller"]
    sx, _, sz = joints["shoulder"]
    ex, ey, ez = joints["elbow_l"]
    wx, wy, wz = joints["wrist_l"]
    fore_length = math.sqrt((wx - ex)**2 + (wy - ey)**2 + (wz - ez)**2)
    px = wx + (wx - ex) * 0.022 / fore_length
    pz = wz + (wz - ez) * 0.022 / fore_length
    ux, uz = ex - sx, ez - sz
    fx, fz = px - ex, pz - ez
    if st is None:
        shoulder, yaw = JON_STEER_SHOULDER, JON_FACE_IN
    else:
        at = st.to_eye((sx, 0.0, sz))
        shoulder, yaw = (float(at[0]), float(at[2])), st.yaw
    steer = min(max(float(steer), -1.0), 1.0)
    grip = boatmesh.tiller_grip(steer) if rig is None or rig == JON_TILLER else boatmesh.tiller_grip(steer, rig)
    dx, dz = float(grip[0]) - shoulder[0], float(grip[2]) - shoulder[1]
    tx, tz = _cat_to_eye(dx, dz, -yaw)
    length = math.hypot(tx, tz)
    l1, l2 = math.hypot(ux, uz), math.hypot(fx, fz)
    d = min(max(length, abs(l1 - l2) + 1e-6), l1 + l2 - 1e-6)
    alpha = math.acos(min(max((l1*l1 + d*d - l2*l2) / (2*l1*d), -1.0), 1.0))
    base = math.atan2(tx, tz)
    # On the left arm, the -alpha branch opens the elbow away from the torso.
    bearing = base - alpha
    rx, rz = l1 * math.sin(bearing), l1 * math.cos(bearing)
    reach = bearing - math.atan2(ux, uz)
    fore = math.atan2(d * tx / length - rx, d * tz / length - rz) - math.atan2(fx, fz) - reach
    return (reach + math.pi) % math.tau - math.pi, (fore + math.pi) % math.tau - math.pi


class SkipperFigure:
    """The Skipper's rig in the player's boat, re-placed every frame from the boat camera.

    Holds one Actor (with its meshes) per look; a changed look in the save builds a
    new one, the old meshes going with it.
    """

    def __init__(self):
        self.actor: actors.Actor | None = None
        self._key = None

    def place(self, state, boat_cam) -> actors.Actor:
        """The Skipper's actor at the helm of `state`'s boat as `boat_cam` (the eye camera) sees it.

        The figure takes the boat's station (`station`): its pose, its feet or seat, and its
        facing. The jon's shoulder stays at JON_STEER_SHOULDER, yawed inward by JON_FACE_IN;
        on tiller boats only the left arm follows steer (`params`).

        Args:
            state: The live sim state (look, boat, steer).
            boat_cam: The ordinary boat camera (`cam.boat` of a chase or staged camera).

        Returns:
            The figure's Actor, its x, y, z and yaw set for this frame.
        """
        look = skipperlook.saved(state)
        st = station(state)
        appearance = skipperlook.appearance(look, st.pose)
        key = json.dumps(appearance, sort_keys=True)
        if key != self._key:
            self.actor = actors.Actor("skipper", look["name"], 0.0, 0.0, 0.0, 0.0, None, {}, [], SEED,
                                      appearance=appearance)
            self._key = key
        foot = boat_cam.eye_to_world(np.array([st.x, st.floor, st.z], np.float32))
        forward = np.asarray(boat_cam.forward, np.float32)
        actor = self.actor
        actor.x, actor.y, actor.z = (float(v) for v in foot)
        actor.yaw = math.atan2(float(forward[0]), float(forward[2])) + st.yaw
        return actor

    def params(self, state, reduced_motion: bool) -> dict:
        """This frame's pose_state for the placed figure: helm steering, a look at cats, and a wave back.

        `params` passes steer to pose_state for every boat; pose_state applies it only to the helm pose (where
        the wheel swings and body leans). The jon instead solves its independent left-arm reach
        without moving the body. Its occasional look back and tail wave (`idle`) yield to
        steering and to the wave.

        The look target is a softmin over the cats' directions rather than the nearest cat,
        so the head turns smoothly when two cats trade places instead of snapping between them.

        Args:
            state: The live sim state (npcs, lake, speed, steer, anim).
            reduced_motion: Passed to pose_state: clock-driven motion holds still.

        Returns:
            The pose_state dict for `self.actor` (call `place` first).
        """
        actor = self.actor
        lake = getattr(state, "lake_id", None)
        near = []
        for npc in getattr(state, "npcs", ()) or ():
            anchor = npc.anchor
            if getattr(anchor, "lake_id", lake) != lake:
                continue
            dx, dz = anchor.x - actor.x, anchor.z - actor.z
            near.append((dx, dz, math.hypot(dx, dz)))
        target, distance = None, math.inf
        attention = 0.0
        if near:
            distance = min(d for _, _, d in near)
            vx = vz = 0.0
            weight_sum = 0.0
            for dx, dz, d in near:
                if d > 1e-6:
                    w = math.exp(-(d - distance) / SHARE_M)
                    vx, vz = vx + w * dx / d, vz + w * dz / d
                    weight_sum += w
            norm = math.hypot(vx, vz)
            attention = min(norm / weight_sum, 1.0) if weight_sum else 0.0
            if norm > 1e-6:
                dx, dz = vx / norm, vz / norm
            else:
                # Opposing cats cancel to the forward direction; attention fades to zero.
                dx, dz = math.sin(actor.yaw), math.cos(actor.yaw)
            reach = max(distance, 1.0)
            target = (actor.x + dx * reach, actor.z + dz * reach)
        slow = 1.0 - catmotion.smoother((abs(float(getattr(state, "speed", 0.0))) - 0.5 * HAIL_SPEED_MPS)
                                        / (0.5 * HAIL_SPEED_MPS))
        wave = (1.0 - catmotion.smoother((distance - (WAVE_BACK_M - 6.0)) / 6.0)) * slow if target else 0.0
        steer = float(getattr(state, "steer", 0.0))
        st = station(state)
        reach, reach_fore = _reach_angles(steer, st, tiller_rig(state)) if st.pose == "tiller" else (0.0, 0.0)
        return actors.pose_state(actor, *(target or (None, None)), float(getattr(state, "anim", 0.0)), reduced_motion,
                                 gesture=wave, steer=steer, attention=attention, idle=True,
                                 reach=reach, reach_fore=reach_fore)


# --- The creator's preview card -------------------------------------------------

PREVIEW_FRAME = (np.array([0.0, 0.50], np.float32), 1.30)  # centre (m) and span (m): a helm cat, ears to toes
PREVIEW_PITCH = 0.12
SPIN = 0.35            # rad/s the card turns on its own (not with reduced motion)
HELLO_S = 2.4          # a wave after each change, this long


def hello(since_change: float) -> float:
    """0-1 wave weight `since_change` seconds after the player changed something."""
    s = float(since_change)
    return catmotion.smooth(s / 0.35) * (1.0 - catmotion.smooth((s - (HELLO_S - 0.6)) / 0.6))


_preview_cache: dict = {}


def preview(look: dict, clock: float, turn: float, side: int, reduced_motion: bool,
            since_change: float = 99.0) -> np.ndarray:
    """The creator's live card: the look on the real rig, animated and turning.

    Args:
        look: A Skipper look (skipperlook), normalized or a draft.
        clock: UI seconds since the creator opened: drives idle life and the spin.
        turn: Extra yaw (radians) the player turned the card by.
        side: The card's width and height in pixels.
        reduced_motion: Hold the cat still and stop the spin (turning by hand still works).
        since_change: Seconds since the last change, for the hello wave.

    Returns:
        (side, side, 3) uint8 RGB: paper, the inked cat and the portrait border.
        Frames are memoized at 20 per second, so a 60 Hz menu re-renders a third of them.
    """
    appearance = skipperlook.appearance(skipperlook.normalize({"skipper": look}), "helm")
    t = 0.0 if reduced_motion else float(clock)
    yaw = float(turn) + (0.0 if reduced_motion else SPIN * t) + 0.5
    wave = 0.0 if reduced_motion else hello(since_change)
    key = (json.dumps(appearance, sort_keys=True), int(side), bool(reduced_motion), round(t * 20.0), round(yaw * 40.0),
           round(wave * 20.0))
    if key in _preview_cache:
        return _preview_cache[key]
    actor = actors.Actor("skipper", appearance["breed"], 0.0, 0.0, 0.0, 0.0, None, {}, [], SEED,
                         appearance=appearance)
    mesh = actor.mesh(catmesh.LOD0)
    # The cat looks at the viewer as the card turns (the camera sits at (sin yaw, cos yaw)).
    params = actors.pose_state(actor, math.sin(yaw) * 3.0, math.cos(yaw) * 3.0, t, reduced_motion, gesture=wave)
    posed = actors.animate(mesh, params)
    image, covered = catart.rasterize(mesh, {}, side, side, yaw=yaw, pitch=PREVIEW_PITCH, frame=PREVIEW_FRAME,
                                      posed=posed)
    catart.ink_outline(image, covered)
    card = (np.clip(image, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    catart._border(card)
    _preview_cache.clear()  # one frame is all the menu ever needs back
    _preview_cache[key] = card
    return card
