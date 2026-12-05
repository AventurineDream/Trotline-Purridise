"""How fast a baited hook gets bites: the pace every catch rate is measured against.

The baseline is a dozen earthworm hooks in a lake's open water: about half of them
take a fish in twelve game hours (4-8 bites, 6 on average), whatever the lake. Every
other spot and bait is paced against that baseline, so a lake's own fish decide *which*
bite it is and how keen the water is, while this module turns that keenness into bites.

The species factors (rarity, bait, zone, time band, weather, depth, Bot tools, Lake
Days) multiply into one raw rate per species (`sim.raw_species_rates`). A hook's rate
then has two parts:

- **The spot's pace.** Its raw total averaged over a day of ordinary weather
  (`spot_mean`: lake, zone, bait and depth) is compared with the lake's baseline hook
  (`lake_reference`). The spot bites `pace_multiplier` of that ratio times
  BASELINE_BITES_PER_HOUR on average: water four times as keen as open water bites about
  twice as often (ratio ** PACE_SPREAD, easing toward MAX_PACE so the best water fills
  about four hooks in five overnight rather than every one), and water a quarter as keen
  about a third as often (ratio ** SLOW_PACE_SPREAD).
- **The moment.** The hour, the weather, the cold layer, a Lake Day and the Bot's tools
  move that pace up and down: the rate now is the spot's pace times (this hour's raw
  total over the spot's daily mean) ** MOMENT_SPREAD. Night feeders really do bite at
  night and a Lake Day's fish crowd in, while any twelve hours of the baseline still
  bring 4-8 bites.

Each species keeps its share of the raw total, so rarity, bait, place, hour and weather
all decide what comes up.

A hook also soaks. For its first SOAK_RAMP_START_H hours a baited hook bites at its
plain rate; after that the bait's scent has spread and the rate climbs (one more
plain rate every SOAK_RAMP_H hours), and a hook that has soaked MAX_SOAK_H hours
always has its bait taken. So no baited hook sits untouched past MAX_SOAK_H.
"""

from __future__ import annotations

from functools import lru_cache
import math

BASELINE_BITES_PER_HOUR = math.log(2.0) / 12.0  # half the hooks bite in 12 h: 6 of 12
PACE_SPREAD = 0.6       # above the baseline: good water is better, not a flood
SLOW_PACE_SPREAD = 0.8  # below it: poor water and the wrong bait stay clearly poor
MOMENT_SPREAD = 0.7  # how strongly the hour, weather and events swing a spot's pace
MAX_PACE = 2.5  # the keenest water bites at most this many times the baseline, on average
BASELINE_BAIT = "worm"
BASELINE_ZONE = "open"

SOAK_RAMP_START_H = 12.0
SOAK_RAMP_H = 6.0
MAX_SOAK_H = 30.0

# The planner's ordinary weather mix (calendar.weekly_plan), the hours a line usually sees.
REFERENCE_WEATHERS = {"clear": 3.0, "fair": 4.0, "overcast": 2.0, "drizzle": 1.0}
DEPTH_STEP_M = 0.25  # spot means are kept per quarter metre of depth

# Each lake's open water, lower quartile, median and upper quartile depth in metres, from a
# survey of its world (test_catchpace checks these still match the lakes as built). A lake
# without a survey is paced as if its open water were DEFAULT_OPEN_WATER_DEPTHS_M.
DEFAULT_OPEN_WATER_DEPTHS_M = (3.0, 5.0, 8.0)
OPEN_WATER_DEPTHS_M = {
    "briar": (3.3, 5.4, 6.1),
    "cedar": (2.1, 3.7, 8.2),
    "flathead": (6.1, 10.8, 14.0),
    "crater": (29.8, 46.5, 55.3),
    "nebula": (13.3, 20.7, 26.6),
}


def depth_key(depth: float) -> float:
    """`depth` on the DEPTH_STEP_M grid `spot_mean` is kept on."""
    return round(round(float(depth) / DEPTH_STEP_M) * DEPTH_STEP_M, 4)


