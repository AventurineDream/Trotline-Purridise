"""Every one-shot sound the game plays, synthesised from physical sketches (V1-38).

How it fits: `audio` asks `build_cue(kind, rate, variant)` for a finished stereo cue and
keeps the bank `write_cues` builds in a worker process; `soundscape.tone` mixes the same cues
down to mono for the benchmark and captions. Beds (the looping ambience) live in
`audiosynth`, whose primitives (coloured noise, envelopes, reverb) this module builds on.

How the sounds are made:
- **Struck things** (bells, the triangle, coins, wood, ice, the anchor) are modal: a few
  decaying partials at the object's own ratios, each with its own decay, so the highs die
  first as they do in metal and wood.
- **Voices** (loon, gull, raven, frogs, the choir, the whale, the hail horn) are additive
  harmonic sources whose partials are weighted by formant resonances, with a little jitter
  and shimmer, so they read as throats and reeds rather than test tones.
- **Water** is impacts, Minnaert bubbles (a ring whose pitch rises as the bubble closes)
  and shaped noise: the splash of a line going in, the bloop of a float pulled under, the
  spring's bubbles, the drips off a hauled line.
- **Friction** (rope over a gunwale, the halyard in its block, the pull cord) is band
  noise with stick-slip ticks inside it.
- Lake calls sit somewhere around the shore (a fixed pan per variant, the far ear a
  fraction of a millisecond late) with the far shore's echo; UI sounds stay centred and
  nearly dry.

Constraints: deterministic (every cue seeds its generator from its name and variant);
vectorised NumPy only (loops run over partials, strikes and bubbles, never samples);
nothing starts on a step (every cue ramps in over at least `audiosynth.MIN_ATTACK`); each cue
is normalised to its peak in `CUE_PEAK_DB` and its silent tail is trimmed, so the bank stays
small. Cues are int16 (frames, 2), half the memory of float.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import audiosynth as s

F32 = np.float32
TAU = 2.0 * np.pi
TAIL_FLOOR_DB = -56.0  # a cue ends where it stays this far below its peak

# Peak level each cue is normalised to, in dBFS. All sit between -16 and -6 dBFS; the bite is
# the loudest so the ambience never buries it. Lake calls are trimmed a further 12 dB by the
# mixer (audio.NATURE_TRIM), as the beds are.
CUE_PEAK_DB = {
    "bite": -8.0, "splash": -12.0, "sell": -11.0, "click": -15.0, "error": -13.0, "bot": -12.0,
    "loon": -12.0, "gull": -13.0, "frog": -13.0, "twinkle": -14.0,
    "hum": -12.0, "hum_winch": -12.0, "horn": -10.0, "lake_day": -12.0, "cookout": -13.0,
    "legendary": -10.0, "whale_song": -10.0,
    "larch_wind": -12.0, "ice_tick": -14.0, "spring": -13.0, "raven": -13.0, "choir": -12.0,
    "drum_grunt": -12.0,
    "engine_start": -11.0, "engine_stop": -12.0, "anchor_drop": -10.0, "anchor_up": -11.0,
    "sail_up": -12.0, "sail_down": -13.0, "line_pull": -13.0,
}
DEFAULT_PEAK_DB = -14.0
CUE_VARIANTS = {"splash": 4, "loon": 3, "gull": 3, "frog": 4, "twinkle": 3, "ice_tick": 3,
                "spring": 3, "raven": 3, "larch_wind": 2, "line_pull": 2, "drum_grunt": 2}
STROKE_VARIANTS = 6


@dataclass
class Cue:
    """A cue before its room: `dry` is mono (n,) for a centred sound or stereo (2, n), and
    `rt60`/`wet_db` describe the space it sounds in (reverb time, wet level re the dry)."""

    dry: np.ndarray
    rt60: float
    wet_db: float
    damping: float = 0.45


# ---------------------------------------------------------------- building blocks

def _n(seconds: float, rate: int) -> int:
    return max(2, int(round(seconds * rate)))


def _t(n: int, rate: int) -> np.ndarray:
    return np.arange(n, dtype=np.float64) / rate


def _at(dst: np.ndarray, rate: int, start: float, grain: np.ndarray, gain: float = 1.0) -> None:
    """dst[..., start:] += gain * grain, clipped to dst (mono or stereo, either way round)."""
    i = int(round(start * rate))
    n = dst.shape[-1]
    if i >= n:
        return
    g = grain[..., :n - i]
    dst[..., i:i + g.shape[-1]] += F32(gain) * g


def ring(rate: int, seconds: float, modes, rng=None, *, attack: float = s.MIN_ATTACK) -> np.ndarray:
    """A struck object: modes are (Hz, amplitude, decay seconds). Partials above 0.45*rate
    are dropped, so nothing aliases on the 22.05 kHz tier."""
    n = _n(seconds, rate)
    t = _t(n, rate)
    out = np.zeros(n)
    for freq, amp, tau in modes:
        if 20.0 < freq < 0.45 * rate:
            phase = rng.uniform(0.0, TAU) if rng is not None else 0.0
            out += amp * np.sin(TAU * freq * t + phase) * np.exp(-t / tau)
    return (out * s.fade(n, rate, attack, min(0.03, 0.2 * seconds))).astype(F32)


def hiss(rng, rate: int, seconds: float, shape) -> np.ndarray:
    """Unit-RMS noise `seconds` long with magnitude response `shape(f)`."""
    n = _n(seconds, rate)
    return s.noise(rng, s.next_fast(n), rate, shape)[:n]


def wobble(rng, n: int, rate: int, hz: float) -> np.ndarray:
    """A smooth zero-mean, unit-RMS random curve whose changes are slower than `hz`."""
    return s.noise(rng, s.next_fast(n), rate, lambda f: np.exp(-((f / hz) ** 2)), lowcut=0.0)[:n].astype(np.float64)


def burst(n: int, rate: int, attack: float, tau: float) -> np.ndarray:
    """Raised-cosine attack into an exponential decay (float64)."""
    return s.envelope(n, rate, attack, tau, release=min(0.01, 0.5 * n / rate)).astype(np.float64)


def swell(n: int, rate: int, rise: float, fall: float) -> np.ndarray:
    """Raised-cosine rise, hold, raised-cosine fall (float64)."""
    return s.fade(n, rate, rise, fall).astype(np.float64)


def filtered(x: np.ndarray, rate: int, shape) -> np.ndarray:
    """`x` through the zero-phase magnitude response `shape(f)`."""
    size = s.next_fast(len(x) + 256)
    f = np.fft.rfftfreq(size, 1.0 / rate)
    f[0] = 1.0
    return np.fft.irfft(np.fft.rfft(x, size) * shape(f), size)[:len(x)]


def resonate(x: np.ndarray, rate: int, modes, tail: float = 0.0) -> np.ndarray:
    """`x` through parallel two-pole resonators (Hz, Q, gain), each unity gain at its centre.

    The analogue band-pass response is causal, so a resonance rings on after its input as a
    body does; `tail` seconds are appended for it to ring into.
    """
    n = len(x) + int(tail * rate)
    size = s.next_fast(n + 256)
    f = np.fft.rfftfreq(size, 1.0 / rate)
    f[0] = 1e-3
    response = np.zeros(f.size, np.complex128)
    for fc, q, gain in modes:
        if fc < 0.45 * rate:
            r = f / fc
            response += gain / (1.0 + 1j * q * (r - 1.0 / r))
    return np.fft.irfft(np.fft.rfft(x, size) * response, size)[:n]


def formant_gain(f: np.ndarray, table) -> np.ndarray:
    """Magnitude of parallel resonances (Hz, bandwidth Hz, gain) at frequencies `f`."""
    out = np.zeros_like(f, dtype=np.float64)
    for fc, bw, gain in table:
        q = fc / bw
        r = f / fc
        out += gain / np.sqrt(1.0 + (q * (r - 1.0 / r)) ** 2)
    return out


def sing(rate: int, f0: np.ndarray, table, *, kmax: int = 40, tilt: float = 1.0,
         floor: float = 0.0) -> np.ndarray:
    """A harmonic voice on the pitch curve `f0` (Hz per sample), each harmonic weighted by the
    formant `table` at its own frequency and by 1/k**tilt. `floor` adds that much of every
    harmonic regardless of the formants (a buzzier source)."""
    f0 = np.asarray(f0, np.float64)
    phase = np.cumsum(f0) * (TAU / rate)
    out = np.zeros(len(f0))
    limit = 0.45 * rate
    # A voice that holds its pitch keeps each harmonic's weight: one number, not a curve.
    steady = float(f0.max()) < 1.04 * float(f0.min())
    centre = float(f0.mean())
    for k in range(1, kmax + 1):
        fk = k * (centre if steady else f0)
        if float(np.min(fk)) >= limit:
            break
        amp = (formant_gain(np.asarray(fk, np.float64), table) + floor) / k ** tilt
        amp = amp * np.clip((limit - fk) / (0.05 * rate), 0.0, 1.0)  # fade harmonics out near Nyquist
        out += amp * np.sin(k * phase)
    return out


def bubble(rate: int, rng, f0: float, tau: float, rise: float | None = None) -> np.ndarray:
    """A Minnaert bubble: a ring whose pitch rises as it closes (float64)."""
    n = _n(min(0.25, 6.0 * tau + 0.01), rate)
    t = _t(n, rate)
    rise = rng.uniform(0.15, 0.4) if rise is None else rise
    f = f0 * (1.0 + rise * (1.0 - np.exp(-t / (2.0 * tau))))
    return np.sin(np.cumsum(f) * TAU / rate) * burst(n, rate, 0.0015, tau)


def pan(mono: np.ndarray, rate: int, p: float) -> np.ndarray:
    """Mono to stereo at pan `p` (-1 left .. +1 right), the far ear up to 0.35 ms late."""
    left, right = s.pan_gains(p)
    lag = int(abs(p) * 0.00035 * rate)
    out = np.zeros((2, len(mono) + lag))
    out[0, (lag if p > 0 else 0):][:len(mono)] += left * mono
    out[1, (lag if p < 0 else 0):][:len(mono)] += right * mono
    return out


def shore_echo(stereo: np.ndarray, rate: int, delay: float, gain: float, fc: float = 1600.0) -> np.ndarray:
    """Append the far shore's answer: the call again, later, duller and from the other side."""
    lag = int(delay * rate)
    out = np.zeros((2, stereo.shape[1] + lag))
    out[:, :stereo.shape[1]] += stereo
    dull = np.stack([filtered(ch, rate, lambda f: s.lowpass(f, fc, 2)) for ch in stereo])
    out[0, lag:] += gain * 0.8 * dull[1]
    out[1, lag:] += gain * 0.8 * dull[0]
    return out


