"""Le prompt qui sert à générer les personnages d'une activité."""

from .models import Level
from .themes import Theme


def build_prompt(theme: Theme, category: str, levels: list[Level]) -> str:
    lines = [
        f"Génère une image type {theme.prompt_style}, en pixel art, d'un personnage "
        f"qui pratique cette activité : {category.strip() or '…'}.",
        f"Je veux {len(levels)} personnages côte à côte, du level 1 au level "
        f"{len(levels)}, de plus en plus expérimentés et mieux équipés.",
        "Le fond doit être blanc, sans texte.",
    ]
    goals = [
        f"- Level {n} : {', '.join(o.text for o in level.objectives)}"
        for n, level in enumerate(levels, 1)
        if level.objectives
    ]
    if goals:
        lines += ["Ce que chaque personnage sait faire :", *goals]
    return "\n".join(lines)
