"""Sauvegarde locale : préférences iOS sur iPhone, localStorage dans le navigateur."""

from __future__ import annotations

import json
from typing import Any, Protocol

from .models import Activity
from .seed import seed_activities

KEY = "megagame.activities.v1"


class Preferences(Protocol):
    async def get(self, key: str) -> Any: ...
    async def set(self, key: str, value: Any) -> Any: ...


class ActivityStore:
    def __init__(self, prefs: Preferences) -> None:
        self._prefs = prefs
        self.activities: list[Activity] = []

    async def load(self) -> None:
        raw = await self._prefs.get(KEY)
        if raw is None:
            await self._reset()
            return
        try:
            self.activities = [Activity.from_dict(d) for d in json.loads(raw)]
        except (ValueError, KeyError, TypeError):
            # Données illisibles : on les met de côté avant de repartir de zéro.
            await self._prefs.set(f"{KEY}.backup", raw)
            await self._reset()

    async def _reset(self) -> None:
        # Enregistré tout de suite pour que les identifiants (et les URL) restent stables.
        self.activities = seed_activities()
        await self.save()

    async def save(self) -> None:
        data = [a.to_dict() for a in self.activities]
        await self._prefs.set(KEY, json.dumps(data, ensure_ascii=False))

    def get(self, activity_id: str) -> Activity | None:
        return next((a for a in self.activities if a.id == activity_id), None)

    async def upsert(self, activity: Activity) -> None:
        for i, existing in enumerate(self.activities):
            if existing.id == activity.id:
                self.activities[i] = activity
                break
        else:
            self.activities.append(activity)
        await self.save()

    async def delete(self, activity_id: str) -> None:
        self.activities = [a for a in self.activities if a.id != activity_id]
        await self.save()