def rasp(rng, rate: int, seconds: float, lo: float, hi: float, *, grain: float = 45.0,
         rise: float = 0.0) -> np.ndarray:
    """Friction: band noise between lo and hi Hz with stick-slip ticks inside it at about
    `grain` Hz (rope on wood, a sheave squealing). `rise` lifts the band over the sound."""
    n = _n(seconds, rate)
    centre = np.sqrt(lo * hi)
    width = max(0.4, np.log2(hi / lo) / 2.5)
    body = hiss(rng, rate, seconds, lambda f: s.bump(f, centre, width) * s.highpass(f, lo * 0.6, 2))
    if rise:
        bright = hiss(rng, rate, seconds, lambda f: s.bump(f, centre * (1 + rise), width))
        mix = np.linspace(0.0, 1.0, n)
        body = body * (1 - mix) + bright * mix
    t = _t(n, rate)
    jitter = np.cumsum(grain * (1.0 + 0.35 * wobble(rng, n, rate, 6.0))) / rate
    ticks = np.maximum(0.0, np.sin(TAU * jitter)) ** 6
    return body * (0.45 + 0.55 * ticks) * (0.8 + 0.2 * np.sin(TAU * 3.1 * t))


def thump(rng, rate: int, seconds: float, fc: float, q: float = 3.0) -> np.ndarray:
    """A soft low knock (a body bumping wood, an exhaust pop): a click through a resonance."""
    n = _n(seconds, rate)
    kick = np.zeros(n)
    k = max(2, int(0.002 * rate))
    kick[:k] = np.hanning(2 * k)[:k][::-1] * rng.uniform(0.8, 1.2)
    return resonate(kick, rate, ((fc, q, 1.0), (fc * 2.3, q * 1.5, 0.35)))[:n] * burst(n, rate, 0.001, seconds / 3)


# ---------------------------------------------------------------- water

def plop(rate: int, rng, size: float = 1.0, seconds: float = 0.75) -> np.ndarray:
    """Something dropping into the lake: the slap of the impact, the crown's hiss, the deep
    bloop of the cavity closing and droplets falling back. `size` 0.5 (a sinker) .. 2 (an anchor)."""
    n = _n(seconds, rate)
    out = np.zeros(n)
    slap = hiss(rng, rate, 0.05, lambda f: s.highpass(f, 300, 2) * s.bump(f, 1500 / size ** 0.3, 1.2)
                * s.lowpass(f, 6000, 2))
    _at(out, rate, 0.0, slap * burst(len(slap), rate, 0.002, 0.008 * size ** 0.5), 0.8)
    crown = hiss(rng, rate, 0.25 * size ** 0.5, lambda f: s.highpass(f, 500, 2) * s.bump(f, 1500, 1.3))
    _at(out, rate, 0.004, crown * burst(len(crown), rate, 0.006, 0.035 * size), 0.55)
    _at(out, rate, 0.025 * size ** 0.5, bubble(rate, rng, 330.0 / size, 0.03 * size ** 0.6, rise=0.6), 0.75)
    for _ in range(int(6 + 6 * size)):
        start = rng.uniform(0.07, 0.42) * size ** 0.4
        grain = bubble(rate, rng, rng.uniform(900, 2700), rng.uniform(0.006, 0.016))
        _at(out, rate, start, grain, rng.uniform(0.08, 0.3) * np.exp(-start * 3))
    return out


def drips(rng, rate: int, seconds: float, count: int, start: float = 0.0, level: float = 0.2) -> np.ndarray:
    """Water running and dripping off something lifted out of the lake."""
    n = _n(seconds, rate)
    out = np.zeros(n)
    for _ in range(count):
        at = start + rng.uniform(0.0, max(0.01, seconds - start - 0.1))
        _at(out, rate, at, bubble(rate, rng, rng.uniform(1100, 3200), rng.uniform(0.006, 0.018)),
            level * rng.uniform(0.4, 1.0))
    return out


# ---------------------------------------------------------------- fishing and the shop

