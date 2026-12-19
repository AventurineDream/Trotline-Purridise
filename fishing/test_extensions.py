"""Expansion data and small extensions (PR 2): the satchel (M5), map data (M6), retrieve (M7), place
and collect (M8), livewell hand-offs (M9), observe (M10) and the remaining small extensions (M11).

Quest rows here are authored for the test against the real roster, lakes and places, like
test_tasks'. The shipped content gains its main and side quests in PR 5.
"""
from copy import deepcopy
from pathlib import Path
import re
import unittest
from unittest.mock import patch

import math

from . import placing, satchel
from .content import EXPANSION_PLACES, HIDDEN_PLACES, load_content
from .lakes import path, place
from .questaudit import item_problems, path_samples, strings, water_problems
from .test_tasks import TaskHarness, chat_texts, main, nap, task_errors
from .test_quests_v2 import Worlds
from .ui import quest_journal_details

ROOT = Path(__file__).resolve().parents[1]


def talk(npc, **extra):
    return {"objective": {"type": "talk_to", "npc_id": npc, **extra}, "npc_id": npc, "journal": f"See {npc}."}


def hail(h, npc, lake="briar"):
    h.emit(type="npc.hail", npc_id=npc, lake_id=lake)


class Satchel(Worlds):
    """M5 (B2): quest items ride in the satchel, are handed over, and are never lost."""

    def test_the_25_items_are_the_scripts_words(self):
        script = (ROOT / "docs/v1/expansion/C0-SCRIPT-FRAME.md").read_text(encoding="utf-8")
        words = {}
        for match in re.finditer(r"`ui\.item\.([a-z_]+)\.(name|desc)` · NEW — (.+?)  $", script, re.M):
            words.setdefault(match.group(1), {})[match.group(2)] = match.group(3)
        items = load_content().quest_items
        self.assertEqual(len(items), 25)
        self.assertEqual(list(items), list(words))
        for item_id, row in items.items():
            self.assertEqual({"name": row["name"], "desc": row["desc"]}, words[item_id], item_id)
        # They are listed as UI strings, after the 29 of uistrings.py.
        rows = [row for row in strings() if row["id"].startswith("ui.item.")]
        self.assertEqual(len(rows), 50)
        self.assertEqual(rows[0]["id"], "ui.item.crayon_tin.name")

    def test_fetch_puts_items_in_the_satchel(self):
        h = TaskHarness(self, [main("mq_briar_2", "old_gus", [talk("silas", grants={"birdhouse": 3}),
                                                              nap(npc="old_gus")])])
        h.accept("mq_briar_2")
        hail(h, "willow")
        self.assertEqual(satchel.count(h.state, "birdhouse"), 0)
        hail(h, "silas")
        self.assertEqual(h.step("mq_briar_2"), 1)
        self.assertEqual(h.state.v2["satchel"], [{"item_id": "birdhouse", "quest_id": "mq_briar_2", "count": 3}])
        self.assertIn("Added to the satchel · Birdhouse", [t for t, _ in h.state.toasts])

    def test_deliver_waits_for_the_items_then_hands_them_over(self):
        rows = [main("mq_cedar_2", "captain_maeve", [talk("sparky", consumes={"practice_buoy": 1}),
                                                     nap("cedar:open", npc="captain_maeve")], lake="cedar")]
        h = TaskHarness(self, rows, lake="cedar")
        h.accept("mq_cedar_2")
        hail(h, "sparky", "cedar")
        self.assertEqual(h.step("mq_cedar_2"), 0)  # nothing aboard: the task stays open
        satchel.add(h.state, h.content, "mq_cedar_2", "practice_buoy", 1)
        hail(h, "sparky", "cedar")
        self.assertEqual(h.step("mq_cedar_2"), 1)
        self.assertEqual(satchel.count(h.state, "practice_buoy"), 0)
        self.assertIn("Handed over · Practice buoy", [t for t, _ in h.state.toasts])

    def test_trade_takes_one_thing_and_gives_another(self):
        rows = [main("mq_crater_3", "basalt_bea", [talk("basalt_bea", consumes={"pumice_stone": 1},
                                                        grants={"glass_pebble": 1}), nap("crater:open")],
                     lake="crater")]
        h = TaskHarness(self, rows, lake="crater")
        h.accept("mq_crater_3")
        satchel.add(h.state, h.content, "mq_crater_3", "pumice_stone", 1)
        hail(h, "basalt_bea", "crater")
        self.assertEqual(satchel.quest_items(h.state, "mq_crater_3"), [("glass_pebble", 1)])

    def test_items_are_never_sold_dropped_or_lost(self):
        h = TaskHarness(self, [main("mq_briar_2", "old_gus", [talk("silas", grants={"birdhouse": 3}),
                                                              nap(npc="old_gus")])])
        h.accept("mq_briar_2")
        hail(h, "silas")
        load = h.state.well_load()
        h.state.sell_all()
        h.state.catnap(self.worlds["briar"], forced=True)
        self.assertEqual(h.state.well_load(), load)  # no weight, not in the livewell
        h.reload(self)
        self.assertEqual(satchel.count(h.state, "birdhouse"), 3)

    def test_a_missing_item_comes_back_on_its_givers_hail(self):
        rows = [main("mq_briar_2", "old_gus", [talk("silas", grants={"birdhouse": 1}),
                                               talk("willow", consumes={"birdhouse": 1})])]
        h = TaskHarness(self, rows)
        h.accept("mq_briar_2")
        hail(h, "silas")
        h.state.v2["satchel"] = []  # a save with the task open but no item (a bug)
        hail(h, "willow")
        self.assertEqual(h.step("mq_briar_2"), 1)
        hail(h, "silas")
        self.assertEqual(satchel.count(h.state, "birdhouse"), 1)
        hail(h, "willow")
        self.assertEqual(h.status("mq_briar_2"), "ready")

    def test_finishing_a_quest_clears_its_items(self):
        from .dialogue import _claim_and_pay
        rows = [main("mq_briar_1", "pip_pebble", [nap(npc="pip_pebble", reward={"quest_items": {"crayon_tin": 1}})])]
        h = TaskHarness(self, rows)
        h.accept("mq_briar_1")
        h.nap()
        self.assertEqual(satchel.count(h.state, "crayon_tin"), 1)
        self.assertEqual(h.status("mq_briar_1"), "ready")
        self.assertTrue(_claim_and_pay(h.state, h.content, "mq_briar_1"))
        self.assertEqual(h.state.v2["satchel"], [])

    def test_a_cooked_gift_rides_along(self):
        rows = [main("mq_crater_2", "nyx", [talk("ashby", consumes={"mineral_broth": 1})], lake="crater"),
                main("mq_nebula_4", "orion_cat", [talk("selene", consumes={"moon_spoon": 1})], lake="nebula")]
        h = TaskHarness(self, rows, lake="crater")
        h.accept("mq_crater_2")
        h.emit(type="cook_dish", dish_id="mineral_broth", lake_id="crater")
        self.assertEqual(satchel.quest_items(h.state, "mq_crater_2"), [("mineral_broth", 1)])
        h.emit(type="cook_dish", dish_id="mineral_broth", lake_id="crater")
        self.assertEqual(satchel.count(h.state, "mineral_broth"), 1)  # one is enough
        hail(h, "ashby", "crater")
        self.assertEqual(h.status("mq_crater_2"), "ready")
        h.state.narrative.quests.pop("mq_nebula_4", None)
        from .quests import accept_quest
        with patch("fishing.quests.requirements_met", return_value=True):
            self.assertTrue(accept_quest(h.state, h.content, "mq_nebula_4"))
        h.emit(type="cook_dish", dish_id="moon_pudding", lake_id="nebula")
        self.assertEqual(satchel.quest_items(h.state, "mq_nebula_4"), [("moon_spoon", 1)])

    def test_the_validator_and_check_3_know_quest_items(self):
        bad = main("mq_briar_2", "old_gus", [talk("silas", grants={"kettle": 1}),
                                             nap(npc="old_gus", reward={"quest_items": {"spoon": 1}})])
        found = "\n".join(task_errors([bad]))
        self.assertIn("unknown quest item 'kettle'", found)
        self.assertIn("unknown quest item 'spoon'", found)
        early = main("mq_briar_2", "old_gus", [talk("willow", consumes={"birdhouse": 1}),
                                               talk("silas", grants={"birdhouse": 1})])
        content = load_content()
        quests = {"mq_briar_2": early}
        self.assertEqual(item_problems(quests, content.cats, items=content.quest_items),
                         ["mq_briar_2.t1: hands over 1 birdhouse before the quest gives 0"])
        late = deepcopy(early)
        late["tasks"].reverse()
        self.assertEqual(item_problems({"mq_briar_2": late}, content.cats, items=content.quest_items), [])
        cooked = main("mq_nebula_4", "orion_cat", [talk("selene", consumes={"moon_spoon": 1})], lake="nebula")
        self.assertEqual(item_problems({"mq_nebula_4": cooked}, content.cats, items=content.quest_items), [])

    def test_the_journal_shows_the_satchel_strip(self):
        h = TaskHarness(self, [main("mq_briar_2", "old_gus", [talk("silas", grants={"birdhouse": 3}),
                                                              nap(npc="old_gus")])])
        h.accept("mq_briar_2")
        detail = quest_journal_details(h.state, h.content, "mq_briar_2")
        self.assertEqual(detail["satchel"], ["Satchel", "Nothing in the satchel."])
        hail(h, "silas")
        detail = quest_journal_details(h.state, h.content, "mq_briar_2")
        self.assertEqual(detail["satchel"],
                         ["Satchel", "Birdhouse ×3 — One of Silas's. Built for wrens, or anyone polite."])


