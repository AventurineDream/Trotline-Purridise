"""V1-38 audio contracts and measured proof that the lake's voice is calm, clean and unclipped.

Audio-quality checks render through `Audio.render_offline` on device-less mixers;
scheduler, mixer, cue-dispatch, and worker tests also exercise their components
directly, so tests need no sound card.

Also a listening-set tool for humans:
    python -m fishing.test_audio --dump /tmp/trotline-pass2/audio [--tier ultra]
writes 20 s WAVs, a spectrogram PNG per WAV, and prints the loudness table, startup
synthesis time, per-block mix cost and memory per tier.

Thresholds (dBFS is relative to int16 full scale, RMS over both channels):
- peaks <= -1 dBFS everywhere; |DC| < 0.002 of full scale;
- nature RMS in NATURE_BAND, rain scenes in AMBIENCE_BAND (#168 trims nature by 12 dB); propulsion scenes no louder than -20 dBFS RMS;
- cues alone peak between -16 and -6 dBFS and ramp in over >= 4 ms;
- no click: no adjacent-sample step above JUMP_LIMIT (scaled to 44.1 kHz, since the same
  sound steps twice as far per sample at 22.05 kHz), and block boundaries and loop
  seams never step further than the signal does elsewhere;
- beds' L/R correlation < 0.9.
"""

from __future__ import annotations

import dataclasses
import math
import os
import sys
import tempfile
import threading
import time
import unittest
import wave
from concurrent.futures import wait as wait_futures
from contextlib import ExitStack, contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import numpy as np

from . import audiosynth as synth
from . import cuesynth as cues
from . import calendar, detail, encounter, runloop, songs, soundscape, verify
from .audio import (
    BED_CAP_BYTES,
    DUCK_GAIN,
    NATURE_TRIM,
    SCENE_FADE,
    Audio,
    _BedStore,
    _copy_worker_output,
    _store_for,
    _unlink,
    shutdown_stores,
)
from .botchimes import CHIMES
from .content import load_content
from .game import Session
from .sessioninput import Keys
from .legendary import LEGENDARY_DATA
from .music import resident_bytes
from .sim import Catch, Hook, SetLine, State
from .test_skipper_creator import finish_creator
from .world import World

AMBIENCE_BAND = (-35.0, -24.0)  # rain scenes: their authored level, unchanged by #168
NATURE_TRIM_DB = -12.0  # nature sits at about a quarter of its authored level (#168)
NATURE_BAND = (AMBIENCE_BAND[0] + NATURE_TRIM_DB, AMBIENCE_BAND[1] + NATURE_TRIM_DB)
PROPULSION_BAND = (-35.0 + NATURE_TRIM_DB, -20.0)  # the old floor leaned on the nature beds
JUMP_LIMIT = 0.25          # full-scale units per 44.1 kHz sample; a click is a step this big
CUE_KINDS = soundscape.KINDS  # every one-shot the game plays (cuesynth.RECIPES)

SCENES = {
    **{f"{lake}-{when}": dict(lake_id=lake, hour=hour)
       for lake in synth.LAKES for when, hour in (("dawn", 6.3), ("noon", 12.0), ("night", 23.0))},
    "crater-dusk": dict(lake_id="crater", hour=18.8),
    "rain-light": dict(lake_id="briar", hour=12.0, rain=0.3),
    "rain": dict(lake_id="briar", hour=12.0, rain=1.0),
    "cedar-noon-windy": dict(lake_id="cedar", hour=12.0, rain=0.4, sailing=True),
}
PROPULSION = {
    "outboard-idle": dict(lake_id="briar", hour=12.0, motorized=True),
    "outboard-half": dict(lake_id="briar", hour=12.0, motorized=True, throttle=0.5, speed=1.5),
    "outboard-full": dict(lake_id="briar", hour=12.0, motorized=True, throttle=1.0, speed=3.0),
    "electric": dict(lake_id="briar", hour=12.0, motorized=True, electric=True, throttle=0.6, speed=1.2),
    "rowing": dict(lake_id="briar", hour=7.0, rowing=True, throttle=0.6, speed=1.0),
    "sailing": dict(lake_id="cedar", hour=12.0, sailing=True, speed=2.0),
}


def dbfs(x: np.ndarray) -> float:
    return 20.0 * math.log10(float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) + 1e-12)


def peak_db(x: np.ndarray) -> float:
    return 20.0 * math.log10(float(np.max(np.abs(x))) + 1e-12)


def unit(pcm: np.ndarray) -> np.ndarray:
    return pcm.astype(np.float64) / 32767.0


def band_energy(x: np.ndarray, rate: int, lo: float, hi: float) -> float:
    mono = x.mean(axis=1)
    spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))) ** 2
    f = np.fft.rfftfreq(len(mono), 1.0 / rate)
    return float(spec[(f >= lo) & (f <= hi)].sum())




def _schedule(lake, hour, *, finale=False, seconds=600):
    audio = Audio(open_device=False)
    audio.reset_schedule(lake, hour, finale=finale)
    heard = set()
    for _ in range(seconds):
        audio.time += 1.0
        audio._schedule()
        heard.update(audio.take_played())
        audio.shots.clear()
    return heard


class Captions(unittest.TestCase):
    def test_gameplay_environment_and_chime_cues_are_captioned(self):
        """Keep the current gameplay cue vocabulary and authored schedules captioned."""
        cues = {
            "lake_day", "legendary", "sell", "splash", "whale_song",
        }
        for lake in soundscape.LAKES:
            cues.update(soundscape.AMBIENCE[lake])
        cues.update(CHIMES)
        for kind in cues:
            self.assertIn(kind, soundscape.KINDS + CHIMES, kind)
            self.assertTrue(soundscape.caption(kind), kind)
            self.assertIn(soundscape.bus(kind), ("music", "ambience", "sfx"), kind)
        self.assertTrue(all(soundscape.bus(k) == "music" for k in soundscape.MUSIC_CAPTIONS))
        self.assertTrue(all(soundscape.bus(k) == "ambience" for k in soundscape.AMBIENCE_CAPTIONS))
        self.assertEqual(soundscape.bus("horn"), "sfx")
        self.assertEqual(soundscape.bus(soundscape.MUSIC_CUE), "music")
        self.assertEqual(soundscape.caption(soundscape.MUSIC_CUE), "")  # the piece announces itself


    def test_a_shells_chime_reads_as_its_shell(self):
        state = State.new(World("briar"), seed=1)
        self.assertEqual(soundscape.caption("bot", state), soundscape.caption("bot", state))
        self.assertTrue(soundscape.caption("bot_tin", state))


class Sounds(unittest.TestCase):
    def test_every_sound_synthesizes_once_and_is_heard(self):
        for kind in soundscape.KINDS:
            samples = soundscape.tone(kind)
            self.assertEqual(samples.dtype, np.int16, kind)
            self.assertGreater(int(np.max(np.abs(samples))), 200, kind)
            self.assertLessEqual(len(samples) / soundscape.SR, 13.0, kind)
            self.assertIs(soundscape.tone(kind), samples)
            self.assertFalse(samples.flags.writeable)

    def test_every_cue_has_faded_out_by_its_last_sample(self):
        """No cue ends on a cut: its last 5 ms are under 5% of its peak, in both ears (a
        panned voice's delayed ear once ran past the envelope and clicked)."""
        from . import cuesynth
        rate = 22050
        for kind in cuesynth.CUE_PEAK_DB:
            for variant in range(cuesynth.CUE_VARIANTS.get(kind, 1)):
                dry = np.atleast_2d(np.asarray(cuesynth.cue_dry(kind, rate, variant).dry, float))
                peak = float(np.abs(dry).max())
                tail = float(np.abs(dry[:, -int(0.005 * rate):]).max())
                self.assertLess(tail, 0.05 * peak, f"{kind}:{variant}")