def pluck(rate: int, f0: float, seconds: float, *, position: float = 0.17, tau: float = 0.4,
          drop: float = 0.0, stretch: float = 0.0004) -> np.ndarray:
    """A plucked string: harmonics shaped by where it was plucked, the highs dying first, a
    touch of stiffness, and (for a line pulled taut and let go) a pitch that settles `drop`."""
    n = _n(seconds, rate)
    t = _t(n, rate)
    f = f0 * (1.0 + drop * np.exp(-t / 0.04))
    phase = np.cumsum(f) * TAU / rate
    out = np.zeros(n)
    for k in range(1, 32):
        if k * f0 * (1 + stretch * k * k) > 0.45 * rate:
            break
        amp = abs(np.sin(k * np.pi * position)) / k
        out += amp * np.sin(k * phase * (1.0 + stretch * k * k)) * np.exp(-t * (1.0 + 0.02 * k * k) / tau)
    return out * s.fade(n, rate, 0.0015, 0.03)


def _bite(rate, rng, variant):
    """A fish takes the bait: the float yanked under, the line twanging taut and the little
    bell on the line jingling."""
    n = _n(1.15, rate)
    out = np.zeros(n)
    _at(out, rate, 0.0, plop(rate, rng, 0.7, 0.6), 0.8)
    _at(out, rate, 0.03, pluck(rate, 349.2, 0.9, position=0.11, tau=0.32, drop=0.035), 0.55)
    bell = ((2637.0, 1.0, 0.45), (2637.0 * 2.76, 0.22, 0.1), (2649.0, 0.6, 0.45))
    for i, start in enumerate((0.06, 0.15, 0.21)):
        _at(out, rate, start, ring(rate, 0.8, bell, rng), (0.42, 0.3, 0.22)[i])
    return Cue(out, 0.7, -15.0)


def _splash(rate, rng, variant):
    """A line going in: weights, hooks and bait under in one splash."""
    size = (0.7, 0.85, 1.0, 1.2)[variant % 4]
    return Cue(plop(rate, rng, size, 0.8), 0.6, -15.0)


def coin(rate: int, rng, base: float) -> np.ndarray:
    """One coin dropped into a tin: two or three quick bounces of a stiff metal disc."""
    modes = [(base * r, a, tau) for r, a, tau in ((1.0, 1.0, 0.09), (1.59, 0.7, 0.07), (2.14, 0.45, 0.05),
                                                  (2.65, 0.35, 0.035), (3.42, 0.2, 0.025))]
    out = np.zeros(_n(0.45, rate))
    t, gap, amp = 0.0, rng.uniform(0.05, 0.08), 1.0
    for _ in range(int(rng.integers(2, 4))):
        _at(out, rate, t, ring(rate, 0.3, modes, rng), amp)
        t += gap
        gap *= 0.62
        amp *= 0.5
    return out


def _sell(rate, rng, variant):
    """Sold: coins chinking into the till, then its bright two-note bell."""
    n = _n(1.1, rate)
    out = np.zeros(n)
    for i in range(4):
        _at(out, rate, 0.025 * i + rng.uniform(0, 0.02), coin(rate, rng, rng.uniform(2600, 3600)), 0.45)
    bell = lambda f: ring(rate, 0.8, ((f, 1.0, 0.5), (2.0 * f, 0.22, 0.25), (3.0 * f, 0.08, 0.12), (f * 1.003, 0.5, 0.5)), rng)  # noqa: E731
    _at(out, rate, 0.17, bell(1318.5), 0.7)
    _at(out, rate, 0.27, bell(1760.0), 0.85)
    return Cue(out, 0.5, -16.0)


def _click(rate, rng, variant):
    """A soft wooden tick, like a well-made switch."""
    n = _n(0.09, rate)
    out = ring(rate, 0.09, ((1850.0, 1.0, 0.010), (4100.0, 0.35, 0.005), (960.0, 0.45, 0.018)), rng)
    tick = hiss(rng, rate, 0.004, lambda f: s.bump(f, 3200, 1.0))
    _at(out, rate, 0.0, tick * burst(len(tick), rate, 0.0008, 0.0012), 0.25)
    return Cue(out[:n], 0.25, -24.0)


def wood(rate: int, rng, f: float, seconds: float = 0.35, tau: float = 0.07) -> np.ndarray:
    """A small marimba bar: the fundamental, its tuned fourth partial and a hollow body."""
    return ring(rate, seconds, ((f, 1.0, tau), (4.0 * f, 0.22, tau * 0.25), (9.9 * f, 0.05, tau * 0.12),
                                (f * 0.5, 0.15, tau * 0.6)), rng)


def _error(rate, rng, variant):
    """A soft wooden "bonk-bonk" falling a third: it tells, it never scolds."""
    n = _n(0.5, rate)
    out = np.zeros(n)
    _at(out, rate, 0.0, wood(rate, rng, 392.0), 1.0)
    _at(out, rate, 0.13, wood(rate, rng, 329.6, tau=0.09), 0.9)
    return Cue(out, 0.35, -20.0)


def _bot(rate, rng, variant):
    """Bot's generic two-note blip (his shell chimes replace it in play)."""
    n = _n(0.45, rate)
    out = np.zeros(n)
    for start, f in ((0.0, 880.0), (0.08, 1318.5)):
        m = _n(0.3, rate)
        t = _t(m, rate)
        curve = f * (1.0 + 0.03 * np.exp(-t / 0.02))
        tone = np.sin(np.cumsum(curve) * TAU / rate + 0.6 * np.sin(TAU * 2.0 * f * t) * np.exp(-t / 0.03))
        _at(out, rate, start, tone * burst(m, rate, 0.004, 0.07))
    return Cue(out, 0.4, -18.0)


# ---------------------------------------------------------------- lake calls

def _loon(rate, rng, variant):
    """The common loon across the lake: a long rising wail (or its tremolo laugh), the far
    shore answering, a big quiet reverb."""
    lift = rng.uniform(0.95, 1.05)
    table = ((1000.0, 700.0, 1.0), (2200.0, 900.0, 0.25))
    if variant % 3 == 1:
        # Tremolo: rapid, wavering pulses on a rising-falling line.
        n = _n(1.5, rate)
        t = _t(n, rate)
        line = np.interp(t, (0, 0.3, 1.0, 1.5), (760, 900, 880, 780)) * lift
        rate_hz = 10.5 + 0.8 * np.sin(TAU * 0.6 * t)
        pulses = np.cumsum(rate_hz) / rate
        f0 = line * (1.0 + 0.06 * np.sin(TAU * pulses))
        amp = (0.35 + 0.65 * np.sin(np.pi * (pulses % 1.0)) ** 2) * swell(n, rate, 0.08, 0.25)
    else:
        n = _n(2.9 if variant % 3 == 0 else 3.3, rate)
        t = _t(n, rate)
        if variant % 3 == 0:
            points = ((0, 560), (0.25, 600), (0.55, 920), (1.6, 905), (2.2, 790), (2.9, 760))
        else:
            points = ((0, 600), (0.3, 650), (0.6, 960), (1.3, 950), (1.55, 1180), (2.4, 1150), (2.9, 900), (3.3, 880))
        f0 = np.interp(t, [p[0] for p in points], [p[1] for p in points]) * lift
        f0 *= 1.0 + 0.007 * np.sin(TAU * 5.2 * t) * np.clip((t - 0.9) * 2, 0, 1)
        amp = swell(n, rate, 0.18, 0.5)
    f0 *= 1.0 + 0.002 * wobble(rng, n, rate, 8.0)
    voice = sing(rate, f0, table, kmax=6, tilt=1.6) * amp
    breath = hiss(rng, rate, n / rate, lambda f: s.bump(f, 1100, 0.6)) * amp * 0.03
    stereo = pan(voice + breath, rate, (-0.55, 0.5, -0.15)[variant % 3])
    return Cue(shore_echo(stereo, rate, rng.uniform(0.55, 0.8), 0.3, 1300.0), 2.6, -6.0, 0.35)


