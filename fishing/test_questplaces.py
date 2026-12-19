"""Quest places you can find: every place a quest names is marked, real, reachable and doable.

Pip & Pebble's three reed marks once existed only as numbers in lakes.json: nothing showed
them, Bot never went to them, and there were no reeds there. These checks keep every quest
honest the same way:

- **Marked.** Each step's places come out of questmarks on their own lake, on water the boat
  can reach from the landing, and the chart draws them and lists them in its key.
- **Real.** Every waypoint and every quest area has something in the water (a stake, a buoy,
  the jug, a spar), and the Reed Passage is a reed bed with a clear channel to each reed mark.
- **Doable in the world.** Sending Bot scouts the marks; steering the boat through the
  buoys in order finishes the run. No event is faked: the real sim emits them.
"""
from __future__ import annotations

import collections
from functools import lru_cache
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from . import questmarks, questprops
from .content import load_content
from .game import Session
from .lakes import LAKES, place
from .platform import Text
from .sessioninput import Keys
from .sim import State
from .test_story import StoryPlay
from .ui import QUEST_GOLD, UI, UIState, uncharted_zones
from .world import World


@lru_cache(maxsize=None)
def world(lake: str) -> World:
    return World(lake)


@lru_cache(maxsize=None)
def content():
    return load_content()


@lru_cache(maxsize=None)
def reachable(lake: str, step: float = 4.0):
    """(xs, zs, mask) of the grid cells a boat can reach by water from the landing."""
    w = world(lake)
    x0, z0, x1, z1 = w.bounds
    xs, zs = np.arange(x0, x1, step), np.arange(z0, z1, step)
    gx, gz = np.meshgrid(xs, zs)
    nav = np.asarray(w.navigable_mask(gx, gz), bool)
    d = np.where(nav, (gx - w.dock[0]) ** 2 + (gz - w.dock[1]) ** 2, np.inf)
    seed = np.unravel_index(int(np.argmin(d)), d.shape)
    seen = np.zeros_like(nav)
    seen[seed] = True
    queue = collections.deque([seed])
    while queue:
        i, j = queue.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < nav.shape[0] and 0 <= b < nav.shape[1] and nav[a, b] and not seen[a, b]:
                seen[a, b] = True
                queue.append((a, b))
    return xs, zs, seen


def water_route(lake: str, a, b, step: float = 4.0, clearance: float = 8.0):
    """Waypoints by water from a to b on a grid, keeping `clearance` m off the bank where it can.

    A breadth-first route on the cells that are navigable and clear of the shore, thinned to
    every few cells: what a skipper steering round a point would aim at.
    """
    w = world(lake)
    key = lambda x, z: (round(x / step), round(z / step))  # noqa: E731
    clear = lambda c: (w.navigable(c[0] * step, c[1] * step)  # noqa: E731
                       and float(w.shore_sd(c[0] * step, c[1] * step)) < -clearance)
    start, goal = key(*a), key(*b)
    prev, queue = {start: None}, collections.deque([start])
    while queue:
        cell = queue.popleft()
        if math.dist(cell, goal) * step < 2.5 * step:
            goal = cell
            break
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            nxt = (cell[0] + dx, cell[1] + dz)
            if nxt not in prev and abs(nxt[0] - start[0]) < 200 and abs(nxt[1] - start[1]) < 200 \
                    and (clear(nxt) or math.dist(nxt, goal) * step < clearance + step):
                prev[nxt] = cell
                queue.append(nxt)
    else:
        raise AssertionError(f"no water route from {a} to {b}")
    path, cell = [], goal
    while cell is not None:
        path.append((cell[0] * step, cell[1] * step))
        cell = prev[cell]
    return path[::-1][4::4] + [tuple(b)]


def reach_near(lake, x, z, radius=6.0) -> bool:
    xs, zs, seen = reachable(lake)
    i = np.searchsorted(zs, [z - radius, z + radius])
    j = np.searchsorted(xs, [x - radius, x + radius])
    return bool(seen[i[0]:i[1] + 1, j[0]:j[1] + 1].any())


def place_refs(step: dict) -> list[str]:
    """Every waypoint, area and zone a step names, as "<lake>:<id>" references."""
    refs = list(step.get("waypoint_ids", ())) + list(step.get("zone_ids", ())) + list(step.get("area_ids", ()))
    refs += [step[key] for key in ("zone_id", "area_id") if key in step]
    if step.get("type") == "settle":
        refs = [questmarks.SETTLE_PLACE]
    elif step.get("type") == "wait_weather" and step.get("area_ids"):
        refs = list(step["area_ids"])
    return refs


