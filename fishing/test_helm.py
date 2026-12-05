"""Helm stations: where the Skipper works every boat, and the controls built where its paws are."""

import math
import unittest
from types import SimpleNamespace

import numpy as np

from . import boatfamilies, boatmesh, catmesh, helm, skipperview
from .boat import BOATS

GENERATED = [model for model in BOATS.values() if not model.handcrafted]
BYTES_PER_QUAD = 6 * 10 * 4  # six vertices of position, normal, colour and material (glrender._pack_faces)


def _state(model, **fields):
    state = SimpleNamespace(boat=model, boat_id=model.id, look_paint={"hull": "aluminum", "deck": "aluminum",
                                                                     "motor": "black"},
                            steer=0.0, sail_raised=False, light=False, game_minutes=600.0, minute_acc=0.0,
                            yaw=0.0, anim=0.0, rowboat_trolling_motor=False)
    for key, value in fields.items():
        setattr(state, key, value)
    return state


_WORLD = None


def _faces(model, figure=True, **fields):
    """The player's boat as both renderers build it (SoftwareRenderer._boat_faces), eye frame."""
    global _WORLD
    from .sim import State
    from .software import SoftwareRenderer
    from .world import World
    if _WORLD is None:
        _WORLD = World("briar")
    state = State.new(_WORLD, seed=7)
    state.boat_id = model.id
    for key, value in fields.items():
        setattr(state, key, value)
    return SoftwareRenderer.__new__(SoftwareRenderer)._boat_faces(state, figure)


def _points(faces):
    return np.concatenate([face.pts for face in faces]).astype(np.float64)


def _near(points, target, radius):
    return int(np.sum(np.linalg.norm(points - np.asarray(target, np.float64), axis=1) < radius))


def _rods_near(faces, target, radius):
    """How many faces have a long edge (a rod's side) passing within `radius` of `target`."""
    target = np.asarray(target, np.float64)
    count = 0
    for face in faces:
        pts = face.pts.astype(np.float64)
        for a, b in ((pts[0], pts[1]), (pts[3], pts[2])):
            d = b - a
            t = min(max(float((target - a) @ d / max(float(d @ d), 1e-12)), 0.0), 1.0)
            if np.linalg.norm(a + d * t - target) < radius:
                count += 1
                break
    return count


