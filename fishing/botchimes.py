"""Five quiet, deterministic shell voices, synthesized once into a bounded cache.

Each shell sounds like what it is made of (its caption is in `bot.json`): the tin triangle
rings, the frog's wooden ribbit is scraped, the duck squeaks, the sub's tick bubbles away and
the astral glass bell shimmers. They are built with `cuesynth`'s modal, formant and bubble
voices and a breath of a small room.

The mixer asks for its own sample rate (22.05 or 44.1 kHz by detail tier); previews and
WAV dumps use the 22.05 kHz default. Every voice ramps in over 4 ms and tapers to silence, so
no hit clicks.
"""
from functools import lru_cache

import numpy as np

from . import audiosynth as s
from . import cuesynth as c
from .data import BOT_SHELLS

CHIMES = tuple(shell.chime for shell in BOT_SHELLS.values())
SAMPLE_RATE = 22050
ATTACK = .004
PEAK = .27
DURATION = {'bot_tin': .62, 'bot_frog': .42, 'bot_duck': .40, 'bot_sub': .58, 'bot_astral': .92}


def _tin(rate, rng, n):
    """A tin triangle struck once and tapped again: bright inharmonic modes, slowly dying."""
    out = np.zeros(n)
    base = 1760.0
    modes = ((base, 1.0, .32), (base * 2.31, .55, .18), (base * 3.86, .3, .09), (base * 5.27, .14, .05),
             (base * 1.003, .45, .32))
    c._at(out, rate, 0.0, c.ring(rate, .62, modes, rng), 1.0)
    c._at(out, rate, .14, c.ring(rate, .45, modes, rng), .35)
    return out


def _frog(rate, rng, n):
    """A carved wooden frog: the stick scraped along its ridged back ("rib-"), then a knock
    on its mouth ("-bit")."""
    out = np.zeros(n)
    for i in range(9):
        tick = c.ring(rate, .05, ((1050.0 + 25 * i, 1.0, .012), (2380.0, .35, .006), (560.0, .3, .015)), rng,
                      attack=.001)
        c._at(out, rate, .006 + .019 * i, tick, .55 + .04 * i)
    c._at(out, rate, .24, c.wood(rate, rng, 780.0, .18, .045), 1.0)
    return out


def _duck(rate, rng, n):
    """A soft rubber squeak: air pushed through the duck's reed, up and back down."""
    t = np.arange(n) / rate
    length = .3
    f0 = np.interp(t, (0, .05, .18, length, 1.0), (860, 1180, 1240, 900, 900))
    f0 = f0 * (1 + .01 * c.wobble(rng, n, rate, 30.0))
    voice = c.sing(rate, f0, ((1250.0, 500.0, 1.0), (2600.0, 900.0, .45)), kmax=10, tilt=.8)
    air = c.hiss(rng, rate, n / rate, lambda f: s.bump(f, 2400, .8)) * .25
    env = np.clip(t / .03, 0, 1) * np.clip((length - t) / .08, 0, 1)
    return (voice / (np.abs(voice).max() + 1e-9) + air) * env


def _sub(rate, rng, n):
    """A little sonar tick, and the bubbles it shakes loose rising past the hull."""
    out = np.zeros(n)
    c._at(out, rate, 0.0, c.ring(rate, .12, ((2350.0, 1.0, .02), (4100.0, .3, .008)), rng, attack=.001), .8)
    for i, (f, start) in enumerate(((520.0, .05), (690.0, .12), (610.0, .17), (880.0, .24), (760.0, .3))):
        c._at(out, rate, start, c.bubble(rate, rng, f, .022, rise=.5), .8 - .08 * i)
    return out


def _astral(rate, rng, n):
    """A glass bell with a shimmering twin and a quiet fifth above, ringing out."""
    out = np.zeros(n)
    c._at(out, rate, 0.0, c.glass(rate, rng, 1046.5, .92), 1.0)
    c._at(out, rate, .11, c.glass(rate, rng, 1568.0, .8), .35)
    c._at(out, rate, 0.0, c.ring(rate, .4, ((4186.0, .12, .08), (2489.0, .2, .14)), rng), 1.0)
    return out


VOICES = {'bot_tin': _tin, 'bot_frog': _frog, 'bot_duck': _duck, 'bot_sub': _sub, 'bot_astral': _astral}


@lru_cache(maxsize=5)
def synthesize(kind, rate=SAMPLE_RATE):
    """Mono int16 PCM for one shell chime.

    Args:
        kind: One of CHIMES.
        rate: Sample rate in Hz; the voices are the same at every rate.

    Returns:
        A read-only int16 array under a second long, peak 0.27 of full scale, starting at 0
        and tapering to ~0.

    Raises:
        ValueError: `kind` is not a shell chime.
    """
    if kind not in CHIMES:
        raise ValueError('Unknown Bot chime: ' + str(kind))
    duration = DURATION[kind]
    n = int(rate * duration)
    rng = s.seed_for('chime:' + kind)
    dry = np.asarray(VOICES[kind](rate, rng, n), np.float64)[:n]
    room = s.reverberate(dry.astype(np.float32), s.reverb_ir(rate, .45, 'chime:' + kind), -16.0)
    wave = dry + room.mean(axis=0)[:n]
    t = np.arange(n) / rate
    # Soft attacks and tapered ends avoid clicks; every voice shares a soft peak.
    wave *= np.minimum(1., t / ATTACK) * np.minimum(1., (duration - t) / .025)
    wave *= PEAK / max(.001, float(np.max(np.abs(wave))))
    pcm = np.rint(wave * 32767).astype(np.int16)
    pcm.setflags(write=False)
    return pcm