def steps(quest: dict) -> list:
    objective = quest["objective"]
    return objective if isinstance(objective, list) else [objective]


def state_with_step(lake: str, quest_id: str, index: int) -> State:
    """A fresh save on `lake` with only `quest_id` active, at step `index`."""
    state = State.new(world(lake), seed=7)
    state.lake_id = lake
    progress = state.narrative.quest(quest_id) or state.narrative.quests[quest_id]
    progress.status, progress.accepted_game_minute = "active", 0.0
    progress.progress = {"step": index, "data": {}} if "kind" in content().quests[quest_id] else {}
    return state


class EveryQuestPlaceIsMarked(unittest.TestCase):
    """Walk every step of every quest: its places are marked, on reachable water."""

    def test_every_place_a_step_names_is_marked_on_reachable_water(self):
        checked = 0
        for quest_id, quest in content().quests.items():
            for index, step in enumerate(steps(quest)):
                refs = place_refs(step)
                for lake in sorted({ref.split(":", 1)[0] for ref in refs}):
                    with self.subTest(quest=quest_id, step=index, lake=lake):
                        state = state_with_step(lake, quest_id, index)
                        marks = [m for m in questmarks.marks(state, world(lake), content())
                                 if m.quest_id == quest_id]
                        wanted = [ref for ref in refs if ref.startswith(lake + ":")]
                        self.assertEqual(len(marks), len(wanted), (wanted, marks))
                        for mark in marks:
                            checked += 1
                            self.assertTrue(world(lake).navigable(mark.x, mark.z) or mark.kind == "landing",
                                            f"{mark.label} is not on water")
                            self.assertTrue(reach_near(lake, mark.x, mark.z, max(6.0, mark.radius)),
                                            f"{mark.label} can't be reached from the landing")
        self.assertGreater(checked, 60)

    def test_zone_marks_stand_inside_their_zone(self):
        for lake in LAKES:
            w = world(lake)
            for zone in sorted({name for name, *_ in w.zones} | {"open"}):
                with self.subTest(lake=lake, zone=zone):
                    point = questmarks.zone_point(w, zone)
                    self.assertIsNotNone(point)
                    self.assertEqual(w.zone_at(*point), zone)
                    self.assertTrue(w.navigable(*point))

    def test_a_ready_quest_points_back_to_its_giver_or_the_landing(self):
        state = state_with_step("briar", "wc_old_gus_a", 0)
        state.narrative.quests["wc_old_gus_a"].status = "ready"
        marks = questmarks.marks(state, world("briar"), content())
        self.assertEqual([m.kind for m in marks], ["landing"])
        self.assertEqual(marks[0].label, world("briar").landing)

    def test_marks_on_another_lake_wait_for_that_lake(self):
        # Basalt Bea (Crater) sends the Skipper to South rocks on Little Briar, among others.
        crater = state_with_step("crater", "wc_basalt_bea_b", 0)
        self.assertEqual([m.label for m in questmarks.marks(crater, world("crater"), content())], [])
        briar = state_with_step("briar", "wc_basalt_bea_b", 0)
        self.assertEqual([m.label for m in questmarks.marks(briar, world("briar"), content())],
                         [world("briar").zone_name("rocks")])

    def test_an_ordered_run_numbers_its_marks_and_flags_the_next(self):
        state = state_with_step("cedar", "wc_captain_maeve_b", 0)
        state.narrative.quests["wc_captain_maeve_b"].progress["data"] = {"sequence_by_window": [2]}
        marks = questmarks.marks(state, world("cedar"), content())
        self.assertEqual([m.order for m in marks], [1, 2, 3, 4])
        self.assertEqual([m.done for m in marks], [True, True, False, False])
        self.assertEqual([m.next for m in marks], [False, False, True, False])
        self.assertEqual(questmarks.place_progress(content().quests["wc_captain_maeve_b"],
                                                   state.narrative.quests["wc_captain_maeve_b"]),
                         "Next: Practice buoy 3 (3 of 4)")


