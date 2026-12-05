"""Issue #151: manual anchoring, drop-at-speed jerk, and preserved propulsion.

Anchoring is manual by default; ``settings.auto_anchor`` restores the old
throttle-lift convenience. Dropping anchor at speed bleeds speed off over a
few seconds (issue #226), and held throttle creeps the hull at a capped
fraction of powered speed while throttle/sail state survives the drop so the
engine is never idled or shut off by the anchor itself.
"""
import unittest

from .savepaths import merge_v2_defaults
from .sim import ANCHOR_DRAG_FRACTION, State
from .world import World


def _state() -> State:
    world = World("briar")
    state = State.new(world, seed=151)
    state.v2 = merge_v2_defaults(state, {})
    spot = world.anchors["briar:deep"].position
    state.x, state.z = spot
    state.anchored = False
    return state


def _drive(state: State, world: World, seconds: float, throttle: float = 0.0) -> None:
    for _ in range(int(seconds / 0.1)):
        state.drive(0.1, throttle, 0.0, world)


class ManualAnchorTests(unittest.TestCase):
    def test_manual_anchor_is_the_default(self):
        state = _state()
        self.assertFalse(state.v2["settings"]["auto_anchor"])
        self.assertFalse(state._auto_anchor())

    def test_throttle_never_lifts_anchor_by_default(self):
        state = _state()
        world = World("briar")
        state.set_anchored(True)
        _drive(state, world, 2.0, throttle=1.0)
        self.assertTrue(state.anchored)
        self.assertGreater(state.speed, 0.0, "held throttle should drag the anchor")
        self.assertLess(state.speed, 0.5 * state.max_speed())

    def test_auto_anchor_setting_restores_throttle_lift(self):
        state = _state()
        world = World("briar")
        state.v2["settings"]["auto_anchor"] = True
        state.set_anchored(True)
        state.drive(0.1, 1.0, 0.0, world)
        self.assertFalse(state.anchored)

    def test_sail_raise_respects_manual_anchor(self):
        state = _state()
        state.owned_boats.append("sail")
        state.boat_id = "sail"
        state.set_anchored(True)
        state.toggle_sail()
        self.assertTrue(state.anchored)
        self.assertTrue(state.sail_raised)
        state.v2["settings"]["auto_anchor"] = True
        state.set_anchored(True)
        state.sail_raised = False
        state.toggle_sail()
        self.assertFalse(state.anchored)

    def test_drop_at_speed_bleeds_off_over_bounded_time(self):
        state = _state()
        world = World("briar")
        _drive(state, world, 8.0, throttle=1.0)
        self.assertGreater(state.speed, 0.8, "setup never reached speed")
        state.throttle_setting = 0.8
        state.sail_raised = True
        before = state.speed
        state.set_anchored(True)
        self.assertEqual(state.speed, before, "dropping must not stop the hull at once")
        _drive(state, world, 0.1)
        self.assertGreater(state.speed, 0.5 * before, "decel must not be a dead stop")
        self.assertLess(state.speed, before)
        _drive(state, world, 4.0)
        self.assertLess(state.speed, 0.02, "dropped hull never came to rest")
        self.assertEqual(state.throttle, 0.0)
        self.assertEqual(state.throttle_setting, 0.8, "lever must survive the drop")
        self.assertTrue(state.sail_raised, "sail must survive the drop")

    def test_held_throttle_creeps_at_a_fraction_of_powered_speed(self):
        world = World("briar")
        powered = _state()
        _drive(powered, world, 10.0, throttle=1.0)
        dragging = _state()
        dragging.set_anchored(True)
        start = (dragging.x, dragging.z)
        _drive(dragging, world, 10.0, throttle=1.0)
        self.assertGreater(dragging.speed, 0.0)
        self.assertLess(dragging.speed, 0.5 * powered.speed, "drag must read as dragging")
        self.assertAlmostEqual(dragging.speed, ANCHOR_DRAG_FRACTION * dragging.max_speed(),
                               places=3)
        self.assertNotEqual((dragging.x, dragging.z), start, "the hull should move")

    def test_released_throttle_stops_the_drag(self):
        state = _state()
        world = World("briar")
        state.set_anchored(True)
        _drive(state, world, 4.0, throttle=1.0)
        self.assertGreater(state.speed, 0.0)
        _drive(state, world, 6.0)
        self.assertLess(state.speed, 0.02)

    def test_idle_anchored_boat_stays_put(self):
        state = _state()
        world = World("briar")
        state.sail_raised = True
        state.set_anchored(True)
        start = (state.x, state.z)
        for _ in range(100):
            state.drive(0.1, 0.0, 0.0, world, idle=True)
        self.assertEqual(state.speed, 0.0)
        self.assertEqual((state.x, state.z), start)

    def test_anchor_lift_resumes_saved_propulsion(self):
        state = _state()
        world = World("briar")
        _drive(state, world, 6.0, throttle=1.0)
        state.throttle_setting = 0.7
        state.set_anchored(True)
        _drive(state, world, 2.0)
        state.set_anchored(False)
        _drive(state, world, 6.0)
        self.assertGreater(state.speed, 0.4, "engine never came back after anchor up")

    def test_idle_drop_stays_at_rest(self):
        state = _state()
        state.set_anchored(True)
        self.assertEqual(state.speed, 0.0)

    def test_auto_anchor_setting_survives_save_defaults(self):
        state = _state()
        state.v2["settings"]["auto_anchor"] = True
        merged = merge_v2_defaults(state, state.v2)
        self.assertTrue(merged["settings"]["auto_anchor"])


