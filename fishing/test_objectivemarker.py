"""The objective marker and the Units setting: feet or metres over the tracked quest's places.

Plays Pip & Pebble's scouting step through the real session and checks the marker
hovers over each reed-edge stake with the distance in the chosen units, pins places
off screen to the side they lie on, drops a place once Bot has scouted it, and follows
the quest back to its giver when it is ready. The Units setting also switches the
HUD's speed and depth, Bot's depth line and the book.
"""

from __future__ import annotations

import math
import unittest

import numpy as np

from . import objectivemarker, questmarks, units
from .lakes import place
from .render import Renderer
from . import test_prologue
from .test_story import StoryPlay
from .platform import Text
from .ui import QUEST_GOLD, UI, UIState


class UnitText(unittest.TestCase):
    def test_distances_read_in_feet_or_metres(self):
        self.assertEqual(units.distance(10.0, "imperial"), "33 ft")
        self.assertEqual(units.distance(64.0, "imperial"), "210 ft")  # rounded to 5 past 100
        self.assertEqual(units.distance(400.0, "imperial"), "1,310 ft")
        self.assertEqual(units.distance(64.4, "metric"), "64 m")
        self.assertEqual(units.distance(1240.0, "metric"), "1.2 km")
        self.assertEqual(units.distance(-3.0, "metric"), "0 m")

    def test_depths_read_in_feet_or_metres(self):
        self.assertEqual(units.depth(3.0, "imperial"), "10 ft")
        self.assertEqual(units.depth(3.0, "metric"), "3.0 m")
        self.assertEqual(units.depth(12.4, "metric", upper=True), "12 M")
        self.assertEqual(units.depth_range(1.8, 6.1, "metric"), "2–6 m")
        self.assertEqual(units.depth_range(1.8, 6.1, "imperial"), "6–20 ft")

    def test_an_unknown_choice_reads_as_feet(self):
        self.assertEqual(units.units({"units": "furlongs"}), "imperial")
        self.assertEqual(units.units(None), "imperial")
        self.assertEqual(units.cycle("imperial"), "metric")
        self.assertEqual(units.cycle("metric", -1), "imperial")


class MarkerPlay(StoryPlay):
    def setUp(self):
        super().setUp()
        self.renderer = Renderer(self.world, 320, 180, software=True)
        self.addCleanup(self.renderer.close)
        text = Text()
        self.addCleanup(text.close)
        self.painter = UI(text, self.world)

    def look_at(self, x, z, back=50.0, offset=0.0):
        """Put the boat `back` m from (x, z), outside its place and nearer it than any other
        marked place, bow on it (turned `offset` radians away)."""
        s = self.state
        others = [(m.x, m.z) for m in objectivemarker.targets(s, self.world, self.content)
                  if math.hypot(m.x - x, m.z - z) > 1.0]
        for d in (back, back * 0.8, back * 0.65):
            for spin in np.linspace(0.0, math.tau, 48, endpoint=False):
                bx, bz = x - math.sin(spin) * d, z - math.cos(spin) * d
                if self.world.navigable(bx, bz) and all(
                        math.hypot(ox - bx, oz - bz) > d + 10.0 for ox, oz in others):
                    s.x, s.z = bx, bz
                    s.yaw = math.atan2(x - bx, z - bz) + offset
                    return
        self.fail(f"no open water near ({x:.0f}, {z:.0f})")

    def frame(self):
        cam = self.renderer.camera_for(self.state)
        frame = np.zeros((720, 1280, 3), np.uint8)
        drawn = objectivemarker.draw(self.painter, frame, self.state, self.world,
                                     self.content, cam)
        return frame, drawn, cam

    def gold_near(self, frame, x, y, r=12):
        h, w = frame.shape[:2]
        patch = frame[max(0, int(y) - r):min(h, int(y) + r), max(0, int(x) - r):min(w, int(x) + r)]
        return int(np.count_nonzero(np.all(patch == objectivemarker.GOLD, axis=2)))


