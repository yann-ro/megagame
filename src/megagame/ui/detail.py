"""Une activité : un panneau d'objectifs par level, à cocher."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from ..models import Activity
from ..themes import Rank, get_theme
from . import style
from .card import activity_card, character
from .carousel import Carousel

if TYPE_CHECKING:
    from .app import App


UNRANKED = Rank("Sans rang", style.SURFACE, style.TEXT)


def detail_view(app: App, activity: Activity) -> ft.View:
    width, height = app.size
    theme = get_theme(activity.theme)
    panel_width = min(width * 0.8, 400)
    panel_height = max(260, height - 130)
    panels = [ft.Container() for _ in activity.levels]
    header = ft.Container(padding=ft.Padding.symmetric(horizontal=8, vertical=4))

    def draw_header() -> None:
        rank = theme.ranks[activity.rank - 1] if activity.rank else UNRANKED
        header.bgcolor = rank.color
        header.content = ft.SafeArea(
            avoid_intrusions_bottom=False,
            content=ft.Row(
                controls=[
                    ft.IconButton(ft.Icons.ARROW_BACK, icon_color=rank.ink,
                                  tooltip="Retour", on_click=lambda: app.go("/")),
                    ft.Text(activity.name, expand=True, size=22, font_family=style.TITLE,
                            weight=ft.FontWeight.BOLD, color=rank.ink, max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                            text_align=ft.TextAlign.CENTER),
                    ft.IconButton(ft.Icons.EDIT, icon_color=rank.ink, tooltip="Modifier",
                                  on_click=lambda: app.go(f"/activity/{activity.id}/edit")),
                ]
            ),
        )

    def draw_panel(index: int) -> None:
        level = activity.levels[index]
        rank = theme.ranks[index]

        def row(text: str, done: bool, child: int | None, position: int) -> ft.Control:
            async def toggle() -> None:
                await on_toggle(index, position, child)

            return ft.Container(
                padding=ft.Padding.only(left=0 if child is None else 28, top=7, bottom=7),
                on_click=toggle,
                content=ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    spacing=10,
                    controls=[
                        ft.Icon(
                            ft.Icons.CHECK_BOX if done else ft.Icons.CHECK_BOX_OUTLINE_BLANK,
                            color=rank.ink,
                            size=24 if child is None else 20,
                        ),
                        ft.Text(text, expand=True, color=rank.ink, font_family=style.BODY,
                                size=19 if child is None else 17),
                    ],
                ),
            )

        rows: list[ft.Control] = []
        for i, objective in enumerate(level.objectives):
            rows.append(row(objective.text, objective.done, None, i))
            rows += [row(c.text, c.done, j, i) for j, c in enumerate(objective.children)]
        if not rows:
            rows.append(ft.Text("Aucun objectif. Ajoute-en avec le crayon.",
                                font_family=style.BODY, size=18, color=rank.ink))

        panel = panels[index]
        panel.width = panel_width
        panel.height = panel_height
        panel.bgcolor = rank.color
        panel.border_radius = 28
        panel.padding = ft.Padding.symmetric(horizontal=20, vertical=16)
        panel.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(
                            width=84, height=84, border_radius=14, padding=6,
                            bgcolor=style.PARCHMENT,
                            content=character(activity, index + 1, 72),
                        ),
                        ft.Column(
                            expand=True, spacing=0,
                            controls=[
                                ft.Text(f"Level {index + 1}", size=32,
                                        font_family=style.GOTHIC, color=rank.ink),
                                ft.Text(f"{rank.title}, {level.done_count} / {level.total}",
                                        size=16, font_family=style.BODY, color=rank.ink),
                            ],
                        ),
                    ]
                ),
                ft.Divider(color=rank.ink, height=12),
                ft.Column(controls=rows, spacing=0, expand=True,
                          scroll=ft.ScrollMode.AUTO),
            ],
        )

    async def on_toggle(index: int, position: int, child: int | None) -> None:
        if carousel.index != index:  # toucher un panneau du second plan l'amène devant
            await carousel.go(index)
            return
        before = activity.rank
        activity.levels[index].toggle(position, child)
        draw_panel(index)
        draw_header()
        app.page.update()
        await app.store.save()
        if activity.rank > before:
            announce("Activité maîtrisée !" if activity.mastered else "Level up !")
        elif activity.rank < before:
            announce("Level down…")

    def announce(title: str) -> None:
        message = (
            f"Tu es maintenant {theme.ranks[activity.rank - 1].title}"
            if activity.rank
            else "Termine le level 1 pour retrouver un rang"
        )

        async def resume() -> None:
            app.page.pop_dialog()
            await carousel.go(activity.current_level - 1)

        app.page.show_dialog(
            ft.AlertDialog(
                bgcolor=style.BG,
                title=ft.Text(
                    title,
                    font_family=style.TITLE, color=style.GOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                content=ft.Column(
                    tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        activity_card(activity, max(110, min(210, (height - 330) / 1.81))),
                        ft.Text(message, size=18,
                                font_family=style.BODY, color=style.TEXT),
                    ],
                ),
                actions=[ft.FilledButton("Continuer", on_click=resume)],
                actions_alignment=ft.MainAxisAlignment.CENTER,
            )
        )

    draw_header()
    for i in range(len(panels)):
        draw_panel(i)
    carousel = Carousel(
        panels,
        item_width=panel_width * 0.98,
        view_width=width,
        height=panel_height,
        index=activity.current_level - 1,
    )
    app.carousel = carousel
    return ft.View(
        route=f"/activity/{activity.id}",
        bgcolor=style.BG,
        padding=0,
        spacing=0,
        controls=[
            header,
            ft.Container(expand=True, alignment=ft.Alignment.CENTER, content=carousel),
        ],
    )