def gull_call(rate: int, rng, length: float, top: float, fall: float) -> np.ndarray:
    """One herring-gull "kyow": a throaty, nasal cry that jumps up and falls away."""
    n = _n(length, rate)
    t = _t(n, rate)
    f0 = np.interp(t / length, (0, 0.15, 1.0), (top * 0.82, top, top * fall))
    f0 *= 1.0 + 0.012 * wobble(rng, n, rate, 40.0)
    table = ((1900.0, 700.0, 1.0), (3100.0, 900.0, 0.6), (850.0, 400.0, 0.3))
    voice = sing(rate, f0, table, kmax=12, tilt=0.6)
    rough = 1.0 + 0.3 * np.sin(TAU * np.cumsum(70 + 12 * wobble(rng, n, rate, 15.0)) / rate)
    return voice * rough * swell(n, rate, 0.015, 0.07)


def _gull(rate, rng, variant):
    """A herring gull: two "kyow"s, a laughing run, or one long cry."""
    n = _n(1.3, rate)
    out = np.zeros(n)
    if variant % 3 == 0:
        for start in (0.0, 0.33):
            _at(out, rate, start, gull_call(rate, rng, 0.26, rng.uniform(1050, 1150), 0.66))
    elif variant % 3 == 1:
        for i in range(5):
            _at(out, rate, 0.17 * i, gull_call(rate, rng, 0.12, rng.uniform(950, 1050) * (1 - 0.03 * i), 0.8),
                1.0 - 0.1 * i)
    else:
        _at(out, rate, 0.0, gull_call(rate, rng, 0.5, 1200.0, 0.55))
    stereo = pan(out, rate, (0.45, -0.6, 0.15)[variant % 3])
    return Cue(shore_echo(stereo, rate, rng.uniform(0.4, 0.6), 0.22, 1800.0), 1.5, -9.0)


def croak(rate: int, rng, f0: float, length: float, table, *, drop: float = 0.1,
          rough_hz: float = 0.0, decay: float | None = None) -> np.ndarray:
    """A frog's call: a pulsed throat through its resonating sac, the pitch sagging."""
    n = _n(length, rate)
    t = _t(n, rate)
    curve = f0 * (1.0 + drop * (1.0 - t / length) - drop / 2) * (1.0 + 0.01 * wobble(rng, n, rate, 30.0))
    voice = sing(rate, curve, table, kmax=24, tilt=0.4, floor=0.05)
    if rough_hz:
        voice *= 0.55 + 0.45 * np.sin(TAU * rough_hz * t) ** 2
    env = burst(n, rate, 0.006, decay) if decay else swell(n, rate, 0.03, 0.12)
    return voice * env


def _frog(rate, rng, variant):
    """Frogs at the margin: a green frog's banjo "gunk" (once or twice), a bullfrog's deep
    "rumm", or a trio of spring peepers."""
    n = _n(1.1, rate)
    out = np.zeros(n)
    gunk = ((300.0, 140.0, 0.6), (720.0, 220.0, 1.0), (1500.0, 400.0, 0.3))
    kind = variant % 4
    if kind in (0, 1):
        for i in range(1 + kind):
            _at(out, rate, 0.3 * i, croak(rate, rng, rng.uniform(170, 210), 0.2, gunk, drop=0.12, decay=0.05),
                1.0 - 0.2 * i)
    elif kind == 2:
        rumm = ((210.0, 90.0, 1.0), (460.0, 160.0, 0.5), (900.0, 300.0, 0.1))
        _at(out, rate, 0.0, croak(rate, rng, rng.uniform(95, 112), 0.65, rumm, drop=0.06, rough_hz=19.0))
    else:
        for i in range(3):
            m = _n(0.07, rate)
            f = rng.uniform(2650, 2900)
            peep = np.sin(np.cumsum(np.linspace(f * 0.9, f * 1.07, m)) * TAU / rate) * swell(m, rate, 0.008, 0.02)
            _at(out, rate, 0.28 * i + (rng.uniform(0, 0.08) if i else 0.0), peep, rng.uniform(0.3, 0.6))
    return Cue(pan(out, rate, (-0.4, 0.6, -0.75, 0.3)[kind]), 0.9, -8.0)


def glass(rate: int, rng, f: float, seconds: float = 1.6) -> np.ndarray:
    """A small glass bell: nearly harmonic partials and a slightly detuned twin that makes it
    shimmer."""
    return ring(rate, seconds, ((f, 1.0, 0.9), (f * 1.0016, 0.55, 0.9), (2.01 * f, 0.16, 0.4),
                                (3.98 * f, 0.05, 0.18)), rng, attack=0.006)


def _twinkle(rate, rng, variant):
    """Starlight on the Lagoon: a falling or rising run of glass bells across the sky."""
    notes = ((1568.0, 2093.0, 2637.0, 3136.0), (2349.0, 1760.0, 2093.0, 2637.0),
             (3136.0, 2637.0, 2093.0, 1568.0))[variant % 3]
    n = _n(2.2, rate)
    out = np.zeros((2, n + 64))
    for i, f in enumerate(notes):
        bell = pan(glass(rate, rng, f), rate, -0.7 + 0.45 * i)
        _at(out, rate, 0.1 * i + rng.uniform(0, 0.025), bell, 0.9 - 0.12 * i)
    return Cue(out, 2.8, -3.0, 0.5)


def _larch_wind(rate, rng, variant):
    """A gust through the larches: needles hushing as it builds, a few faint whistles at its
    height, crossing the boat from one side to the other."""
    seconds = 3.2
    n = _n(seconds, rate)
    t = _t(n, rate)
    gust = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 1.6 * (1.0 + 0.25 * wobble(rng, n, rate, 2.5))
    needles = hiss(rng, rate, seconds, lambda f: s.highpass(f, 500, 2) * s.bump(f, 2600, 1.1) * s.lowpass(f, 8000, 2))
    body = hiss(rng, rate, seconds, lambda f: s.highpass(f, 120, 2) * s.bump(f, 500, 1.0))
    sound = (needles * (0.55 + 0.45 * gust) + 0.5 * body) * gust
    for _ in range(3):
        fc = rng.uniform(1100, 2500)
        tone = hiss(rng, rate, seconds, lambda f, c=fc: s.bump(f, c, 0.025))
        sound += 0.35 * tone * gust ** 3
    direction = 1 if variant % 2 else -1
    lag = int(0.35 * rate)
    out = np.zeros((2, n + lag))
    out[0 if direction > 0 else 1, :n] += sound * 0.8
    out[1 if direction > 0 else 0, lag:] += sound * 0.8
    return Cue(out, 1.2, -12.0)


