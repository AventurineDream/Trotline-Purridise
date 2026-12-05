"""The music layer (issue #168): a lake's songs in a seeded rotation, on the music bus.

How it fits: `audio.Audio` calls `Layer.advance` once per mixed block, adds the samples it
returns to the music bus, and queues the song kinds it reports for captions. Pieces come from
the bed store (`song:<id>` keys, rendered in worker processes by `songs.render`), so nothing
here synthesises. `soundscape.MUSIC_CUE` (dawn, dusk and staged story moments) reaches
`Layer.cue`.

Constraints:
- At most one piece sounds at a time, and a piece never starts over another.
- Between a lake's pieces the layer rests REST_SECONDS (60-120 s, seeded). Pieces run 60-150 s,
  so music sounds about 57% of the time (measured over a simulated hour on each lake: 54-60%).
- A lake keeps its rotation and its queued piece across visits, so a return resumes the bag
  where it stopped: the order does not restart, and the piece that was playing is not repeated
  straight away.
- The queued piece is requested as soon as it is queued, so its render has the whole rest.
- A lake change crosses over on the music bus: the sounding piece fades out (FADE_SECONDS,
  equal power), a SWITCH_SECONDS dip follows, and the new lake's first piece fades in. Nothing
  is cut, and the two lakes never sound together.
- A cue starts the queued piece now if the layer is resting. During a piece it removes the
  rest after that piece, so the next piece follows as soon as this one has faded out. A cue
  that arrives before the first block is held and starts the first piece at once.
- Mute drops the sounding piece at once (`stop`) and cancels any crossover.
- The store holds at most RESIDENT_PIECES pieces: the sounding one and the next one.
- The bonus pieces (`songs.BONUS`, the beta songs reward) join every lake's rotation once
  `Layer.set_bonus` turns them on. Turned on mid-bag, they are shuffled into the rest of the
  current bag, so they are heard within one pass of the lake's pieces.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import audiosynth as synth
from . import songs

F32 = np.float32
MUSIC_DB = -26.0        # a piece's RMS at full music-bus volume (the old motifs averaged -26 dBFS)
FADE_SECONDS = 3.0      # equal-power fade-in and fade-out of a piece on the music bus
SWITCH_SECONDS = 2.0    # silence between the old lake's fade-out and the new lake's first piece
REST_SECONDS = (60.0, 120.0)  # a minute or more: 20-45 s rests sounded 78% of the time (#168)
RESIDENT_PIECES = 2     # the sounding piece and the next one (a crossover holds the new lake's)
SILENT = 1e-4           # linear gain under which a fading piece counts as gone


class Rotation:
    """One lake's playlist in a seeded shuffle.

    Each bag holds every piece of the lake once, and the first piece of a bag never repeats
    the last piece of the bag before it. Rests are drawn from the same seeded stream, so a
    lake's whole sequence is the same on every run.
    """

    def __init__(self, lake: str, bonus: bool = False):
        self._lake = lake
        self._pieces = songs.playlist(lake, bonus)
        self._rng = synth.seed_for(f"rotation:{lake}")
        self._bag: list[songs.Song] = []
        self._last: songs.Song | None = None

    @property
    def pieces(self) -> tuple[songs.Song, ...]:
        """Every piece this rotation draws from: the lake's own, then any bonus pieces."""
        return self._pieces

    def set_bonus(self, bonus: bool) -> None:
        """Add the bonus pieces to this rotation, or take them out.

        Added pieces are shuffled into the bag in progress, each at a seeded place, so they
        come up before the lake's pieces repeat. Removed ones leave the bag at once.
        """
        pieces = songs.playlist(self._lake, bonus)
        if pieces == self._pieces:
            return
        added = [song for song in pieces if song not in self._pieces]
        self._pieces = pieces
        self._bag = [song for song in self._bag if song in pieces]
        if self._bag:
            for song in added:
                self._bag.insert(int(self._rng.integers(len(self._bag) + 1)), song)

    def next(self) -> songs.Song:
        """The next piece in the rotation."""
        if not self._bag:
            bag = list(self._pieces)
            self._rng.shuffle(bag)
            if len(bag) > 1 and bag[0] is self._last:
                bag[0], bag[1] = bag[1], bag[0]
            self._bag = bag
        self._last = self._bag.pop(0)
        return self._last

    def rest(self) -> float:
        """Seconds of silence before the next piece, drawn from REST_SECONDS."""
        return float(self._rng.uniform(*REST_SECONDS))


