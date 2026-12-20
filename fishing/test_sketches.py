"""Field Sketches and the Book's Field Notes (PR 4, M14, B-MECHANICS C1).

Bot draws only what is there at that moment (the truth rule); the subject checks run at 2 Hz;
every sound subject has a caption; a sketch counts toward no species stage. Quest rows here are
authored for the test against the real roster and places; the shipped content gains its sketch
tasks in PR 5.
"""
from pathlib import Path
import math
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from . import sketchart, sketches
from .content import SKETCH_LAKES, SKETCH_SUBJECTS, SKETCH_WITNESS, load_content
from .lakes import place
from .test_extensions import talk, task, toasts
from .test_quests_v2 import Worlds
from .test_tasks import TaskHarness, main, task_errors
from .uistrings import ui_text

DONE = "Bot: Drawn. It is in the back of the book now, with the other notes."
SOUND = "Bot: Drawn. You cannot draw a sound, so I drew whoever was making it."
READY = "Bot: I could draw that. If you like."
FINISH = "Bot: Shall I finish the drawing? I left a gap where the good part goes."
NIGHT = {"night": 1.0, "rain": 0.0, "cloud_shade": 0.0, "mist": 0.0}
DAY = {"night": 0.0, "rain": 0.0, "cloud_shade": 0.0, "mist": 0.0}


def sketch(subject, **narrowing):
    return task({"type": "sketch", "subject_id": subject, **narrowing})


def centre(ref):
    row = place(ref)[1]
    return float(row["x"]), float(row["z"])


