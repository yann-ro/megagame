"""Le domaine : activités, levels et objectifs. Aucune dépendance à l'interface."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

MIN_LEVELS = 3
MAX_LEVELS = 5


@dataclass
class Objective:
    text: str
    done: bool = False
    children: list[Objective] = field(default_factory=list)

    def set_done(self, done: bool) -> None:
        self.done = done
        for child in self.children:
            child.set_done(done)

    def to_dict(self) -> dict:
        data: dict = {"text": self.text, "done": self.done}
        if self.children:
            data["children"] = [c.to_dict() for c in self.children]
        return data

    @classmethod
    def from_dict(cls, data: dict) -> Objective:
        return cls(
            text=data["text"],
            done=bool(data.get("done", False)),
            children=[cls.from_dict(c) for c in data.get("children", [])],
        )


@dataclass
class Level:
    objectives: list[Objective] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.objectives)

    @property
    def done_count(self) -> int:
        return sum(o.done for o in self.objectives)

    @property
    def complete(self) -> bool:
        return bool(self.objectives) and self.done_count == self.total

    def toggle(self, index: int, child: int | None = None) -> None:
        """Coche ou décoche un objectif, ou l'un de ses sous-objectifs.

        Un objectif parent suit ses sous-objectifs : il est fait quand ils le sont tous.
        """
        objective = self.objectives[index]
        if child is None:
            objective.set_done(not objective.done)
            return
        sub = objective.children[child]
        sub.done = not sub.done
        objective.done = all(c.done for c in objective.children)

    def to_text(self) -> str:
        """Format du formulaire : une ligne par objectif, « - » pour un sous-objectif."""
        lines = []
        for objective in self.objectives:
            lines.append(objective.text)
            lines.extend(f"- {c.text}" for c in objective.children)
        return "\n".join(lines)

    @classmethod
    def from_text(cls, text: str, previous: Level | None = None) -> Level:
        """Lit le format du formulaire en gardant l'état des lignes inchangées."""
        old = {o.text: o for o in previous.objectives} if previous else {}
        objectives: list[Objective] = []
        for raw in text.splitlines():
            line = raw.strip()
            is_child = line.startswith("-") and bool(objectives)
            line = line.lstrip("-").strip()
            if not line:
                continue
            if is_child:
                parent = objectives[-1]
                before = old.get(parent.text)
                done = before is not None and any(
                    c.text == line and c.done for c in before.children
                )
                parent.children.append(Objective(line, done))
            else:
                objectives.append(Objective(line, line in old and old[line].done))
        for objective in objectives:
            if objective.children:
                objective.done = all(c.done for c in objective.children)
        return cls(objectives)


@dataclass
class Activity:
    name: str
    category: str
    levels: list[Level]
    theme: str = "medieval"
    skin: str | None = None
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:10])

    def __post_init__(self) -> None:
        if not MIN_LEVELS <= len(self.levels) <= MAX_LEVELS:
            raise ValueError(f"Une activité a entre {MIN_LEVELS} et {MAX_LEVELS} levels")

    @property
    def current_level(self) -> int:
        """Le level en cours (à partir de 1) : le premier qui n'est pas terminé."""
        for number, level in enumerate(self.levels, 1):
            if not level.complete:
                return number
        return len(self.levels)

    @property
    def rank(self) -> int:
        """Le rang obtenu : le dernier level terminé, sans trou avant lui (0 au départ)."""
        return len(self.levels) if self.mastered else self.current_level - 1

    @property
    def mastered(self) -> bool:
        return all(level.complete for level in self.levels)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "theme": self.theme,
            "skin": self.skin,
            "levels": [[o.to_dict() for o in lv.objectives] for lv in self.levels],
        }

    @classmethod
    def from_dict(cls, data: dict) -> Activity:
        return cls(
            id=data["id"],
            name=data["name"],
            category=data.get("category", ""),
            theme=data.get("theme", "medieval"),
            skin=data.get("skin"),
            levels=[
                Level([Objective.from_dict(o) for o in objectives])
                for objectives in data["levels"]
            ],
        )
