"""Markdown link, GitHub heading-anchor, HTML tag, and entity-coverage validator for wiki/."""

from __future__ import annotations

from pathlib import Path
import re

from .loader import (
    BAITS,
    BOAT_DATA,
    BOT_SHELLS,
    BOT_TOOLS,
    DISHES,
    LAKE_ORDER,
    LEGENDARY_DATA,
    PANTRY,
    SPECIES,
    WikiContext,
    github_slug,
)


_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_ANCHOR_TAG_RE = re.compile(r'<a\s+id="([^"]+)"\s*>', re.IGNORECASE)
_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)\)")
_INLINE_CODE_RE = re.compile(r"`[^`]*`")


def collect_anchors(markdown: str) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in markdown.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for tag_id in _ANCHOR_TAG_RE.findall(line):
            anchors.add(tag_id)
        m = _HEADING_RE.match(line)
        if m:
            base = github_slug(m.group(2))
            if not base:
                continue
            seen = counts.get(base, 0)
            counts[base] = seen + 1
            anchors.add(base if seen == 0 else f"{base}-{seen}")
    return anchors


def validate_pages(ctx: WikiContext, pages: dict[str, str]) -> list[str]:
    """Return a list of validation errors across ``pages`` (empty list == valid)."""
    errors: list[str] = []
    anchors_by_page = {rel: collect_anchors(content) for rel, content in pages.items()}

    # 1. Check links, anchors, and balanced <details>/<summary>
    for rel, content in sorted(pages.items()):
        in_fence = False
        details_open = 0
        summary_open = 0
        cur_dir = Path(rel).parent
        for line_no, line in enumerate(content.splitlines(), 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            scrubbed = _INLINE_CODE_RE.sub("", line)
            details_open += scrubbed.count("<details>") - scrubbed.count("</details>")
            summary_open += scrubbed.count("<summary>") - scrubbed.count("</summary>")
            if details_open < 0 or summary_open < 0:
                errors.append(f"{rel}:{line_no}: unbalanced closing </details> or </summary>")

            for raw_target in _LINK_RE.findall(scrubbed):
                if raw_target.startswith(("http://", "https://", "mailto:")):
                    continue
                path_part, _, frag = raw_target.partition("#")
                if not path_part:
                    norm_target = rel
                else:
                    resolved = (cur_dir / path_part).as_posix()
                    # Normalize ../ segments
                    parts: list[str] = []
                    for seg in resolved.split("/"):
                        if seg in ("", "."):
                            continue
                        if seg == "..":
                            if not parts:
                                parts = ["__ESCAPED__"]
                                break
                            parts.pop()
                        else:
                            parts.append(seg)
                    norm_target = "/".join(parts)

                if norm_target not in pages:
                    errors.append(f"{rel}:{line_no}: broken file link -> {raw_target!r} (resolved {norm_target!r})")
                    continue
                if frag and frag not in anchors_by_page[norm_target]:
                    errors.append(
                        f"{rel}:{line_no}: broken heading anchor #{frag!r} in {norm_target!r}"
                    )

        if details_open != 0 or summary_open != 0:
            errors.append(f"{rel}: unclosed <details> ({details_open}) or <summary> ({summary_open})")

    # 2. Check 100% live game roster coverage
    for sp in SPECIES:
        key = f"fish/species/{sp.id}.md"
        if key not in pages:
            errors.append(f"missing species page: {key}")
    for lid in LEGENDARY_DATA:
        key = f"legendaries/{lid}.md"
        if key not in pages:
            errors.append(f"missing legendary page: {key}")
    for lk in LAKE_ORDER:
        key = f"lakes/{lk}.md"
        if key not in pages:
            errors.append(f"missing lake page: {key}")

    quests_blob = pages.get("quests/README.md", "") + "\n" + pages.get("quests/side-quests.md", "") + "\n" + pages.get("quests/story-walkthrough.md", "")
    for qid in ctx.narrative.quests:
        if f"`{qid}`" not in quests_blob:
            errors.append(f"quest ID missing from quest pages: {qid}")

    chars_blob = pages.get("characters/README.md", "")
    for cid in ctx.gameplay.roster:
        if f"`{cid}`" not in chars_blob:
            errors.append(f"character ID missing from characters/README.md: {cid}")

    boats_blob = pages.get("equipment/boats-and-gear.md", "")
    for b in BOAT_DATA:
        if f"`{b['id']}`" not in boats_blob:
            errors.append(f"boat ID missing from equipment/boats-and-gear.md: {b['id']}")

    kitchen_blob = pages.get("equipment/baits-and-kitchen.md", "")
    for b in BAITS:
        if f"`{b.id}`" not in kitchen_blob:
            errors.append(f"bait ID missing from equipment/baits-and-kitchen.md: {b.id}")
    for p_id in PANTRY:
        if f"`{p_id}`" not in kitchen_blob:
            errors.append(f"pantry ID missing from equipment/baits-and-kitchen.md: {p_id}")
    for d_id in DISHES:
        if f"`{d_id}`" not in kitchen_blob:
            errors.append(f"dish ID missing from equipment/baits-and-kitchen.md: {d_id}")

    bot_blob = pages.get("characters/bot.md", "")
    for s_id in BOT_SHELLS:
        if f"`{s_id}`" not in bot_blob:
            errors.append(f"bot shell ID missing from characters/bot.md: {s_id}")
    for t_id in BOT_TOOLS:
        if f"`{t_id}`" not in bot_blob:
            errors.append(f"bot tool ID missing from characters/bot.md: {t_id}")

    rk_blob = pages.get("quests/ripples-and-keepsakes.md", "")
    for i in range(1, 11):
        rid = f"ripple_{i:02d}"
        if f"`{rid}`" not in rk_blob:
            errors.append(f"V3 ripple missing from ripples-and-keepsakes.md: {rid}")
    for rid in ctx.gameplay.ripples:
        if f"`{rid}`" not in rk_blob:
            errors.append(f"V2 ripple missing from ripples-and-keepsakes.md: {rid}")
    for ks_id in ctx.gameplay.keepsakes:
        if f"`{ks_id}`" not in rk_blob:
            errors.append(f"keepsake missing from ripples-and-keepsakes.md: {ks_id}")

    return errors
