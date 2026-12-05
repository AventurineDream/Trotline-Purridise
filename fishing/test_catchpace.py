"""The catch-rate baseline and its pacing (catchpace).

A dozen worm hooks in any lake's open water take 4-8 fish in twelve game hours (6 on
average), no baited hook goes untouched past 30 game hours, and everything else (spot,
bait, rarity, hour, weather) moves the pace and the catch around that baseline.
"""

from __future__ import annotations

import math
import statistics
import unittest

from . import bottools, catchpace, data
from .data import LAKE_PRICE_SCALE, SPECIES_BY_ID, fish_value
from .sim import Hook, SetLine, State, species_rates
from .world import World

WEATHERS = catchpace.REFERENCE_WEATHERS
WEIGHT_SUM = sum(WEATHERS.values())


def hour_total(lake, zone, bait, hour, depths):
    """Bites per hour of one hook, averaged over the weather mix and `depths`."""
    total = 0.0
    for depth in depths:
        for weather, weight in WEATHERS.items():
            tool = bottools.ToolState(bottools.cold_layer_m(lake, hour, weather), False, False, False)
            rates = species_rates(zone, bait, hour, weather, depth, lake, tool=tool)
            total += weight / WEIGHT_SUM * sum(rates.values())
    return total / len(depths)


def expected_bites(lake, zone, bait, start_hour, depths, hooks=12, hours=12):
    """Expected bites on a fresh line of `hooks` over `hours` from `start_hour` (no soak ramp
    before 12 hours, so this is exact for the first twelve)."""
    exposure = sum(hour_total(lake, zone, bait, (start_hour + k + 0.5) % 24, depths) for k in range(hours))
    return hooks * (1.0 - math.exp(-exposure))


def mean_share(lake, zone, bait, species, depths, hours=range(24)):
    """`species`' share of one hook's bites over `hours`, weather mix and `depths`."""
    got = total = 0.0
    for hour in hours:
        for depth in depths:
            for weather, weight in WEATHERS.items():
                tool = bottools.ToolState(bottools.cold_layer_m(lake, hour + 0.5, weather), False, False, False)
                rates = species_rates(zone, bait, hour + 0.5, weather, depth, lake, tool=tool)
                got += weight * rates.get(species, 0.0)
                total += weight * sum(rates.values())
    return got / total


class Baseline(unittest.TestCase):
    def test_worms_in_open_water_average_six_of_twelve_hooks_in_twelve_hours_in_every_lake(self):
        for lake, depths in catchpace.OPEN_WATER_DEPTHS_M.items():
            with self.subTest(lake=lake):
                windows = [expected_bites(lake, "open", "worm", start, depths) for start in range(24)]
                self.assertAlmostEqual(statistics.fmean(windows), 6.0, delta=0.25)
                # Whenever the line goes in, the next twelve hours expect 4 to 8 bites.
                self.assertGreaterEqual(min(windows), 4.0, windows)
                self.assertLessEqual(max(windows), 8.0, windows)

    def test_the_baseline_spot_paces_at_the_baseline(self):
        for lake, depths in catchpace.OPEN_WATER_DEPTHS_M.items():
            with self.subTest(lake=lake):
                paces = [catchpace.spot_pace(lake, "open", "worm", depth)[0] for depth in depths]
                self.assertAlmostEqual(statistics.fmean(paces), catchpace.BASELINE_BITES_PER_HOUR,
                                       delta=1e-9)

    def test_open_water_depths_match_the_lakes_as_built(self):
        for lake, (_low, median, _high) in catchpace.OPEN_WATER_DEPTHS_M.items():
            with self.subTest(lake=lake):
                world = World(lake)
                x0, z0, x1, z1 = world.bounds
                depths = []
                for i in range(70):
                    for j in range(56):
                        x = x0 + (x1 - x0) * (i + 0.5) / 70
                        z = z0 + (z1 - z0) * (j + 0.5) / 56
                        depth = float(world.depth(x, z))
                        if depth > 0.3 and world.zone_at(x, z) == "open":
                            depths.append(depth)
                self.assertGreater(len(depths), 50)
                self.assertAlmostEqual(statistics.median(depths), median, delta=max(1.0, median * 0.15))

    def test_a_soaked_line_of_worms_in_briar_open_water_takes_four_to_eight_in_twelve_hours(self):
        world = World("briar")
        x, z = self.open_spot(world, 5.4)
        results = []
        for seed in range(160):
            state = State.new(world, seed=1000 + seed)
            state.hooked_total = 1  # past the prologue's first-bite nudge
            state.game_minutes = float((seed * 97) % (7 * 24) * 60)
            state.lines = [SetLine("std", "worm", x - 33, z, x + 33, z, "open",
                                   [Hook(True) for _ in range(12)])]
            hooked, _spoiled = state._advance_hours(12, False)
            results.append(hooked)
        self.assertAlmostEqual(statistics.fmean(results), 6.0, delta=0.6, msg=results)
        inside = sum(4 <= count <= 8 for count in results) / len(results)
        self.assertGreaterEqual(inside, 0.75, results)

    @staticmethod
    def open_spot(world, depth):
        """A point in `world`'s open water about `depth` metres deep, with room for a line."""
        x0, z0, x1, z1 = world.bounds
        best = None
        for i in range(90):
            for j in range(70):
                x = x0 + (x1 - x0) * (i + 0.5) / 90
                z = z0 + (z1 - z0) * (j + 0.5) / 70
                if all(world.zone_at(x + dx, z) == "open" and float(world.depth(x + dx, z)) > 1.0
                       for dx in (-33, 0, 33)):
                    gap = abs(float(world.depth(x, z)) - depth)
                    if best is None or gap < best[0]:
                        best = (gap, x, z)
        return best[1], best[2]


