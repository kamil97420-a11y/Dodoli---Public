# Bible d'histoire — Socle mondial « Île de la Réunion » (Île Bourbon)

Ce dossier est le **socle projet global et permanent** de Dodoli Studio : il ancre
l'univers visuel et narratif dans la culture, la géographie et les paysages de
l'Île de la Réunion. Il est **totalement indépendant** d'un studio ou d'un épisode
donné — il alimente TOUS les prompts de génération d'images/vidéos et le découpage
scénographique des scènes.

## Ce n'est PAS un export

Ces fichiers sont des **sources de référence versionnées** (suivies par git), pas
des livrables générés. Ils ne vont jamais dans `exports/`.

## Règle d'immutabilité (absolue)

- **Interdiction de supprimer** du contenu ou des fichiers existants.
- Seules les opérations **additives** sont autorisées : enrichir, préciser,
  ajouter des entrées ou de nouveaux fichiers de domaine.
- Le code (`backend/canon/world_bible.py`) ne fait que **LIRE et FUSIONNER** ces
  fichiers : il n'écrit ni ne supprime jamais rien ici.

## Lecture dynamique

`backend/canon/world_bible.py` lit ce dossier en continu : le cache est invalidé dès
qu'un fichier change (empreinte mtime). Éditer ou ajouter un fichier ici met donc
à jour la Bible d'histoire **automatiquement, sans redémarrer** le studio.

## Arborescence (un fichier `.json` par domaine)

| Fichier | Domaine |
|---|---|
| `socle.json` | Ancrage global toujours injecté (identité de l'île, ambiance) |
| `faune.json` | Faune endémique et emblématique |
| `flore.json` | Flore endémique, cultures, forêts |
| `architecture_creole.json` | Architecture créole (case, varangue, lambrequins…) |
| `relief.json` | Relief : cirques, pitons, remparts, volcan, ravines |
| `lumiere_textures.json` | Lumière, atmosphère, matières et textures |
| `culture.json` | Culture, musique, cuisine, métissage, fêtes |

## Schéma d'un fichier de domaine

```json
{
  "domain": "faune",
  "title": "Faune de l'Île de la Réunion",
  "keywords": ["mots-clés globaux du domaine"],
  "entries": [
    {
      "id": "identifiant_stable",
      "name": "Nom (français authentique)",
      "aliases": ["autres noms", "nom scientifique", "nom anglais"],
      "keywords": ["descripteurs courts réexploitables comme prompt"],
      "prompt_block": "Bloc de texte riche, prêt à l'emploi comme prompt (anglais, compat. modèles).",
      "location_tags": ["lieux/décors où l'élément apparaît"],
      "default": false
    }
  ]
}
```

- `prompt_block` est rédigé en **anglais** (les modèles ComfyUI/Wan/SDXL y répondent
  mieux) ; les **noms et mots-clés** conservent le créole/français authentique.
- `location_tags` sert à la sélection **localisée** : une scène « Roche Écrite »
  fait remonter le Tuit-tuit, les tamarins des hauts, la mer de nuages…
- `default: true` marque une entrée **toujours pertinente** (injectée même sans
  correspondance de lieu) — le socle Réunion de base.

## Comment enrichir

1. Ajouter une entrée à un fichier existant (append dans `entries`), ou
2. Créer un nouveau fichier de domaine `mon_domaine.json` respectant le schéma.

Puis, si le studio tourne, l'enrichissement est pris en compte au prochain prompt
(pas de redémarrage). Vérifier avec `GET /api/world-bible`.
