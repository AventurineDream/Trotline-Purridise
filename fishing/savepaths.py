"""Platform save paths, v1 migration backups, and v2 save defaults."""

from __future__ import annotations

import ctypes
import ctypes.util
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import math
import os
from pathlib import Path
import tempfile
from typing import Callable, Sequence, Type

from .book import BOOK_STAGES, book_stage, seed_stage_claims
from .bundle import bundled_library
from .gamepad import default_key_bindings, normalize_key_bindings
from .comfort import DEFAULT_NEEDS, normalize_needs
from .mouselook import LEVELS as MOUSE_LOOK_LEVELS
from .units import UNITS


SAVE_FILENAME = "save.json"
LEGACY_SAVE = Path("saves") / "briar.json"
SDL_ORGANIZATION = "TrotLineSim"
SDL_APPLICATION = "TrotlinePurridise"
V2_REWARD_KINDS = ("story", "legendary_record", "book_stage_up")
_LOAD_ERRORS = (ValueError, KeyError, TypeError, OverflowError,
                IndexError, AttributeError)


class UnsupportedSaveVersionError(ValueError):
    """Raised when this build sees a save written by a newer build."""

    def __init__(self, saved_version: int, current_version: int):
        self.saved_version = saved_version
        self.current_version = current_version
        super().__init__(
            f"Save version {saved_version} is newer than this game supports "
            f"(version {current_version}); update the game before loading it."
        )


def parse_save_option(argv: Sequence[str]) -> tuple[list[str], Path | None]:
    """Remove the optional ``--save PATH`` argument from application args."""
    args = list(argv)
    found: list[tuple[int, str]] = []
    i = 0
    while i < len(args):
        if args[i] == "--save":
            if i + 1 >= len(args) or args[i + 1].startswith("--"):
                raise ValueError("--save requires a path")
            found.append((i, args[i + 1]))
            i += 2
            continue
        if args[i].startswith("--save="):
            found.append((i, args[i].split("=", 1)[1]))
        i += 1
    if len(found) > 1:
        raise ValueError("--save may only be specified once")
    if not found:
        return args, None
    index, value = found[0]
    if not value:
        raise ValueError("--save requires a path")
    if args[index] == "--save":
        del args[index:index + 2]
    else:
        del args[index]
    return args, Path(value).expanduser()


def _sdl_library():
    bundled = bundled_library("libSDL2-2.0.so.0")
    if bundled is not None:
        try:
            return ctypes.CDLL(str(bundled))
        except OSError:
            pass
    candidates = [ctypes.util.find_library("SDL2"), "libSDL2-2.0.so.0",
                  "SDL2.dll", "/Library/Frameworks/SDL2.framework/SDL2"]
    seen = set()
    for name in candidates:
        if not name or name in seen:
            continue
        seen.add(name)
        try:
            return ctypes.CDLL(name)
        except OSError:
            continue
    raise RuntimeError("SDL2 is required to locate the platform save folder")


def sdl_pref_path() -> Path:
    """Return SDL's platform user-data directory for this game."""
    sdl = _sdl_library()
    sdl.SDL_GetPrefPath.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
    sdl.SDL_GetPrefPath.restype = ctypes.c_void_p
    pointer = sdl.SDL_GetPrefPath(SDL_ORGANIZATION.encode(), SDL_APPLICATION.encode())
    if not pointer:
        message = "SDL_GetPrefPath failed"
        try:
            sdl.SDL_GetError.restype = ctypes.c_char_p
            detail = sdl.SDL_GetError()
            if detail:
                message += f": {detail.decode(errors='replace')}"
        except AttributeError:
            pass
        raise RuntimeError(message)
    try:
        return Path(ctypes.string_at(pointer).decode("utf-8"))
    finally:
        sdl.SDL_free.argtypes = [ctypes.c_void_p]
        sdl.SDL_free.restype = None
        sdl.SDL_free(pointer)


def resolve_save_path(override: str | Path | None = None) -> Path:
    """Choose the explicit save override or SDL's platform user-data path."""
    if override is not None:
        if not str(override).strip():
            raise ValueError("save path cannot be empty")
        path = Path(override).expanduser()
        return path
    return sdl_pref_path() / SAVE_FILENAME


def backup_directory(save_path: str | Path) -> Path:
    return Path(save_path).parent / "backup"


def backup_candidates(save_path: str | Path) -> list[Path]:
    directory = backup_directory(save_path)
    if not directory.is_dir():
        return []
    # Timestamp names sort in chronological order, including microseconds.
    return sorted(directory.glob("briar.v1.*.json"), key=lambda path: path.name,
                  reverse=True)


def is_backup_path(path: str | Path, save_path: str | Path) -> bool:
    return Path(path).parent == backup_directory(save_path)