def resident_bytes(rate: int) -> int:
    """Upper bound on the music held in memory at `rate`: RESIDENT_PIECES of the longest
    piece, as int16 stereo (4 bytes a frame)."""
    return RESIDENT_PIECES * songs.longest_frames(rate) * 4


@dataclass
class _Playlist:
    """A lake's rotation together with the piece it will play next."""

    lake: str
    rotation: Rotation
    queued: songs.Song


class Layer:
    """The music bus's piece player: a state machine over mixed blocks (see the header).

    Args:
        store: The bed store, which supplies `get`, `request` and `keep_songs`.
        rate: Mixer sample rate in Hz; sets how long a block lasts.
    """

    def __init__(self, store, rate: int):
        self._store = store
        self._rate = rate
        self._ref = 10.0 ** (MUSIC_DB / 20.0)
        self._active: _Playlist | None = None  # the lake whose rotation is playing
        self._switch: _Playlist | None = None  # the lake being crossed over to, if any
        self._rest = 0.0                       # silence left before the queued piece may start
        self._cued = False                     # a cue held until the first lake is playing
        self._piece: songs.Song | None = None  # the sounding piece
        self._bed: synth.Bed | None = None
        self._cursor = 0
        self._gain = 0.0
        self._lists: dict[str, _Playlist] = {}  # each lake's queue, kept across visits
        self._bonus = False                     # the beta songs reward: bonus pieces join every lake

    def set_bonus(self, bonus: bool) -> None:
        """Turn the bonus pieces on or off in every lake's rotation, now and on later visits.

        Turning them off also replaces a queued bonus piece with the lake's next piece; one
        already sounding plays to its end.
        """
        bonus = bool(bonus)
        if bonus == self._bonus:
            return
        self._bonus = bonus
        for playlist in self._lists.values():
            playlist.rotation.set_bonus(bonus)
            if not bonus and playlist.queued.bonus:
                playlist.queued = playlist.rotation.next()
        self._retain()

    def cue(self) -> None:
        """Dawn, dusk or a staged story moment: the queued piece starts as soon as it may.

        While resting that is now. While a piece sounds, the rest after it is dropped, so the
        next piece follows as soon as this one has faded out. Before the first block has
        mixed (no lake visited yet) the cue is held and applied to the first rest, so a scene's
        opening beat is not lost to the 60-120 s opening rest.
        """
        if self._active is None:
            self._cued = True
        else:
            self._rest = 0.0

    def stop(self) -> None:
        """Mute: drop the sounding piece at once and cancel any crossover in progress."""
        self._piece = self._bed = None
        self._cursor = 0
        self._gain = 0.0
        self._switch = None
        self._retain()

    def _playlist(self, lake: str) -> _Playlist:
        """The lake's rotation and queued piece: made on its first visit and kept after, so a
        return resumes the bag where it stopped (#168) instead of starting it again."""
        if lake not in self._lists:
            rotation = Rotation(lake, self._bonus)
            self._lists[lake] = _Playlist(lake, rotation, rotation.next())
        return self._lists[lake]

    def advance(self, frames: int, lake: str, wait: bool) -> tuple[np.ndarray | None, list[str]]:
        """Mix one block of `frames` for `lake`.

        Args:
            frames: Block length in frames at the layer's rate.
            lake: The lake the player is on; unknown names are the caller's to map.
            wait: Build a missing piece before returning (offline renders and tests).

        Returns:
            The block as (2, frames) float32, or None when nothing sounds; and the song kinds
            that started in this block, for their captions.
        """
        if self._active is None:
            self._active = self._playlist(lake)
            self._rest = self._active.rotation.rest()  # drawn even when cued: keeps the stream
            if self._cued:
                self._rest = 0.0
                self._cued = False
        elif lake == self._active.lake:
            self._switch = None  # back on the lake that was playing: its piece fades back in
        elif self._piece is None:
            self._active = self._playlist(lake)  # nothing sounds: the new lake starts after a dip
            self._switch = None
            self._rest = SWITCH_SECONDS
        elif self._switch is None or self._switch.lake != lake:
            self._switch = self._playlist(lake)
        dt = frames / self._rate
        out = None
        if self._piece is not None:
            out = self._play(frames, dt)
        else:
            self._rest -= dt
        started: list[str] = []
        if self._piece is None:
            started = self._try_start(wait)
        pending = self._next_up()
        if pending is not None:
            self._store.request(songs.key(pending))  # a render takes seconds: start it now
        self._retain()
        return out, started

    def _play(self, frames: int, dt: float) -> np.ndarray:
        """The sounding piece's next block: ramped toward full level, or toward silence when a
        crossover is under way. The piece ends when it runs out or has faded to silence; a
        crossover then adopts the new lake."""
        fading = self._switch is not None
        g0 = self._gain
        g1 = self._ramp(g0, 0.0 if fading else self._ref, dt)
        out = self._chunk(frames, g0, g1)
        self._gain = g1
        self._cursor += frames
        done = self._cursor >= self._bed.data.shape[1]
        if done or (fading and g1 <= SILENT):
            self._piece = self._bed = None
            self._cursor = 0
            self._gain = 0.0
            if fading:
                self._active, self._switch = self._switch, None
                self._rest = SWITCH_SECONDS
        return out

    def _try_start(self, wait: bool) -> list[str]:
        """Start the queued piece once its rest is over and the piece is built.

        Returns:
            The song key that started, as a list (empty when nothing started).
        """
        key = songs.key(self._active.queued)
        if self._rest > 0.0:
            return []
        bed = self._store.get(key, wait)
        if bed is None:
            return []
        self._start(bed)
        return [key]

    def _start(self, bed: synth.Bed) -> None:
        """Begin the queued piece and queue the next one. Its rest is drawn now and counts from
        the moment this piece ends."""
        self._piece = self._active.queued
        self._bed = bed
        self._cursor = 0
        self._gain = 0.0
        self._active.queued = self._active.rotation.next()
        self._rest = self._active.rotation.rest()

    def _next_up(self) -> songs.Song | None:
        """The piece to hold next: the new lake's during a crossover, else the playing lake's
        queued piece. None before any lake has been visited."""
        playlist = self._switch if self._switch is not None else self._active
        return playlist.queued if playlist is not None else None

    def _retain(self) -> None:
        """Keep only the sounding piece and the next one; during a crossover that is the new
        lake's first piece, and the old lake's queue is released."""
        pending = self._next_up()
        keep = {songs.key(s) for s in (self._piece, pending) if s is not None}
        self._store.keep_songs(keep)

    def _ramp(self, gain: float, target: float, dt: float) -> float:
        """Move `gain` toward `target` over FADE_SECONDS in power, so the level changes evenly."""
        p0, p1 = gain * gain, target * target
        step = self._ref * self._ref * dt / FADE_SECONDS
        return math.sqrt(max(0.0, p0 + max(-step, min(step, p1 - p0))))

    def _chunk(self, frames: int, g0: float, g1: float) -> np.ndarray:
        """The sounding piece's next `frames` samples, with the gain ramped from g0 to g1.

        The bed's `unit` scales it to unit RMS, so a gain of g plays at RMS g. A piece that
        ends mid-block is zero-padded.
        """
        out = np.zeros((2, frames), F32)
        take = min(frames, self._bed.data.shape[1] - self._cursor)
        if take > 0:
            ramp = np.linspace(g0, g1, frames, endpoint=False, dtype=F32)[:take] * F32(self._bed.unit)
            out[:, :take] = self._bed.data[:, self._cursor:self._cursor + take] * ramp
        return out
