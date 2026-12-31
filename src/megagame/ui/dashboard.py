"""Le dashboard : une carte par activité, plus la carte « nouvelle activité »."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from . import style
from .card import RATIO, activity_card, new_card
from .carousel import Carousel

if TYPE_CHECKING:
    from .app import App


def dashboard_view(app: App) -> ft.View:
    activities = app.store.activities
    width, height = app.size
    # La carte tient en hauteur entre le titre et le résumé, et laisse voir ses voisines.
    card_width = max(110, min(width * 0.62, (height - 250) / RATIO, 320))

    title = ft.Text(size=22, font_family=style.TITLE, color=style.TEXT, max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS, text_align=ft.TextAlign.CENTER)
    detail = ft.Text(size=16, font_family=style.BODY, color=style.MUTED)
    bar = ft.ProgressBar(width=220, bar_height=6, border_radius=3, color=style.GOLD,
                         bgcolor=style.SURFACE)

    def summarize(index: int) -> None:
        app.dashboard_index = index
        if index >= len(activities):
            title.value = "Nouvelle activité"
            detail.value = "Choisis une discipline et ses levels"
            bar.opacity = 0
            return
        activity = activities[index]
        level = activity.levels[activity.current_level - 1]
        title.value = activity.name
        detail.value = (
            "Tous les levels sont terminés"
            if activity.mastered
            else f"Vers le level {activity.current_level} : "
            f"{level.done_count} / {level.total} objectifs"
        )
        bar.value = level.done_count / level.total if level.total else 0
        bar.opacity = 1

    def open_item(index: int) -> None:
        if index < len(activities):
            app.go(f"/activity/{activities[index].id}")
        else:
            app.go("/new")

    def select(index: int) -> None:
        summarize(index)
        summary.update()

    carousel = Carousel(
        [activity_card(a, card_width) for a in activities] + [new_card(card_width)],
        item_width=card_width * 1.02,
        view_width=width,
        height=card_width * RATIO + 8,
        index=app.dashboard_index,
        on_open=open_item,
        on_select=select,
    )
    summarize(carousel.index)
    summary = ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=8,
        controls=[title, detail, bar],
    )
    app.carousel = carousel
    return ft.View(
        route="/",
        bgcolor=style.BG,
        padding=0,
        controls=[
            ft.SafeArea(
                expand=True,
                content=ft.Column(
                    expand=True,
                    alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text("Dashboard", size=30, font_family=style.TITLE,
                                weight=ft.FontWeight.BOLD, color=style.TEXT),
                        carousel,
                        summary,
                    ],
                ),
            )
        ],
    )
