# 19. Diffusion multi-plateforme (Couche 7)

> Catalogue de PROFILS d'encodage par plateforme (YouTube Kids, Netflix,
> France Télévisions, éducatif, réseaux sociaux), rapport de livraison par
> plateforme (spec + état de préparation), et vignettes déclinées aux
> dimensions requises (respectant la charte de l'épisode). Additive, lecture
> seule ; ffmpeg absent ⇒ rapport et vignettes restent produits.

## Fichiers
| Fichier | Rôle |
|---|---|
| `backend/delivery/distribution.py` | `PLATFORM_PROFILES`, `build_delivery_report`, `generate_thumbnails`, `ffmpeg_available` |
| `backend/app.py` | `GET /api/distribution/profiles`, `GET .../distribution/report`, `POST .../distribution/thumbnails` |
| `frontend/*` | Panneau « 📡 Diffusion multi-plateforme » (vue épisode) : tableau de préparation + génération vignettes multi-formats |

## Profils (specs cibles)
| Plateforme | Résolution | fps | Conteneur | Vignette | Sous-titres |
|---|---|---|---|---|---|
| YouTube Kids | 1920×1080 | 30 | mp4 | 1280×720 | fr, en |
| Netflix | 3840×2160 | 24 | mov | 3840×2160 | fr, en |
| France Télévisions | 1920×1080 | 25 | mp4 | 1920×1080 | fr |
| Éducatif | 1280×720 | 25 | mp4 | 1280×720 | fr, en |
| Réseaux (vertical) | 1080×1920 | 30 | mp4 | 1080×1920 | fr |

## Rapport de livraison
Par plateforme : source assemblée présente ? ffmpeg dispo ? sous-titres
couverts (l'anglais nécessite l'asset `localisation`) ? épisode validé ?
`ready` = validé ET source présente. Les vignettes multi-formats réutilisent
`backend.delivery.thumbnail` (SVG → PNG aux dimensions cibles) avec la palette de la
charte.

Tests : +5 (rapport, préparation, sous-titres) — dégradation gracieuse sans ffmpeg.
