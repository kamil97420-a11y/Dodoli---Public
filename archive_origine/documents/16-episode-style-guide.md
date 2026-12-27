# 16. Charte graphique dynamique par épisode (Couche 3)

> Fiche technique CENTRALISÉE et ÉDITABLE par épisode (palette, style de
> décor, typographie, tonalités sonores, notes), avec **verrouillage champ
> par champ** et **historique de versions**. Distincte du `style_lock`
> automatique (signature du 1er rendu) : ici l'utilisateur DÉCIDE la charte.
> Lisible par le pipeline (injectée dans les prompts ComfyUI). Additive :
> sans charte sauvegardée, le comportement de génération est inchangé.

## Fichiers
| Fichier | Rôle |
|---|---|
| `backend/db/schema.sql` + `db.py` | Asset type `episode_style_guide` (CHECK + migration) ; `list_asset_versions` (historique) |
| `backend/canon/episode_style_guide.py` | `build_default_style_guide` (consolide bible + direction_art), `resolve_style_guide`, `save_style_guide` (versionné + verrouillage), `prompt_suffix`, `list_style_guide_versions` |
| `backend/app.py` | Helper `_style_guide_suffix` (injecté dans `_build_character_prompt`/`_build_scene_prompt`) + 3 routes |
| `frontend/*` | Panneau « 🎨 Charte graphique de l'épisode » (vue épisode) : palette éditable + preview live, verrous, historique |

## Endpoints
- `GET /api/episodes/{id}/style-guide` — charte résolue (défauts si non sauvegardée).
- `POST /api/episodes/{id}/style-guide` — nouvelle version (champ verrouillé ignoré).
- `GET /api/episodes/{id}/style-guide/history` — versions.

## Verrouillage & versions
`locked` = liste de champs protégés ; une modification d'un champ verrouillé
est ignorée à la sauvegarde. Chaque `save` = nouvelle version
`episode_style_guide` (asset_manifest append-only → historique gratuit).

## Lecture par le pipeline
`prompt_suffix` (palette + décor) est ajouté aux prompts de génération APRÈS
le `style_lock` existant — additif, vide tant qu'aucune charte n'est sauvée.

Tests : 437 verts (+6 pour cette couche).
