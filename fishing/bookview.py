"""Book presentation and shared geometry for drawing and pointer navigation."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .book import (BOOK_SPECIES_IDS, LEGENDARY_IDS, SPECIES_RUMORS,
                   legendary_page, shiny_tracker, species_page, tracker_unlocked)
from .data import BAIT_BY_ID, LAKES, SPECIES_BY_ID, weight_string
from .imageops import resize_rgb
from .narrative import QUEST_IDS, RIPPLE_BY_QUEST
from .units import depth, depth_range, state_units

BOOK_TABS = ("Fishypedia", "Book", "Ripples & Keepsakes", "Story", "Watch", "Week")
BOOK_TITLES = {"fishypedia": "Fishypedia", "book_of_five_waters": "The Book of Five Waters",
               "pescapedia": "Pescapedia"}
ENTRY_IDS = BOOK_SPECIES_IDS + LEGENDARY_IDS
# C1: the Book's last section, Field Notes: one page per lake, after the entries.
FIELD_NOTE_LAKES = tuple(LAKES)
BOOK_PAGE_COUNT = len(ENTRY_IDS) + len(FIELD_NOTE_LAKES)
SKETCH_CELL = (242, 235, 214)
PAPER = (232, 224, 200)
INK = (36, 58, 53)
FADED = (82, 102, 91)
OCHRE = (124, 82, 32)
RULE = (196, 183, 151)
LEATHER = (40, 64, 59)


@dataclass(frozen=True)
class BookLayout:
    x: int
    y: int
    w: int
    h: int
    tabs: tuple
    content: tuple
    columns: int
    rows: int

    @property
    def capacity(self):
        return self.columns * self.rows

    def cells(self):
        x, y, w, h = self.content
        gap = 10
        cw = (w - gap * (self.columns - 1)) // self.columns
        ch = (h - gap * (self.rows - 1)) // self.rows
        return tuple((x + col * (cw + gap), y + row * (ch + gap), cw, ch)
                     for row in range(self.rows) for col in range(self.columns))


def book_layout(width, height):
    margin = max(8, min(28, width // 35))
    x, y, w, h = margin, margin, width - margin * 2, height - margin * 2
    pad = 20 if width >= 700 else 10
    # The narrow layout widens the Fishypedia tab so its name fits beside the other five.
    weights = (0.75, 0.75, 1.65, 0.8, 0.8, 0.7) if width >= 700 else (1.2, 0.7, 1.5, 0.75, 0.75, 0.65)
    tabs, tx = [], x + pad
    for weight in weights:
        tw = int((w - pad * 2) * weight / sum(weights))
        tabs.append((tx, y + (78 if width >= 700 else 38), tw, 36 if width >= 700 else 30))
        tx += tw
    content_top = 128 if width >= 700 else 76
    content = (x + pad, y + content_top, w - pad * 2, max(54, h - content_top - 68))
    return BookLayout(x, y, w, h, tuple(tabs), content,
                      4 if width >= 960 else (3 if width >= 640 else 2),
                      3 if height >= 600 else (2 if height >= 400 else 1))


def contains(rect, point):
    x, y, w, h = rect
    return x <= point[0] < x + w and y <= point[1] < y + h


def week_rects(layout):
    x, y, w, h = layout.content
    if w < 620 or h < 300:
        return ()
    row_h = (h - 48) // 7
    return tuple((x, y + 48 + i * row_h, int(w * .42), row_h - 4) for i in range(7))


def field_notes_lake(ui):
    """The lake whose Field Notes page the Book tab shows, or None on a species or legend page."""
    index = ui.book_entry_i % BOOK_PAGE_COUNT
    return FIELD_NOTE_LAKES[index - len(ENTRY_IDS)] if index >= len(ENTRY_IDS) else None


def tracker_species(state, ui):
    """The current entry's actionable target, shared by drawing and input."""
    if ui.journal_page != 1 or ui.book_ceremony or field_notes_lake(ui) is not None:
        return None
    sid = ENTRY_IDS[ui.book_entry_i % BOOK_PAGE_COUNT]
    return sid if tracker_unlocked(state.journal, sid) else None


def puzzle_quest(state, ui, content):
    """C3: (quest id, step type) when the Story page shows a quest whose open task is a riddle or
    a deduction; it has the Ask Bot button (and a deduction its picker). Else None."""
    if content is None or ui.journal_page != 3 or ui.book_ceremony:
        return None
    from .riddles import task_of
    from .ui import journal_quest_ids
    quests = journal_quest_ids(state, content)
    if not quests:
        return None
    quest_id = quests[ui.journal_quest_i % len(quests)]
    row = task_of(state, content, quest_id)
    return (quest_id, row[2]["type"]) if row is not None else None


def book_controls(layout, state=None, ui=None, content=None):
    """Return visible named control rectangles in UI pixels for ``layout``.

    Optional ``state`` and ``ui`` expose only the selected entry's available
    tracker or trophy-rail action. Geometry is shared by rendering and input;
    this function neither changes selection nor activates a control.
    """
    controls = {
        "previous": (layout.x + layout.w - 185, layout.y + layout.h - 70, 36, 34),
        "turn": (layout.x + layout.w - 143, layout.y + layout.h - 70, 88, 34),
        "next": (layout.x + layout.w - 49, layout.y + layout.h - 70, 32, 34),
        "close": (layout.x + layout.w - 120, layout.y + 6, 110, 32),
    }
    if state is not None and ui is not None and tracker_species(state, ui):
        x, y, w, _h = layout.content
        controls["tracker"] = (x + w - 152, y, 152, 34)
    if (state is not None and ui is not None and not ui.book_ceremony
            and ui.journal_page == 2 and ui.book_shelf == 2):
        from .boat import BOATS
        model = BOATS.get(state.boat_id)
        items = trophy_items(state)
        if (items and items[ui.book_collection_i % len(items)][0] != "witnessed"
                and model is not None and "trophy_rail" in model.traits):
            controls["rail"] = (layout.x + layout.w - 352, layout.y + layout.h - 70, 152, 34)
    puzzle = puzzle_quest(state, ui, content) if state is not None and ui is not None else None
    if puzzle is not None:
        x, y, w, _h = layout.content
        controls["ask_bot"] = (x + w - 152, y, 152, 34)
        if puzzle[1] == "deduction":
            controls["deduce"] = (x + w - 372, y, 212, 34)
    return controls


