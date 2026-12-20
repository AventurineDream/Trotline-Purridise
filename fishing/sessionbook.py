"""The Fishypedia on the Session: opening it, its pages and tabs, and its title ceremony.

One of the mixins that make up ``game.Session``. Page layout and navigation geometry live in
``bookview.py``; this module handles the book screen's input and what reading a page records.
"""

from __future__ import annotations

from .book import (BOOK_SPECIES_IDS, BOOK_TITLE_STATES, legendary_page, remember_rumor,
                   take_dream_clue)
from .bookview import (BOOK_TABS, ENTRY_IDS, field_notes_lake, move_selection, puzzle_quest, tracker_species,
                       turn_page)
from .quests import scene_state
from .story import due_scene


class BookMixin:
    """Session mixin: the book screen: opening, page input, rumor records and the title ceremony."""

    def _remember_book_page(self):
        """Opening a page records its rumor; drawing the book never saves it."""
        if (self.ui.mode != "journal" or self.ui.journal_page != 1 or self.ui.book_ceremony
                or field_notes_lake(self.ui) is not None):  # C1: a Field Notes page records nothing
            return
        sid = ENTRY_IDS[self.ui.book_entry_i % len(ENTRY_IDS)]
        if sid in BOOK_SPECIES_IDS:
            remember_rumor(self.state.v2["book"], sid)
            clue = self.state.v2["book"].get("dream_clue")
            if isinstance(clue, dict) and clue.get("species") == sid:
                take_dream_clue(self.state.v2["book"])
        else:
            legendary_page(sid, self.state.v2)

    def _book_presentation(self, dt):
        events = self.state.take_book_events()
        if events:
            self.ui.book_prompt_species = events[-1]["species"]
            self.ui.book_prompt_timer = 3.0
        else:
            self.ui.book_prompt_timer = max(0.0, self.ui.book_prompt_timer - dt)
            if not self.ui.book_prompt_timer:
                self.ui.book_prompt_species = ""
        if self.ui.mode != "play" or not self.focused or self.world.id != "briar":
            return
        if self.state.slip_status(self.world) != "docked":
            return
        # The ending retitles the book; its new title is shown once the story and credits are told.
        if due_scene(self.state, self._npc_content) is not None or scene_state(self.state, "credits") == "pending":
            return
        book = self.state.v2["book"]
        title = book.get("title", "fishypedia")
        if title not in BOOK_TITLE_STATES:
            return
        seen = book.get("titles_seen", ["fishypedia"])
        if not isinstance(seen, list):
            seen = ["fishypedia"]
        for milestone in BOOK_TITLE_STATES[1:BOOK_TITLE_STATES.index(title) + 1]:
            if milestone not in seen:
                self.ui.book_ceremony = milestone
                self.ui.journal_page = 1
                self.ui.mode = "journal"
                break

    def _open_book(self):
        self.ui.mode = "journal"
        self.ui.journal_i = 0
        self.ui.journal_page = 0
        self.ui.journal_quest_i = 0
        self.ui.book_detail_page = 0
        self.ui.book_detail_pages = 1
        clue = self.state.v2["book"].get("dream_clue")
        dream_sid = clue.get("species") if isinstance(clue, dict) else None
        sid = self.ui.book_prompt_species or dream_sid
        if sid in BOOK_SPECIES_IDS:
            self.ui.book_entry_i = BOOK_SPECIES_IDS.index(sid)
            self.ui.journal_i = self.ui.book_entry_i
            self.ui.journal_page = 1
            self.ui.book_prompt_species = ""

    def _journal_keys(self, keys, dt):
        click = getattr(keys, "mouse_click", None)
        viewport = getattr(keys, "viewport", (1280, 720))
        if self.ui.book_ceremony:
            if keys.pressed & {"return", "space", "esc", "j"} or click is not None:
                book = self.state.v2["book"]
                seen = book.setdefault("titles_seen", ["fishypedia"])
                if not isinstance(seen, list):
                    seen = book["titles_seen"] = ["fishypedia"]
                if self.ui.book_ceremony not in seen:
                    seen.append(self.ui.book_ceremony)
                self.ui.book_ceremony = ""
                self.save()
                if keys.pressed & {"esc", "j"}:
                    self.ui.mode = "play"
            return
        if "esc" in keys.pressed or "j" in keys.pressed:
            self.ui.mode = "play"
            self.save()
            return
        puzzle = puzzle_quest(self.state, self.ui, self._npc_content)
        if puzzle is not None and "f" in keys.pressed:
            self._ask_bot(puzzle[0])
            return
        if puzzle is not None and puzzle[1] == "deduction" and "c" in keys.pressed:
            self._open_deduce(puzzle[0])
            return
        if "f" in keys.pressed:
            self._toggle_book_tracker()
            return
        left = keys.tap("left", dt)
        right = keys.tap("right", dt)
        if left or right:
            self.ui.journal_page = (self.ui.journal_page + (1 if right else -1)) % len(BOOK_TABS)
            self.ui.book_detail_page = 0
            self.ui.book_detail_pages = 1
            if self.ui.journal_page == 1:
                self.ui.book_entry_i = self.ui.journal_i
            return
        if keys.tap("up", dt):
            move_selection(self.state, self.ui, self._npc_content, -1)
        if keys.tap("down", dt):
            move_selection(self.state, self.ui, self._npc_content, 1)
        if self._menu_selected(keys):
            turn_page(self.state, self.ui, viewport)

    def _ask_bot(self, quest_id: str) -> None:
        """C3: the Journal's Ask Bot: his next hint on the quest's riddle or deduction."""
        from .riddles import hint
        if hint(self.state, self._npc_content, quest_id):
            self.save()

    def _open_deduce(self, quest_id: str) -> None:
        """C3: the picker for a deduction (Pounce's letter): three cats, and Choose."""
        self.ui.deduce_quest, self.ui.deduce_i, self.ui.deduce_note = quest_id, 0, ""
        self.ui.mode = "deduce"

    def _deduce_keys(self, keys, dt) -> None:
        if "esc" in keys.pressed:
            self.ui.mode = "journal"
            return
        if self._menu_selected(keys) or "c" in keys.pressed:
            self._deduce_pick()
            return
        if keys.tap("up", dt):
            self.ui.deduce_i = (self.ui.deduce_i - 1) % 3
        if keys.tap("down", dt):
            self.ui.deduce_i = (self.ui.deduce_i + 1) % 3

    def _deduce_pick(self) -> None:
        """Pick the cat in focus. The right one solves it, and play resumes with Bot's line; a
        wrong one shows its clue in the picker, which stays open, and changes nothing else."""
        from .riddles import pick, task_of, wrong_text
        ui = self.ui
        row = task_of(self.state, self._npc_content, ui.deduce_quest)
        if row is None:
            ui.mode = "journal"
            return
        cats = row[2]["npc_ids"]
        who = cats[ui.deduce_i % len(cats)]
        if pick(self.state, self._npc_content, ui.deduce_quest, who):
            ui.mode, ui.deduce_note = "play", ""
            self.save()
        else:
            ui.deduce_note = wrong_text(self.state, self._npc_content, ui.deduce_quest, who)

    def _toggle_book_tracker(self):
        sid = tracker_species(self.state, self.ui)
        if sid is None:
            if self.ui.journal_page == 2 and self.ui.book_shelf == 2:
                self._toggle_rail_trophy()
            return
        target = None if self.state.v2["book"].get("tracked") == sid else sid
        if self.state.set_shiny_tracker(target) is None:
            self.save()

    def _toggle_rail_trophy(self):
        """F on the Trophy shelf hangs the replica on this boat's rail, or takes it down (V1-37)."""
        from .bookview import trophy_items
        items = trophy_items(self.state)
        if not items:
            return
        kind, item_id = items[self.ui.book_collection_i % len(items)][:2]
        if kind == "witnessed":
            return
        if (kind, item_id) in self.state.rail_trophies():
            self.state.unmount_trophy(kind, item_id)
            self.state.toast("Taken down. The book keeps it.")
        else:
            mount = self.state.mount_legendary_replica if kind == "legendary" else self.state.mount_shiny_trophy
            refused = mount(item_id)
            if refused:
                self.state.toast(refused)
                return
            self.state.toast("Hung on the rail.")
        self.save()
