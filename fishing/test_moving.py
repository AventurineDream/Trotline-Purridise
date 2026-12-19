"""Moving neighbors (PR 3, M12, B-MECHANICS C2): a cat sets off along a lakes.json path and the
Skipper keeps up (follow), brings the cat home behind the boat (lead) or races alongside (race).

Quest rows here are authored for the test against the real roster, lakes and paths, like
test_tasks'. The shipped content gains the nine moving tasks in PR 5.
"""
import math
import unittest

import numpy as np

from . import moving
from .lakes import path
from .test_extensions import task, toasts
from .test_quests_v2 import Worlds
from .test_tasks import TaskHarness, main, task_errors

# A-QUEST-MAP's nine C2 tasks: (quest, kind, lake, path, mode, cat).
NINE = (
    ("mq_briar_3", "main", "briar", "briar:marigold_swim", "follow", "marigold"),
    ("mq_briar_4", "main", "briar", "briar:cinder_home", "lead", "master_cinder"),
    ("mq_cedar_2", "main", "cedar", "cedar:kit_loop", "follow", "kit"),
    ("sq_kit", "side", "cedar", "cedar:kit_home", "lead", "kit"),
    ("mq_flathead_2", "main", "flathead", "flathead:dakota_crossing", "follow", "dakota"),
    ("mq_crater_3", "main", "crater", "crater:ignis_shallows", "follow", "ignis"),
    ("mq_nebula_1", "main", "nebula", "nebula:astra_home", "lead", "astra_9"),
    ("mq_nebula_2", "main", "nebula", "nebula:comet_stream", "race", "comet"),
    ("mq_nebula_4", "main", "nebula", "nebula:twinkle_home", "lead", "twinkle"),
)
WAIT_FILL = "I'll wait here! Take your time."
FOLLOW_BEHIND = "Bot: Our friend has stopped to wait for us. Shall we catch up?"
LEAD_BEHIND = "Bot: Our friend is falling behind. A little slower, maybe."
RESTART = "Bot: We lost our friend earlier, so they went back to start again. That is all right."
RACE_START = "Bot: Ready? I am. I was built ready."


def move(path_id, mode, npc, lines=None, **extra):
    return task({"type": "move_with", "mode": mode, "path_id": path_id, **extra}, npc=npc, lines=lines)


def length(points):
    return sum(math.hypot(bx - ax, bz - az) for (ax, az), (bx, bz) in zip(points, points[1:]))


class Walker:
    """The Skipper sailing along a path at a steady speed, bow along it."""

    def __init__(self, points):
        self.points, self.seg = points, 1
        self.x, self.z = points[0]

    def step(self, state, distance):
        while distance > 0.0 and self.seg < len(self.points):
            tx, tz = self.points[self.seg]
            dx, dz = tx - self.x, tz - self.z
            gap = math.hypot(dx, dz)
            if gap > 1e-6:
                state.yaw = math.atan2(dx, dz)
            if gap <= distance:
                self.x, self.z, distance = tx, tz, distance - gap
                self.seg += 1
            else:
                self.x, self.z, distance = self.x + dx / gap * distance, self.z + dz / gap * distance, 0.0
        state.x, state.z = self.x, self.z


