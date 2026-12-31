"""Défilement premier plan / second plan : l'élément central ressort, les autres sont grisés."""

from collections.abc import Callable

import flet as ft

from . import style


class Carousel(ft.Row):
    def __init__(
        self,
        items: list[ft.Control],
        *,
        item_width: float,
        view_width: float,
        height: float,
        index: int = 0,
        on_open: Callable[[int], None] | None = None,
        on_select: Callable[[int], None] | None = None,
    ) -> None:
        super().__init__(
            spacing=0,
            height=height,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self.index = max(0, min(index, len(items) - 1))
        self._on_open = on_open
        self._on_select = on_select
        self._slots = [
            ft.Container(
                content=item,
                alignment=ft.Alignment.CENTER,
                animate_scale=style.MOVE,
                animate_opacity=style.MOVE,
                on_click=lambda _, i=i: self._tap(i),
            )
            for i, item in enumerate(items)
        ]
        # Un doigt fait glisser les cartes ; à la souris, on clique ou on utilise les flèches.
        arrows = view_width >= 700
        pages_width = view_width - (112 if arrows else 0)
        self._pages = ft.PageView(
            controls=self._slots,
            selected_index=self.index,
            viewport_fraction=min(1.0, item_width / pages_width),
            width=pages_width,
            height=height,
            on_change=self._changed,
        )
        self._prev = self._arrow(ft.Icons.CHEVRON_LEFT, "Précédent", -1)
        self._next = self._arrow(ft.Icons.CHEVRON_RIGHT, "Suivant", 1)
        self.controls = (
            [self._prev, self._pages, self._next] if arrows else [self._pages]
        )
        self._refresh()

    def _arrow(self, icon: ft.IconData, label: str, step: int) -> ft.IconButton:
        async def click(_: ft.ControlEvent) -> None:
            await self.go(self.index + step)

        return ft.IconButton(
            icon=icon, tooltip=label, icon_size=40, width=56, icon_color=style.TEXT,
            on_click=click,
        )

    def _refresh(self) -> None:
        for i, slot in enumerate(self._slots):
            distance = min(2, abs(i - self.index))
            slot.scale = (1.0, 0.84, 0.72)[distance]
            slot.opacity = (1.0, 0.5, 0.3)[distance]
        self._prev.disabled = self.index == 0
        self._next.disabled = self.index == len(self._slots) - 1

    async def go(self, index: int) -> None:
        if 0 <= index < len(self._slots) and index != self.index:
            await self._pages.go_to_page(index, 260, ft.AnimationCurve.EASE_OUT)

    async def _tap(self, index: int) -> None:
        if index != self.index:
            await self.go(index)
        elif self._on_open:
            self._on_open(index)

    def _changed(self, _: ft.ControlEvent) -> None:
        self.index = self._pages.selected_index
        self._refresh()
        if self._on_select:
            self._on_select(self.index)
        self.update()
