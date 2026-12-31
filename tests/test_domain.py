import asyncio
import json
from pathlib import Path

import pytest

from megagame.models import Activity, Level
from megagame.prompts import build_prompt
from megagame.seed import seed_activities
from megagame.storage import KEY, ActivityStore
from megagame.themes import MEDIEVAL, THEMES

ASSETS = Path(__file__).parent.parent / "src" / "assets"


class FakePrefs(dict):
    async def get(self, key):
        return super().get(key)

    async def set(self, key, value):
        self[key] = value


def activity(n=3):
    return Activity("Échecs", "échecs", [Level.from_text("a\nb") for _ in range(n)])


def test_current_level_is_first_unfinished():
    a = activity()
    assert a.current_level == 1 and a.rank == 0
    a.levels[0].toggle(0)
    a.levels[0].toggle(1)
    assert a.current_level == 2
    for level in a.levels[1:]:
        level.toggle(0)
        level.toggle(1)
    assert a.current_level == 3 and a.mastered


def test_rank_is_last_finished_level_and_drops_when_unchecked():
    a = activity()
    for level in a.levels:
        level.toggle(0)
        level.toggle(1)
    assert a.rank == 3
    a.levels[2].toggle(0)
    assert a.rank == 2 and not a.mastered
    a.levels[0].toggle(1)
    assert a.rank == 0
    a.levels[0].toggle(1)
    assert a.rank == 2


@pytest.mark.parametrize("n", [2, 6])
def test_level_count_is_bounded(n):
    with pytest.raises(ValueError):
        activity(n)


def test_parent_follows_children():
    level = Level.from_text("parent\n- x\n- y")
    level.toggle(0, 0)
    assert not level.objectives[0].done
    level.toggle(0, 1)
    assert level.complete
    level.toggle(0)
    assert not any(c.done for c in level.objectives[0].children)


def test_edit_keeps_progress_of_unchanged_lines():
    level = Level.from_text("a\nparent\n- x\n- y")
    level.toggle(0)
    level.toggle(1, 0)
    edited = Level.from_text("a\nnouveau\nparent\n- x\n- y", level)
    assert [o.done for o in edited.objectives] == [True, False, False]
    assert [c.done for c in edited.objectives[2].children] == [True, False]
    assert Level.from_text(edited.to_text(), edited) == edited


def test_seed_matches_slides():
    assert [a.current_level for a in seed_activities()] == [4, 1, 5, 3]
    assert [a.rank for a in seed_activities()] == [3, 0, 4, 2]


def test_store_round_trip_and_delete():
    async def run():
        prefs = FakePrefs()
        store = ActivityStore(prefs)
        await store.load()
        seeded = ActivityStore(prefs)
        await seeded.load()
        assert seeded.activities == store.activities  # identifiants stables
        await store.upsert(activity())
        again = ActivityStore(prefs)
        await again.load()
        assert again.activities == store.activities
        for a in list(again.activities):
            await again.delete(a.id)
        await store.load()
        assert store.activities == []  # une liste vidée ne ramène pas les exemples

    asyncio.run(run())


def test_unreadable_data_is_backed_up():
    async def run():
        prefs = FakePrefs({KEY: "{pas du json"})
        await ActivityStore(prefs).load()
        assert prefs[f"{KEY}.backup"] == "{pas du json"

    asyncio.run(run())


def test_every_declared_image_exists():
    for theme in THEMES.values():
        for level in range(1, len(theme.ranks) + 1):
            assert (ASSETS / theme.frame_src(level)).is_file()
            for skin in theme.skins:
                assert (ASSETS / theme.skin_src(skin.id, level)).is_file()


def test_guess_skin():
    assert MEDIEVAL.guess_skin("Ski de randonnée") == "ski_touring"
    assert MEDIEVAL.guess_skin("Skimboard") is None


def test_prompt_uses_theme_and_objectives():
    text = build_prompt(MEDIEVAL, "parapente", activity().levels)
    assert "moyen âge" in text and "parapente" in text and "Level 3 : a, b" in text


def test_dict_is_json():
    a = activity()
    assert Activity.from_dict(json.loads(json.dumps(a.to_dict()))) == a