class Sketching(Worlds):
    def harness(self, *tasks, qid="mq_crater_1", lake="crater", giver="sora"):
        kind = "side" if qid.startswith("sq_") else "main"
        h = TaskHarness(self, [main(qid, giver, list(tasks), kind=kind, lake=lake)], lake=lake)
        h.accept(qid)
        h.state.toasts.clear()
        return h

    def wait(self, h, lake, seconds, dt=0.5, playing=True):
        due = []
        for _ in range(int(round(seconds / dt))):
            h.state.anim += dt
            due += sketches.tick(h.state, self.worlds[lake], h.content, dt, playing=playing)
        return due

    def draw(self, h, lake):
        """Press Sketch, and let Bot finish the drawing."""
        self.assertTrue(sketches.press(h.state, self.worlds[lake], h.content))
        self.wait(h, lake, sketches.DRAW_S + 0.5)

    def at_marker(self, h, off=30.0):
        x, z = centre(sketches.MARKER_REF)
        h.state.x, h.state.z = x + off, z

    # --- the registry ------------------------------------------------------------------------

    def test_twelve_subjects_each_with_a_drawing_and_every_sound_captioned(self):
        from .soundscape import AMBIENCE_CAPTIONS, bus, caption
        self.assertEqual(len(SKETCH_SUBJECTS), 12)
        self.assertEqual(set(sketchart.subjects()), set(SKETCH_SUBJECTS))
        for subject in SKETCH_SUBJECTS:
            strokes = sketchart.art(subject)
            points = [p for stroke in strokes for p in stroke]
            self.assertTrue(strokes and all(len(stroke) >= 2 for stroke in strokes), subject)
            self.assertTrue(all(0.0 <= x <= 1.0 and 0.0 <= y <= 1.0 for x, y in points), subject)
        for kind in sketches.SOUNDS:
            self.assertIn(kind, AMBIENCE_CAPTIONS)
            self.assertEqual(bus(kind), "ambience")
            self.assertFalse(caption(kind).startswith("Sound cue"), kind)
        self.assertEqual(caption("drum_grunt"), ui_text("ui.sound.drum"))
        self.assertEqual(caption("drum_grunt"), "A drum grunts under the boat.")
        from .finale import SKETCH
        self.assertEqual(sketchart.art("star_whale"), tuple(tuple(map(tuple, stroke)) for stroke in SKETCH))

    def test_the_reflection_has_one_star_more_than_the_sky(self):
        strokes = sketchart.art("sky_reflection")
        crosses = [s for s in strokes if len(s) == 2 and s[0][1] == s[1][1] and s[1][0] - s[0][0] < 0.05]
        above = [s for s in crosses if s[0][1] < 0.5]
        below = [s for s in crosses if s[0][1] > 0.5]
        self.assertEqual(len(below), len(above) + 1)
        self.assertEqual(len(above), len(sketchart.SKY_STARS))

    def test_the_drum_grunt_is_a_low_soft_edged_cue(self):
        from .cuesynth import build_cue
        pcm = build_cue("drum_grunt", 22050, 0).astype(np.float64).mean(axis=1)
        spectrum = np.abs(np.fft.rfft(pcm)) ** 2
        freqs = np.fft.rfftfreq(len(pcm), 1 / 22050)
        low = spectrum[freqs < 400].sum() / spectrum.sum()
        self.assertGreater(low, 0.8)  # a grunt under the boat, not a chirp
        self.assertFalse(np.array_equal(build_cue("drum_grunt", 22050, 0), build_cue("drum_grunt", 22050, 1)))

    # --- the truth rule --------------------------------------------------------------------------

    def test_the_survey_marker_is_there_from_the_dock_in_any_weather_and_drawn_foggy_in_fog(self):
        h = self.harness(talk("sora"))
        world = self.worlds["crater"]
        dock = world.dock
        h.state.x, h.state.z = dock
        self.assertIn("survey_marker", sketches.present(h.state, world))
        h.state.x, h.state.z = centre(sketches.MARKER_REF)[0] + 800.0, centre(sketches.MARKER_REF)[1]
        self.assertNotIn("survey_marker", sketches.present(h.state, world))
        h.state.x, h.state.z = dock
        with patch("fishing.calendar.weather_at", return_value="fog"):
            self.assertIn("survey_marker", sketches.present(h.state, world))
            self.assertIn("fog", sketches.present(h.state, world))
            self.wait(h, "crater", 0.5)
            self.draw(h, "crater")
        self.assertEqual(h.state.v2["sketches"]["survey_marker"]["variant"], "fog")
        self.assertNotEqual(sketchart.art("survey_marker", "fog"), sketchart.art("survey_marker"))

    def test_the_reed_wall_is_seen_across_briar_but_not_through_fog(self):
        h = self.harness(talk("willow"), qid="sq_willow", lake="briar", giver="willow")
        world = self.worlds["briar"]
        _name, rx, rz, rr = next(row for row in world.zones if row[0] == "reeds")
        h.state.x, h.state.z = rx + rr + 300.0, rz
        with patch("fishing.calendar.weather_at", return_value="clear"):
            self.assertIn("reed_wall", sketches.present(h.state, world))
        with patch("fishing.calendar.weather_at", return_value="fog"):
            self.assertNotIn("reed_wall", sketches.present(h.state, world))
            h.state.x = rx + rr + 40.0
            self.assertIn("reed_wall", sketches.present(h.state, world))
        h.state.x, h.state.z = rx + rr + 900.0, rz
        self.assertNotIn("reed_wall", sketches.present(h.state, world))

    def test_herons_by_day_and_fireflies_after_dark_only_when_they_are_there(self):
        from .ambient import _clock, bird_positions, fireflies_near
        h = self.harness(talk("willow"), qid="sq_willow", lake="briar", giver="willow")
        world, state = self.worlds["briar"], h.state

        def herons():
            light = sketches._light(state)
            return [(x, z) for x, _y, z, _yaw, species, _phase in bird_positions(state, world, light, _clock(state))
                    if species == "heron"]

        state.game_minutes = 6 * 60  # noon
        flying = herons()
        self.assertTrue(flying)
        state.x, state.z = flying[0]
        self.assertIn("heron", sketches.present(state, world))
        state.x, state.z = flying[0][0] + 2000.0, flying[0][1]
        self.assertNotIn("heron", sketches.present(state, world))
        state.game_minutes = 17 * 60  # 23:00: the birds are down
        self.assertEqual(herons(), [])
        self.assertNotIn("heron", sketches.present(state, world))
        # Fireflies: somewhere along the bank after dark; never by day, in heavy rain, or on the Lagoon.
        spot = None
        for px in range(-500, 500, 9):
            for pz in range(-500, 500, 9):
                state.x, state.z = float(px), float(pz)
                if fireflies_near(state, world, NIGHT):
                    spot = (state.x, state.z)
                    break
            if spot:
                break
        self.assertIsNotNone(spot)
        with patch("fishing.sketches._light", return_value=NIGHT):
            self.assertIn("fireflies", sketches.present(state, world))
        with patch("fishing.sketches._light", return_value=DAY):
            self.assertNotIn("fireflies", sketches.present(state, world))
        self.assertFalse(fireflies_near(state, world, {**NIGHT, "rain": 0.9}))
        state.x, state.z = 2000.0, 2000.0  # nowhere near a bank with fireflies
        self.assertFalse(fireflies_near(state, world, NIGHT))
        from .sim import State
        nebula = State.new(self.worlds["nebula"], seed=5)
        self.assertFalse(fireflies_near(nebula, self.worlds["nebula"], NIGHT))

    def test_a_sound_is_there_only_when_heard_on_this_lake_lately(self):
        h = self.harness(talk("willow"), qid="sq_willow", lake="briar", giver="willow")
        world = self.worlds["briar"]
        self.assertNotIn("frog", sketches.present(h.state, world))
        sketches.heard(h.state, "frog")
        self.assertIn("frog", sketches.present(h.state, world))
        h.state.anim += sketches.HEARD_S + 1.0
        self.assertNotIn("frog", sketches.present(h.state, world))
        sketches.heard(h.state, "frog")
        h.state.lake_id = "cedar"  # heard on Briar is not heard on Cedar
        self.assertNotIn("frog", sketches.present(h.state, self.worlds["cedar"]))

    def test_the_stars_on_crater_water_need_a_clear_night(self):
        h = self.harness(talk("sora"))
        world = self.worlds["crater"]
        with patch("fishing.sketches._light", return_value=NIGHT):
            self.assertIn("sky_reflection", sketches.present(h.state, world))
        with patch("fishing.sketches._light", return_value={**NIGHT, "cloud_shade": 0.8}):
            self.assertNotIn("sky_reflection", sketches.present(h.state, world))
        with patch("fishing.sketches._light", return_value=DAY):
            self.assertNotIn("sky_reflection", sketches.present(h.state, world))

    def test_bot_draws_only_what_is_there_at_the_press(self):
        h = self.harness(talk("sora"))
        world = self.worlds["crater"]
        self.at_marker(h)
        self.wait(h, "crater", 0.5)
        self.assertEqual(sketches.offer(h.state), "survey_marker")
        h.state.x += 2000.0  # gone from view before the press
        self.assertFalse(sketches.press(h.state, world, h.content))
        self.assertNotIn("survey_marker", h.state.v2["sketches"])
        self.assertIsNone(sketches.offer(h.state))

    def test_the_subject_checks_run_at_two_hertz_not_every_frame(self):
        h = self.harness(talk("sora"))
        world = self.worlds["crater"]
        calls = []
        real = sketches.present
        with patch("fishing.sketches.present", side_effect=lambda *a, **k: calls.append(1) or real(*a, **k)):
            for _ in range(180):  # three seconds at 60 frames a second
                h.state.anim += 1 / 60
                sketches.tick(h.state, world, h.content, 1 / 60, playing=True)
        self.assertEqual(len(calls), 6)  # at 0, 0.5, ... 2.5 seconds
        self.assertEqual(sketches.CHECK_S, 0.5)

    # --- drawing and the Book ------------------------------------------------------------------

    def test_a_free_sketch_goes_on_its_lake_page_with_bots_bark_and_counts_for_no_species(self):
        h = self.harness(talk("sora"))
        from copy import deepcopy
        def everything_else(state):
            """The save apart from the sketchbook: the Book's species pages, stages and rumors,
            every quest's progress (the five notes are quest rewards) and the journal."""
            return ({key: deepcopy(value) for key, value in state.v2.items() if key != "sketches"},
                    deepcopy(state.journal),
                    {qid: deepcopy(vars(row)) for qid, row in state.narrative.quests.items()})

        before = everything_else(h.state)
        self.at_marker(h)
        self.wait(h, "crater", 0.5)
        self.assertEqual(sketches.offer(h.state), "survey_marker")
        self.assertNotIn(READY, toasts(h))  # the pencil alone: no task wants it, so Bot keeps quiet
        self.draw(h, "crater")
        self.assertEqual(h.state.v2["sketches"]["survey_marker"], {"lake": "crater", "game_day": 0})
        self.assertEqual(toasts(h)[-1], DONE)
        self.assertEqual(sketches.page(h.state, "crater"), [("survey_marker", {"lake": "crater", "game_day": 0})])
        self.assertEqual(sketches.page(h.state, "briar"), [])
        self.assertEqual(everything_else(h.state), before)  # a sketch counts for no species stage
        # Drawn now, so the pencil no longer comes up for it.
        self.wait(h, "crater", 1.0)
        self.assertIsNone(sketches.offer(h.state))

    def test_a_second_press_stops_the_drawing_and_a_menu_holds_it(self):
        h = self.harness(talk("sora"))
        world = self.worlds["crater"]
        self.at_marker(h)
        self.wait(h, "crater", 0.5)
        self.assertTrue(sketches.press(h.state, world, h.content))
        self.wait(h, "crater", 1.0)
        self.assertAlmostEqual(sketches.drawing(h.state)["progress"], 1.0 / sketches.DRAW_S, places=3)
        self.wait(h, "crater", 10.0, playing=False)  # paused: nothing more is drawn
        self.assertAlmostEqual(sketches.drawing(h.state)["progress"], 1.0 / sketches.DRAW_S, places=3)
        self.assertTrue(sketches.press(h.state, world, h.content))  # stopped
        self.assertIsNone(sketches.drawing(h.state))
        self.wait(h, "crater", 5.0)
        self.assertNotIn("survey_marker", h.state.v2["sketches"])

    def test_a_sound_is_drawn_as_whoever_made_it(self):
        h = self.harness(talk("willow"), qid="sq_willow", lake="briar", giver="willow")
        sketches.heard(h.state, "frog")
        self.wait(h, "briar", 0.5)
        self.assertEqual(sketches.offer(h.state), "frog")
        self.draw(h, "briar")
        self.assertEqual(toasts(h)[-1], SOUND)
        self.assertEqual(h.state.v2["sketches"]["frog"]["lake"], "briar")

    def test_the_field_notes_are_the_books_last_pages_one_per_lake(self):
        from .bookview import (BOOK_PAGE_COUNT, ENTRY_IDS, FIELD_NOTE_LAKES, field_notes_lake,
                               tracker_species)
        from .data import LAKES
        from .ui import UIState
        self.assertEqual(FIELD_NOTE_LAKES, tuple(LAKES))
        self.assertEqual(BOOK_PAGE_COUNT, len(ENTRY_IDS) + 5)
        for k, lake in enumerate(FIELD_NOTE_LAKES):
            panel = UIState(mode="journal", journal_page=1, book_entry_i=len(ENTRY_IDS) + k)
            self.assertEqual(field_notes_lake(panel), lake)
            self.assertIsNone(tracker_species(None, panel))
        self.assertIsNone(field_notes_lake(UIState(mode="journal", journal_page=1, book_entry_i=len(ENTRY_IDS) - 1)))

    # --- tasks -----------------------------------------------------------------------------------

    def test_a_sketch_task_needs_its_own_place_hour_and_weather(self):
        h = self.harness(sketch("survey_marker", weather="clear"), talk("sora"))
        self.at_marker(h)
        with patch("fishing.calendar.weather_at", return_value="fog"):
            self.wait(h, "crater", 0.5)
            self.draw(h, "crater")  # drawn, but the task wants it clear
        self.assertEqual(h.step("mq_crater_1"), 0)
        self.assertEqual(toasts(h)[-1], DONE)  # a free sketch's bark: no task took it
        self.assertNotIn(READY, toasts(h))  # in fog the task doesn't want it
        with patch("fishing.calendar.weather_at", return_value="clear"):
            self.wait(h, "crater", 0.5)
            self.assertEqual(sketches.offer(h.state), "survey_marker")  # an open task wants it again
            self.assertNotIn(READY, toasts(h))  # Bot spoke a moment ago (the 20-second rule)
            self.wait(h, "crater", 20.0)
            self.assertEqual(toasts(h).count(READY), 1)  # and then says so, once that day
            self.wait(h, "crater", 200.0)
            self.assertEqual(toasts(h).count(READY), 1)
            h.state.toasts.clear()
            self.draw(h, "crater")
        self.assertEqual(h.step("mq_crater_1"), 1)
        self.assertEqual(toasts(h).count(DONE), 1)  # the task's bark, not a second one from the sketch
        self.assertNotIn("variant", h.state.v2["sketches"]["survey_marker"])

    def test_a_sketch_task_with_no_done_line_says_the_sound_bark(self):
        from .barks import task_done
        h = self.harness(talk("sora"))
        task_done(h.state, sketch("loon"))
        self.assertEqual(toasts(h)[-1], SOUND)
        h.state.bark_last.clear()
        task_done(h.state, sketch("heron"))
        self.assertEqual(toasts(h)[-1], DONE)

    def test_the_fog_fact_reads_the_weather_the_sketch_was_drawn_in(self):
        from .facts import REGISTRY
        h = self.harness(talk("sora"))
        with patch("fishing.calendar.weather_at", return_value="clear"):
            self.assertTrue(REGISTRY["weather_fog_or_mist"](h.state, {"type": "sketch.complete", "weather": "fog"}))
            self.assertFalse(REGISTRY["weather_fog_or_mist"](h.state, {"type": "sketch.complete", "weather": "clear"}))
            self.assertFalse(REGISTRY["weather_fog_or_mist"](h.state, {}))

    # --- witness scenes ------------------------------------------------------------------------

    def test_a_skipped_guardian_sketch_is_on_its_page_with_a_gap_and_bot_asks_once(self):
        h = self.harness(sketch("whiskered_guardian"), talk("quill"), qid="sq_quill", lake="cedar",
                         giver="quill")
        world = self.worlds["cedar"]
        h.state.guardian_sighting_pending = True
        self.wait(h, "cedar", 0.5)
        self.assertEqual(sketches.offer(h.state), "whiskered_guardian")  # the prompt inside the scene
        h.state.guardian_sighting_pending = False  # the sighting ends, and nothing was drawn
        self.wait(h, "cedar", 0.5)
        row = h.state.v2["sketches"]["whiskered_guardian"]
        self.assertEqual((row["lake"], row["gap"], row["asked"]), ("cedar", True, False))
        self.assertEqual(h.step("sq_quill"), 1)  # the page shows the drawing anyway
        self.wait(h, "cedar", sketches.ASK_AFTER_S + 30.0)
        self.assertEqual(toasts(h).count(FINISH), 1)
        self.assertTrue(row["asked"])
        self.assertEqual(sketches.offer(h.state), "whiskered_guardian")
        self.assertTrue(sketches.press(h.state, world, h.content))
        self.assertAlmostEqual(sketches.drawing(h.state)["progress"], sketchart.GAP)
        self.wait(h, "cedar", sketches.DRAW_S + 0.5)
        self.assertNotIn("gap", h.state.v2["sketches"]["whiskered_guardian"])
        self.wait(h, "cedar", 600.0)
        self.assertEqual(toasts(h).count(FINISH), 1)  # once

    def test_a_sighting_cut_short_by_a_quit_still_leaves_its_drawing(self):
        from .guardian import in_sight
        from .legendary import record_witnessed
        from .sim import State
        h = self.harness(talk("quill"), qid="sq_quill", lake="cedar", giver="quill")
        world = self.worlds["cedar"]
        h.state.narrative.guardian_seen = True  # as guardian.maybe_start_sighting leaves it
        h.state.guardian_sighting_pending = True
        record_witnessed(h.state, "whiskered_guardian", world)
        self.wait(h, "cedar", 0.5)
        self.assertNotIn("whiskered_guardian", h.state.v2["sketches"])  # still in sight
        with tempfile.TemporaryDirectory() as folder:  # saved and quit in the middle of it
            path = Path(folder) / "save.json"
            h.state.save(path)
            h.state = State.load(path, world)
        h.state._quest_event_handler = h.manager.handle_event
        self.assertFalse(in_sight(h.state))  # the sighting never comes again
        self.wait(h, "cedar", 0.5)
        row = h.state.v2["sketches"]["whiskered_guardian"]
        self.assertEqual((row["lake"], row["gap"], row["asked"]), ("cedar", True, False))
        self.wait(h, "cedar", sketches.ASK_AFTER_S + 30.0)
        self.assertEqual(toasts(h).count(FINISH), 1)

    def test_an_unanswered_ask_leaves_the_gap_and_never_comes_again(self):
        h = self.harness(talk("quill"), qid="sq_quill", lake="cedar", giver="quill")
        sketches.record(h.state, "whiskered_guardian", "cedar", gap=True)
        self.wait(h, "cedar", sketches.ASK_AFTER_S + sketches.FINISH_OPEN_S + 30.0)
        self.assertEqual(toasts(h).count(FINISH), 1)
        self.assertIsNone(sketches.offer(h.state))
        self.assertTrue(h.state.v2["sketches"]["whiskered_guardian"]["gap"])
        self.wait(h, "cedar", 900.0)
        self.assertEqual(toasts(h).count(FINISH), 1)

    def test_a_witness_drawn_before_its_task_counts_from_the_page(self):
        h = self.harness(talk("quill"), sketch("whiskered_guardian"), qid="sq_quill", lake="cedar",
                         giver="quill")
        sketches.record(h.state, "whiskered_guardian", "cedar", gap=True)
        h.emit(type="npc.hail", npc_id="quill", lake_id="cedar")
        self.assertEqual(h.step("sq_quill"), 1)
        self.wait(h, "cedar", 0.5)  # the next check sees the page
        self.assertEqual(h.state.narrative.quests["sq_quill"].status, "ready")

    def test_draw_it_is_the_star_whales_sketch_prompt(self):
        from .content import load_content_v2
        from .story import scene_conversation
        story = load_content_v2()
        h = TaskHarness(self, [main("mq_nebula_4", "orion_cat", [sketch("star_whale"), talk("orion_cat")],
                                    lake="nebula")], lake="nebula")
        h.accept("mq_nebula_4")
        choice = story.scenes["story_c5_whale"]["choices"][0]
        self.assertEqual((choice["text"], choice["sketch"]), ("Draw it", "star_whale"))
        chat = scene_conversation(h.state, story, "story_c5_whale")
        while "choices" not in chat.node(story):
            chat.advance(h.state, story)
        self.assertEqual(chat.node(story)["choices"][0]["sketch"], "star_whale")
        chat.advance(h.state, story)  # "Draw it"
        self.assertEqual(h.state.v2["sketches"]["star_whale"]["lake"], "nebula")
        self.assertEqual(h.step("mq_nebula_4"), 1)

    # --- the scheduler ---------------------------------------------------------------------------

    def test_the_drum_grunts_in_the_southern_basin_at_dusk_only(self):
        h = self.harness(talk("dr_alder"), qid="mq_cedar_1", lake="cedar", giver="dr_alder")
        world = self.worlds["cedar"]
        _name, x, z, _r = next(row for row in world.zones if row[0] == "deep")
        h.state.x, h.state.z = x, z
        h.state.game_minutes = 12 * 60 + 30  # 18:30
        due = self.wait(h, "cedar", 120.0)
        self.assertGreaterEqual(due.count("drum_grunt"), 2)
        while "drum_grunt" not in self.wait(h, "cedar", 0.5):
            pass
        self.assertIn("drum_grunt", sketches.present(h.state, world))  # heard, so Bot can draw it
        h.state.game_minutes = 6 * 60  # noon
        self.assertNotIn("drum_grunt", self.wait(h, "cedar", 120.0))
        h.state.game_minutes = 12 * 60 + 30
        _name, x, z, _r = next(row for row in world.zones if row[0] == "flats")
        h.state.x, h.state.z = x, z
        self.assertNotIn("drum_grunt", self.wait(h, "cedar", 120.0))

    def test_an_open_sound_task_brings_its_call_near_its_time_even_unheard(self):
        h = self.harness(sketch("frog", lake_id="briar"), talk("willow"), qid="sq_willow", lake="briar",
                         giver="willow")
        h.state.game_minutes = 13 * 60  # 19:00: within two game hours of the frogs' night
        due = self.wait(h, "briar", sketches.WAIT_S + 1.0)
        self.assertEqual(due, ["frog"])  # muted, or never scheduled: it comes all the same
        self.assertIn("frog", sketches.present(h.state, self.worlds["briar"]))
        h.state.game_minutes = 6 * 60  # noon: far from the frogs' hours
        h.state.sketch = None
        self.assertEqual(self.wait(h, "briar", 60.0), [])

    def test_a_heard_call_holds_the_scheduler_back(self):
        h = self.harness(sketch("larch_wind"), talk("willa_larch"), qid="mq_flathead_1",
                         lake="flathead", giver="willa_larch")
        due = []
        for _ in range(int(60 / 0.5)):
            h.state.anim += 0.5
            sketches.heard(h.state, "larch_wind")  # the mixer keeps playing it
            due += sketches.tick(h.state, self.worlds["flathead"], h.content, 0.5, playing=True)
        self.assertEqual(due, [])

    # --- content ---------------------------------------------------------------------------------

    def test_the_validator_checks_sketch_steps(self):
        def errs(*steps, lake="cedar"):
            return task_errors([main("mq_cedar_1", "dr_alder", [task(step) for step in steps], lake=lake)])
        self.assertEqual(errs({"type": "sketch", "subject_id": "drum_grunt", "zone_id": "cedar:deep",
                               "windows": [[1020, 1200]], "weather": ["clear", "fair"]}), [])
        for step, fragment in (
                ({"type": "sketch", "subject_id": "kraken"}, "unknown value"),
                ({"type": "sketch"}, "missing required field 'subject_id'"),
                ({"type": "sketch", "subject_id": "larch_wind", "lake_id": "cedar"}, "no larch_wind to sketch"),
                ({"type": "sketch", "subject_id": "whiskered_guardian", "zone_id": "cedar:deep"}, "witness"),
                ({"type": "sketch", "subject_id": "heron", "weather": "sunny"}, "unknown value"),
                ({"type": "sketch", "subject_id": "heron", "lake_id": "cedar", "zone_id": "cedar:deep"},
                 "exactly one of"),
                ({"type": "sketch", "subject_id": "heron", "distance_m": 3}, "unknown field")):
            with self.subTest(step=step):
                found = errs(step)
                self.assertTrue(any(fragment in line for line in found), found)

    def test_witness_subjects_and_lakes_agree(self):
        self.assertEqual(set(SKETCH_WITNESS), {"whiskered_guardian", "star_whale"})
        self.assertEqual(SKETCH_LAKES["drum_grunt"], ("cedar",))
        self.assertEqual(SKETCH_LAKES["sky_reflection"], ("crater",))
        self.assertEqual(sketchart.GAP, 0.7)


