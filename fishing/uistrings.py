"""The expansion's new UI strings, by id (docs/v1/expansion C0 §4, D-LOCALIZATION).

The game's existing English UI text is the source of the localized inventory, so it never
changes (D12). Every new string gets its own id here, word for word from the script, and no
placeholder: a toast shows an item's icon and name beside its text, never inside it. Quest
items' names and descriptions (`ui.item.*`) live with the items in quest_items.json (B2).
`python -m fishing.content --strings` lists these with the script's lines.
"""

UI_STRINGS = {
    "ui.satchel.title": 'Satchel',
    "ui.satchel.empty": 'Nothing in the satchel.',
    "ui.satchel.added": 'Added to the satchel',
    "ui.satchel.given": 'Handed over',
    "ui.controls.sketch": 'Sketch',
    "ui.sketch.prompt": 'Sketch this',
    "ui.book.field_notes": 'Field Notes',
    "ui.book.field_notes.empty": 'Nothing drawn here yet.',
    "ui.book.solved_alone": 'Solved without help',
    "ui.journal.ask_bot": 'Ask Bot',
    "ui.journal.favors": 'Favors',
    "ui.hail.show_fish": 'Show fish',
    "ui.hail.joke": 'Got a bad joke?',
    "ui.hail.ask_reeds": 'Ask about the reeds',
    "ui.livewell.release_here": 'Release here',
    "ui.throttle.slow": 'Going slowly on purpose',
    "ui.follow.keep_up": 'Keep up',
    "ui.place.after_dark": 'After dark',
    "ui.place.hang_birdhouse": 'Hang the birdhouse',
    "ui.place.hang_lantern": 'Hang the lantern',
    "ui.place.set_buoy": 'Set the buoy',
    "ui.place.refill_lamp": 'Refill the lamp',
    "ui.place.set_jug": 'Set the jug',
    "ui.place.scatter_crumbs": 'Scatter the crumbs',
    "ui.place.tie_mooring": 'Tie the mooring',
    "ui.deduce.title": 'Who is it for?',
    "ui.deduce.choose": 'Choose',
    "ui.sound.drum": 'A drum grunts under the boat.',
    "ui.save.older_story": 'This save is from an earlier version of the story. Start a new game?',
}

# Length limits for new UI strings (expansion prompt, M4): 48 characters, 70 for descriptions
# (`.desc`) and sound captions (`ui.sound.*`), 90 for save messages (`ui.save.*`).
UI_LIMITS = (("ui.save.", 90), ("ui.sound.", 70))
UI_DEFAULT_LIMIT = 48
UI_DESC_LIMIT = 70


def ui_limit(string_id: str) -> int:
    for prefix, limit in UI_LIMITS:
        if string_id.startswith(prefix):
            return limit
    return UI_DESC_LIMIT if string_id.endswith(".desc") else UI_DEFAULT_LIMIT


def ui_text(string_id: str) -> str:
    """The English text of a new UI string."""
    return UI_STRINGS[string_id]
