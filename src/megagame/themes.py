"""Les thèmes : un cadre par rang, et des personnages (skins) qui évoluent.

Ajouter un thème = déposer ses images dans `assets/themes/<id>/` puis le déclarer ici :
    frames/1.png … 5.png            un cadre par level, centre transparent
    skins/<skin>/1.png … 5.png      un personnage par level, fond transparent
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Rank:
    title: str
    color: str  # fond du panneau d'objectifs
    ink: str  # texte posé sur ce fond


@dataclass(frozen=True)
class Skin:
    id: str
    label: str
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class Theme:
    id: str
    label: str
    prompt_style: str
    ranks: tuple[Rank, ...] = ()
    skins: tuple[Skin, ...] = ()

    @property
    def available(self) -> bool:
        return bool(self.ranks)

    def frame_src(self, level: int) -> str:
        return f"themes/{self.id}/frames/{level}.png"

    def skin_src(self, skin: str, level: int) -> str:
        return f"themes/{self.id}/skins/{skin}/{level}.png"

    def has_skin(self, skin: str | None) -> bool:
        return any(s.id == skin for s in self.skins)

    def guess_skin(self, text: str) -> str | None:
        """Trouve le skin existant qui correspond au nom d'une activité."""
        words = _normalize(text).split()
        for skin in self.skins:
            if any(k in words for k in skin.keywords):
                return skin.id
        return None


def _normalize(text: str) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return "".join(c if c.isalnum() else " " for c in ascii_text.lower())


MEDIEVAL = Theme(
    id="medieval",
    label="Moyen Âge",
    prompt_style="moyen âge",
    ranks=(
        Rank("Apprenti", "#7FA999", "#16211D"),
        Rank("Voyageur", "#C98F68", "#24140A"),
        Rank("Guideur", "#B4B8C0", "#1B1D22"),
        Rank("Chevalier", "#F1C232", "#231A02"),
        Rank("Maître", "#A3171C", "#FFF1D6"),
    ),
    skins=(
        Skin("kitesurf", "Kitesurf", ("kite", "kitesurf", "surf", "wing", "wingfoil")),
        Skin("paragliding", "Parapente", ("parapente", "paraglide", "paragliding", "vol")),
        Skin("ski_touring", "Ski", ("ski", "rando", "randonnee", "montagne")),
        Skin(
            "coding",
            "Informatique",
            ("rust", "python", "code", "coder", "programmation", "informatique", "dev"),
        ),
    ),
)

# Prévus dans les slides ; il leur manque encore leurs cadres et leurs personnages.
THEMES: dict[str, Theme] = {
    t.id: t
    for t in (
        MEDIEVAL,
        Theme("futuristic", "Futuriste", "futuriste"),
        Theme("greek_gods", "Dieux grecs", "dieux de la Grèce antique"),
    )
}


def get_theme(theme_id: str) -> Theme:
    theme = THEMES.get(theme_id, MEDIEVAL)
    return theme if theme.available else MEDIEVAL