def move_selection(state, ui, content, delta):
    from .ui import journal_quest_ids
    field, count = (("journal_i", len(BOOK_SPECIES_IDS)),
                    ("book_entry_i", BOOK_PAGE_COUNT),
                    ("book_collection_i", len(collection_rows(state, content, ui.book_shelf))),
                    ("journal_quest_i", len(journal_quest_ids(state, content))),
                    ("book_watch_i", len(LEGENDARY_IDS)),
                    ("book_week_i", 7))[ui.journal_page]
    setattr(ui, field, (getattr(ui, field) + delta) % max(1, count))
    ui.book_detail_page = 0
    ui.book_detail_pages = 1


def turn_page(state, ui, viewport=(1280, 720)):
    if ui.journal_page == 0:
        ui.book_entry_i = ui.journal_i
        ui.journal_page = 1
        ui.book_detail_page, ui.book_detail_pages = 0, 1
    elif ui.journal_page in (1, 3, 5):
        # Actual font metrics determine the pages; input must not impose a cap.
        ui.book_detail_page += 1
    elif ui.book_detail_page + 1 < ui.book_detail_pages:
        ui.book_detail_page += 1
    elif ui.journal_page == 2:
        ui.book_shelf = (ui.book_shelf + 1) % 3
        ui.book_collection_i = 0
        ui.book_detail_page, ui.book_detail_pages = 0, 1
    else:
        ui.book_entry_i = len(BOOK_SPECIES_IDS) + ui.book_watch_i % len(LEGENDARY_IDS)
        ui.journal_page = 1
        ui.book_detail_page, ui.book_detail_pages = 0, 1


def collection_rows(state, content, shelf):
    if shelf == 0:
        earned = set(state.narrative.ripples)
        rows = []
        for qid, rid in RIPPLE_BY_QUEST.items():
            if rid in earned:
                quest = content.quests[qid]
                rows.append((quest["title"], "Ripple", f"Remembered with {content.npcs[quest['giver_id']]['name']}."))
        for row in state.v2.get("ripples_v2", []):
            rows.append(_v2_reward_row(content, row, "ripple_id", "Ripple"))
        return rows
    if shelf == 1:
        return [_v2_reward_row(content, row, "keepsake_id", "Keepsake") for row in state.v2.get("keepsakes", [])]
    return [row[2:] for row in trophy_items(state)]


def trophy_items(state):
    """The Trophy shelf, in order: (kind, id, title, label, description). A legendary caught on a
    line earns a replica (02 §5.5); a witnessed one keeps its record and has none."""
    from .legendary import LEGENDARY_DATA
    rows = []
    for lid, page in state.v2.get("legendaries", {}).items():
        records = page.get("records", []) if isinstance(page, dict) else []
        if not isinstance(records, list) or not records:
            continue
        name = LEGENDARY_DATA.get(lid, {}).get("name", lid.replace("_", " ").title())
        if all(isinstance(r, dict) and r.get("witnessed") for r in records):
            rows.append(("witnessed", lid, name, "Legendary sighting", "Seen and recorded in the book. Nothing to mount but the memory."))
        else:
            rows.append(("legendary", lid, name, "Legendary replica", "A record in the book; a fish returned to the water."))
    book = state.v2.get("book", {})
    shinies = {sid for sid in BOOK_SPECIES_IDS
               if shiny_tracker(book, state.journal, sid)["shiny"]}
    shinies.update(c.species for c in state.well if c.shiny)
    for sid in sorted(shinies):
        sp = SPECIES_BY_ID.get(sid)
        count = shiny_tracker(book, state.journal, sid)["shiny"]
        note = f"{count} shiny catches recorded. " if count else ""
        rows.append(("shiny", sid, "✦ " + (sp.name if sp else sid.replace("_", " ").title()), "Shiny",
                     note + "A sparkling catch, remembered here. A replica can mount on a trophy rail."))
    return rows


def rail_status(state, kind, item_id):
    """What F does for this trophy on the boat the Skipper is in, as the page says it."""
    from .boat import BOATS
    if kind == "witnessed":
        return ""
    model = BOATS.get(state.boat_id)
    if model is None or "trophy_rail" not in model.traits:
        return f"The {model.name if model else 'boat'} has no trophy rail. It stays here on the page."
    if (kind, item_id) in state.rail_trophies():
        return f"On the {model.name}'s rail. F takes it down."
    return f"F hangs it on the {model.name}'s rail."


def _v2_reward_row(content, reward_id, key, kind):
    """A V1.0 Ripple or keepsake, by its registry text and the cat who gave it (V1-32)."""
    registry = getattr(content, "ripples" if kind == "Ripple" else "keepsakes", {})
    entry = registry.get(reward_id) if isinstance(reward_id, str) else None
    if entry is None:
        return _keepsake_row(reward_id, kind)
    quest = next((q for q in content.quests.values()
                  if isinstance(q.get("reward"), dict) and q["reward"].get(key) == reward_id), None)
    giver = content.name(quest["giver_id"]) if quest else None
    if kind == "Ripple":
        return (quest["title"] if quest else kind, kind,
                f"“{entry['text']}”" + (f" Remembered with {giver}." if giver else ""))
    return entry["name"], kind, f"From {giver}." if giver else "A memory kept from the water."


def _keepsake_row(row, kind):
    if isinstance(row, dict):
        return (str(row.get("name", row.get("id", kind))).replace("_", " "), kind,
                str(row.get("text", row.get("description", "A memory kept from the water."))))
    return str(row).replace("_", " ").title(), kind, "A memory kept from the water."


def _note_text(value):
    if isinstance(value, dict):
        return " · ".join(key.replace("_", " ").capitalize() + ": " + _note_text(item)
                          for key, item in value.items() if key not in {"id", "schema_version"})
    if isinstance(value, (list, tuple)):
        return "; ".join(_note_text(item) for item in value)
    return str(value).replace("_", " ")


@lru_cache(maxsize=24)
def silhouette(width, height):
    yy, xx = np.mgrid[:height, :width]
    body = ((xx - width * .54) / (width * .30)) ** 2 + ((yy - height * .5) / (height * .28)) ** 2 < 1
    tail = ((xx > width * .08) & (xx < width * .32)
            & (np.abs(yy - height * .5) < (width * .32 - xx) * .6))
    image = np.full((height, width, 3), PAPER, dtype=np.uint8)
    image[body | tail] = FADED
    image.setflags(write=False)
    return image