class EngineOffAnchorTests(unittest.TestCase):
    """With the engine off or the tank dry, the hull does not move, anchored or not."""

    def _held(self, state: State, world: World, seconds: float = 6.0):
        start = (state.x, state.z)
        _drive(state, world, seconds, throttle=1.0)
        return start, (state.x, state.z)

    def test_engine_off_anchored_boat_cannot_creep(self):
        world = World("briar")
        state = _state()
        state.toggle_engine()
        self.assertFalse(state.engine_on)
        state.set_anchored(True)
        start, end = self._held(state, world)
        self.assertEqual(state.speed, 0.0)
        self.assertEqual(start, end)

    def test_engine_off_free_boat_cannot_move(self):
        world = World("briar")
        state = _state()
        state.toggle_engine()
        start, end = self._held(state, world)
        self.assertEqual(state.speed, 0.0)
        self.assertEqual(start, end)

    def test_dry_tank_cannot_drag_the_anchor(self):
        world = World("briar")
        state = _state()
        state.fuel = 0.0
        state.set_anchored(True)
        start, end = self._held(state, world)
        self.assertEqual(state.speed, 0.0)
        self.assertEqual(start, end)

    def test_dragging_the_anchor_burns_fuel(self):
        world = World("briar")
        state = _state()
        state.set_anchored(True)
        before = state.fuel
        self._held(state, world)
        self.assertLess(state.fuel, before)
        self.assertGreater(state.speed, 0.0)

    def test_engine_off_still_lets_oars_drag_the_anchor(self):
        world = World("briar")
        state = _state()
        state.owned_boats.append("rowboat")
        state.boat_id = "rowboat"
        self.assertFalse(state.boat.fuelled)
        state.set_anchored(True)
        start, end = self._held(state, world)
        self.assertGreater(state.speed, 0.0)
        self.assertNotEqual(start, end)

    def test_engine_restart_drags_again(self):
        world = World("briar")
        state = _state()
        state.toggle_engine()
        state.set_anchored(True)
        self._held(state, world, 2.0)
        state.toggle_engine()
        self.assertTrue(state.engine_on)
        start, end = self._held(state, world)
        self.assertGreater(state.speed, 0.0)
        self.assertNotEqual(start, end)

    # At 60 FPS the first frame of a held key leaves the lever under the 1%
    # dead band (THROTTLE_RATE / 60 ~ 0.008); that nudge must move nothing.
    def _nudged(self, state: State, world: World, frames: int = 240):
        start = (state.x, state.z)
        state.drive(1 / 60, 1.0, 0.0, world)
        self.assertLessEqual(abs(state.throttle_setting), 0.01)
        for _ in range(frames):
            state.drive(1 / 60, 0.0, 0.0, world)
        return start, (state.x, state.z)

    def test_a_dead_band_nudge_does_not_drag_an_engine_off_anchor(self):
        world = World("briar")
        state = _state()
        state.toggle_engine()
        state.set_anchored(True)
        start = (state.x, state.z)
        for _ in range(240):
            state.drive(1 / 60, 1.0, 0.0, world)
            self.assertEqual(state.speed, 0.0)
        self.assertEqual(start, (state.x, state.z))

    def test_a_dead_band_nudge_does_not_drag_a_dry_anchor(self):
        world = World("briar")
        state = _state()
        state.fuel = 0.0
        state.set_anchored(True)
        start = (state.x, state.z)
        for _ in range(240):
            state.drive(1 / 60, 1.0, 0.0, world)
            self.assertEqual(state.speed, 0.0)
        self.assertEqual(start, (state.x, state.z))

    def test_a_dead_band_lever_on_a_dry_tank_does_not_creep(self):
        world = World("briar")
        state = _state()
        state.fuel = 0.0
        start, end = self._nudged(state, world)
        self.assertEqual(state.speed, 0.0)
        self.assertEqual(start, end)

    def test_a_dead_band_lever_on_a_running_engine_is_no_thrust(self):
        world = World("briar")
        state = _state()
        before = state.fuel
        start, end = self._nudged(state, world)
        self.assertEqual(start, end)
        self.assertEqual(state.speed, 0.0)
        self.assertLessEqual(state.fuel, before)


if __name__ == "__main__":
    unittest.main()
