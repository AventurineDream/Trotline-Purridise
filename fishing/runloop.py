"""The windowed run loop: open the save, drive a Session every frame, render, play audio.

``__main__`` calls ``run`` for interactive play. Each frame polls the platform, ticks the
``game.Session``, renders the lake and UI, and feeds the mixer. Lake trips load behind the
travel card: ``_WorldLoad`` builds the World on a worker thread while this (GL) thread keeps
presenting frames and servicing window events, then ``Session.arrive`` commits it. All GL
work and every Session call stay on this thread.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
import sys
import threading
import time
import traceback

import numpy as np

from . import mouselook, saveslots, staging
from . import detail as detail_tiers
from .audio import Audio, shutdown_stores
from .bundle import is_frozen
from .data import LAKES, hour_of_day
from .game import Session, TOAST_VISIBLE_MODES
from .imageops import resize_rgb
from .lakes import LoadingQuips
from .platform import Platform, Text
from .quests import scene_state
from .render import Renderer
from .savepaths import LEGACY_SAVE, load_game_save, resolve_save_path
from .sim import State
from .ui import GAME_TITLE, UI
from .weather import weather_visuals
from .world import World


# A fixed level chase pose keeps the boat centred without adding camera animation.
THIRD_PERSON_DISTANCE = 6.0  # world units behind the boat
THIRD_PERSON_ELEVATION = 2.2  # world units above the pilot's eye


def _save_target(root: Path, override: str | Path | None) -> tuple[Path, bool]:
    """Use a local compatibility path if SDL cannot provide the user folder."""
    try:
        return resolve_save_path(override), False
    except RuntimeError:
        if override is not None:
            raise
        return root / "saves" / "save.json", True


def _window_size(display_w: int, display_h: int) -> tuple[int, int]:
    width = min(1440, int(display_w * 0.88), int(display_h * 0.88 * 16 / 9))
    width = max(480, width // 16 * 16)
    return width, width * 9 // 16


def app_root() -> Path:
    """The folder that holds the install-era saves/ folder (the executable's, in a build)."""
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class OpenedSave:
    """What ``open_save`` resolved for this run.

    The loaded ``world`` and ``state``; ``has_save`` (whether any save was found); the main
    save ``path``; the install-era ``legacy_path`` searched (None when ``--save`` bypassed it
    or the legacy copy is retired); whether the legacy save was the source; and whether
    SDL's folder failed so the local ``saves/`` folder is used.
    """

    world: World
    state: State
    has_save: bool
    path: Path
    legacy_path: Path | None
    # The install-era save was the source: the platform folder had no save yet.
    started_from_legacy: bool
    used_local_fallback: bool


def open_save(save_path: str | Path | None = None, *, persist_changes: bool = True) -> OpenedSave:
    """Select, migrate, or recover the save for this run.

    Args:
        save_path: Optional explicit save path; otherwise use the platform location.
        persist_changes: Whether load-time migration/recovery may write save files.

    Returns:
        The loaded world, state, and save-selection metadata.

    Side effects:
        Reads saves; when enabled, migration/recovery may write backups and saves.
    """
    root = app_root()
    target, used_local_fallback = _save_target(root, save_path)
    # A renamed-away main save retires its install-era v1: the marker beside the
    # save file keeps the stale legacy copy out of save_candidates forever.
    legacy_path = (root / LEGACY_SAVE
                   if save_path is None and not saveslots.legacy_retired(target)
                   else None)
    started_from_legacy = (legacy_path is not None and legacy_path.is_file()
                           and not target.is_file())
    world, state, has_save = load_game_save(
        target, State, World, legacy_path=legacy_path, persist_changes=persist_changes)
    return OpenedSave(world, state, has_save, target, legacy_path,
                      started_from_legacy, used_local_fallback)


def run(*, software=False, save_path: str | Path | None = None, dev=False,
        detail: str | None = None) -> None:
    """Run interactive play with optional software rendering and unsaved Devmode.

    Args:
        software: Use the CPU renderer instead of the OpenGL renderer.
        save_path: Optional save path; None selects the platform save location.
        dev: Enable playtest controls and suppress all save writes.
        detail: Detail tier name, or None/``auto`` to fit available memory.

    Side effects:
        Opens a resizable game window and shows its pointer outside gameplay.
        Ordinary play saves, while Devmode remains in memory.
    """
    opened = open_save(save_path, persist_changes=not dev)
    world, state, has_save = opened.world, opened.state, opened.has_save
    if opened.used_local_fallback:
        state.toast("Platform save folder unavailable; using the local save folder.")
    session = Session(world, opened.path, state, has_save, dev=dev,
                      legacy_path=opened.legacy_path)
    session.defer_travel = True  # trips load behind the travel card (_enter_lake)

    dw, dh = Platform.display_size()
    width, height = _window_size(dw, dh)
    platform = Platform(width, height, GAME_TITLE,graphics=not software)
    # Do not create render targets until an initially minimized drawable exists.
    while min(platform.viewport) <= 0:
        if platform.poll(0).quit:
            platform.close()
            return
        time.sleep(1 / 30)
    width, height = platform.viewport
    software_backend = software or platform.context is None
    renderer_name = (str(platform.context.info.get("GL_RENDERER", "")).lower()
                     if platform.context is not None else "")
    software_tier = software_backend or any(
        name in renderer_name for name in ("llvmpipe", "softpipe", "swrast"))
    # Text, UI, and audio snapshot tier budgets; Mesa software GL needs the same
    # low-memory policy as the CPU renderer even though its GL context is usable.
    detail_tiers.configure(software=software_tier, override=detail)
    text = Text()
    ui = UI(text, world)
    # One picker for the run, so startup and every trip after it vary without repeats.
    quips = LoadingQuips()
    # Show a real first frame while the forest and shaders initialize.
    loading = np.empty((height,width,3),np.uint8)
    loading[:] = (17,31,32)
    ui._center(loading,GAME_TITLE,width/2,int(height*0.40),
               max(36,height//12),(238,233,216),"serif")
    _loading_quip(ui, loading, quips.pick(world.id), int(height*0.58))
    platform.present(loading)
    try:
        audio = Audio(tier=detail_tiers.current().name)
        renderer = _build_renderer(platform, session, world, (width, height),
                                   software_backend, software_tier)
        ui.fish_card_renderer = getattr(renderer, "fish_card", None)
    except BaseException:
        # Setup failed before the loop's finally exists: stop the stores first, as quit does (#168).
        shutdown_stores()
        raise
    last = platform.ticks()
    save_acc = 0.0
    blip = None
    low = None
    frame_deadline = time.perf_counter()
    previous_frame_started = None
    smooth_frame_ms = 0.0
    perf_sample_at = 0.0
    try:
        while not session.quit:
            frame_started = time.perf_counter()
            # The first frame has no predecessor to time against.
            frame_elapsed = (None if previous_frame_started is None
                             else frame_started - previous_frame_started)
            previous_frame_started = frame_started
            now = platform.ticks()
            dt = min(0.25, max(0.0, (now - last) / 1000.0))
            last = now
            keys = platform.poll(dt)
            session.tick(keys, dt)
            if session.sound:
                from .bot import sound_kind
                audio.blip(sound_kind(session.state, session.sound))
            for kind in session.cues:  # music and calendar cues on their own buses (V1-38)
                audio.blip(kind)
            if session.quit:
                break
            _sync_pointer(platform, session)
            viewport = keys.viewport
            if viewport[0] <= 0 or viewport[1] <= 0:
                # Keep consuming window/input events without allocating empty render targets.
                time.sleep(1 / 30)
                continue
            if viewport != (width, height):
                width, height = viewport
                session.ui.pointer.begin(None, viewport)
                platform.make_current()
                render_world = renderer.world
                renderer.close()
                renderer = _build_renderer(platform, session, render_world, viewport,
                                           software_backend, software_tier)
                ui.fish_card_renderer = getattr(renderer, "fish_card", None)
                loading = np.empty((height, width, 3), np.uint8)
                low = None
            if _lake_swap_due(renderer, session):
                # The transition runs on the last lake image without its HUD.
                scene = low
                if scene is not None and scene.shape[:2] != (height, width):
                    scene = resize_rgb(scene, width, height)
                renderer, ui = _enter_lake(platform, session, renderer, ui, text, loading,
                                           software_backend, software_tier, scene, quips=quips)
                # The startup variable must not retain the first lake's grids.
                world = session.world
                last = platform.ticks()
            cam = _camera(renderer, session)
            platform.make_current()
            low = renderer.render(session.state, cam)
            # The UI paints into a separate array: `low` stays HUD-free for the lake transition.
            big = (low.copy() if low.shape[:2] == (height, width)
                   else resize_rgb(low, width, height))
            ui.draw(big, session.state, session.ui, cam)
            if session.dev_mode is not None:
                if frame_elapsed is not None:
                    smooth_frame_ms = (frame_elapsed * 1000 if not smooth_frame_ms
                                       else smooth_frame_ms * 0.9 + frame_elapsed * 100)
                if time.perf_counter() - perf_sample_at >= 1.0:
                    from .verify import gpu_memory_bytes, rss_bytes
                    gpu_bytes = gpu_memory_bytes()
                    session.dev_mode.perf = (
                        # One rate from the smoothed frame time, so the two figures agree.
                        1000.0 / smooth_frame_ms if smooth_frame_ms else 0.0,
                        smooth_frame_ms, rss_bytes() / 1024**2,
                        None if gpu_bytes is None else gpu_bytes / 1024**2,
                    )
                    perf_sample_at = time.perf_counter()
                    # Once a second is prompt enough to follow a keyboard-layout switch.
                    session.dev_mode.refresh_key_label(platform)
                session.dev_mode.draw(big, ui)
            platform.present(big)
            motion_reduced = bool(session.state.v2.get("settings", {}).get("reduced_motion", False))
            if session.world_running() and not motion_reduced:
                renderer.poke_splashes(session.state)
            minutes = session.state.game_minutes
            boat = session.state.boat
            electric = (session.state.boat_id=="rowboat" and session.state.rowboat_trolling_motor
                        and session.state.rowboat_battery_kwh>0)
            audio.update(dt, session.state.throttle, session.state.speed, session.state.muted,
                         hour=hour_of_day(minutes), lake_id=session.state.lake_id,
                         rain=float(weather_visuals(minutes, session.state)["rain"]),
                         sailing=session.state.sail_raised,
                         # A starlight barge glides without either sound.
                         motorized=electric or (boat.fuelled and session.state.boat_id!="rowboat"
                                 and session.state.engine_on),
                         electric=electric,
                         rowing=(boat.power in ("paddle", "oars") and not electric
                                 and abs(session.state.throttle)>0.01),
                         volumes=session.state.v2.get("settings", {}).get("volumes", {}),
                         finale=scene_state(session.state, "story_c5_whale") == "done",
                         bonus_music=session.has_reward("beta_songs"))
            for kind in audio.take_played():
                session.hear_ambient(kind)
            if session.ui.mode != "title" or session.ui.has_save:
                save_acc += dt
                if save_acc >= 45.0:
                    session.save()
                    save_acc = 0.0
            # Unfocused windows idle at 30 Hz; otherwise the loop targets 60 Hz.
            # Accepted swap intervals may still return immediately on some drivers,
            # so keep a 240 Hz safety floor when focused.
            period = 1 / 30 if not session.focused else 1 / 60
            if getattr(platform, "vsync", False) and session.focused:
                period = 1 / 240
            frame_deadline += period
            remaining = frame_deadline - time.perf_counter()
            if remaining > 0:
                time.sleep(remaining)
            else:
                frame_deadline += math.ceil(-remaining / period) * period
    finally:
        # Free a confined pointer before anything below can raise (#224).
        platform.set_pointer_grab(False)
        # Frozen builds run on threads the interpreter joins at exit: stop them first (#168).
        shutdown_stores()
        if session.ui.mode != "title":
            try:
                session.save()
            except OSError:
                pass
        audio.close()
        ui.close()
        renderer.close()
        text.close()
        platform.close()


def _build_renderer(platform, session, world, size, software_backend, software_tier):
    """Build `world`'s renderer for a `size` (width, height) pixel window, pumping events.

    Every renderer build in the run loop goes through here, so none is silent: the GL
    build calls `_pump_events` between its stages. `software_backend` and `software_tier`
    select the backend and detail tier as in `run`.
    """
    render_width, render_height = detail_tiers.render_dimensions(
        size[0], size[1], software=software_tier)
    return Renderer(world, render_width, render_height,
                    software=software_backend, context=platform.context,
                    output_size=size, progress=lambda: _pump_events(platform, session))


def _lake_swap_due(renderer, session) -> bool:
    """Whether the run loop must enter a lake: a trip is queued or the session changed lakes.

    A new game, a Devmode reset and a synchronous trip swap `session.world` directly; a
    windowed trip only queues `session.pending_lake` until `_enter_lake` builds and commits it.
    """
    return renderer.world is not session.world or session.pending_lake is not None


class _WorldLoad:
    """Build one lake's World on a worker thread while the GL thread keeps the window alive.

    World generation is pure NumPy and Python on data owned by the new World, with no GL
    and no writes to shared state. It reads only module-level tables that nothing mutates
    (LAKES, ANCHORS), so the worker's result matches a synchronous build. The GL thread
    reads `world` or `error` only after `done` is set. The thread is a daemon, so quitting
    mid-load does not wait for it.
    """

    def __init__(self, lake_id: str):
        """Start building `lake_id` (a LAKES key) on a new daemon thread."""
        self.lake_id = lake_id
        self.world: World | None = None
        self.error: BaseException | None = None
        self.done = threading.Event()
        threading.Thread(target=self._build, name=f"world-{lake_id}", daemon=True).start()

    def _build(self) -> None:
        try:
            self.world = World(self.lake_id)
        except BaseException as exc:  # reported on the GL thread by _await_world
            self.error = exc
        finally:
            self.done.set()


def _pump_events(platform, session) -> None:
    """Service window events once, so the compositor sees the game answering.

    Safe between GL build stages: `poll` reads SDL events and the drawable size, and
    touches no GL state. Input edges seen here are dropped, but a quit is kept; it takes
    effect once the build in progress finishes, since a GL build cannot stop midway.
    """
    if platform.poll(0.0).quit:
        session.quit = True


def _await_world(platform, session, load: _WorldLoad, frame) -> World | None:
    """Keep presenting `frame` and servicing window events until `load` finishes.

    Returns:
        The built World. None when the player quit (`session.quit` is set) or the build
        failed (reported on stderr and to the player). Either way the lake, its save and
        the renderer are untouched.
    """
    # Re-present and poll at 30 Hz: the card stays current and the OS sees window events
    # far more often than its not-responding timeout. done.wait returns as soon as the
    # World is ready, so this cadence adds no delay to the swap. The pointer is freed first:
    # this loop never syncs the grab, so a focus loss here must not leave it confined (#224).
    platform.set_pointer_grab(False)
    while not load.done.wait(1 / 30):
        if platform.poll(0.0).quit:
            session.quit = True
            return None
        platform.present(frame)
    if load.world is None:
        if load.error is not None:
            traceback.print_exception(load.error, file=sys.stderr)
        message = (f"{LAKES[load.lake_id]['name']} would not open. "
                   f"You're still at {session.world.name}.")
        if session.ui.mode in TOAST_VISIBLE_MODES:
            session.state.toast(message)
        else:
            session.ui.note = message  # the shop and other menus show notes, not toasts
        return None
    return load.world


def _enter_lake(platform, session, renderer, ui, text, loading, software_backend,
                software_tier, last_frame, *, quips: LoadingQuips | None = None):
    """Swap to the session's new lake and return its renderer and UI.

    Travel to or from the Lagoon tips into starlight from the last lake image
    (`last_frame`, without the HUD); the new lake loads under the full
    starfield, which carries the travel card's text. Other routes show the
    plain loading card. Both name the destination and add a quip from
    `quips` (a fresh picker when None) for the destination lake.

    A deferred trip (`session.pending_lake`) builds the World on a worker thread
    behind that card, servicing window events throughout, and then commits it with
    `session.arrive`. The GL renderer is then built on this thread, with an event
    pump between its stages. A quit or a failed build before the commit leaves the old
    lake, renderer and UI in place and clears the pending trip. Once `session.arrive` has
    run, the new lake is kept even if the player quits during the renderer build.
    """
    from . import starlight
    height, width = loading.shape[:2]
    destination = session.pending_lake or session.world.id
    name = LAKES[destination]["name"]
    load = _WorldLoad(destination) if session.pending_lake is not None else None
    starlit = (last_frame is not None
               and starlight.touches_starlight(renderer.world.id, destination))
    reduced = bool(session.state.v2.get("settings", {}).get("reduced_motion", False))
    quip = (quips if quips is not None else LoadingQuips()).pick(destination)
    if starlit:
        _play_starlight(platform, session, last_frame, None, 0.0, starlight.TIP_END, reduced,
                        card=(ui, name, quip))
        hold = None
        if load is not None:
            # The tip's last frame, card and all, stays up until the lake is built.
            hold = starlight.frame(last_frame, None, starlight.TIP_END, reduced_motion=reduced)
            _travel_card_text(ui, hold, name, quip)
    else:
        loading[:] = (17,31,32)
        _travel_card_text(ui, loading, name, quip)
        platform.present(loading)
        hold = loading
    if load is not None:
        world = None if session.quit else _await_world(platform, session, load, hold)
        if world is None:
            session.pending_lake = None
            return renderer, ui
        session.arrive(world)
    # The starlight card spans the UI swap; keep the player's text size and font on it.
    text_style = (ui._text_scale, ui._dyslexia_font)
    ui.close()
    renderer.close()
    ui = UI(text,session.world)
    ui._text_scale, ui._dyslexia_font = text_style
    renderer = _build_renderer(platform, session, session.world, (width, height),
                               software_backend, software_tier)
    ui.fish_card_renderer = getattr(renderer, "fish_card", None)
    if starlit and not session.quit:
        platform.make_current()
        # The HUD returns with the first ordinary frame on the new water.
        arrival = renderer.render(session.state, _camera(renderer, session))
        if arrival.shape[:2] != (height, width):
            arrival = resize_rgb(arrival, width, height)
        _play_starlight(platform, session, last_frame, arrival, starlight.TIP_END, 1.0, reduced,
                        card=(ui, session.world.name, quip))
    return renderer, ui


# Join the text with the starfield while the old lake remains visible beneath it.
# Clear the card as the new water surfaces so its copy stays legible over the transition.
_STARLIGHT_CARD_START = 0.2


def _loading_quip(ui, frame, quip, y):
    """Center a loading quip on `frame` with its top at row `y`.

    The size follows the window height, like the rest of the card; the line is
    trimmed only if a larger text setting would push it past the frame's edges.
    """
    height, width = frame.shape[:2]
    size = max(14, height//40)
    ui._center(frame, ui._trim(quip, size, int(width*0.92), "sans"), width/2, y, size,
               (218,187,124))


def _travel_card_text(ui, frame, lake_name, quip):
    """Paint the travel card's destination heading and quip onto `frame` in place."""
    height, width = frame.shape[:2]
    ui._center(frame, f"Opening {lake_name}...", width/2, int(height*0.46),
               max(18,height//30), (238,233,216), "serif")
    _loading_quip(ui, frame, quip, int(height*0.56))


def _play_starlight(platform, session, source, destination, start, end, reduced, *, card=None):
    """Present the starlight transition from progress `start` to `end`.

    `card` is the travel card as (ui, lake name, quip), drawn over the stars
    from `_STARLIGHT_CARD_START` until the destination begins to surface, so
    the Lagoon route says where it goes like every other trip. The session
    does not tick, so the world and the clock stay paused. Closing the window
    still quits immediately.
    """
    from . import starlight
    begin = platform.ticks()
    # A trip can start from play with the pointer confined; this loop never syncs the grab,
    # so free it now and let the main loop re-apply the play policy on arrival (#224).
    platform.set_pointer_grab(False)
    while True:
        frame_started = time.perf_counter()
        elapsed = (platform.ticks() - begin) / 1000.0
        t = min(end, start + elapsed / starlight.DURATION)
        keys = platform.poll(0.0)
        if keys.quit:
            session.quit = True
            return
        shown = starlight.frame(source, destination, t, reduced_motion=reduced)
        if card is not None and _STARLIGHT_CARD_START <= t < starlight.RISE_START:
            card_ui, lake_name, quip = card
            _travel_card_text(card_ui, shown, lake_name, quip)
        platform.present(shown)
        if t >= end:
            return
        focused = bool(getattr(keys, "focused", getattr(session, "focused", True)))
        session.focused = focused
        # Transitions retain the old 8 ms cadence without vsync; keep the same
        # unfocused and nonblocking-swap safety floors as the main loop.
        if not focused:
            period = 1 / 30
        elif getattr(platform, "vsync", False):
            period = 1 / 240
        else:
            period = 1 / 125
        remaining = period - (time.perf_counter() - frame_started)
        if remaining > 0:
            time.sleep(remaining)


def _sync_pointer(platform, session: Session) -> None:
    """Show the pointer outside play, and confine it to the window while playing with focus.

    Play hides the pointer (mouse look turns the view with it) and keeps it inside the window,
    so a sweep cannot carry it onto another display. Menus, the chart and the pause screen show
    it and leave it free. Whale return shows it too, but it stays in play, so it stays confined.
    Losing focus releases the grab, since `session.focused` is false then. Play without whale
    return also switches to relative motion, so a sweep never stops at the window edge.

    Args:
        platform: The Platform (or a stand-in with the same three setters).
        session: The Session whose mode, whale return and focus decide both states.

    Side effects:
        Calls the platform's cursor, grab and relative-motion setters; each is a no-op when
        unchanged.
    """
    playing = session.ui.mode == "play"
    platform.set_pointer_visible(not playing or session.ui.whale_return)
    platform.set_pointer_grab(playing and session.focused)
    # Relative motion lets a sweep carry on past the window edge (a full third-person orbit).
    # Whale return keeps the ordinary pointer, as its skip button is clicked.
    platform.set_pointer_relative(playing and session.focused and not session.ui.whale_return)


def _camera(renderer: Renderer, session: Session):
    state = session.state
    if session.ui.mode != "title":
        settings = state.v2.get("settings", {}) if isinstance(state.v2, dict) else {}
        reduced = bool(settings.get("reduced_motion", False))
        clock = session.stage if session.stage is not None else session.whale_clock  # V1-35, V1-37
        cam = staging.staged_camera(renderer, state, clock, reduced=reduced)
        if cam.boat is not None:  # a story view owns the camera (V1-35): mouse look waits for it
            return cam
        orbit = settings.get("third_person") is True
        turn_yaw, turn_pitch = mouselook.clamp(session.look_yaw, session.look_pitch, state.look,
                                               orbit=orbit)
        if not orbit:
            return cam.turned(turn_yaw, turn_pitch) if turn_yaw or turn_pitch else cam
        yaw = state.yaw + turn_yaw
        pitch = -math.atan2(THIRD_PERSON_ELEVATION, THIRD_PERSON_DISTANCE) + state.look + turn_pitch
        x = state.x - math.sin(yaw) * THIRD_PERSON_DISTANCE
        z = state.z - math.cos(yaw) * THIRD_PERSON_DISTANCE
        chase = renderer.camera_for(state, yaw=yaw, pitch=pitch, x=x, z=z)
        # Both camera position representations must move together; rays depend only on yaw/pitch.
        chase.y += THIRD_PERSON_ELEVATION
        chase.eye[1] += THIRD_PERSON_ELEVATION
        # The hull and paws stay at the ordinary boat camera while the view moves behind them.
        chase.boat = cam
        return chase
    settings = state.v2.get("settings", {}) if isinstance(state.v2, dict) else {}
    reduced_motion = bool(settings.get("reduced_motion", False))
    yaw = state.yaw if reduced_motion else state.yaw + math.sin(state.anim * 0.12) * 0.55
    pitch = -0.05 if reduced_motion else -0.05 + math.sin(state.anim * 0.07) * 0.025
    return renderer.camera_for(state, yaw=yaw, pitch=pitch)