def _ice_tick(rate, rng, variant):
    """Shore ice on a cold hour: glassy ticks, a singing "pew" as a crack runs across the
    sheet, or a creak and a tick."""
    n = _n(0.8, rate)
    out = np.zeros(n)
    kind = variant % 3
    if kind in (0, 2):
        for i in range(int(rng.integers(2, 5))):
            f = rng.uniform(2600, 4800)
            tink = ring(rate, 0.25, ((f, 1.0, 0.04), (f * 2.42, 0.3, 0.015), (f * 0.61, 0.2, 0.03)), rng)
            _at(out, rate, 0.02 + i * rng.uniform(0.05, 0.12), tink, rng.uniform(0.5, 1.0))
    if kind == 1:
        m = _n(0.35, rate)
        t = _t(m, rate)
        f = 650.0 + 4200.0 * np.exp(-t / 0.035)
        zing = np.sin(np.cumsum(f) * TAU / rate) * burst(m, rate, 0.002, 0.07)
        _at(out, rate, 0.0, zing, 1.0)
        _at(out, rate, 0.0, ring(rate, 0.2, ((3900.0, 0.5, 0.02), (5100.0, 0.3, 0.01)), rng))
    if kind == 2:
        creak = rasp(rng, rate, 0.3, 180, 900, grain=55.0) * swell(_n(0.3, rate), rate, 0.03, 0.15)
        _at(out, rate, 0.2, creak, 0.6)
    return Cue(pan(out, rate, (-0.3, 0.55, 0.0)[kind]), 1.8, -5.0, 0.6)


def _spring(rate, rng, variant):
    """The caldera's hot spring: a cluster of deep bubbles breaking the surface."""
    seconds = (0.9, 1.1, 0.7)[variant % 3]
    n = _n(seconds + 0.3, rate)
    out = np.zeros(n)
    t = 0.0
    while t < seconds:
        size = rng.uniform(0.6, 1.6)
        _at(out, rate, t, bubble(rate, rng, 200.0 / size, 0.028 * size, rise=rng.uniform(0.2, 0.5)),
            rng.uniform(0.4, 1.0))
        t += rng.gamma(2.0, 0.05)
    gurgle = hiss(rng, rate, n / rate, lambda f: s.bump(f, 380, 0.7)) * 0.06
    out += gurgle * swell(n, rate, 0.1, 0.3)
    return Cue(pan(out, rate, (0.2, -0.25, 0.4)[variant % 3]), 1.0, -8.0)


def _drum_grunt(rate, rng, variant):
    """A freshwater drum under the boat (expansion C1): the muscles on its swim bladder knock
    two dozen times a second, a low purr of thumps that swells and fades, dulled by the water
    and the hull it comes up through."""
    seconds = (0.62, 0.85)[variant % 2]
    pulse = rng.uniform(22.0, 28.0)
    n = _n(seconds + 0.25, rate)
    out = np.zeros(n)
    count = int(seconds * pulse)
    fc = rng.uniform(150.0, 190.0)
    for i in range(count):
        level = np.sin(np.pi * (i + 0.5) / count) ** 0.7  # in and out, loudest in the middle
        knock = thump(rng, rate, 0.09, fc * rng.uniform(0.96, 1.04), q=4.0)
        _at(out, rate, i / pulse + rng.uniform(0.0, 0.002), knock, level * rng.uniform(0.8, 1.0))
    hull = resonate(out, rate, ((fc * 0.5, 2.5, 0.5), (fc * 1.9, 5.0, 0.25)))
    out = filtered(out + 0.4 * hull[:n], rate, lambda f: s.lowpass(f, 700.0, 2))
    return Cue(pan(out, rate, (0.1, -0.15)[variant % 2]), 0.35, -14.0)


def raven_croak(rate: int, rng, f0: float, length: float) -> np.ndarray:
    """A raven's hoarse "kraa": a rough, jittery voice through a hollow throat."""
    n = _n(length, rate)
    t = _t(n, rate)
    curve = f0 * np.interp(t / length, (0, 0.3, 1), (0.92, 1.04, 0.86))
    curve *= 1.0 + 0.05 * wobble(rng, n, rate, 90.0)
    table = ((950.0, 320.0, 1.0), (1500.0, 380.0, 0.7), (2500.0, 600.0, 0.3))
    voice = sing(rate, curve, table, kmax=14, tilt=0.5, floor=0.04)
    # Period doubling under the voice is what makes a croak hoarse rather than sung.
    voice += 0.4 * sing(rate, curve * 0.5, table, kmax=20, tilt=0.5) * (0.5 + 0.5 * np.abs(wobble(rng, n, rate, 25.0)))
    voice *= 0.6 + 0.4 * np.abs(wobble(rng, n, rate, 70.0))
    breath = hiss(rng, rate, length, lambda f: s.bump(f, 1300, 0.9)) * 0.25
    return (voice + breath * np.abs(voice).max() * 0.3) * swell(n, rate, 0.018, 0.06)


def _raven(rate, rng, variant):
    """A raven over the caldera: a double "kraa", a deep croak and a wooden knock, or three
    quick croaks."""
    n = _n(1.2, rate)
    out = np.zeros(n)
    kind = variant % 3
    if kind == 0:
        for start in (0.0, 0.36):
            _at(out, rate, start, raven_croak(rate, rng, rng.uniform(400, 450), 0.26))
    elif kind == 1:
        _at(out, rate, 0.0, raven_croak(rate, rng, 330.0, 0.34))
        for i in range(2):
            _at(out, rate, 0.5 + 0.11 * i, wood(rate, rng, 1150.0, 0.2, 0.025), 0.8)
    else:
        for i in range(3):
            _at(out, rate, 0.2 * i, raven_croak(rate, rng, rng.uniform(430, 480), 0.14), 1.0 - 0.15 * i)
    stereo = pan(out, rate, (0.5, -0.45, 0.25)[kind])
    return Cue(shore_echo(stereo, rate, 0.38, 0.25, 1500.0), 1.6, -8.0)


def _choir(rate, rng, variant):
    """A soft choir in the stars: an open-fifth "ah", each part two voices slightly apart,
    swelling in and out."""
    seconds = 4.4
    n = _n(seconds, rate)
    t = _t(n, rate)
    ah = ((700.0, 110.0, 1.0), (1220.0, 130.0, 0.5), (2600.0, 170.0, 0.25), (3300.0, 260.0, 0.12))
    out = np.zeros((2, n + 64))
    parts = (220.0, 329.63, 440.0, 659.26)
    for i, f in enumerate(parts):
        for j, cents in enumerate((-7.0, 6.0)):
            vib = 1.0 + 0.006 * np.sin(TAU * (5.0 + 0.4 * i + 0.3 * j) * t + rng.uniform(0, TAU))
            curve = f * 2 ** (cents / 1200) * vib * (1.0 + 0.002 * wobble(rng, n, rate, 3.0))
            voice = sing(rate, curve, ah, kmax=24, tilt=1.2)
            entry = 0.25 * i + 0.1 * j
            env = swell(n, rate, 1.3, 1.6) * (np.clip((t - entry) / 0.8, 0, 1) if entry else 1.0)
            _at(out, rate, 0.0, pan(voice * env, rate, -0.6 + 0.4 * i + 0.15 * j), 1.0 / (1 + 0.35 * i))
    breath = resonate(hiss(rng, rate, seconds, lambda f: s.highpass(f, 300, 2)), rate,
                      ((700.0, 6.0, 1.0), (1220.0, 9.0, 0.6), (2600.0, 15.0, 0.3)))[:n]
    out[:, :n] += 0.04 * breath * swell(n, rate, 1.3, 1.6)
    _at(out, rate, 0.0, pan(glass(rate, rng, 880.0, 2.0), rate, 0.2), 0.12)  # a star rings them in
    return Cue(out, 3.2, -3.0, 0.5)