class MovingNeighbors(Worlds):
    """M12 (C2): only the active task's cat moves; it waits, never leaves and never fails."""

    def harness(self, *tasks, qid="mq_briar_3", kind="main", lake="briar", giver="marigold", start=True):
        h = TaskHarness(self, [main(qid, giver, list(tasks), kind=kind, lake=lake)], lake=lake)
        h.accept(qid)
        if start:
            self.tick(h, lake, 0.0)
        return h

    def tick(self, h, lake, dt):
        moving.tick(h.state, self.worlds[lake], h.content, dt)

    def sail(self, h, qid, lake, mode, npc, *, speed=moving.SLOWEST_SPEED, dt=1.0, limit=7200.0, close=10.0):
        """Hail the cat at the path's start, then sail as a player keeping up would at `speed`:
        on follow, close behind the cat; on lead and race, along the path. Real seconds taken."""
        m = h.state.moving
        points = m["points"]
        walker = Walker(points)
        h.state.x, h.state.z = points[0]
        h.emit(type="npc.hail", npc_id=npc, lake_id=lake)
        seconds = 0.0
        while h.step(qid) == 0 and seconds < limit:
            seconds += dt
            if mode == "follow":
                dx, dz = m["x"] - h.state.x, m["z"] - h.state.z
                d = math.hypot(dx, dz)
                if d > close:
                    go = min(speed * dt, d - close)
                    h.state.x += dx / d * go
                    h.state.z += dz / d * go
                    h.state.yaw = math.atan2(dx, dz)
            else:
                walker.step(h.state, speed * dt)
            self.tick(h, lake, dt)
        return seconds

    # --- the acceptance -----------------------------------------------------------------------

    def test_all_nine_tasks_complete_with_the_slowest_boat(self):
        self.assertLess(moving.CAT_SPEED, moving.SLOWEST_SPEED)
        self.assertEqual(moving.SLOWEST_SPEED, 1.2)  # the log raft, the slowest boat
        for qid, kind, lake, path_id, mode, npc in NINE:
            with self.subTest(path=path_id):
                h = self.harness(move(path_id, mode, npc), task({"type": "talk_to", "npc_id": npc}, npc=npc),
                                 qid=qid, kind=kind, lake=lake, giver=npc)
                points = h.state.moving["points"]
                self.assertEqual((h.state.moving["x"], h.state.moving["z"]), points[0])  # waits at the start
                seconds = self.sail(h, qid, lake, mode, npc)
                self.assertEqual(h.step(qid), 1)
                self.assertLessEqual(seconds, length(points) / moving.CAT_SPEED + 120.0)
                if mode == "follow":  # the slowest boat keeps up: no one waits
                    self.assertFalse([t for t in toasts(h) if t.endswith(WAIT_FILL)])
                self.assertTrue(h.state.moving["done"])
                end = points[-1]
                if mode != "race":
                    self.assertLessEqual(math.hypot(h.state.moving["x"] - end[0], h.state.moving["z"] - end[1]),
                                         moving.ARRIVE_M)

    def test_only_the_active_tasks_cat_moves_and_one_per_lake(self):
        from .npcs import active_npcs, pinned
        rows = [main("mq_briar_1", "willow", [task({"type": "talk_to", "npc_id": "willow"}, npc="willow"),
                                              move("briar:marigold_swim", "follow", "marigold")]),
                main("mq_briar_4", "master_cinder", [move("briar:cinder_home", "lead", "master_cinder"),
                                                     task({"type": "talk_to", "npc_id": "willow"}, npc="willow")]),
                main("mq_briar_3", "marigold", [move("briar:marigold_swim", "follow", "marigold")]),
                main("mq_cedar_2", "kit", [move("cedar:kit_loop", "follow", "kit")], lake="cedar")]
        h = TaskHarness(self, rows)
        world = self.worlds["briar"]
        h.accept("mq_briar_1")
        self.tick(h, "briar", 1.0)
        self.assertIsNone(h.state.moving)  # its moving task isn't the current one yet
        h.accept("mq_cedar_2")
        self.tick(h, "briar", 1.0)
        self.assertIsNone(h.state.moving)  # Kit's path is on Cedar
        for qid in ("mq_briar_4", "mq_briar_3"):
            h.accept(qid)
        self.tick(h, "briar", 1.0)
        self.assertEqual(h.state.moving["npc"], "master_cinder")  # the first in quest order
        self.assertIn("master_cinder", pinned(h.state, h.content))
        cast = active_npcs(h.state, world, h.content)
        self.assertEqual([n.id for n in cast if n.moving], ["master_cinder"])
        cinder = next(n for n in cast if n.id == "master_cinder")
        self.assertEqual((cinder.anchor.x, cinder.anchor.z), tuple(path("briar:cinder_home")["points"][0]))
        # Nothing moves before the hail; then only Master Cinder does.
        start = (h.state.moving["x"], h.state.moving["z"])
        self.tick(h, "briar", 30.0)
        self.assertEqual((h.state.moving["x"], h.state.moving["z"]), start)
        self.sail(h, "mq_briar_4", "briar", "lead", "master_cinder")
        self.assertEqual(h.step("mq_briar_4"), 1)
        # The next moving task takes over from the start of its own path.
        h.state.x, h.state.z = path("briar:marigold_swim")["points"][0]
        self.tick(h, "briar", 1.0)
        self.assertEqual((h.state.moving["npc"], h.state.moving["running"]), ("marigold", False))

    def test_a_race_says_something_cheerful_whoever_wins(self):
        from .quests import owed_lines
        done = "You WIN. Or I won. Everyone wins!"
        for speed, first in ((moving.SLOWEST_SPEED, "skipper"), (0.6, "cat")):
            with self.subTest(first=first):
                h = self.harness(move("nebula:comet_stream", "race", "comet", lines={"done": done}),
                                 task({"type": "talk_to", "npc_id": "comet"}, npc="comet"),
                                 qid="mq_nebula_2", lake="nebula", giver="comet")
                self.sail(h, "mq_nebula_2", "nebula", "race", "comet", speed=speed)
                self.assertIn(RACE_START, toasts(h))
                self.assertEqual(h.step("mq_nebula_2"), 1)
                self.assertEqual(h.state.moving["first"], first)
                owed = [entry["line"] for _qid, entry in owed_lines(h.state, "comet")]
                self.assertIn("mq_nebula_2.t1.done", owed)  # the one cheerful line, either way

    def test_no_cat_ever_fails_and_one_sailed_away_from_goes_home(self):
        h = self.harness(move("briar:marigold_swim", "follow", "marigold"),
                         task({"type": "talk_to", "npc_id": "marigold"}, npc="marigold"))
        m = h.state.moving
        start, second = m["points"][0], m["points"][1]
        h.state.x, h.state.z = start
        h.emit(type="npc.hail", npc_id="marigold", lake_id="briar")
        self.tick(h, "briar", 20.0)
        here = (m["x"], m["z"])

        def behind(metres):  # back past the path's start, away from Marigold
            ux, uz = start[0] - second[0], start[1] - second[1]
            d = math.hypot(ux, uz)
            return here[0] + ux / d * metres, here[1] + uz / d * metres

        # In sight, 150 m off for half an hour: Marigold waits and says so once, in her own
        # words only, and the task stays open.
        h.state.x, h.state.z = behind(150.0)
        for _ in range(180):
            self.tick(h, "briar", 10.0)
        self.assertIs(h.state.moving, m)
        self.assertEqual((m["x"], m["z"]), here)
        self.assertTrue(m["waiting"])
        self.assertEqual(toasts(h).count(f"Marigold: {WAIT_FILL}"), 1)
        self.assertNotIn(FOLLOW_BEHIND, toasts(h))
        self.assertEqual(h.state.narrative.quests["mq_briar_3"].status, "active")
        # Sailed out of sight (Aven's call on #261, per C2): she goes home to the path's start
        # and waits there to be hailed. Nothing fails.
        h.state.x, h.state.z = behind(moving.HOME_M + 10.0)
        self.tick(h, "briar", 1.0)
        m = h.state.moving
        self.assertEqual((m["x"], m["z"], m["running"]), (*start, False))
        self.assertEqual(h.state.narrative.quests["mq_briar_3"].status, "active")
        # Hailed again, Bot says she started over, and the task completes.
        h.state.x, h.state.z = start
        h.state.anim += 200.0
        h.emit(type="npc.hail", npc_id="marigold", lake_id="briar")
        self.assertIn(RESTART, toasts(h))
        self.assertEqual(self.sail_on(h, "mq_briar_3", "briar"), 1)
        # A Skipper far ahead on the path hasn't sailed away: Dakota keeps coming.
        h = self.harness(move("flathead:dakota_crossing", "follow", "dakota"),
                         task({"type": "talk_to", "npc_id": "dakota"}, npc="dakota"),
                         qid="mq_flathead_2", lake="flathead", giver="dakota")
        m = h.state.moving
        h.state.x, h.state.z = m["points"][0]
        h.emit(type="npc.hail", npc_id="dakota", lake_id="flathead")
        h.state.x, h.state.z = m["points"][-1]
        self.assertGreater(math.hypot(h.state.x - m["x"], h.state.z - m["z"]), moving.HOME_M)
        self.tick(h, "flathead", 10.0)
        self.assertIs(h.state.moving, m)
        self.assertTrue(m["running"])
        self.assertNotEqual((m["x"], m["z"]), tuple(m["points"][0]))

    def sail_on(self, h, qid, lake):
        m = h.state.moving
        for _ in range(2000):
            dx, dz = m["x"] - h.state.x, m["z"] - h.state.z
            d = math.hypot(dx, dz)
            if d > 10.0:
                h.state.x += dx / d * min(1.2, d - 10.0)
                h.state.z += dz / d * min(1.2, d - 10.0)
            self.tick(h, lake, 1.0)
            if h.step(qid) != 0:
                break
        return h.step(qid)

    # --- C2's rules ---------------------------------------------------------------------------

    def test_the_cat_waits_beyond_60_m_and_says_its_own_line(self):
        line = "Keep up, Skipper! The big open is wide."
        h = self.harness(move("flathead:dakota_crossing", "follow", "dakota", lines={"wait": line}),
                         task({"type": "talk_to", "npc_id": "dakota"}, npc="dakota"),
                         qid="mq_flathead_2", lake="flathead", giver="dakota")
        m = h.state.moving
        h.state.x, h.state.z = m["points"][0]
        h.emit(type="npc.hail", npc_id="dakota", lake_id="flathead")
        for _ in range(50):
            self.tick(h, "flathead", 1.0)
        self.assertFalse(m["waiting"])  # 45 m on, the Skipper still at the start
        for _ in range(30):
            self.tick(h, "flathead", 1.0)
        self.assertTrue(m["waiting"])  # past 60 m
        self.assertIn(f"Dakota: {line}", toasts(h))
        self.assertNotIn(f"Dakota: {WAIT_FILL}", toasts(h))
        stopped = (m["x"], m["z"])
        self.tick(h, "flathead", 20.0)
        self.assertEqual((m["x"], m["z"]), stopped)
        # No flicker at 60 m: she waits until the Skipper is within 50.
        ax, az = m["points"][0]
        bx, bz = stopped
        d = math.hypot(bx - ax, bz - az)
        h.state.x, h.state.z = bx - (bx - ax) / d * 55.0, bz - (bz - az) / d * 55.0
        self.tick(h, "flathead", 5.0)
        self.assertEqual((m["x"], m["z"]), stopped)
        h.state.x, h.state.z = bx - (bx - ax) / d * 45.0, bz - (bz - az) / d * 45.0
        self.tick(h, "flathead", 5.0)
        self.assertFalse(m["waiting"])
        self.assertNotEqual((m["x"], m["z"]), stopped)

    def test_on_lead_the_cat_keeps_15_m_behind_and_catches_up(self):
        h = self.harness(move("nebula:astra_home", "lead", "astra_9"),
                         task({"type": "talk_to", "npc_id": "astra_9"}, npc="astra_9"),
                         qid="mq_nebula_1", lake="nebula", giver="astra_9")
        m = h.state.moving
        walker = Walker(m["points"])
        h.state.x, h.state.z = m["points"][0]
        h.emit(type="npc.hail", npc_id="astra_9", lake_id="nebula")
        for _ in range(200):
            walker.step(h.state, 0.8)  # slower than the cat: she keeps her place behind
            self.tick(h, "nebula", 1.0)
        bx, bz = h.state.x - math.sin(h.state.yaw) * 15.0, h.state.z - math.cos(h.state.yaw) * 15.0
        self.assertLess(math.hypot(m["x"] - bx, m["z"] - bz), 3.0)
        self.assertNotIn(LEAD_BEHIND, toasts(h))
        # Left far behind, she says so once, in her own words only, and catches up; she never stops.
        for _ in range(120):
            walker.step(h.state, 1.6)
            self.tick(h, "nebula", 1.0)
        self.assertNotIn(LEAD_BEHIND, toasts(h))
        self.assertEqual(toasts(h).count(f"Professor Astra-9: {WAIT_FILL}"), 1)
        was = (m["x"], m["z"])
        self.tick(h, "nebula", 10.0)
        self.assertNotEqual((m["x"], m["z"]), was)
        # Stopping at the end of the path, she comes on in and the task completes.
        for _ in range(900):
            walker.step(h.state, 1.2)
            self.tick(h, "nebula", 1.0)
            if h.step("mq_nebula_1"):
                break
        self.assertEqual(h.step("mq_nebula_1"), 1)

    def test_travel_or_a_reload_restarts_the_path_and_bot_says_so(self):
        h = self.harness(move("briar:marigold_swim", "follow", "marigold"),
                         task({"type": "talk_to", "npc_id": "marigold"}, npc="marigold"))
        start = h.state.moving["points"][0]
        h.state.x, h.state.z = start
        h.emit(type="npc.hail", npc_id="marigold", lake_id="briar")
        self.assertNotIn(RESTART, toasts(h))
        self.tick(h, "briar", 30.0)
        self.assertNotEqual((h.state.moving["x"], h.state.moving["z"]), start)
        # Travel: the run is gone; back on Briar it waits at the start again.
        self.tick(h, "cedar", 1.0)
        self.assertIsNone(h.state.moving)
        self.tick(h, "briar", 1.0)
        self.assertEqual((h.state.moving["x"], h.state.moving["z"], h.state.moving["running"]), (*start, False))
        h.state.anim += 200.0
        h.emit(type="npc.hail", npc_id="marigold", lake_id="briar")
        self.assertIn(RESTART, toasts(h))
        self.tick(h, "briar", 30.0)
        # A reload: only {"begun": true} is saved; the path starts over and Bot says so again.
        h.reload(self)
        self.assertIsNone(h.state.moving)
        self.assertEqual(h.state.narrative.quests["mq_briar_3"].progress["data"], {"begun": True})
        self.tick(h, "briar", 1.0)
        self.assertEqual((h.state.moving["x"], h.state.moving["z"]), start)
        h.state.toasts.clear()
        h.emit(type="npc.hail", npc_id="marigold", lake_id="briar")
        self.assertIn(RESTART, toasts(h))
        self.assertTrue(h.state.moving["running"])

    def test_a_window_opens_the_task_and_a_run_under_way_keeps_going(self):
        h = self.harness(move("briar:cinder_home", "lead", "master_cinder", windows=[[1200, 240]]),
                         qid="mq_briar_4", giver="master_cinder", start=False)
        h.state.game_minutes = 240.0  # 10:00
        self.tick(h, "briar", 1.0)
        self.assertIsNone(h.state.moving)
        h.state.game_minutes = 900.0  # 21:00
        self.tick(h, "briar", 1.0)
        self.assertEqual(h.state.moving["npc"], "master_cinder")
        h.state.x, h.state.z = h.state.moving["points"][0]
        h.emit(type="npc.hail", npc_id="master_cinder", lake_id="briar")
        h.state.game_minutes = 1380.0  # 05:00, past the window
        self.tick(h, "briar", 1.0)
        self.assertTrue(h.state.moving["running"])

    def test_a_finished_cat_stays_until_the_boat_is_out_of_sight(self):
        h = self.harness(move("briar:marigold_swim", "follow", "marigold"),
                         task({"type": "talk_to", "npc_id": "marigold"}, npc="marigold"))
        self.sail(h, "mq_briar_3", "briar", "follow", "marigold")
        m = h.state.moving
        self.assertTrue(m["done"])
        self.tick(h, "briar", 60.0)
        self.assertIs(h.state.moving, m)
        h.state.x, h.state.z = m["x"] + moving.HOME_M + 5.0, m["z"]
        self.tick(h, "briar", 1.0)
        self.assertIsNone(h.state.moving)

    # --- what's drawn -------------------------------------------------------------------------

    def test_the_ribbon_trails_the_cat_on_follow_and_points_to_the_boat_on_lead(self):
        h = self.harness(move("briar:marigold_swim", "follow", "marigold"))
        self.assertEqual(moving.ribbon_faces(h.state), [])  # nothing before the hail
        h.state.x, h.state.z = h.state.moving["points"][0]
        h.emit(type="npc.hail", npc_id="marigold", lake_id="briar")
        self.tick(h, "briar", 20.0)
        points = moving.ribbon_points(h.state)
        self.assertEqual(points[-1], (h.state.moving["x"], h.state.moving["z"]))
        self.assertLessEqual(length(points), moving.TRAIL_M + moving.TRAIL_STEP_M + 1e-6)
        faces = moving.ribbon_faces(h.state)
        self.assertGreater(len(faces), 3)
        for face in faces:
            self.assertTrue(np.allclose(face.pts[:, 1], moving.RIBBON_Y))
        # It fades toward its tail.
        self.assertLess(float(faces[0].color.sum()), float(faces[-1].color.sum()))
        h = self.harness(move("briar:cinder_home", "lead", "master_cinder"), qid="mq_briar_4", giver="master_cinder")
        m = h.state.moving
        h.state.x, h.state.z = m["points"][0][0] + 30.0, m["points"][0][1]
        h.emit(type="npc.hail", npc_id="master_cinder", lake_id="briar")
        points = moving.ribbon_points(h.state)
        self.assertEqual(points[0], (m["x"], m["z"]))
        self.assertLess(math.hypot(points[-1][0] - h.state.x, points[-1][1] - h.state.z),
                        math.hypot(points[0][0] - h.state.x, points[0][1] - h.state.z))

    def test_the_keep_up_arrow_shows_only_while_the_cat_is_off_screen(self):
        from .platform import Text
        from .render import Renderer
        from .ui import UI
        world = self.worlds["briar"]
        renderer = Renderer(world, 320, 180, software=True)
        self.addCleanup(renderer.close)
        text = Text()
        self.addCleanup(text.close)
        painter = UI(text, world)
        h = self.harness(move("briar:marigold_swim", "follow", "marigold"))
        m = h.state.moving
        frame = np.zeros((720, 1280, 3), np.uint8)
        self.assertIsNone(moving.draw_keep_up(painter, frame, h.state, renderer.camera_for(h.state)))  # no run
        h.state.x, h.state.z = m["points"][0][0], m["points"][0][1] - 40.0
        h.emit(type="npc.hail", npc_id="marigold", lake_id="briar")
        h.state.yaw = math.atan2(m["x"] - h.state.x, m["z"] - h.state.z)  # bow on the cat
        self.assertIsNone(moving.draw_keep_up(painter, frame, h.state, renderer.camera_for(h.state)))
        self.assertEqual(int(frame.sum()), 0)
        h.state.yaw += math.pi * 0.75  # turned away
        drawn = moving.draw_keep_up(painter, frame, h.state, renderer.camera_for(h.state))
        self.assertIsNotNone(drawn)
        self.assertTrue(drawn[0] < 100 or drawn[0] > 1180)  # pinned to a side edge
        self.assertGreater(int(frame.sum()), 0)

    def test_the_moving_cats_boat_and_seat_move_together(self):
        from .actors import place, roster
        from .boat import BOATS
        from .boatfamilies import seat
        from .npcs import active_npcs
        h = self.harness(move("nebula:astra_home", "lead", "astra_9"), qid="mq_nebula_1", lake="nebula",
                         giver="astra_9")
        world = self.worlds["nebula"]
        npc = next(n for n in active_npcs(h.state, world, h.content) if n.id == "astra_9")
        self.assertTrue(npc.moving)
        actor = place(npc, world, roster())
        self.assertEqual(actor.boat_id, moving.FALLBACK_BOAT)  # her own station has no boat to bring
        model = BOATS[moving.FALLBACK_BOAT]
        sx, _sy, sz = seat(model, "sit_fish")
        serial = actor.pose_serial
        hull = np.concatenate([face.pts for face in actor.boat_faces])
        self.assertLess(float(np.hypot(hull[:, 0] - npc.anchor.x, hull[:, 2] - npc.anchor.z).max()), 12.0)
        long_axis = np.ptp(hull[:, 2]) > np.ptp(hull[:, 0])  # bow along +z at yaw 0
        actor.pose_to(npc.anchor.x + 10.0, npc.anchor.z, math.pi / 2)
        self.assertEqual(actor.pose_serial, serial + 1)
        hull = np.concatenate([face.pts for face in actor.boat_faces])
        self.assertLess(float(np.hypot(hull[:, 0] - npc.anchor.x - 10.0, hull[:, 2] - npc.anchor.z).max()), 12.0)
        self.assertEqual(np.ptp(hull[:, 0]) > np.ptp(hull[:, 2]), long_axis)  # turned to +x
        # The seat turns with the bow: at yaw π/2 forward is +x.
        self.assertAlmostEqual(actor.x, npc.anchor.x + 10.0 + sz, places=4)
        self.assertAlmostEqual(actor.z, npc.anchor.z - sx, places=4)
        actor.pose_to(npc.anchor.x + 10.0, npc.anchor.z, math.pi / 2)
        self.assertEqual(actor.pose_serial, serial + 1)  # unchanged: no new upload
        # Hailing finds the cat where its boat is, not at its anchor.
        from .dialogue import nearby_npc
        h.state.npcs = (npc,)
        m = h.state.moving
        m["x"], m["z"] = npc.anchor.x + 300.0, npc.anchor.z
        h.state.x, h.state.z, h.state.speed = m["x"] + 5.0, m["z"], 0.0
        self.assertIs(nearby_npc(h.state), npc)

    # --- validation and words -----------------------------------------------------------------

    def test_the_validator_knows_moving_tasks(self):
        good = main("mq_briar_3", "marigold", [move("briar:marigold_swim", "follow", "marigold",
                                                     lines={"wait": "Wait for me!"})])
        self.assertEqual(task_errors([good]), [])
        for objective, words in (
                ({"type": "move_with", "mode": "swim", "path_id": "briar:marigold_swim"}, "mode"),
                ({"type": "move_with", "mode": "follow", "path_id": "briar:nowhere"}, "path"),
                ({"type": "move_with", "mode": "follow"}, "path_id"),
                ({"type": "move_with", "mode": "follow", "path_id": "cedar:kit_loop"}, "cross_lake")):
            with self.subTest(objective=objective):
                found = "\n".join(task_errors([main("mq_briar_3", "marigold", [task(objective, npc="marigold")])]))
                self.assertIn(words, found)
        # A wait line belongs to a moving task or a slow-sail one.
        nap = task({"type": "catnap", "zone_id": "briar:open"}, lines={"wait": "Wait for me!"})
        self.assertIn("wait", "\n".join(task_errors([main("mq_briar_3", "marigold", [nap])])))
        slow = task({"type": "travel_distance", "zone_id": "briar:open", "distance_m": 100, "max_speed": 0.5},
                    lines={"wait": "Slower. Slower. There."})
        self.assertEqual(task_errors([main("mq_briar_3", "marigold", [slow])]), [])

    def test_a_slow_sail_cats_wait_line_says_it_in_place_of_bots_bark(self):
        line = "Oh no, you're fast too. Slower. Slower. There. I'm learning from both of us."
        h = TaskHarness(self, [main("mq_nebula_2", "rigel", [task(
            {"type": "travel_distance", "zone_id": "nebula:open", "distance_m": 300, "max_speed": 0.5},
            npc="rigel", lines={"wait": line})], lake="nebula")], lake="nebula")
        h.accept("mq_nebula_2")
        for _ in range(3):
            h.emit(type="boat.move", lake_id="nebula", zone_id="nebula:open", distance_m=20.0,
                   player_controlled=True, propulsion="motor", speed_fraction=0.9)
        self.assertEqual(toasts(h).count(f"Rigel: {line}"), 1)  # once, not every frame
        self.assertNotIn("Bot: A little slower, please. We are being slow on purpose today.", toasts(h))

    def test_the_fill_is_the_scripts_words_and_exported(self):
        import re
        from .barks import FILLS
        from .questaudit import strings
        from .test_extensions import ROOT
        text = (ROOT / "docs/v1/expansion/C0-SCRIPT-FRAME.md").read_text(encoding="utf-8")
        script = dict(re.findall(r"`(fill\.[a-z_.]+)` · NEW[^\n]*\n\*\*Neighbor:\*\* ([^\n]+)", text))
        for fill_id, line in FILLS.items():
            self.assertEqual(line, script[fill_id].strip(), fill_id)
        rows = {row["id"]: row for row in strings()}
        self.assertEqual((rows["fill.wait"]["speaker"], rows["fill.wait"]["text"]), ("Neighbor", WAIT_FILL))


if __name__ == "__main__":
    unittest.main()