class ObjectiveMarker(MarkerPlay):
    def test_the_three_reed_stakes_each_get_a_marker_with_their_distance(self):
        self.play_chapter_one_meet()
        found = objectivemarker.targets(self.state, self.world, self.content)
        self.assertEqual(sorted(m.label for m in found), ["Reed edge 1", "Reed edge 2", "Reed edge 3"])
        distances = [objectivemarker.distance_to(self.state, m) for m in found]
        self.assertEqual(distances, sorted(distances), "nearest first")
        row = place("briar:reed_edge_2")[1]
        self.look_at(row["x"], row["z"])
        frame, drawn, cam = self.frame()
        self.assertTrue(drawn)
        nearest = objectivemarker.targets(self.state, self.world, self.content)[0]
        self.assertEqual(nearest.label, "Reed edge 2")
        x, y, label = drawn[0]
        hit = cam.project_world(row["x"], objectivemarker.HOVER_M, row["z"])
        self.assertIsNotNone(hit)
        self.assertLess(abs(x - hit[0] * 1280 / cam.w), 3)
        self.assertLess(abs(y - hit[1] * 720 / cam.h), 3)
        self.assertGreater(self.gold_near(frame, x, y), 20)
        self.assertTrue(label.endswith(" ft"), label)
        metres = objectivemarker.distance_to(self.state, nearest)
        self.assertEqual(label, units.distance(metres, "imperial"))

    def test_metric_reads_the_same_distance_in_metres(self):
        self.play_chapter_one_meet()
        row = place("briar:reed_edge_1")[1]
        self.look_at(row["x"], row["z"])
        self.state.v2["settings"]["units"] = "metric"
        _frame, drawn, _cam = self.frame()
        nearest = objectivemarker.targets(self.state, self.world, self.content)[0]
        self.assertEqual(drawn[0][2], units.distance(objectivemarker.distance_to(self.state, nearest), "metric"))
        self.assertTrue(drawn[0][2].endswith(" m"))

    def test_a_place_behind_is_pinned_to_the_side_to_turn_to(self):
        self.play_chapter_one_meet()
        row = place("briar:reed_edge_2")[1]
        for offset, side in ((math.pi * 0.75, "left"), (-math.pi * 0.75, "right")):
            with self.subTest(side=side):
                self.look_at(row["x"], row["z"], offset=offset)
                frame, drawn, _cam = self.frame()
                nearest = objectivemarker.targets(self.state, self.world, self.content)[0]
                x, y, _label = next(d for d in drawn if d[2] == objectivemarker.distance_label(self.state, nearest))
                if side == "left":
                    self.assertLess(x, 1280 * 0.1)
                else:
                    self.assertGreater(x, 1280 * 0.9)
                top, bottom = (720 * f for f in objectivemarker.EDGE_BAND)
                self.assertTrue(top <= y <= bottom, y)  # clear of the HUD panels
                self.assertGreater(self.gold_near(frame, x, y), 20)

    def test_pinned_markers_on_one_side_do_not_overlap(self):
        self.play_chapter_one_meet()
        row = place("briar:reed_edge_2")[1]
        self.look_at(row["x"], row["z"], offset=math.pi)
        _frame, drawn, _cam = self.frame()
        by_side = {}
        for x, y, _label in drawn:
            if 0.1 * 1280 < x < 0.9 * 1280:
                continue  # in view, not pinned
            by_side.setdefault(x < 640, []).append(y)
        self.assertTrue(by_side)
        for ys in by_side.values():
            ys.sort()
            for a, b in zip(ys, ys[1:]):
                self.assertGreater(b - a, 30)

    def test_a_scouted_stake_loses_its_marker(self):
        self.play_chapter_one_meet()
        row = place("briar:reed_edge_3")[1]
        before = {m.label for m in objectivemarker.targets(self.state, self.world, self.content)}
        self.assertIn("Reed edge 3", before)
        self.scout(row["x"], row["z"])
        after = {m.label for m in objectivemarker.targets(self.state, self.world, self.content)}
        self.assertEqual(after, before - {"Reed edge 3"})

    def scout(self, x, z):
        """Bot finishes a scout at (x, z) and delivers his report."""
        self.emit(type="bot.scout_complete", zone_id="briar:reeds", depth_class="middling",
                  report_delivered=True, x=x, z=z)

    def test_a_ready_quest_points_back_to_its_giver(self):
        self.play_chapter_one_meet()
        for ref in ("briar:reed_edge_1", "briar:reed_edge_2", "briar:reed_edge_3"):
            row = place(ref)[1]
            self.scout(row["x"], row["z"])
        self.assertEqual(self.status("story_c1_s2"), "ready")
        found = objectivemarker.targets(self.state, self.world, self.content)
        self.assertEqual(len(found), 1)
        self.assertIn(found[0].kind, ("cat", "landing"))

    def test_a_marker_under_a_hud_panel_slides_below_it(self):
        self.play_chapter_one_meet()
        row = place("briar:reed_edge_2")[1]
        self.look_at(row["x"], row["z"])
        _frame, drawn, _cam = self.frame()
        x, y, label = drawn[0]
        panel = (int(x) - 100, int(y) - 40, 200, 80)
        self.painter._last_hud_rects = [panel]
        frame, moved, _cam = self.frame()
        mx, my, _label = next(d for d in moved if d[2] == label)
        self.assertEqual(mx, x)
        self.assertGreater(my, panel[1] + panel[3])
        self.assertGreater(self.gold_near(frame, mx, my), 20)

    def test_inside_a_place_it_reads_here(self):
        self.play_chapter_one_meet()
        mark = objectivemarker.targets(self.state, self.world, self.content)[0]
        self.state.x, self.state.z = mark.x, mark.z
        self.assertEqual(objectivemarker.distance_label(self.state, mark), "here")

    def test_the_setting_turns_it_off(self):
        self.play_chapter_one_meet()
        row = place("briar:reed_edge_2")[1]
        self.look_at(row["x"], row["z"])
        self.state.v2["settings"]["objective_marker"] = False
        frame, drawn, _cam = self.frame()
        self.assertEqual(drawn, [])
        self.assertFalse(frame.any())

    def test_no_quest_no_marker(self):
        for progress in self.state.narrative.quests.values():
            if progress.status in ("active", "ready"):
                progress.status = "completed"
        frame, drawn, _cam = self.frame()
        self.assertEqual(drawn, [])

    def test_play_draws_it_under_the_hud_and_settings_rows_change_it(self):
        self.play_chapter_one_meet()
        row = place("briar:reed_edge_2")[1]
        self.look_at(row["x"], row["z"])
        cam = self.renderer.camera_for(self.state)
        frame = np.zeros((720, 1280, 3), np.uint8)
        self.painter.draw(frame, self.state, UIState(mode="play"), cam)
        hit = cam.project_world(row["x"], objectivemarker.HOVER_M, row["z"])
        self.assertGreater(self.gold_near(frame, hit[0] * 1280 / cam.w, hit[1] * 720 / cam.h), 20)
        settings = self.state.v2["settings"]
        self.session._adjust_setting(15, 1)
        self.assertEqual(settings["units"], "metric")
        self.session._adjust_setting(16, 1)
        self.assertFalse(settings["objective_marker"])
        self.session._adjust_setting(16, 1)
        self.assertTrue(settings["objective_marker"])


