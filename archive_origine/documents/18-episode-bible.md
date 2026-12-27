# 18. Générateur de bibles d'épisodes (Couche 5)

> Assemble en UN document de production unifié tout ce que les agents
> produisent déjà séparément (découpage scène/durées, prompts par plan,
> casting vocal, sound design, assets à générer). Ne génère rien de nouveau :
> consolide les assets existants. Exportable Markdown/PDF, injectable dans la
> gestion de production (Couche 1). Additive, best-effort.

## Fichiers
| Fichier | Rôle |
|---|---|
| `backend/canon/episode_bible.py` | `build_episode_bible` (assemblage), `bible_to_markdown`, `inject_into_production` |
| `backend/app.py` | `GET .../bible`, `.../bible.md`, `.../bible.pdf`, `POST .../bible/inject` |
| `frontend/*` | Panneau « 📖 Bible de production » (vue épisode) : aperçu scènes + export MD/PDF + injection |

## Injection dans la production (Couche 1)
`POST /api/episodes/{id}/bible/inject` écrit une note récapitulative (scènes,
assets à générer, durée) dans `production_tracking` et pose une priorité —
la bible devient le brief actionnable du Kanban. Réutilise la table de la
Couche 1, aucune nouvelle table.

## Export
PDF via `document_export.bible_to_pdf` (dégradation gracieuse). Markdown
éditable / ouvrable dans Word.

Tests : 447 verts (+5 pour cette couche).
