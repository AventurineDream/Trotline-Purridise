"""Build E-IMPLEMENTATION-PROMPT.md from tools/src/E-PROMPT.md and the approved plan.

The prompt's prose is hand-written in tools/src/E-PROMPT.md. Its appendices are generated
here from quest-map.json and the C0-C5 script files, so they can't drift from the plan:

  <!-- MECH-INDEX -->   which tasks use each mechanic
  <!-- QUESTS -->       one acceptance row per quest
  <!-- FACTS -->        every [F] line, its condition and its fallback

Run after questmap.py and build.py:  python3 docs/v1/expansion/tools/prompt.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
SRC = HERE / "src" / "E-PROMPT.md"
DEST = OUT / "E-IMPLEMENTATION-PROMPT.md"

MECH_ORDER = ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B9", "B10", "B11", "B12",
              "B13", "C1", "C2", "C3"]
MECH_NAMES = {
    "B1": "Livewell hand-offs (`show_fish`, `release_fish`)",
    "B2": "Quest items: satchel, `fetch`, `deliver`, `trade`",
    "B3": "Retrieve (Bot fishes a thing out)",
    "B4": "Place (and the reverse: collect a prop)",
    "B5": "Observe (windows, weather, short waits, scripted beats)",
    "B6": "Multi-task quests (every main quest)",
    "B7": "Catch filter `min_soak_minutes`",
    "B8": "`cook_bait`",
    "B9": "`max_speed`",
    "B10": "Ask around; weekday turn-in",
    "B11": "Task rewards and the friendship ledger (every quest)",
    "B12": "Line depth band; `lines_out`",
    "B13": "Gatherings (bring a dish; place-and-time gatherings)",
    "C1": "Field Sketches and Field Notes",
    "C2": "Moving neighbors (follow, lead, race)",
    "C3": "Riddle spots and Bot's hint ladder",
}
MOD_NAMES = {"N": "night", "D": "dawn/dusk", "W": "weather", "B": "Bot ability",
             "X": "cross-lake", "L": "Lake Day line"}

# Save keys a task's mechanic writes, beyond the B6/B11 keys every task writes.
SAVE_BY_MECH = {
    "B1 show_fish": "`progress.data` (species shown)",
    "B2": "`v2.satchel`",
    "B3": "`v2.satchel`, `progress.data` (marks)",
    "B4": "`v2.placed`",
    "B5": "`progress.data` (minutes)",
    "B10": "`progress.data` (cats asked)",
    "C1": "`v2.sketches`",
    "C2": "`progress.data` (waypoint, not kept on reload)",
    "C3": "`v2.hints_used`",
}


def task_mechs(task):
    """Every B/C mechanic a task's mechanic string names ("a line_check + B12 ...")."""
    return set(re.findall(r"\b([BC]\d+)\b", task["mech"]))


def task_save(task):
    keys = []
    for mech in sorted(task_mechs(task), key=MECH_ORDER.index):
        key = SAVE_BY_MECH.get(mech)
        if mech == "B1":
            key = SAVE_BY_MECH["B1 show_fish"] if "show_fish" in task["mech"] else None
        if key and key not in keys:
            keys.append(key)
    if "survey_ring" in task["mech"]:  # collecting a ring is a B4 placement in reverse (B §5)
        keys.append("`v2.placed` (ring removed)")
    return keys


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def mech_index(data):
    uses = {m: [] for m in MECH_ORDER}
    for quest in data["main"] + data["side"]:
        if quest["cls"] == "v3":
            continue
        for k, task in enumerate(quest["tasks"], 1):
            for mech in task_mechs(task):
                uses[mech].append(f"`{quest['id']}.t{k}`")
    mains = [q["id"] for q in data["main"]]
    new_quests = [q["id"] for q in data["main"] + data["side"] if q["cls"] != "v3"]
    rows = ["| Mechanic | Tasks that need it (each must complete in the playthrough test) |",
            "| --- | --- |"]
    for mech in MECH_ORDER:
        if mech == "B6":
            tasks = f"all {len(mains)} main quests (and any side quest with more than one task)"
        elif mech == "B11":
            tasks = f"every task of all {len(new_quests)} new or reshaped quests"
        else:
            tasks = ", ".join(uses[mech]) or "(none)"
            tasks = f"{len(uses[mech])}: {tasks}"
        rows.append(f"| **{mech}** {MECH_NAMES[mech]} | {tasks} |")
    return "\n".join(rows)


