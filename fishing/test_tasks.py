"""Expansion plumbing (PR 1): multi-task quests (M1), the friendship ledger (M2), fact lines (M3)
and the quest audit and string export (M4).

The rows here are authored for the test against the real roster, lakes and places, like
test_quests_v2's. The shipped content has no main or side quests yet; PR 5 adds them.
"""
from copy import deepcopy
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from . import facts, questaudit
from .content import FACT_KEYS, ContentError, load_content, validate_content_v2
from .data import CONTENT_V2_RAW
from .dialogue import _claim_and_pay, _turn_in_reward, enter_node, open_conversation
from .narrative import NarrativeState
from .npcs import NPC, PIN_CAP, cast, pinned, pinned_today
from .pacingstory import CHAPTER_LAKE
from .quests import (NOTE_CHAPTERS, accept_quest, befriend_due, favors, favors_done, friendship, owed_lines,
                     quest_available, steps_of, tasks_of)
from .sim import State
from .test_quests_v2 import Harness, Worlds, raw_with

ROOT = Path(__file__).resolve().parents[1]
LINES = {"offer": "Would you help me with something?", "done": "Thank you, {Skipper}."}


def nap(zone="briar:open", npc=None, **extra):
    """A task whose step is a catnap in `zone`."""
    return {"objective": {"type": "catnap", "zone_id": zone}, "npc_id": npc, "journal": f"Nap in {zone}.", **extra}


def main(qid, giver, tasks, kind="main", lake="briar", reward=None, **extra):
    row = {"id": qid, "kind": kind, "giver_id": giver, "lake_id": lake, "title": qid.replace("_", " ").title(),
           "reward": reward if reward is not None else {"cash": 50}, "lines": dict(LINES),
           "tasks": [{"id": f"{qid}.t{k}", **task} for k, task in enumerate(tasks, 1)]}
    row.update(extra)
    return row


def task_raw(rows, cats=(), rosters=None):
    """The shipped content with these rows; each main or side quest joins its giver's roster, and
    `rosters` (cat → quest ids) replaces whole rosters. A water cat with tasks and no cats row
    gets one with a befriend line, as the ledger needs (B11)."""
    cats = list(cats)
    named = {row["id"] for row in cats}
    for row in rows:
        for task in row.get("tasks", ()):
            who = task.get("npc_id")
            if who and who not in named and cast().names.get(who) and who not in cast().hosts.values():
                named.add(who)
                cats.append({"id": who, "greetings": {"friend": "Good to see you."}, "befriend": "For you."})
    raw = raw_with(rows, cats)
    npcs = {row["id"]: row for row in raw["npcs.json"]["npcs"]}
    for row in rows:
        if row.get("kind") in ("main", "side") and row["id"] not in npcs[row["giver_id"]]["quests"]:
            npcs[row["giver_id"]]["quests"] = list(npcs[row["giver_id"]]["quests"]) + [row["id"]]
    for npc_id, ids in (rosters or {}).items():
        npcs[npc_id]["quests"] = list(ids)
    return raw


def task_content(rows, cats=(), rosters=None):
    return load_content(gameplay=validate_content_v2(task_raw(rows, cats, rosters)))


def task_errors(rows, cats=(), rosters=None):
    try:
        validate_content_v2(task_raw(rows, cats, rosters))
    except ContentError as exc:
        return str(exc).splitlines()
    return []


class TaskHarness(Harness):
    def __init__(self, test, rows, cats=(), rosters=None, lake="briar"):
        from .quests import QuestManager
        self.content = task_content(rows, cats, rosters)
        self.state = State.new(test.worlds[lake], seed=73)
        self.manager = QuestManager(self.content)
        self.state._quest_event_handler = self.manager.handle_event

    def nap(self, zone="briar:open"):
        self.emit(type="catnap.complete", lake_id=zone.partition(":")[0], zone_id=zone)

    def step(self, qid):
        return self.state.narrative.quests[qid].progress.get("step")

    def reload(self, test):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save.json"
            self.state.save(path)
            self.state = State.load(path, test.worlds["briar"])
        self.state._quest_event_handler = self.manager.handle_event


def npc(world, npc_id):
    roster = cast()
    return NPC(npc_id, roster.names[npc_id], None, world.anchors[roster.anchors[npc_id]], False)


def chat_texts(chat, state, content, stop=None):
    """Read a conversation to its first choice (or `stop`), entering each node as the game does."""
    texts = []
    while chat is not None:
        node = chat.node(content)
        enter_node(state, node)
        texts.append(node["text"])
        if "choices" in node or chat.node_id == stop or not chat.advance(state, content):
            break
    return texts


