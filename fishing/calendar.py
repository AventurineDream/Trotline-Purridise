"""Dawn-based weeks, Lake Days and reproducible weather opportunities.

Plans use a private fork of the saved schedule seed, never the fishing RNG.
Every day reserves the full rare-weather opportunities before filling in the
remaining forecast. Eligibility can therefore change without rewriting a plan.
This module plans opportunities; legendary equipment/story gates remain with
the legendary encounter system.
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
import math

from .data import (CALENDAR_DATA, LAKE_DAYS, LEGENDARY_WINDOWS, PANTRY,
                   PANTRY_CAPACITY, SPECIES_BY_ID, WEATHER_RESERVATIONS,
                   band_of, clock_string, hour_of_day)

WEEKDAYS = ('Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday')
LAKE_IDS = ('briar', 'cedar', 'flathead', 'crater', 'nebula')
PLAN_VERSION = 1
DAY_MINUTES = 1440
WEEK_MINUTES = 7 * DAY_MINUTES


def day_number(minutes):
    """Game days begin at 06:00, matching the existing NPC schedule."""
    return max(0, math.floor(minutes / DAY_MINUTES))


def weekday(minutes):
    """Return the Sunday-first weekday (0–6) at game `minutes`; days roll at 06:00."""
    return day_number(minutes) % 7


def day_name(minutes):
    """Return the weekday name at game `minutes`, without changing the saved clock."""
    return WEEKDAYS[weekday(minutes)]


def in_hours(hour, start, end):
    return start <= hour < end if start < end else hour >= start or hour < end


def lake_day(lake_id, minutes):
    """Return `lake_id`'s special at game `minutes`, or None on a quiet weekday."""
    return next((row for row in LAKE_DAYS if row.lake == lake_id and row.weekday == weekday(minutes)), None)


def active_lake_day(lake_id, minutes, zone):
    """The Lake Day boosting bites in `zone` of `lake_id` at game minute `minutes`, or None.

    A Lake Day boosts on its weekday, in its time band ('any' is all day) and, when it names
    zones, only in those. `boosts` says which species it lifts. `species_rates` looks this up
    once per hook rather than once per species, which keeps long offline catch-ups fast.
    """
    special = lake_day(lake_id, minutes)
    if special is None or (special.band != 'any' and special.band != band_of(hour_of_day(minutes))):
        return None
    if special.zones and zone not in special.zones:
        return None
    return special


def boosts(special, species_id):
    """Whether Lake Day `special` lifts `species_id`: any, unless it names species or foods."""
    if not (special.species or special.foods):
        return True
    species = SPECIES_BY_ID.get(species_id)
    return species_id in special.species or (species is not None and species.food in special.foods)


def rate_multiplier(lake_id, minutes, species_id, zone):
    """Bite-rate multiplier for one species in `zone`: the active Lake Day's, otherwise 1.0."""
    special = active_lake_day(lake_id, minutes, zone)
    return special.multiplier if special is not None and boosts(special, species_id) else 1.0


def apply_rates(state, rates, zone):
    return {sid: rate * rate_multiplier(state.lake_id, state.game_minutes, sid, zone)
            for sid, rate in rates.items()}


def _fork(seed, purpose):
    from .sim import RNG
    digest = hashlib.sha256(f'calendar:{PLAN_VERSION}:{seed}:{purpose}'.encode()).digest()
    return RNG(int.from_bytes(digest[:8], 'big'))


def _rotated(seed, lake_id, index, weathers, day):
    """A reserved slot with several weathers brings each of them within any 3 game days, so an
    open task waiting for one of them comes round as surely as a legendary's (B5, `02 §3` rule
    6). Two weathers share each aligned pair of days in a drawn order; three take turns."""
    if len(weathers) == 2:
        pair, second = divmod(day, 2)
        flip = int(_fork(seed, f'reserve:{lake_id}:{index}:{pair}').u01() < 0.5)
        return weathers[second ^ flip]
    offset = int(_fork(seed, f'reserve:{lake_id}:{index}').u01() * len(weathers))
    return weathers[(day + offset) % len(weathers)]


