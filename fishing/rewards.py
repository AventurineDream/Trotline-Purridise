"""Beta-tester rewards: three tiers, single-use codes redeemed in Settings, and what each unlocks.

How it fits: the Settings page's "Beta rewards" row (`sessionrewards`) sends a typed code to
`Ledger.redeem`. A code that checks out is recorded in the ledger, and its tier's rewards
become entitlements. `Session` applies them each frame: the bonus songs join the music
rotation (`music.Layer.set_bonus`) and a reward boat joins the fleet (`grant_boats`).

Tiers are cumulative, so each code carries everything below it:

1. Tester: every beta tester. The outfit pack.
2. Contributor: sent feedback. Adds the four bonus songs (`songs.BONUS`).
3. Champion: sent three or more useful pieces of feedback. Adds the Golden Rubber Ducky
   Jet-ski (boat "golden_ducky").

Codes. A code is 16 Crockford base-32 characters shown as XXXX-XXXX-XXXX-XXXX: 15 random
characters (75 bits, from `secrets`) and a check character that catches a typo before the
manifest is asked. Typing is forgiving: case, spaces and hyphens are ignored, and O, I and
L read as 0, 1 and 1. `scripts/make_reward_codes.py` makes them.

The manifest (`assets/rewards/codes.json`) ships only salted SHA-256 digests of the codes,
each with its tier, so a build can check a code without containing any code: the
repository is public, and a digest cannot be turned back into a code. Issuing more codes
means adding digests to the manifest and shipping a build. Never remove a digest that may
already be out with a tester.

Single use. The ledger (`rewards.json`, beside the main save) records each redeemed digest,
so a code works once on a computer, and its rewards reach every save there. The game has no
server, so nothing stops the same code being typed on another computer; hand each tester
their own code. A code that would add nothing (its rewards are all unlocked already) is
refused without being used up, so it can still be passed on.

Constraints:
- Nothing here touches a save. The ledger is written only by a successful redemption, with
  an atomic replace. A damaged ledger is moved aside, never overwritten in place.
- Rewards marked `available=False` (the outfit pack) are recorded when redeemed and arrive
  in the update that adds them, with no new code needed.
- `Ledger.preview` grants rewards in memory only (Devmode) and is never written.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import secrets
import tempfile
import zlib

LEDGER_FILENAME = "rewards.json"
LEDGER_VERSION = 1
MANIFEST_VERSION = 1
MANIFEST_PATH = Path(__file__).with_name("assets") / "rewards" / "codes.json"
# Crockford base 32: digits and capitals without I, L, O and U.
ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
CODE_LENGTH = 16           # 15 random characters and a check character
GROUP = 4                  # characters per hyphen-separated group when shown
TYPO_MAP = {"O": "0", "I": "1", "L": "1"}
EXAMPLE_CODE = "ABCD-EFGH-JKMN-PQRS"


@dataclass(frozen=True)
class Reward:
    """One thing a tier unlocks.

    Attributes:
        id: Stable key, stored in nothing but derived from the ledger's tiers.
        name: Shown in the Beta rewards list.
        blurb: One line on what it is and where to find it.
        available: False while the reward is not in this build yet; redeeming still records it.
        boat: The `boats.json` id this reward adds to the fleet, or "".
    """

    id: str
    name: str
    blurb: str
    available: bool = True
    boat: str = ""


@dataclass(frozen=True)
class Tier:
    """A level of thanks: its number (1-3), its name and every reward it carries."""

    number: int
    name: str
    who: str
    rewards: tuple[str, ...]


REWARDS = {
    "beta_outfits": Reward("beta_outfits", "Beta Outfit Pack",
                           "Outfits for your Skipper. Arrives in a later update; your code already counts.",
                           available=False),
    "beta_songs": Reward("beta_songs", "Four bonus songs",
                         "Golden Ducky Bob, Thank-You Tide, Lantern Bug Hunt and Testers' Sunset Waltz "
                         "join the music on every lake."),
    "golden_ducky": Reward("golden_ducky", "Golden Rubber Ducky Jet-ski",
                           "Waiting in the Boats tab at any landing.", boat="golden_ducky"),
}
TIERS = {
    1: Tier(1, "Tester", "every beta tester", ("beta_outfits",)),
    2: Tier(2, "Contributor", "testers who sent feedback", ("beta_outfits", "beta_songs")),
    3: Tier(3, "Champion", "testers who sent three or more useful pieces of feedback",
            ("beta_outfits", "beta_songs", "golden_ducky")),
}
REWARD_ORDER = tuple(REWARDS)
# Every boat a reward can grant; the shop hides these until they are owned.
REWARD_BOATS = frozenset(reward.boat for reward in REWARDS.values() if reward.boat)


# --- codes ---------------------------------------------------------------------------------

def _check_char(body: str) -> str:
    """The check character of 15 body characters."""
    return ALPHABET[zlib.crc32(body.encode("ascii")) % len(ALPHABET)]


def normalize(text) -> str:
    """A typed code in canonical form: capitals, no spaces or hyphens, O/I/L read as 0/1/1.

    Characters outside the alphabet are kept, so `parse` can say the code is malformed.
    """
    if not isinstance(text, str):
        return ""
    out = []
    for char in text.upper():
        if char in " -\t\r\n":
            continue
        out.append(TYPO_MAP.get(char, char))
    return "".join(out)


def parse(text) -> tuple[str | None, str]:
    """Check a typed code's shape and check character, without the manifest.

    Returns:
        (canonical code, "") when it is well formed, else (None, why it is not).
    """
    code = normalize(text)
    if not code:
        return None, "Type a code first."
    if len(code) != CODE_LENGTH or any(char not in ALPHABET for char in code):
        return None, f"Codes are 16 letters and numbers, like {EXAMPLE_CODE}."
    if _check_char(code[:-1]) != code[-1]:
        return None, "That code has a typo. Check it against your email and try again."
    return code, ""


def format_code(code: str) -> str:
    """A canonical code in groups of four: XXXX-XXXX-XXXX-XXXX."""
    return "-".join(code[i:i + GROUP] for i in range(0, len(code), GROUP))


def new_code() -> str:
    """A fresh random code, canonical (call `format_code` to show it)."""
    body = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH - 1))
    return body + _check_char(body)


def digest(code: str, salt: str) -> str:
    """The manifest's and ledger's key for a canonical code: salted SHA-256, hex."""
    return hashlib.sha256(f"{salt}:{code}".encode("ascii")).hexdigest()


# --- the manifest ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Manifest:
    """The codes a build accepts: digest -> tier number."""

    salt: str
    codes: dict

    def tier_of(self, code: str) -> int | None:
        """The tier of a canonical code, or None when the manifest does not hold it."""
        tier = self.codes.get(digest(code, self.salt))
        return tier if tier in TIERS else None


def load_manifest(path: Path | None = None) -> Manifest:
    """Read the shipped manifest. A missing or malformed one accepts no codes.

    Args:
        path: The manifest to read; MANIFEST_PATH when None.
    """
    path = MANIFEST_PATH if path is None else Path(path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Manifest("", {})
    if not isinstance(raw, dict) or not isinstance(raw.get("salt"), str) or not raw["salt"]:
        return Manifest("", {})
    codes = raw.get("codes")
    if not isinstance(codes, dict):
        codes = {}
    clean = {key: value for key, value in codes.items()
             if isinstance(key, str) and len(key) == 64 and type(value) is int and value in TIERS}
    return Manifest(raw["salt"], clean)


# --- the ledger -----------------------------------------------------------------------------

def ledger_path(main_save: Path) -> Path:
    """Where the ledger lives: beside the main save, shared by every save slot."""
    return Path(main_save).parent / LEDGER_FILENAME


@dataclass(frozen=True)
class Redemption:
    """What a redeem attempt did.

    Attributes:
        ok: True when the code was accepted and recorded.
        message: One line for the player.
        unlocked: Reward ids this code added (empty when refused).
    """

    ok: bool
    message: str
    unlocked: tuple[str, ...] = ()


@dataclass
class Ledger:
    """The redeemed codes on this computer and the rewards they unlock.

    Attributes:
        path: The ledger file, or None for an in-memory ledger that never writes.
        redeemed: Records of {"digest": hex, "tier": n, "at": ISO time}, oldest first.
        preview: Reward ids granted for this run only (Devmode); never written.
        damaged: The ledger file could not be read; it is moved aside before the next write.
        version: Bumped on every change, so callers can tell when to apply rewards again.
    """

    path: Path | None = None
    redeemed: list = field(default_factory=list)
    preview: set = field(default_factory=set)
    damaged: bool = False
    version: int = 0

    @classmethod
    def load(cls, path: Path | None) -> Ledger:
        """Read the ledger at `path`; a missing file is an empty ledger.

        A file that is not a ledger leaves the ledger empty and marks it damaged; nothing
        is unlocked from it, and it is kept (renamed) when the next code is redeemed.
        """
        ledger = cls(Path(path) if path is not None else None)
        if ledger.path is None or not ledger.path.exists():
            return ledger
        try:
            raw = json.loads(ledger.path.read_text(encoding="utf-8"))
            records = raw["redeemed"]
            if not isinstance(records, list):
                raise TypeError("redeemed is not a list")
        except (OSError, ValueError, KeyError, TypeError):
            ledger.damaged = True
            return ledger
        for record in records:
            if (isinstance(record, dict) and isinstance(record.get("digest"), str)
                    and type(record.get("tier")) is int and record["tier"] in TIERS):
                ledger.redeemed.append({"digest": record["digest"], "tier": record["tier"],
                                        "at": str(record.get("at", ""))})
        return ledger

    @property
    def tier(self) -> int:
        """The highest tier redeemed here, or 0."""
        return max((record["tier"] for record in self.redeemed), default=0)

    @property
    def earned(self) -> frozenset:
        """Every reward id the redeemed codes unlock (not counting a preview)."""
        return frozenset(reward for record in self.redeemed for reward in TIERS[record["tier"]].rewards)

    @property
    def entitlements(self) -> frozenset:
        """Every reward id unlocked: by redeemed codes, or previewed in memory."""
        return self.earned | frozenset(self.preview)

    def has(self, reward_id: str) -> bool:
        """Whether `reward_id` is unlocked."""
        return reward_id in self.entitlements

    def redeem(self, text, manifest: Manifest) -> Redemption:
        """Check a typed code and, if it is new and good, record it and unlock its tier.

        Args:
            text: The code as typed.
            manifest: The codes this build accepts.

        Returns:
            A `Redemption`. Refusals leave the ledger and its file untouched.

        Side effects:
            On success appends to `redeemed`, bumps `version` and writes the ledger file.
        """
        code, problem = parse(text)
        if code is None:
            return Redemption(False, problem)
        key = digest(code, manifest.salt) if manifest.salt else ""
        tier = manifest.tier_of(code) if manifest.salt else None
        if tier is None:
            return Redemption(False, "That code is not one this game knows. Check it and try again.")
        if any(record["digest"] == key for record in self.redeemed):
            return Redemption(False, "That code has already been used on this computer.")
        before = self.earned
        unlocked = tuple(reward for reward in TIERS[tier].rewards if reward not in before)
        if not unlocked:
            return Redemption(False, f"You already have every {TIERS[tier].name} reward, so the code "
                                     "was not used. You can pass it on.")
        record = {"digest": key, "tier": tier,
                  "at": datetime.now(timezone.utc).replace(microsecond=0).isoformat()}
        self.redeemed.append(record)
        try:
            self._write()
        except OSError as error:
            self.redeemed.remove(record)
            return Redemption(False, f"The code could not be saved: {error.strerror or error}.")
        self.version += 1
        names = ", ".join(REWARDS[reward].name for reward in unlocked)
        return Redemption(True, f"{TIERS[tier].name} code accepted. Unlocked: {names}.", unlocked)

    def grant_preview(self, reward_ids) -> tuple[str, ...]:
        """Unlock rewards for this run only, without a code (Devmode).

        Returns:
            The reward ids that were not already unlocked.
        """
        added = tuple(reward for reward in reward_ids
                      if reward in REWARDS and reward not in self.entitlements)
        if added:
            self.preview.update(added)
            self.version += 1
        return added

    def _write(self) -> None:
        """Write the ledger atomically; a damaged file is first moved aside, never lost."""
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.damaged and self.path.exists():
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
            os.replace(self.path, self.path.with_name(f"rewards.damaged.{stamp}.json"))
        self.damaged = False
        payload = json.dumps({"schema_version": LEDGER_VERSION, "redeemed": self.redeemed},
                             indent=2).encode("utf-8")
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, prefix=".rewards-",
                                             suffix=".tmp", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
            temporary = None
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


# --- applying rewards to a game -------------------------------------------------------------

def grant_boats(state, entitlements) -> list[str]:
    """Add every reward boat `entitlements` unlocks to the fleet, with a full tank.

    Granting is idempotent: a boat already owned is left alone. The boat stays in the save
    like a bought one.

    Returns:
        The boat ids added now.
    """
    from .boat import BOATS
    added = []
    for reward_id in REWARD_ORDER:
        boat_id = REWARDS[reward_id].boat
        if not boat_id or reward_id not in entitlements or boat_id not in BOATS:
            continue
        if boat_id in state.owned_boats:
            continue
        state.owned_boats.append(boat_id)
        state.fuel_tanks[boat_id] = BOATS[boat_id].tank
        added.append(boat_id)
    return added


def status_rows(entitlements) -> list[tuple[str, str, str]]:
    """The Beta rewards list: (name, status, blurb) for every reward, in tier order."""
    rows = []
    for reward_id in REWARD_ORDER:
        reward = REWARDS[reward_id]
        tier = next(t for t in TIERS.values() if reward_id in t.rewards)
        if reward_id not in entitlements:
            status = f"Tier {tier.number}: {tier.name}"
            blurb = f"For {tier.who}."
        elif reward.available:
            status, blurb = "Unlocked", reward.blurb
        else:
            status, blurb = "Coming soon", reward.blurb
        rows.append((reward.name, status, blurb))
    return rows