class MultiTaskQuests(Worlds):
    """M1 (B6): a quest's tasks run in order, each with its cat, `obj:` line and lines."""

    def test_existing_quests_load_as_one_task_quests(self):
        content = load_content()
        for qid, definition in content.quests.items():
            if "kind" not in definition:
                continue
            tasks = tasks_of(definition)
            self.assertEqual(len(tasks), 1, qid)
            self.assertEqual(tasks[0]["id"], f"{qid}.t1")
            self.assertEqual(tasks[0]["npc_id"], definition["giver_id"])
            self.assertEqual(tasks[0]["journal"], definition["journal"])
            objective = definition["objective"]
            self.assertEqual(steps_of(definition), objective if isinstance(objective, list) else [objective])

    def test_the_validator_checks_tasks(self):
        good = main("mq_briar_1", "marigold", [nap(npc="marigold"), nap(npc="willow")])
        self.assertEqual(task_errors([good]), [])
        bad = deepcopy(good)
        bad["tasks"][1]["id"] = "mq_briar_1.t3"
        del bad["tasks"][0]["journal"]
        bad["objective"] = {"type": "catnap"}
        bad["tasks"][0]["npc_id"] = "nobody"
        found = "\n".join(task_errors([bad]))
        self.assertIn("expected 'mq_briar_1.t2'", found)
        self.assertIn("missing required field 'journal'", found)
        self.assertIn("a main or side quest keeps these on its tasks", found)
        self.assertIn("tasks[0].npc_id", found)
        seven = main("mq_briar_2", "marigold", [nap(npc="marigold")] * 7)
        self.assertIn("expected 1–6 tasks", "\n".join(task_errors([seven])))
        self.assertIn("expected sq_<name>", "\n".join(task_errors([main("mq_x", "marigold", [nap()], kind="side")])))
        ripple = main("mq_briar_3", "marigold", [nap(npc="marigold", reward={"ripple_id": "ripple_11"})])
        self.assertIn("Ripples come from the friendship ledger", "\n".join(task_errors([ripple])))

    def test_tasks_run_in_order_and_each_reward_is_paid_once_across_reloads(self):
        rows = [main("mq_briar_1", "marigold", [
            nap("briar:lilies", "marigold", reward={"cash": 10}),
            {"objective": {"type": "talk_to", "npc_id": "willow"}, "npc_id": "willow", "journal": "See Willow.",
             "reward": {"items": {"dough": 6}}},
            nap("briar:rocks", "old_gus", reward={"cash": 7})])]
        h = TaskHarness(self, rows)
        h.accept("mq_briar_1")
        money, dough = h.state.money, h.state.bait.get("dough", 0)
        h.nap("briar:rocks")  # the third task's place counts for nothing yet
        self.assertEqual(h.step("mq_briar_1"), 0)
        h.nap("briar:lilies")
        self.assertEqual(h.step("mq_briar_1"), 1)
        self.assertEqual(h.state.money, money + 10)
        for _ in range(2):
            h.reload(self)
            self.assertEqual(h.step("mq_briar_1"), 1)
            self.assertFalse(h.state.narrative.record_task_claim("mq_briar_1.t1"))
        h.emit(type="npc.hail", npc_id="willow", lake_id="briar")
        self.assertEqual(h.step("mq_briar_1"), 2)
        self.assertEqual(h.state.bait["dough"], dough + 6)
        h.reload(self)
        h.nap("briar:rocks")
        self.assertEqual(h.status("mq_briar_1"), "ready")
        self.assertEqual(h.state.money, money + 17)
        h.reload(self)
        claims = [c for c in h.state.narrative.reward_claims if c.startswith("mq_briar_1.t")]
        self.assertEqual(claims, ["mq_briar_1.t1:reward", "mq_briar_1.t2:reward", "mq_briar_1.t3:reward"])
        self.assertTrue(_claim_and_pay(h.state, h.content, "mq_briar_1"))
        self.assertFalse(_claim_and_pay(h.state, h.content, "mq_briar_1"))
        self.assertEqual(h.state.money, money + 67)
        self.assertEqual(h.status("mq_briar_1"), "completed")

    def test_task_claims_are_known_keys(self):
        ledger = NarrativeState()
        self.assertFalse(ledger.record_task_claim("mq_briar_1.t1"))  # not accepted: nothing to pay
        ledger.quest("mq_briar_1").status = "active"
        self.assertTrue(ledger.record_task_claim("mq_briar_1.t1"))
        self.assertFalse(ledger.record_task_claim("mq_briar_1.t1"))
        raw = ledger.to_json()
        raw["reward_claims"] += ["mq_briar_1.t0:reward", "foo.t1:reward"]
        loaded = NarrativeState.from_json(raw)
        self.assertIn("mq_briar_1.t1:reward", loaded.reward_claims)
        self.assertNotIn("foo.t1:reward", loaded.reward_claims)

    def test_a_list_of_quests_blocks_until_every_one_is_done_and_arcs_run_in_any_order(self):
        arcs = [main(f"mq_briar_{n}", giver, [nap(zone, giver)])
                for n, giver, zone in ((2, "marigold", "briar:lilies"), (3, "willow", "briar:rocks"),
                                       (4, "old_gus", "briar:cypress"))]
        note = main("mq_briar_5", "biscuit", [nap(npc="biscuit")],
                    requires={"quest": ["mq_briar_2", "mq_briar_3", "mq_briar_4"]})
        h = TaskHarness(self, arcs + [note])
        for row in arcs:
            h.accept(row["id"])
        for qid, zone in (("mq_briar_4", "briar:cypress"), ("mq_briar_2", "briar:lilies"),
                          ("mq_briar_3", "briar:rocks")):
            others = {q: h.status(q) for q in ("mq_briar_2", "mq_briar_3", "mq_briar_4") if q != qid}
            h.nap(zone)
            self.assertEqual(h.status(qid), "ready")
            for other, status in others.items():
                self.assertEqual(h.status(other), status)
        for qid in ("mq_briar_2", "mq_briar_3"):
            self.assertTrue(_claim_and_pay(h.state, h.content, qid))
            self.assertFalse(quest_available(h.state, h.content, "mq_briar_5"))
        self.assertTrue(_claim_and_pay(h.state, h.content, "mq_briar_4"))
        self.assertTrue(quest_available(h.state, h.content, "mq_briar_5"))

    def test_a_lakes_note_ends_its_chapter_and_the_table_matches_the_story(self):
        self.assertEqual(NOTE_CHAPTERS, {f"mq_{lake}_5": chapter for chapter, lake in CHAPTER_LAKE.items()})
        h = TaskHarness(self, [main("mq_briar_5", "marigold", [nap(npc="marigold")])])
        h.accept("mq_briar_5")
        h.nap()
        self.assertNotIn(1, h.state.v2["story"].get("completed_chapters", []))
        self.assertTrue(_claim_and_pay(h.state, h.content, "mq_briar_5"))
        self.assertIn(1, h.state.v2["story"]["completed_chapters"])

    def test_the_turn_in_cat_takes_the_turn_in_and_the_giver_waits(self):
        rows = [main("mq_briar_1", "marigold", [nap()], turn_in_npc="willow")]  # the giver's own task: no favor
        h = TaskHarness(self, rows)
        world = self.worlds["briar"]
        h.accept("mq_briar_1")
        h.nap()
        self.assertEqual(h.status("mq_briar_1"), "ready")
        self.assertEqual(pinned(h.state, h.content), frozenset({"willow"}))
        chat = open_conversation(npc(world, "marigold"), h.state, h.content, world=world)
        self.assertEqual(chat.node_id, h.content.quests["mq_briar_1"]["dialogue"]["active"])
        with patch("fishing.dialogue.nearby_npc", return_value=npc(world, "marigold")):
            self.assertFalse(_turn_in_reward(h.state, h.content, "mq_briar_1", "marigold"))
        chat = open_conversation(npc(world, "willow"), h.state, h.content, world=world)
        self.assertEqual(chat.node_id, h.content.quests["mq_briar_1"]["dialogue"]["ready"])
        self.assertEqual(chat.node(h.content)["speaker_id"], "willow")
        with patch("fishing.dialogue.nearby_npc", return_value=npc(world, "willow")):
            self.assertTrue(_turn_in_reward(h.state, h.content, "mq_briar_1", "willow"))
        self.assertEqual(h.status("mq_briar_1"), "completed")

    def test_a_ready_quest_is_marked_at_the_cat_who_takes_it_in(self):
        from .questmarks import _ready_marks
        h = TaskHarness(self, [main("mq_briar_1", "marigold", [nap()], turn_in_npc="willow")])
        world = self.worlds["briar"]
        definition = h.content.quests["mq_briar_1"]
        h.state.npcs = []
        # Willow isn't out: no mark, and never the landing, whose host doesn't take main quests.
        self.assertEqual(_ready_marks(h.state, world, h.content, "mq_briar_1", "Quest", definition), [])
        h.state.npcs = [npc(world, "marigold"), npc(world, "willow")]
        marks = _ready_marks(h.state, world, h.content, "mq_briar_1", "Quest", definition)
        self.assertEqual([(m.label, m.kind) for m in marks], [("Willow", "cat")])

    def test_a_task_brief_is_said_by_its_cat_and_lines_are_owed_to_their_next_hail(self):
        rows = [main("mq_briar_1", "marigold", [
            nap("briar:lilies", "willow", lines={"brief": "The lilies, please.",
                                                 "done": ["Bot: Lilies napped.", "Lovely, Skipper."],
                                                 "after": "Marigold will want to hear."})])]
        h = TaskHarness(self, rows)
        world = self.worlds["briar"]
        h.accept("mq_briar_1")
        self.assertEqual(pinned(h.state, h.content), frozenset({"willow"}))
        willow = npc(world, "willow")
        for _ in range(2):  # a brief is said on every hail while the task is current
            chat = open_conversation(willow, h.state, h.content, world=world)
            self.assertEqual(chat_texts(chat, h.state, h.content), ["The lilies, please."])
        h.nap("briar:lilies")
        self.assertIn("Bot: Lilies napped.", [text for text, _ in h.state.toasts])
        self.assertEqual([row["line"] for _q, row in owed_lines(h.state, "willow")],
                         ["mq_briar_1.t1.done", "mq_briar_1.t1.after"])
        h.reload(self)
        chat = open_conversation(willow, h.state, h.content, world=world)
        texts = chat_texts(chat, h.state, h.content)
        self.assertEqual(texts[:2], ["Lovely, Skipper.", "Marigold will want to hear."])
        self.assertEqual(owed_lines(h.state, "willow"), [])
        chat = open_conversation(willow, h.state, h.content, world=world)
        self.assertNotIn("Lovely, Skipper.", chat_texts(chat, h.state, h.content))

    def test_pins_are_capped_at_three_a_band_and_rotate(self):
        pool = [cat for cat in cast().day["briar"]]
        pins = pool[:5]
        seen = set()
        for day in range(6):
            today = pinned_today(7, "briar", "day", day, pins, ())
            self.assertLessEqual(len(today), PIN_CAP)
            seen |= set(today)
        self.assertEqual(seen, set(pins))
        # A pin the day already brings takes no slot.
        today = pinned_today(7, "briar", "day", 0, pins, pins[:2])
        self.assertEqual(len(today), PIN_CAP)
        self.assertFalse(set(today) & set(pins[:2]))
        self.assertEqual(sorted(pinned_today(7, "briar", "day", 0, pins[:3], ())), sorted(pins[:3]))

    def test_three_arcs_and_two_side_quests_pin_at_most_three_extra_cats(self):
        day_cats = list(cast().day["briar"])[:5]
        rows = [main(f"mq_briar_{n}", "marigold", [nap(npc=cat)]) for n, cat in zip((2, 3, 4), day_cats)]
        rows += [main(f"sq_test_{n}", "marigold", [nap(npc=cat)], kind="side") for n, cat in zip((1, 2), day_cats[3:])]
        h = TaskHarness(self, rows)
        for row in rows:
            h.accept(row["id"])
        self.assertEqual(pinned(h.state, h.content), frozenset(day_cats))
        from .npcs import day_encounters, present_ids
        world = self.worlds["briar"]
        h.state.game_minutes = 6 * 60  # noon on day 0
        present = present_ids(h.state, world, h.content)
        scheduled = set(day_encounters(h.state.narrative.schedule_seed, "briar", 0))
        extra = [cat for cat in present if cat in day_cats and cat not in scheduled]
        self.assertLessEqual(len(extra), PIN_CAP)