class ThirtyHours(unittest.TestCase):
    def test_bite_chance_is_certain_at_thirty_hours_and_the_ramp_splits_cleanly(self):
        rate = 0.02
        self.assertEqual(catchpace.bite_chance(rate, catchpace.MAX_SOAK_H - 0.5, 0.5), 1.0)
        self.assertEqual(catchpace.bite_chance(0.0, 40.0, 1.0), 0.0)
        for start in (0.0, 6.0, 11.5, 12.0, 17.25, 25.0):
            whole = catchpace.bite_chance(rate, start, 2.0)
            survive = 1.0
            for minute in range(120):
                survive *= 1.0 - catchpace.bite_chance(rate, start + minute / 60.0, 1.0 / 60.0)
            self.assertAlmostEqual(1.0 - survive, whole, places=9)
        # Before the ramp a hook bites at its plain rate; after it, faster.
        self.assertAlmostEqual(catchpace.bite_chance(rate, 0.0, 1.0), 1.0 - math.exp(-rate))
        self.assertGreater(catchpace.bite_chance(rate, 20.0, 1.0), catchpace.bite_chance(rate, 0.0, 1.0))

    def test_no_baited_hook_is_left_untouched_after_thirty_hours(self):
        world = World("briar")
        x, z = world.anchors["briar:landing"].position  # the slowest water: the dock's own
        for bait in ("worm", "craw", "dough"):
            for seed in range(12):
                with self.subTest(bait=bait, seed=seed):
                    state = State.new(world, seed=300 + seed)
                    state.hooked_total = 1
                    line = SetLine("std", bait, x - 20, z, x + 20, z, world.zone_at(x, z),
                                   [Hook(True) for _ in range(12)])
                    state.lines = [line]
                    state._advance_hours(30, False)
                    untouched = [hook for hook in line.hooks if hook.baited and hook.catch is None]
                    self.assertEqual(untouched, [])

    def test_the_bite_loop_minute_by_minute_also_keeps_the_thirty_hour_promise(self):
        world = World("briar")
        x, z = Baseline.open_spot(world, 5.4)
        state = State.new(world, seed=77)
        state.hooked_total = 1
        line = SetLine("std", "worm", x - 33, z, x + 33, z, "open", [Hook(True) for _ in range(12)])
        state.lines = [line]
        for _ in range(30 * 60):
            state._advance_minute(announce=False)
        self.assertEqual([hook for hook in line.hooks if hook.baited and hook.catch is None], [])

    def test_soak_round_trips_and_resets_when_rebaited(self):
        hook = Hook(True, soak=7.5)
        again = Hook.from_json(hook.to_json())
        self.assertAlmostEqual(again.soak, 7.5)
        self.assertNotIn("soak", again.extra_fields)
        self.assertEqual(Hook.from_json({"baited": True, "catch": None}).soak, 0.0)
        self.assertEqual(Hook.from_json({"baited": False, "catch": None, "soak": 9}).soak, 0.0)
        self.assertEqual(Hook.from_json({"baited": True, "catch": None, "soak": "x"}).soak, 0.0)
        self.assertNotIn("soak", Hook(True).to_json())


