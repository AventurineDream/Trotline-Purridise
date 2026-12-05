"""Where the Skipper works each boat, and where its paws meet the boat's controls.

A `Station` is the Skipper's place aboard: the pose it takes (standing at a wheel,
standing at a tiller, sitting at the oars or sitting with a paddle), where its feet or
seat rest in the eye frame, and which way it faces. The boat meshes build their wheels,
oar handles and paddles at the paws this module reports, the third-person figure
(skipperview) stands at the station, and the first-person paws (skipper) hold the same
controls, so the three cannot drift apart.

Eye frame: x to starboard, y up, z toward the bow, metres; the eye is the origin. The
cat frame is the rig's (catmesh.POSE_JOINTS at size 1): +x is the cat's "l" side, which
is starboard when the cat faces the bow.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import catmesh

# Poses the Skipper takes aboard. "tiller" keeps the jon's planted reach (skipperview);
# "row" and "paddle" sit on a thwart or seat.
STATION_POSES = ("helm", "tiller", "row", "paddle")
# The paw's centre sits this far past the wrist along the forearm (catmesh.build).
PAW_REACH = 0.022


@dataclass(frozen=True)
class Station:
    """The Skipper's place aboard, in the eye frame.

    Attributes:
        pose: One of STATION_POSES.
        x, floor, z: Where the cat frame's origin rests: the feet of a standing pose, the
            seat under a sitting one. Metres.
        yaw: The cat's turn from facing the bow, radians; positive turns its nose to starboard.
    """

    pose: str
    x: float
    floor: float
    z: float
    yaw: float = 0.0

    def to_eye(self, point) -> np.ndarray:
        """A cat-frame point (metres at size 1) in the eye frame."""
        px, py, pz = (float(v) for v in point)
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        return np.array((self.x + px * c + pz * s, self.floor + py, self.z - px * s + pz * c), np.float32)

    def turn(self, direction) -> np.ndarray:
        """A cat-frame direction in the eye frame."""
        dx, dy, dz = (float(v) for v in direction)
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        return np.array((dx * c + dz * s, dy, -dx * s + dz * c), np.float32)


def paw_centre(pose: str, side: int) -> np.ndarray:
    """The centre of one paw in the cat frame: side +1 is the "l" (starboard) paw, -1 the other."""
    j = catmesh.POSE_JOINTS[pose]
    elbow = np.asarray(j["elbow_l" if side > 0 else "elbow_r"], np.float32)
    wrist = np.asarray(j["wrist_l" if side > 0 else "wrist_r"], np.float32)
    direction = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    return wrist + direction * PAW_REACH


def paws(station: Station) -> tuple[np.ndarray, np.ndarray]:
    """(starboard paw, port paw) centres in the eye frame for the station's own pose."""
    return station.to_eye(paw_centre(station.pose, 1)), station.to_eye(paw_centre(station.pose, -1))


def wheel(station: Station) -> tuple[np.ndarray, np.ndarray, float]:
    """The helm wheel the standing paws hold: (hub, unit axis toward the bow, rim radius), eye frame.

    The hub and axis are the helm pose's own (catmesh "prop"), about which the rig turns the arms
    as it steers, so the paws slide round this rim and never leave it.
    """
    j = catmesh.POSE_JOINTS["helm"]
    hub_c = np.asarray(j["prop"][0], np.float32)
    axis_c = np.asarray(j["prop"][1], np.float32)
    axis_c = axis_c / np.linalg.norm(axis_c)
    paw = paw_centre("helm", 1) - hub_c
    radius = float(np.linalg.norm(paw - axis_c * float(paw @ axis_c)))
    return station.to_eye(hub_c), station.turn(axis_c), radius


def paddle_line(station: Station) -> tuple[np.ndarray, np.ndarray]:
    """(top paw, unit direction down the shaft) for the paddle the sitting paws hold, eye frame.

    The shaft runs through both paws: the port paw high on the grip, the starboard paw low,
    and on down to starboard into the water.
    """
    high = station.to_eye(paw_centre("paddle", -1))
    low = station.to_eye(paw_centre("paddle", 1))
    direction = (low - high) / np.linalg.norm(low - high)
    return high, direction


def oar_grip(station: Station, side: int) -> np.ndarray:
    """Where the oar handle on `side` (+1 starboard) passes through the rowing paw, eye frame."""
    return station.to_eye(paw_centre("row", side))
