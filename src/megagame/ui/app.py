"""Assemble les écrans : routes, retour, redimensionnement, clavier."""

from __future__ import annotations

import flet as ft

from ..storage import ActivityStore
from . import style
from .carousel import Carousel
from .dashboard import dashboard_view
from .detail import detail_view
from .form import form_view


class App:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.store = ActivityStore(ft.SharedPreferences())
        self.clipboard = ft.Clipboard()
        self.carousel: Carousel | None = None
        self.dashboard_index = 0
        self._drawn_size: tuple[float, float] | None = None

    @property
    def size(self) -> tuple[float, float]:
        return self.page.width or 390, self.page.height or 844

    async def start(self) -> None:
        page = self.page
        page.title = "Megagame"
        page.fonts = style.FONTS
        page.theme_mode = ft.ThemeMode.DARK
        page.theme = page.dark_theme = ft.Theme(color_scheme_seed=style.GOLD)
        page.on_route_change = self._route_changed
        page.on_view_pop = self._pop
        page.on_resize = self._resize
        page.on_keyboard_event = self._key
        await self.store.load()
        self.dashboard_index = len(self.store.activities) // 2
        self.render()

    def go(self, route: str) -> None:
        self.page.navigate(route)

    def _route_changed(self) -> None:
        self.page.pop_dialog()  # une fenêtre ouverte ne doit pas suivre sur l'écran suivant
        self.render()

    def render(self) -> None:
        """Reconstruit la pile d'écrans correspondant à la route."""
        self._drawn_size = self.size
        views = [dashboard_view(self)]
        parts = [p for p in self.page.route.split("?")[0].split("/") if p]
        if parts == ["new"]:
            views.append(form_view(self, None))
        elif parts and parts[0] == "activity" and len(parts) > 1:
            activity = self.store.get(parts[1])
            if activity:
                views.append(detail_view(self, activity))
                if parts[2:] == ["edit"]:
                    views.append(form_view(self, activity))
        self.page.views[:] = views
        self.page.update()

    def _pop(self, event: ft.ViewPopEvent) -> None:
        views = self.page.views
        self.go(views[-2].route if len(views) > 1 else "/")

    def _resize(self) -> None:
        # Le formulaire s'adapte seul ; le redessiner effacerait la saisie en cours.
        editing = self.page.route.endswith(("/new", "/edit"))
        if not editing and self.size != self._drawn_size:
            self.render()

    async def _key(self, event: ft.KeyboardEvent) -> None:
        step = {"Arrow Left": -1, "Arrow Right": 1}.get(event.key)
        if step and self.carousel:
            await self.carousel.go(self.carousel.index + step)


async def main(page: ft.Page) -> None:
    await App(page).start()