class Stations(unittest.TestCase):
    def test_every_boat_has_a_station_inside_its_hull_with_a_known_pose(self):
        for model in BOATS.values():
            st = skipperview.station(_state(model))
            with self.subTest(boat=model.id):
                self.assertIn(st.pose, helm.STATION_POSES)
                self.assertLess(abs(st.x), model.half_beam)
                self.assertGreater(st.z, model.stern)
                self.assertLess(st.z, model.bow)
                self.assertGreater(st.floor, -model.eye_height)
                self.assertLess(st.floor, 0.0)

    def test_the_jon_keeps_its_planted_tiller_station(self):
        st = skipperview.station(_state(BOATS["jon"]))
        np.testing.assert_allclose(skipperview.tiller_grip_for(st), boatmesh.tiller_grip(0.0), atol=1e-6)
        self.assertEqual((st.pose, st.yaw), ("tiller", skipperview.JON_FACE_IN))

    def test_wheel_paws_ride_the_rim_built_at_each_helm(self):
        for model in BOATS.values():
            st = skipperview.station(_state(model))
            if st.pose != "helm":
                continue
            hub, axis, radius = helm.wheel(st)
            points = _points(_faces(model))
            along = (points - hub) @ axis
            across = np.linalg.norm((points - hub) - np.outer(along, axis), axis=1)
            rim = np.sum((np.abs(across - radius) < 0.02) & (np.abs(along) < 0.03))
            with self.subTest(boat=model.id):
                self.assertGreater(rim, 24, "a wheel rim is built round the hub")
                for paw in helm.paws(st):
                    offset = paw - hub
                    height = float(offset @ axis)
                    self.assertAlmostEqual(float(np.linalg.norm(offset - axis * height)), radius, places=4)
                    self.assertLess(abs(height), 0.05)

    def test_tiller_grips_sit_where_the_planted_paw_closes_and_stay_within_reach(self):
        joints = catmesh.POSE_JOINTS["tiller"]
        shoulder = np.asarray(joints["shoulder"], np.float64)
        elbow, wrist = np.asarray(joints["elbow_l"], np.float64), np.asarray(joints["wrist_l"], np.float64)
        paw = helm.paw_centre("tiller", 1)
        upper = math.hypot(*(elbow - shoulder)[[0, 2]])
        fore = math.hypot(*(paw - elbow)[[0, 2]])
        del wrist
        for model in BOATS.values():
            state = _state(model)
            st = skipperview.station(state)
            if st.pose != "tiller":
                continue
            rig = skipperview.tiller_rig(state)
            at = st.to_eye(shoulder)
            with self.subTest(boat=model.id):
                self.assertIsNotNone(rig)
                np.testing.assert_allclose(boatmesh.tiller_grip(0.0, rig), skipperview.tiller_grip_for(st), atol=1e-4)
                for steer in np.linspace(-1.0, 1.0, 9):
                    grip = boatmesh.tiller_grip(float(steer), rig)
                    reach = math.hypot(float(grip[0] - at[0]), float(grip[2] - at[2]))
                    self.assertLess(reach, upper + fore)
                    self.assertGreater(reach, abs(upper - fore))
                    # The same tiller the paw reaches is built into the boat at this steer.
                    built = _points(_faces(model, steer=float(steer)))
                    for face in boatmesh.tiller_faces(float(steer), (0.1, 0.1, 0.1), rig):
                        self.assertTrue(all(_near(built, p, 1e-4) for p in face.pts), "a tiller face is missing")

    def test_oars_run_from_the_rowing_paws_through_the_locks_to_the_water(self):
        for model in BOATS.values():
            st = skipperview.station(_state(model))
            if st.pose != "row":
                continue
            faces = _faces(model)
            points = _points(faces)
            water = -model.eye_height
            with self.subTest(boat=model.id):
                for side in (-1, 1):
                    grip = helm.oar_grip(st, side)
                    self.assertGreater(_rods_near(faces, grip, 0.03), 4, "an oar handle runs through the paw")
                    outboard = points[points[:, 0] * side > model.half_beam + 0.4]
                    self.assertTrue(len(outboard), "an oar reaches out past the gunwale")
                    self.assertLess(float(outboard[:, 1].min()), water + 0.12, "the blade reaches the water")

    def test_the_rowboat_motor_takes_the_starboard_paw_and_ships_that_oar(self):
        model = BOATS["rowboat"]
        st = skipperview.station(_state(model))
        faces = _faces(model, rowboat_trolling_motor=True)
        points = _points(faces)
        self.assertGreater(_rods_near(faces, helm.oar_grip(st, 1), 0.04), 4)
        self.assertFalse(np.any(points[:, 0] > model.half_beam + 0.4), "the starboard oar is shipped inboard")
        self.assertTrue(np.any(points[:, 0] < -model.half_beam - 0.4), "the port oar is still out")

    def test_the_paddle_passes_through_both_paws_and_clears_the_gunwale(self):
        for model in GENERATED:
            st = boatfamilies.station(model)
            if st.pose != "paddle":
                continue
            hull = boatfamilies._Hull(model, boatfamilies.SPECS[model.id])
            top, axis = helm.paddle_line(st)
            starboard, _port = helm.paws(st)
            rim = boatfamilies._raft_top(model) if model.id == "log_raft" else hull.at(st.z)[1]
            crossing = top + axis * float((rim - top[1]) / axis[1])
            faces = _faces(model)
            points = _points(faces)
            with self.subTest(boat=model.id):
                offset = starboard - top
                self.assertLess(float(np.linalg.norm(offset - axis * float(offset @ axis))), 1e-4)
                self.assertGreater(float(crossing[0]), hull.width((st.z - model.stern) / model.length))
                self.assertGreater(_rods_near(faces, starboard, 0.03), 4)
                self.assertLess(float(points[:, 1].min()), -model.eye_height, "the blade dips in the water")

    def test_first_person_and_npc_boats_leave_the_held_paddle_and_oars_out(self):
        for model in GENERATED:
            st = boatfamilies.station(model)
            if st.pose not in ("row", "paddle"):
                continue
            paws = helm.paws(st)
            for figure, lean in ((False, False), (False, True)):
                faces = boatfamilies.family_faces(_state(model), figure=figure, lean=lean)
                with self.subTest(boat=model.id, lean=lean):
                    for paw in paws:
                        self.assertEqual(_rods_near(faces, paw, 0.02), 0, "nothing is held without the figure")

    def test_npc_boats_fit_their_gpu_slot(self):
        from .glrender import CAT_BOAT_BYTES
        for model in GENERATED:
            with self.subTest(boat=model.id):
                faces = boatfamilies.npc_faces(model.id, 0.0, 0.0, 0.0)
                self.assertLessEqual(len(faces) * BYTES_PER_QUAD, CAT_BOAT_BYTES)

    def test_npcs_at_the_helm_stand_at_the_station_and_others_take_a_seat(self):
        for model in GENERATED:
            st = boatfamilies.station(model)
            helm_spot = boatfamilies.seat(model, "helm")
            sitting = boatfamilies.seat(model, "sit_fish")
            with self.subTest(boat=model.id):
                if st.pose in ("helm", "tiller"):
                    self.assertEqual(helm_spot, (st.x, st.floor, st.z))
                    self.assertNotEqual(sitting, helm_spot)
                else:
                    # A cat that would stand at the oars or paddle stands clear of the seat instead.
                    self.assertNotEqual(helm_spot, (st.x, st.floor, st.z))
                    self.assertLessEqual(helm_spot[1], st.floor)
                self.assertGreater(sitting[1], -model.eye_height)


