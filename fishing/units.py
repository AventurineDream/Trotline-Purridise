"""Feet or metres: the Units setting and the lengths the game shows the Skipper.

The world is built in metres. The Units setting (``v2.settings.units``) picks how
distances and depths read on screen: "imperial" (feet, the default, as the depth
finder always read) or "metric" (metres).
"""

from __future__ import annotations

FEET_PER_METRE = 3.28084
UNITS = ("imperial", "metric")
UNIT_LABELS = {"imperial": "Feet", "metric": "Metres"}


def units(settings) -> str:
    """The saved Units choice, "imperial" for anything unknown."""
    value = settings.get("units") if isinstance(settings, dict) else None
    return value if value in UNITS else "imperial"


def state_units(state) -> str:
    """The Units choice in a save's settings."""
    v2 = getattr(state, "v2", None)
    return units(v2.get("settings") if isinstance(v2, dict) else None)


def cycle(current: str, step: int = 1) -> str:
    """The next Units choice (there are two, so either way flips it)."""
    current = current if current in UNITS else "imperial"
    return UNITS[(UNITS.index(current) + (1 if step >= 0 else -1)) % len(UNITS)]


def label(choice: str) -> str:
    return UNIT_LABELS.get(choice, UNIT_LABELS["imperial"])


def distance(metres: float, choice: str) -> str:
    """A distance to read at a glance: "85 ft", "1,240 ft", "26 m", "1.2 km".

    Feet stay feet however far (an angler's lake), rounded to 5 past 100; metres turn
    to kilometres with one decimal from 1,000 m.
    """
    metres = max(0.0, float(metres))
    if choice == "metric":
        if metres >= 1000.0:
            return f"{metres / 1000.0:.1f} km"
        return f"{metres:.0f} m"
    feet = metres * FEET_PER_METRE
    if feet >= 100.0:
        feet = round(feet / 5.0) * 5.0
    return f"{feet:,.0f} ft"


def depth(metres: float, choice: str, upper: bool = False) -> str:
    """A depth: whole feet, or metres to one decimal under 10 m."""
    metres = max(0.0, float(metres))
    if choice == "metric":
        text = f"{metres:.1f} m" if metres < 10.0 else f"{metres:.0f} m"
    else:
        text = f"{metres * FEET_PER_METRE:.0f} ft"
    return text.upper() if upper else text


def depth_range(low: float, high: float, choice: str) -> str:
    """A depth band, "6–20 ft" or "2–6 m"."""
    if choice == "metric":
        return f"{low:.0f}–{high:.0f} m"
    return f"{low * FEET_PER_METRE:.0f}–{high * FEET_PER_METRE:.0f} ft"