class UnitsEverywhere(MarkerPlay):
    def test_the_hud_reads_speed_and_depth_in_the_chosen_units(self):
        texts = []
        ui = self.painter
        original = ui._text
        ui._text = lambda frame, label, *a, **k: (texts.append(label), original(frame, label, *a, **k))[1]
        self.state.finder = True
        self.state.set_anchored(False)
        for choice, speed, depth in (("imperial", " MPH", " FT"), ("metric", " KM/H", " M")):
            with self.subTest(units=choice):
                texts.clear()
                self.state.v2["settings"]["units"] = choice
                ui.draw(np.zeros((720, 1280, 3), np.uint8), self.state, UIState(mode="play"))
                navigation = next(t for t in texts if "  /  " in t and speed in t)
                self.assertTrue(navigation.endswith(depth), navigation)

    def test_bot_reads_the_depth_in_the_chosen_units(self):
        from .bot import _report
        s = self.state
        s.finder = True
        s.bot_x, s.bot_z = s.x + 60.0, s.z
        for x in np.linspace(-200, 200, 41):
            if self.world.navigable(x, s.z - 120.0) and self.world.zone_at(x, s.z - 120.0) != "landing":
                s.bot_x, s.bot_z = float(x), s.z - 120.0
                break
        s.v2["settings"]["units"] = "metric"
        self.assertRegex(_report(s, self.world), r"\d(\.\d)? m")
        s.v2["settings"]["units"] = "imperial"
        self.assertRegex(_report(s, self.world), r"\d+ ft")

    def test_questmarks_are_the_markers_source(self):
        self.play_chapter_one_meet()
        pending = [m for m in questmarks.marks(self.state, self.world, self.content) if m.next and not m.done]
        self.assertEqual({m.label for m in pending},
                         {m.label for m in objectivemarker.targets(self.state, self.world, self.content)})