class ClosedHulls(unittest.TestCase):
    def transom_area(self, faces, z, x_limit):
        area = 0.0
        for face in faces:
            centre = face.pts.mean(axis=0)
            if face.normal[2] < -0.9 and abs(centre[2] - z) < 0.02 and abs(centre[0]) < x_limit:
                a, b, c, d = face.pts.astype(np.float64)
                area += 0.5 * np.linalg.norm(np.cross(c - a, d - b))
        return area

    def test_generated_monohulls_close_their_transoms_to_the_bottom(self):
        for model in GENERATED:
            spec = boatfamilies.SPECS[model.id]
            if spec.stern_width == 0.0 or model.family == "pontoon" or model.id in ("log_raft", "steam_barge"):
                continue
            hull = boatfamilies._Hull(model, spec)
            w, g, cy = hull.width(0.0), hull.gunwale(0.0), hull.chine_y(0.0)
            expected = (w + w * spec.bottom) * (g - cy)
            area = self.transom_area(_faces(model, figure=False), model.stern, w + 0.05)
            with self.subTest(boat=model.id):
                self.assertGreater(area, expected * 0.95)

    def test_generated_hulls_keep_floor_and_furniture_inside_their_sides(self):
        for model in GENERATED:
            spec = boatfamilies.SPECS[model.id]
            if model.family == "pontoon" or model.id in ("log_raft", "steam_barge"):
                continue
            hull = boatfamilies._Hull(model, spec)
            faces = boatfamilies.family_faces(_state(model))
            water = -model.eye_height
            with self.subTest(boat=model.id):
                for face in faces:
                    for x, y, z in face.pts.astype(np.float64):
                        t = (z - model.stern) / model.length
                        # Below the waterline only the hull and the running gear may stand outside it.
                        if y > water + 0.02 or not 0.08 < t < 0.9 or y < hull.keel_y(t):
                            continue
                        self.assertLessEqual(abs(x), hull.side_x(t, y) + 0.03, f"{face.color} pokes out at {x, y, z}")

    def test_the_rowboat_and_daysailer_close_their_sterns(self):
        for boat_id, width in (("rowboat", 0.44), ("sail", BOATS["sail"].half_beam)):
            model = BOATS[boat_id]
            with self.subTest(boat=boat_id):
                self.assertGreater(self.transom_area(_faces(model, figure=False), model.stern if boat_id == "sail"
                                                     else -1.34, width + 0.05), 0.6)


if __name__ == "__main__":
    unittest.main()