class Ambience(unittest.TestCase):
    def test_each_lake_calls_with_its_own_voice(self):
        self.assertEqual(_schedule("briar", 6.5) | _schedule("briar", 12.0) | _schedule("briar", 23.0),
                         {"loon", "gull", "frog"})
        flathead = _schedule("flathead", 6.5) | _schedule("flathead", 12.0) | _schedule("flathead", 23.0)
        self.assertEqual(flathead, {"loon", "larch_wind", "ice_tick"})
        self.assertNotIn("ice_tick", _schedule("flathead", 14.0))  # only on cold hours
        crater = _schedule("crater", 12.0) | _schedule("crater", 23.0)
        self.assertEqual(crater, {"spring", "raven"})
        self.assertNotIn("raven", _schedule("crater", 23.0))  # ravens by day
        self.assertEqual(_schedule("nebula", 23.0), {"twinkle", "choir"})
        self.assertIn("whale_song", _schedule("nebula", 23.0, finale=True))
        self.assertNotIn("whale_song", _schedule("nebula", 12.0, finale=True))

    def test_the_caldera_is_hushed(self):
        loud, hushed = Audio(open_device=False), Audio(open_device=False)
        loud._lake_id, hushed._lake_id = "briar", "crater"
        loud._motorized = hushed._motorized = False  # the beds alone: no outboard
        a = np.abs(loud._mix(4096, 0.0, 0.0).astype(np.float32)).mean()
        b = np.abs(hushed._mix(4096, 0.0, 0.0).astype(np.float32)).mean()
        self.assertLess(b, a * 0.8)

    def test_the_coverage_report_is_complete_and_inside_the_budget(self):
        report = soundscape.coverage_report()
        self.assertTrue(report["complete"])
        self.assertTrue(report["within_budget"])
        self.assertLess(report["bytes"], soundscape.AUDIO_BUDGET_BYTES)
        self.assertEqual(set(report["lakes"]), set(soundscape.LAKES))


class Mixer(unittest.TestCase):
    def test_m_mutes_everything_and_nothing_waits_to_play(self):
        audio = Audio(open_device=False)
        for kind in ("bite", "loon"):
            audio.shots.append((soundscape.tone(kind), 0, soundscape.bus(kind)))
        audio._played.append("loon")
        audio.update(0.05, 0.0, 0.0, True)
        self.assertEqual(audio.shots, [])
        self.assertEqual(audio.take_played(), [])

    def test_muted_bite_does_not_leave_ambience_ducked(self):
        audio = Audio(device=False, tier="low")
        audio._primed = True
        audio._motorized = False
        audio.blip("bite")
        with patch.object(audio, "_targets", return_value={}):
            audio._mix(audio.block, 0.0, 0.0, wait=False)
            audio.update(0.0, 0.0, 0.0, True)
            frames = np.arange(audio.block * 4)
            ambience = (np.sin(2 * np.pi * 440 * frames / audio.rate) * 32767).astype(np.int16)
            audio.shots.append((ambience, 0, "ambience"))
            audio._sink = []
            audio.update(0.0, 0.0, 0.0, False)
        heard = np.concatenate(audio._sink)
        self.assertGreater(float(np.sqrt(np.mean(heard.astype(np.float64) ** 2))), 2000.0)

    def test_music_cues_start_a_piece_and_queue_no_one_shot(self):
        audio = Audio(open_device=False)
        audio.ok = True
        audio.blip(soundscape.MUSIC_CUE)
        self.assertEqual(audio.shots, [])  # the music layer plays pieces; no one-shot is queued
        audio.blip("bite")
        self.assertEqual([bus for _s, _c, bus in audio.shots], ["sfx"])

    def test_music_plays_on_its_own_bus_and_follows_its_volume(self):
        quiet = {"ambience": 0.0, "sfx": 0.0}
        cue = [(1.0, soundscape.MUSIC_CUE)]  # the opening rest ends once the playlist exists
        audio = Audio(device=False, tier="low")
        heard = unit(audio.render_offline(6.0, lake_id="cedar", hour=12.0, volumes=quiet, cues=cue))
        self.assertGreater(dbfs(heard), -40.0)
        muted = audio.render_offline(6.0, lake_id="cedar", hour=12.0,
                                     volumes={**quiet, "music": 0.0}, cues=cue)
        self.assertEqual(int(np.max(np.abs(muted))), 0)

    def test_an_offline_render_cue_at_time_zero_starts_the_piece_at_zero(self):
        """render_offline fires cues before its first mixed block; a cue at t=0 must still
        start the piece at zero instead of after the 60-120 s opening rest (#202 review)."""
        quiet = {"ambience": 0.0, "sfx": 0.0}
        audio = Audio(device=False, tier="low")
        heard = unit(audio.render_offline(4.0, lake_id="cedar", hour=12.0, volumes=quiet,
                                          cues=[(0.0, soundscape.MUSIC_CUE)]))
        self.assertGreater(dbfs(heard[:audio.rate]), -40.0)

    def test_a_bite_ducks_the_music_as_it_ducks_the_ambience(self):
        """#168: a priority cue turns the music down by DUCK_GAIN, as it does the ambience, so
        the bite stays clear over a piece. The bite is muted here, so only its duck is heard."""
        quiet = {"ambience": 0.0, "sfx": 0.0}
        start = [(1.0, soundscape.MUSIC_CUE)]
        rate = Audio(device=False, tier="low").rate
        without = Audio(device=False, tier="low").render_offline(
            8.0, lake_id="cedar", hour=12.0, volumes=quiet, cues=start)
        biting = Audio(device=False, tier="low").render_offline(
            8.0, lake_id="cedar", hour=12.0, volumes=quiet, cues=[*start, (3.0, "bite")])
        window = slice(int(3.25 * rate), int(3.45 * rate))
        ratio = (np.sqrt(np.mean(biting[window].astype(np.float64) ** 2))
                 / np.sqrt(np.mean(without[window].astype(np.float64) ** 2)))
        self.assertAlmostEqual(20.0 * math.log10(ratio), 20.0 * math.log10(DUCK_GAIN), delta=0.5)