class FriendshipLedger(Worlds):
    """M2 (B11): favors, the Ripple at the first, the Keepsake after the last."""

    def rows(self, gift=False):
        last = nap("briar:rocks", "marigold")
        if gift:
            last["reward"] = {"keepsake_id": "ks_marigold"}
        return [main("mq_briar_1", "marigold", [nap("briar:lilies", "marigold"), nap("briar:cypress"), last])]

    def harness(self, gift=False):
        # Marigold's roster is just this quest, so her favors are its two tasks that name her.
        cats = [{"id": "marigold", "greetings": {"day": "Hello."}, "befriend": "Here, take this."}]
        return TaskHarness(self, self.rows(gift), cats, rosters={"marigold": ["mq_briar_1"]})

    def test_the_ripple_comes_with_the_first_favor_and_the_keepsake_with_the_befriend_line(self):
        h = self.harness()
        world = self.worlds["briar"]
        self.assertEqual(favors(h.content, "marigold"), ("mq_briar_1.t1", "mq_briar_1.t3"))
        self.assertEqual(favors_done(h.state, h.content, "marigold"), (0, 2))
        self.assertEqual(friendship(h.state, h.content, "marigold"), "stranger")
        h.accept("mq_briar_1")
        h.nap("briar:lilies")
        self.assertEqual(h.state.v2["ripples_v2"], ["ripple_11"])
        self.assertEqual(favors_done(h.state, h.content, "marigold"), (1, 2))
        self.assertEqual(friendship(h.state, h.content, "marigold"), "acquaintance")
        h.nap("briar:cypress")  # the giver's own task: no one's favor
        self.assertEqual(favors_done(h.state, h.content, "marigold"), (1, 2))
        self.assertFalse(befriend_due(h.state, h.content, "marigold"))
        h.nap("briar:rocks")
        self.assertEqual(h.state.v2["ripples_v2"], ["ripple_11"])  # one Ripple a cat
        self.assertEqual(friendship(h.state, h.content, "marigold"), "friend")
        self.assertTrue(befriend_due(h.state, h.content, "marigold"))
        self.assertEqual(h.state.narrative.ripples, [])  # the Guardian's V3 Ripples are untouched
        chat = open_conversation(npc(world, "marigold"), h.state, h.content, world=world)
        self.assertEqual(chat.node(h.content)["text"], "Here, take this.")
        self.assertEqual(h.state.v2["keepsakes"], ["ks_marigold"])
        self.assertFalse(befriend_due(h.state, h.content, "marigold"))
        chat = open_conversation(npc(world, "marigold"), h.state, h.content, world=world)
        self.assertNotIn("Here, take this.", chat_texts(chat, h.state, h.content))
        self.assertEqual(h.state.v2["keepsakes"], ["ks_marigold"])

    def test_a_gift_line_gives_the_keepsake_and_no_befriend_line_plays(self):
        h = self.harness(gift=True)
        h.accept("mq_briar_1")
        for zone in ("briar:lilies", "briar:cypress", "briar:rocks"):
            h.nap(zone)
        self.assertEqual(h.state.v2["keepsakes"], ["ks_marigold"])
        self.assertFalse(befriend_due(h.state, h.content, "marigold"))
        self.assertEqual(questaudit.gift_problems(h.content), [])

    def test_a_water_cat_with_favors_and_no_gift_needs_a_befriend_line(self):
        found = "\n".join(task_errors(self.rows(), cats=[{"id": "marigold", "greetings": {"day": "Hi."}}]))
        self.assertIn("cats(marigold)", found)
        self.assertIn("expected a befriend line", found)

    def test_a_cat_writes_once_their_last_favor_is_done_in_someone_elses_quest(self):
        from .dialogue import _letters
        from .test_quests_v2 import quest
        rows = [quest("wc_marigold_a", "a", "marigold", "briar", {"type": "catnap"}),
                quest("wc_marigold_b", "b", "marigold", "briar", {"type": "catnap"}),
                main("mq_briar_1", "willow", [nap("briar:lilies", "marigold"), nap("briar:rocks")])]
        cats = [{"id": "marigold", "greetings": {"day": "Hello."}, "letters": ["Dear Skipper. Thank you. Marigold"]}]
        h = TaskHarness(self, rows, cats)
        for qid in ("wc_marigold_a", "wc_marigold_b"):
            h.state.narrative.quest(qid).status = "completed"
        h.accept("mq_briar_1")
        self.assertEqual(favors_done(h.state, h.content, "marigold"), (2, 3))
        h.nap("briar:lilies")  # her last favor; the quest itself is Willow's and still under way
        self.assertEqual(h.status("mq_briar_1"), "active")
        self.assertEqual([row["from"] for row in _letters(h.state)], ["marigold"])

    def test_the_guardian_gate_still_counts_only_v3_ripples(self):
        from .legendary import LEGENDARY_DATA, _check_gate
        h = self.harness()
        guardian = LEGENDARY_DATA["whiskered_guardian"]
        h.state.v2["ripples_v2"] = [f"ripple_{n}" for n in range(11, 45)]
        self.assertFalse(_check_gate(guardian, h.state)[0])
        h.state.narrative.ripples = list(range(1, 9))
        self.assertTrue(_check_gate(guardian, h.state)[0])

    def test_shipped_ripples_name_their_quest_a_giver(self):
        content = load_content()
        for rid, row in content.ripples.items():
            if row.get("npc_id") is None:
                continue
            givers = [d["giver_id"] for d in content.quests.values()
                      if (d.get("reward") or {}).get("ripple_id") == rid and d.get("kind") == "a"]
            self.assertEqual(givers, [row["npc_id"]], rid)

    def test_the_journal_ticks_done_tasks_and_counts_favors(self):
        from .ui import _task_journal
        h = self.harness()
        h.accept("mq_briar_1")
        h.nap("briar:lilies")
        quest = h.content.quests["mq_briar_1"]
        card = _task_journal(h.state, h.content, quest, h.state.narrative.quests["mq_briar_1"])
        self.assertEqual(card["checklist"], ["✓ Nap in briar:lilies."])
        self.assertEqual(card["objective"], "Nap in briar:cypress.")
        self.assertEqual(card["favors"], "Favors: Marigold 1/2")