class EveryQuestPlaceIsReal(unittest.TestCase):
    """Something in the water at every waypoint and quest area."""

    def test_every_waypoint_and_area_has_a_mark_or_is_open_water_by_design(self):
        # A thing Bot can take away stands there from the save's props instead (B3), and a few
        # expansion waypoints stand empty until something is set there (questprops.OPEN_WATER).
        for lake, row in LAKES.items():
            for group in ("waypoints", "areas"):
                for place_row in row.get(group, ()):
                    ref = f"{lake}:{place_row['id']}"
                    with self.subTest(place=ref):
                        if ref in questprops.STANDING or ref in questprops.OPEN_WATER:
                            self.assertIsNone(questprops.style_for(place_row["id"]), ref)
                        elif group == "waypoints" or ref not in questprops.UNMARKED_AREAS:
                            self.assertIsNotNone(questprops.style_for(place_row["id"]), ref)

    def test_each_mark_stands_at_its_place(self):
        for lake, row in LAKES.items():
            centres = np.array([f.pts.mean(axis=0) for f in world(lake).faces], np.float64)
            for group in ("waypoints", "areas"):
                for place_row in row.get(group, ()):
                    if questprops.style_for(place_row["id"]) is None:
                        continue
                    with self.subTest(place=f"{lake}:{place_row['id']}"):
                        d = np.hypot(centres[:, 0] - place_row["x"], centres[:, 2] - place_row["z"])
                        near = centres[d < 1.0]
                        self.assertGreaterEqual(len(near), 6)
                        self.assertTrue((near[:, 1] > 0.0).any(), "the mark should stand above the water")


class ReedPassage(unittest.TestCase):
    """Little Briar's reed zone is a reed bed, and each reed mark is a gap in its edge."""

    @classmethod
    def setUpClass(cls):
        cls.w = world("briar")
        cls.passage = questprops.reed_passage(cls.w)
        cls.reeds = np.array([(p.x, p.z) for p in cls.w.props if p.kind in ("reed", "cattail")])

    def near(self, x, z, r):
        return int((np.hypot(self.reeds[:, 0] - x, self.reeds[:, 1] - z) < r).sum())

    def test_the_reed_zone_is_full_of_reeds(self):
        cx, cz, radius, _openings = self.passage
        self.assertGreater(self.near(cx, cz, radius), 500)
        # Before the bed there were three reed clumps here.
        for x, z in ((cx + 20, cz), (cx - 20, cz + 10), (cx, cz - 25)):
            if not questprops.in_channel(self.passage, x, z):
                self.assertGreater(self.near(x, z, 6.0), 2, (x, z))

    def test_each_reed_mark_is_an_opening_flanked_by_reeds(self):
        cx, cz, _radius, openings = self.passage
        for ref, (ox, oz) in zip(questprops.REED_OPENINGS, openings):
            with self.subTest(mark=ref):
                self.assertTrue(questprops.in_channel(self.passage, ox, oz))
                self.assertEqual(self.near(ox, oz, questprops.CHANNEL_HALF - 0.5), 0)
                ux, uz = (ox - cx), (oz - cz)
                length = math.hypot(ux, uz)
                sx, sz = -uz / length, ux / length
                for side in (1, -1):  # reeds either side of the mouth
                    self.assertGreater(self.near(ox + side * sx * 9 - ux / length * 4,
                                                 oz + side * sz * 9 - uz / length * 4, 5.0), 0)

    def test_the_channels_are_open_all_the_way_in(self):
        cx, cz, _radius, openings = self.passage
        for ox, oz in openings:
            for t in np.linspace(0.0, 1.0, 12):
                x, z = ox + (cx - ox) * t, oz + (cz - oz) * t
                self.assertEqual(self.near(x, z, 2.5), 0, (x, z))

    def test_the_reed_bed_stays_off_the_landing_and_the_bank(self):
        for x, z in self.reeds[np.hypot(self.reeds[:, 0] - self.passage[0],
                                        self.reeds[:, 1] - self.passage[1]) < 80]:
            self.assertFalse(self.w.slip.contains(x, z))


