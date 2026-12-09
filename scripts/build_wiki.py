#!/usr/bin/env python3
"""Build or verify the official Trotline Purridise Markdown wiki in ``wiki/``.

Usage:
    python3 scripts/build_wiki.py            # Regenerate and validate all wiki/ pages
    python3 scripts/build_wiki.py --check    # Verify wiki/ matches live game data with 0 broken links
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.wiki_builder.loader import build_context
from scripts.wiki_builder.pages_characters_and_gear import generate_characters_and_gear_pages
from scripts.wiki_builder.pages_fish import generate_fish_pages
from scripts.wiki_builder.pages_home_and_guides import generate_home_and_guide_pages
from scripts.wiki_builder.pages_lakes import generate_lake_pages
from scripts.wiki_builder.pages_legendaries import generate_legendary_pages
from scripts.wiki_builder.pages_quests import generate_quest_pages
from scripts.wiki_builder.validator import validate_pages


def build_all_pages() -> tuple[object, dict[str, str]]:
    ctx = build_context()
    pages: dict[str, str] = {}
    for generator in (
        generate_home_and_guide_pages,
        generate_lake_pages,
        generate_fish_pages,
        generate_legendary_pages,
        generate_quest_pages,
        generate_characters_and_gear_pages,
    ):
        chunk = generator(ctx)
        overlap = set(pages) & set(chunk)
        if overlap:
            raise RuntimeError(f"Duplicate generated wiki paths: {sorted(overlap)}")
        pages.update(chunk)
    return ctx, pages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or validate the official Trotline Purridise wiki.")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "wiki",
        help="Target wiki root directory (default: ./wiki)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify existing wiki files match live game data without modifying disk.",
    )
    args = parser.parse_args(argv)
    out_dir: Path = args.output.resolve()

    ctx, pages = build_all_pages()
    errors = validate_pages(ctx, pages)
    if errors:
        print(f"Wiki validation failed with {len(errors)} error(s):", file=sys.stderr)
        for err in errors[:50]:
            print(f"  - {err}", file=sys.stderr)
        return 1

    if args.check:
        drift: list[str] = []
        for rel, expected in sorted(pages.items()):
            path = out_dir / rel
            if not path.is_file():
                drift.append(f"missing file: {rel}")
            elif path.read_text(encoding="utf-8") != expected:
                drift.append(f"out-of-date content: {rel}")
        if out_dir.exists():
            existing_md = {
                p.relative_to(out_dir).as_posix()
                for p in out_dir.rglob("*.md")
            }
            for extra in sorted(existing_md - set(pages)):
                drift.append(f"unexpected extra markdown file: {extra}")
        if drift:
            print(f"Wiki check failed ({len(drift)} drift issue(s)); run `python3 scripts/build_wiki.py`:", file=sys.stderr)
            for item in drift[:50]:
                print(f"  - {item}", file=sys.stderr)
            return 1
        print(f"Wiki check OK: {len(pages)} Markdown pages verified in {out_dir} (0 broken links, 0 drift).")
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    for rel, content in sorted(pages.items()):
        target = out_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.read_text(encoding="utf-8") != content:
            target.write_text(content, encoding="utf-8")
            written += 1

    # Remove stale generated .md files if any IDs were renamed
    existing_md = {p.relative_to(out_dir).as_posix() for p in out_dir.rglob("*.md")}
    removed = 0
    for stale in sorted(existing_md - set(pages)):
        (out_dir / stale).unlink()
        removed += 1

    total_lines = sum(content.count("\n") for content in pages.values())
    print(
        f"Built official wiki in {out_dir}: {len(pages)} pages ({total_lines:,} lines; "
        f"{written} updated, {removed} stale removed, 0 broken links)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