class Dynamic(unittest.TestCase):
    BRIAR = catchpace.OPEN_WATER_DEPTHS_M["briar"]

    def test_the_spot_and_the_bait_change_the_pace(self):
        open_worm = statistics.fmean(expected_bites("briar", "open", "worm", s, self.BRIAR) for s in range(0, 24, 3))
        flats_worm = statistics.fmean(expected_bites("briar", "flats", "worm", s, (2.6, 4.0, 5.2))
                                      for s in range(0, 24, 3))
        landing_worm = statistics.fmean(expected_bites("briar", "landing", "worm", s, (1.4, 2.2, 3.2))
                                        for s in range(0, 24, 3))
        open_craw = statistics.fmean(expected_bites("briar", "open", "craw", s, self.BRIAR) for s in range(0, 24, 3))
        self.assertGreater(flats_worm, open_worm + 2)
        self.assertLess(landing_worm, open_worm)
        self.assertLess(open_craw, open_worm - 1)
        # Even the keenest water leaves a hook or two bare overnight.
        self.assertLess(flats_worm, 11.0)

    def test_baits_choose_the_fish(self):
        depths = (6.1, 6.5, 7.0)
        on_liver = mean_share("briar", "inlet", "liver", "channel", depths)
        on_worm = mean_share("briar", "inlet", "worm", "channel", depths)
        self.assertGreater(on_liver, on_worm * 1.8)
        self.assertGreater(mean_share("briar", "rocks", "craw", "smallmouth", (5.3, 6.0, 7.3)),
                           mean_share("briar", "rocks", "worm", "smallmouth", (5.3, 6.0, 7.3)) * 3)

    def test_places_choose_the_fish(self):
        self.assertGreater(mean_share("briar", "cypress", "shad", "gar", (5.0, 5.4, 5.5)),
                           mean_share("briar", "open", "shad", "gar", self.BRIAR) * 5)
        self.assertGreater(mean_share("briar", "deep", "worm", "buffalo", (12.0, 13.4, 15.5)),
                           mean_share("briar", "flats", "worm", "buffalo", (2.6, 4.0, 5.2)) * 3)

    def test_the_hour_chooses_the_fish(self):
        depths = (6.1, 6.5, 7.0)
        night = mean_share("briar", "inlet", "liver", "channel", depths, hours=(22, 23, 0, 1, 2, 3))
        noon = mean_share("briar", "inlet", "liver", "channel", depths, hours=(10, 11, 12, 13, 14))
        self.assertGreater(night, noon * 1.5)

    def test_every_lake_has_common_and_rare_fish(self):
        for lake, ids in data.LAKE_SPECIES_IDS.items():
            with self.subTest(lake=lake):
                rates = sorted(SPECIES_BY_ID[sid].rate * data.LAKE_RATE_MULTIPLIERS[lake][sid]
                               for sid in ids if data.LAKE_RATE_MULTIPLIERS[lake][sid] > 0)
                self.assertGreater(rates[-1] / rates[0], 15)
                # Not one flat tier: a lake's fish come in many rarities.
                self.assertGreaterEqual(len(set(rates)), 10)

    def test_every_lake_buys_at_its_own_price(self):
        self.assertEqual(set(LAKE_PRICE_SCALE), set(data.LAKES))
        price = SPECIES_BY_ID["bluegill"].price
        self.assertEqual(fish_value("bluegill", 1.0, 1.0), round(price, 2))
        self.assertEqual(fish_value("bluegill", 1.0, 1.0, "cedar"),
                         round(price * LAKE_PRICE_SCALE["cedar"], 2))


if __name__ == "__main__":
    unittest.main()
