## Erreurs de fait et contradictions trouvées dans le canon d'origine

| # | Constat | Proposition | État |
|---|---|---|---|
| 1 | Aucun dodo n'a vécu à La Réunion ; le dodo vivait à Maurice. | Dodoli est un dodo de conte ; son œuf vient de l'île voisine, mystère révélé en saison 3. | tranché |
| 2 | Épisode 36 « mangrove » : La Réunion n'a pas de mangrove. | Situer l'épisode à l'étang de Saint-Paul (nurserie réelle). Le décor D de la série le fait déjà ; le titre reste à changer. | à trancher |
| 3 | Choka & Agave étaient dits « merles pays » alors que leur texte d'origine dit « mynah birds » et que l'image montre des martins. Le merle pays est le bulbul. | Ce sont des martins. Choka a la tête noir bleuté, Agave la tête brun prune. | tranché, appliqué |
| 4 | Le texte d'origine de Zaza interdit tout masque ; son image a des taches sombres autour des yeux. | L'image fait foi : les taches restent (le vrai paille-en-queue a un trait noir à l'œil). Revenir au texte demanderait de redessiner sa fiche. | tranché contre le texte d'origine, appliqué |
| 5 | Le tangue était identifié comme *Echinops telfairi* ; le tangue de La Réunion est *Tenrec ecaudatus*, introduit. | Fiche naturaliste corrigée. Gros-Louis reste un tangue de fantaisie qui se met en boule. | tranché, appliqué |
| 6 | « Pétroglyphes » de Roche Plate : l'île était inhabitée avant l'arrivée des bateaux. | Les présenter comme une légende. | à trancher |
| 7 | Caméléon (endormi) et tangue sont des espèces introduites. | Ne jamais les présenter comme endémiques. | règle d'écriture |
| 8 | Épisode 11 : Dodoli s'élance d'une corniche (geste imitable). | Il saute d'une souche basse sur la mousse. | appliqué dans la fiche v3 |
| 9 | Zaza est introduite à l'épisode 11 puis à l'épisode 13. | Silhouette à l'épisode 11, rencontre à l'épisode 13. | appliqué dans la fiche v3 |
| 10 | Le tuit-tuit, qui ne vit que dans le massif de la Roche Écrite, est absent de l'épisode 1. | Bande-son du pilote. | appliqué au pilote |
| 11 | La charte de rendu écrit « Pixar/DreamWorks ». | Retiré des prompts. La remettre = modifier `style_prompt` dans `serie.json`. | à confirmer |
| 12 | L'ancien profil d'export « Netflix » (ProRes) ne correspond pas à une livraison Netflix (IMF). | Lire le cahier des charges au moment d'un contrat. | règle |

## Personnages : traits tranchés le 26/12/2026 (délégation de Kamil)

Règle suivie : quand le texte d'origine et l'image se contredisent, **l'image fait foi**, comme pour Dodoli, Zaza et Mano le 29/07/2026. Chaque ligne se change dans `canon/personnages.json`.

| Personnage | Décision |
|---|---|
| Images de référence | Les 8 images de `production/elements/references/` font foi. |
| Dodoli | Conforme à son image. |
| Ti-Jacques | Deux taches corail au bout du museau (et non sur les joues). L'anneau flottant de l'image est un défaut. |
| Zaza | Taches autour des yeux ; deux longues plumes crème à la queue. |
| Choka & Agave | Martins, sans pointe blanche aux ailes ; têtes de deux teintes pour les distinguer. |
| Gros-Louis | La goyave sort de son descripteur : c'est un accessoire, jaune-vert en forme de poire. |
| Kréo | Petite houppe recourbée et yeux verts, pour ne pas le confondre avec Ti-Jacques (yeux ambre, poitrail rouge). |
| Mano | Vraie casquette à visière, bec court et crochu, une seule paire d'ailes, flancs corail. |
| Mémé Marguerite | Grands yeux bleu pâle. |
| Tailles (Dodoli = 1) | Ti-Jacques 0,7 ; Zaza 1,1 ; Gros-Louis 0,8 ; Kréo 0,45 ; Choka et Agave 0,55 ; Mano 1,6 ; Marguerite 2,5. |

## Décisions encore ouvertes

- **Noms de studios dans le style.** Ta charte du 03/09/2026 écrit « 3D Pixar/DreamWorks CGI » et ta formule mesurée
  (F7) « in the Pixar/DreamWorks tradition ». La base garde F7 sans les deux noms : Higgsfield rejette les marques
  (statut `ip_detected`) et un diffuseur relit le registre des prompts. Pour y revenir : `canon/serie.json`
  (`style_prompt`, `noms_proscrits`), puis `python outils/construire.py`.
- **Planches ou images officielles.** Les 8 images officielles ont un décor ; une planche l'enlève mais redessine le
  personnage. À trancher à l'œil, sur les images clés du test GO / NO-GO.
- **Régime de validation.** Par défaut : un rendu à la fois, et seule ta signature valide (décisions d'août 2026).
  Ta décision des 12–14/09/2026 (validation par la machine et par l'agent, ta vérification sur les scènes montées)
  s'active en signant un lot : `python outils/rendu.py lot --scene "N." --par Kamil --motif "…"`.
- Voix : comédiens pour les 8 principaux, langues de la première sortie.
- Budget mensuel de génération et date du premier épisode publié.
- Bouches : réplique écrite dans le prompt (méthode par défaut) ou voix enregistrée avant et jointe au rendu. À
  trancher sur le bloc EP01_011 pendant le test GO / NO-GO (`docs/kit_higgsfield.md` §5).
- Définition finale : génération en 1080p, ou plan 720p validé puis agrandi. À trancher sur un plan du même test.
- Étalonnage : aucun filtre par défaut ; à mesurer sur les premiers clips validés (`docs/kit_higgsfield.md` §10).