class FactLines(Worlds):
    """M3 (05 §0 rule 4): a fact line carries a registered check and exactly one fallback."""

    def test_every_key_has_a_live_check(self):
        self.assertEqual(set(facts.REGISTRY), FACT_KEYS)

    def test_appendix_c_lines_map_to_registered_keys(self):
        prompt = (ROOT / "docs/v1/expansion/E-IMPLEMENTATION-PROMPT.md").read_text(encoding="utf-8")
        table = prompt.split("## Appendix C", 1)[1]
        rows = re.findall(r"^\| `([^`]+)` \(Bot, C\d\) \| (.+?) \| (.+?) \|$", table, re.M)
        self.assertEqual(len(rows), 19)
        conditions = {
            "the line's far end is within 60 m of the reed zone.": "line_end_near_reeds",
            "a heron is within 150 m (ambient).": "heron_near",
            "it is Friday on Little Briar (Lake Day).": "lake_day",
            "the haul held no more than one catfish-group fish": "haul_catfish_at_most_one",
            "the haul held no fish tagged `cold`.": "haul_no_cold",
            "the weather is fog or mist when the sketch is taken.": "weather_fog_or_mist",
            "*(no `cond:` line: a live reading": "live",
        }
        for node, condition, fallback in rows:
            beat = re.search(r"the `([a-z_]+)` beat played", condition)
            key = (f"beat:{beat.group(1)}" if beat else
                   next(k for text, k in conditions.items() if condition.startswith(text)))
            self.assertIn(key, facts.REGISTRY, node)
            self.assertIn(fallback, ("`[U]` twin", "silent", "report"), node)

    def test_the_validator_wants_a_known_key_and_one_fallback(self):
        def line(bubble):
            return task_errors([main("mq_briar_1", "marigold", [nap(npc="marigold",
                                                                     lines={"done": ["Hm.", bubble]})])])
        self.assertEqual(line({"fact": "live", "text": "Bot: {depth_ft} ft.", "twin": "Bot: Deep."}), [])
        self.assertEqual(line({"fact": "lake_day", "text": "Bot: Friday.", "fallback": "silent"}), [])
        self.assertIn("unknown fact check", "\n".join(line({"fact": "moon", "text": "x", "fallback": "silent"})))
        self.assertIn("exactly one fallback", "\n".join(line({"fact": "live", "text": "x"})))
        self.assertIn("exactly one fallback",
                      "\n".join(line({"fact": "live", "text": "x", "twin": "y", "fallback": "silent"})))
        self.assertIn("expected 'silent' or 'report'",
                      "\n".join(line({"fact": "live", "text": "x", "fallback": "twin"})))
        only = task_errors([main("mq_briar_1", "marigold", [nap(npc="marigold")], lines={
            "offer": "Help?", "done": {"fact": "lake_day", "text": "Bot: Friday.", "fallback": "silent"}})])
        self.assertIn("expected a bubble that is always said", "\n".join(only))

    def test_each_fallback_shows_the_twin_nothing_or_bots_report(self):
        state = State.new(self.worlds["briar"], seed=5)
        state.bot_note = "Water's calm."
        twin = {"fact": "beat:crumb_drift", "text": "Bot: The crumbs drift.", "twin": "Bot: Still water."}
        silent = {"fact": "beat:crumb_drift", "text": "Bot: The crumbs drift.", "fallback": "silent"}
        report = {"fact": "beat:crumb_drift", "text": "Bot: The crumbs drift.", "fallback": "report"}
        played = {"beats": ["crumb_drift"]}
        for bubble in (twin, silent, report):
            self.assertEqual(facts.resolve(state, ["Hm.", bubble], played), ["Hm.", "Bot: The crumbs drift."])
        self.assertEqual(facts.resolve(state, ["Hm.", twin]), ["Hm.", "Bot: Still water."])
        self.assertEqual(facts.resolve(state, ["Hm.", silent]), ["Hm."])
        with patch("fishing.facts.standard_report", return_value="Bot: Water's calm."):
            self.assertEqual(facts.resolve(state, ["Hm.", report]), ["Hm.", "Bot: Water's calm."])

    def test_a_live_value_that_is_missing_falls_back(self):
        state = State.new(self.worlds["briar"], seed=5)
        bubble = {"fact": "live", "text": "Bot: {depth_ft} ft down.", "twin": "Bot: Deep enough."}
        self.assertEqual(facts.resolve(state, bubble, {"depth_ft": 12.4}), ["Bot: 12 ft down."])
        with patch("fishing.facts.values", return_value={}):
            self.assertEqual(facts.resolve(state, bubble), ["Bot: Deep enough."])

    def test_the_reed_check_reads_the_ends_of_the_line_the_event_names(self):
        from types import SimpleNamespace
        world = self.worlds["briar"]
        state = State.new(world, seed=5)
        _zone, cx, cz, _r = next(row for row in world.zones if row[0] == "reeds")
        self.assertEqual(world.zone_at(cx, cz), "reeds")
        state.x, state.z = world.dock
        near = SimpleNamespace(line_id="near", x0=state.x, z0=state.z, x1=cx, z1=cz)
        far = SimpleNamespace(line_id="far", x0=state.x, z0=state.z, x1=state.x + 30.0, z1=state.z)
        state.lines = [near, far]
        for event in ("line.set", "line.check"):
            self.assertTrue(facts.check(state, "line_end_near_reeds", {"type": event, "line_id": "near"}))
            self.assertFalse(facts.check(state, "line_end_near_reeds", {"type": event, "line_id": "far"}))
        self.assertFalse(facts.check(state, "line_end_near_reeds", {"type": "line.set", "line_id": "gone"}))

    def test_a_task_line_keeps_the_fact_decided_when_the_task_finished(self):
        rows = [main("mq_briar_1", "marigold", [nap("briar:lilies", "willow", lines={"done": [
            "Done!", {"fact": "lake_day", "text": "Friday fish, too.", "twin": "A quiet day."}]})])]
        h = TaskHarness(self, rows)
        world = self.worlds["briar"]
        h.accept("mq_briar_1")
        with patch("fishing.facts.REGISTRY", {**facts.REGISTRY, "lake_day": lambda state, ctx: True}):
            h.nap("briar:lilies")
        chat = open_conversation(npc(world, "willow"), h.state, h.content, world=world)
        self.assertEqual(chat_texts(chat, h.state, h.content)[:2], ["Done!", "Friday fish, too."])


