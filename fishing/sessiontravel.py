"""Travel between lakes on the Session: checks, queued trips, and committing an arrival.

One of the mixins that make up ``game.Session``. Synchronous travel builds the new
``World`` here; windowed play sets ``defer_travel`` so ``runloop._enter_lake`` builds it
on a worker thread and then calls ``arrive``.
"""

from __future__ import annotations

from .bot import reset as reset_bot
from .lakes import travel_caption, travel_lock_reason
from .world import World


class TravelMixin:
    """Session mixin: lake travel: trip checks, queued trips and arrival."""

    def change_lake(self,lake_id):
        """Tow the boat to ``lake_id``, the landing's travel and Devmode's lake jump.

        Args:
            lake_id: Destination ``LAKES`` key.

        Returns:
            An error string when the trip is refused (lines deployed, boat not docked or
            still moving, same lake, locked, or another trip already queued), and None when
            accepted. With ``defer_travel`` an accepted trip is only queued in
            ``pending_lake`` and becomes current when the run loop commits it, so None does
            not mean the lake is loaded.

        Side effects:
            Synchronous travel builds the ``World`` on this thread and calls ``arrive``.
            A refused trip changes nothing.
        """
        if self.state.lines:
            return "Pick up your deployed lines before towing to another lake."
        if self.state.slip_status(self.world)!="docked" or abs(self.state.speed)>=0.45:
            return "Return to the landing to tow to another lake."
        if lake_id==self.world.id:
            return "You are already on this lake."
        error = travel_lock_reason(self.state, lake_id)
        if error:
            return error
        return self._travel_to(lake_id)

    def _free_trip(self, lake_id: str) -> None:
        """The trip home after the Star-Whale, offered once and taken from wherever the boat is
        (02 §13). Deployed lines must come aboard first; the landing's travel still works."""
        if lake_id == self.world.id:
            return
        if self.state.lines:
            self.state.toast("Bring your lines aboard; the landing can take you home any time.")
            return
        self._travel_to(lake_id)

    def _travel_to(self, lake_id: str) -> str | None:
        """Travel to `lake_id`, now or (with `defer_travel`) once the run loop has built it.

        Callers have already checked that the trip is allowed. Deferred, the World is not
        built or committed until the run loop calls `arrive`; until then the old lake stays
        current, and the tick that queued the trip skips the world step after input.

        Returns:
            An error string if a trip is already queued, else None.
        """
        if self.pending_lake is not None:
            return "The boat is already on its way."
        if self.defer_travel:
            self.pending_lake = lake_id
            return None
        self.arrive(World(lake_id))
        return None

    def arrive(self, destination: World) -> None:
        """Commit a trip to the already-built ``destination``: bind, park, save and announce it.

        Call only for an accepted trip, on the Session's thread, once ``destination`` is
        fully built. The run loop calls it after its worker finishes; synchronous travel
        calls it directly.

        Args:
            destination: The new lake's ``World``.

        Returns:
            None.

        Side effects:
            Replaces ``world`` and rebinds state to it, parks the boat at the new landing,
            resets Bot and the visit's rowboat charge, clears ``pending_lake``, the open
            conversation, ``stage``, ``ui.settling`` and ``ui.note``, returns the UI to play,
            toasts the travel caption, and saves.
        """
        caption = travel_caption(self.world.id, destination.id)
        self.pending_lake = None
        self.world = destination
        self.state.bind(destination)
        self.state.rowboat_charge_kwh_this_visit = 0.0
        self.state._park(destination)
        reset_bot(self.state)
        self.ui.mode = "play"
        self.conversation = None  # a talk begun at the old landing does not follow the boat
        self.ui.settling = False  # Settle In is kept, and taken up again by the reflection
        self.stage = None  # a staging stays on the lake it was staged on (V1-35)
        self.ui.note = ""
        self.state.toast(caption)
        self.save()