@lru_cache(maxsize=8192)
def spot_mean(lake_id: str, zone: str, bait: str, depth: float) -> float:
    """A hook's raw total over the day's hours and the ordinary weather mix.

    A power mean (exponent MOMENT_SPREAD), so `moment` averages exactly 1.0 over that day.
    The cold layer follows the hour and weather as in the bite loop; other Bot tools and
    Lake Days are left out, being moments rather than the spot. Pass `depth_key(depth)`.
    """
    from . import bottools
    from .sim import raw_species_rates

    weight_sum = sum(REFERENCE_WEATHERS.values())
    acc = 0.0
    for hour in range(24):
        h = hour + 0.5
        for weather, weight in REFERENCE_WEATHERS.items():
            tool = bottools.ToolState(bottools.cold_layer_m(lake_id, h, weather), False, False, False)
            raw = sum(raw_species_rates(zone, bait, h, weather, depth, lake_id, tool=tool).values())
            acc += weight * raw ** MOMENT_SPREAD
    return (acc / (24.0 * weight_sum)) ** (1.0 / MOMENT_SPREAD)


def moment(raw_total: float, mean: float) -> float:
    """How this hour's raw total swings the spot's pace: 1.0 on an average hour."""
    if raw_total <= 0 or mean <= 0:
        return 0.0
    return (raw_total / mean) ** MOMENT_SPREAD


def pace_multiplier(ratio: float) -> float:
    """Average bite pace against the baseline for a spot `ratio` times as keen.

    Below 1, `ratio ** SLOW_PACE_SPREAD`; above it, `ratio ** PACE_SPREAD` eased smoothly
    toward MAX_PACE. Continuous at 1, where both read 1.0.
    """
    if ratio <= 0:
        return 0.0
    if ratio <= 1.0:
        return ratio ** SLOW_PACE_SPREAD
    m = ratio ** PACE_SPREAD
    headroom = MAX_PACE - 1.0
    return 1.0 + headroom * math.tanh((m - 1.0) / headroom)


@lru_cache(maxsize=None)
def lake_reference(lake_id: str) -> float:
    """The spot mean that paces exactly at the baseline in `lake_id`.

    Solved so the baseline hook (worm, open water) averages pace 1.0 over the open
    water's depths. A lake with no fish there reads 0.0: no bites.
    """
    depths = OPEN_WATER_DEPTHS_M.get(lake_id, DEFAULT_OPEN_WATER_DEPTHS_M)
    means = [spot_mean(lake_id, BASELINE_ZONE, BASELINE_BAIT, depth_key(d)) for d in depths]
    if not any(mean > 0 for mean in means):
        return 0.0

    def mean_pace(reference):
        return sum(pace_multiplier(mean / reference) for mean in means) / len(means)

    # mean_pace falls as the reference grows; bisect on a log scale.
    lo, hi = 1e-12, 1e3
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        if mean_pace(mid) > 1.0:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def spot_pace(lake_id: str, zone: str, bait: str, depth: float) -> tuple[float, float]:
    """The spot's average bites per hour and its raw daily mean: (pace, mean)."""
    mean = spot_mean(lake_id, zone, bait, depth_key(depth))
    reference = lake_reference(lake_id)
    if mean <= 0 or reference <= 0:
        return 0.0, mean
    return BASELINE_BITES_PER_HOUR * pace_multiplier(mean / reference), mean


def _ramp_area(soak: float) -> float:
    """Extra plain-rate hours the soak ramp has added by `soak` hours."""
    over = max(0.0, soak - SOAK_RAMP_START_H)
    return over * over / (2.0 * SOAK_RAMP_H)


def bite_chance(rate: float, soak: float, hours: float) -> float:
    """Chance a baited hook bites in the next `hours`, having soaked `soak` hours.

    `rate` is the hook's bites per hour now. The soak ramp is integrated exactly, so one
    hour taken whole or minute by minute gives the same odds. Past MAX_SOAK_H the bait
    is always taken; a hook no fish here would take (rate 0) never bites.
    """
    if rate <= 0 or hours <= 0:
        return 0.0
    if soak + hours >= MAX_SOAK_H:
        return 1.0
    exposure = hours + _ramp_area(soak + hours) - _ramp_area(soak)
    return 1.0 - math.exp(-rate * exposure)