@lru_cache(maxsize=32)
def weekly_plan(seed, lake_id, week):
    """Return 168 deterministic hourly conditions for Sunday-first `week` and `lake_id`.

    `seed` is the saved schedule seed; slot zero is Sunday 06:00. Unknown lakes raise
    ValueError. Keep the seed fork/version stable: reordering weekdays must not reroll
    the ordinary weather draws or consume fishing RNG.
    """
    if lake_id not in LAKE_IDS:
        raise ValueError('Unknown forecast lake: ' + str(lake_id))
    rng = _fork(seed, f'{lake_id}:{week}')
    hours = []
    for day in range(7):
        minute = (week * 7 + day) * DAY_MINUTES
        special = lake_day(lake_id, max(0, minute))
        reserved = []
        for index, row in enumerate(row for row in WEATHER_RESERVATIONS if row.lake == lake_id):
            rng.u01()  # still drawn, so the ordinary weather after it never moves
            reserved.append((row, row.weathers[0] if len(row.weathers) == 1 else
                             _rotated(seed, lake_id, index, row.weathers, week * 7 + day)))
        for slot in range(24):
            if slot % 2 == 0:
                condition = rng.pick({'clear': 3, 'fair': 4, 'overcast': 2, 'drizzle': 1})
            hour = (slot + 6) % 24
            biased = special and special.weather_bias and (special.band == 'any' or special.band == band_of(hour))
            value = special.weather_bias if biased else condition
            if value == 'fog_clear':
                # Fog Lift's two dawn hours: the mist clears after 06:00.
                value = 'fog' if hour == 6 else 'clear'
            for reservation, weather in reserved:
                if in_hours(hour, reservation.start_hour, reservation.end_hour):
                    value = weather
            hours.append(value)
    return tuple(hours)


def planned_weather(seed, lake_id, minutes):
    hour = math.floor(minutes / 60)
    week, slot = divmod(hour, 168)
    return weekly_plan(seed, lake_id, week)[slot]


def weather_spans(state, start, end):
    """The planned weather between two game minutes, as [weather, minutes] spans in order."""
    spans = []
    minute = start
    while minute < end:
        boundary = min(end, (math.floor(minute / 60) + 1) * 60)
        weather = weather_at(state, minute)
        if spans and spans[-1][0] == weather:
            spans[-1][1] += boundary - minute
        else:
            spans.append([weather, boundary - minute])
        minute = boundary
    return spans


def forecast_seed(state):
    value = state.v2.get("calendar", {}).get("seed")
    return value if type(value) is int else state.rng.s


def weather_at(state, minutes=None):
    """Read-only: safe in paused UI, rendering and future forecast previews."""
    return planned_weather(forecast_seed(state), state.lake_id,
                           state.game_minutes if minutes is None else minutes)