class BookView:
    """Paint Book pages and publish only their displayed pixel-space controls."""

    def __init__(self, owner, frame, state, ui):
        """Bind the UI painter, RGB pixel frame, game state and native menu focus."""
        self.u, self.frame, self.state, self.ui = owner, frame, state, ui
        self.layout = book_layout(frame.shape[1], frame.shape[0])
        self.controls = book_controls(self.layout, state, ui, getattr(owner, "narrative_content", None))
        self.small = owner._size(frame, "small")
        self.body = owner._size(frame, "body")
        self.head = owner._size(frame, "head")
        self.line = owner.cell(self.small)[1] + 4
        self.x, self.y, self.w, self.h = self.layout.content
        self.bottom = self.y + self.h
        self.compact = self.w < 620 or self.h < self.line * 10
        self._last_content_text = None

    def fill(self, rect, color, alpha=1):
        if alpha == 1:
            x, y, w, h = rect
            self.frame[max(0, y):y+h, max(0, x):x+w] = color
        else:
            self.u._fill(self.frame, *rect, color, alpha)

    def text(self, value, x, y, width, size=None, color=INK):
        size = self.small if size is None else size
        value = str(value)
        if y + self.u.cell(size)[1] > self.layout.y + self.layout.h - 6:
            return y
        label = value
        while label and self.u._render(label, size, color).shape[1] > width:
            value = value[:-1]
            label = value.rstrip() + "…" if value else ""
        self.u._text(self.frame, label, int(x), int(y), size, color, shadow=False)
        if color != PAPER and self.y <= y and y + self.u.cell(size)[1] <= self.bottom:
            self._last_content_text = (label, x, y, width, size, color)
        return y + self.u.cell(size)[1] + 4

    def mark_cut(self):
        """Mark the last visible content line when a later paragraph has no room."""
        previous = self._last_content_text or (
            "", self.x, self.bottom - self.line, self.w, self.small, FADED)
        label, x, y, width, size, color = previous
        self.fill((int(x), int(y), int(width), self.u.cell(size)[1]), PAPER)
        self.text(label.rstrip(" …") + " …", x, y, width, size, color)

    def lines(self, value, width):
        # Measure actual glyphs; the accessibility font is proportional.
        result = []
        for paragraph in str(value).splitlines() or [""]:
            remaining = paragraph.strip()
            while remaining:
                low, high = 1, len(remaining)
                while low < high:
                    middle = (low + high + 1) // 2
                    if self.u._render(remaining[:middle], self.small, INK).shape[1] <= width:
                        low = middle
                    else:
                        high = middle - 1
                end = low
                if end < len(remaining) and not remaining[end].isspace():
                    boundary = remaining.rfind(" ", 0, end + 1)
                    if boundary > 0:
                        end = boundary
                result.append(remaining[:end].rstrip())
                remaining = remaining[end:].lstrip()
        return result or [""]

    def paragraph(self, value, x, y, width, bottom=None):
        bottom = self.bottom if bottom is None else bottom
        lines = self.lines(value, width)
        available = max(0, (bottom - y) // self.line)
        if not available:
            self.mark_cut()
            return y
        for index, line in enumerate(lines[:available]):
            if index == available - 1 and len(lines) > available:
                line += " …"
            y = self.text(line, x, y, width)
        return y

    def footer(self, value, color=FADED):
        """Paint ``value`` in ``color`` clear of the displayed action buttons; return None."""
        width = self.controls["rail"][0] - self.x - 10 if "rail" in self.controls else self.w - 190
        self.text(value, self.x, self.bottom + 4, width, color=color)

    def text_pages(self, values, width, top):
        """Wrap the full text first, then divide it into visible lines."""
        lines = [line for value in values for line in self.lines(value, width)]
        rows = max(1, (self.bottom - top) // self.line)
        return tuple(tuple(lines[start:start + rows])
                     for start in range(0, len(lines), rows)) or ((),)

    def draw_lines(self, lines, x, top, width):
        for index, line in enumerate(lines):
            self.text(line, x, top + index * self.line, width)

    def paginated(self, title, values, width=None):
        width = self.w if width is None else width
        top = self.text(title, self.x, self.y, self.w,
                        self.small if self.compact else self.head) + 4
        pages = self.text_pages(values, width, top)
        self.ui.book_detail_pages = len(pages)
        index = self.ui.book_detail_page % len(pages)
        self.ui.book_detail_page = index
        self.draw_lines(pages[index], self.x, top, width)
        return index + 1, len(pages)

    def art(self, sid, count, rect):
        x, y, w, h = rect
        if count and sid in SPECIES_BY_ID:
            from .fishmesh import fish_card, fish_thumbnail
            if w > 128:
                image = self.u.fish_card_renderer(sid) if self.u.fish_card_renderer else fish_card(sid)
            else:
                image = fish_thumbnail(sid)
            image = resize_rgb(image, w, h)
        else:
            image = silhouette(w, h)
        self.u._blit_rgb(self.frame, image, x, y)


    def draw(self):
        """Paint the owned pixel frame, publish targets and normalize page fields; return None."""
        l = self.layout
        self.ui.book_detail_pages = 1
        self.fill((l.x - 5, l.y - 5, l.w + 10, l.h + 10), LEATHER)
        self.fill((l.x, l.y, l.w, l.h), PAPER)
        # The header names the journal itself; the Fish tab carries the Fishypedia name (#227).
        title = "Journal"
        title_size = self.head
        while title_size > 1 and self.u.cell(title_size)[1] > (36 if self.frame.shape[1] >= 700 else 26):
            title_size -= 1
        from .botidentity import book_credit, name as bot_name
        credit_size = self.small
        while credit_size > 1 and self.u.cell(credit_size)[1] > (22 if self.frame.shape[1] >= 700 else 14):
            credit_size -= 1
        if self.frame.shape[1] < 700:
            # Keep the compact three-line quest overview: the name shares the
            # title row instead of taking height from the page's text.
            credit = bot_name(self.state)
            credit_w = self.u._render(credit, credit_size, INK).shape[1]
            self.text(title, self.x, l.y + 9, self.w - 142 - credit_w, title_size)
            self.text(credit, self.x + self.w - 130 - credit_w, l.y + 15, credit_w, credit_size)
        else:
            self.text(title, self.x, l.y + 9, self.w - 130, title_size)
            self.text(book_credit(self.state), self.x, l.y + 48, self.w, credit_size)
        self.text("× Close", l.x + l.w - 112, l.y + 12, 102)
        for index, rect in enumerate(l.tabs):
            active = index == self.ui.journal_page
            self.fill(rect, LEATHER if active else (218, 210, 185))
            label = BOOK_TABS[index]
            if self.frame.shape[1] < 700 and index == 2:
                label = "Ripples"
            self.text(label, rect[0] + 7, rect[1] + 5, rect[2] - 14,
                      color=PAPER if active else INK)
            # Short stitches keep the tabs distinct without an animated texture.
            for stitch in range(rect[0] + 8, rect[0] + rect[2] - 5, 15):
                self.fill((stitch, rect[1] + rect[3] - 3, 5, 1), RULE)
            if not self.ui.book_ceremony:
                self.ui.pointer.add(rect, "tab", value=index)
        if self.ui.book_ceremony:
            self.ceremony()
            self.ui.pointer.add(l.content, "activate")
        else:
            (self.grid, self.entry, self.shelf, self.story, self.watch, self.week)[self.ui.journal_page]()
        for name, rect in self.controls.items():
            if self.ui.book_ceremony and name not in {"close", "turn"}:
                continue
            action = {"previous": "book_previous", "next": "book_next", "turn": "book_turn",
                      "tracker": "book_tracker", "rail": "book_tracker", "close": "back",
                      "ask_bot": "book_ask_bot", "deduce": "book_deduce"}[name]
            if self.ui.book_ceremony and name == "turn":
                action = "activate"
            self.ui.pointer.add(rect, action)
            if name != "close":
                self.fill(rect, (218, 210, 185))
                if name == "tracker":
                    sid = tracker_species(self.state, self.ui)
                    active = self.state.v2["book"].get("tracked") == sid
                    bindings = self.state.v2["settings"]["key_bindings"]
                    key = "X" if self.ui.input_device == "gamepad" else bindings["set_line"].upper()
                    label = key + (" · Stop tracking" if active else " · Track shiny")
                elif name == "rail":
                    item = trophy_items(self.state)[self.ui.book_collection_i][:2]
                    label = "Take down" if item in self.state.rail_trophies() else "Hang on rail"
                elif name in ("ask_bot", "deduce"):
                    # C3: Ask Bot (the set-line key, X on a pad); a deduction's picker (the hail key).
                    from .uistrings import ui_text
                    bindings = self.state.v2["settings"]["key_bindings"]
                    pad = self.ui.input_device == "gamepad"
                    key = ("X" if pad else bindings["set_line"].upper()) if name == "ask_bot" else (
                        "RB" if pad else bindings["hail"].upper())
                    label = key + " · " + ui_text("ui.journal.ask_bot" if name == "ask_bot" else "ui.deduce.title")
                else:
                    label = "Continue" if self.ui.book_ceremony else {"previous": "‹", "turn": "Turn", "next": "›"}[name]
                size = self.small
                while size > 1 and (self.u.cell(size)[1] > rect[3] - 8
                        or self.u._render(label, size, INK).shape[1] > rect[2] - 8):
                    size -= 1
                glyphs = self.u._render(label, size, INK)
                self.text(label, rect[0] + (rect[2] - glyphs.shape[1]) // 2,
                          rect[1] + (rect[3] - glyphs.shape[0]) // 2, rect[2] - 8, size)
        foot = ("D-pad choose · Left/right tabs · A opens / turns · B closes"
                if self.ui.input_device == "gamepad" else
                "Hover / click to choose · Wheel browses · Enter opens / turns · J closes")
        # Shortcut hints have a fixed footer row. Keep tall accessibility glyphs
        # inside that row instead of treating the hint as overflowing content.
        hint_size = self.small
        while hint_size > 1 and self.u.cell(hint_size)[1] > 26:
            hint_size -= 1
        self.text(foot, self.x, l.y + l.h - 32, self.w, hint_size)

    def grid(self):
        """Draw the grid and publish native species focus plus entry activation; return None."""
        self.ui.journal_i %= len(BOOK_SPECIES_IDS)
        start = self.ui.journal_i // self.layout.capacity * self.layout.capacity
        for index, rect in enumerate(self.layout.cells(), start):
            if index >= len(BOOK_SPECIES_IDS):
                break
            sid = BOOK_SPECIES_IDS[index]
            count = self.state.journal.get(sid, {}).get("count", 0)
            if index == self.ui.journal_i:
                self.fill(rect, OCHRE)
            x, y, w, h = rect
            self.fill((x + 2, y + 2, w - 4, h - 4), (242, 235, 214))
            ah = max(18, min(66, h - self.line * 2 - 12))
            aw = min(w - 16, ah * 2)
            self.art(sid, count, (x + (w - aw) // 2, y + 5, aw, ah))
            sp = SPECIES_BY_ID.get(sid)
            label = sp.name if count and sp else SPECIES_RUMORS[sid].folk_name
            self.text(label, x + 8, y + ah + 8, w - 16)
            self.text(f"{count} caught" if count else "What we heard", x + 8,
                      y + ah + 8 + self.line, w - 16, color=FADED)
            self.ui.pointer.add(rect, "book_turn", "journal_i", index)
        seen = sum(1 for sid in BOOK_SPECIES_IDS if self.state.journal.get(sid, {}).get("count", 0))
        count = len(BOOK_SPECIES_IDS)
        self.footer(f"{seen}/{count} identified · Fish {self.ui.journal_i + 1}/{count} · Enter reads this page", OCHRE)

    def entry(self):
        self.ui.book_entry_i %= BOOK_PAGE_COUNT
        lake = field_notes_lake(self.ui)
        if lake is not None:
            return self.field_notes(lake)
        sid = ENTRY_IDS[self.ui.book_entry_i]
        if sid in LEGENDARY_IDS:
            return self.legendary(sid)
        rec = self.state.journal.get(sid, {})
        page = species_page(self.state.v2["book"], sid, rec.get("count", 0), rec,
                            remember=False)
        name = page["name"] or page["folk_name"]
        stage = page["stage"].replace("_", " ").upper()
        stats = f"{page['count']} caught  ·  Best {weight_string(page['best_weight'])}"
        heard = ('“' + page["heard"]["text"] + '”', "— " + page["heard"]["teller"])
        heard += tuple("Bot's dream · " + str(dream.get("text", ""))
                       for dream in page["dreams"] if isinstance(dream, dict))
        details = []
        tracker = shiny_tracker(self.state.v2["book"], self.state.journal, sid)
        if tracker["unlocked"]:
            if tracker["tracked"]:
                unit = "catch" if tracker["remaining"] == 1 else "catches"
                details.append(f"Shiny Tracker · TRACKING · guaranteed within {tracker['remaining']} more {unit}.")
            else:
                details.append("Shiny Tracker · Ready. Track this species with the button above.")
            details.append(f"{tracker['since_shiny']} catches since its last shiny. Switching targets keeps this count.")
        else:
            details.append("Shiny Tracker unlocks at Verified: five catches of this species.")
        details.append(f"✦ Shinies recorded: {tracker['shiny']} · Base chance 1 in 64 · 3× sale value.")
        if page["best_bait"]:
            details.append("Best bait: " + BAIT_BY_ID[page["best_bait"]].name)
        sp = SPECIES_BY_ID.get(sid)
        if page["tracker_unlocked"] and sp:
            details.append(f"Verified · {depth_range(sp.depth[0], sp.depth[1], state_units(self.state))} · {sp.pref_time}")
        found = page["found"]
        # Old saves may have only journal conditions until their first new catch.
        if not found and rec.get("count"):
            found = [{key: rec.get(key, "") for key in ("zone", "bait", "band")}]
        notes = []
        for row in found:
            if not isinstance(row, dict):
                continue
            note = " · ".join(str(row[k]).replace("_", " ") for k in ("zone", "bait", "band") if row.get(k))
            if row.get("lake_id"):
                lake = LAKES.get(row["lake_id"], {}).get("name", row["lake_id"].title())
                note = lake + " · " + note
            if "depth_m" in row:
                note += " · " + depth(row["depth_m"], state_units(self.state))
            if "weight" in row:
                note += f" · {weight_string(row['weight'])}"
            notes.append(note)
        if not notes:
            other_lakes = sp.lakes if sp and self.u.world.id not in sp.lakes else ()
            notes.append("Find this one on " + " or ".join(LAKES[lake]['name'] for lake in other_lakes) + "."
                         if other_lakes
                         else "No catch yet. A place to begin, and room for your own notes.")
        if self.compact:
            title_width = self.w - 162 if tracker["unlocked"] else self.w
            top = self.text(name, self.x, self.y, title_width) + 4
            if tracker["unlocked"]:
                top = max(top, self.y + 38)
            sections = (("What we heard", heard),
                        ("What we found", (stats, *notes)),
                        ("Field notes", (stage, *details)))
            pages = [(label, lines) for label, values in sections
                     for lines in self.text_pages(values, self.w, top)]
            index = self.ui.book_detail_page % len(pages)
            self.ui.book_detail_page, self.ui.book_detail_pages = index, len(pages)
            label, lines = pages[index]
            self.draw_lines(lines, self.x, top, self.w)
            self.footer(f"{label} {index + 1}/{len(pages)}")
            return
        title_bottom = self.text(name, self.x, self.y,
                                 self.w - (370 if tracker["unlocked"] else 210), self.head)
        stamp = (self.x + self.w - (360 if tracker["unlocked"] else 200), self.y,
                 200, max(34, self.line + 6))
        self.fill(stamp, OCHRE if page["mastered"] else LEATHER)
        self.text(stage, stamp[0] + 9, stamp[1] + 3, stamp[2] - 18, color=PAPER)
        top = self.text(stats, self.x, max(title_bottom + 4, stamp[1] + stamp[3] + 4),
                        self.w, color=OCHRE) + 12
        cw = (self.w - 48) // 2
        left_top = self.text("What we heard", self.x, top, cw, self.body)
        art_h = min(112, max(25, (self.bottom - left_top) // 3))
        self.art(sid, page["count"], (self.x, left_top + 4, art_h * 2, art_h))
        left_top += art_h + 12
        rx = self.x + cw + 48
        right_top = self.text("What we found", rx, top, cw, self.body)
        left = self.text_pages(heard, cw, left_top)
        right = self.text_pages((*details, *notes), cw, right_top)
        count = max(len(left), len(right))
        index = self.ui.book_detail_page % count
        self.ui.book_detail_page, self.ui.book_detail_pages = index, count
        self.draw_lines(left[index % len(left)], self.x, left_top, cw)
        self.draw_lines(right[index % len(right)], rx, right_top, cw)
        self.footer(f"Entry {self.ui.book_entry_i + 1}/{len(ENTRY_IDS)} · Page {index + 1}/{count}")

    def field_notes(self, lake):
        """C1: a lake's page of Bot's sketches, each drawing in its cell; a sound's caption under
        it. A witness drawing left with a gap shows only what Bot drew; it fills in once finished."""
        from .sketchart import GAP, art
        from .sketches import SOUNDS, page
        from .soundscape import caption
        from .uistrings import ui_text
        title = ui_text("ui.book.field_notes")
        top = self.text(title, self.x, self.y, self.w, self.small if self.compact else self.head)
        top = self.text(LAKES[lake]["name"], self.x, top, self.w, color=OCHRE) + 6
        number = f"{title} {FIELD_NOTE_LAKES.index(lake) + 1}/{len(FIELD_NOTE_LAKES)}"
        rows = page(self.state, lake)
        if not rows:
            self.paragraph(ui_text("ui.book.field_notes.empty"), self.x, top, self.w)
            self.footer(number)
            return
        cols = 1 if self.w < 420 else (2 if self.compact or self.w < 760 else 3)
        gap = 12
        cw = (self.w - gap * (cols - 1)) // cols
        caption_h = self.u.cell(self.small)[1] + 6
        rows_needed = (len(rows) + cols - 1) // cols
        fit = (self.bottom - top - gap * (rows_needed - 1)) // rows_needed
        ch = min((cw - 12) // 2 + caption_h + 12, max(fit, caption_h + 52, 40))
        ch = min(ch, max(40, self.bottom - top))
        per = cols * max(1, (self.bottom - top + gap) // (ch + gap))
        count = (len(rows) + per - 1) // per
        index = self.ui.book_detail_page % count
        self.ui.book_detail_page, self.ui.book_detail_pages = index, count
        for i, (subject, row) in enumerate(rows[index * per:(index + 1) * per]):
            cx, cy = self.x + (i % cols) * (cw + gap), top + (i // cols) * (ch + gap)
            self.fill((cx, cy, cw, ch), SKETCH_CELL)
            ah = max(10, ch - caption_h - 12)
            aw = min(cw - 12, ah * 2)
            ah = aw // 2
            self.u._pencil(self.frame, art(subject, row.get("variant")), GAP if row.get("gap") else 1.0,
                           cx + (cw - aw) // 2, cy + 6, aw, ah)
            if subject in SOUNDS:
                self.text(caption(subject), cx + 6, cy + ch - caption_h, cw - 12, color=FADED)
        self.footer(number + (f" · Page {index + 1}/{count}" if count > 1 else ""))

    def legendary(self, sid):
        """Draw a saved first-hand legendary record beside its procedural photo."""
        page = legendary_page(sid, self.state.v2, remember=False)
        values = ["RECORDED" if page["verified"] else "A LAKE STORY",
                  '“' + page["story"] + '” — ' + page["teller"]]
        for index, record in enumerate(page["records"], 1):
            values.append(f"Record {index}/{len(page['records'])} · {weight_string(record.get('weight', 0))} · {record.get('zone', '')}")
            values.append("Eligibility notes: " + _note_text(record["eligibility"])
                          if record.get("eligibility") else "A memory of the fish, safely returned.")
        if not page["records"]:
            values.append("No first-hand record yet.")
        width = None
        if page["records"] and not self.compact:
            # The photo from the latest record, in its print border (V1-37).
            from .encounterview import photo_caption, photo_frame
            photo_w = min(int(self.w * 0.40), 340)
            top = self.y + self.u.cell(self.head)[1] + 8
            if top + photo_w * 0.8 < self.bottom:
                photo_frame(self.u, self.frame, self.state, sid, self.x + self.w - photo_w, top, photo_w,
                            photo_caption(sid, page["records"][-1]))
                width = self.w - photo_w - 24
        index, count = self.paginated(sid.replace("_", " ").title(), values, width)
        self.footer(f"Page {index}/{count} · Enter turns")

    def shelf(self):
        """Draw the selected collection shelf; Trophies uses ``trophy()`` for its replica and rail."""
        names = ("Ripples", "Keepsakes", "Trophies")
        rows = collection_rows(self.state, self.u.narrative_content, self.ui.book_shelf)
        width = None
        if rows:
            self.ui.book_collection_i %= len(rows)
            title, kind, description = rows[self.ui.book_collection_i]
            values = (title, f"{kind} · {self.ui.book_collection_i+1}/{len(rows)}", description)
            if self.ui.book_shelf == 2:
                item = trophy_items(self.state)[self.ui.book_collection_i]
                status = rail_status(self.state, item[0], item[1])
                values += (status,) if status else ()
                width = self.trophy(item[0], item[1])
        else:
            values = ("A little room for the memories still to come.",)
        index, count = self.paginated("The keepsake shelf · " + names[self.ui.book_shelf], values, width)
        self.footer(f"Page {index}/{count} · Turn / shelf")

    def trophy(self, kind, item_id):
        """The replica's picture beside the shelf's text and, when something hangs on this
        boat's rail, the rail itself (V1-37). Returns the width left for the text."""
        if self.compact or kind == "witnessed":
            return None
        from .replica import picture, rail_view
        pw = min(int(self.w * 0.40), 340)
        top = self.y + self.u.cell(self.head)[1] + 8
        ph = int(pw * 0.62)
        if top + ph > self.bottom:
            return None
        x = self.x + self.w - pw
        self.u._blit_rgb(self.frame, picture(kind, item_id, pw, ph), x, top)
        if self.state.rail_trophies():
            view = rail_view(self.state, 240)
            side = min(pw, self.bottom - (top + ph + 12))
            if view is not None and side >= 96:
                self.u._blit_rgb(self.frame, resize_rgb(view, side, side), x + (pw - side) // 2, top + ph + 12)
        return self.w - pw - 24

    def story_pages(self):
        """Lay out every quest field before choosing a visible page."""
        from .ui import journal_quest_ids, quest_journal_details
        quests = journal_quest_ids(self.state, self.u.narrative_content)
        index = self.ui.journal_quest_i % len(quests)
        detail = quest_journal_details(self.state, self.u.narrative_content, quests[index])
        compact = self.compact
        width = self.w if compact else (self.w - 40) // 2
        top = self.y + self.u.cell(self.small if compact else self.head)[1] + 12
        rows = max(1, (self.bottom - top) // self.line)
        values = {
            "chapter": f"Chapter {self.state.v2['story']['chapter']} · {len(set(self.state.narrative.ripples))}/10 Ripples · Quest {index+1}/{len(quests)}",
            "title": detail["title"], "status": "Status: " + detail["status"],
            "giver": "Giver: " + detail["giver"], "objective": "Objective: " + detail["objective"],
            "progress": "Progress: " + detail["progress"],
            "prerequisites": "Prerequisites: " + detail["prerequisites"],
            "bot": detail["latest_bot_note"] or "No Bot notes yet.",
            "guardian": detail["guardian_status"],
            "reminder": "Declined? Re-hail. Missed windows repeat; no expiry.",
        }
        # A multi-task quest's done tasks, ticked, sit above its current one; its cats' favors below (B6, B11).
        first = ("chapter", "title", "status", "giver", "objective", "progress", "prerequisites")
        if detail.get("checklist"):
            values["checklist"] = "\n".join(detail["checklist"])
            first = first[:4] + ("checklist",) + first[4:]
        if detail.get("solved_alone"):
            from .uistrings import ui_text
            values["solved"] = ui_text("ui.book.solved_alone")  # C3: its riddles, without a hint
            first = first[:3] + ("solved",) + first[3:]
        if detail.get("favors"):
            values["favors"] = detail["favors"]
            first += ("favors",)
        if detail.get("satchel"):
            values["satchel"] = "\n".join(detail["satchel"])  # B2: the active quest's Satchel strip
            first += ("satchel",)
        rest = ("bot", "guardian", "reminder")
        groups = (first + rest,) if compact else (first, rest)
        lines = [[line for key in group for line in self.lines(values[key], width)]
                 for group in groups]
        pages = tuple(tuple(tuple(column[start:start + rows]) for column in lines)
                      for start in range(0, max(map(len, lines)), rows))
        if compact:
            # Keep the original three-line overview. Its abbreviated labels are
            # also present in full in the following measured, wrapped pages.
            overview = tuple(values[key] for key in ("title", "progress", "guardian"))
            pages = ((overview[:rows],),) + pages
        return pages, top, width

    def story(self):
        pages, top, width = self.story_pages()
        page = self.ui.book_detail_page % len(pages)
        self.ui.book_detail_page, self.ui.book_detail_pages = page, len(pages)
        self.text("Lake Whispers & Ripples", self.x, self.y, self.w,
                  self.small if self.compact else self.head)
        for column, lines in enumerate(pages[page]):
            for row, line in enumerate(lines):
                self.text(line, self.x + column * (width + 40), top + row * self.line, width)
        self.footer(f"Page {page + 1}/{len(pages)} · Enter turns")

    def watch(self):
        from . import legendary
        sid = LEGENDARY_IDS[self.ui.book_watch_i % len(LEGENDARY_IDS)]
        world = getattr(self.u, "world", getattr(self.state, "_world", None))
        card = legendary.watch_card(self.state, sid, world=world)
        values = card.lines()
        index, count = self.paginated("Watch cards · " + sid.replace("_", " ").title(), values)
        self.footer(f"Watch {self.ui.book_watch_i + 1}/{len(LEGENDARY_IDS)} · Page {index}/{count}")

    def week(self):
        """Draw the selected day's forecast and publish native day-row focus; return None."""
        from . import calendar
        state, ui = self.state, self.ui
        today = calendar.day_number(state.game_minutes)
        first = today // 7 * 7
        selected = first + ui.book_week_i % 7
        special = calendar.lake_day(state.lake_id, selected * 1440)
        values = [special.name + f" · {special.band} catches ×{special.multiplier:g}" if special else "A quiet lake day."]
        if selected % 7 == calendar.CALENDAR_DATA['cookout']['weekday']:
            values += ["Landing Cookout · 5–8 PM", "All lake friends gather. Bring one ordinary fish for a pantry gift; no cost for missing it."]
        values += ["Forecast · dawn to dawn", *calendar.forecast_text(state, selected),
                   "Days begin at 6 AM. Rain is shown as drizzle. Rare-weather opportunities repeat daily; story and equipment gates still apply."]
        title = f"{calendar.WEEKDAYS[selected % 7]} · Day {selected + 1}"
        rects = week_rects(self.layout)
        if not rects:
            index, count = self.paginated(f"Week {first // 7 + 1} · " + title, values)
        else:
            self.text(f"Week {first // 7 + 1} · {state._world.name}", self.x, self.y, self.w, self.body)
            for i, rect in enumerate(rects):
                day = first + i
                event = calendar.lake_day(state.lake_id, day * 1440)
                label = calendar.WEEKDAYS[i][:3] + (" · Today" if day == today else "")
                label += " · " + ("Cookout" if i == calendar.CALENDAR_DATA['cookout']['weekday'] else event.name if event else "Quiet day")
                self.fill(rect, LEATHER if i == ui.book_week_i % 7 else (218, 210, 185))
                size = self.small
                while size > 1 and self.u.cell(size)[1] > rect[3] - 8:
                    size -= 1
                self.text(label, rect[0] + 8, rect[1] + 4, rect[2] - 16, size,
                          PAPER if i == ui.book_week_i % 7 else INK)
                ui.pointer.add(rect, "focus", "book_week_i", i)
            x = self.x + rects[0][2] + 24
            width = self.w - rects[0][2] - 24
            top = self.text(title, x, self.y + 48, width, self.body) + 8
            pages = self.text_pages(values, width, top)
            ui.book_detail_pages = len(pages)
            page = ui.book_detail_page % len(pages)
            ui.book_detail_page = page
            self.draw_lines(pages[page], x, top, width)
            index, count = page + 1, len(pages)
        self.footer(f"Day {selected + 1} · Forecast {index}/{count} · Enter turns")

    def ceremony(self):
        if self.compact:
            y = self.text(BOOK_TITLES[self.ui.book_ceremony], self.x, self.y, self.w)
            self.paragraph("The water kept its stories. You kept your notes.", self.x, y + 4, self.w)
            self.footer("Enter / A to continue", OCHRE)
            return
        y = self.y + max(4, self.h // 5)
        y = self.text("A new name for these pages", self.x, y, self.w, self.body, OCHRE)
        y = self.text(BOOK_TITLES[self.ui.book_ceremony], self.x, y + 18, self.w, self.head)
        y = self.paragraph("The water kept its stories. You kept your notes.", self.x, y + 24, self.w)
        self.text("Enter / A or click to turn the title page", self.x, y + 18, self.w, color=OCHRE)


def book_gallery(destination, *, text=None, world=None):
    """The --shots book matrix, plus a warmed presentation benchmark."""
    import json
    from pathlib import Path
    import resource
    import time
    from .platform import Text
    from .pngsave import write_png
    from .sim import Catch, State
    from .ui import UI, UIState
    from .world import World

    own_text = text is None
    text = Text() if own_text else text
    world = World() if world is None else world
    out = Path(destination)
    out.mkdir(parents=True, exist_ok=True)
    state = State.new(world, seed=712)
    for sid, count in zip(BOOK_SPECIES_IDS[:6], (1, 3, 5, 10, 0, 1)):
        for _ in range(count):
            state._note_journal(Catch(sid, .75, 1, 0, "flats", "worm", 8,
                                      depth_m=2.5, catch_game_minute=480))
    state._note_journal(Catch("old_lantern", 24, 1, 0, "landing", "shad", 21,
                              legendary=True))
    state.v2["book"]["species"]["bluegill"]["shiny"] = 1
    state.v2["keepsakes"] = [{"name": "Reed knot", "text": "A little knot, tied at the landing."}]
    state.narrative.ripples = list(RIPPLE_BY_QUEST.values())
    state.narrative.bot_journal = ["Bot: The flats were quiet this morning. I kept the notes."]
    state.v2["legendaries"]["old_lantern"]["clues"] = [
        {"zone": "landing", "band": "night", "bait": "shad"}]
    state.toasts.clear()
    renderer = UI(text, world)
    frames = []
    try:
        for tab, name in enumerate(("fish", "entry", "keepsakes", "story", "watch")):
            for size, suffix in ((0, "small"), (2, "large")):
                state.v2["settings"]["text_size"] = size
                panel = UIState(mode="journal", journal_page=tab, book_entry_i=3)
                frame = np.full((720, 1280, 3), LEATHER, dtype=np.uint8)
                renderer.draw(frame, state, panel)
                write_png(out / f"book-{name}-{suffix}.png", frame)
                frames.append(resize_rgb(frame, 640, 360))
        state.v2["settings"]["text_size"] = 2
        for name, panel in (
            ("legendary", UIState(mode="journal", journal_page=1, book_entry_i=len(BOOK_SPECIES_IDS))),
            ("trophies", UIState(mode="journal", journal_page=2, book_shelf=2)),
            ("keepsake-shelf", UIState(mode="journal", journal_page=2, book_shelf=1)),
            ("ceremony", UIState(mode="journal", journal_page=1, book_ceremony="book_of_five_waters")),
        ):
            frame = np.full((720, 1280, 3), LEATHER, dtype=np.uint8)
            renderer.draw(frame, state, panel)
            write_png(out / f"book-{name}.png", frame)
        write_png(out / "book-contact-sheet.png", np.concatenate([
            np.concatenate(frames[index:index+2], axis=1) for index in range(0, 10, 2)
        ], axis=0))
        quest_index = next((index for index, qid in enumerate(QUEST_IDS)
            if renderer.narrative_content.quests[qid]["objective"]["type"] == "line_scout_check"), 0)
        compact_cases = (
            ("fish", UIState(mode="journal")),
            ("entry", UIState(mode="journal", journal_page=1)),
            ("shelf", UIState(mode="journal", journal_page=2)),
            ("keepsake", UIState(mode="journal", journal_page=2, book_shelf=1)),
            ("trophies", UIState(mode="journal", journal_page=2, book_shelf=2)),
            ("story", UIState(mode="journal", journal_page=3, journal_quest_i=quest_index)),
            ("watch", UIState(mode="journal", journal_page=4)),
            ("legendary", UIState(mode="journal", journal_page=1, book_entry_i=len(BOOK_SPECIES_IDS))),
            ("unrecorded", UIState(mode="journal", journal_page=1, book_entry_i=len(BOOK_SPECIES_IDS) + 1)),
            ("ceremony", UIState(mode="journal", book_ceremony="book_of_five_waters")),
        )
        for size, accessibility in ((0, False), (1, False), (2, False), (2, True)):
            state.v2["settings"]["text_size"] = size
            state.v2["settings"]["dyslexia_font"] = accessibility
            for name, panel in compact_cases:
                panel.book_detail_page = 0
                frame = np.full((270, 480, 3), LEATHER, dtype=np.uint8)
                renderer.draw(frame, state, panel)
                compact_frames = []
                for index in range(panel.book_detail_pages):
                    panel.book_detail_page = index
                    frame = np.full((270, 480, 3), LEATHER, dtype=np.uint8)
                    renderer.draw(frame, state, panel)
                    compact_frames.append(frame)
                if len(compact_frames) % 2:
                    compact_frames.append(np.full_like(frame, LEATHER))
                sheet = np.concatenate([
                    np.concatenate(compact_frames[index:index+2], axis=1)
                    for index in range(0, len(compact_frames), 2)
                ], axis=0)
                suffix = "-accessible" if accessibility else ""
                write_png(out / f"book-{name}-compact-text{size}{suffix}.png", sheet)
                if name == "story" and size == 2 and not accessibility:
                    write_png(out / "book-story-compact.png", sheet)
        state.v2["settings"]["dyslexia_font"] = False
        # Tracker fixtures travel with --shots; compact pages include the full
        # counter explanation with the largest accessibility font.
        target = BOOK_SPECIES_IDS[2]
        state.v2["book"]["species"][target].update({"since_shiny": 49, "shiny": 1})
        for active, width, height, accessibility, name in (
            (False, 1280, 720, False, "tracker-ready"),
            (True, 1280, 720, False, "tracker-one-left"),
            (True, 480, 270, True, "tracker-compact-accessible"),
        ):
            state.v2["settings"].update({"text_size": 2 if accessibility else 1,
                                          "dyslexia_font": accessibility})
            state.set_shiny_tracker(target if active else None)
            state.toasts.clear()
            panel = UIState(mode="journal", journal_page=1, book_entry_i=2)
            frame = np.full((height, width, 3), LEATHER, dtype=np.uint8)
            renderer.draw(frame, state, panel)
            pages = []
            for index in range(panel.book_detail_pages if accessibility else 1):
                panel.book_detail_page = index
                frame = np.full((height, width, 3), LEATHER, dtype=np.uint8)
                renderer.draw(frame, state, panel)
                pages.append(frame)
            if accessibility:
                if len(pages) % 2:
                    pages.append(np.full_like(frame, LEATHER))
                frame = np.concatenate([np.concatenate(pages[i:i+2], axis=1)
                                        for i in range(0, len(pages), 2)], axis=0)
            write_png(out / f"book-{name}.png", frame)
        state.v2["settings"].update({"text_size": 2, "dyslexia_font": False})
        timings = []
        for index in range(150):
            panel = UIState(mode="journal", journal_page=index % len(BOOK_TABS), book_entry_i=3)
            frame = np.full((720, 1280, 3), LEATHER, dtype=np.uint8)
            start = time.perf_counter()
            renderer.draw(frame, state, panel)
            if index >= 10:
                timings.append((time.perf_counter() - start) * 1000)
        report = {"frames": len(timings), "resolution": [1280, 720],
                  "p50_ms": round(float(np.percentile(timings, 50)), 2),
                  "p95_ms": round(float(np.percentile(timings, 95)), 2),
                  "peak_rss_mib": round(__import__("fishing.verify", fromlist=["rss_bytes"]).rss_bytes() / 1024**2, 1),
                  "text_cache_mb": round(text.cache_bytes / 1e6, 2),
                  "tabs": list(BOOK_TABS), "text_sizes": [0, 1, 2],
                  "benchmark_text_size": 2,
                  "scope": "Warmed book compositions; excludes the lake renderer"}
        (out / "book-benchmark.json").write_text(json.dumps(report, indent=2) + "\n")
        print("book shots / benchmark: " + json.dumps(report))
        return report
    finally:
        if own_text:
            text.close()