if __name__ == "__main__":
    unittest.main()


class FirstLineHasNoMarker(unittest.TestCase):
    """Her Old Boat: "set a trotline anywhere near the landing" points nowhere.

    Plays a real new morning to the first quest, as test_prologue does. Its place is the
    landing_edge ring around the slip, which the boat starts in the middle of, and its
    centre is where Grandmother Whiskers sits: no diamond may stand over her for it.
    """

    _p = test_prologue.Prologue  # borrowed helpers; the class itself is not imported to run
    setUp, press, new_morning, read = _p.setUp, _p.press, _p.new_morning, _p.read
    status, set_first_line = _p.status, _p.set_first_line

    def start_first_quest(self):
        self.new_morning()
        self.read()
        self.assertEqual(self.status("story_c0_s1"), "active")
        self.ring = next(m for m in questmarks.marks(self.state, self.world, self.content)
                         if m.quest_id == "story_c0_s1")
        self.assertTrue(self.ring.around)

    def draw(self):
        renderer = Renderer(self.world, 320, 180, software=True)
        self.addCleanup(renderer.close)
        text = Text()
        self.addCleanup(text.close)
        frame = np.zeros((720, 1280, 3), np.uint8)
        return frame, objectivemarker.draw(UI(text, self.world), frame, self.state, self.world,
                                           self.content, renderer.camera_for(self.state))

    def test_no_marker_at_the_landing_when_the_quest_is_accepted(self):
        self.start_first_quest()
        self.assertEqual(objectivemarker.targets(self.state, self.world, self.content), [])
        frame, drawn = self.draw()
        self.assertEqual(drawn, [])
        self.assertFalse(np.all(frame == objectivemarker.GOLD, axis=2).any())

    def test_no_marker_anywhere_a_line_would_count(self):
        self.start_first_quest()
        for distance in (20.0, 60.0, 100.0, 149.0):
            for angle in np.linspace(0.0, math.tau, 12, endpoint=False):
                self.state.x = self.ring.x + math.sin(angle) * distance
                self.state.z = self.ring.z + math.cos(angle) * distance
                self.assertEqual(objectivemarker.targets(self.state, self.world, self.content), [])

    def test_out_beyond_the_ring_the_marker_points_back_to_its_edge_not_to_grandmother(self):
        self.start_first_quest()
        gran = next(n for n in self.state.npcs if n.id == "grandmother_whiskers")
        for angle in np.linspace(0.0, math.tau, 24, endpoint=False):
            x = self.ring.x + math.sin(angle) * 260.0
            z = self.ring.z + math.cos(angle) * 260.0
            if self.world.navigable(x, z):
                break
        self.state.x, self.state.z = x, z
        found = objectivemarker.targets(self.state, self.world, self.content)
        self.assertEqual([m.quest_id for m in found], ["story_c0_s1"])
        mx, mz = objectivemarker.marker_point(self.state, found[0])
        self.assertAlmostEqual(math.hypot(mx - self.ring.x, mz - self.ring.z), self.ring.radius, places=3)
        self.assertGreater(math.hypot(mx - gran.anchor.x, mz - gran.anchor.z), 100.0)
        self.assertAlmostEqual(objectivemarker.distance_to(self.state, found[0]), 110.0, places=3)

    def test_once_the_line_is_set_the_marker_goes_to_her_to_hand_it_in(self):
        self.start_first_quest()
        self.set_first_line()
        self.assertEqual(self.status("story_c0_s1"), "ready")
        found = objectivemarker.targets(self.state, self.world, self.content)
        self.assertEqual([(m.quest_id, m.kind) for m in found], [("story_c0_s1", "cat")])

    def test_the_chart_draws_the_ring_without_a_pin_on_the_landing(self):
        self.start_first_quest()
        text = Text()
        self.addCleanup(text.close)
        painter = UI(text, self.world)
        size = 400
        frame = np.zeros((size, size, 3), np.uint8)
        covered = painter._plot_quest_marks(frame, [self.ring], 0, 0, size, size, large=True)
        self.assertEqual(covered, [])
        u, v = painter._chart_pixel(self.ring.x, self.ring.z, size, size)
        gold = np.all(frame == np.array(QUEST_GOLD, np.uint8), axis=2)
        self.assertFalse(gold[max(0, v - 4):v + 5, max(0, u - 4):u + 5].any(), "no pin on the centre")
        self.assertTrue(gold.any(), "the ring itself is drawn")
