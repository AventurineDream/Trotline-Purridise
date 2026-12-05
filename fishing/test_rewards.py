"""Beta rewards: codes, tiers, the single-use ledger, the Settings page, the bonus songs and the
Golden Rubber Ducky Jet-ski (rewards.py, sessionrewards.py)."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from . import boatfamilies, helm, music, rewards, songs
from .boat import BOATS
from .game import Session
from .sessioninput import Keys
from .sessionrewards import CODE_GRID, type_code
from .sim import State
from .ui import SETTINGS_REWARDS_ROW, UI
from .world import World

SALT = "test-salt"
ROOT = Path(__file__).resolve().parents[1]


def manifest(**codes) -> rewards.Manifest:
    """A manifest accepting each code (canonical) at the tier it is given."""
    return rewards.Manifest(SALT, {rewards.digest(code, SALT): tier for code, tier in codes.items()})


def tap(session, *names, device="keyboard"):
    """One frame with `names` pressed, from the keyboard or from the gamepad (no physical keys)."""
    keys = Keys(pressed=names)
    keys.device = device
    if device == "gamepad":
        keys.gamepad_pressed, keys.gamepad_held = set(names), set(names)
        keys.physical_keyboard_pressed, keys.physical_keyboard_held = set(), set()
    session.tick(keys, 0.05)


class Codes(unittest.TestCase):
    def test_new_codes_parse_and_show_in_groups_of_four(self):
        for _ in range(50):
            code = rewards.new_code()
            self.assertEqual(len(code), rewards.CODE_LENGTH)
            self.assertTrue(set(code) <= set(rewards.ALPHABET))
            shown = rewards.format_code(code)
            self.assertRegex(shown, r"^[0-9A-Z]{4}(-[0-9A-Z]{4}){3}$")
            self.assertEqual(rewards.parse(shown), (code, ""))

    def test_typing_is_forgiving_of_case_spacing_and_lookalike_letters(self):
        code = "0123456789ABCDE"
        code += rewards._check_char(code)
        typed = rewards.format_code(code).lower().replace("0", "o").replace("1", "l")
        self.assertEqual(rewards.parse(" " + typed.replace("-", " - ") + " ")[0], code)

    def test_a_single_typo_is_caught_by_the_check_character(self):
        code = rewards.new_code()
        caught = 0
        for index in range(rewards.CODE_LENGTH - 1):
            for char in rewards.ALPHABET:
                if char != code[index]:
                    wrong = code[:index] + char + code[index + 1:]
                    caught += rewards.parse(wrong)[0] is None
        total = (rewards.CODE_LENGTH - 1) * (len(rewards.ALPHABET) - 1)
        self.assertGreater(caught / total, 0.9)
        self.assertIn("typo", rewards.parse(code[:-1] + ("0" if code[-1] != "0" else "1"))[1])

    def test_malformed_codes_explain_the_shape(self):
        for text in ("ABC", "ABCD-EFGH-JKMN-PQRS-TVWX", "ABCD-EFGH-JKMN-PQR!"):
            code, problem = rewards.parse(text)
            self.assertIsNone(code)
            self.assertIn("16 letters and numbers", problem)
        self.assertEqual(rewards.parse("  "), (None, "Type a code first."))
        self.assertEqual(rewards.parse(None), (None, "Type a code first."))


class Tiers(unittest.TestCase):
    def test_tiers_are_cumulative_and_name_the_three_rewards(self):
        self.assertEqual(rewards.TIERS[1].rewards, ("beta_outfits",))
        self.assertEqual(rewards.TIERS[2].rewards, ("beta_outfits", "beta_songs"))
        self.assertEqual(rewards.TIERS[3].rewards, ("beta_outfits", "beta_songs", "golden_ducky"))
        self.assertFalse(rewards.REWARDS["beta_outfits"].available)  # not in this build yet
        self.assertEqual(rewards.REWARDS["golden_ducky"].boat, "golden_ducky")
        self.assertEqual(rewards.REWARD_BOATS, {"golden_ducky"})

    def test_status_rows_follow_what_is_unlocked(self):
        locked = rewards.status_rows(frozenset())
        self.assertEqual([row[1] for row in locked],
                         ["Tier 1: Tester", "Tier 2: Contributor", "Tier 3: Champion"])
        mine = rewards.status_rows(frozenset(rewards.TIERS[2].rewards))
        self.assertEqual([row[1] for row in mine], ["Coming soon", "Unlocked", "Tier 3: Champion"])

    def test_the_shipped_manifest_holds_only_digests(self):
        raw = json.loads(rewards.MANIFEST_PATH.read_text())
        self.assertTrue(raw["salt"])
        loaded = rewards.load_manifest()
        self.assertEqual(loaded.salt, raw["salt"])
        for key, tier in raw["codes"].items():
            self.assertRegex(key, r"^[0-9a-f]{64}$")
            self.assertIn(tier, rewards.TIERS)

    def test_a_broken_manifest_accepts_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "codes.json"
            path.write_text("{not json")
            self.assertEqual(rewards.load_manifest(path).codes, {})
            path.write_text(json.dumps({"salt": "", "codes": {"a" * 64: 3}}))
            self.assertEqual(rewards.load_manifest(path).codes, {})
            path.write_text(json.dumps({"salt": "s", "codes": {"a" * 64: 9, "short": 1, "b" * 64: 2}}))
            self.assertEqual(rewards.load_manifest(path).codes, {"b" * 64: 2})


class LedgerChecks(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / "rewards.json"
        self.codes = {tier: rewards.new_code() for tier in (1, 2, 3)}
        self.extra = rewards.new_code()
        self.manifest = manifest(**{self.codes[t]: t for t in self.codes}, **{self.extra: 3})

    def tearDown(self):
        self.folder.cleanup()

    def test_a_good_code_unlocks_its_tier_and_is_written(self):
        ledger = rewards.Ledger.load(self.path)
        result = ledger.redeem(rewards.format_code(self.codes[2]), self.manifest)
        self.assertTrue(result.ok, result.message)
        self.assertEqual(result.unlocked, ("beta_outfits", "beta_songs"))
        self.assertIn("Contributor", result.message)
        self.assertTrue(ledger.has("beta_songs"))
        self.assertFalse(ledger.has("golden_ducky"))
        stored = json.loads(self.path.read_text())
        self.assertEqual(stored["redeemed"][0]["tier"], 2)
        self.assertNotIn(self.codes[2], self.path.read_text())  # only the digest is kept
        self.assertEqual(rewards.Ledger.load(self.path).entitlements, ledger.entitlements)

    def test_each_code_works_once_on_a_computer(self):
        ledger = rewards.Ledger.load(self.path)
        self.assertTrue(ledger.redeem(self.codes[3], self.manifest).ok)
        again = rewards.Ledger.load(self.path).redeem(self.codes[3], self.manifest)
        self.assertFalse(again.ok)
        self.assertIn("already been used", again.message)

    def test_a_code_that_adds_nothing_is_refused_and_left_unused(self):
        ledger = rewards.Ledger.load(self.path)
        self.assertTrue(ledger.redeem(self.codes[3], self.manifest).ok)
        before = self.path.read_bytes()
        for code in (self.codes[1], self.extra):
            result = ledger.redeem(code, self.manifest)
            self.assertFalse(result.ok)
            self.assertIn("pass it on", result.message)
        self.assertEqual(self.path.read_bytes(), before)
        # A lower code first, then a higher one: the higher still adds its own rewards.
        other = rewards.Ledger.load(Path(self.folder.name) / "other.json")
        self.assertTrue(other.redeem(self.codes[1], self.manifest).ok)
        self.assertEqual(other.redeem(self.codes[3], self.manifest).unlocked, ("beta_songs", "golden_ducky"))
        self.assertEqual(other.tier, 3)

    def test_refusals_write_nothing(self):
        ledger = rewards.Ledger.load(self.path)
        unknown = rewards.new_code()
        for text in ("", "ABCD", unknown):
            self.assertFalse(ledger.redeem(text, self.manifest).ok)
        self.assertIn("not one this game knows", ledger.redeem(unknown, self.manifest).message)
        self.assertFalse(ledger.redeem(self.codes[3], rewards.Manifest("", {})).ok)
        self.assertFalse(self.path.exists())
        self.assertEqual(ledger.entitlements, frozenset())

    def test_a_damaged_ledger_unlocks_nothing_and_is_kept_aside(self):
        self.path.write_text("{ broken")
        ledger = rewards.Ledger.load(self.path)
        self.assertTrue(ledger.damaged)
        self.assertEqual(ledger.entitlements, frozenset())
        self.assertTrue(ledger.redeem(self.codes[2], self.manifest).ok)
        kept = list(Path(self.folder.name).glob("rewards.damaged.*.json"))
        self.assertEqual(len(kept), 1)
        self.assertEqual(kept[0].read_text(), "{ broken")
        self.assertTrue(rewards.Ledger.load(self.path).has("beta_songs"))

    def test_bad_records_are_ignored(self):
        self.path.write_text(json.dumps({"schema_version": 1, "redeemed": [
            {"digest": "x", "tier": 9}, {"digest": 4, "tier": 3}, "junk", {"digest": "y", "tier": 1}]}))
        ledger = rewards.Ledger.load(self.path)
        self.assertFalse(ledger.damaged)
        self.assertEqual(ledger.entitlements, frozenset({"beta_outfits"}))

    def test_a_preview_unlocks_in_memory_only(self):
        ledger = rewards.Ledger.load(self.path)
        self.assertEqual(ledger.grant_preview(rewards.REWARD_ORDER), rewards.REWARD_ORDER)
        self.assertTrue(ledger.has("golden_ducky"))
        self.assertFalse(self.path.exists())
        self.assertEqual(ledger.grant_preview(rewards.REWARD_ORDER), ())
        # A previewed reward never makes a real code look spent.
        self.assertTrue(ledger.redeem(self.codes[3], self.manifest).ok)
        self.assertEqual(rewards.Ledger.load(self.path).earned, frozenset(rewards.TIERS[3].rewards))


class SettingsPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.world = World("briar")

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.save = Path(self.folder.name) / "save.json"
        self.codes = {tier: rewards.new_code() for tier in (1, 2, 3)}
        self.session = self.make_session()

    def tearDown(self):
        self.folder.cleanup()

    def make_session(self, seed=5, *, dev=False):
        session = Session(self.world, self.save, State.new(self.world, seed=seed), False, dev=dev)
        session.reward_manifest = manifest(**{self.codes[t]: t for t in self.codes})
        return session

    def open_page(self, session=None):
        session = session or self.session
        session.ui.mode = "settings"
        session.ui.settings_i = SETTINGS_REWARDS_ROW
        tap(session, "return")
        self.assertEqual(session.ui.settings_page, "rewards")

    def type_code(self, code, session=None):
        for char in rewards.format_code(code).lower():
            tap(session or self.session, "minus" if char == "-" else char)

    def test_the_settings_row_opens_the_page_and_esc_returns(self):
        rows = UI.__new__(UI)._settings_rows(self.session.state)
        self.assertEqual(rows[SETTINGS_REWARDS_ROW], ("Beta rewards", "Redeem a code  >"))
        self.open_page()
        self.assertEqual(len(self.session.ui.reward_rows), 3)
        tap(self.session, "esc")
        self.assertEqual((self.session.ui.mode, self.session.ui.settings_page), ("settings", "main"))

    def test_keyboard_typing_owns_letters_that_are_also_shortcuts(self):
        self.open_page()
        muted = self.session.state.muted
        for key in ("m", "w", "a", "s", "d", "h", "o", "1"):
            tap(self.session, key)
        self.assertEqual(self.session.ui.reward_code, "MWASDH01")  # O reads as zero
        self.assertEqual(self.session.state.muted, muted)
        self.assertEqual((self.session.ui.mode, self.session.ui.settings_page), ("settings", "rewards"))
        tap(self.session, "backspace")
        self.assertEqual(self.session.ui.reward_code, "MWASDH0")

    def test_a_champion_code_unlocks_everything_and_the_jet_ski_joins_the_fleet(self):
        self.open_page()
        self.type_code(self.codes[3])
        self.assertEqual(self.session.ui.reward_code, self.codes[3])
        tap(self.session, "return")
        ui = self.session.ui
        self.assertTrue(ui.reward_ok, ui.reward_note)
        self.assertEqual(ui.reward_code, "")
        self.assertEqual([row[1] for row in ui.reward_rows], ["Coming soon", "Unlocked", "Unlocked"])
        self.assertIn("golden_ducky", self.session.state.owned_boats)
        self.assertEqual(self.session.state.fuel_tanks["golden_ducky"], BOATS["golden_ducky"].tank)
        self.assertTrue(self.session.has_reward("beta_songs"))
        self.assertTrue(rewards.ledger_path(self.save).exists())
        self.assertIn("golden_ducky", State.load(self.save, self.world).owned_boats)  # saved at once
        # The same code again is refused.
        self.type_code(self.codes[3])
        tap(self.session, "return")
        self.assertFalse(ui.reward_ok)
        self.assertIn("already been used", ui.reward_note)

    def test_rewards_reach_every_save_on_the_computer(self):
        self.open_page()
        self.type_code(self.codes[3])
        tap(self.session, "return")
        other = self.make_session(seed=9)  # a different save, opened after the code was used
        self.assertNotIn("golden_ducky", other.state.owned_boats)
        other.tick(Keys(), 0.05)
        self.assertIn("golden_ducky", other.state.owned_boats)
        self.assertEqual(other.rewards.tier, 3)
        other.state = State.new(self.world, seed=10)  # a new morning or a loaded slot
        other.tick(Keys(), 0.05)
        self.assertIn("golden_ducky", other.state.owned_boats)

    def test_a_contributor_code_unlocks_the_songs_but_not_the_jet_ski(self):
        self.open_page()
        self.type_code(self.codes[2])
        tap(self.session, "return")
        self.assertTrue(self.session.has_reward("beta_songs"))
        self.assertFalse(self.session.has_reward("golden_ducky"))
        self.assertNotIn("golden_ducky", self.session.state.owned_boats)

    def test_the_gamepad_picks_characters_from_the_grid_and_redeems(self):
        self.open_page()
        self.session.ui.input_device = "gamepad"
        where = {key: (row, col) for row, keys in enumerate(CODE_GRID) for col, key in enumerate(keys)}
        for char in self.codes[2]:
            self.session.ui.reward_key = where[char]
            tap(self.session, "return", "e", device="gamepad")
        self.assertEqual(self.session.ui.reward_code, self.codes[2])
        # The d-pad moves the focus to Redeem; A presses it.
        self.session.ui.reward_key = (len(CODE_GRID) - 1, 0)
        for _ in range(4):
            tap(self.session, "right", device="gamepad")
        self.assertEqual(CODE_GRID[self.session.ui.reward_key[0]][self.session.ui.reward_key[1]], "redeem")
        tap(self.session, "return", "e", device="gamepad")
        self.assertTrue(self.session.ui.reward_ok, self.session.ui.reward_note)
        tap(self.session, "esc", device="gamepad")
        self.assertEqual(self.session.ui.settings_page, "main")

    def test_grid_keys_delete_and_clear(self):
        self.session.ui.reward_code = "ABC"
        self.session._press_code_key(3, 2)  # Del
        self.assertEqual(self.session.ui.reward_code, "AB")
        self.session._press_code_key(3, 3)  # Clear
        self.assertEqual(self.session.ui.reward_code, "")
        self.assertEqual(type_code("", ["a", "space", "minus", "0", "backspace", "z"]), "AZ")

    def test_dev_mode_never_redeems_but_can_preview(self):
        session = self.make_session(dev=True)
        self.open_page(session)
        self.type_code(self.codes[3], session)
        tap(session, "return")
        self.assertFalse(session.ui.reward_ok)
        self.assertIn("Dev mode", session.ui.reward_note)
        self.assertFalse(rewards.ledger_path(self.save).exists())
        session.ui.mode = "play"
        session.dev_mode.execute(9)  # Preview beta rewards
        self.assertIn("Beta rewards unlocked", session.dev_mode.message)
        self.assertIn("golden_ducky", session.state.owned_boats)
        self.assertTrue(session.has_reward("beta_songs"))
        self.assertFalse(rewards.ledger_path(self.save).exists())


class BonusSongs(unittest.TestCase):
    def test_four_bonus_pieces_join_no_lake_by_default(self):
        self.assertEqual(len(songs.BONUS), 4)
        self.assertEqual([song.id for song in songs.BONUS], [f"bonus-{n}" for n in range(1, 5)])
        self.assertEqual(len({song.sound for song in songs.BONUS}), 4)
        for lake in ("briar", "cedar", "flathead", "crater", "nebula"):
            with self.subTest(lake=lake):
                self.assertFalse(any(song.bonus for song in songs.playlist(lake)))
                self.assertEqual(songs.playlist(lake, bonus=True)[-4:], songs.BONUS)

    def test_bonus_pieces_play_within_one_pass_once_unlocked(self):
        rotation = music.Rotation("briar")
        first = rotation.next()
        self.assertFalse(first.bonus)
        rotation.set_bonus(True)
        heard = [rotation.next() for _ in range(len(rotation.pieces) - 1)]
        self.assertTrue(set(songs.BONUS) <= set(heard))
        bag = [rotation.next() for _ in range(len(rotation.pieces))]
        self.assertEqual(set(bag), set(rotation.pieces))

    def test_the_layer_turns_bonus_pieces_on_and_off_for_every_lake(self):
        class Store:
            def __init__(self):
                self.kept = set()

            def keep_songs(self, keys):
                self.kept = set(keys)

            def request(self, key):
                pass

            def get(self, key, wait):
                return None

        layer = music.Layer(Store(), 22050)
        layer.advance(512, "briar", False)
        layer.set_bonus(True)
        self.assertTrue(set(songs.BONUS) <= set(layer._lists["briar"].rotation.pieces))
        layer.advance(512, "cedar", False)  # a lake first heard after unlocking has them too
        self.assertTrue(set(songs.BONUS) <= set(layer._lists["cedar"].rotation.pieces))
        layer._lists["briar"].queued = songs.BONUS[0]
        layer.set_bonus(False)
        for lake in ("briar", "cedar"):
            playlist = layer._lists[lake]
            self.assertFalse(any(song.bonus for song in playlist.rotation.pieces))
            self.assertFalse(playlist.queued.bonus)


class GoldenDucky(unittest.TestCase):
    def test_the_jet_ski_is_a_fast_shallow_glowing_runabout_with_a_standing_helm(self):
        model = BOATS["golden_ducky"]
        self.assertTrue(model.reward)
        self.assertEqual((model.family, model.power, model.lines), ("runabout", "inboard", 3))
        self.assertEqual(set(model.traits), {"shallow", "glow"})
        self.assertGreater(model.top_speed, max(m.top_speed for m in BOATS.values() if not m.reward))
        self.assertEqual(boatfamilies.station(model).pose, "helm")

    def test_the_duck_rides_the_bow_and_its_handlebars_hold_both_paws(self):
        world = World("briar")
        state = State.new(world, seed=7)
        state.boat_id = "golden_ducky"
        faces = boatfamilies.family_faces(state)
        points = np.concatenate([face.pts for face in faces])
        lift, head_z, radii = boatfamilies.DUCK_HEAD
        deck = -state.boat.eye_height + boatfamilies.SPECS["golden_ducky"].deck
        head = points[(np.abs(points[:, 2] - head_z) < radii[2]) & (points[:, 1] > deck + lift)]
        self.assertGreater(len(head), 20)  # the head stands over the foredeck
        beak = [face for face in faces if np.allclose(face.color, boatfamilies.BEAK, atol=1e-3)]
        self.assertTrue(beak)
        self.assertGreater(min(float(face.pts[:, 2].min()) for face in beak), head_z)
        st = boatfamilies.station(state.boat)
        hub, axis, radius = helm.wheel(st)
        for steer in (-1.0, 0.0, 1.0):
            state.steer = steer
            grips = np.concatenate([face.pts for face in boatfamilies.family_faces(state)])
            turn = boatfamilies.HANDLEBAR_TURN * steer
            for paw in helm.paws(st):
                offset = paw - hub
                c, s = np.cos(turn), np.sin(turn)
                turned = hub + offset * c + np.cross(axis, offset) * s + axis * float(axis @ offset) * (1 - c)
                self.assertLess(float(np.min(np.linalg.norm(grips - turned, axis=1))), 0.03)
        perch = boatfamilies.perch(state.boat)
        self.assertGreater(perch[2], head_z + radii[2])  # Bot sits ahead of the beak


class CodeScript(unittest.TestCase):
    def run_script(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "make_reward_codes.py"), *args],
                              capture_output=True, text=True, cwd=ROOT)

    def test_making_codes_adds_digests_and_writes_codes_outside_the_repository(self):
        with tempfile.TemporaryDirectory() as folder:
            book = Path(folder) / "codes.json"
            book.write_text(json.dumps({"schema_version": 1, "salt": "s1", "codes": {}}))
            out = Path(folder) / "made.csv"
            done = self.run_script("--tier", "3", "--count", "5", "--out", str(out), "--manifest", str(book))
            self.assertEqual(done.returncode, 0, done.stderr)
            rows = out.read_text().splitlines()[1:]
            self.assertEqual(len(rows), 5)
            loaded = rewards.load_manifest(book)
            self.assertEqual(sorted(loaded.codes.values()), [3] * 5)
            code = rows[0].split(",")[0]
            self.assertNotIn(rewards.parse(code)[0], book.read_text())
            self.assertEqual(loaded.tier_of(rewards.parse(code)[0]), 3)
            checked = self.run_script("--check", code, "--manifest", str(book))
            self.assertEqual(checked.returncode, 0, checked.stdout)
            self.assertIn("Champion", checked.stdout)
            inside = self.run_script("--tier", "1", "--out", str(ROOT / "codes.csv"), "--manifest", str(book))
            self.assertNotEqual(inside.returncode, 0)
            self.assertFalse((ROOT / "codes.csv").exists())


if __name__ == "__main__":
    unittest.main()