# ---------------------------------------------------------------- story and calendar

def bowed(rate: int, f0: np.ndarray, *, bright: float = 1.0) -> np.ndarray:
    """A bowed or wind-sung string: a sawtooth-like series with an odd-harmonic lean."""
    table = ((250.0, 200.0, 1.0), (700.0, 500.0, 0.5 * bright), (1800.0, 900.0, 0.2 * bright))
    return sing(rate, f0, table, kmax=30, tilt=1.1, floor=0.08)


def _hum(rate, rng, variant, winch=False):
    """A legendary on the line: the taut line singing in the current, swelling and fading.
    By hand it wavers; on the Zero-G Winch it holds steady over the ratchet's ticking."""
    seconds = 2.2
    n = _n(seconds, rate)
    t = _t(n, rate)
    base = 130.81 if winch else 110.0
    if winch:
        f0 = base * (1.0 + 0.0015 * np.sin(TAU * 0.7 * t))
    else:
        f0 = base * (1.0 + 0.012 * wobble(rng, n, rate, 3.0) + 0.004 * np.sin(TAU * 5.3 * t))
    env = np.sin(np.pi * t / seconds) ** 2
    out = bowed(rate, f0) * env
    out += 0.6 * np.sin(np.cumsum(f0 * 0.5) * TAU / rate) * env  # the line's deep undertone
    bow = hiss(rng, rate, seconds, lambda f: s.bump(f, 1400, 0.8)) * env * 0.12
    out = out / (np.abs(out).max() + 1e-9) + bow
    if winch:
        clicks = np.zeros(n)
        for i in range(int(seconds * 9)):
            tick = ring(rate, 0.04, ((3400.0, 1.0, 0.006), (5200.0, 0.4, 0.003), (1700.0, 0.3, 0.008)), rng)
            _at(clicks, rate, i / 9.0 + rng.uniform(0, 0.006), tick, 0.18)
        out += clicks + 0.05 * np.sin(TAU * 7 * base * t) * env
    return Cue(out, 1.0, -12.0)


def _horn(rate, rng, variant):
    """The hail horn: two reedy toots, the second lower, and the lake sending them back."""
    n = _n(1.1, rate)
    out = np.zeros(n)
    table = ((620.0, 260.0, 1.0), (1500.0, 500.0, 0.55), (2800.0, 900.0, 0.2))
    for start, length, f in ((0.0, 0.33, 233.08), (0.43, 0.5, 207.65)):
        m = _n(length, rate)
        u = _t(m, rate)
        curve = f * (1.0 - 0.035 * np.exp(-u / 0.025)) * (1.0 + 0.002 * wobble(rng, m, rate, 12.0))
        toot = sing(rate, curve, table, kmax=30, tilt=0.7, floor=0.03)
        breath = hiss(rng, rate, length, lambda fr: s.bump(fr, 1800, 0.8)) * 0.04
        _at(out, rate, start, (toot / (np.abs(toot).max() + 1e-9) + breath) * swell(m, rate, 0.022, 0.06))
    stereo = pan(out, rate, 0.0)
    return Cue(shore_echo(stereo, rate, 0.62, 0.28, 1200.0), 1.6, -10.0)


def handbell(rate: int, rng, f: float, seconds: float = 2.0) -> np.ndarray:
    """A tuned handbell: the strike note, its twelfth, the bright upper modes and a slightly
    split fundamental that beats slowly, plus the clapper's tick."""
    out = ring(rate, seconds, ((f, 1.0, 1.1), (f * 1.0018, 0.6, 1.1), (3.0 * f, 0.4, 0.45),
                               (5.43 * f, 0.14, 0.18), (8.8 * f, 0.05, 0.08), (0.5 * f, 0.06, 0.6)), rng)
    tick = hiss(rng, rate, 0.006, lambda fr: s.bump(fr, 6000, 0.8))
    _at(out, rate, 0.0, tick * burst(len(tick), rate, 0.0008, 0.0015), 0.3)
    return out


def _lake_day(rate, rng, variant):
    """A Lake Day: a handbell swung three times down at the landing."""
    n = _n(2.7, rate)  # the third swing rings 1.8 s from 0.84 s
    out = np.zeros(n)
    for i, start in enumerate((0.0, 0.42, 0.84)):
        _at(out, rate, start, handbell(rate, rng, 1318.5, 1.8), (1.0, 0.85, 0.95)[i])
    return Cue(pan(out, rate, -0.2), 1.8, -9.0)


def _cookout(rate, rng, variant):
    """The cookout's dinner triangle: the beater rattled round inside it, then the ring."""
    seconds = 2.3
    n = _n(seconds, rate)
    out = np.zeros(n)
    base = 1185.0
    ratios = (1.0, 2.31, 3.86, 5.27, 6.62, 8.1, 9.43)
    t = 0.0
    for i in range(14):
        side = i % 2
        modes = [(base * r * rng.uniform(0.998, 1.002), (0.9 if (k % 2 == side) else 0.5) / (1 + 0.25 * k),
                  1.6 / (1 + 0.35 * k)) for k, r in enumerate(ratios)]
        _at(out, rate, t, ring(rate, seconds - t, modes, rng, attack=0.0015), 0.55 if i else 0.8)
        t += 0.075 if i < 12 else 0.16
    return Cue(pan(out, rate, 0.3), 1.6, -10.0)


def _legendary(rate, rng, variant):
    """A legendary's name: a warm low chord that opens like a curtain, a bright star of a
    note at its height, and a soft floor beneath."""
    seconds = 2.8
    n = _n(seconds, rate)
    t = _t(n, rate)
    opening = 350.0 + 2600.0 * np.clip(t / 1.8, 0, 1) ** 1.5
    # Each voice takes the envelope before it is panned, so the delayed ear's tail past n
    # is already faded (an envelope laid on afterwards left it at full scale: a click).
    env = np.sin(np.pi * np.minimum(1.0, t / seconds)) ** 1.4
    out = np.zeros((2, n + 64))
    for i, f in enumerate((130.81, 196.0, 329.63, 523.25)):
        for j, cents in enumerate((-6.0, 5.0)):
            curve = f * 2 ** (cents / 1200) * (1.0 + 0.0015 * np.sin(TAU * (0.3 + 0.1 * i) * t + j))
            phase = np.cumsum(curve) * TAU / rate
            voice = np.zeros(n)
            for k in range(1, 28):
                fk = k * f
                if fk > 0.45 * rate:
                    break
                voice += np.sin(k * phase) / k / np.sqrt(1.0 + (fk / opening) ** 4)
            _at(out, rate, 0.0, pan(voice * env, rate, (-0.5, 0.5)[j] * (0.4 + 0.2 * i)), 0.6 / (1 + 0.3 * i))
    out[:, :n] += 0.35 * np.sin(TAU * 65.41 * t) * env
    for f, start in ((1046.5, 1.05), (1568.0, 1.2)):
        _at(out, rate, start, pan(glass(rate, rng, f, 1.6), rate, 0.3 if f > 1200 else -0.3), 0.22)
    return Cue(out, 2.4, -6.0, 0.4)