class QuestAudit(unittest.TestCase):
    """M4: the five checks of B-MECHANICS §4, and the script rules of 05 §0."""

    @classmethod
    def setUpClass(cls):
        cls.content = load_content()

    def quests(self, **steps):
        return {"mq_briar_1": {"id": "mq_briar_1", "kind": "main", "giver_id": "marigold", "lake_id": "briar",
                               "tasks": [{"id": "mq_briar_1.t1", "npc_id": "marigold",
                                          "objective": step} for step in steps.values()]}}

    def test_the_shipped_content_passes_but_for_the_old_fog_lift(self):
        # M10 retired the two Briar dawn waits; the Crater fog lift waits on Aven's pacing call.
        self.assertEqual(questaudit.KNOWN_GAPS,
                         {"story_c4_s2.t1: fog then clear on crater has no planner guarantee"})
        self.assertEqual(sorted(questaudit.audit(self.content)), sorted(questaudit.KNOWN_GAPS))

    def test_1_places_are_in_water(self):
        good = {"type": "visit_zones", "waypoint_ids": ["briar:reed_edge_1"]}
        self.assertEqual(questaudit.water_problems(self.quests(a=good)), [])
        land = {"briar:reed_edge_1": ("waypoint", {"id": "reed_edge_1", "x": 5000.0, "z": 5000.0, "r": 10.0})}
        found = questaudit.water_problems(self.quests(a=good), place=land.get)
        self.assertEqual(found, ["mq_briar_1.t1: briar:reed_edge_1 is not in water"])
        found = questaudit.water_problems(self.quests(a={"type": "visit_zones", "area_ids": ["briar:nowhere"]}))
        self.assertEqual(found, ["mq_briar_1.t1: briar:nowhere is not a place"])

    def test_2_weather_has_a_planner_guarantee(self):
        # M10: Briar's dawn slot takes turns between mist and drizzle, and Crater stays clear to
        # 21:00, so these now have a guarantee. Its fog still has no clear hour after it.
        for step in ({"type": "wait_weather", "weather": "fog", "lake_id": "crater"},
                     {"type": "wait_weather", "weather": "mist", "zone_id": "briar:lilies"},
                     {"type": "wait_weather", "weather": "drizzle", "lake_id": "briar"},
                     {"type": "anchor_idle", "waypoint_id": "crater:survey_marker", "minutes": 20,
                      "windows": [[1200, 0]], "weather": "clear"},
                     {"type": "anchor_idle", "zone_id": "briar:lilies", "minutes": 20, "weather": ["fog", "mist"]}):
            self.assertEqual(questaudit.weather_problems(self.quests(a=step)), [], step)
        for step in ({"type": "wait_weather", "weather": "fog", "lake_id": "briar"},
                     {"type": "wait_weather", "weather": "fog", "then_weather": "clear", "lake_id": "crater"},
                     {"type": "wait_weather", "weather": "mist", "then_weather": "clear", "zone_id": "briar:lilies"},
                     {"type": "anchor_idle", "waypoint_id": "crater:survey_marker", "minutes": 20,
                      "windows": [[1320, 0]], "weather": "clear"}):
            self.assertEqual(len(questaudit.weather_problems(self.quests(a=step))), 1, step)

    def test_3_baits_are_sold_earlier_or_handed_over_first(self):
        def found(bait, lake="briar", **extra):
            quests = self.quests(a={"type": "catch_species", "any": True, "bait_id": bait})
            quests["mq_briar_1"].update(lake_id=lake, **extra)
            return questaudit.item_problems(quests, self.content.cats)
        self.assertEqual(found("worm"), [])
        self.assertEqual(found("roe", "crater"), [])
        self.assertEqual(len(found("roe")), 1)  # sold from Flathead on
        self.assertEqual(found("roe", on_accept={"items": {"roe": 6}}), [])
        self.assertEqual(found("lantern_liver"), [])  # Grandmother teaches it; liver, dough and herbs are here
        self.assertEqual(len(found("mineral_shad", "cedar")), 1)  # grub and salt are Crater's

    def test_4_pinned_cats_are_in_the_lakes_cast(self):
        quests = self.quests(a={"type": "talk_to", "npc_id": "willow"})
        self.assertEqual(questaudit.cast_problems(quests, self.content.cats), [])
        quests["mq_briar_1"]["tasks"][0]["npc_id"] = "torvald"
        quests["mq_briar_1"]["turn_in_npc"] = "pounce"  # a traveller goes anywhere
        self.assertEqual(questaudit.cast_problems(quests, self.content.cats),
                         ["mq_briar_1.t1: torvald lives on flathead, not briar"])
        quests["mq_briar_1"]["cross_lake"] = ["flathead"]
        self.assertEqual(questaudit.cast_problems(quests, self.content.cats), [])

    def test_5_a_gift_line_is_the_cats_last_favor(self):
        roster = {"marigold": ["mq_briar_1", "mq_briar_2"]}
        def gift_at(k, requires=None):
            first = main("mq_briar_1", "marigold", [nap("briar:lilies", "marigold"), nap("briar:rocks", "marigold")])
            first["tasks"][k - 1]["reward"] = {"keepsake_id": "ks_marigold"}
            second = main("mq_briar_2", "marigold", [nap("briar:cypress", "marigold")])
            if requires:
                second["requires"] = {"quest": requires}
            return task_content([first, second], rosters=roster)
        self.assertEqual(questaudit.gift_problems(gift_at(2, "mq_briar_1")),
                         ["marigold: the gift at mq_briar_1.t2 can come before mq_briar_2.t1"])
        late = main("mq_briar_2", "marigold", [nap("briar:cypress", "marigold", reward={"keepsake_id": "ks_marigold"})],
                    requires={"quest": "mq_briar_1"})
        first = main("mq_briar_1", "marigold", [nap("briar:lilies", "marigold"), nap("briar:rocks", "marigold")])
        self.assertEqual(questaudit.gift_problems(task_content([first, late], rosters=roster)), [])
        early = main("mq_briar_1", "marigold", [nap("briar:lilies", "marigold", reward={"keepsake_id": "ks_marigold"}),
                                                nap("briar:rocks", "marigold")])
        self.assertEqual(questaudit.gift_problems(task_content([early], rosters={"marigold": ["mq_briar_1"]})),
                         ["marigold: the gift at mq_briar_1.t1 can come before mq_briar_1.t2"])

    def test_the_shipped_strings_keep_the_script_rules(self):
        self.assertEqual(questaudit.script_problems(questaudit.strings(content=self.content)), [])

    def test_each_script_rule_fails_its_fixture(self):
        def found(text=None, node="mq_briar_1.offer", bubbles=1, sid=None):
            rows = [{"id": sid or f"dlg.{node}.{k}", "node": node if not sid else None, "text": text or "Hello."}
                    for k in range(1, bubbles + 1)]
            return questaudit.script_problems(rows)
        self.assertEqual(found(), [])
        self.assertEqual(found("x" * 141), ["dlg.mq_briar_1.offer.1: 141 characters, over 140"])
        self.assertEqual(found(bubbles=4), ["mq_briar_1.offer: 4 bubbles, over 3"])
        self.assertEqual(found("Hi, {name}."), ["dlg.mq_briar_1.offer.1: unknown placeholder {name}"])
        self.assertEqual(found("Hello. {Skipper}, sit."), ["dlg.mq_briar_1.offer.1: a placeholder starts a sentence"])
        self.assertEqual(found("Hello, {Skipper}."), [])
        self.assertEqual(found("{BotName}. Shiny.", sid="dlg.pro_01.3"), [])  # D8, by id
        self.assertEqual(found("{BotName}. Shiny.", sid="dlg.pro_01.2"),
                         ["dlg.pro_01.2: a placeholder starts a sentence"])
        self.assertEqual(found(bubbles=4, node="story_c1_end"), [])  # D8
        self.assertEqual(questaudit.script_problems([{"id": "obj.mq_briar_1.t1", "node": None, "text": None}]),
                         ["obj.mq_briar_1.t1: no text (every task needs its journal line)"])
        self.assertEqual(found("x" * 49, sid="ui.satchel.title"),
                         ["ui.satchel.title: 49 characters, over the UI limit of 48"])
        self.assertEqual(found("x" * 70, sid="ui.sound.reeds.desc"), [])
        self.assertEqual(found("x" * 90, sid="ui.save.older_story"), [])

    def test_the_string_export_writes_the_plans_columns(self):
        from .content import main as content_main
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "strings.tsv"
            with patch("sys.stdout"):
                self.assertEqual(content_main(["--strings", str(path)]), 0)
            lines = path.read_text(encoding="utf-8").splitlines()
        plan = (ROOT / "docs/v1/expansion/dialogue-strings.tsv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], plan[0])
        rows = {line.split("\t")[0]: line.split("\t") for line in lines[1:]}
        self.assertEqual(rows["dlg.pro_01.3"][2:], ["Grandmother Whiskers", "KEPT", "35", "BotName",
                                                    "{BotName}. What a fine, shiny name."])
        self.assertEqual(rows["dlg.pro_01.2"][2], "Bot")
        self.assertEqual(rows["ui.journal.favors"][2:5], ["(UI)", "NEW", "6"])
        # Every string the game ships today is marked KEPT; only the new UI strings, Bot's task
        # barks (C0 §1, M11, M12) and the neighbors' fill lines (M12) are NEW so far.
        self.assertEqual({row[0] for row in rows.values() if row[3] == "NEW"},
                         {sid for sid in rows if sid.startswith(("ui.", "bark.", "fill."))})
        self.assertEqual(rows["bark.slow.over"][2:4], ["Bot", "NEW"])
        self.assertEqual(rows["fill.wait"][2:5], ["Neighbor", "NEW", "31"])
