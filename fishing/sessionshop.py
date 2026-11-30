"""The landing shop and the camp kitchen on the Session: rows, purchases and cooking.

One of the mixins that make up ``game.Session``. Row contents come from ``ui.shop_rows``
and ``kitchen.rows``; purchases and cooking change ``state`` through ``sim.py`` and
``kitchen.py``. The shop's travel rows call ``change_lake``.
"""

from __future__ import annotations

from . import calendar, comfort, kitchen
from .data import BAIT_BY_ID
from .ui import SHOP_TABS, shop_rows


class ShopMixin:
    """Session mixin: shop and kitchen input, purchases and cooking."""

    def _open_kitchen(self):
        self.ui.kitchen_from = self.ui.mode
        self.ui.mode = "kitchen"
        self.ui.shop_i = 0
        self.ui.note = ""

    def _kitchen_menu_keys(self, keys, rows, dt):
        if keys.tap("up", dt):
            self.ui.shop_i = (self.ui.shop_i - 1) % len(rows)
            self.ui.note = ""
        if keys.tap("down", dt):
            self.ui.shop_i = (self.ui.shop_i + 1) % len(rows)
            self.ui.note = ""
        if rows and self._menu_selected(keys):
            row = rows[self.ui.shop_i % len(rows)]
            self.sound = self._buy(row) if row.kind.startswith("bot_") else self._kitchen_action(row)

    def _kitchen_action(self, row):
        if not row.enabled:
            return self._fail(row.blurb)
        if row.kind in {"dish", "recipe", "cookout"}:
            self.ui.cook_from = self.ui.mode
            self.ui.cook_kind, self.ui.cook_arg = row.kind, row.arg
            self.ui.cook_label = (kitchen.DISHES[row.arg].name if row.kind == "dish"
                                  else "Sunday landing cookout" if row.kind == "cookout" else BAIT_BY_ID[row.arg].name)
            self.ui.cook_fish = self.ui.comfort_i = 0
            self.ui.note = ""
            self.ui.mode = "cook_confirm"
            return "click"
        error = None
        if row.kind == "ingredient":
            error = kitchen.buy_ingredient(self.state, self.world, row.arg)
        elif row.kind == "dish_card":
            error = kitchen.buy_card(self.state, self.world, row.arg)
        elif row.kind == "snack":
            error = kitchen.snack(self.state)
        elif row.kind == "weather":
            error = comfort.weather_invitation(self.state)
        elif row.kind == "cookout_chat":
            calendar.chat(self.state, self.world, row.arg, self._npc_content)
        elif row.kind == "teach":
            kitchen.teach(self.state, row.arg)
        if error:
            return self._fail(error)
        self.ui.note = ""
        self.save()
        return "click"

    def _kitchen_keys(self, keys, dt):
        if not self.focused:
            return
        if self.ui.mode == "cooking":
            self.ui.cook_timer = max(0., self.ui.cook_timer - dt)
            if keys.pressed or getattr(keys, "mouse_click", None) or not self.ui.cook_timer:
                self.ui.mode = self.ui.cook_from
            return
        if "esc" in keys.pressed:
            self.ui.mode = (self.ui.kitchen_from if self.ui.mode == "kitchen"
                            else self.ui.cook_from)
            self.ui.note = ""
            self.save()
            return
        if self.ui.mode == "kitchen":
            self._kitchen_menu_keys(keys, kitchen.rows(self.state, self.world), dt)
            return
        if keys.tap("up", dt):
            self.ui.cook_fish -= 1
        if keys.tap("down", dt):
            self.ui.cook_fish += 1
        if keys.tap("left", dt) or keys.tap("right", dt):
            self.ui.comfort_i = 1 - self.ui.comfort_i
        select = self._menu_selected(keys)
        if not select:
            return
        if self.ui.comfort_i:
            self.ui.mode = self.ui.cook_from
            return
        if self.ui.cook_kind == "cookout":
            fish = kitchen.eligible_fish(self.state, "any", food_only=False)
            chosen = fish[self.ui.cook_fish % len(fish)] if fish else None
            gift = kitchen.PANTRY[calendar.cookout_gift(self.state)].name
            error = calendar.share_fish(self.state, self.world, chosen)
            text = "Your fish joins the table. " + gift + " joins your pantry. Stay for the company."
        elif self.ui.cook_kind == "dish":
            dish = kitchen.DISHES[self.ui.cook_arg]
            fish = kitchen.eligible_fish(self.state, dish.food)
            chosen = fish[self.ui.cook_fish % len(fish)] if fish else None
            error = kitchen.cook_dish(self.state, self.world, dish.id, chosen)
            text = dish.blurb
        else:
            error = kitchen.cook_bait(self.state, self.world, self.ui.cook_arg)
            text = "A cooked dozen, ready for your lines."
        if error:
            self._fail(error)
            return
        self.ui.note = ""
        self.ui.cook_text, self.ui.cook_timer = text, 2.0
        self.ui.mode = "cooking"
        self.save()

    def _shop_keys(self, keys, dt):
        if "esc" in keys.pressed:
            self.ui.mode = "play"
            self.save()
            return
        if keys.tap("left", dt):
            self.ui.shop_tab = (self.ui.shop_tab - 1) % len(SHOP_TABS)
            self.ui.shop_i = 0
            self.ui.note = ""
        if keys.tap("right", dt):
            self.ui.shop_tab = (self.ui.shop_tab + 1) % len(SHOP_TABS)
            self.ui.shop_i = 0
            self.ui.note = ""
        rows = shop_rows(self.state, self.ui.shop_tab)
        if self.ui.shop_tab in (6, 7):
            self._kitchen_menu_keys(keys, rows, dt)
            return
        if rows and keys.tap("up", dt):
            self.ui.shop_i = (self.ui.shop_i - 1) % len(rows)
            self.ui.note = ""
        if rows and keys.tap("down", dt):
            self.ui.shop_i = (self.ui.shop_i + 1) % len(rows)
            self.ui.note = ""
        if rows and self._menu_selected(keys):
            self.sound = self._buy(rows[self.ui.shop_i % len(rows)])

    def _buy(self, row):
        state = self.state
        err = None
        if row.kind in {"bot_shell", "bot_tool", "bot_knot"}:
            from . import botidentity
            if not row.enabled:
                return self._fail(row.blurb)
            if row.kind == "bot_shell":
                err = botidentity.swap_shell(state, self.world, row.arg)
            elif row.kind == "bot_tool":
                err = botidentity.buy_tool(state, self.world, row.arg)
            elif not botidentity.at_landing(state, self.world):
                err = "Tie the collar at a landing while stopped."
            else:
                err = botidentity.choose_knot(state, row.arg)
            if err:
                return self._fail(err)
            self.ui.note = ""
            self.save()
            return "bot" if row.kind == "bot_shell" else "click"
        if row.kind in {"ingredient", "dish_card", "dish", "recipe", "snack", "weather", "teach", "cookout", "cookout_chat"}:
            return self._kitchen_action(row)
        if not row.enabled and row.kind != "paint":
            self.ui.note = row.blurb or "Not for sale."
            return "error"
        if row.kind == "sell_all":
            msg = state.sell_all()
            self.ui.note = "" if state.well or msg.startswith("Sold") else msg
            if msg.startswith("Sold"):
                self.ui.note = ""
                return "sell"
            self.ui.note = msg
            return "error"
        if row.kind == "sell_one":
            err = state.sell_index(int(row.arg))
            return "sell" if err is None else self._fail(err)
        if row.kind == "bait":
            err = state.buy_bait(row.arg)
        elif row.kind == "motor":
            err = state.buy_motor()
        elif row.kind == "well":
            err = state.buy_well()
        elif row.kind == "box":
            err = state.buy_box()
        elif row.kind == "finder":
            err = state.buy_finder()
        elif row.kind == "light":
            err = state.buy_light()
        elif row.kind == "line":
            err = state.buy_line(row.arg)
        elif row.kind == "boat":
            err = state.buy_boat(row.arg,self.world)
        elif row.kind == "fuel":
            err = state.refuel()
        elif row.kind == "trolling_motor":
            err = state.buy_rowboat_trolling_motor()
        elif row.kind == "battery":
            err = state.charge_rowboat_battery()
        elif row.kind == "lake":
            err = self.change_lake(row.arg)
        elif row.kind == "paint":
            slot, pid = row.arg.split(":", 1)
            err = state.buy_paint(slot, pid)
        if err:
            return self._fail(err)
        self.ui.note = ""
        return "click"
