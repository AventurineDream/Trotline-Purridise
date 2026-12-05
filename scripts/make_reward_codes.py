#!/usr/bin/env python3
"""Make single-use beta reward codes, or check one (see fishing/rewards.py).

Making codes adds their salted digests to fishing/assets/rewards/codes.json and writes the
codes themselves to a CSV OUTSIDE the repository: the repository is public, and only the
digests may be committed. Commit the manifest, ship a build with it, then send each tester
their own code from the CSV.

    python3 scripts/make_reward_codes.py --tier 3 --count 20
    python3 scripts/make_reward_codes.py --tier 2 --count 50 --out ~/beta/contributor-codes.csv
    python3 scripts/make_reward_codes.py --check ABCD-EFGH-JKMN-PQRS
    python3 scripts/make_reward_codes.py --summary

Tiers: 1 Tester (outfit pack), 2 Contributor (+ four bonus songs), 3 Champion (+ the Golden
Rubber Ducky Jet-ski). Each tier includes the ones below it.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fishing import rewards  # noqa: E402


def _inside_repo(path: Path) -> bool:
    try:
        path.resolve().relative_to(ROOT)
    except ValueError:
        return False
    return True


def _read_manifest(path: Path) -> dict:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw.get("salt"), str) or not raw["salt"] or not isinstance(raw.get("codes"), dict):
        raise SystemExit(f"{path} is not a reward manifest (it needs a salt and a codes table)")
    return raw


def make(tier: int, count: int, out: Path, manifest_path: Path) -> None:
    """Add `count` new tier-`tier` codes to the manifest and write them to `out`."""
    if _inside_repo(out):
        raise SystemExit(f"refusing to write codes inside the repository ({out}); "
                         "choose an --out path elsewhere")
    if out.exists():
        raise SystemExit(f"{out} already exists; choose a new --out path")
    raw = _read_manifest(manifest_path)
    salt = raw["salt"]
    made = []
    while len(made) < count:
        code = rewards.new_code()
        key = rewards.digest(code, salt)
        if key in raw["codes"]:
            continue
        raw["codes"][key] = tier
        made.append(code)
    out.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    with out.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["code", "tier", "tier_name", "made"])
        for code in made:
            writer.writerow([rewards.format_code(code), tier, rewards.TIERS[tier].name, stamp])
    manifest_path.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    print(f"{count} {rewards.TIERS[tier].name} codes written to {out}")
    print(f"{manifest_path.relative_to(ROOT) if _inside_repo(manifest_path) else manifest_path} "
          f"now holds {len(raw['codes'])} codes; commit it and ship a build before sending these.")


def check(text: str, manifest_path: Path) -> int:
    code, problem = rewards.parse(text)
    if code is None:
        print(problem)
        return 1
    tier = rewards.load_manifest(manifest_path).tier_of(code)
    if tier is None:
        print(f"{rewards.format_code(code)} is well formed but not in {manifest_path.name}.")
        return 1
    names = ", ".join(rewards.REWARDS[r].name for r in rewards.TIERS[tier].rewards)
    print(f"{rewards.format_code(code)}: tier {tier} {rewards.TIERS[tier].name} ({names})")
    return 0


def summary(manifest_path: Path) -> None:
    manifest = rewards.load_manifest(manifest_path)
    for number, tier in rewards.TIERS.items():
        total = sum(1 for value in manifest.codes.values() if value == number)
        print(f"tier {number} {tier.name:<12} {total:>5} codes")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tier", type=int, choices=sorted(rewards.TIERS), help="tier of the new codes")
    parser.add_argument("--count", type=int, default=10, help="how many codes to make (default 10)")
    parser.add_argument("--out", type=Path, help="CSV for the new codes, outside the repository "
                                                 "(default: ~/trotline-reward-codes-tier<N>-<time>.csv)")
    parser.add_argument("--check", metavar="CODE", help="check one code against the manifest")
    parser.add_argument("--summary", action="store_true", help="count the manifest's codes by tier")
    parser.add_argument("--manifest", type=Path, default=rewards.MANIFEST_PATH, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.check:
        return check(args.check, args.manifest)
    if args.summary:
        summary(args.manifest)
        return 0
    if args.tier is None:
        parser.error("--tier is required to make codes (or use --check / --summary)")
    if not 1 <= args.count <= 10000:
        parser.error("--count must be between 1 and 10000")
    out = args.out
    if out is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        out = Path.home() / f"trotline-reward-codes-tier{args.tier}-{stamp}.csv"
    make(args.tier, args.count, out.expanduser(), args.manifest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