def save_candidates(save_path: str | Path,
                    legacy_path: str | Path | None = None) -> list[Path]:
    """List the active save, newest backups, and optional install-era save."""
    target = Path(save_path)
    legacy = Path(legacy_path) if legacy_path is not None else None
    candidates: list[Path] = []
    if target.is_file():
        candidates.append(target)
        candidates.extend(backup_candidates(target))
    else:
        if legacy is not None and legacy.is_file():
            candidates.append(legacy)
        candidates.extend(backup_candidates(target))
    unique: list[Path] = []
    seen: set[Path] = set()
    for candidate in candidates:
        key = candidate.resolve()
        if key not in seen:
            unique.append(candidate)
            seen.add(key)
    return unique


def _write_backup(source: Path, save_path: Path) -> Path:
    raw = source.read_bytes()
    for existing in backup_candidates(save_path):
        try:
            if existing.read_bytes() == raw:
                return existing
        except OSError:
            continue

    directory = backup_directory(save_path)
    directory.mkdir(parents=True, exist_ok=True)
    instant = datetime.now(timezone.utc)
    timestamp = instant.strftime("%Y%m%dT%H%M%S%fZ")
    destination = directory / f"briar.v1.{timestamp}.json"
    while destination.exists():
        instant += timedelta(microseconds=1)
        timestamp = instant.strftime("%Y%m%dT%H%M%S%fZ")
        destination = directory / f"briar.v1.{timestamp}.json"

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=directory, prefix=".briar-v1-",
                                         suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
        if destination.read_bytes() != raw:
            raise OSError("v1 save backup did not match the original")
        return destination
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _preserve_rejected_save(save_path: Path) -> Path:
    """Keep rejected active-save bytes before a backup replaces the file."""
    raw = save_path.read_bytes()
    instant = datetime.now(timezone.utc)
    timestamp = instant.strftime("%Y%m%dT%H%M%S%fZ")
    destination = save_path.with_name(f"save.rejected.{timestamp}.json")
    while destination.exists():
        instant += timedelta(microseconds=1)
        timestamp = instant.strftime("%Y%m%dT%H%M%S%fZ")
        destination = save_path.with_name(f"save.rejected.{timestamp}.json")

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=save_path.parent,
                                         prefix=".save-rejected-", suffix=".tmp",
                                         delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, destination)
        if destination.read_bytes() != raw:
            raise OSError("rejected save copy did not match the original")
        return destination
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _book_defaults(state) -> dict:
    species = {}
    for species_id, entry in state.journal.items():
        if not isinstance(entry, dict):
            continue
        try:
            count = max(0, int(entry.get("count", 0)))
        except (TypeError, ValueError, OverflowError):
            count = 0
        if count <= 0:
            continue
        found = []
        conditions = {key: entry.get(key) for key in ("zone", "bait", "band")}
        if all(isinstance(value, str) and value for value in conditions.values()):
            found.append(conditions)
        species[species_id] = {"found": found, "shiny": 0, "since_shiny": 0}
    return species


def default_v2(state=None) -> dict:
    """Build the guide's v2 defaults, seeded only from existing save data."""
    from .data import PANTRY
    from .botidentity import default_profile
    from .skipperlook import DEFAULT as SKIPPER_DEFAULT
    schedule_seed = 0
    journal_species = {}
    scenes_seen = []
    scene_states = {}
    if state is not None:
        schedule_seed = state.narrative.schedule_seed
        journal_species = _book_defaults(state)
        if journal_species:
            scenes_seen = ["prologue"]
            scene_states = {"prologue": "done"}

    return {
        "mode": "cozy",
        "profile": default_profile(schedule_seed),
        # The player's cat (skipperlook); a save from before the creator gets this default look.
        "skipper": deepcopy(SKIPPER_DEFAULT),
        "needs": deepcopy(DEFAULT_NEEDS),
        "buff": None,
        "pantry": {item_id: 0 for item_id in PANTRY},
        "recipes": [], "dishes_known": [],
        "boat_extras": {},
        "book": {"species": journal_species, "tracked": None,
                 "title": "fishypedia", "dream_clue": None},
        "legendaries": {},
        "story": {"chapter": 0, "steps": {}, "scenes_seen": scenes_seen,
                  "pending_rewards": [], "scene_states": scene_states},
        "npcs": {"letters": [], "talk_days": {}},
        "keepsakes": [], "ripples_v2": [], "unlocks": [],
        # B2 and B4: the satchel's quest items, and what has been set at a mark (waypoint -> item).
        "satchel": [], "placed": {},
        # C3: Bot's hints given on each riddle or deduction task (task id -> n), for the Book's
        # "Solved without help". No reward depends on it.
        "hints_used": {},
        # C1: Bot's Field Sketches, one per subject: {subject_id: {lake, game_day}}, plus the
        # drawing's variant and, for a witness scene skipped, the gap Bot asks once to finish.
        "sketches": {},
        "calendar": {"weather_windows": {}},
        "settings": {
            "mode": "cozy",
            "text_size": 1,
            "dyslexia_font": False,
            "reduced_motion": False,
            "haul_speed": "normal",
            "captions": True,
            "volumes": {"master": 1.0, "music": 1.0,
                        "ambience": 1.0, "sfx": 1.0},
            "collar_visible": True,
            "third_person": False,
            "hide_hints": False,
            # B9 Assist: a task that wants a slow boat holds the throttle at its limit.
            "throttle_assist": False,
            "auto_anchor": False,
            "mouse_look": "normal",
            "units": "imperial",
            "objective_marker": True,
            "key_bindings": default_key_bindings(),
        },
        # Quest claims remain in narrative_v1.reward_claims, the existing
        # authority. This ledger covers the three reward kinds introduced with v2.
        "reward_claims": {"story": [], "legendary_record": [],
                          "book_stage_up": []},
    }