def _whale_song(rate, rng, variant):
    """The Star-Whale: a long low moan, a rising whoop and a falling groan, heard as if from
    under the water."""
    seconds = 5.2
    n = _n(seconds, rate)
    out = np.zeros(n)
    units = ((0.0, 2.3, ((0, 82), (0.6, 120), (1.6, 140), (2.3, 98)), ((300, 160, 1.0), (850, 300, 0.4))),
             (2.15, 0.95, ((0, 130), (0.7, 380), (0.95, 420)), ((480, 220, 1.0), (1300, 500, 0.3))),
             (3.0, 2.2, ((0, 170), (0.8, 150), (2.2, 68)), ((260, 140, 1.0), (700, 260, 0.5))))
    for start, length, points, table in units:
        m = _n(length, rate)
        u = _t(m, rate)
        curve = np.interp(u, [p[0] for p in points], [p[1] for p in points])
        curve *= 1.0 + 0.006 * np.sin(TAU * 4.1 * u) + 0.004 * wobble(rng, m, rate, 4.0)
        voice = sing(rate, curve, table, kmax=20, tilt=0.9, floor=0.02)
        voice *= swell(m, rate, 0.2, 0.45) * (0.8 + 0.2 * np.sin(TAU * 0.9 * u))
        _at(out, rate, start, voice / (np.abs(voice).max() + 1e-9))
    out = filtered(out, rate, lambda f: s.lowpass(f, 1800, 2))
    return Cue(pan(out, rate, -0.1), 3.6, -4.0, 0.3)


# ---------------------------------------------------------------- the boat

def pop(rate: int, rng, size: float = 1.0) -> np.ndarray:
    """One exhaust pop of a small outboard: a thump with the cowling's rattle on top."""
    n = _n(0.09, rate)
    body = thump(rng, rate, 0.09, rng.uniform(110, 150) / size, 2.5)
    crack = hiss(rng, rate, 0.09, lambda f: s.bump(f, 800, 0.9) * s.lowpass(f, 3000, 2)) * burst(n, rate, 0.001, 0.01)
    return body + 0.06 * crack


def _engine_start(rate, rng, variant):
    """The pull cord ripped out, the motor cranking, catching, and settling to idle."""
    n = _n(1.9, rate)
    out = np.zeros(n)
    cord = rasp(rng, rate, 0.34, 900, 3800, grain=140.0, rise=0.5) * swell(_n(0.34, rate), rate, 0.02, 0.06)
    _at(out, rate, 0.0, cord, 0.35)
    t, gap = 0.04, 0.085
    for _ in range(4):  # cranking with the cord
        _at(out, rate, t, pop(rate, rng, 1.2), 0.45)
        t += gap
    t += 0.06
    gap = 0.11
    while t < 1.75:  # catching: irregular pops that speed up and steady
        _at(out, rate, t, pop(rate, rng), rng.uniform(0.7, 1.0) * (1.0 - 0.35 * max(0.0, t - 0.9)))
        gap = max(0.042, gap * 0.82)
        t += gap * rng.uniform(0.85, 1.2)
    out *= swell(n, rate, 0.004, 0.45)
    return Cue(out, 0.5, -16.0)


def _engine_stop(rate, rng, variant):
    """The kill switch: a few slowing putts, a cough, and the motor settling with a clunk."""
    n = _n(1.0, rate)
    out = np.zeros(n)
    t, gap, amp = 0.0, 0.045, 0.9
    while t < 0.6:
        _at(out, rate, t, pop(rate, rng), amp)
        gap *= 1.28
        amp *= 0.86
        t += gap
    _at(out, rate, t + 0.05, thump(rng, rate, 0.25, 85.0, 2.0), 0.5)
    _at(out, rate, t + 0.06, ring(rate, 0.2, ((620.0, 1.0, 0.03), (1490.0, 0.4, 0.015)), rng), 0.15)
    return Cue(out, 0.5, -16.0)


def anchor_clunk(rate: int, rng) -> np.ndarray:
    """A small iron anchor set down on the boat's floor."""
    out = ring(rate, 0.5, ((212.0, 1.0, 0.08), (498.0, 0.6, 0.05), (1123.0, 0.3, 0.03),
                           (2310.0, 0.12, 0.015)), rng).astype(np.float64)
    _at(out, rate, 0.0, thump(rng, rate, 0.2, 140.0, 2.0), 0.6)
    return out


def _anchor_drop(rate, rng, variant):
    """The anchor over the side: rope rasping across the gunwale, a heavy splash, and the
    rope paying out after it."""
    n = _n(1.8, rate)
    out = np.zeros(n)
    _at(out, rate, 0.0, rasp(rng, rate, 0.22, 400, 2400, grain=60.0) * swell(_n(0.22, rate), rate, 0.02, 0.05), 0.3)
    _at(out, rate, 0.2, plop(rate, rng, 1.9, 1.1), 1.0)
    pay = rasp(rng, rate, 0.9, 300, 2000, grain=38.0) * swell(_n(0.9, rate), rate, 0.05, 0.5)
    _at(out, rate, 0.35, pay, 0.22)
    return Cue(out, 0.7, -14.0)


def _anchor_up(rate, rng, variant):
    """Weighing anchor: the wet rope hauled hand over hand, water streaming off, and the
    anchor set down in the boat."""
    n = _n(2.0, rate)
    out = np.zeros(n)
    for i in range(3):
        pull = rasp(rng, rate, 0.24, 350, 2200, grain=50.0) * swell(_n(0.24, rate), rate, 0.03, 0.08)
        _at(out, rate, 0.32 * i, pull, 0.32)
    _at(out, rate, 0.75, drips(rng, rate, 1.0, 22, level=0.25))
    _at(out, rate, 1.05, plop(rate, rng, 0.5, 0.3), 0.3)
    _at(out, rate, 1.35, anchor_clunk(rate, rng), 0.8)
    return Cue(out, 0.6, -15.0)


def flap(rng, rate: int, seconds: float, *, flutter: float = 7.0) -> np.ndarray:
    """Canvas: a low broadband flap that ruffles at about `flutter` Hz as it settles."""
    n = _n(seconds, rate)
    t = _t(n, rate)
    cloth = hiss(rng, rate, seconds, lambda f: s.highpass(f, 60, 2) * (s.bump(f, 220, 1.2) + 0.4 * s.bump(f, 1400, 1.2)))
    ruffle = 0.4 + 0.6 * np.abs(np.sin(np.pi * np.cumsum(flutter * (1 + 0.3 * wobble(rng, n, rate, 3.0))) / rate))
    return cloth * ruffle * burst(n, rate, 0.006, seconds / 3.5)


def _sail_up(rate, rng, variant):
    """The halyard squealing through its block as the sail goes up, then the sail filling
    with a snap."""
    n = _n(1.5, rate)
    out = np.zeros(n)
    hoist = rasp(rng, rate, 0.7, 700, 2600, grain=24.0, rise=0.6) * swell(_n(0.7, rate), rate, 0.05, 0.1)
    _at(out, rate, 0.0, hoist, 0.3)
    _at(out, rate, 0.7, flap(rng, rate, 0.7, flutter=8.0), 0.9)
    _at(out, rate, 0.72, thump(rng, rate, 0.2, 95.0, 1.5), 0.5)
    return Cue(out, 0.6, -14.0)


