"""Build the expansion script docs from src/, check them against 05 §0, list every string.

- `@obj <quest>.t<k>` lines become the journal string from quest-map.json.
- Checks: ≤140 chars per bubble, ≤3 bubbles per node (KEPT nodes reported, not failed),
  known placeholders only, no placeholder at a sentence start, banned phrases, every
  task obj present exactly once, [F] lines carry a fallback or a [U] twin.
- Writes dialogue-strings.tsv: one row per NEW or REVISED string, plus every obj string.
"""
import json, re, pathlib, sys, collections

GEN = pathlib.Path(__file__).resolve().parent       # docs/v1/expansion/tools
OUT = GEN.parent                                    # docs/v1/expansion
QM = json.load(open(OUT / "quest-map.json"))
OBJ = {}
for q in QM["main"] + QM["side"]:
    for i, t in enumerate(q["tasks"], 1):
        OBJ[f"{q['id']}.t{i}"] = (q["cls"], t["obj"])

PLACEHOLDERS = {"BotName", "Skipper", "lake", "fish", "depth_ft", "zone"}
BANNED = ["wu wei", "balance", "patience is a virtue"]
NODE_RE = re.compile(r"^`([A-Za-z0-9_.\-]+)`(?:\s+[a-z]+)?\s*(?:·\s*(.*))?$")
UI_RE = re.compile(r"^`(ui\.[a-z0-9_.]+)` · (NEW|REVISED) — (.+)$")
BUBBLE_RE = re.compile(r"^\*\*([^*]+):\*\*\s*(.*)$")
MECH_WORDS = re.compile(r"\b(\d+\s*(?:min|minutes|hours?|m\b|ft\b|lb)|tier|premium|zone|game minutes|active minutes|hooks?)\b", re.I)

errors, warns = [], []
strings = []          # (id, file, speaker, status, text, flags)
seen_obj = collections.Counter()
node_stats = collections.Counter()

def clean(text):
    t = re.sub(r"\(`fallback: (?:silent|report)`\)", "", text)
    t = t.replace("`", "")
    t = re.sub(r"\*+", "", t)
    return t.strip()

def check_bubble(where, text, status):
    if len(text) > 140:
        (warns if status == "KEPT" else errors).append(f"{where}: {len(text)} chars: {text}")
    for ph in re.findall(r"\{([^}]+)\}", text):
        if ph not in PLACEHOLDERS:
            errors.append(f"{where}: unknown placeholder {{{ph}}}")
    if re.search(r"(^|[.!?…]\s+|^\(.*?\)\s*)\{", text):
        (warns if status == "KEPT" else errors).append(f"{where}: placeholder starts a sentence: {text}")
    low = text.lower()
    for b in BANNED:
        if b in low:
            errors.append(f"{where}: banned phrase '{b}'")
    if status != "KEPT" and MECH_WORDS.search(text) and "{depth_ft}" not in text:
        warns.append(f"{where}: mechanic-sounding word in dialogue: {text}")

