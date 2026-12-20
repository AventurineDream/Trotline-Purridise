"""V1-38: every sound the game makes, its caption and bus, and each lake's voice (02 §18).

Everything except the lake songs (`songs.py`) is synthesized without an audio device (the cues
in `cuesynth`, the beds in `audiosynth`), so the tests and the benchmark can hear it too.
`audio.Audio` only schedules, mixes and queues it; `tone` gives any cue as mono samples.

- **Captions.** Every sound has one (`CAPTIONS`), shown when Captions is on, so nothing is
  heard that can't be read. Bot's shell chimes keep the shell's own caption (`bot.json`).
- **Buses.** Each sound plays on one of V1-06's mixer buses (`bus`): music, ambience or SFX,
  all under master. M mutes them all.
- **Lake ambience** (`AMBIENCE`). Briar and Cedar keep their loons, gulls and frogs. A
  freshwater drum grunts under the boat in Cedar's Southern basin at dusk (`PLACE_CALLS`).
  - Flathead: wind in the larches, loons, and ice ticking at the shore on cold hours.
  - Crater: a deep hush, with bubbling springs and ravens by day; crickets and frogs
    sound at night.
  - The Lagoon: star twinkles, a soft choir, and a low whale song on nights after the finale.
- **Music.** Each lake's pieces (`songs.py`, one caption per start) play one at a time on the
  music bus in a seeded rotation, with silence between them (`music.py`). Dawn, dusk and the
  story's staged moments (`MUSIC_CUE`) start the next piece; a lake change crosses over.
- **Cues.** The hail horn, a Lake Day bell, the cookout triangle, a legendary's chord as its
  name comes up, and the whale song when the Star-Whale rises. The line's hum is V1-37's.
  The boat answers its controls: the outboard starting and stopping, the anchor going over
  and coming up, the sail going up and down, and a trotline hauled in.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from . import songs
from .cuesynth import build_cue
from .music import resident_bytes
from .uistrings import ui_text

SR = 22050
AUDIO_BUDGET_BYTES = 150 * 1024 ** 2   # 06 §7: audio synthesis buffers + music
# One render's working set above its int16 output: nebula-1, the longest piece, at 44.1 kHz,
# measured with tracemalloc (#168). The budget counts it beside the resident pieces.
RENDER_WORKING_BYTES = 34 * 1024 ** 2
LAKES = ("briar", "cedar", "flathead", "crater", "nebula")

SFX_CAPTIONS = {
    "bite": "Fish on the line.",
    "bot": "Bot's chime sounds.",
    "sell": "Sale complete.",
    "error": "That action is unavailable.",
    "click": "A soft click sounds.",
    "splash": "A splash breaks the quiet.",
    "hum": "The line hums.",
    "hum_winch": "The winch hums, steady.",
    "horn": "Your horn gives a friendly toot.",
    "lake_day": "A bell rings in the day. It's a Lake Day.",
    "cookout": "The cookout triangle rings at the landing.",
    "legendary": "A low, bright chord rises with it.",
    "whale_song": "A long, low whale song rolls over the water.",
    "engine_start": "The outboard coughs, catches and settles to idle.",
    "engine_stop": "The outboard sputters and goes quiet.",
    "anchor_drop": "The anchor splashes over the side.",
    "anchor_up": "The anchor comes up dripping.",
    "sail_up": "The halyard squeals and the sail snaps full.",
    "sail_down": "The sail rustles down.",
    "line_pull": "The wet line comes in hand over hand.",
}
AMBIENCE_CAPTIONS = {
    "loon": "A loon calls.",
    "gull": "A gull cries.",
    "frog": "Frogs croak.",
    "twinkle": "Starlight twinkles.",
    "larch_wind": "Wind moves through the larches.",
    "ice_tick": "Ice ticks at the shore.",
    "spring": "A hot spring bubbles.",
    "raven": "A raven croaks.",
    "choir": "A soft choir hums in the stars.",
    # Expansion C1: the freshwater drum's grunt, a new sound with a new string (C0 §4).
    "drum_grunt": ui_text("ui.sound.drum"),
}
# One caption per song start, generated from the catalogue so each title lives in one place.
# `MUSIC_CUE` is the trigger that starts the next piece (dawn, dusk, staged story moments); it
# has no caption of its own.
MUSIC_CUE = "song_next"
MUSIC_CAPTIONS = {songs.key(song): f"Music: {song.title}." for song in songs.CATALOGUE}
CAPTIONS = {**SFX_CAPTIONS, **AMBIENCE_CAPTIONS, **MUSIC_CAPTIONS}
# The one-shot sounds `tone` synthesizes. The pieces are rendered by `songs`, not here.
KINDS = tuple(kind for kind in CAPTIONS if kind not in MUSIC_CAPTIONS)

# Which ambient calls each lake schedules (`audio.Audio._schedule`).
AMBIENCE = {
    "briar": ("loon", "gull", "frog"),
    "cedar": ("loon", "gull", "frog"),
    "flathead": ("loon", "larch_wind", "ice_tick"),
    "crater": ("spring", "raven"),
    "nebula": ("twinkle", "choir", "whale_song"),
}
# Calls the game schedules itself, because they belong to a place on the lake and not the whole
# lake (`sketches.due_sounds`): the drum grunts in Cedar's Southern basin at dusk (C1).
PLACE_CALLS = {"drum_grunt": ("cedar", "deep", (17.0, 20.5))}


def bus(kind: str) -> str:
    """The mixer bus a sound plays on."""
    if kind == MUSIC_CUE or kind in MUSIC_CAPTIONS:
        return "music"
    if kind in AMBIENCE_CAPTIONS:
        return "ambience"
    return "sfx"


def caption(kind: str, state=None) -> str:
    """What the caption says for a sound. Bot's chimes say what his shell sounds like. The
    music cue has none: the piece it starts is captioned."""
    if kind == "bot" or kind.startswith("bot_"):
        from .bot import chime_caption
        return chime_caption(state) if state is not None else CAPTIONS["bot"]
    if kind == MUSIC_CUE:
        return ""
    return CAPTIONS.get(kind, f"Sound cue: {kind.replace('_', ' ')}.")


@lru_cache(maxsize=48)
def tone(kind: str) -> np.ndarray:
    """A sound as mono int16 samples at `SR`, synthesized once and cached (read-only).

    The same cue the mixer plays (`cuesynth.build_cue`, its first variant), folded to mono;
    Bot's shell chimes come from `botchimes`.
    """
    from .botchimes import CHIMES, synthesize
    if kind in CHIMES:
        return synthesize(kind)
    stereo = build_cue(kind, SR, 0).astype(np.int32)
    out = ((stereo[:, 0] + stereo[:, 1]) // 2).astype(np.int16)
    out.setflags(write=False)
    return out


def coverage_report() -> dict:
    """What `--benchmark` checks of the audio (V1-38): every sound synthesizes, is heard,
    has a caption and a bus; each lake's ambience mixes; the music pieces are captioned and
    the right length; all of it sits inside the audio budget."""
    from .audio import Audio
    from .botchimes import CHIMES
    kinds = {}
    total = 0
    for kind in KINDS + CHIMES:
        samples = tone(kind)
        total += samples.nbytes
        kinds[kind] = {"seconds": round(len(samples) / SR, 2), "peak": int(np.max(np.abs(samples))),
                       "bus": bus(kind), "captioned": bool(caption(kind))}
    lakes = {}
    for lake in LAKES:
        audio = Audio(open_device=False)
        heard = set()
        for hour in (2.0, 6.5, 12.0, 19.0, 23.0):
            audio.reset_schedule(lake, hour, finale=True)
            for _ in range(240):  # four minutes of calls, a second at a time
                audio.time += 1.0
                audio._schedule()
                heard.update(audio.take_played())
                audio.shots.clear()  # as if each had played out
        block = audio._mix(SR // 2, 0.0, 0.0)
        lakes[lake] = {"ambience": sorted(heard), "bed_peak": int(np.max(np.abs(block))),
                       "expected": sorted(AMBIENCE[lake])}
    # Audio objects for each lake share one tier-keyed store; count the warmed bank once.
    total += audio.buffer_bytes()
    # Pieces render in workers and at most `RESIDENT_PIECES` are held at once, so the budget
    # counts that bound rather than whichever pieces this check happened to build. A render's
    # working set (RENDER_WORKING_BYTES) is counted beside them.
    music_bytes = resident_bytes(audio.rate)
    total += music_bytes + RENDER_WORKING_BYTES
    pieces = {song.id: {"seconds": round(song.seconds, 1), "captioned": bool(caption(songs.key(song)))}
              for song in songs.CATALOGUE}
    music_ok = (all(len(songs.playlist(lake)) >= 5 for lake in LAKES)
                and all(60.0 <= p["seconds"] <= 150.0 for p in pieces.values())
                and all(p["captioned"] for p in pieces.values()))
    complete = (all(v["peak"] > 0 and v["captioned"] for v in kinds.values())
                and all(set(v["ambience"]) == set(v["expected"]) and v["bed_peak"] > 0
                        for v in lakes.values())
                and music_ok)
    return {"kinds": kinds, "lakes": lakes, "music": {"pieces": pieces, "resident_bytes": music_bytes},
            "bytes": total, "budget_bytes": AUDIO_BUDGET_BYTES,
            "within_budget": total <= AUDIO_BUDGET_BYTES, "complete": complete}