# Cedar's spillway has no geometry of its own. It stands where the lake narrows to its outlet at the
# south tip, past the dam riprap's south end (an assumption for Aven, PR 2).
SPILLWAY = (540.0, -1290.0)
# Bot's scout reach with the slowest scout factor (bot.py SCOUT_RANGE 140 m) less a safety margin.
SCOUT_REACH = 115.0


def _point(ref):
    kind, row = place(ref)
    if "x" in row:
        return float(row["x"]), float(row["z"])
    pts = row["points"]
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


class MapData(Worlds):
    """M6 (B §5): the expansion's waypoints, areas and paths, all on open water."""

    def refs(self, kinds=("waypoint", "area")):
        return [f"{lake}:{pid}" for lake, rows in EXPANSION_PLACES.items()
                for pid, kind in rows.items() if kind in kinds]

    def test_every_place_is_in_water_and_hidden_spots_are_unnamed(self):
        refs = self.refs()
        self.assertEqual(len(refs), 37)
        step = {"type": "visit_zones", "waypoint_ids": [r for r in refs if place(r)[0] == "waypoint"],
                "area_ids": [r for r in refs if place(r)[0] == "area"]}
        quest = main("mq_briar_2", "old_gus", [{"objective": step, "journal": "Go."}])
        self.assertEqual(water_problems({"mq_briar_2": quest}, world=self.worlds.get), [])
        for ref in refs:
            kind, row = place(ref)
            world = self.worlds[ref.partition(":")[0]]
            if kind == "waypoint":
                self.assertTrue(world.navigable(row["x"], row["z"]), ref)
            self.assertEqual(bool(row.get("hidden")), ref in HIDDEN_PLACES, ref)
            self.assertEqual("name" in row, ref not in HIDDEN_PLACES, ref)

    def test_none_is_near_the_spillway(self):
        for ref in self.refs():
            if ref.startswith("cedar:"):
                self.assertGreater(math.dist(_point(ref), SPILLWAY), 150.0, ref)
        for ref in self.refs(("path",)):
            if ref.startswith("cedar:"):
                for point in path_samples(path(ref)):
                    self.assertGreater(math.dist(point, SPILLWAY), 150.0, ref)

    def test_the_blue_jug_is_in_scout_reach_of_the_drift_line(self):
        jug, buoy = _point("cedar:blue_jug"), _point("cedar:drift_buoy_3")
        self.assertLessEqual(math.dist(jug, buoy), SCOUT_REACH)
        # Past the drift line, toward the dam: Bot fetches it, the boat stays behind the buoys.
        self.assertLess(jug[1], max(_point(f"cedar:drift_buoy_{i}")[1] for i in (1, 2, 3)))
        self.assertEqual(self.worlds["cedar"].zone_at(*jug), "rocks")

    def test_beas_cedar_stone_is_at_the_far_end_of_the_riprap(self):
        world = self.worlds["cedar"]
        stone = _point("cedar:bea_stone")
        self.assertEqual(world.zone_at(*stone), "rocks")
        riprap = [(x, z) for x in range(250, 700, 6) for z in range(-1350, -1050, 6)
                  if world.zone_at(x, z) == "rocks" and world.navigable(x, z)]
        far = sorted(math.dist(p, SPILLWAY) for p in riprap)
        # Among the farthest tenth of the riprap's open water from the spillway.
        self.assertGreaterEqual(math.dist(stone, SPILLWAY), far[int(len(far) * 0.9)])

    def test_every_path_segment_stays_in_open_water(self):
        refs = self.refs(("path",))
        self.assertEqual(len(refs), 9)
        for ref in refs:
            row = path(ref)
            world = self.worlds[ref.partition(":")[0]]
            for x, z in path_samples(row):
                self.assertTrue(world.navigable(x, z), f"{ref} at {x:.0f},{z:.0f}")
                self.assertGreaterEqual(-float(world.shore_sd(x, z)), 5.0, f"{ref} at {x:.0f},{z:.0f}")
        follow = main("mq_briar_2", "old_gus", [{"objective": {"type": "visit_zones", "zone_ids": ["briar:reeds"],
                                                               "path_id": "briar:marigold_swim"},
                                                 "journal": "Go."}])
        self.assertEqual(water_problems({"mq_briar_2": follow}, world=self.worlds.get), [])
        follow["tasks"][0]["objective"]["path_id"] = "briar:nowhere"
        self.assertEqual(water_problems({"mq_briar_2": follow}, world=self.worlds.get),
                         ["mq_briar_2.t1: briar:nowhere is not a path"])

    def test_nothing_solid_stands_in_the_way_and_the_reed_points_are_in_the_channels(self):
        from . import questprops
        for lake, rows in EXPANSION_PLACES.items():
            solid = self.worlds[lake].solid_props
            for pid, kind in rows.items():
                ref = f"{lake}:{pid}"
                points = path_samples(path(ref)) if kind == "path" else [_point(ref)]
                for x, z in points:
                    if len(solid):
                        gap = min(math.hypot(sx - x, sz - z) - r for sx, sz, r in solid)
                        self.assertGreaterEqual(gap, 3.0, ref)
        # The Reed Passage runs south to north along its channels; Marigold's seep is in the west one.
        passage = questprops.reed_passage(self.worlds["briar"])
        for pid in ("reed_passage_south", "reed_passage_north", "reed_seep"):
            self.assertTrue(questprops.in_channel(passage, *_point(f"briar:{pid}")), pid)
        swim = path("briar:marigold_swim")["points"]
        for x, z in path_samples({"points": swim[1:]}):
            self.assertTrue(questprops.in_channel(passage, x, z), (x, z))

    def test_a_riddle_spot_is_not_on_the_chart(self):
        from .questmarks import _ref_mark
        world = self.worlds["cedar"]
        self.assertIsNone(_ref_mark(world, "cedar:quill_glint", quest_id="q", title="Q", lake_id="cedar"))
        mark = _ref_mark(world, "cedar:blue_jug", quest_id="q", title="Q", lake_id="cedar")
        self.assertEqual(mark.kind, "waypoint")


def scout_at(h, ref, minute=None):
    """Bot's report delivered at a place, as bot.update sends it."""
    kind, row = place(ref)
    lake = ref.partition(":")[0]
    h.emit(type="bot.scout_complete", lake_id=lake, zone_id=f"{lake}:open", depth_class="middling",
           report_delivered=True, x=float(row["x"]), z=float(row["z"]),
           **({} if minute is None else {"game_minute": minute}))


def retrieve(refs, grants, npc=None):
    return {"objective": {"type": "scout_report", "waypoint_ids": refs, "grants": grants}, "npc_id": npc,
            "journal": "Help Bot."}


def place_task(item, refs, npc=None, **extra):
    return {"objective": {"type": "place", "item_id": item, "waypoint_ids": refs, **extra}, "npc_id": npc,
            "journal": "Set it."}


def clock(hour):
    """Elapsed game minutes on day one at `hour` o'clock (minute 0 is 06:00)."""
    from .quests import CLOCK_START
    return (hour * 60 - CLOCK_START) % 1440


def at(h, ref, offset=0.0):
    row = place(ref)[1]
    h.state.x, h.state.z = float(row["x"]) + offset, float(row["z"])


class Retrieve(Worlds):
    """M7 (B3): Bot brings a lost thing up at a retrieve mark; it goes in the satchel."""

    def test_bot_brings_the_tin_up_once(self):
        h = TaskHarness(self, [main("mq_briar_1", "pip_pebble", [retrieve(["briar:crayon_tin"], {"crayon_tin": 1}),
                                                                nap(npc="pip_pebble")])])
        h.accept("mq_briar_1")
        scout_at(h, "briar:snag_1")  # elsewhere: nothing
        self.assertEqual(satchel.count(h.state, "crayon_tin"), 0)
        scout_at(h, "briar:crayon_tin")
        self.assertEqual(h.step("mq_briar_1"), 1)
        self.assertEqual(satchel.quest_items(h.state, "mq_briar_1"), [("crayon_tin", 1)])
        self.assertIn("Added to the satchel · Crayon tin", [t for t, _ in h.state.toasts])
        self.assertTrue(placing.taken(h.state, "briar:crayon_tin"))
        scout_at(h, "briar:crayon_tin")
        self.assertEqual(satchel.count(h.state, "crayon_tin"), 1)

    def test_each_mark_counts_once_across_lakes(self):
        refs = ["briar:bea_stone", "cedar:bea_stone", "flathead:bea_stone"]
        h = TaskHarness(self, [main("sq_bea", "basalt_bea", [retrieve(refs, {"lake_stone": 1})], kind="side",
                                    lake="crater", cross_lake=["briar", "cedar", "flathead"])], lake="crater")
        h.accept("sq_bea")
        for _ in range(2):
            scout_at(h, "briar:bea_stone")
        self.assertEqual(satchel.count(h.state, "lake_stone"), 1)
        scout_at(h, "cedar:bea_stone")
        self.assertEqual(h.step("sq_bea"), 0)
        scout_at(h, "flathead:bea_stone")
        self.assertEqual(satchel.count(h.state, "lake_stone"), 3)
        self.assertEqual(h.status("sq_bea"), "ready")
        self.assertEqual(set(placing.placed(h.state)), set(refs))

    def test_windows_still_count_each_mark_once_for_the_item(self):
        step = retrieve(["briar:crayon_tin"], {"crayon_tin": 1})
        step["objective"]["windows"] = [[360, 720], [1080, 1380]]
        h = TaskHarness(self, [main("mq_briar_1", "pip_pebble", [step, nap(npc="pip_pebble")])])
        h.accept("mq_briar_1")
        scout_at(h, "briar:crayon_tin", minute=clock(8))
        scout_at(h, "briar:crayon_tin", minute=clock(19))
        self.assertEqual(h.step("mq_briar_1"), 1)
        self.assertEqual(satchel.count(h.state, "crayon_tin"), 1)

    def test_a_plain_scout_report_changes_nothing_else(self):
        h = TaskHarness(self, [main("mq_briar_1", "pip_pebble", [
            {"objective": {"type": "scout_report", "waypoint_ids": ["briar:crayon_tin"]}, "npc_id": None,
             "journal": "Scout."},
            nap(npc="pip_pebble")])])
        h.accept("mq_briar_1")
        scout_at(h, "briar:crayon_tin")
        self.assertEqual(h.step("mq_briar_1"), 1)
        self.assertEqual(h.state.v2["satchel"], [])
        self.assertEqual(h.state.v2["placed"], {})

    def test_the_validator_and_check_3_know_retrieves(self):
        bad = main("mq_briar_1", "pip_pebble", [{"objective": {"type": "scout_report", "zone_id": "briar:flats",
                                                               "grants": {"crayon_tin": 1}}, "npc_id": None,
                                                 "journal": "Scout."}])
        self.assertIn("a retrieve needs waypoint_ids", "\n".join(task_errors([bad])))
        content = load_content()
        rings = ["nebula:survey_ring_1", "nebula:survey_ring_2", "nebula:survey_ring_3"]
        quest = main("mq_nebula_5", "astra_9", [retrieve(rings, {"survey_buoys": 1}),
                                                talk("astra_9", consumes={"survey_buoys": 3})], lake="nebula")
        self.assertEqual(item_problems({"mq_nebula_5": quest}, content.cats, items=content.quest_items), [])


