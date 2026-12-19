"""Riddle spots and Bot's hint ladder (PR 3, M13, B-MECHANICS C3): hidden places found within
30 m, three hints that end in a mark on the chart, and Pounce's letter, a choice of three cats.

Quest rows here are authored for the test against the real roster, lakes and places, with the
script's own words (C2, C5 and C0 scripts). The shipped content gains these quests in PR 5.
"""
from copy import deepcopy
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from . import riddles
from .lakes import place
from .test_extensions import task, toasts
from .test_quests_v2 import Worlds
from .test_tasks import TaskHarness, main, task_content, task_errors

QUILL = {"hint1": "Bot: I think Quill means a place where the water is loud.",
         "hint2": "Bot: Loud water and stones. I think it is near Dam riprap. We can look from the safe side.",
         "hint3": "Bot: I have marked the spot on the chart. I hope Quill does not mind.",
         "done": "Bot: There is something blue under the stones, far off. The current is strong there. "
                 "We should tell Doc, not touch it."}
PATCH = {"spots": [{"riddle": "First one says: \"Where the trees drop snacks.\"",
                    "hint1": "Bot: Snacks from trees. I think kitten Patch meant nuts.",
                    "hint2": "Bot: Belle's pecan trees. I think it is Flooded shoreline."},
                   {"riddle": "Second: \"Where the grumpy one fishes.\" Kitten me was rude.",
                    "hint1": "Bot: Someone grumpy who fishes. Only at night, I think.",
                    "hint2": "Bot: Hank fishes Creek channels. I think that is the place."},
                   {"riddle": "Last one: \"Where I live.\" …Oh. Kitten me wasn't very good at hiding.",
                    "hint1": "Bot: Where Patch lives. He is usually in Clear Creek coves."}],
         "hint3": "Bot: I have marked it on the chart. Kitten Patch will never know."}
POUNCE = {"hint1": "Bot: The stamp has a frog on it. People pick a stamp for whoever opens the letter.",
          "hint2": "Bot: Someone who has never met a frog would love a frog stamp most of all.",
          "hint3": "Bot: I have circled one name. I think it is the right one. I am fairly sure.",
          "wrong": {"belle_pecan": "Bot: It smells of her pecans, but it isn't her writing. I think it was "
                                   "written near her stand, not by her.",
                    "pip_pebble": "Bot: The handwriting looks like theirs. I think they wrote it. Nobody sends "
                                  "themselves a frog, though."},
          "done": "Bot: Andi. It has to be Andi. Nobody else would want a frog stamp that much."}
VEGA_FOUND = "Bot: Three bright stars, all standing in the water at once. I think this is the place."
FOUND_BARK = "Bot: There is something here. I think this is the place."
OFFER = "Bot: Would you like a hint? I have small ones and bigger ones."
SPOTS = ["cedar:patch_riddle_1", "cedar:patch_riddle_2", "cedar:patch_riddle_3"]
LETTER = ["andi", "belle_pecan", "pip_pebble"]


def riddle(refs, npc, lines=None):
    return task({"type": "riddle", "waypoint_ids": list(refs)}, npc=npc, lines=lines)


def deduction(lines=None, answer="andi"):
    return task({"type": "deduction", "npc_ids": list(LETTER), "answer": answer}, lines=lines)


def talk(npc):
    return task({"type": "talk_to", "npc_id": npc}, npc=npc)


def centre(ref):
    row = place(ref)[1]
    return float(row["x"]), float(row["z"])