def quest_rows(data):
    out = []
    for group, title in (("main", "Main quests"), ("side", "Side quests")):
        out.append(f"#### {title}\n")
        for quest in data[group]:
            turn_in = quest.get("turn_in") or quest["giver"]
            head = (f"**`{quest['id']}`** *{quest['title']}* · {quest['lake']} · "
                    f"giver `{quest['giver']}`")
            if turn_in != quest["giver"]:
                head += f" → turn-in {turn_in if '(' in turn_in else '`' + turn_in + '`'}"
            if quest["cls"] == "v3":
                out.append(f"- {head} · **V3, unchanged.** Same contract, lines, Ripple and "
                           "claim ids as today. Only its place in the journal is new.")
                continue
            out.append(f"- {head}")
            out.append(f"  - Requires: {cell(quest['requires']) or 'nothing (offered on arrival)'}."
                       f" Reward: {cell(quest['reward']) or '(per A-QUEST-MAP)'}."
                       f" Unlocks: {cell(quest['unlocks']) or 'nothing further'}.")
            for k, task in enumerate(quest["tasks"], 1):
                mods = "".join(task.get("mods") or "")
                mod_text = ", ".join(MOD_NAMES[m] for m in mods if m in MOD_NAMES)
                save = task_save(task)
                bits = [f"`{cell(task['mech'])}`"]
                if task.get("npc"):
                    bits.append(f"cat `{task['npc']}`")
                if mod_text:
                    bits.append(mod_text)
                if save:
                    bits.append("save " + ", ".join(save))
                out.append(f"  - t{k} · {' · '.join(bits)} · obj: \"{cell(task['obj'])}\"")
        out.append("")
    return "\n".join(out)


NODE_RE = re.compile(r"^`([a-z0-9_.]+)`(\s+[a-z]+)?\s+·")


def fact_rows():
    rows = ["| Node | Condition (`cond:`) | Fallback |", "| --- | --- | --- |"]
    count = 0
    for path in sorted(OUT.glob("C[0-5]-SCRIPT-*.md")):
        node, pending = None, None
        lines = path.read_text().splitlines()
        for i, line in enumerate(lines):
            match = NODE_RE.match(line)
            if match:
                node = match.group(1) + (match.group(2) or "")
                continue
            if node is None or "[F]" not in line or not line.startswith("**"):
                continue
            if "· [U]" in line:
                fallback = "`[U]` twin"
            elif "fallback: silent" in line:
                fallback = "silent"
            elif "fallback: report" in line:
                fallback = "report"
            else:
                fallback = "**missing**"
            cond = ""
            for nxt in lines[i + 1:i + 3]:
                if nxt.startswith("*cond:*"):
                    cond = nxt[len("*cond:*"):].strip()
                    break
            if not cond:
                cond = "*(no `cond:` line: a live reading, true by construction; the value comes from the sim, e.g. the scanner or the hook depth)*"
            speaker = line.split(":**")[0].strip("*") if ":**" in line else ""
            rows.append(f"| `{node}` ({speaker}, {path.name[:2]}) | {cell(cond)} | {fallback} |")
            count += 1
    return "\n".join(rows), count


def main():
    data = json.loads((OUT / "quest-map.json").read_text())
    text = SRC.read_text()
    facts, n_facts = fact_rows()
    text = text.replace("<!-- MECH-INDEX -->", mech_index(data))
    text = text.replace("<!-- QUESTS -->", quest_rows(data))
    text = text.replace("<!-- FACTS -->", facts)
    text = text.replace("<!-- N-FACTS -->", str(n_facts))
    for marker in ("<!-- MECH-INDEX -->", "<!-- QUESTS -->", "<!-- FACTS -->"):
        assert marker not in text, marker
    DEST.write_text(text)
    print(f"wrote {DEST.name}: {len(text.splitlines())} lines, {n_facts} fact lines")
    if "**missing**" in facts:
        print("ERROR: an [F] line has no fallback")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