class ChartShowsQuestPlaces(StoryPlay):
    """The reed marks on Pip & Pebble's map are on the Skipper's chart too."""

    def test_the_reed_marks_are_charted_and_keyed(self):
        self.play_chapter_one_meet()
        ui = UI(Text(), self.world)
        marks = ui._quest_marks(self.state)
        self.assertEqual([m.label for m in marks], ["Reed edge 1", "Reed edge 2", "Reed edge 3"])
        rows = ui._quest_rows(self.state, marks)
        self.assertEqual(rows[0], ("Reed Scouts", None))
        self.assertEqual(rows[1:], [("Reed edge 1", False), ("Reed edge 2", False), ("Reed edge 3", False)])
        frame = np.zeros((720, 1280, 3), np.uint8)
        ui.draw(frame, self.state, UIState(mode="map"))
        gold = np.all(frame == np.array(QUEST_GOLD, np.uint8), axis=2)
        self.assertGreater(int(gold.sum()), 40, "no quest marks were drawn")
        frame = np.zeros((720, 1280, 3), np.uint8)
        ui.draw(frame, self.state, UIState(mode="play"))
        self.assertTrue(np.all(frame == np.array(QUEST_GOLD, np.uint8), axis=2).any(),
                        "the corner chart shows no quest marks")

    def test_the_reed_passage_goes_on_the_chart_once_it_is_found(self):
        self.assertEqual(uncharted_zones(self.state, "briar", self.content), {"reeds"})
        self.assertEqual(uncharted_zones(self.state, "nebula", self.content), frozenset())
        ui = UI(Text(), self.world)
        frame = np.zeros((720, 1280, 3), np.uint8)
        names = [name for _n, name, *_ in ui._plot_habitats(frame, 0, 0, 600, 400,
                                                             hidden={"reeds"})]
        self.assertNotIn(self.world.zone_name("reeds"), names)
        self.play_chapter_one()
        self.assertIn("chart:reeds", self.state.v2["unlocks"])
        self.assertEqual(uncharted_zones(self.state, "briar", self.content), frozenset())

    def test_the_hud_counts_the_marks_as_bot_scouts_them(self):
        self.play_chapter_one_meet()
        from .ui import _active_hud_quest
        self.assertTrue(_active_hud_quest(self.state, self.content)[1].startswith("0 of 3 scouted"))


class BotScoutsTheMarks(StoryPlay):
    """Pip & Pebble's step, played in the world: B sends Bot to each mark in turn."""

    def run_bot(self, phase, seconds=40.0):
        for _ in range(int(seconds / 0.05)):
            self.session.tick(Keys(), 0.05)
            if self.state.bot_phase == phase:
                return
        self.fail(f"Bot never reached {phase!r}; he is {self.state.bot_phase!r}")

    def stand_off(self, ref, distance=40.0):
        """Put the boat `distance` m out from a mark, away from the reeds, facing away."""
        cx, cz, _r, _o = questprops.reed_passage(self.world)
        row = place(ref)[1]
        ux, uz = row["x"] - cx, row["z"] - cz
        n = math.hypot(ux, uz)
        s = self.state
        # Out from the mark as far as open water allows (the third opening is near the bank).
        out = next(d for d in (distance, 30.0, 20.0, 15.0, 10.0)
                   if self.world.navigable(row["x"] + ux / n * d, row["z"] + uz / n * d))
        s.x, s.z = row["x"] + ux / n * out, row["z"] + uz / n * out
        s.yaw = math.atan2(ux, uz)  # bow away from the mark: "ahead" is the wrong way
        s.speed = s.throttle = s.throttle_setting = 0.0

    def test_sending_bot_from_near_each_mark_scouts_it_and_finishes_the_step(self):
        self.play_chapter_one_meet()
        self.assertEqual(self.status("story_c1_s2"), "active")
        for done, ref in enumerate(("briar:reed_edge_2", "briar:reed_edge_1", "briar:reed_edge_3"), 1):
            self.stand_off(ref)
            self.session._bot()
            self.assertIn(place(ref)[1]["name"], self.state.toasts[-1][0])
            self.run_bot("out")
            row = place(ref)[1]
            self.assertLess(math.hypot(self.state.bot_x - row["x"], self.state.bot_z - row["z"]), 2.0)
            self.session._bot()  # call him home
            self.run_bot("home")
            marks = questmarks.marks(self.state, self.world, self.content)
            if done < 3:
                self.assertEqual(sum(m.done for m in marks), done)
        self.assertEqual(self.status("story_c1_s2"), "ready")

    def test_a_line_nearby_doesnt_pull_bot_off_the_mark(self):
        self.play_chapter_one_meet()
        self.stand_off("briar:reed_edge_2", 30.0)
        s = self.state
        self.assertIsNone(s.try_set(self.world, 0, "worm"))
        self.assertTrue(s.lines)
        self.session._bot()
        self.run_bot("out")
        row = place("briar:reed_edge_2")[1]
        self.assertLess(math.hypot(s.bot_x - row["x"], s.bot_z - row["z"]), 2.0)

    def test_out_of_reach_bot_scouts_ahead_as_before(self):
        self.play_chapter_one_meet()
        s = self.state
        s._park(self.world)
        self.session._bot()
        self.assertIn("open water", s.toasts[-1][0])