class PlaceAndCollect(Worlds):
    """M8 (B4): a satchel item set at a mark stays there; a collect takes a standing prop away."""

    def birdhouses(self):
        h = TaskHarness(self, [main("mq_briar_3", "silas", [talk("silas", grants={"birdhouse": 3}),
                                                            place_task("birdhouse", [f"briar:snag_{i}" for i in (1, 2, 3)]),
                                                            nap(npc="silas")])])
        h.accept("mq_briar_3")
        return h

    def test_the_prompt_shows_only_with_the_item_and_near_the_mark(self):
        h = self.birdhouses()
        world = self.worlds["briar"]
        at(h, "briar:snag_1")
        hail(h, "silas")  # the birdhouses, then the place task
        self.assertEqual(h.step("mq_briar_3"), 1)
        self.assertEqual(placing.prompt(placing.spot(h.state, world, h.content)), "{key}  Hang the birdhouse")
        at(h, "briar:snag_1", offset=12.0)
        self.assertIsNone(placing.spot(h.state, world, h.content))
        at(h, "briar:snag_1", offset=7.5)
        self.assertIsNotNone(placing.spot(h.state, world, h.content))
        h.state.v2["satchel"] = []
        self.assertIsNone(placing.spot(h.state, world, h.content))
        self.assertFalse(placing.act(h.state, world, h.content))

    def test_placing_each_mark_finishes_the_task_and_the_props_stay(self):
        from .questprops import state_faces
        h = self.birdhouses()
        world = self.worlds["briar"]
        hail(h, "silas")
        solid = world.solid_props.copy()
        before = len(state_faces(h.state, world))
        for i in (1, 2, 3):
            at(h, f"briar:snag_{i}")
            self.assertTrue(placing.act(h.state, world, h.content))
            self.assertFalse(placing.act(h.state, world, h.content))  # this snag has its birdhouse
            self.assertEqual(placing.item_at(h.state, f"briar:snag_{i}"), "birdhouse")
            if i == 2:
                from .questmarks import marks
                self.assertEqual([(m.label, m.done) for m in marks(h.state, world, h.content)],
                                 [("Snag 1", True), ("Snag 2", True), ("Snag 3", False)])
        self.assertEqual(h.step("mq_briar_3"), 2)
        self.assertEqual(satchel.count(h.state, "birdhouse"), 0)
        self.assertNotIn("Handed over · Birdhouse", [t for t, _ in h.state.toasts])  # the prop says it
        self.assertEqual(len(state_faces(h.state, world)), before + 3 * 18)
        h.reload(self)
        self.assertEqual(len(state_faces(h.state, world)), before + 3 * 18)
        # Scenery only: nothing new to run into.
        self.assertTrue((world.solid_props == solid).all())

    def test_a_window_waits_for_dark(self):
        rows = [main("mq_crater_4", "fumi", [talk("fumi", grants={"paper_lantern": 3}),
                                             place_task("paper_lantern", [f"crater:bath_lantern_{i}" for i in (1, 2, 3)],
                                                        windows=[[1200, 360]])], lake="crater")]
        h = TaskHarness(self, rows, lake="crater")
        world = self.worlds["crater"]
        h.accept("mq_crater_4")
        hail(h, "fumi", "crater")
        at(h, "crater:bath_lantern_1")
        h.state.game_minutes = clock(14)
        found = placing.spot(h.state, world, h.content)
        self.assertEqual(placing.prompt(found), "Hang the lantern · After dark")
        self.assertTrue(placing.act(h.state, world, h.content))  # the key is used, the lantern waits
        self.assertEqual(placing.placed(h.state), {})
        h.state.game_minutes = clock(21)
        self.assertEqual(placing.prompt(placing.spot(h.state, world, h.content)), "{key}  Hang the lantern")
        placing.act(h.state, world, h.content)
        self.assertEqual(placing.item_at(h.state, "crater:bath_lantern_1"), "paper_lantern")

    def test_lanterns_light_at_dusk(self):
        from .questprops import state_faces
        h = TaskHarness(self, [main("mq_crater_4", "fumi", [nap("crater:open")], lake="crater")], lake="crater")
        world = self.worlds["crater"]
        placing.put(h.state, "crater:bath_lantern_1", "paper_lantern")
        day = state_faces(h.state, world, {"night": 0.0})
        night = state_faces(h.state, world, {"night": 0.9})
        self.assertFalse(any(face.emissive for face in day))
        self.assertTrue(any(face.emissive for face in night))

    def test_collecting_removes_a_standing_prop(self):
        from .questprops import state_faces
        rings = ["nebula:survey_ring_1", "nebula:survey_ring_2", "nebula:survey_ring_3"]
        h = TaskHarness(self, [main("mq_nebula_5", "astra_9", [retrieve(rings, {"survey_buoys": 1}),
                                                               nap("nebula:open")], lake="nebula")], lake="nebula")
        world = self.worlds["nebula"]
        standing = len(state_faces(h.state, world))
        h.accept("mq_nebula_5")
        scout_at(h, "nebula:survey_ring_2")
        self.assertEqual(len(state_faces(h.state, world)), standing - 9 * 6)
        self.assertEqual(satchel.count(h.state, "survey_buoys"), 1)

    def test_the_blue_jug_moves_from_the_riprap_to_its_mark(self):
        from .questprops import state_faces
        rows = [main("mq_cedar_3", "doc_barnaby", [retrieve(["cedar:blue_jug"], {"blue_jug": 1}),
                                                   place_task("blue_jug", ["cedar:jug_mark"])], lake="cedar")]
        h = TaskHarness(self, rows, lake="cedar")
        world = self.worlds["cedar"]
        h.accept("mq_cedar_3")

        def jug_near(ref):
            row = place(ref)[1]
            return any(math.hypot(float(f.pts[:, 0].mean()) - row["x"], float(f.pts[:, 2].mean()) - row["z"]) < 1
                       for f in state_faces(h.state, world))
        self.assertTrue(jug_near("cedar:blue_jug"))
        self.assertFalse(jug_near("cedar:jug_mark"))
        scout_at(h, "cedar:blue_jug")
        at(h, "cedar:jug_mark")
        self.assertEqual(placing.prompt(placing.spot(h.state, world, h.content)), "{key}  Set the jug")
        placing.act(h.state, world, h.content)
        self.assertFalse(jug_near("cedar:blue_jug"))
        self.assertTrue(jug_near("cedar:jug_mark"))
        self.assertEqual(h.status("mq_cedar_3"), "ready")

    def test_the_validator_knows_place_steps(self):
        found = "\n".join(task_errors([main("mq_briar_3", "silas", [
            place_task("towel", ["briar:snag_1"]),
            place_task("dock_lantern", ["briar:dock_lantern_1"], windows=[[360, 720]]),
            place_task("birdhouse", ["briar:landing_edge"])])]))
        self.assertIn("has no place prompt (ui.place.*)", found)
        self.assertIn("a place window starts after dark (18:00)", found)
        self.assertIn("unknown waypoint 'briar:landing_edge'", found)
        content = load_content()
        early = main("mq_briar_3", "silas", [place_task("birdhouse", ["briar:snag_1", "briar:snag_2"]),
                                             talk("silas", grants={"birdhouse": 2})])
        self.assertEqual(item_problems({"mq_briar_3": early}, content.cats, items=content.quest_items),
                         ["mq_briar_3.t1: hands over 2 birdhouse before the quest gives 0"])


def fish(species="bluegill", lake="briar", weight=0.6):
    from .sim import Catch
    return Catch(species, weight, 0.8, 0.0, "flats", "worm", 9.0, lake_id=lake, disposition="kept")


def show_task_row(npc, **filters):
    return {"objective": {"type": "show_fish", "npc_id": npc, **filters}, "npc_id": npc, "journal": "Show it."}