class SketchKey(unittest.TestCase):
    """The Sketch key in play, its row in Controls, and a pad's way through the pause menu."""

    @classmethod
    def setUpClass(cls):
        from .world import World
        cls.world = World("crater")

    def setUp(self):
        from .game import Session
        from .sim import State
        folder = tempfile.TemporaryDirectory(prefix="trotline-sketch-")
        self.addCleanup(folder.cleanup)
        self.session = Session(self.world, Path(folder.name) / "save.json", State.new(self.world, seed=41), False)
        self.session.ui.mode = "play"
        self.session.state.anchored = False

    def tick(self, *pressed, dt=0.05):
        from .platform import Input
        keys = Input()
        keys.keyboard_pressed = keys.keyboard_held = keys.pressed = keys.held = set(pressed)
        self.session.tick(keys, dt)

    def test_sketch_is_rebindable_and_never_shares_a_key(self):
        from .gamepad import ACTION_SYMBOLS, DEFAULT_KEY_BINDINGS, set_key_binding
        from .ui import KEY_ACTION_LABELS, _KEYBOARD_ROWS
        self.assertIn("sketch", ACTION_SYMBOLS)
        self.assertEqual(DEFAULT_KEY_BINDINGS["sketch"], "l")
        self.assertEqual(list(DEFAULT_KEY_BINDINGS.values()).count("l"), 1)
        self.assertEqual(KEY_ACTION_LABELS["sketch"], ui_text("ui.controls.sketch"))
        self.assertIn((ui_text("ui.controls.sketch"), ("sketch",)), [cell for _title, page in _KEYBOARD_ROWS for row in page for cell in row])
        self.assertEqual(set_key_binding(None, "sketch", "y")["sketch"], "y")

    def test_the_key_draws_and_stops_and_the_pause_menu_draws_for_a_pad(self):
        from .ui import pause_options
        state = self.session.state
        self.assertNotIn(ui_text("ui.controls.sketch"), pause_options(state))
        self.tick(dt=0.6)  # Caldera Rim Dock: the survey marker is in view
        self.assertEqual(sketches.offer(state), "survey_marker")
        self.assertIn(ui_text("ui.controls.sketch"), pause_options(state))
        self.tick("l")
        self.assertIsNotNone(sketches.drawing(state))
        self.tick("l")  # stops it
        self.assertIsNone(sketches.drawing(state))
        self.session.ui.mode = "pause"
        self.session.ui.pause_i = pause_options(state).index(ui_text("ui.controls.sketch"))
        self.tick("return")
        self.assertEqual(self.session.ui.mode, "play")
        self.assertIsNotNone(sketches.drawing(state))
        for _ in range(80):
            self.tick()
        self.assertEqual(state.v2["sketches"]["survey_marker"]["lake"], "crater")

    def test_a_heard_sound_counts_with_captions_off_and_a_scheduled_call_is_captioned(self):
        state = self.session.state
        state.v2["settings"]["captions"] = False
        self.session.hear_ambient("frog")
        self.assertEqual(state.sketch["heard"]["frog"][0], "crater")
        state.v2["settings"]["captions"] = True
        with patch("fishing.sketches.tick", return_value=["drum_grunt"]):
            self.tick()
        self.assertIn("drum_grunt", self.session.cues)
        self.assertEqual(self.session.ui.caption, "A drum grunts under the boat.")


if __name__ == "__main__":
    unittest.main()