class Riddles(Worlds):
    """M13 (C3): hidden spots, the hint ladder, and the deduction."""

    def harness(self, *tasks, qid="mq_cedar_3", kind="main", lake="cedar", giver="dr_alder"):
        h = TaskHarness(self, [main(qid, giver, list(tasks), kind=kind, lake=lake)], lake=lake)
        h.accept(qid)
        h.state.toasts.clear()  # the lake's own arrival line
        return h

    def tick(self, h, lake="cedar", dt=0.0):
        riddles.tick(h.state, self.worlds[lake], h.content, dt)

    def at(self, h, ref, off=0.0, lake="cedar"):
        x, z = centre(ref)
        h.state.x, h.state.z = x + off, z
        self.tick(h, lake)

    def data(self, h, qid="mq_cedar_3"):
        return h.state.narrative.quests[qid].progress["data"]

    # --- the acceptance -----------------------------------------------------------------------

    def test_asking_three_times_always_solves_the_riddle(self):
        from .questmarks import marks
        h = self.harness(riddle(["cedar:quill_glint"], "quill", QUILL), talk("dr_alder"))
        world = self.worlds["cedar"]
        self.assertEqual([m for m in marks(h.state, world, h.content) if m.quest_id == "mq_cedar_3"], [])
        for k in (1, 2, 3):
            self.assertTrue(riddles.hint(h.state, h.content, "mq_cedar_3"))
            self.assertEqual(toasts(h)[-1], QUILL[f"hint{k}"])
            self.assertEqual(riddles.hints_used(h.state, "mq_cedar_3.t1"), k)
        # The third marks the spot on the chart, with the quest's name; the way there is open.
        shown = [m for m in marks(h.state, world, h.content) if m.quest_id == "mq_cedar_3"]
        self.assertEqual([(m.x, m.z, m.label) for m in shown], [(*centre("cedar:quill_glint"), "Mq Cedar 3")])
        # Asking again says the last one again and counts nothing.
        self.assertFalse(riddles.hint(h.state, h.content, "mq_cedar_3"))
        self.assertEqual(toasts(h)[-1], QUILL["hint3"])
        self.assertEqual(riddles.hints_used(h.state, "mq_cedar_3.t1"), 3)
        self.at(h, "cedar:quill_glint", 20.0)
        self.assertEqual(h.step("mq_cedar_3"), 1)
        self.assertIn(QUILL["done"], toasts(h))  # Bot's own done line says it: no found bark
        self.assertNotIn(FOUND_BARK, toasts(h))
        # A riddle with no lines at all is solved by asking, too: the mark comes all the same.
        h = self.harness(riddle(["cedar:quill_glint"], "quill"), talk("dr_alder"))
        asks = 0
        while riddles.marked_spot(*riddles.task_of(h.state, h.content, "mq_cedar_3")[2:]) is None:
            asks += 1
            riddles.hint(h.state, h.content, "mq_cedar_3")
        self.assertLessEqual(asks, 3)

    def test_a_wrong_pick_changes_nothing_else(self):
        h = self.harness(deduction(POUNCE), talk("andi"), qid="sq_pounce", kind="side", lake="nebula",
                         giver="pounce")
        before = (deepcopy(h.state.narrative.quests["sq_pounce"].progress), deepcopy(h.state.v2),
                  h.state.money, list(h.state.well))
        for cat in ("belle_pecan", "pip_pebble"):
            self.assertFalse(riddles.pick(h.state, h.content, "sq_pounce", cat))
            self.assertEqual(toasts(h)[-1], POUNCE["wrong"][cat])
        self.assertEqual((h.state.narrative.quests["sq_pounce"].progress, h.state.v2, h.state.money,
                          list(h.state.well)), before)
        self.assertEqual(riddles.wrong_text(h.state, h.content, "sq_pounce", "belle_pecan"),
                         POUNCE["wrong"]["belle_pecan"])
        self.assertTrue(riddles.pick(h.state, h.content, "sq_pounce", "andi"))
        self.assertEqual(h.step("sq_pounce"), 1)
        self.assertIn(POUNCE["done"], toasts(h))

    def test_the_book_says_solved_without_help_only_when_no_hint_was_used(self):
        from .bookview import BookView
        from .platform import Text
        from .ui import UI, UIState, journal_quest_ids, quest_journal_details
        text = Text()
        self.addCleanup(text.close)
        for asked in (0, 1):
            with self.subTest(hints=asked):
                h = self.harness(riddle(["cedar:quill_glint"], "quill", QUILL), talk("dr_alder"))
                for _ in range(asked):
                    riddles.hint(h.state, h.content, "mq_cedar_3")
                self.assertFalse(quest_journal_details(h.state, h.content, "mq_cedar_3")["solved_alone"])
                self.at(h, "cedar:quill_glint")
                self.assertEqual(quest_journal_details(h.state, h.content, "mq_cedar_3")["solved_alone"],
                                 asked == 0)
                painter = UI(text, self.worlds["cedar"])
                painter.narrative_content = h.content
                ui = UIState(mode="journal", journal_page=3)
                ui.journal_quest_i = journal_quest_ids(h.state, h.content).index("mq_cedar_3")
                frame = np.zeros((720, 1280, 3), np.uint8)
                pages, _top, _width = BookView(painter, frame, h.state, ui).story_pages()
                lines = [line for page in pages for column in page for line in column]
                self.assertEqual("Solved without help" in lines, asked == 0)
                # The count is kept in the save, so the Book still knows after a reload.
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "save.json"
                    h.state.save(path)
                    from .sim import State
                    loaded = State.load(path, self.worlds["cedar"])
                self.assertEqual(riddles.hints_used(loaded, "mq_cedar_3.t1"), asked)

    # --- C3's rules ---------------------------------------------------------------------------

    def test_a_hidden_spot_is_found_within_30_m_and_not_before(self):
        h = self.harness(riddle(["nebula:three_stars"], "vega", {"found": VEGA_FOUND}), talk("vega"),
                         qid="mq_nebula_2", lake="nebula", giver="vega")
        self.at(h, "nebula:three_stars", 31.0, lake="nebula")
        self.assertEqual(h.step("mq_nebula_2"), 0)
        self.at(h, "nebula:three_stars", 29.0, lake="nebula")
        self.assertEqual(h.step("mq_nebula_2"), 1)
        self.assertIn(VEGA_FOUND, toasts(h))
        self.assertNotIn(FOUND_BARK, toasts(h))
        # A spot with no line of its own: Bot's bark says it.
        h = self.harness(riddle(["nebula:three_stars"], "vega"), talk("vega"), qid="mq_nebula_2", lake="nebula",
                         giver="vega")
        self.at(h, "nebula:three_stars", lake="nebula")
        self.assertIn(FOUND_BARK, toasts(h))
        # Off its lake nothing is found, however near the numbers.
        h = self.harness(riddle(["nebula:three_stars"], "vega"), talk("vega"), qid="mq_nebula_2", lake="nebula",
                         giver="vega")
        h.state.x, h.state.z = centre("nebula:three_stars")
        self.tick(h, "briar")
        self.assertEqual(h.step("mq_nebula_2"), 0)

    def test_patchs_riddles_are_told_in_turn_and_found_in_order(self):
        from .questmarks import marks
        h = self.harness(riddle(SPOTS, "patch", PATCH), talk("patch"), qid="sq_patch", kind="side", giver="patch")
        self.tick(h)
        self.assertEqual(toasts(h), ["Patch: " + PATCH["spots"][0]["riddle"]])
        self.tick(h)
        self.assertEqual(len(toasts(h)), 1)  # told once
        self.at(h, SPOTS[1])  # the second place first: nothing yet
        self.assertEqual(self.data(h, "sq_patch").get("found", 0), 0)
        # Each spot has its own small hints, then the shared third, which marks only that spot.
        for key in ("hint1", "hint2"):
            riddles.hint(h.state, h.content, "sq_patch")
            self.assertEqual(toasts(h)[-1], PATCH["spots"][0][key])
        riddles.hint(h.state, h.content, "sq_patch")
        self.assertEqual(toasts(h)[-1], PATCH["hint3"])
        shown = [(m.x, m.z) for m in marks(h.state, self.worlds["cedar"], h.content) if m.quest_id == "sq_patch"]
        self.assertEqual(shown, [centre(SPOTS[0])])
        self.at(h, SPOTS[0])
        self.assertEqual(toasts(h)[-2:], [FOUND_BARK, "Patch: " + PATCH["spots"][1]["riddle"]])
        self.assertEqual([m for m in marks(h.state, self.worlds["cedar"], h.content) if m.quest_id == "sq_patch"],
                         [])  # the next spot starts unmarked, its hints from the first
        riddles.hint(h.state, h.content, "sq_patch")
        self.assertEqual(toasts(h)[-1], PATCH["spots"][1]["hint1"])
        self.at(h, SPOTS[1])
        # The third has one small hint, then the shared one.
        for line in (PATCH["spots"][2]["hint1"], PATCH["hint3"]):
            riddles.hint(h.state, h.content, "sq_patch")
            self.assertEqual(toasts(h)[-1], line)
        self.assertEqual(riddles.hints_used(h.state, "sq_patch.t1"), 6)
        self.at(h, SPOTS[2])
        self.assertEqual(h.step("sq_patch"), 1)

    def test_after_six_quiet_minutes_bot_offers_and_hints(self):
        h = self.harness(riddle(["cedar:quill_glint"], "quill", QUILL), talk("dr_alder"))
        h.state.x, h.state.z = 0.0, 0.0
        self.tick(h, dt=riddles.QUIET_S - 1.0)
        self.assertEqual(toasts(h), [])
        self.tick(h, dt=1.0)
        self.assertEqual(toasts(h), [OFFER, QUILL["hint1"]])
        self.tick(h, dt=riddles.QUIET_S)
        self.assertEqual(toasts(h), [OFFER, QUILL["hint1"], QUILL["hint2"]])  # offered once only
        # A hint that came by itself isn't counted as used (Aven's call on #261); an asked one is.
        self.assertEqual(riddles.hints_used(h.state, "mq_cedar_3.t1"), 0)
        # Asking resets the clock; so does a reload (it isn't saved).
        self.tick(h, dt=200.0)
        riddles.hint(h.state, h.content, "mq_cedar_3")
        self.assertEqual(riddles.hints_used(h.state, "mq_cedar_3.t1"), 1)
        self.tick(h, dt=200.0)
        self.assertEqual(len(toasts(h)), 4)
        self.tick(h, dt=riddles.QUIET_S)  # all three given: nothing more by itself
        self.assertEqual(len(toasts(h)), 4)
        # Solved after hints that only came by themselves, even the chart's mark: without help.
        h = self.harness(riddle(["cedar:quill_glint"], "quill", QUILL), talk("dr_alder"))
        h.state.x, h.state.z = 0.0, 0.0
        for _ in range(3):
            self.tick(h, dt=riddles.QUIET_S)
        self.assertEqual(riddles.marked_spot(*riddles.task_of(h.state, h.content, "mq_cedar_3")[2:]),
                         "cedar:quill_glint")
        self.at(h, "cedar:quill_glint")
        self.assertTrue(riddles.solved_alone(h.state, h.content, "mq_cedar_3"))
        # Away from the riddle's lake, the clock doesn't run.
        h = self.harness(riddle(["cedar:quill_glint"], "quill", QUILL), talk("dr_alder"))
        self.tick(h, "briar", dt=riddles.QUIET_S * 3)
        self.assertEqual(toasts(h), [])

    def test_a_deductions_last_hint_circles_the_right_name(self):
        from .platform import Text
        from .ui import UI, UIState
        h = self.harness(deduction(POUNCE), talk("andi"), qid="sq_pounce", kind="side", lake="nebula", giver="pounce")
        row = riddles.task_of(h.state, h.content, "sq_pounce")
        self.assertIsNone(riddles.circled(row[2], row[3]))
        for k in (1, 2, 3):
            riddles.hint(h.state, h.content, "sq_pounce")
            self.assertEqual(toasts(h)[-1], POUNCE[f"hint{k}"])
        self.assertEqual(riddles.circled(row[2], row[3]), "andi")
        text = Text()
        self.addCleanup(text.close)
        painter = UI(text, self.worlds["nebula"])
        painter.narrative_content = h.content
        ui = UIState(mode="deduce", deduce_quest="sq_pounce", deduce_i=1)
        circled = np.zeros((720, 1280, 3), np.uint8)
        painter._deduce_picker(circled, h.state, ui)
        row[3].pop("circled")
        plain = np.zeros((720, 1280, 3), np.uint8)
        painter._deduce_picker(plain, h.state, ui)
        self.assertGreater(int(np.any(circled != plain, axis=2).sum()), 40)  # the ring round Andi

    def test_the_journal_asks_bot_and_opens_the_picker(self):
        from .game import Session
        from .ui import journal_quest_ids
        content = task_content([main("sq_pounce", "pounce", [deduction(POUNCE), talk("andi")], kind="side",
                                     lake="nebula")])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        from .quests import accept_quest
        from .sim import State
        world = self.worlds["nebula"]
        state = State.new(world, seed=11)
        with patch("fishing.game.load_content", return_value=content):
            session = Session(world, Path(tmp.name) / "save.json", state, False)
        self.assertTrue(accept_quest(session.state, session._npc_content, "sq_pounce"))
        ui = session.ui
        ui.mode, ui.journal_page = "journal", 3
        ui.journal_quest_i = journal_quest_ids(session.state, session._npc_content).index("sq_pounce")

        def press(*names):
            keys = SimpleNamespace(pressed=set(names), held=set(), mouse_click=None, viewport=(1280, 720),
                                   tap=lambda name, dt: name in names)
            {"journal": session._journal_keys, "deduce": session._deduce_keys}[ui.mode](keys, 0.016)

        press("f")  # Ask Bot
        self.assertEqual(riddles.hints_used(session.state, "sq_pounce.t1"), 1)
        press("c")  # Who is it for?
        self.assertEqual((ui.mode, ui.deduce_quest), ("deduce", "sq_pounce"))
        press("down")
        press("return")  # Belle Pecan: her clue shows, the picker stays
        self.assertEqual((ui.mode, ui.deduce_note), ("deduce", POUNCE["wrong"]["belle_pecan"]))
        self.assertEqual(session.state.narrative.quests["sq_pounce"].progress["step"], 0)
        press("up")
        press("return")  # Andi
        self.assertEqual(ui.mode, "play")
        self.assertEqual(session.state.narrative.quests["sq_pounce"].progress["step"], 1)

    def test_the_story_page_shows_ask_bot_only_on_an_open_puzzle(self):
        from .bookview import book_controls, book_layout
        from .ui import UIState, journal_quest_ids
        h = self.harness(deduction(POUNCE), talk("andi"), qid="sq_pounce", kind="side", lake="nebula", giver="pounce")
        layout = book_layout(1280, 720)
        ui = UIState(mode="journal", journal_page=3)
        ui.journal_quest_i = journal_quest_ids(h.state, h.content).index("sq_pounce")
        self.assertTrue({"ask_bot", "deduce"} <= set(book_controls(layout, h.state, ui, h.content)))
        ui.journal_page = 1
        self.assertFalse({"ask_bot", "deduce"} & set(book_controls(layout, h.state, ui, h.content)))
        ui.journal_page = 3
        riddles.pick(h.state, h.content, "sq_pounce", "andi")
        self.assertFalse({"ask_bot", "deduce"} & set(book_controls(layout, h.state, ui, h.content)))
        q = self.harness(riddle(["cedar:quill_glint"], "quill", QUILL), talk("dr_alder"))
        ui.journal_quest_i = journal_quest_ids(q.state, q.content).index("mq_cedar_3")
        controls = book_controls(layout, q.state, ui, q.content)
        self.assertIn("ask_bot", controls)
        self.assertNotIn("deduce", controls)
        # The Journal's Bot line is the riddle's last hint, so it can be read again.
        from .ui import quest_journal_details
        riddles.hint(q.state, q.content, "mq_cedar_3")
        self.assertEqual(quest_journal_details(q.state, q.content, "mq_cedar_3")["latest_bot_note"], QUILL["hint1"])

    # --- validation and words -----------------------------------------------------------------

    def test_the_validator_knows_riddles_and_deductions(self):
        good = [main("sq_patch", "patch", [riddle(SPOTS, "patch", PATCH)], kind="side", lake="cedar"),
                main("sq_pounce", "pounce", [deduction(POUNCE)], kind="side", lake="nebula")]
        self.assertEqual(task_errors(good), [])
        cases = (
            (riddle(["cedar:lamp_buoy_1"], "patch"), "hidden waypoint"),
            (riddle(SPOTS + ["cedar:quill_glint"], "patch"), "at most 3"),
            (riddle(SPOTS[:2], "patch", PATCH), "riddle spot"),  # three spots' lines for two places
            (task({"type": "deduction", "npc_ids": LETTER[:2], "answer": "andi"}), "npc_ids"),
            (task({"type": "deduction", "npc_ids": LETTER, "answer": "pounce"}), "answer"),
            (deduction({"wrong": {"andi": "Bot: No."}}), "wrong"),
            (task({"type": "catnap", "zone_id": "cedar:open"}, lines={"hint1": "Bot: Try the reeds."}), "hint1"),
        )
        for row, words in cases:
            with self.subTest(words=words):
                lake = "nebula" if row["objective"]["type"] == "deduction" else "cedar"
                found = "\n".join(task_errors([main("sq_patch", "patch", [row], kind="side", lake=lake)]))
                self.assertIn(words, found)

    def test_the_export_names_the_scripts_nodes(self):
        from .questaudit import strings
        docs = {"quests": [main("sq_patch", "patch", [riddle(SPOTS, "patch", PATCH)], kind="side", lake="cedar"),
                           main("sq_pounce", "pounce", [deduction(POUNCE)], kind="side", lake="nebula")]}
        rows = {row["id"]: row for row in strings(docs, task_content(docs["quests"]))}
        self.assertEqual(rows["dlg.sq_patch.t1.r1.1"]["speaker"], "Patch")
        self.assertEqual(rows["dlg.sq_patch.t1.r1.hint1.1"]["speaker"], "Bot")
        self.assertIn("dlg.sq_patch.t1.r3.hint1.1", rows)
        self.assertNotIn("dlg.sq_patch.t1.r3.hint2.1", rows)
        self.assertEqual(rows["dlg.sq_patch.t1.hint3.1"]["speaker"], "Bot")
        self.assertEqual(rows["dlg.sq_pounce.t1.wrong_belle.1"]["speaker"], "Bot")
        self.assertIn("dlg.sq_pounce.t1.wrong_pip.1", rows)
        plan = (Path(__file__).resolve().parents[1] / "docs/v1/expansion/dialogue-strings.tsv").read_text(
            encoding="utf-8")
        for node in ("sq_patch.t1.r1.hint1", "sq_patch.t1.hint3", "sq_pounce.t1.wrong_belle", "sq_pounce.t1.wrong_pip"):
            self.assertIn(f"dlg.{node}.1\t", plan)

    def test_no_reward_depends_on_a_hint(self):
        rewards = []
        for asked in (0, 3):
            h = self.harness(riddle(["cedar:quill_glint"], "quill", QUILL), talk("dr_alder"))
            for _ in range(asked):
                riddles.hint(h.state, h.content, "mq_cedar_3")
            self.at(h, "cedar:quill_glint")
            rewards.append((h.step("mq_cedar_3"), h.state.money))
        self.assertEqual(rewards[0], rewards[1])


if __name__ == "__main__":
    unittest.main()