class LivewellHandOffs(Worlds):
    """M9 (B1): a cat looks at a fish you chose; a fish goes back where a task asks."""

    def harness(self, *tasks, lake="briar", giver="grandmother_whiskers", qid="mq_prologue"):
        h = TaskHarness(self, [main(qid, giver, list(tasks), lake=lake)], lake=lake)
        h.accept(qid)
        return h

    def chat(self, h, npc_id, lake="briar"):
        from .dialogue import open_conversation
        from .test_tasks import npc
        return open_conversation(npc(self.worlds[lake], npc_id), h.state, h.content, world=self.worlds[lake])

    def test_with_no_matching_fish_the_cat_asks_for_one_and_the_task_stays_open(self):
        h = self.harness(show_task_row("grandmother_whiskers", any=True), nap())
        chat = self.chat(h, "grandmother_whiskers")
        texts = chat_texts(chat, h.state, h.content)
        self.assertEqual(texts[-1], "Bring one by when you have it. I'm not going anywhere.")
        self.assertNotIn("choices", chat.node(h.content))
        self.assertEqual(h.step("mq_prologue"), 0)

    def test_show_fish_is_a_choice_then_a_pick_and_the_fish_stays(self):
        from .handoff import matching, show, show_task
        h = self.harness(show_task_row("grandmother_whiskers", group="panfish"), nap())
        h.state.well[:] = [fish("channel_catfish"), fish("bluegill")]
        chat = self.chat(h, "grandmother_whiskers")
        chat_texts(chat, h.state, h.content)
        node = chat.node(h.content)
        self.assertEqual([c["text"] for c in node["choices"]], ["Show fish"])
        self.assertFalse(chat.advance(h.state, h.content))  # the box closes for the picker
        self.assertEqual(chat.show, "mq_prologue")
        step = show_task(h.state, h.content, "grandmother_whiskers")[1]
        self.assertEqual(matching(h.state, step), [1])  # only the panfish
        self.assertFalse(show(h.state, h.content, "grandmother_whiskers", 0))
        self.assertTrue(show(h.state, h.content, "grandmother_whiskers", 1))
        self.assertEqual(h.step("mq_prologue"), 1)
        self.assertEqual(len(h.state.well), 2)  # shown, not taken
        self.assertEqual(h.state.narrative.quests["mq_prologue"].progress["shown"], "bluegill")

    def test_lake_and_give_filters(self):
        from .handoff import show
        h = self.harness(show_task_row("ingrid", group="trout", lake_id="flathead", give=True), nap("flathead:open"),
                         lake="flathead", giver="ingrid", qid="mq_flathead_3")
        h.state.well[:] = [fish("rainbow_trout", lake="cedar"), fish("rainbow_trout", lake="flathead")]
        self.assertFalse(show(h.state, h.content, "ingrid", 0))
        self.assertTrue(show(h.state, h.content, "ingrid", 1))
        self.assertEqual([c.lake_id for c in h.state.well], ["cedar"])  # `give` hands that one over

    def test_release_here_only_in_the_tasks_zone(self):
        from .handoff import release, release_here
        world = self.worlds["cedar"]
        h = self.harness(show_task_row("dr_alder", any=True), {"objective": {"type": "release_fish",
                                                                             "zone_id": "cedar:cypress"},
                                                               "npc_id": "belle_pecan", "journal": "Let it go."},
                         lake="cedar", giver="belle_pecan", qid="mq_cedar_3")
        h.state.well[:] = [fish("bluegill", lake="cedar")]
        from .handoff import show
        show(h.state, h.content, "dr_alder", 0)
        at(h, "cedar:doc_route_1")  # Creek channels
        self.assertFalse(release_here(h.state, world, h.content))
        self.assertFalse(release(h.state, world, h.content, 0))
        self.assertEqual(len(h.state.well), 1)
        h.state.x, h.state.z = _zone_point(world, "cypress")
        self.assertTrue(release_here(h.state, world, h.content))
        self.assertTrue(release(h.state, world, h.content, 0))
        self.assertEqual(h.state.well, [])
        self.assertEqual(h.status("mq_cedar_3"), "ready")
        self.assertIn("Released the bluegill. The book still counts it.", [t for t, _ in h.state.toasts])

    def test_fumis_lantern_takes_the_colour_of_the_fish_shown(self):
        from .handoff import show, species_colour
        from .questprops import state_faces
        world = self.worlds["crater"]
        h = self.harness(show_task_row("fumi", any=True),
                         place_task("your_lantern", ["crater:your_lantern"], windows=[[1200, 360]]),
                         lake="crater", giver="fumi", qid="mq_crater_3")
        h.state.well[:] = [fish("bluegill", lake="crater")]
        show(h.state, h.content, "fumi", 0)
        satchel.add(h.state, h.content, "mq_crater_3", "your_lantern", 1)
        at(h, "crater:your_lantern")
        h.state.game_minutes = clock(21)
        placing.act(h.state, world, h.content)
        self.assertEqual(placing.placed(h.state)["crater:your_lantern"], "your_lantern:bluegill")
        self.assertEqual(placing.item_at(h.state, "crater:your_lantern"), "your_lantern")
        colour = species_colour("bluegill", None)
        self.assertTrue(any(tuple(round(float(c), 4) for c in face.color) == tuple(round(c, 4) for c in colour)
                            for face in state_faces(h.state, world)))

    def test_the_validator_knows_hand_offs(self):
        found = "\n".join(task_errors([main("mq_prologue", "grandmother_whiskers", [
            show_task_row("grandmother_whiskers"),
            {"objective": {"type": "release_fish"}, "npc_id": None, "journal": "Go."},
            show_task_row("grandmother_whiskers", any=True, give=False)])]))
        self.assertIn("expected exactly one of species_id, group, any", found)
        self.assertIn("missing required field 'zone_id'", found)
        self.assertIn(".give: expected true", found)


def watch(minutes=20, npc=None, lines=None, **where):
    row = {"objective": {"type": "anchor_idle", "minutes": minutes, **where}, "npc_id": npc, "journal": "Watch."}
    if lines is not None:
        row["lines"] = lines
    return row


def beat_line(beat):
    return {"done": [{"fact": f"beat:{beat}", "text": f"Bot: The {beat} line.", "fallback": "silent"}]}


def sample(h, ref, elapsed, end, weather="clear", anchored=True, spans=None, x=None, z=None):
    """An anchor sample of `elapsed` game minutes ending at game minute `end`, at a place."""
    lake = ref.partition(":")[0]
    found = place(ref)
    if found is not None:
        x = float(found[1]["x"]) if x is None else x
        z = float(found[1]["z"]) if z is None else z
    h.emit(type="anchor.sample", lake_id=lake, zone_id=ref if found is None else f"{lake}:open",
           game_minute=end, elapsed_game_minutes=elapsed, anchored=anchored, engine_idle=True, weather=weather,
           weather_spans=spans or [[weather, elapsed]], x=x if x is not None else h.state.x,
           z=z if z is not None else h.state.z)


