# Megagame

Suis ton niveau dans n'importe quelle discipline, comme dans un jeu. Chaque activité a de 3 à
5 levels, chaque level a ses objectifs à cocher, et chaque rang débloque un nouveau cadre et un
nouveau personnage.

Tout est en Python, avec [Flet](https://flet.dev) : le même code tourne sur iPhone et dans le
navigateur.

## Lancer l'application

Il faut [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run flet run --web          # dans le navigateur
uv run flet run --ios          # sur iPhone : scanne le QR code avec l'app « Flet » de l'App Store
uv run pytest                  # les tests
```

## Publier

**Site web :** chaque push sur `main` lance les tests puis publie le site sur GitHub Pages
(`.github/workflows/pages.yml`). Il faut une seule fois choisir **GitHub Actions** comme source
dans **Settings → Pages** du dépôt. L'application tourne entièrement dans le navigateur du
visiteur, qui a donc sa propre progression.

```bash
uv run flet publish            # le même site, dans dist/
uv run flet build ipa          # application iPhone (Mac + Xcode + compte développeur Apple)
```

La version iPhone n'a pas encore été validée de bout en bout.

## Organisation

| Fichier | Rôle |
| --- | --- |
| `src/megagame/models.py` | activités, levels, objectifs, calcul du rang |
| `src/megagame/themes.py` | thèmes, rangs, cadres et personnages |
| `src/megagame/prompts.py` | prompt de génération des personnages |
| `src/megagame/storage.py` | sauvegarde sur l'appareil |
| `src/megagame/seed.py` | activités d'exemple du premier lancement |
| `src/megagame/ui/` | dashboard, détail, formulaire |

Le rang affiché sur la carte est le dernier level terminé, sans level incomplet avant lui. Tant que
le level 1 n'est pas terminé, la carte est grisée. Décocher un objectif d'un level terminé fait
redescendre.

## Ajouter un thème ou un personnage

1. Dépose les images dans `src/assets/themes/<thème>/frames/1.png` à `5.png` et
   `src/assets/themes/<thème>/skins/<personnage>/1.png` à `5.png` (fond transparent).
2. Déclare-les dans `src/megagame/themes.py`. Un test vérifie qu'aucune image ne manque.

## Limites actuelles

- La progression reste sur l'appareil : pas encore de compte ni de synchronisation.
- Les personnages d'une nouvelle activité ne sont pas générés automatiquement. Le formulaire
  prépare le prompt à copier ; en attendant, l'activité utilise un blason ou un personnage existant.
- Les thèmes futuriste et dieux grecs sont déclarés, mais n'ont pas encore d'images.

Polices sous licence OFL (voir `src/assets/fonts/`).