def merge_v2_defaults(state, saved_v2: object) -> dict:
    migrating = saved_v2 is None  # a v1 save gaining its v2 data (06 §3.3)
    if saved_v2 is None:
        saved_v2 = {}
    if not isinstance(saved_v2, dict):
        # The legacy envelope is still usable if only its v2 extension is
        # malformed. Preserve all legacy progress and start v2 from defaults.
        saved_v2 = {}
    defaults = default_v2(state)
    normalized = _normalize_known_v2(defaults, saved_v2, "v2")
    scene_states = normalized["story"]["scene_states"]
    if migrating and "prologue" not in scene_states:
        # A save with catches skips the prologue; one that never caught a fish gets it (V1-34).
        scene_states["prologue"] = "pending"

    # Mode and collar visibility predate this settings page in the v2 save
    # envelope. Keep those existing fields and the settings controls in sync
    # while allowing older saves to acquire the new settings keys safely.
    saved_settings = saved_v2.get("settings")
    if not isinstance(saved_settings, dict):
        saved_settings = {}
    mode = saved_settings.get("mode")
    if mode not in ("cozy", "old_salt"):
        mode = saved_v2.get("mode")
    if mode not in ("cozy", "old_salt"):
        mode = "cozy"
    normalized["mode"] = mode
    normalized["settings"]["mode"] = mode
    normalize_needs(normalized)
    from .comfort import normalize_food
    normalize_food(normalized)

    saved_profile = saved_v2.get("profile")
    saved_collar = saved_profile.get("collar") if isinstance(saved_profile, dict) else None
    if not isinstance(saved_collar, dict):
        saved_collar = {}
    collar_visible = saved_settings.get("collar_visible")
    if type(collar_visible) is not bool:
        collar_visible = saved_collar.get("visible")
    if type(collar_visible) is not bool:
        collar_visible = True
    normalized["settings"]["collar_visible"] = collar_visible
    normalized["profile"]["collar"]["visible"] = collar_visible
    from .botidentity import normalize_profile
    normalize_profile(normalized, state.narrative.schedule_seed if state is not None else 0)
    from .skipperlook import normalize as normalize_skipper
    normalize_skipper(normalized)
    if state is not None:
        seed_stage_claims(normalized, state.journal)
    return normalized


def _valid_leaf(value, default, path: str) -> bool:
    if path in ("v2.mode", "v2.settings.mode"):
        return value in ("cozy", "old_salt")
    if path == "v2.settings.text_size":
        return type(value) is int and value in (0, 1, 2)
    if path == "v2.settings.haul_speed":
        return value in ("normal", "quick", "instant")
    if path == "v2.settings.mouse_look":
        return value in MOUSE_LOOK_LEVELS
    if path == "v2.settings.units":
        return value in UNITS
    if path in ("v2.settings.dyslexia_font", "v2.settings.reduced_motion",
                "v2.settings.captions", "v2.settings.collar_visible",
                "v2.settings.third_person", "v2.settings.hide_hints", "v2.settings.throttle_assist",
                "v2.settings.objective_marker",
                "v2.profile.collar.visible"):
        return type(value) is bool
    if path.startswith("v2.settings.volumes."):
        try:
            return (type(value) in (int, float) and math.isfinite(value)
                    and 0.0 <= value <= 1.0)
        except OverflowError:
            return False
    if path == "v2.buff":
        return value is None or isinstance(value, dict)
    if path == "v2.needs.last_prompt_real_s":
        try:
            return type(value) in (int, float) and math.isfinite(value)
        except OverflowError:
            return False
    if default is None:
        return True
    if type(default) is bool:
        return type(value) is bool
    if type(default) is int:
        return type(value) is int
    if type(default) is float:
        try:
            return type(value) in (int, float) and math.isfinite(value)
        except OverflowError:
            return False
    return isinstance(value, type(default))