class Observe(Worlds):
    """M10 (B5): anchored watches with windows, weather and a place; drifting pauses, never resets;
    six scripted beats; and the planner's 3-day guarantee for every weather a task waits for."""

    def harness(self, *tasks, lake="briar", giver="grandmother_whiskers", qid="mq_prologue"):
        h = TaskHarness(self, [main(qid, giver, list(tasks), lake=lake)], lake=lake)
        h.accept(qid)
        return h

    def minutes(self, h, qid="mq_prologue"):
        return h.state.narrative.quests[qid].progress["data"].get("minutes", 0.0)

    def test_a_wait_that_leaves_its_window_pauses_then_resumes(self):
        h = self.harness(watch(20, waypoint_id="briar:reed_edge_1", windows=[[300, 420]]), talk("old_gus"))
        dawn = clock(5)
        sample(h, "briar:reed_edge_1", 10, dawn + 10)
        self.assertEqual(self.minutes(h), 10)
        sample(h, "briar:reed_edge_1", 10, dawn + 125)  # 06:55 to 07:05: the window closes at 07:00
        self.assertEqual(self.minutes(h), 15)
        sample(h, "briar:reed_edge_1", 60, dawn + 185)  # after the window: paused
        sample(h, "briar:reed_edge_1", 10, dawn + 1440 + 10, anchored=False)  # drifting: paused
        sample(h, "briar:reed_edge_1", 10, dawn + 1440 + 20, x=0.0, z=0.0)  # somewhere else: paused
        self.assertEqual(self.minutes(h), 15)
        self.assertEqual(h.step("mq_prologue"), 0)
        h.reload(self)
        sample(h, "briar:reed_edge_1", 5, dawn + 1440 + 30)  # the next dawn picks up where it stopped
        self.assertEqual(h.step("mq_prologue"), 1)

    def test_a_long_sample_counts_only_its_weather_inside_the_window(self):
        h = self.harness(watch(20, waypoint_id="crater:survey_marker", windows=[[1200, 0]], weather="clear"),
                         talk("sora"), lake="crater", giver="sora", qid="mq_crater_5")
        # A catnap from 19:00 to 21:00: clear all along, but only 20:00–21:00 is in the window.
        sample(h, "crater:survey_marker", 120, clock(21), spans=[["clear", 120]])
        self.assertEqual(h.step("mq_crater_5"), 1)
        h = self.harness(watch(20, waypoint_id="crater:survey_marker", windows=[[1200, 0]], weather="clear"),
                         talk("sora"), lake="crater", giver="sora", qid="mq_crater_5")
        sample(h, "crater:survey_marker", 30, clock(20) + 30, spans=[["fog", 15], ["clear", 15]])
        self.assertEqual(self.minutes(h, "mq_crater_5"), 15)
        h = self.harness(watch(10, area_id="nebula:calm_reflection", weather=["fog", "mist"]), talk("astra_9"),
                         lake="nebula", giver="astra_9", qid="mq_nebula_1")
        sample(h, "nebula:calm_reflection", 20, 200, spans=[["clear", 12], ["mist", 8]])
        self.assertEqual(self.minutes(h, "mq_nebula_1"), 8)

    def test_the_old_continuous_wait_still_resets(self):
        h = self.harness({"objective": {"type": "anchor_idle", "zone_id": "briar:open", "continuous_game_minutes": 30},
                          "npc_id": None, "journal": "Wait."}, talk("old_gus"))
        sample(h, "briar:open", 20, 20)
        sample(h, "briar:open", 5, 25, anchored=False)
        sample(h, "briar:open", 20, 45)
        self.assertEqual(h.step("mq_prologue"), 0)
        sample(h, "briar:open", 10, 55)
        self.assertEqual(h.step("mq_prologue"), 1)

    def test_tool_use_can_wait_for_its_window(self):
        h = self.harness({"objective": {"type": "tool_use", "tool_id": "thermo_scanner", "windows": [[300, 540]]},
                          "npc_id": None, "journal": "Scan."}, talk("old_gus"))
        h.emit(type="tool.use", tool_id="thermo_scanner", lake_id="briar", zone_id="briar:open", game_minute=clock(12))
        self.assertEqual(h.step("mq_prologue"), 0)
        h.emit(type="tool.use", tool_id="thermo_scanner", lake_id="briar", zone_id="briar:open",
               game_minute=clock(6) + 1440)
        self.assertEqual(h.step("mq_prologue"), 1)

    BEATS = (("heron_flight_north", "briar", "briar:reed_edge_1"), ("crumb_drift", "briar", "briar:reed_seep"),
             ("firefly_lane", "briar", "briar:reed_edge_2"), ("spring_steam", "crater", "crater:bath_lantern_1"),
             ("marker_glint", "crater", "crater:survey_marker"),
             ("reflection_wobble", "nebula", "nebula:calm_reflection"))

    def play_beat(self, beat, lake, ref, *, reduced=False, reload=True):
        from . import beats
        key = "area_id" if place(ref)[0] == "area" else "waypoint_id"
        giver = {"briar": "grandmother_whiskers", "crater": "sora", "nebula": "astra_9"}[lake]
        qid = {"briar": "mq_prologue", "crater": "mq_crater_5", "nebula": "mq_nebula_1"}[lake]
        h = self.harness(watch(20, lines=beat_line(beat), beat=beat, **{key: ref}), talk(giver),
                         lake=lake, giver=giver, qid=qid)
        h.state.v2.setdefault("settings", {})["reduced_motion"] = reduced
        at(h, ref)
        sample(h, ref, 10, 10)
        self.assertIsNone(beats.playing(h.state))  # not yet: the last third starts at 13⅓ minutes
        sample(h, ref, 4, 14)
        played = h.state.narrative.quests[qid].progress["data"].get("beats")
        if reload:
            h.reload(self)  # reloads on Briar
        sample(h, ref, 6, 20)
        self.assertEqual(h.step(qid), 1)
        return h, played

    def test_each_beat_plays_once_in_the_last_third_and_its_line_shows(self):
        from . import ambient, beats
        for beat, lake, ref in self.BEATS:
            with self.subTest(beat=beat):
                h, played = self.play_beat(beat, lake, ref, reload=False)
                self.assertEqual(played, [beat])
                self.assertEqual(beats.playing(h.state), beat)
                world = self.worlds[lake]
                h.state.anim += beats.DURATION / 2  # halfway through
                drawn = beats.faces(h.state, world)
                self.assertTrue(0 < len(drawn) <= beats.MAX_BEAT_FACES, len(drawn))
                for night in (180, 900):  # 21:00 and 09:00: fireflies or dragonflies, and the birds
                    h.state.game_minutes = night
                    self.assertLessEqual(len(ambient.faces(h.state, world)), ambient.MAX_FACES)
                self.assertIn(f"Bot: The {beat} line.", [t for t, _ in h.state.toasts])
                h.state.anim += beats.DURATION / 2 + 1
                self.assertIsNone(beats.playing(h.state))
                self.assertEqual(beats.faces(h.state, world), [])

    def test_a_reload_mid_watch_never_plays_a_beat_twice(self):
        from . import beats
        with patch.object(beats, "play", wraps=beats.play) as play:
            _h, played = self.play_beat("heron_flight_north", "briar", "briar:reed_edge_1")
        self.assertEqual(played, ["heron_flight_north"])
        self.assertEqual(play.call_count, 1)

    def test_with_effects_off_crumb_drift_does_not_play_and_its_line_is_silent(self):
        from . import beats
        h, played = self.play_beat("crumb_drift", "briar", "briar:reed_seep", reduced=True, reload=False)
        self.assertEqual(played, [])
        self.assertIsNone(beats.playing(h.state))
        self.assertNotIn("Bot: The crumb_drift line.", [t for t, _ in h.state.toasts])
        # The others hold one still frame instead.
        h, played = self.play_beat("heron_flight_north", "briar", "briar:reed_edge_1", reduced=True, reload=False)
        self.assertEqual(played, ["heron_flight_north"])
        first = [f.pts.tolist() for f in beats.faces(h.state, self.worlds["briar"])]
        h.state.anim += 3.0
        self.assertEqual([f.pts.tolist() for f in beats.faces(h.state, self.worlds["briar"])], first)

    def test_a_wait_done_in_one_long_sample_plays_no_beat(self):
        h = self.harness(watch(20, lines=beat_line("heron_flight_north"), beat="heron_flight_north",
                               waypoint_id="briar:reed_edge_1"), talk("old_gus"))
        sample(h, "briar:reed_edge_1", 120, 120)  # a catnap: nobody was watching
        self.assertEqual(h.step("mq_prologue"), 1)
        self.assertNotIn("Bot: The heron_flight_north line.", [t for t, _ in h.state.toasts])

    def test_the_herons_fly_north(self):
        from . import beats
        h, _played = self.play_beat("heron_flight_north", "briar", "briar:reed_edge_1", reload=False)
        world = self.worlds["briar"]
        start = max(f.pts[:, 2].max() for f in beats.faces(h.state, world))
        h.state.anim += 6.0
        self.assertGreater(min(f.pts[:, 2].min() for f in beats.faces(h.state, world)), start)

    def test_every_weather_a_task_waits_for_comes_round_within_three_days(self):
        from . import calendar
        from .questaudit import KNOWN_GAPS, _steps, _tasks, _step_lake
        from .quests import _window_minutes
        content = load_content()
        steps = [(task_id, _step_lake(step, row.get("lake_id")), step) for qid, row in content.quests.items()
                 for task_id, task in _tasks(qid, row) for step in _steps(task.get("objective")) if "weather" in step]
        self.assertEqual(len(steps), 8)  # the V1 weather waits; the expansion's own join in PR 5
        # The audit's one known gap (the old Crater fog lift, waiting on Aven's pacing call) is left out.
        steps = [(lake, step) for task_id, lake, step in steps
                 if not any(line.startswith(task_id + ":") for line in KNOWN_GAPS)]
        self.assertEqual(len(steps), 7)
        # Its one new shape (A-QUEST-MAP mq_crater_5.t3): a clear night, 20:00–24:00, 20 minutes.
        steps.append(("crater", {"weather": "clear", "windows": [[1200, 0]], "minutes": 20}))
        horizon = 3 * 1440
        for seed in range(0, 400, 9):
            for lake, step in steps:
                hours = [calendar.planned_weather(seed, lake, h * 60) for h in range(14 * 24 + 80)]
                for start in range(0, 14 * 1440, 437):
                    with self.subTest(seed=seed, lake=lake, step=step, start=start):
                        self.assertTrue(self._comes_round(step, hours, start, start + horizon, _window_minutes))

    @staticmethod
    def _comes_round(step, hours, start, end, window_minutes):
        """Whether the step's weather adds up to its minutes (then turns, for a change) by `end`."""
        wanted = step["weather"] if isinstance(step["weather"], list) else [step["weather"]]
        total, minute = 0.0, start
        while minute < end:
            boundary = min(end, (minute // 60 + 1) * 60)
            weather = hours[int(minute // 60)]
            if "then_weather" in step:
                if weather in wanted:
                    total += boundary - minute
                elif weather == step["then_weather"] and total >= step["minutes"] and hours[int(minute // 60) - 1] in wanted:
                    return True
            elif weather in wanted:
                total += window_minutes(step["windows"], minute, boundary) if "windows" in step else boundary - minute
                if total >= step["minutes"]:
                    return True
            minute = boundary
        return False

    def test_the_validator_knows_observe_steps(self):
        found = "\n".join(task_errors([main("mq_prologue", "grandmother_whiskers", [
            watch(5, zone_id="briar:open"),
            {"objective": {"type": "anchor_idle", "zone_id": "briar:open", "continuous_game_minutes": 30,
                           "windows": [[300, 420]]}, "npc_id": None, "journal": "Wait."},
            watch(20, zone_id="briar:open", waypoint_id="briar:reed_edge_1"),
            watch(20, waypoint_id="briar:reed_edge_1", weather=["mist", "sunny"]),
            watch(20, waypoint_id="briar:reed_edge_1", beat="whale_song"),
            watch(20, waypoint_id="briar:nowhere")])]))
        self.assertIn("tasks[0].objective.minutes: expected finite integer >= 10", found)
        self.assertIn("an observe wait counts minutes", found)
        self.assertIn("expected exactly one of zone_id, area_id, waypoint_id", found)
        self.assertIn("weather[1]", found)
        self.assertIn("tasks[4].objective.beat", found)
        self.assertIn("unknown waypoint 'briar:nowhere'", found)
        scan = {"objective": {"type": "tool_use", "tool_id": "thermo_scanner", "windows": [[300, 540]]},
                "npc_id": None, "journal": "Scan."}
        self.assertEqual(task_errors([main("mq_prologue", "grandmother_whiskers", [scan])]), [])


LINE = "00000000-0000-0000-0000-00000000001f"
MONDAY = 1440  # day 1; day 0 is a Sunday
CORE_LOOP_SHA256 = "e2c8f81789b5ab67a6a7d2df7852830d015642298acd897e4ff77b7d2cf59ac6"  # measured at 049e709


def task(objective, npc=None, lines=None):
    row = {"objective": objective, "npc_id": npc, "journal": "Do it."}
    if lines is not None:
        row["lines"] = lines
    return row


def caught(h, minute, lake="briar", **extra):
    """A resolved catch from the set line, as sim._emit_catch sends it."""
    h.emit(type="catch.resolved", species_id="bluegill", legendary=False, kept=True, lake_id=lake,
           zone_id=f"{lake}:open", x=0.0, z=0.0, bait_id="worm", weight_lb=0.6, catch_hour=9.0,
           in_cold_band=False, line_id=LINE, active_game_minute=minute, **extra)


def set_line(h, minute, lake="briar", **extra):
    h.emit(type="line.set", lake_id=lake, line_id=LINE, zone_id=f"{lake}:deep", tier_id="std", hook_count=12,
           bait_id="worm", bait_sections=["worm"], active_game_minute=minute, x=0.0, z=0.0, in_cold_band=False,
           **extra)


def toasts(h):
    return [text for text, _ in h.state.toasts]


def gathering(**extra):
    return {"type": "attend_event", "lake_id": "nebula", "event": "gathering", "place": "nebula:landing",
            "window": [1140, 1260], "host": "lyra", **extra}


class SmallExtensions(Worlds):
    """M11: B7 soak and depth, B8 cook_bait, B9 slow sailing, B10 ask-around, B12 depth band and
    lines up, B13 gatherings, and Bot's barks; the trotline's own loop never changes."""

    def harness(self, *tasks, lake="briar", giver="grandmother_whiskers", qid="mq_prologue"):
        h = TaskHarness(self, [main(qid, giver, list(tasks), lake=lake)], lake=lake)
        h.accept(qid)
        return h

    def data(self, h, qid="mq_prologue"):
        return h.state.narrative.quests[qid].progress["data"]

    # --- B7 ---------------------------------------------------------------------------------

    def test_a_patient_fish_needs_its_line_soaked(self):
        patient = task({"type": "catch_species", "any": True, "lake_id": "briar", "min_soak_minutes": 120})
        h = self.harness(patient, talk("old_gus"))
        set_line(h, 10)
        caught(h, 100)  # 90 active minutes: too soon
        self.assertEqual(h.step("mq_prologue"), 0)
        self.assertIn("Bot: That line was not in long enough for this one. The patient fish are still thinking.",
                      toasts(h))
        h.emit(type="legendary.witnessed", species_id="star_whale", lake_id="briar", legendary=True)
        self.assertEqual(h.step("mq_prologue"), 0)  # a sighting has no line to have soaked
        caught(h, 130)
        self.assertEqual(h.step("mq_prologue"), 1)

    def test_a_line_set_before_the_task_opened_does_not_count(self):
        patient = task({"type": "catch_species", "any": True, "lake_id": "briar", "min_soak_minutes": 60})
        h = self.harness(nap(), patient, talk("old_gus"))
        set_line(h, 0)
        h.nap()
        caught(h, 500)
        self.assertEqual(h.step("mq_prologue"), 1)
        set_line(h, 500)
        caught(h, 560)
        self.assertEqual(h.step("mq_prologue"), 2)

    def test_the_catch_carries_its_line_soak_and_depth(self):
        from types import SimpleNamespace
        from .sim import Catch
        h = self.harness(nap())
        events = []
        h.state._quest_event_handler = lambda _state, event: events.append(event)
        h.state.narrative.active_play_game_minutes = 75.0
        line = SimpleNamespace(line_id=LINE, point_at=lambda _i: (1.0, 2.0))
        h.state._emit_catch(Catch("bluegill", 0.5, 0.8, 0.0, "open", "worm", 9.0, depth_m=6.0), line, 0, kept=True)
        h.state._emit_catch(Catch("bluegill", 0.5, 0.8, 0.0, "open", "worm", 9.0), line, 0, kept=True)
        self.assertEqual((events[0]["line_id"], events[0]["active_game_minute"], events[0]["depth_ft"]),
                         (LINE, 75.0, 20))
        self.assertNotIn("depth_ft", events[1])

    def test_bots_depth_line_says_the_depth_or_his_report(self):
        depth = {"done": [{"fact": "live", "text": "Bot: That one came up from {depth_ft} feet.",
                           "fallback": "report"}]}
        trout = task({"type": "catch_species", "any": True, "lake_id": "briar"}, lines=depth)
        h = self.harness(trout, talk("old_gus"))
        caught(h, 10, depth_ft=37)
        self.assertIn("Bot: That one came up from 37 feet.", toasts(h))
        h = self.harness(trout, talk("old_gus"))
        h.state.narrative.bot_notes.append("Bot: Bluegill like the cypress shade.")
        caught(h, 10)  # no depth: his standard report instead
        self.assertIn("Bot: Bluegill like the cypress shade.", toasts(h))
        self.assertFalse(any("feet" in text for text in toasts(h)))

    # --- B8 ---------------------------------------------------------------------------------

    def test_cooking_a_recipe_bait_counts(self):
        from . import kitchen
        h = self.harness(task({"type": "cook_bait", "bait_id": "lantern_liver"}), talk("old_gus"))
        h.emit(type="cook_bait", bait_id="queens_breakfast", lake_id="briar")
        self.assertEqual(h.step("mq_prologue"), 0)
        h.state.bait.update({"liver": 1, "dough": 1})
        h.state.v2.setdefault("pantry", {})["herbs"] = 1
        with patch.object(kitchen, "recipe_error", return_value=None):
            self.assertIsNone(kitchen.cook_bait(h.state, self.worlds["briar"], "lantern_liver"))
        self.assertEqual(h.step("mq_prologue"), 1)
        self.assertIn("Bot: Bait is ready. It smells like a plan.", toasts(h))  # no done line of its own

    def test_the_validator_knows_cook_bait(self):
        found = "\n".join(task_errors([main("mq_prologue", "grandmother_whiskers", [
            task({"type": "cook_bait", "bait_id": "worm"}), task({"type": "cook_bait"})])]))
        self.assertIn("is not a recipe bait", found)
        self.assertIn("missing required field 'bait_id'", found)

    # --- B9 ---------------------------------------------------------------------------------

    def enter(self, h, ref, fraction):
        h.emit(type="waypoint.enter", lake_id="briar", waypoint_id=ref, movement_cause="boat",
               player_controlled=True, speed_fraction=fraction)

    def test_going_too_fast_never_counts_and_never_resets(self):
        buoys = task({"type": "visit_sequence", "waypoint_ids": ["briar:snag_1", "briar:snag_2"], "max_speed": 0.5})
        h = self.harness(buoys, talk("old_gus"))
        self.enter(h, "briar:snag_1", 0.4)
        self.enter(h, "briar:snag_2", 0.9)
        self.assertEqual(self.data(h)["sequence_by_window"], [1])  # kept, not reset
        self.enter(h, "briar:snag_2", 0.9)
        said = [t for t in toasts(h) if t == "Bot: A little slower, please. We are being slow on purpose today."]
        self.assertEqual(len(said), 1)  # once, not every frame
        self.enter(h, "briar:snag_2", 0.5)
        self.assertEqual(h.step("mq_prologue"), 1)
        sail = task({"type": "travel_distance", "zone_id": "briar:open", "distance_m": 100, "max_speed": 0.5})
        h = self.harness(sail, talk("old_gus"))
        for fraction in (0.3, 0.8, 0.5):
            h.emit(type="boat.move", lake_id="briar", zone_id="briar:open", distance_m=60.0, player_controlled=True,
                   propulsion="motor", speed_fraction=fraction)
            if fraction == 0.8:
                self.assertEqual(self.data(h)["distance_m"], 60.0)
        self.assertEqual(h.step("mq_prologue"), 1)

    def test_assist_holds_the_lever_and_the_tortoise_shows_while_it_counts(self):
        from .quests import slow_cap
        sail = task({"type": "travel_distance", "zone_id": "briar:open", "distance_m": 100, "max_speed": 0.5})
        h = self.harness(sail, talk("old_gus"))
        state, world = h.state, self.worlds["briar"]
        state.slow_cap = slow_cap(state, h.content)
        self.assertEqual(state.slow_cap, 0.5)
        state.anchored = False
        state.throttle_setting = 0.9
        state.drive(0.05, 0.0, 0.0, world)
        self.assertEqual(state.throttle_setting, 0.9)  # Assist is off by default
        state.v2.setdefault("settings", {})["throttle_assist"] = True
        state.drive(0.05, 0.0, 0.0, world)
        self.assertEqual(state.throttle_setting, 0.5)
        top = max(state.max_speed(), 0.1)
        state.speed = 0.4 * top
        self.assertTrue(state.slow_on_purpose())
        state.speed = 0.8 * top
        self.assertFalse(state.slow_on_purpose())
        state.speed, state.anchored = 0.4 * top, True
        self.assertFalse(state.slow_on_purpose())
        h.emit(type="boat.move", lake_id="briar", zone_id="briar:open", distance_m=120.0, player_controlled=True,
               propulsion="motor", speed_fraction=0.4)
        self.assertIsNone(slow_cap(state, h.content))  # done: no cap, no tortoise

    def test_movement_events_carry_the_speed_fraction(self):
        h = self.harness(nap())
        events = []
        h.state._quest_event_handler = lambda _state, event: events.append(event)
        world = self.worlds["briar"]
        row = place("briar:snag_1")[1]
        h.state.speed = 1.0
        h.state._emit_movement_events(world, float(row["x"]) - 40.0, float(row["z"]), float(row["x"]),
                                      float(row["z"]), player_controlled=True, propulsion="motor")
        kinds = {event["type"] for event in events}
        self.assertTrue({"waypoint.enter", "boat.move"} <= kinds, kinds)
        for event in events:
            self.assertAlmostEqual(event["speed_fraction"], h.state.speed_fraction())

    def test_the_validator_knows_max_speed(self):
        found = "\n".join(task_errors([main("mq_prologue", "grandmother_whiskers", [
            task({"type": "travel_distance", "zone_id": "briar:open", "distance_m": 100, "max_speed": 1.5})])]))
        self.assertIn("max_speed", found)

    # --- B10 --------------------------------------------------------------------------------

    def ask(self, count=2, **extra):
        return task({"type": "talk_to", "npc_ids": ["willow", "silas", "marigold"], "count": count, **extra},
                    lines={"ask": {"willow": "Reeds? Ask a heron. They stand in them all day.",
                                   "silas": "The reeds hum when the wind is right."}})

    def test_asking_around_counts_each_cat_once_and_they_answer(self):
        from .npcs import pinned
        from .test_tasks import npc
        h = self.harness(self.ask(distinct=True), talk("old_gus"))
        self.assertTrue({"willow", "silas", "marigold"} <= pinned(h.state, h.content))
        hail(h, "willow")
        hail(h, "willow")
        self.assertEqual(self.data(h)["asked"], ["willow"])
        self.assertEqual(h.step("mq_prologue"), 0)
        self.assertNotIn("willow", pinned(h.state, h.content))
        from .dialogue import open_conversation
        chat = open_conversation(npc(self.worlds["briar"], "willow"), h.state, h.content, world=self.worlds["briar"])
        self.assertIn("Reeds? Ask a heron. They stand in them all day.", chat_texts(chat, h.state, h.content))
        hail(h, "silas")
        self.assertEqual(h.step("mq_prologue"), 1)

    def test_the_cats_still_to_ask_are_marked(self):
        from .npcs import active_npcs
        from .questmarks import marks
        h = self.harness(self.ask(), talk("old_gus"))
        world = self.worlds["briar"]
        hail(h, "willow")
        h.state.npcs = active_npcs(h.state, world, h.content)
        labels = {mark.label for mark in marks(h.state, world, h.content) if mark.kind == "cat"}
        self.assertEqual(labels, {h.content.name("silas"), h.content.name("marigold")})

    def test_thistle_is_asked_only_on_a_saturday(self):
        from . import calendar
        from .npcs import SATURDAY, present_ids
        h = self.harness(task({"type": "talk_to", "npc_id": "thistle"}), talk("old_gus"))
        world = self.worlds["briar"]
        days = range(1, 15)
        saturday = next(d for d in days if calendar.weekday(d * 1440) == SATURDAY)
        monday = next(d for d in days if calendar.weekday(d * 1440) == 1)
        h.state.game_minutes = monday * 1440 + clock(12)
        self.assertNotIn("thistle", present_ids(h.state, world, h.content))  # pinned, but a traveler keeps their day
        h.state.game_minutes = saturday * 1440 + clock(12)
        self.assertIn("thistle", present_ids(h.state, world, h.content))

    def test_the_validator_knows_ask_arounds(self):
        bad = self.ask(count=4, distinct_days=2)
        bad["lines"]["ask"]["old_gus"] = "Hm."
        found = "\n".join(task_errors([main("mq_prologue", "grandmother_whiskers", [
            bad, task({"type": "talk_to", "npc_id": "willow", "count": 2}),
            task({"type": "talk_to", "npc_ids": ["willow"], "count": 1})])]))
        self.assertIn(".count", found)
        self.assertIn("an ask-around only asks", found)
        self.assertIn("is not one of npc_ids", found)
        self.assertIn("a count needs npc_ids", found)
        self.assertIn("npc_ids", found)
        self.assertEqual(task_errors([main("mq_prologue", "grandmother_whiskers", [self.ask(distinct=True)])]), [])

    # --- B12 --------------------------------------------------------------------------------

    def test_a_line_must_be_set_in_its_depth_band(self):
        h = self.harness(task({"type": "line_set", "zone_id": "briar:deep", "depth_ft": [20, 40]}), talk("old_gus"))
        set_line(h, 10, depth_ft=15)
        set_line(h, 10)  # no depth known
        self.assertEqual(h.step("mq_prologue"), 0)
        set_line(h, 10, depth_ft=30)
        self.assertEqual(h.step("mq_prologue"), 1)
        h = self.harness(task({"type": "line_check", "zone_id": "briar:deep", "depth_ft": [20, 40]}), talk("old_gus"))
        set_line(h, 10, depth_ft=50)
        h.emit(type="line.check", lake_id="briar", zone_id="briar:deep", line_id=LINE, active_game_minute=20)
        self.assertEqual(h.step("mq_prologue"), 0)
        set_line(h, 30, depth_ft=25)
        h.emit(type="line.check", lake_id="briar", zone_id="briar:deep", line_id=LINE, active_game_minute=40)
        self.assertEqual(h.step("mq_prologue"), 1)

    def test_setting_a_line_reports_its_depth_in_feet(self):
        from types import SimpleNamespace
        h = self.harness(nap())
        events = []
        h.state._quest_event_handler = lambda _state, event: events.append(event)
        world = SimpleNamespace(slip=SimpleNamespace(contains=lambda _x, _z: False, ox=1000.0, oz=1000.0),
                                navigable=lambda _x, _z: True, depth=lambda _x, _z: 10.0,
                                shore_sd=lambda _x, _z: -1.0, zone_at=lambda _x, _z: "open")
        h.state.speed = 0.0
        self.assertIsNone(h.state.try_set(world, 0, "worm"))
        self.assertEqual([e["depth_ft"] for e in events if e["type"] == "line.set"], [33])

    def test_lines_up_waits_for_the_player_and_never_takes_a_line(self):
        from types import SimpleNamespace
        h = self.harness(nap(), task({"type": "lines_out", "lake_id": "briar"}), talk("old_gus"))
        h.state.lines = [SimpleNamespace(), SimpleNamespace()]
        h.nap()
        self.assertEqual(h.step("mq_prologue"), 1)
        for _ in range(3):
            sample(h, "briar:snag_1", 1, h.state.game_minutes)
        self.assertEqual(len(h.state.lines), 2)  # never taken up for the player
        said = [t for t in toasts(h) if t == "Bot: There are still lines in the water. I can hear them tugging."]
        self.assertEqual(len(said), 1)
        h.state.lines.pop()
        sample(h, "briar:snag_1", 1, h.state.game_minutes)
        self.assertEqual(h.step("mq_prologue"), 1)
        h.state.lines.pop()
        sample(h, "briar:snag_1", 1, h.state.game_minutes)
        self.assertEqual(h.step("mq_prologue"), 2)

    def test_lines_up_with_no_lines_out_is_done_at_once(self):
        h = self.harness(nap(), task({"type": "lines_out", "lake_id": "briar"}), talk("old_gus"))
        h.state.lines = []
        h.nap()
        self.assertEqual(h.step("mq_prologue"), 2)

    # --- B13 --------------------------------------------------------------------------------

    def cookout_hail(self, h):
        h.emit(type="npc.hail", npc_id="grandmother_whiskers", lake_id="briar", host_of="briar", event="cookout",
               at_landing=True)

    def test_bringing_a_dish_hands_one_over_at_the_cookout(self):
        bring = task({"type": "attend_event", "lake_id": "briar", "event": "cookout", "bring": "dish_any"},
                     npc="grandmother_whiskers")
        h = self.harness(bring, talk("old_gus"))
        self.cookout_hail(h)
        self.assertEqual(h.step("mq_prologue"), 0)
        self.assertTrue(h.state.stove_offer)  # nothing aboard: the stove instead
        satchel.cooked(h.state, h.content, "pan_fritters")
        self.assertEqual(satchel.count(h.state, "pan_fritters"), 1)
        h.state.stove_offer = False
        self.cookout_hail(h)
        self.assertEqual(h.step("mq_prologue"), 1)
        self.assertFalse(h.state.stove_offer)
        self.assertEqual(satchel.count(h.state, "pan_fritters"), 0)
        pie = task({"type": "attend_event", "lake_id": "briar", "event": "cookout", "bring": "huckle_pie"},
                   npc="grandmother_whiskers")
        h = self.harness(pie, talk("old_gus"))
        satchel.cooked(h.state, h.content, "pan_fritters")  # not the dish asked for: it isn't carried
        self.cookout_hail(h)
        self.assertEqual(h.step("mq_prologue"), 0)

    def test_with_no_dish_the_host_offers_the_stove(self):
        import tempfile
        from .game import Session
        from .quests import accept_quest
        from .sim import State
        from .test_tasks import task_content
        bring = task({"type": "attend_event", "lake_id": "briar", "event": "gathering", "place": "briar:landing",
                      "window": [360, 720], "host": "grandmother_whiskers", "bring": "dish_any"},
                     npc="grandmother_whiskers")
        content = task_content([main("mq_prologue", "grandmother_whiskers", [bring, talk("old_gus")])])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        world = self.worlds["briar"]
        state = State.new(world, seed=11)
        with patch("fishing.game.load_content", return_value=content):
            session = Session(world, Path(tmp.name) / "save.json", state, False)
        self.assertTrue(accept_quest(session.state, session._npc_content, "mq_prologue"))

        def hail_host():
            session._refresh_npcs()
            host = next(n for n in session.state.npcs if n.id == "grandmother_whiskers")
            session.state.x, session.state.z = host.anchor.position
            session.state.speed = 0
            session.ui.mode, session.conversation = "play", None
            with patch.object(session.state, "slip_status", return_value="docked"):
                session._hail()
            if session.conversation is not None:
                session._close_dialogue()

        hail_host()
        self.assertEqual(session.ui.mode, "kitchen")
        satchel.cooked(session.state, session._npc_content, "pan_fritters")
        hail_host()
        self.assertEqual(session.ui.mode, "play")
        self.assertEqual(session.state.narrative.quests["mq_prologue"].progress["step"], 1)

    def concert(self, *more, reduced=False):
        h = self.harness(task(gathering(beat="concert_light"), npc="lyra"), *more, lake="nebula", giver="lyra",
                         qid="mq_nebula_3")
        h.state.v2.setdefault("settings", {})["reduced_motion"] = reduced
        return h

    def concert_hail(self, h, hour, at_landing=True, npc_id="lyra"):
        h.emit(type="npc.hail", npc_id=npc_id, lake_id="nebula", at_landing=at_landing,
               game_minute=MONDAY + clock(hour))

    def test_a_gathering_is_its_hosts_hail_at_the_landing_in_its_window(self):
        from . import ambient, beats
        h = self.concert(talk("twinkle"))
        self.concert_hail(h, 18)  # before the window
        self.concert_hail(h, 19.5, at_landing=False)
        self.concert_hail(h, 19.5, npc_id="astra_9")  # not its host
        self.assertEqual(h.step("mq_nebula_3"), 0)
        self.assertIsNone(beats.playing(h.state))
        self.concert_hail(h, 19.5)
        self.assertEqual(h.step("mq_nebula_3"), 1)
        self.assertEqual(beats.playing(h.state), "concert_light")
        world = self.worlds["nebula"]
        h.state.anim += beats.DURATION / 2
        h.state.game_minutes = MONDAY + clock(19.5)
        drawn = beats.faces(h.state, world)
        self.assertTrue(0 < len(drawn) <= beats.MAX_BEAT_FACES, len(drawn))
        self.assertTrue(all(face.emissive == 1.0 for face in drawn))
        self.assertTrue(all(abs(float(face.pts[:, 1].max())) < 0.1 for face in drawn))  # on the water, no body
        self.assertLessEqual(len(ambient.faces(h.state, world)), ambient.MAX_FACES)

    def test_the_concert_light_plays_every_time_the_concert_does(self):
        from . import beats
        for reduced in (False, True, False):
            with self.subTest(reduced=reduced):
                h = self.concert(talk("twinkle"), reduced=reduced)
                with patch.object(beats, "play", wraps=beats.play) as play:
                    self.concert_hail(h, 19.5)
                self.assertEqual(play.call_count, 1)
                self.assertEqual(beats.playing(h.state), "concert_light")
                h.state.anim += 2.0
                self.assertTrue(beats.faces(h.state, self.worlds["nebula"]))  # effects off: a still light

    def test_the_quests_cats_gather_on_the_piers_in_its_window(self):
        from .npcs import active_npcs, present_ids, schedule_key
        h = self.concert(talk("twinkle"), talk("biscuit"))
        world = self.worlds["nebula"]
        h.state.game_minutes = MONDAY + clock(17)  # day 0 is a Sunday: its cookout gathers everyone
        before = schedule_key(h.state, world, h.content)
        self.assertFalse({"twinkle", "biscuit"} & set(present_ids(h.state, world, h.content)))
        h.state.game_minutes = MONDAY + clock(19.5)
        self.assertNotEqual(schedule_key(h.state, world, h.content), before)  # the cast is rebuilt
        here = present_ids(h.state, world, h.content)
        self.assertTrue({"astra_9", "lyra", "twinkle", "biscuit"} <= set(here), here)
        piers = {actor.id: actor.anchor.id for actor in active_npcs(h.state, world, h.content)}
        for npc_id in ("astra_9", "lyra", "twinkle", "biscuit"):
            self.assertEqual(piers[npc_id], f"nebula:cookout:{npc_id}")
        self.concert_hail(h, 19.5)
        self.assertFalse({"twinkle", "biscuit"} & set(present_ids(h.state, world, h.content)))  # done: they go

    def test_early_at_a_gathering_bot_says_so_once_a_day(self):
        from . import barks
        h = self.concert(talk("twinkle"))
        world = self.worlds["nebula"]
        early = "Bot: We are early. Everyone will come at the right time. We can wait here, or come back."
        h.state.speed = 0.0
        with patch.object(h.state, "slip_status", return_value="docked"):
            h.state.game_minutes = MONDAY + clock(15)
            self.assertTrue(barks.gathering_early(h.state, world, h.content))
            h.state.anim += 200.0
            self.assertFalse(barks.gathering_early(h.state, world, h.content))  # once a day
            h.state.game_minutes = MONDAY + clock(19.5)
            self.assertFalse(barks.gathering_early(h.state, world, h.content))  # under way, not early
        h.state.game_minutes = MONDAY + 1440 + clock(15)
        with patch.object(h.state, "slip_status", return_value="away"):
            self.assertFalse(barks.gathering_early(h.state, world, h.content))  # not at the landing
        self.assertEqual(toasts(h).count(early), 1)

    def test_the_validator_knows_gatherings(self):
        found = "\n".join(task_errors([main("mq_nebula_3", "lyra", [
            task({"type": "attend_event", "lake_id": "nebula", "event": "gathering"}),
            task(gathering(place="nebula:open", host="nobody", beat="fireworks", bring="cake")),
            task({"type": "attend_event", "lake_id": "nebula", "event": "cookout", "window": [1140, 1260]})],
            lake="nebula")]))
        for message in ("missing required field 'place'", "missing required field 'window'",
                        "missing required field 'host'", "a gathering is held at its lake's landing", ".host",
                        ".beat", ".bring", "only a gathering has this"):
            self.assertIn(message, found)
        good = main("mq_nebula_3", "lyra", [task(gathering(beat="concert_light", bring="dish_any"))], lake="nebula")
        self.assertEqual(task_errors([good]), [])

    # --- Bot's barks --------------------------------------------------------------------------

    def test_barks_are_the_scripts_words(self):
        from .barks import BARKS
        text = (ROOT / "docs/v1/expansion/C0-SCRIPT-FRAME.md").read_text(encoding="utf-8")
        script = dict(re.findall(r"`(bark\.[a-z_.]+)` · NEW[^\n]*\n\*\*Bot:\*\* ([^\n]+)", text))
        for bark_id, line in BARKS.items():
            self.assertEqual(line, "Bot: " + script[bark_id].strip(), bark_id)

    def test_bot_barks_at_most_once_per_20_seconds(self):
        from .barks import QUIET_S, REPEAT_S, say
        h = self.harness(nap())
        self.assertTrue(say(h.state, "bark.slow.over"))
        self.assertFalse(say(h.state, "bark.observe.start"))
        h.state.anim += QUIET_S + 1
        self.assertTrue(say(h.state, "bark.observe.start"))
        h.state.anim += QUIET_S + 1
        self.assertFalse(say(h.state, "bark.observe.start"))  # the same one waits longer
        self.assertTrue(say(h.state, "bark.observe.start", direct=True))  # an answer to the player is said
        h.state.anim += REPEAT_S + 1
        self.assertTrue(say(h.state, "bark.slow.over"))

    def test_an_observe_wait_starts_quietly_and_keeps_through_a_drift(self):
        h = self.harness(watch(20, waypoint_id="briar:reed_edge_1"), talk("old_gus"))
        at(h, "briar:reed_edge_1")
        sample(h, "briar:reed_edge_1", 5, 5)
        self.assertIn("Bot: I will be quiet now. Mostly.", toasts(h))
        h.state.anim += 25.0
        sample(h, "briar:reed_edge_1", 5, 10, x=0.0, z=0.0)  # drifted off the spot
        self.assertIn("Bot: We drifted out a little. That is all right. The watching keeps.", toasts(h))
        sample(h, "briar:reed_edge_1", 15, 25)
        self.assertEqual(h.step("mq_prologue"), 1)  # the five minutes kept

    def test_a_done_bark_only_when_the_task_has_no_line_of_its_own(self):
        from .barks import task_done
        h = self.harness(nap())
        task_done(h.state, task({"type": "release_fish", "zone_id": "briar:open"}))
        self.assertIn("Bot: Back it goes. Swim well.", toasts(h))
        h.state.toasts.clear()
        task_done(h.state, task({"type": "release_fish", "zone_id": "briar:open"}, lines={"done": "Bot: Bye, fish."}))
        self.assertEqual(toasts(h), [])

    # --- ⚓ the trotline itself ---------------------------------------------------------------

    def test_the_trotline_core_loop_is_unchanged(self):
        """Same seed, same catches: a set, a six-hour soak and a haul on two lakes with the real quest
        manager listening and no task open match the base commit's fingerprint."""
        import hashlib
        from .quests import QuestManager
        from .sim import State
        content = load_content()
        out = []
        for lake in ("briar", "cedar"):
            world = self.worlds[lake]
            for seed in (3, 41):
                state = State.new(world, seed=seed)
                state._quest_event_handler = QuestManager(content).handle_event
                found = None
                for r in range(40, 400, 20):
                    for k in range(16):
                        x = state.x + r * math.cos(k * math.pi / 8)
                        z = state.z + r * math.sin(k * math.pi / 8)
                        if world.navigable(x, z) and world.depth(x, z) > 4 and world.zone_at(x, z) != "landing":
                            found = (x, z)
                            break
                    if found:
                        break
                state.x, state.z = found
                state.speed = 0.0
                out.append(("set", lake, seed, state.try_set(world, 0, "worm")))
                state.advance_bulk(360)
                for line in state.lines:
                    out.append(tuple((h.catch.species, round(h.catch.weight, 4), h.catch.hour) if h.catch else None
                                     for h in line.hooks))
                result = state.pull_line(0) if state.lines else None
                out.append(("pull", result, [(c.species, round(c.weight, 4)) for c in state.well]))
                out.append(("rng", state.rng.u01()))
        self.assertEqual(hashlib.sha256(repr(out).encode()).hexdigest(), CORE_LOOP_SHA256)


def _zone_point(world, zone):
    from .questmarks import zone_point
    return zone_point(world, zone)


if __name__ == "__main__":
    unittest.main()
