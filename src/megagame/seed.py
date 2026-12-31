"""Les quatre activités des slides, chargées au premier lancement.

Les levels 3 à 5 du kitesurf viennent des slides. Les autres objectifs sont des exemples.
"""

from .models import Activity, Level

_SEED = [
    (
        "Kite Surf", "kitesurf", "kitesurf", 4,
        [
            "piloter l'aile au zénith\nnage tractée\nwaterstart",
            "naviguer dans les deux sens\nremonter au vent\nfaire une transition",
            "downwind\njump +5m\njump transition",
            "faire un front roll grab\n- faire un backroll\n- faire un front roll\n"
            "- faire un grab\ndark slide\nsurfer dans les vagues\nfaire du foil",
            "truc super compliqué\ndéhooké jsp quoi\njump +15m",
        ],
        1,
    ),
    (
        "Parapente", "parapente", "paragliding", 1,
        [
            "gonfler la voile face au vent\nfaire un premier grand vol\nposer dans la cible",
            "décoller sans aide\nfaire les oreilles\nvoler 30 minutes",
            "tenir en thermique\nvoler 1 heure\nfaire un vol rando",
            "faire un premier cross\nvoler 3 heures\nmaîtriser le décrochage",
            "cross de 100 km\nvol bivouac\nenchaîner des wing-overs",
        ],
        1,
    ),
    (
        "Ski de rando", "ski de randonnée", "ski_touring", 5,
        [
            "monter 500 m de dénivelé\nfaire des conversions\nchercher un DVA",
            "monter 1000 m de dénivelé\nskier toutes neiges\nlire le bulletin avalanche",
            "sortie de 2 jours en refuge\nskier une pente à 35°\nutiliser des couteaux",
            "monter 1500 m de dénivelé\nskier un couloir\nmarcher en crampons",
            "faire un raid de 5 jours\nskier une pente à 45°\nsommet à plus de 4000 m",
        ],
        1,
    ),
    (
        "Rust", "programmation en Rust", "coding", 3,
        [
            "installer cargo\nécrire un hello world\ncomprendre l'ownership",
            "utiliser enums et pattern matching\ngérer les erreurs avec Result\n"
            "écrire des tests",
            "écrire ses propres traits\nmaîtriser les lifetimes\npublier un outil en CLI",
            "écrire un service async\npublier une crate\nécrire une macro",
            "écrire du unsafe justifié\ncontribuer à un projet open source\n"
            "optimiser avec un profiler",
        ],
        2,
    ),
]


def seed_activities() -> list[Activity]:
    activities = []
    for name, category, skin, current, texts, done_in_current in _SEED:
        levels = [Level.from_text(t) for t in texts]
        for level in levels[: current - 1]:
            for objective in level.objectives:
                objective.set_done(True)
        for objective in levels[current - 1].objectives[:done_in_current]:
            objective.set_done(True)
        activities.append(Activity(name=name, category=category, levels=levels, skin=skin))
    return activities