def _normalize_known_v2(default, saved, path: str):
    """Default malformed known fields while retaining unknown JSON fields."""
    if path == "v2.settings.key_bindings":
        # Resolve the map as a whole, before defaults fill any gap. A save from
        # before an action existed must reach normalize_key_bindings still lacking
        # it, so a key the player already uses is not handed to the newcomer too.
        if not isinstance(saved, dict):
            return normalize_key_bindings(None)
        normalized = normalize_key_bindings(saved)
        # Entries for actions this build does not know (from a newer save) ride along, as
        # unknown fields do everywhere else; only key names are kept, as only keys are bound.
        normalized.update({action: key for action, key in saved.items()
                           if action not in normalized and isinstance(key, str)})
        return normalized
    if isinstance(default, dict):
        if not isinstance(saved, dict):
            return deepcopy(default)
        normalized = deepcopy(saved)
        for key, child_default in default.items():
            if key in saved:
                normalized[key] = _normalize_known_v2(
                    child_default, saved[key], f"{path}.{key}")
            else:
                normalized[key] = deepcopy(child_default)
        return normalized
    if isinstance(default, list):
        return deepcopy(saved) if isinstance(saved, list) else deepcopy(default)
    return deepcopy(saved) if _valid_leaf(saved, default, path) else deepcopy(default)


def load_game_save(save_path: str | Path, state_type: Type,
                   world_factory: Callable[[str], object],
                   legacy_path: str | Path | None = None, *,
                   persist_changes: bool = True):
    """Load, migrate, or recover a save and return its world and live state.

    Args:
        save_path: Active save path; existing backup files share its directory.
        state_type: Simulation class providing ``load`` and ``new`` constructors.
        world_factory: Build the authored world named by the selected save.
        legacy_path: Optional install-era save searched after active backups.
        persist_changes: If False, keep migrations/recovery in memory and do not
            write, back up, replace, or rename any save file.

    Returns:
        ``(world, state, has_save)``; the bool is false when no candidate loads.

    Raises:
        UnsupportedSaveVersionError: The newest readable candidate is from a
            newer game version. OSError: An unreadable active candidate fails.

    Side effects:
        Reads candidate save files. When ``persist_changes`` is true, may write
        migration backups, recovery copies, and a migrated/recovered active save.
    """
    target = Path(save_path)
    active_existed = target.is_file()
    candidates = save_candidates(target, legacy_path)
    for source in candidates:
        try:
            source_text = source.read_text(encoding="utf-8")
        except OSError:
            if is_backup_path(source, target):
                continue
            raise
        except UnicodeDecodeError:
            # Invalid text makes this candidate corrupt, just like malformed
            # JSON. Keep checking backups so a readable older save can load.
            continue

        try:
            raw = json.loads(source_text)
            if not isinstance(raw, dict):
                raise ValueError("save root must be an object")
            version = raw.get("version")
            current_version = getattr(state_type, "SAVE_VERSION", 2)
            if type(version) is int and version > current_version:
                raise UnsupportedSaveVersionError(version, current_version)
            lake_id = raw.get("lake_id", "briar")
            if not isinstance(lake_id, str):
                raise ValueError("saved lake id must be text")
            world = world_factory(lake_id)
            state = state_type.load(source, world)
        except UnsupportedSaveVersionError:
            raise
        except OSError:
            if is_backup_path(source, target):
                continue
            raise
        except _LOAD_ERRORS:
            continue

        from_backup = is_backup_path(source, target)
        is_v1 = version == 1
        is_other_source = source.resolve() != target.resolve()
        if persist_changes and active_existed and is_other_source:
            _preserve_rejected_save(target)
        if is_v1:
            if persist_changes:
                if not from_backup:
                    _write_backup(source, target)
                state.save(target, update_stamp=False)
        elif persist_changes and is_other_source:
            state.save(target)
        if from_backup or (active_existed and is_other_source):
            message = ("Your save was restored from a backup." if persist_changes else
                       "A backup was loaded for Devmode; save files were not changed.")
            state.toast(message)
        return world, state, True

    world = world_factory("briar")
    state = state_type.new(world)
    if candidates:
        if active_existed:
            if persist_changes:
                _preserve_rejected_save(target)
                message = "The saved game could not be restored. A copy was kept for recovery."
            else:
                message = ("The saved game could not be restored. "
                           "Devmode left all save files untouched.")
            state.toast(message)
        else:
            state.toast("The saved game could not be restored. Your files are still available in the save folder.")
    return world, state, False