def build(src):
    lines = src.read_text().splitlines()
    out = []
    node, status, nb = None, None, 0
    def close():
        if node and nb > 3:
            (warns if status == "KEPT" else errors).append(f"{src.name}:{node}: {nb} bubbles")
    for ln in lines:
        m = re.match(r"^@obj\s+(\S+)\s*$", ln)
        if m:
            key = m.group(1)
            if key not in OBJ:
                errors.append(f"{src.name}: unknown obj {key}")
                out.append(ln); continue
            seen_obj[key] += 1
            out.append(f"`obj:` {OBJ[key][1]}  ")
            continue
        um = UI_RE.match(ln)
        if um:
            sid, st, text = um.group(1), um.group(2), um.group(3).strip()
            lim = 90 if sid.startswith("ui.save.") else 70 if sid.endswith(".desc") or sid.startswith("ui.sound.") else 48
            if len(text) > lim:
                warns.append(f"{src.name}:{sid}: UI string over {lim} chars")
            if "{" in text:
                errors.append(f"{src.name}:{sid}: UI string has a placeholder")
            strings.append((sid, src.name, "(UI)", st, text))
            out.append(ln + "  ")
            continue
        nm = NODE_RE.match(ln)
        if nm:
            close()
            node = nm.group(1)
            tag = (nm.group(2) or "").strip()
            first = tag.split()[0] if tag else "KEPT"
            status = {"NEW": "NEW", "REVISED": "REVISED", "§6.0": "FILL"}.get(first, "KEPT")
            nb = 0
            node_stats[status] += 1
            out.append(ln)
            continue
        bm = BUBBLE_RE.match(ln)
        if bm and node:
            speaker, text = bm.group(1).strip(), bm.group(2)
            nb += 1
            parts = [text]
            if "· [U]" in text:
                f, u = text.split("· [U]", 1)
                parts = [f.replace("[F]", "").strip(), u.strip()]
            elif "[F]" in text:
                if "fallback:" not in text:
                    errors.append(f"{src.name}:{node}: [F] line without fallback or [U] twin")
                parts = [text.replace("[F]", "").strip()]
            st = status
            if text.rstrip().endswith("⟨kept⟩"):
                st, text = "KEPT", text.rstrip()[:-len("⟨kept⟩")].rstrip()
            elif text.rstrip().endswith("⟨new⟩"):
                st, text = "NEW", text.rstrip()[:-len("⟨new⟩")].rstrip()
            elif text.rstrip().endswith("⟨revised⟩"):
                st, text = "REVISED", text.rstrip()[:-len("⟨revised⟩")].rstrip()
            parts = [text]
            if "· [U]" in text:
                f, u = text.split("· [U]", 1)
                parts = [f.replace("[F]", "").strip(), u.strip()]
            elif "[F]" in text:
                parts = [text.replace("[F]", "").strip()]
            for j, p in enumerate(parts):
                c = clean(p)
                sid = f"dlg.{node}.{nb}" + ("" if len(parts) == 1 else (".f" if j == 0 else ".u"))
                check_bubble(f"{src.name}:{sid}", c, st)
                strings.append((sid, src.name, speaker, st, c))
        out.append(ln)
    close()
    return "\n".join(out) + "\n"

def main():
    files = sorted((GEN / "src").glob("C*.md"))
    for f in files:
        (OUT / f.name).write_text(build(f))
    missing = [k for k in OBJ if seen_obj[k] == 0 and OBJ[k][0] != "v3"]
    dup = [k for k, n in seen_obj.items() if n > 1]
    for k in missing:
        errors.append(f"obj not placed in any script: {k}")
    for k in dup:
        errors.append(f"obj placed twice: {k}")
    # strings list
    rows = ["id\tfile\tspeaker\tstatus\tchars\tplaceholders\ttext"]
    for sid, fn, sp, st, tx in strings:
        if st in ("NEW", "REVISED"):
            rows.append(f"{sid}\t{fn}\t{sp}\t{st}\t{len(tx)}\t{','.join(re.findall(r'{(\w+)}', tx))}\t{tx}")
    for k, (cls, tx) in OBJ.items():
        if cls != "v3":
            rows.append(f"obj.{k}\tquest-map.json\t(journal)\tNEW\t{len(tx)}\t\t{tx}")
    (OUT / "dialogue-strings.tsv").write_text("\n".join(rows) + "\n")
    dlg = [x for x in strings if x[2] != "(UI)"]
    ui = [x for x in strings if x[2] == "(UI)"]
    c = collections.Counter(x[3] for x in dlg)
    words = collections.Counter()
    for sid, fn, sp, st, tx in dlg:
        words[st] += len(tx.split())
    uiw = sum(len(x[4].split()) for x in ui)
    objw = sum(len(tx.split()) for k, (cls, tx) in OBJ.items() if cls != "v3")
    nobj = sum(1 for k, (cls, tx) in OBJ.items() if cls != "v3")
    print("bubbles by status:", dict(c), "words:", dict(words), "obj:", nobj, "obj words:", objw, "ui:", len(ui), "ui words:", uiw)
    print("nodes:", dict(node_stats))
    print(f"ERRORS ({len(errors)}):"); [print("  ", e) for e in errors]
    print(f"WARNINGS ({len(warns)}):"); [print("  ", w) for w in warns]
    json.dump({"bubbles": dict(c), "words": dict(words), "obj": nobj, "obj_words": objw, "ui": len(ui), "ui_words": uiw},
              open(GEN / "stats.json", "w"))
    if errors:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