class QuestRunsInTheWorld(unittest.TestCase):
    """Buoy runs and zone scouting completed by steering the boat and sending Bot."""

    def session(self, lake, quest_id, index=0):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        state = state_with_step(lake, quest_id, index)
        state.set_scene_status("prologue", "done")
        with patch("fishing.game.load_content", return_value=content()):
            session = Session(world(lake), Path(tmp.name) / "save.json", state, False)
        session.ui.mode = "play"
        return session, state

    def steer_to(self, session, state, x, z, within=6.0, seconds=240.0):
        """A plain autopilot: full throttle, steering for (x, z). Real driving, real events."""
        w = session.world
        for _ in range(int(seconds / 0.1)):
            dx, dz = x - state.x, z - state.z
            if math.hypot(dx, dz) < within:
                return
            error = (math.atan2(dx, dz) - state.yaw + math.pi) % math.tau - math.pi
            state.drive(0.1, 1.0, max(-1.0, min(1.0, error * 2.0)), w, player_controlled=True)
            state.advance(0.1, frozen=False)
        self.fail(f"the boat never reached ({x:.0f}, {z:.0f}); it is at ({state.x:.0f}, {state.z:.0f})")

    def run_course(self, lake, quest_id, refs):
        session, state = self.session(lake, quest_id)
        first = place(refs[0])[1]
        state.x, state.z = first["x"], first["z"] - 40.0
        self.assertTrue(world(lake).navigable(state.x, state.z))
        state.yaw = 0.0
        state.set_anchored(False)  # weigh anchor and go
        for ref in refs:
            row = place(ref)[1]
            # Round any point between the marks (the jug lies behind one), then in to the mark.
            for x, z in water_route(lake, (state.x, state.z), (row["x"], row["z"]))[:-1]:
                self.steer_to(session, state, x, z, within=8.0)
            self.steer_to(session, state, row["x"], row["z"])
        self.assertEqual(state.narrative.quests[quest_id].status, "ready")

    def test_the_practice_buoys_are_passed_in_order(self):
        self.run_course("cedar", "wc_captain_maeve_b",
                        [f"cedar:practice_buoy_{i}" for i in (1, 2, 3, 4)])

    def test_the_drift_buoys_lead_to_the_jug(self):
        self.run_course("cedar", "story_c2_s2", [f"cedar:drift_buoy_{i}" for i in (1, 2, 3)])

    def test_bot_scouts_the_survey_marker(self):
        session, state = self.session("crater", "story_c4_s3")
        row = place("crater:survey_marker")[1]
        state.x, state.z, state.yaw = row["x"], row["z"] - 50.0, math.pi  # facing away
        self.assertTrue(world("crater").navigable(state.x, state.z))
        session._bot()
        for _ in range(800):
            session.tick(Keys(), 0.05)
            if state.bot_phase == "out":
                break
        self.assertEqual(state.narrative.quests["story_c4_s3"].status, "ready")

    def test_bot_heads_into_a_zone_he_is_asked_to_scout(self):
        session, state = self.session("briar", "wc_old_gus_a")
        target = questmarks.zone_point(world("briar"), "rocks")
        # Outside South rocks, about 80 m off, facing away from it.
        for angle in np.linspace(0, math.tau, 24, endpoint=False):
            x, z = target[0] + math.sin(angle) * 80, target[1] + math.cos(angle) * 80
            if world("briar").navigable(x, z) and world("briar").zone_at(x, z) != "rocks":
                break
        state.x, state.z, state.yaw = x, z, angle
        session._bot()
        for _ in range(800):
            session.tick(Keys(), 0.05)
            if state.bot_phase == "out":
                break
        self.assertEqual(state.narrative.quests["wc_old_gus_a"].status, "ready")


if __name__ == "__main__":
    unittest.main()
