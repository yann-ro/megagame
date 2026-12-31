"""Créer ou modifier une activité."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from ..models import MAX_LEVELS, MIN_LEVELS, Activity, Level
from ..prompts import build_prompt
from ..themes import THEMES, get_theme
from . import style

if TYPE_CHECKING:
    from .app import App


def outline(color: str, width: float = 1) -> ft.OutlineInputBorder:
    return ft.OutlineInputBorder(side=ft.BorderSide(width=width, color=color))


def form_view(app: App, activity: Activity | None) -> ft.View:
    back = f"/activity/{activity.id}" if activity else "/"
    old_levels = activity.levels if activity else []
    skin = activity.skin if activity else None
    skin_chosen = activity is not None

    def text_field(label: str, value: str = "", **kwargs) -> ft.TextField:
        return ft.TextField(
            label=label, value=value, color=style.TEXT,
            border={
                ft.ControlState.FOCUSED: outline(style.GOLD, 2),
                ft.ControlState.DEFAULT: outline(style.LINE),
            },
            label_style=ft.TextStyle(color=style.MUTED),
            hint_style=ft.TextStyle(color=style.LINE), **kwargs,
        )

    def heading(text: str) -> ft.Text:
        return ft.Text(text, size=18, font_family=style.TITLE, color=style.TEXT)

    name = text_field("Nom de l'activité", activity.name if activity else "",
                      hint_text="Kite Surf", on_change=lambda: refresh())
    category = text_field("Catégorie pour générer l'image",
                          activity.category if activity else "",
                          hint_text="kitesurf", on_change=lambda: refresh())
    theme = ft.Dropdown(
        label="Thème", value=activity.theme if activity else "medieval", color=style.TEXT,
        border=outline(style.LINE), label_style=ft.TextStyle(color=style.MUTED), width=300,
        options=[
            ft.DropdownOption(
                key=t.id, text=t.label if t.available else f"{t.label} (bientôt)",
                disabled=not t.available,
            )
            for t in THEMES.values()
        ],
    )
    count = ft.SegmentedButton(
        segments=[
            ft.Segment(value=str(n), label=ft.Text(f"{n} levels"))
            for n in range(MIN_LEVELS, MAX_LEVELS + 1)
        ],
        selected={str(len(old_levels) or MAX_LEVELS)},
        show_selected_icon=False,
        on_change=lambda: refresh(),
    )
    level_fields = [
        text_field(
            f"Objectifs du level {n + 1}",
            old_levels[n].to_text() if n < len(old_levels) else "",
            multiline=True, min_lines=3, on_change=lambda: refresh(),
        )
        for n in range(MAX_LEVELS)
    ]
    skins = ft.Row(wrap=True, spacing=10, run_spacing=10)
    prompt = ft.Text(color=style.MUTED, size=14, selectable=True)

    def level_count() -> int:
        return int(next(iter(count.selected)))

    def read_levels() -> list[Level]:
        return [
            Level.from_text(f.value, old_levels[i] if i < len(old_levels) else None)
            for i, f in enumerate(level_fields[: level_count()])
        ]

    def draw() -> None:
        nonlocal skin
        current = get_theme(theme.value)
        if not skin_chosen:
            skin = current.guess_skin(f"{name.value} {category.value}")
        for i, field in enumerate(level_fields):
            field.visible = i < level_count()

        def option(skin_id: str | None, label: str) -> ft.Control:
            selected = skin == skin_id
            image = (
                ft.Image(src=current.skin_src(skin_id, 4), width=64, height=64,
                         fit=ft.BoxFit.CONTAIN)
                if skin_id
                else ft.Icon(ft.Icons.SHIELD, size=56, color=style.INK)
            )
            return ft.Container(
                width=104, padding=8, border_radius=12, bgcolor=style.PARCHMENT,
                border=ft.Border.all(4, style.GOLD if selected else style.PARCHMENT),
                opacity=1 if selected else 0.6,
                on_click=lambda: choose(skin_id),
                content=ft.Column(
                    spacing=4, tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[image, ft.Text(label, size=13, color=style.INK)],
                ),
            )

        skins.controls = [option(None, "Blason")] + [
            option(s.id, s.label) for s in current.skins
        ]
        prompt.value = build_prompt(current, category.value or name.value, read_levels())

    def refresh() -> None:
        name.error = None
        draw()
        app.page.update()

    def choose(skin_id: str | None) -> None:
        nonlocal skin, skin_chosen
        skin, skin_chosen = skin_id, True
        refresh()

    async def copy() -> None:
        await app.clipboard.set(prompt.value)
        app.page.show_dialog(ft.SnackBar(ft.Text("Prompt copié")))

    async def save() -> None:
        if not name.value.strip():
            name.error = "Donne un nom à l'activité"
            app.page.update()
            await column.scroll_to(offset=0, duration=200)
            return
        saved = Activity(
            name=name.value.strip(), category=category.value.strip(),
            theme=theme.value, skin=skin, levels=read_levels(),
        )
        if activity:
            saved.id = activity.id
        await app.store.upsert(saved)
        if not activity:
            app.dashboard_index = len(app.store.activities) - 1
        app.go(f"/activity/{saved.id}")

    def ask_delete() -> None:
        async def delete() -> None:
            app.page.pop_dialog()
            await app.store.delete(activity.id)
            app.go("/")

        app.page.show_dialog(
            ft.AlertDialog(
                title=ft.Text(f"Supprimer {activity.name} ?"),
                content=ft.Text("Ses levels et ta progression seront perdus."),
                actions=[
                    ft.TextButton("Annuler", on_click=lambda: app.page.pop_dialog()),
                    ft.FilledButton("Supprimer", on_click=delete),
                ],
            )
        )

    draw()
    controls: list[ft.Control] = [
        ft.Container(height=1),  # laisse la place au libellé flottant du premier champ
        name,
        category,
        theme,
        heading("Personnage"),
        skins,
        heading("Levels"),
        count,
        ft.Text("Un objectif par ligne. Commence la ligne par « - » pour un sous-objectif.",
                color=style.MUTED),
        *level_fields,
        heading("Prompt pour générer les personnages"),
        ft.Container(prompt, bgcolor=style.SURFACE, border_radius=12, padding=14),
        ft.OutlinedButton("Copier le prompt", icon=ft.Icons.COPY, on_click=copy),
        ft.FilledButton("Enregistrer", icon=ft.Icons.CHECK, on_click=save, height=48),
    ]
    if activity:
        controls.append(
            ft.TextButton("Supprimer l'activité", icon=ft.Icons.DELETE_OUTLINE,
                          style=ft.ButtonStyle(color="#FF9A8F"), on_click=ask_delete)
        )
    column = ft.Column(
        controls=controls, expand=True, spacing=16, scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )
    app.carousel = None
    return ft.View(
        route=app.page.route,
        bgcolor=style.BG,
        padding=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        appbar=ft.AppBar(
            leading=ft.IconButton(ft.Icons.CLOSE, tooltip="Annuler",
                                  on_click=lambda: app.go(back)),
            title=ft.Text("Modifier" if activity else "Nouvelle activité",
                          font_family=style.TITLE),
            bgcolor=style.SURFACE, color=style.TEXT, center_title=True,
        ),
        controls=[
            ft.SafeArea(
                expand=True,
                avoid_intrusions_top=False,
                content=ft.Container(column, width=640, padding=16),
            )
        ],
    )