def ensure_plans(state):
    """Persist two weeks per lake; preserve unknown future calendar fields."""
    calendar = state.v2.setdefault('calendar', {})
    if not isinstance(calendar, dict):
        calendar = state.v2['calendar'] = {}
    calendar['seed'] = forecast_seed(state)
    windows = calendar.get('weather_windows')
    if not isinstance(windows, dict):
        windows = calendar['weather_windows'] = {}
    week = int(state.game_minutes // WEEK_MINUTES)
    wanted = {f'{lake}:{w}' for lake in LAKE_IDS for w in (week, week + 1)}
    for key in list(windows):
        if isinstance(key, str) and key.split(':', 1)[0] in LAKE_IDS and key not in wanted:
            del windows[key]
    for lake in LAKE_IDS:
        for w in (week, week + 1):
            key = f'{lake}:{w}'
            row = windows.get(key)
            row = dict(row) if isinstance(row, dict) else {}
            row.update(version=PLAN_VERSION, seed=forecast_seed(state), week=w,
                       hours=list(weekly_plan(forecast_seed(state), lake, w)))
            windows[key] = row


def window_favorable(seed, window, minutes):
    hour = hour_of_day(minutes)
    if not in_hours(hour, window.start_hour, window.end_hour):
        return False
    weather = planned_weather(seed, window.lake, minutes)
    if window.weathers and weather not in window.weathers:
        return False
    if window.recent_rain:
        # Include exactly the preceding six hours, never a future rain slot.
        first = math.floor((minutes - 360) / 60)
        last = math.floor(minutes / 60)
        return any(planned_weather(seed, window.lake, h * 60) == 'drizzle'
                   for h in range(first, last + 1))
    return True


def next_legendary_window(seed, legendary_id, eligible_minute):
    """Return a real >=120-minute opportunity starting within three game days.

    Start at the eligibility instant, including fractional hours; do not count
    the already elapsed portion of an active opportunity toward its duration.
    """
    window = LEGENDARY_WINDOWS[legendary_id]
    minute = float(eligible_minute)
    deadline = minute + 3 * DAY_MINUTES
    start = None
    while minute <= deadline + window.minimum_minutes:
        boundary = (math.floor(minute / 60) + 1) * 60
        favorable = window_favorable(seed, window, minute)
        if favorable:
            if start is None:
                start = minute
            if boundary - start >= window.minimum_minutes and start <= deadline:
                return start, start + window.minimum_minutes
        else:
            start = None
        minute = boundary
    raise ValueError(f'No three-day weather opportunity for {legendary_id}')


def cookout_active(minutes):
    """Whether game `minutes` fall on Sunday, 17:00 inclusive to 20:00 exclusive."""
    event = CALENDAR_DATA['cookout']
    return weekday(minutes) == event['weekday'] and in_hours(hour_of_day(minutes), event['start_hour'], event['end_hour'])


def cookout_friends(content, lake_id):
    return tuple(row for row in content.npcs.values() if row['anchor_id'].startswith(lake_id + ':'))


def cookout_gift(state):
    """The same preview on every visit/reload; independent of fishing draws."""
    pool = tuple(item.id for item in PANTRY.values() if item.lake in ('all', state.lake_id))
    rng = _fork(forecast_seed(state), f'cookout:{state.lake_id}:{day_number(state.game_minutes)}')
    return pool[min(len(pool)-1, int(rng.u01()*len(pool)))]


def cookout_error(state, world, fish_index=None):
    from .kitchen import at_landing, eligible_fish
    if state.lake_id != world.id or not cookout_active(state.game_minutes) or not at_landing(state, world):
        return 'Join the landing cookout on Sunday, 17:00–20:00.'
    claims = state.v2['calendar'].get('cookout_gifts', {})
    if isinstance(claims, dict) and claims.get(world.id) == day_number(state.game_minutes):
        return 'Your fish is already on the table. Stay for the company.'
    fish = eligible_fish(state, 'any', food_only=False)
    if not fish or (fish_index is not None and fish_index not in fish):
        return 'Bring one ordinary fish. Special fish stay safe.'
    if state.v2['pantry'].get(cookout_gift(state), 0) >= PANTRY_CAPACITY:
        return 'Make room for the pantry gift before sharing your fish.'
    return None


def share_fish(state, world, fish_index=None):
    from .kitchen import eligible_fish
    error = cookout_error(state, world, fish_index)
    if error:
        return error
    chosen = eligible_fish(state, 'any', food_only=False)[0] if fish_index is None else fish_index
    gift = cookout_gift(state)
    state.well.pop(chosen)
    state.v2['pantry'][gift] = state.v2['pantry'].get(gift, 0) + CALENDAR_DATA['cookout']['gift_count']
    ledger = state.v2['calendar'].get('cookout_gifts')
    if not isinstance(ledger, dict):
        ledger = state.v2['calendar']['cookout_gifts'] = {}
    ledger[world.id] = day_number(state.game_minutes)
    state.toast('A fish for the table. A gift of ' + PANTRY[gift].name + ' for your pantry.')
    return None


def chat(state, world, npc_id, content):
    from .kitchen import at_landing
    if not cookout_active(state.game_minutes) or not at_landing(state, world):
        return False
    if npc_id not in {row['id'] for row in cookout_friends(content, world.id)}:
        return False
    ledger = state.v2['calendar'].get('cookout_chats')
    if not isinstance(ledger, dict):
        ledger = state.v2['calendar']['cookout_chats'] = {}
    if ledger.get(npc_id) == day_number(state.game_minutes):
        return False
    ledger[npc_id] = day_number(state.game_minutes)
    row = content.npcs[npc_id]
    state.toast(row['name'] + ': ' + CALENDAR_DATA['cookout_lines'][npc_id], 8)
    return True


def active_tick(state, before):
    """Only actual online world time can cause an invitation or morning note."""
    if state.game_minutes <= before:
        return
    from . import comfort
    calendar = state.v2['calendar']
    today = day_number(state.game_minutes)
    special = lake_day(state.lake_id, state.game_minutes)
    notes = calendar.get('lake_day_notes')
    if not isinstance(notes, dict):
        notes = calendar['lake_day_notes'] = {}
    if special and notes.get(state.lake_id) != today:
        state.toast(f'It is {day_name(state.game_minutes)}. On {state._world.name}, that means {special.name}.')
        notes[state.lake_id] = today
    if calendar.get('invitation_day') != today or not calendar.get('invitations_used', 0):
        comfort.weather_invitation(state)


def forecast_day(state, day):
    """Merged clock spans for a single dawn-to-dawn journal row."""
    start = day * DAY_MINUTES
    spans = []
    for slot in range(24):
        weather = weather_at(state, start + slot * 60)
        if spans and spans[-1][2] == weather:
            spans[-1] = (spans[-1][0], start + (slot + 1) * 60, weather)
        else:
            spans.append((start + slot * 60, start + (slot + 1) * 60, weather))
    return tuple(spans)


def forecast_text(state, day):
    return [f'{clock_string(start)}–{clock_string(end)}: {weather.replace("_", " ")}'
            for start, end, weather in forecast_day(state, day)]