class Cues(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "save.json"
        self.content = load_content()
        self.world = World("briar")

    def session(self, state):
        with patch("fishing.game.load_content", return_value=self.content):
            session = Session(self.world, self.path, state, True)
        session.ui.mode = "play"
        return session

    def state(self, minutes):
        state = State.new(self.world, seed=38)
        state.x, state.z = self.world.slip.world(60.0, 0.0)
        state.anchored, state.speed = True, 0.0
        state.game_minutes = minutes
        return state

    def assert_captioned(self, session, kinds):
        """Require runtime-dispatched cues to be known, captioned, and assigned a bus. The music
        trigger has no caption of its own: the piece it starts announces itself (#168)."""
        for kind in kinds:
            if kind == soundscape.MUSIC_CUE:
                self.assertEqual(soundscape.bus(kind), "music", kind)
                continue
            self.assertIn(kind, soundscape.KINDS + CHIMES + tuple(soundscape.MUSIC_CAPTIONS), kind)
            self.assertTrue(soundscape.caption(kind, session.state), kind)
            self.assertIn(soundscape.bus(kind), ("music", "ambience", "sfx"), kind)

    def heard(self, session, ticks=1, dt=0.05):
        out = []
        for _ in range(ticks):
            session.tick(Keys(), dt)
            seen = [k for k in (session.sound, *session.cues) if k]
            self.assert_captioned(session, seen)
            out.extend(seen)
        return out

    def test_the_lakes_next_piece_is_cued_at_dawn_and_dusk_once(self):
        session = self.session(self.state(1440 - 1))
        self.heard(session)
        session.state.game_minutes = 1440 + 1
        self.assertEqual(self.heard(session).count(soundscape.MUSIC_CUE), 1)
        self.assertNotIn(soundscape.MUSIC_CUE, self.heard(session, 5))
        session.state.game_minutes = 1440 + 13 * 60 + 1
        self.assertIn(soundscape.MUSIC_CUE, self.heard(session))

    def test_a_lake_day_rings_its_bell_once(self):
        row = next(day for day in calendar.LAKE_DAYS if day.lake == "briar")
        day = next(d for d in range(1, 8) if calendar.weekday(d * 1440) == row.weekday)
        session = self.session(self.state(day * 1440 + 120))
        heard = self.heard(session, 3)
        self.assertEqual(heard.count("lake_day"), 1)
        self.assertEqual(session.ui.caption, soundscape.CAPTIONS["lake_day"])

    def test_the_cookout_rings_once(self):
        event = calendar.CALENDAR_DATA["cookout"]
        day = next(d for d in range(1, 8) if calendar.weekday(d * 1440) == event["weekday"])
        minutes = day * 1440 + int((event["start_hour"] - 6 + 0.5) * 60)
        self.assertTrue(calendar.cookout_active(minutes))
        session = self.session(self.state(minutes))
        self.assertEqual(self.heard(session, 3).count("cookout"), 1)

    def test_the_hail_sounds_the_horn(self):
        session = self.session(self.state(1440 + 300))
        cat = SimpleNamespace(id="willow", name="Willow")
        with patch("fishing.sessionstory.nearby_npc", return_value=cat), \
                patch("fishing.sessionstory.record_hail", return_value=False), \
                patch("fishing.sessionstory.open_conversation", return_value=None), \
                patch("fishing.sessionstory.calendar.chat", return_value=False), \
                patch("fishing.sessionstory.kitchen.teach", return_value=False):
            session.cues = []
            session._hail()
        self.assertEqual(session.cues, ["horn"])
        self.assert_captioned(session, session.cues)

    def test_a_legendary_brings_its_chord_with_its_name(self):
        state = self.state(1440 + 300)
        hooks = [Hook(True) for _ in range(3)]
        row = LEGENDARY_DATA["old_lantern"]
        hooks[0] = Hook(False, Catch("old_lantern", row["weight_lb"], 1.0, 0.0, "open", row["bait"], 21.0,
                                     legendary=True, disposition="release"))
        state.lines = [SetLine("heavy", "lantern_liver", state.x - 3, state.z, state.x + 3, state.z, "open", hooks)]
        session = self.session(state)
        session._open_e()
        heard = self.heard(session, int((encounter.SCENE_S + 1.0) / 0.1), dt=0.1)
        self.assertEqual(heard.count("legendary"), 1)
        self.assertLess(heard.index("hum"), heard.index("legendary"))

    def test_a_staged_story_moment_cues_the_next_piece(self):
        session = self.session(State.new(self.world, seed=35))
        session.ui.mode, session.ui.new_mode_i = "new_mode", 0
        session.tick(Keys(pressed={"return"}), 0.05)
        finish_creator(session)
        self.assertEqual(session.stage.stage_id, "pro_01")
        self.assertIn(soundscape.MUSIC_CUE, session.cues)
        self.assert_captioned(session, session.cues)

    def test_a_song_start_waits_behind_a_caption_on_screen(self):
        """A song start is captioned like an ambient call (#168): it never replaces a caption on
        screen, a start that finds one showing is skipped, and a start after the timer captions
        the piece."""
        session = self.session(self.state(1440 + 300))
        song = next(iter(soundscape.MUSIC_CAPTIONS))
        session.ui.caption, session.ui.caption_timer = soundscape.CAPTIONS["bite"], 1.0
        session.sound = None  # tick() sets it each frame; the caption tick reads it
        session.cues = [soundscape.MUSIC_CUE]
        session._tick_caption(0.05)
        self.assertEqual(session.ui.caption, soundscape.CAPTIONS["bite"])
        session.hear_ambient("loon")  # an ambient call waits for the caption on screen
        self.assertEqual(session.ui.caption, soundscape.CAPTIONS["bite"])
        session.hear_ambient(song)  # a song start waits too: "Fish on the line." stays
        self.assertEqual(session.ui.caption, soundscape.CAPTIONS["bite"])
        session.ui.caption_timer = 0.0
        session.hear_ambient(song)
        self.assertEqual(session.ui.caption, soundscape.caption(song, session.state))
        self.assertTrue(session.ui.caption.startswith("Music: "))


    def test_set_feedback_paths_emit_captioned_error_and_splash(self):
        session = self.session(self.state(1440 + 300))
        for expected, result in (("error", "That line cannot be set."), ("splash", None)):
            session.ui.mode = "set"
            session.sound = None
            with patch.object(session.state, "try_set", return_value=result):
                session._set_keys(Keys(pressed={"return"}), 0.05)
            self.assertEqual(session.sound, expected)
            self.assert_captioned(session, [session.sound])

    def test_the_boat_answers_its_controls_with_captioned_sounds(self):
        session = self.session(self.state(1440 + 300))
        state = session.state
        state.anchored = False
        heard = []
        for action in (session._anchor, session._anchor, session._engine, session._engine):
            session.sound = None
            action()
            heard.append(session.sound)
        first = "engine_start" if state.engine_on else "engine_stop"
        self.assertEqual(heard[:2], ["anchor_drop", "anchor_up"])
        self.assertEqual(set(heard[2:]), {"engine_start", "engine_stop"})
        self.assertEqual(heard[3], first)

        def toggle_sail():
            state.sail_raised = not state.sail_raised

        with patch.object(state, "toggle_sail", side_effect=toggle_sail):
            for expected in ("sail_up", "sail_down"):
                session._sail()
                self.assertEqual(session.sound, expected)
        self.assert_captioned(session, heard + ["sail_up", "sail_down"])
        # A refusal is a toast, not a sail sound.
        session.sound = None
        with patch.object(state, "toggle_sail", return_value="This boat has no sail."):
            session._sail()
        self.assertIsNone(session.sound)

    def test_hauling_a_line_from_the_check_menu_sounds_the_wet_line(self):
        session = self.session(self.state(1440 + 300))
        session.ui.mode, session.ui.check_line, session.ui.check_i = "check", 0, 0
        session.sound = None
        pull = SimpleNamespace(kind="pull", arg=None)
        with patch("fishing.sessionhaul.check_rows", return_value=[pull]), \
                patch.object(session.state, "lines", [SimpleNamespace()]), \
                patch.object(session.state, "pull_line", return_value=None), patch.object(session, "save"):
            session._check_keys(Keys(pressed={"return"}), 0.05)
        self.assertEqual(session.sound, "line_pull")
        self.assert_captioned(session, [session.sound])

    def test_hook_count_increase_emits_a_captioned_bite(self):
        session = self.session(self.state(1440 + 300))
        state = session.state

        def hook_fish(_dt, **_kwargs):
            state.hooked_total += 1

        with patch.object(state, "advance", side_effect=hook_fish):
            heard = self.heard(session)
        self.assertIn("bite", heard)

    def test_bot_sound_is_captioned_when_the_session_dispatches_it(self):
        session = self.session(self.state(1440 + 300))
        with patch("fishing.game.tick_bot", return_value="bot"):
            heard = self.heard(session)
        self.assertIn("bot", heard)

    def test_staged_whale_story_dispatches_its_captioned_song(self):
        session = self.session(self.state(1440 + 300))
        session.ui.mode = "dialogue"
        session.conversation = SimpleNamespace(node=lambda _content: {"scene": "story_c5_whale"})
        with patch("fishing.sessionstory.staging.stage_of", return_value="story_c5_whale"):
            session._tick_stage(0.05)
        self.assertEqual(session.cues, ["whale_song"])
        self.assert_captioned(session, session.cues)

    def test_winch_haul_uses_its_captioned_hum_variant(self):
        state = self.state(1440 + 300)
        hooks = [Hook(True) for _ in range(3)]
        row = LEGENDARY_DATA["old_lantern"]
        hooks[0] = Hook(False, Catch("old_lantern", row["weight_lb"], 1.0, 0.0, "open", row["bait"], 21.0,
                                     legendary=True, disposition="release"))
        state.lines = [SetLine("heavy", "lantern_liver", state.x - 3, state.z, state.x + 3, state.z, "open", hooks)]
        session = self.session(state)
        with patch("fishing.sessionhaul.encounter.variant", return_value="winch"):
            session._open_e()
            heard = self.heard(session, int((encounter.SCENE_S + 1.0) / 0.1), dt=0.1)
        self.assertIn("hum_winch", heard)

class AudioWorkerFallbacks(unittest.TestCase):
    def test_scratch_uses_system_temp_when_shared_memory_is_unavailable(self):
        store = _BedStore(22050, 1024, 1024)
        self.addCleanup(store.shutdown)
        with patch("fishing.audio.os.access", return_value=False), \
                patch("fishing.audio.tempfile.gettempdir", return_value="/portable-temp"):
            path = store._scratch("bed")
        self.assertEqual(Path(path).parent, Path("/portable-temp"))

    def test_scratch_paths_are_unique_across_stores(self):
        first = _BedStore(22050, 1024, 1024)
        second = _BedStore(44100, 2048, 2048)
        self.addCleanup(first.shutdown)
        self.addCleanup(second.shutdown)
        self.assertNotEqual(first._scratch("bed"), second._scratch("bed"))


    def test_worker_samples_survive_unlink_after_mapping_closes(self):
        real_memmap, real_unlink = np.memmap, os.unlink
        for dtype, shape in ((np.int16, (2, 4)), (np.float32, None)):
            with self.subTest(dtype=dtype), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "samples.raw"
                raw = np.arange(8, dtype=dtype)
                raw.tofile(path)
                expected = raw.reshape(shape) if shape is not None else raw.reshape(-1, 2)
                mappings = []

                def open_mapping(*args, **kwargs):
                    mapped = real_memmap(*args, **kwargs)
                    mappings.append(mapped)
                    return mapped

                def unlink_after_close(candidate):
                    self.assertTrue(mappings[-1]._mmap.closed)
                    real_unlink(candidate)

                with patch("fishing.audio.np.memmap", side_effect=open_mapping), \
                        patch("fishing.audio.os.unlink", side_effect=unlink_after_close):
                    samples = _copy_worker_output(str(path), dtype, shape)
                if shape is None:
                    samples = samples.reshape(-1, 2)
                np.testing.assert_array_equal(samples, expected)
                samples[0, 0] = 123
                self.assertEqual(samples[0, 0], 123)

    def test_permission_error_during_scratch_unlink_is_contained(self):
        with patch("fishing.audio.os.unlink", side_effect=PermissionError):
            _unlink("missing-or-busy.raw")

    def test_unavailable_mixer_does_not_start_bed_or_cue_synthesis(self):
        class IdleStore:
            def __init__(self):
                self.requests = []
                self.prefetch_count = 0

            def request(self, key):
                self.requests.append(key)

            def prefetch_cues(self):
                self.prefetch_count += 1

        store = IdleStore()
        with patch("fishing.audio._store_for", return_value=store), \
                patch("fishing.audio._load", side_effect=OSError("no audio device")):
            audio = Audio(device=True, tier="low")
        self.assertFalse(audio.ok)
        self.assertFalse(audio._virtual)
        self.assertEqual(store.requests, [])
        self.assertEqual(store.prefetch_count, 0)


class PieceLane(unittest.TestCase):
    """Pieces render one at a time in their own lane, so a lake change's beds never queue behind a
    piece (#168). The builds are stand-ins that hold on an event, as on the frozen-build path."""

    def setUp(self):
        self.release = threading.Event()
        self.store = _BedStore(11025, 2048, 2048)
        self.store._spawn_ok = False  # builds run on threads in this process
        self.addCleanup(self.store.shutdown)
        self.addCleanup(self.release.set)  # runs before shutdown, so a held build can finish

        def build(key, rate, frames, stop=None):
            self.release.wait(10)  # every build holds until the test releases it
            return synth.Bed(np.zeros((2, frames), np.int16), 1.0)

        patcher = patch.object(synth, "build_bed", side_effect=build)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_pieces_render_one_at_a_time_and_queue_behind_the_running_one(self):
        self.store.request("song:briar-1")
        self.store.request("song:briar-2")
        self.assertEqual(list(self.store._threads), ["song:briar-1"])
        self.assertEqual(self.store._song_waiting, ["song:briar-2"])
        self.release.set()
        self.store.get("song:briar-1", wait=True)
        self.store.get("song:briar-2", wait=True)
        self.assertEqual(self.store._song_waiting, [])

    def test_a_lake_changes_beds_start_while_a_piece_renders(self):
        beds = ("lap", "wind:cedar", "frogs:cedar")
        self.store.request("song:briar-1")
        for key in beds:
            self.store.request(key)
        # Each bed is held like the piece, so each one must be in its thread, none queued.
        self.assertTrue(all(key in self.store._threads for key in beds))
        self.assertFalse(self.release.is_set())  # the piece is still rendering
        self.release.set()
        for key in ("song:briar-1", *beds):
            self.store.get(key, wait=True)


class HeldRender(unittest.TestCase):
    """Piece renders held mid-way, so a test can act on one still in progress (#168).

    Every piece is shortened to form A (12 bars). The first render waits at its fifth block until
    `self.release` is set, or for 10 s at most, so a forgotten release cannot hang the run; the test
    then fails only if its own assertions do. Subclasses register `release.set` after their store's
    shutdown, so cleanup sets it first and a held render can finish.
    """

    def setUp(self):
        def short(song_id):
            return dataclasses.replace(songs.BY_ID[song_id], form="A")

        self.blocks = 0  # blocks the renders have finished
        self.entered = threading.Event()
        self.release = threading.Event()

        def block_done(_seconds):  # songs calls this once per finished block
            self.blocks += 1
            if self.blocks == 5:  # the first render, a few blocks in
                self.entered.set()
                self.release.wait(10)

        for patcher in (patch.object(songs, "get", side_effect=short),
                        patch.object(songs, "time", SimpleNamespace(sleep=block_done))):
            patcher.start()
            self.addCleanup(patcher.stop)


class AbandonedRender(HeldRender):
    """A piece the bed store abandons mid-render stops before its next block, and its lane slot
    stays taken until it ends, so the next piece never overlaps it (#168). The render is the real
    `songs.render` of a short piece; HeldRender patches `songs.time.sleep` so the fifth finished
    block of the first render waits until the test sets `self.release`; later blocks run on."""

    def setUp(self):
        super().setUp()
        self.store = _BedStore(11025, 2048, 2048)
        self.store._spawn_ok = False  # renders run on threads in this process
        self.addCleanup(self.store.shutdown)
        self.addCleanup(self.release.set)  # runs before shutdown, so a held render can finish

    def test_an_abandoned_render_stops_within_one_block_and_holds_its_slot_until_it_ends(self):
        first, second = "song:briar-1", "song:briar-2"
        self.store.request(first)
        self.assertTrue(self.entered.wait(10))  # the first render is mid-way
        self.store._forget(first)  # abandoned while it renders
        [(_key, running)] = self.store._abandoned
        blocks_at_abandon = self.blocks
        self.store.request(second)
        self.assertNotIn(second, self.store._threads)  # the abandoned render still holds the slot
        self.assertFalse(running.done())
        self.release.set()
        wait_futures([running], timeout=10)
        self.assertTrue(running.done(), "the abandoned render ignored its stop flag")
        self.assertIsInstance(running.exception(), songs.RenderCancelled)
        self.assertLessEqual(self.blocks - blocks_at_abandon, 1)  # it stopped within one block
        self.store.poll()
        self.assertIn(second, self.store._threads)  # the next piece starts once the slot frees
        later, _stop = self.store._threads[second]
        self.store._forget(second)  # the test leaves no render running
        wait_futures([later], timeout=10)


class QuitMidRender(HeldRender):
    """The game's quit path, `shutdown_stores` (called by `runloop.run` in its `finally`), ends a
    piece render before the interpreter joins its thread (#168)."""

    def setUp(self):
        super().setUp()
        registry = patch("fishing.audio._STORES", {})  # this test's own store, not the shared one
        registry.start()
        self.addCleanup(registry.stop)
        threads = patch.object(_BedStore, "_spawn", return_value=None)  # every build on a thread
        threads.start()
        self.addCleanup(threads.stop)
        self.audio = Audio(device=False, tier="low")
        self.store = self.audio._store
        self.addCleanup(self.store.shutdown)
        self.addCleanup(self.release.set)  # runs before shutdown, so a held render can finish

    def test_quitting_mid_piece_ends_the_render_at_its_next_block(self):
        self.store.request("song:briar-1")
        self.assertTrue(self.entered.wait(10))  # the render is held mid-way
        future, _stop = self.store._threads["song:briar-1"]
        shutdown_stores()  # the quit path
        self.release.set()  # the held render reaches its next block boundary
        wait_futures([future], timeout=5)
        self.assertTrue(future.done(), "the render ran on past quit")
        self.assertIsInstance(future.exception(), songs.RenderCancelled)
        self.assertTrue(self.store._cue_stop.is_set())  # the same call stops the cue build
        self.assertTrue(self.store._closed)


class CueBuildStop(unittest.TestCase):
    def test_a_cue_build_ends_at_its_next_cue_once_stopped(self):
        store = _BedStore(11025, 2048, 2048)  # no prefetch, so only this build runs
        self.addCleanup(store.shutdown)
        stop = threading.Event()
        built = []

        def build_cue(kind, rate, variant):
            built.append(kind)
            stop.set()  # quit arrives while the first cue is built
            return np.zeros((2, 4), np.float32)

        with patch.object(cues, "build_cue", side_effect=build_cue):
            store._cues_here(stop)
        self.assertEqual(len(built), 1)


class SharedStore(unittest.TestCase):
    """Audio instances of one tier share a bed store. Closing one leaves the store running for the
    rest; quit closes every shared store, and a later Audio builds fresh ones (#168)."""

    def setUp(self):
        self.registry: dict = {}
        registry = patch("fishing.audio._STORES", self.registry)  # private: no other test's store
        registry.start()
        self.addCleanup(registry.stop)
        threads = patch.object(_BedStore, "_spawn", return_value=None)  # builds run on threads
        threads.start()
        self.addCleanup(threads.stop)

    def test_closing_one_audio_leaves_the_store_it_shares_running(self):
        first = Audio(device=False, tier="low")
        second = Audio(device=False, tier="low")
        store = second._store
        self.assertIs(first._store, store)
        self.addCleanup(store.shutdown)
        first.close()
        self.assertFalse(store._closed)
        self.assertFalse(store._cue_stop.is_set())
        wait_futures([store._cue_job], timeout=30)  # the cue bank that second shares
        self.assertIn("cues", store.build_seconds)
        self.assertIsNotNone(store.get("wind:cedar", wait=True))  # a bed still builds

    def test_quit_closes_every_shared_store_and_a_later_audio_builds_fresh_ones(self):
        old = Audio(device=False, tier="low")._store
        shutdown_stores()
        self.assertTrue(old._closed)
        self.assertEqual(self.registry, {})
        new = Audio(device=False, tier="low")._store
        self.addCleanup(new.shutdown)
        self.assertIsNot(new, old)
        self.assertFalse(new._closed)


class ClosedStore(unittest.TestCase):
    """Once shut down, a store starts no pool, worker or queued build, and a waited read raises;
    reads of built beds keep working, and a cue or stroke miss still synthesises on the
    caller (#168)."""

    def setUp(self):
        self.store = _BedStore(11025, 2048, 2048)
        self.addCleanup(self.store.shutdown)

    def test_a_closed_store_refuses_new_builds_and_creates_no_pool_or_worker(self):
        self.store.shutdown()
        self.store.shutdown()  # a second shutdown does nothing
        with self.assertRaisesRegex(RuntimeError, "closed"):
            self.store.request("lap")
        with self.assertRaisesRegex(RuntimeError, "closed"):
            self.store.prefetch_cues()
        with self.assertRaisesRegex(RuntimeError, "closed"):
            self.store._threads_pool()
        with self.assertRaisesRegex(RuntimeError, "closed"):
            self.store._pool_for(songs.SONG_PREFIX + "briar-1")
        self.assertEqual((self.store._pool, self.store._song_pool, self.store._cue_job),
                         (None, None, None))
        self.assertEqual((self.store._running, self.store._threads, self.store._waiting),
                         ({}, {}, []))

    def test_a_closed_store_reads_built_beds_and_never_waits_for_a_build(self):
        bed = self.store.get("lap", wait=True)  # built while the store was open
        self.store.shutdown()
        self.assertIs(self.store.get("lap", wait=False), bed)
        self.assertIsNone(self.store.get("wind:cedar", wait=False))  # unbuilt, and nothing starts
        raised = []

        def wait_for_unbuilt():
            try:
                self.store.get("wind:cedar", wait=True)
            except RuntimeError as error:
                raised.append(error)

        reader = threading.Thread(target=wait_for_unbuilt, daemon=True)
        reader.start()
        reader.join(10)  # a regression spins in get's wait loop; this fails instead of hanging
        self.assertFalse(reader.is_alive(), "get(wait=True) hung on a closed store")
        self.assertEqual(len(raised), 1, "get(wait=True) returned without raising")
        self.assertIn("closed", str(raised[0]))

    def test_a_closed_cue_miss_synthesises_on_the_caller_and_is_cached(self):
        self.store.shutdown()
        builders = []

        def build_cue(kind, rate, variant):
            builders.append(threading.current_thread())
            return np.zeros((4, 2), np.float32)

        with patch.object(cues, "build_cue", side_effect=build_cue):
            first = self.store.cue("bite", 0)
            second = self.store.cue("bite", 0)
        self.assertIs(first, second)  # the second read is cached, not rebuilt
        self.assertEqual(builders, [threading.current_thread()])  # built on the caller, no pool
        self.assertEqual((self.store._pool, self.store._song_pool, self.store._cue_job),
                         (None, None, None))

    def test_a_closed_stroke_miss_synthesises_on_the_caller_and_is_cached(self):
        self.store.shutdown()
        builders = []

        def stroke(rate, variant):
            builders.append(threading.current_thread())
            return np.zeros((4, 2), np.float32)

        with patch.object(cues, "stroke", side_effect=stroke):
            first = self.store.strokes()
            second = self.store.strokes()
        self.assertIs(first, second)  # the same cached list is reused, not rebuilt
        self.assertEqual(len(builders), cues.STROKE_VARIANTS)
        self.assertTrue(all(t is threading.current_thread() for t in builders))  # no pool
        self.assertEqual((self.store._pool, self.store._song_pool, self.store._cue_job),
                         (None, None, None))


class GameRunSetup(unittest.TestCase):
    """runloop.run's quit path around its setup: a setup failure after Audio() stops the shared
    stores before the exception leaves run, and a quit stops them once in its finally (#168).
    The window, save and audio are stand-ins, so no window opens and no store builds."""

    @contextmanager
    def game_run(self, **overrides):
        opened = SimpleNamespace(world=MagicMock(), state=MagicMock(), has_save=False,
                                 used_local_fallback=False, path=Path("briar.json"),
                                 legacy_path=None)
        mocks = {"open_save": MagicMock(return_value=opened), "Session": MagicMock(),
                 "Platform": MagicMock(return_value=MagicMock(viewport=(1280, 720)),
                                       display_size=MagicMock(return_value=(1280, 720))),
                 "_window_size": MagicMock(return_value=(1280, 720)), "Text": MagicMock(),
                 "UI": MagicMock(), "LoadingQuips": MagicMock(), "_loading_quip": MagicMock(),
                 "Audio": MagicMock(), "_build_renderer": MagicMock(),
                 "shutdown_stores": MagicMock(), **overrides}
        with ExitStack() as stack:
            for name, mock in mocks.items():
                stack.enter_context(patch(f"fishing.runloop.{name}", mock))
            stack.enter_context(patch("fishing.detail.configure"))
            yield mocks

    def test_a_setup_failure_after_audio_stops_the_stores_before_it_propagates(self):
        failure = RuntimeError("renderer failed")
        with self.game_run(_build_renderer=MagicMock(side_effect=failure)) as mocks:
            with self.assertRaises(RuntimeError) as caught:
                runloop.run()
        self.assertIs(caught.exception, failure)
        mocks["Audio"].assert_called_once()
        mocks["shutdown_stores"].assert_called_once_with()

    def test_a_quit_stops_the_stores_once_in_the_finally(self):
        with self.game_run(Session=MagicMock(return_value=MagicMock(quit=True))) as mocks:
            runloop.run()
        mocks["shutdown_stores"].assert_called_once_with()


class WindowSmokeSetup(unittest.TestCase):
    """verify.window_smoke's setup after its window opens: a failure in Audio() or UI() stops the
    shared stores before the exception leaves it, as the game's quit path does (#168). The
    platform, renderer and audio are stand-ins, so no window opens and no store builds."""

    @contextmanager
    def smoke_setup(self, fail_at=None):
        replacements = {"fishing.platform.Platform": MagicMock(),
                        "fishing.verify.World": MagicMock(), "fishing.verify.Text": MagicMock(),
                        "fishing.verify.Renderer": MagicMock(), "fishing.verify.UI": MagicMock(),
                        "fishing.audio.Audio": MagicMock(),
                        "fishing.audio.shutdown_stores": MagicMock()}
        if fail_at is not None:
            replacements[fail_at] = MagicMock(side_effect=RuntimeError("setup failed"))
        with ExitStack() as stack:
            mocks = {path: stack.enter_context(patch(path, mock))
                     for path, mock in replacements.items()}
            yield mocks

    def test_a_failed_audio_or_ui_setup_stops_the_stores_before_it_propagates(self):
        for path in ("fishing.audio.Audio", "fishing.verify.UI"):
            with self.subTest(failing=path):
                with self.smoke_setup(fail_at=path) as mocks:
                    with self.assertRaisesRegex(RuntimeError, "setup failed"):
                        verify.window_smoke()
                mocks["fishing.audio.shutdown_stores"].assert_called_once_with()


class AudioChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audio = Audio(device=False, tier="standard")
        cls.rate = cls.audio.rate

    def render(self, seconds=10.0, **scene):
        return unit(self.audio.render_offline(seconds, **scene))

    def check_clean(self, name, x, rate=None):
        self.assertLessEqual(peak_db(x), -1.0, name)
        self.assertLess(abs(float(x.mean())), 0.002, name)
        step = float(np.max(np.abs(np.diff(x, axis=0)))) * (rate or self.rate) / 44100
        self.assertLess(step, JUMP_LIMIT, name)

    def test_coverage_report_counts_the_shared_bed_store_once(self):
        """Every lake warms one tier cache; report its resident bytes once, not per lake."""
        class FakeAudio:
            buffer_calls = 0
            rate = 44100

            def __init__(self, *, open_device=True):
                self.shots = []
                self.time = 0.0
                self.lake = ""

            def reset_schedule(self, lake_id, hour, *, finale=False, rain=0.0):
                self.lake = lake_id

            def _schedule(self):
                return None

            def take_played(self):
                return soundscape.AMBIENCE[self.lake]

            def _mix(self, frames, throttle, speed):
                return np.ones(frames, np.int16)

            def buffer_bytes(self):
                type(self).buffer_calls += 1
                return 1024

        FakeAudio.buffer_calls = 0
        samples = np.ones(2, np.int16)
        with patch("fishing.audio.Audio", FakeAudio), patch.object(
                soundscape, "tone", return_value=samples):
            report = soundscape.coverage_report()
        self.assertTrue(report["complete"])
        self.assertTrue(report["within_budget"])
        self.assertEqual(FakeAudio.buffer_calls, 1)

    def test_every_lake_hour_and_weather_is_calm_and_clean(self):
        for name, scene in SCENES.items():
            x = self.render(10.0, **scene)
            self.check_clean(name, x)
            # Rain keeps its authored level; nature beds and calls sit 12 dB lower (#168).
            low, high = AMBIENCE_BAND if scene.get("rain") else NATURE_BAND
            self.assertTrue(low <= dbfs(x) <= high, f"{name}: {dbfs(x):.1f} dBFS")

    def test_propulsion_is_smooth_and_never_dominates(self):
        for name, scene in PROPULSION.items():
            x = self.render(10.0, **scene)
            self.check_clean(name, x)
            self.assertTrue(PROPULSION_BAND[0] <= dbfs(x) <= PROPULSION_BAND[1], f"{name}: {dbfs(x):.1f} dBFS")
            # SFX keep their authored level (#168): the propulsion alone is judged, nature muted.
            sfx = self.render(10.0, volumes={"ambience": 0.0, "music": 0.0}, **scene)
            self.assertTrue(-50.0 <= dbfs(sfx) <= -20.0, f"{name} sfx: {dbfs(sfx):.1f} dBFS")
        # Throttle sweeps ramp RPM and level; no zipper means no block-edge steps.
        x = self.render(8.0, lake_id="briar", hour=12.0, motorized=True,
                       script=[(t * 0.5, {"throttle": (t % 4) / 3.0, "speed": t % 3}) for t in range(16)])
        self.check_clean("throttle sweep", x)

    def test_lagoon_has_no_birds_or_frogs_and_flathead_no_frogs(self):
        def layers(lake, hour):
            audio = Audio(device=False, tier="low")
            audio._hour = hour
            return [name for name, (_, _, amp, _) in audio._targets(lake).items() if amp > 0]
        night = layers("nebula", 23.0)
        self.assertFalse([k for k in night if k.startswith(("frogs", "insects"))])
        self.assertEqual([k for k in night if k.startswith("birds")], ["birds:nebula"])
        self.assertNotIn("frogs:flathead", layers("flathead", 23.0))
        self.assertNotIn("insects", layers("flathead", 23.0))
        self.assertIn("frogs:briar", layers("briar", 23.0))

    def test_cues_are_clear_soft_edged_and_unclipped(self):
        for kind in CUE_KINDS + CHIMES:
            bus = soundscape.bus(kind)
            volumes = {name: float(name == bus) for name in ("ambience", "music", "sfx")}
            x = self.render(3.0, volumes=volumes, cues=[(0.05, kind)])
            # Ambience calls sit at NATURE_TRIM (-12 dB); the other buses keep their level (#168).
            trim = NATURE_TRIM_DB if bus == "ambience" else 0.0
            self.assertTrue(-16.0 + trim <= peak_db(x) <= -6.0 + trim, f"{kind}: {peak_db(x):.1f} dBFS")
            self.assertLess(float(np.max(np.abs(np.diff(x, axis=0)))), JUMP_LIMIT, kind)
            tone = self.audio._tone(kind)
            tone = tone.astype(np.float64) / (32767.0 if tone.dtype == np.int16 else 1.0)
            env = np.abs(tone.reshape(len(tone), -1)).max(axis=1)
            first = int(0.001 * self.rate)
            settled = float(env[: int(0.03 * self.rate)].max())
            # A >= 4 ms raised-cosine attack reaches only ~15% by 1 ms.
            self.assertLess(float(env[:first].max()), 0.25 * settled, kind)

    def test_every_sound_has_its_own_recipe_and_one_source(self):
        """No captioned sound falls back to the generic click, each variant differs, and the mono
        `soundscape.tone` is the very cue the mixer plays, folded down (V1-38)."""
        self.assertEqual(set(soundscape.KINDS), set(cues.RECIPES))
        self.assertEqual(set(cues.CUE_PEAK_DB), set(cues.RECIPES))
        for kind in soundscape.KINDS:
            with self.subTest(kind=kind):
                built = cues.build_cue(kind, soundscape.SR, 0)
                self.assertEqual(built.dtype, np.int16)
                folded = ((built[:, 0].astype(np.int32) + built[:, 1]) // 2).astype(np.int16)
                np.testing.assert_array_equal(soundscape.tone(kind), folded)
                if kind != "click":
                    self.assertFalse(np.array_equal(built, cues.build_cue("click", soundscape.SR, 0)))
                variants = [cues.build_cue(kind, soundscape.SR, v) for v in range(cues.CUE_VARIANTS.get(kind, 1))]
                for i, first in enumerate(variants):
                    for second in variants[i + 1:]:
                        self.assertFalse(np.array_equal(first, second))

    def test_nature_is_trimmed_to_a_quarter_and_rain_and_sfx_are_not(self):
        """#168: nature beds and scheduled calls play at NATURE_TRIM of their authored amplitude;
        rain and SFX keep theirs. The same scene with the trim patched to 1 gives the authored levels."""
        self.assertAlmostEqual(20.0 * math.log10(NATURE_TRIM), NATURE_TRIM_DB, delta=0.25)
        audio = Audio(device=False, tier="low")
        audio._hour, audio._rain = 23.0, 0.6  # night, with both rain layers on
        trimmed = audio._targets("briar")
        with patch("fishing.audio.NATURE_TRIM", 1.0):
            authored = audio._targets("briar")
        self.assertTrue({"lap", "wind:briar", "rain_light", "rain_heavy", "frogs:briar"} <= set(trimmed))
        for name, (_key, _offset, amp, bus) in trimmed.items():
            base = authored[name][2]
            if name.startswith("rain") or bus != "ambience":
                self.assertEqual(amp, base, name)
            elif base > 0.0:
                self.assertAlmostEqual(20.0 * math.log10(amp / base), NATURE_TRIM_DB,
                                       delta=0.25, msg=name)

    def test_bite_rises_above_a_frog_chorus(self):
        scene = dict(lake_id="briar", hour=23.0)
        frogs = [(1.0 + 0.02 * i, "frog", "ambience") for i in range(6)]
        bed = self.render(3.0, cues=frogs, **scene)
        mixed = self.render(3.0, cues=frogs + [(1.2, "bite")], **scene)
        alone = self.render(3.0, cues=[(1.2, "bite")], volumes={"ambience": 0.0}, **scene)
        onset = int(np.argmax(np.abs(mixed - bed).max(axis=1) > 1e-3))
        window = slice(onset, onset + int(0.3 * self.rate))
        # What the player hears under the bite: the frog-laden bed as the bite ducks it.
        under = mixed - alone
        ratio = (band_energy(alone[window], self.rate, 300, 3000)
                 / band_energy(under[window], self.rate, 300, 3000))
        self.assertGreaterEqual(10 * math.log10(ratio), 6.0)
        # The wildlife queue is capped so frogs can never crowd the bite out.
        audio = Audio(device=False, tier="low")
        for _ in range(6):
            audio._cue("frog")
        self.assertEqual(len(audio.shots), 4)
        audio.blip("bite")
        self.assertEqual(len(audio.shots), 5)

    def test_block_boundaries_crossfades_and_loops_do_not_click(self):
        script = [(6.0, {"hour": 20.5}), (14.0, {"rain": 0.8}), (22.0, {"lake_id": "cedar"}),
                  (30.0, {"motorized": True, "throttle": 1.0, "speed": 3.0}),
                  (38.0, {"throttle": 0.0, "speed": 0.5}), (44.0, {"rain": 0.0, "hour": 23.5}),
                  (50.0, {"lake_id": "nebula"})]
        x = self.render(60.0, lake_id="briar", hour=18.0, script=script)
        self.check_clean("60 s journey", x)
        steps = np.abs(np.diff(x, axis=0)).max(axis=1)
        block = self.audio.block
        edges = np.arange(block - 1, len(steps), block)
        inner = np.ones(len(steps), bool)
        inner[edges] = False
        self.assertLessEqual(float(steps[edges].max()), float(steps[inner].max()))
        # No 100 ms window leaps 10 dB above the one before it (a step, not a fade).
        win = int(0.1 * self.rate)
        levels = [dbfs(x[i:i + win]) for i in range(0, len(x) - win, win)]
        for i in range(1, len(levels)):
            self.assertLess(levels[i] - levels[i - 1], 10.0, f"step at {i * 0.1:.1f} s")

    def test_scene_changes_are_equal_power_crossfades(self):
        for start, end in ((dict(lake_id="briar", hour=12.0), dict(lake_id="cedar", hour=12.0)),
                           (dict(lake_id="crater", hour=18.8), dict(lake_id="crater", hour=23.0)),
                           (dict(lake_id="cedar", hour=23.0), dict(lake_id="nebula", hour=23.0))):
            audio = Audio(device=False, tier="low")
            audio.prime(**start)
            powers = [sum(g * g for g in audio._gains.values()) + audio._pad_gain ** 2]
            audio._lake_id, audio._hour = end["lake_id"], end["hour"]
            dt = audio.block / audio.rate
            for _ in range(int(4.0 / dt)):
                audio._mix(audio.block, 0.0, 0.0)
                powers.append(sum(g * g for g in audio._gains.values()) + audio._pad_gain ** 2)
            p0, p1 = powers[0], powers[-1]
            # The ambience never dips (or swells) more than 1 dB beyond its two ends ...
            self.assertGreater(min(powers), min(p0, p1) * 10 ** -0.1, end)
            self.assertLess(max(powers), max(p0, p1) * 10 ** 0.1, end)
            # ... and the fade is over within SCENE_FADE.
            settled = int(math.ceil(SCENE_FADE / dt)) + 1
            self.assertTrue(all(abs(p - p1) < 1e-12 for p in powers[settled:]), end)

    def test_beds_loop_seamlessly_with_decorrelated_ears(self):
        store = self.audio._store
        groups = [["lap", "wash", "rain_light", "rain_heavy", "insects"]] + [
            [f"{kind}:{lake}" for kind in ("wind", "birds", "frogs") if kind != "frogs" or lake in synth.FROGS]
            for lake in synth.LAKES]
        for keys in groups:
            # Queue a whole group first so the workers build it in parallel.
            for key in keys:
                store.request(key)
            for key in keys:
                self.check_loop(key, store.get(key, True))

    def check_loop(self, key, bed):
        """A bed's seam steps no further than its interior, its ears differ, no DC."""
        x = bed.data.astype(np.float32) * bed.unit
        jumps = np.abs(np.diff(x, axis=1)).max(axis=0)
        seam = float(np.abs(x[:, 0] - x[:, -1]).max())
        self.assertLessEqual(seam, float(jumps.max()), key)
        self.assertLess(float(np.corrcoef(x[0], x[1])[0, 1]), 0.9, key)
        self.assertLess(float(np.abs(x.mean(axis=1)).max()), 0.002, key)

    def test_mute_volume_clamp_and_four_argument_update(self):
        audio = Audio(device=False, tier="low")
        for _ in range(30):
            audio.blip("bite")
            audio.update(1 / 60, 0.0, 0.0, True)
        self.assertEqual(audio.shots, [])
        self.assertEqual(audio._virtual_frames, 0.0)
        self.assertEqual(audio._clock, 0)
        audio.update(1 / 60, 0.0, 0.0, False)
        self.assertGreater(audio._clock, 0)
        audio.set_volumes(master=2.0, music=-1.0, ambience="loud", sfx=float("nan"))
        self.assertEqual(audio._volumes, {"master": 1.0, "music": 0.0, "ambience": 1.0, "sfx": 1.0})
        audio.set_volumes({"ambience": 0.25})
        self.assertEqual(audio._volumes["ambience"], 0.25)

    def test_low_tier_runs_at_22050(self):
        audio = Audio(device=False, tier="low")
        self.assertEqual(audio.rate, 22050)
        x = unit(audio.render_offline(6.0, lake_id="briar", hour=23.0, cues=[(1.0, "bite")]))
        self.assertEqual(len(x), 6 * 22050)
        self.check_clean("low", x, rate=22050)
        quiet = unit(audio.render_offline(6.0, lake_id="briar", hour=23.0, volumes={"sfx": 0.0}))
        self.assertTrue(NATURE_BAND[0] - 2 <= dbfs(quiet) <= NATURE_BAND[1])

    def test_renders_are_deterministic_and_memory_is_bounded(self):
        a = self.audio.render_offline(4.0, lake_id="cedar", hour=6.3, rain=0.5, cues=[(1.0, "sell")])
        b = self.audio.render_offline(4.0, lake_id="cedar", hour=6.3, rain=0.5, cues=[(1.0, "sell")])
        np.testing.assert_array_equal(a, b)
        ultra = _store_for(detail.TIERS["ultra"])
        # Shared: lap, wash, both rains (noise length) and insects (event length);
        # per lake, for two lakes: wind (noise), birds and frogs (event).
        # Music: the layer's resident pieces, sized at this tier's rate (music.resident_bytes).
        worst = (6 * ultra.noise_frames + 5 * ultra.event_frames) * 2 * 2 + resident_bytes(ultra.rate)
        # Cues are the same size on every 44.1 kHz tier: measure the finished bank.
        store = self.audio._store
        store.prefetch_cues()
        while isinstance(store._cue_job, tuple):
            store._cue_job[0].wait()
            store.tick()
        cues = sum(c.nbytes for c in store._cues.values()) + sum(s.nbytes for s in store._strokes)
        self.assertLessEqual(worst + cues, BED_CAP_BYTES)
        self.assertLessEqual(self.audio.memory_bytes(), BED_CAP_BYTES)


# ------------------------------------------------------------------ listening set

LISTEN = {
    "briar-dawn": dict(lake_id="briar", hour=6.3),
    "briar-night": dict(lake_id="briar", hour=23.0, cues=[(4.0, "frog", "ambience")]),
    "cedar-noon-windy": dict(lake_id="cedar", hour=12.0, rain=0.4, sailing=True),
    "flathead-noon": dict(lake_id="flathead", hour=12.0, cues=[(3.0, "loon", "ambience")]),
    "crater-dusk": dict(lake_id="crater", hour=18.8),
    "nebula-night": dict(lake_id="nebula", hour=23.0, cues=[(5.0, "twinkle", "ambience")]),
    "rain": dict(lake_id="briar", hour=12.0, rain=0.2,
                 script=[(5.0, {"rain": 0.5}), (10.0, {"rain": 1.0})]),
    "outboard-run": dict(lake_id="briar", hour=12.0, motorized=True,
                         script=[(3.0, {"throttle": 0.5, "speed": 1.2}), (8.0, {"throttle": 1.0, "speed": 3.0}),
                                 (14.0, {"throttle": 0.2, "speed": 1.0}), (17.0, {"throttle": 0.0, "speed": 0.0})]),
    "rowing": dict(lake_id="briar", hour=7.0, rowing=True, throttle=0.6, speed=1.0),
    "sailing": dict(lake_id="cedar", hour=12.0, sailing=True, speed=2.0),
    "cues-sampler": dict(lake_id="briar", hour=12.0, volumes={"ambience": 0.5},
                         cues=[(0.5 + 1.25 * i, k) for i, k in enumerate(CUE_KINDS + CHIMES)]),
}


def write_wav(path: Path, pcm: np.ndarray, rate: int) -> None:
    with wave.open(str(path), "wb") as out:
        out.setnchannels(2)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(np.ascontiguousarray(pcm, "<i2").tobytes())


def spectrogram(pcm: np.ndarray, rate: int, height: int = 480) -> np.ndarray:
    """RGB spectrogram (log frequency 40 Hz..Nyquist, 10 ms columns, -110..-20 dBFS) with
    an RMS strip on top and one-second ticks."""
    x = pcm.astype(np.float32).mean(axis=1) / 32767.0
    n_fft, hop = 2048, rate // 100
    frames = 1 + (len(x) - n_fft) // hop
    idx = np.arange(n_fft)[None, :] + hop * np.arange(frames)[:, None]
    win = np.hanning(n_fft).astype(np.float32)
    mag = np.abs(np.fft.rfft(x[idx] * win, axis=1)) / (win.sum() / 2)
    db = 20 * np.log10(mag + 1e-9)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / rate)
    rows = np.geomspace(40.0, rate / 2, height)[::-1]
    img = np.empty((height, frames), np.float32)
    for c in range(frames):
        img[:, c] = np.interp(rows, freqs, db[c])
    s = np.clip((img + 110.0) / 90.0, 0, 1)
    stops = np.array([[0, 0, 0], [40, 10, 90], [150, 30, 120], [235, 110, 50], [252, 230, 140], [255, 255, 255]],
                     np.float32)
    pos = s * (len(stops) - 1)
    lo = np.floor(pos).astype(int).clip(0, len(stops) - 2)
    frac = (pos - lo)[..., None]
    rgb = stops[lo] * (1 - frac) + stops[lo + 1] * frac
    strip = np.zeros((60, frames, 3), np.float32)
    level = np.array([dbfs(x[i * hop:i * hop + n_fft]) for i in range(frames)])
    bar = np.clip((level + 60.0) / 60.0, 0, 1) * 59
    for c in range(frames):
        strip[59 - int(bar[c]):, c] = (90, 200, 120)
    out = np.concatenate([strip, rgb], axis=0)
    out[:, ::100] = np.maximum(out[:, ::100], 70)
    for f in (100, 1000, 10000):
        r = 60 + int(np.argmin(np.abs(rows - f)))
        out[r, ::4] = (90, 160, 255)
    return out.astype(np.uint8)


def dump(out_dir: str, tier: str) -> None:
    """Write the listening set and print the numbers the report needs."""
    from .pngsave import write_png
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    audio = Audio(device=False, tier=tier)
    audio.prime(lake_id="briar", hour=6.3)
    print(f"startup synthesis ({tier}, briar dawn set, 3 workers): "
          f"{time.perf_counter() - start:.3f} s; per bed: "
          + ", ".join(f"{k} {v * 1000:.0f} ms" for k, v in audio._store.build_seconds.items()))
    print("| scene | RMS dBFS | peak dBFS | max step | L/R corr |")
    print("|---|---|---|---|---|")
    for name, scene in {**LISTEN, **{k: v for k, v in SCENES.items() if k not in LISTEN},
                        **{k: v for k, v in PROPULSION.items() if k not in LISTEN}}.items():
        pcm = audio.render_offline(20.0 if name in LISTEN else 10.0, **scene)
        x = unit(pcm)
        print(f"| {name} | {dbfs(x):.1f} | {peak_db(x):.1f} | {np.abs(np.diff(x, axis=0)).max():.3f} "
              f"| {np.corrcoef(x[:, 0], x[:, 1])[0, 1]:.2f} |")
        if name in LISTEN:
            write_wav(out / f"{name}.wav", pcm, audio.rate)
            write_png(out / f"{name}.png", spectrogram(pcm, audio.rate))
    times = []
    for scene in (LISTEN["briar-night"], LISTEN["outboard-run"], LISTEN["rain"]):
        twin = Audio(device=False, tier=tier)
        twin.prime(**{k: v for k, v in scene.items() if k not in ("cues", "script", "volumes")})
        twin.blip("bite")
        for _ in range(600):
            t = time.perf_counter()
            twin._mix(twin.block, 0.6, 1.5, wait=False)
            times.append((time.perf_counter() - t) * 1000)
    print(f"mix per block ({audio.block} frames = {audio.block / audio.rate * 1000:.1f} ms audio): "
          f"p50 {np.percentile(times, 50):.3f} ms, p95 {np.percentile(times, 95):.3f} ms")
    print(f"memory_bytes ({tier}): {audio.memory_bytes() / 2**20:.1f} MiB")


if __name__ == "__main__" and "--dump" in sys.argv:
    args = sys.argv[sys.argv.index("--dump") + 1:]
    tier_name = args[args.index("--tier") + 1] if "--tier" in args else "ultra"
    dump(args[0], tier_name)
elif __name__ == "__main__":
    unittest.main()