def _sail_down(rate, rng, variant):
    """The sail let go: the halyard running out and the canvas rustling down into a heap."""
    n = _n(1.3, rate)
    out = np.zeros(n)
    _at(out, rate, 0.0, rasp(rng, rate, 0.35, 600, 2400, grain=70.0) * swell(_n(0.35, rate), rate, 0.02, 0.1), 0.25)
    rustle = hiss(rng, rate, 0.9, lambda f: s.highpass(f, 250, 2) * s.bump(f, 1800, 1.4))
    m = len(rustle)
    crackle = np.zeros(m)
    for _ in range(40):
        _at(crackle, rate, rng.uniform(0, 0.85), burst(_n(0.01, rate), rate, 0.0008, 0.002), rng.uniform(0.3, 1.0))
    _at(out, rate, 0.15, rustle * (0.25 + crackle) * swell(m, rate, 0.08, 0.4), 0.5)
    _at(out, rate, 0.95, thump(rng, rate, 0.2, 110.0, 1.3), 0.35)
    return Cue(out, 0.6, -14.0)


def _line_pull(rate, rng, variant):
    """Hauling a trotline: the wet line drawn over the gunwale hand over hand, water
    streaming back to the lake."""
    n = _n(1.4, rate)
    out = np.zeros(n)
    for i in range(2 + variant % 2):
        pull = rasp(rng, rate, 0.28, 450, 2600, grain=65.0) * swell(_n(0.28, rate), rate, 0.03, 0.1)
        _at(out, rate, 0.36 * i, pull, 0.3)
    _at(out, rate, 0.1, drips(rng, rate, 1.2, 26, level=0.22))
    return Cue(out, 0.5, -15.0)


# ---------------------------------------------------------------- assembly

RECIPES = {
    "bite": _bite, "splash": _splash, "sell": _sell, "click": _click, "error": _error, "bot": _bot,
    "loon": _loon, "gull": _gull, "frog": _frog, "twinkle": _twinkle,
    "hum": _hum, "hum_winch": lambda rate, rng, v: _hum(rate, rng, v, winch=True), "horn": _horn,
    "lake_day": _lake_day, "cookout": _cookout, "legendary": _legendary, "whale_song": _whale_song,
    "larch_wind": _larch_wind, "ice_tick": _ice_tick, "spring": _spring, "raven": _raven, "choir": _choir,
    "drum_grunt": _drum_grunt,
    "engine_start": _engine_start, "engine_stop": _engine_stop, "anchor_drop": _anchor_drop,
    "anchor_up": _anchor_up, "sail_up": _sail_up, "sail_down": _sail_down, "line_pull": _line_pull,
}


def cue_dry(kind: str, rate: int, variant: int) -> Cue:
    """The dry source of one cue variant and the space it sounds in. Unknown kinds get the
    click, so a new cue name is never silent."""
    rng = s.seed_for(f"cue:{kind}:{variant}")
    return RECIPES.get(kind, _click)(rate, rng, variant)


def _trim(out: np.ndarray, rate: int) -> np.ndarray:
    """Cut the tail once it stays TAIL_FLOOR_DB below the peak, ending on a short fade."""
    level = np.abs(out).max(axis=0)
    floor = float(level.max()) * 10 ** (TAIL_FLOOR_DB / 20.0)
    loud = np.nonzero(level > floor)[0]
    end = min(out.shape[1], int(loud[-1]) + int(0.02 * rate) + 1) if loud.size else out.shape[1]
    out = out[:, :end]
    out *= s.fade(end, rate, s.MIN_ATTACK, min(0.05, 0.25 * end / rate))[None, :]
    return out


def build_cue(kind: str, rate: int, variant: int = 0) -> np.ndarray:
    """A finished cue: (n, 2) int16 at `rate`, its dry sound plus a stereo tail of its space,
    peak-normalised to CUE_PEAK_DB (dBFS)."""
    cue = cue_dry(kind, rate, variant)
    dry = np.asarray(cue.dry, np.float64)
    stereo = np.stack([dry, dry]) * 0.7071 if dry.ndim == 1 else dry
    stereo = stereo * s.fade(stereo.shape[1], rate, s.MIN_ATTACK, 0.01)[None, :]
    mono = stereo.mean(axis=0).astype(F32)
    ir = s.reverb_ir(rate, cue.rt60, "cue:" + kind, damping=cue.damping)
    out = s.reverberate(mono, ir, cue.wet_db).astype(np.float64)
    out[:, :stereo.shape[1]] += stereo
    out -= out.mean(axis=1, keepdims=True)
    out = _trim(out, rate)
    out *= 10 ** (CUE_PEAK_DB.get(kind, DEFAULT_PEAK_DB) / 20.0) / (float(np.abs(out).max()) + 1e-12)
    pcm = np.rint(out.T * 32767.0).astype(np.int16)
    pcm.setflags(write=False)
    return pcm


def stroke(rate: int, variant: int) -> np.ndarray:
    """One stroke of both oars: the blades' catch, the swish of the pull, the oarlocks
    creaking and knocking, and drips off the blades on the recovery. (n, 2) int16, peak about
    -16 dBFS."""
    rng = s.seed_for(f"stroke:{variant}")
    n = _n(1.5, rate)
    out = np.zeros((2, n))
    for ch, lag in ((0, 0.0), (1, rng.uniform(0.01, 0.03))):
        catch = plop(rate, rng, 0.45, 0.3)
        _at(out[ch], rate, lag, catch, 0.3)
        swish_len = 0.5
        m = _n(swish_len, rate)
        swish = hiss(rng, rate, swish_len, lambda f: s.bump(f, 850, 1.0) * s.highpass(f, 180, 2))
        swish *= np.sin(np.linspace(0, np.pi, m)) ** 1.5
        _at(out[ch], rate, lag + 0.03, swish, 0.45)
        creak = rasp(rng, rate, 0.22, 500, 1600, grain=rng.uniform(28, 40)) * swell(_n(0.22, rate), rate, 0.03, 0.08)
        _at(out[ch], rate, lag + 0.05, creak, 0.1)
        _at(out[ch], rate, lag + 0.55, wood(rate, rng, rng.uniform(180, 220), 0.25, 0.04), 0.22)
        _at(out[ch], rate, 0.6, drips(rng, rate, 0.8, int(rng.integers(4, 8)), level=0.18))
    out *= s.fade(n, rate, s.MIN_ATTACK, 0.05)[None, :]
    out -= out.mean(axis=1, keepdims=True)
    out *= 10 ** (-16 / 20) / (float(np.abs(out).max()) + 1e-12)
    return np.rint(out.T * 32767.0).astype(np.int16)


def write_cues(rate: int, path: str) -> list[list]:
    """Build every cue variant and oar stroke at `rate` and write them back to back to
    `path` as raw int16 (frames, 2) blocks (the worker side of `audio._BedStore.prefetch_cues`).

    Returns:
        [[name, variant, first_frame, frames], ...]; name is a cue kind or "stroke".
    """
    index, start = [], 0
    with open(path, "wb") as out:
        jobs = [(kind, v) for kind in CUE_PEAK_DB for v in range(CUE_VARIANTS.get(kind, 1))]
        jobs += [("stroke", v) for v in range(STROKE_VARIANTS)]
        for kind, variant in jobs:
            sound = stroke(rate, variant) if kind == "stroke" else build_cue(kind, rate, variant)
            np.ascontiguousarray(sound, np.int16).tofile(out)
            index.append([kind, variant, start, len(sound)])
            start += len(sound)
    return index
