"""La carte d'une activité : cadre du rang + personnage du level."""

import flet as ft

from ..models import Activity
from ..themes import get_theme
from . import style

RATIO = 1.81  # hauteur / largeur des cadres


# Voile gris posé sur la carte tant qu'aucun rang n'est obtenu.
LOCKED = {
    "color": ft.Colors.with_opacity(0.65, "#6E6A72"),
    "color_blend_mode": ft.BlendMode.SRC_A_TOP,
}


def character(
    activity: Activity,
    level: int,
    size: float,
    height: float | None = None,
    locked: bool = False,
) -> ft.Control:
    """Le personnage du level, ou un blason à l'initiale si l'activité n'a pas de skin."""
    theme = get_theme(activity.theme)
    if theme.has_skin(activity.skin):
        return ft.Image(
            src=theme.skin_src(activity.skin, level),
            fit=ft.BoxFit.CONTAIN,
            width=size,
            height=height or size,
            gapless_playback=True,
            **(LOCKED if locked else {}),
        )
    rank = theme.ranks[level - 1]
    side = size * 0.72
    return ft.Container(
        width=size,
        height=height or size,
        alignment=ft.Alignment.CENTER,
        content=ft.Container(
            width=side,
            height=side * 1.1,
            bgcolor=rank.color,
            border=ft.Border.all(max(2, side * 0.04), style.INK),
            border_radius=ft.BorderRadius.only(
                top_left=side * 0.08,
                top_right=side * 0.08,
                bottom_left=side * 0.5,
                bottom_right=side * 0.5,
            ),
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                activity.name.strip()[:1].upper() or "?",
                font_family=style.GOTHIC,
                size=side * 0.6,
                color=rank.ink,
            ),
        ),
    )


def activity_card(activity: Activity, width: float) -> ft.Control:
    """La carte au rang obtenu ; sans rang, la carte du level 1 reste grisée."""
    locked = activity.rank == 0
    level = activity.rank or 1
    height = width * RATIO
    theme = get_theme(activity.theme)
    # La couronne du dernier cadre descend dans la fenêtre : on baisse le contenu.
    top = 0.285 if level == 5 else 0.19
    return ft.Stack(
        width=width,
        height=height,
        controls=[
            ft.Container(
                left=width * 0.12,
                top=height * 0.08,
                width=width * 0.76,
                height=height * 0.7,
                bgcolor=style.PARCHMENT,
            ),
            ft.Container(
                left=width * 0.2,
                top=height * (top + 0.09),
                width=width * 0.6,
                height=height * (0.6 - top),
                alignment=ft.Alignment.CENTER,
                content=character(
                    activity, level, width * 0.6, height * (0.6 - top), locked
                ),
            ),
            ft.Image(
                src=theme.frame_src(level),
                width=width,
                height=height,
                fit=ft.BoxFit.FILL,
                gapless_playback=True,
                **(LOCKED if locked else {}),
            ),
            ft.Container(
                left=width * 0.23,
                top=height * top,
                width=width * 0.54,
                height=height * 0.11,
                alignment=ft.Alignment.CENTER,
                content=ft.Text(
                    activity.name,
                    font_family=style.TITLE,
                    weight=ft.FontWeight.BOLD,
                    size=width * (0.066 if level == 5 else 0.075),
                    color=style.INK,
                    text_align=ft.TextAlign.CENTER,
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),
            ),
        ],
    )


def new_card(width: float) -> ft.Control:
    return ft.Container(
        width=width,
        height=width * RATIO,
        border=ft.Border.all(2, style.LINE),
        border_radius=width * 0.09,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.ADD_CIRCLE_OUTLINE, size=width * 0.24, color=style.TEXT),
                ft.Text("Nouvelle activité", font_family=style.TITLE, color=style.TEXT),
            ],
        ),
    )
