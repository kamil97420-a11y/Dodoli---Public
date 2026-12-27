# Héritage de l'ancien dépôt `Dodoli---Studio`

Source : branche `V5-Generation-Raccord`, commit `841d0b8`. Rien n'y a été modifié.

## Ce que ce nouveau départ annule (à savoir en premier)

| Ancienne décision | Nouvelle situation |
|---|---|
| Parc limité à Ovis (images) et MiniMax (vidéo), en local | Génération chez Higgsfield, service payant en ligne |
| Zéro coût, hors ligne, sans compte | Abonnement, crédits, connexion |
| Studio FastAPI avec 3 interfaces et ComfyUI | Fichiers de données et six fichiers d'outils (`outils/` : quatre commandes, deux modules) |
| Aucun rendu en lot sans dérogation signée (22/08/2026) | Règle conservée : `rendu.py lot`, que seul Kamil signe. L'outil refuse une signature qui ne vient pas d'un terminal : ce verrou arrête une erreur, il ne résiste pas à un agent décidé ; pour l'agent, la règle reste absolue (`CLAUDE.md`, règle 3) |
| Trois provenances : validé par la machine, par l'agent, vérifié à la main (12–14/09/2026) | Reprises dans le registre ; la machine n'a plus de modèle, seulement ffmpeg |
| Contrôles par modèles (identité DINOv2, regard Qwen-VL, seuils calibrés) | Abandonnés : aucun n'est calibré sur Higgsfield. L'agent regarde trois instants ; Kamil vérifie |

Les fiches d'origine ont été produites avec Ovis ; elles restent la référence visuelle tant que Kamil n'en désigne pas d'autres.

## Ce qui est repris

| Élément d'origine | Où le trouver ici |
|---|---|
| Bible de série, règles d'or, rythme, identité sonore | `canon/serie.json` |
| 8 personnages principaux et 20 secondaires | `canon/personnages.json` |
| Bible du monde (86 entrées) | `canon/monde/` |
| Liste des 72 épisodes | `canon/episodes.csv` (avec l'enjeu réécrit) |
| Charte de rendu et palettes par épisode | `canon/charte_de_rendu.json`, `canon/palettes.json` |
| Storyboards, scripts, dialogues, casting, design, direction artistique, son, bibles de production | `archive_origine/`, résumé dans `episodes/` |
| Familles de défauts et verdicts de Kamil | `canon/defauts_connus.json`, `archive_origine/controle/` |
| Textes, images et animations du site vitrine | `archive_origine/site_vitrine/` |
| Icône du studio et polices (Fredoka, Nunito) | `archive_origine/marque/` |
| Documents sur le style, les bibles et la diffusion | `archive_origine/documents/` |
| Méthodes : trois états, un rendu à la fois, lot signé, trois provenances, aucun faux, registre où rien ne s'efface (une prise = une ligne, écrite avant l'envoi puis complétée) | `CLAUDE.md`, `outils/verif.py`, `outils/rendu.py` |
| Recette d'un prompt, lexique du moteur, formule de style, porte du brut | `outils/composition.py`, `canon/serie.json`, `outils/rendu.py` (tableau ci-dessous) |

## Ce qui n'est pas repris

- Le code : FastAPI, base SQLite, interfaces, orchestrateur, moteurs ComfyUI, couche ML, lecteur audio Piper.
- Les graphes ComfyUI et la liste des modèles locaux.
- Les fiches officielles `exports/dodoli/references/` : absentes de git, à copier à la main depuis ta machine.
- Les vidéos, images et voix produites : absentes de git.
- Les anciens dessins de `frontend-site/assets/characters/`, qui ne suivent plus le canon.
- `third_party/real-video-enhancer` (licence AGPL-3.0).
- L'ancien dépôt contient environ 160 documents : cinq sont archivés, les autres (méthode et code) restent là-bas.
  Les leçons utiles sont ci-dessous.

## Où sont passés les départements de l'ancien studio

| Départements | Maintenant |
|---|---|
| Scénariste, dialogue, casting, persona | Écriture en conversation, signée par un auteur ; comédiens humains |
| Storyboard, layout, direction artistique, VFX | `decoupage.txt` |
| Character design | `production/elements/` et validation à l'œil |
| Sound design | `liste_bruitages.csv`, `musique_a_composer.csv`, compositeur |
| Montage | `outils/montage.py` |
| Continuité, contrôle qualité, arbitrage, retours | Grille de contrôle, `registre.csv`, `outils/verif.py` |
| Localisation | Sous-titres puis doublage (`docs/kit_higgsfield.md`) |
| Marketing | `production/epNN/publication.md` |
| Livre | Prompt dans le kit |
| Archiviste, amélioration | git |

## Leçons des rendus de l'ancien projet, et ce qu'en fait cette base

Elles ont été mesurées sur Ovis, Qwen-Image-Edit et MiniMax, pas sur Higgsfield : la base les applique par défaut,
le test GO / NO-GO dit lesquelles tiennent. « docs/NN » renvoie aux documents de l'ancien dépôt.

| Ce qui a été mesuré | Source | Ici |
|---|---|---|
| Le mot du public devient un sujet : « for very young children » a mis une douzaine d'enfants humains sur la coulée de lave. La formule de style qui gardait le lieu et le style (F7) n'avait ni public, ni rondeur, ni « storybook » | docs/96 | `style_prompt` : F7 sans les noms de studios |
| Le lieu n'entre pas dans le style, il s'appliquerait à un volcan comme à un lagon | charte du 03/09/2026, docs/154 | « Reunion Island » retiré du style |
| La seule part du prompt que le moteur suit vraiment est la phrase du plan ; allonger ne rend pas juste | docs/103 § 5 | Prompts raccourcis d'un quart ; le détail s'écrit dans l'action |
| Le moteur illustre la liste : six lieux décrits dans le prompt, et le gros plan devient un village vu d'avion | docs/164 | Un seul lieu par plan ; le sol proche en cadrage serré |
| Matin et nuit dans le même prompt : le clip passe du jour à la nuit en cinq secondes | docs/137 | Une lumière par scène ; une scène qui change d'heure se coupe en deux ; aucune lumière dans la ligne de caméra (`verif.py`) |
| Vocabulaire marin dans un épisode des Hauts : le moteur peint la mer | docs/144 | Lumières et lieux séparés ; « waves », « lagoon » seulement où la mer est voulue |
| Quatre couleurs offertes à Ti-Jacques, une tirée au sort ; une règle écrite sous condition n'a rien changé | docs/151 | L'étiquette ne donne le vert que si l'action ne nomme aucune couleur |
| « the three characters » : deux enfants humains. Fermer la liste par un compte, pas par « no others » | docs/86, `distribution_du_cadre.py` | « exactly N, the complete cast of this shot » |
| « no character yet » a produit une créature ; une négation dessine ce qu'elle nomme | docs/80, docs/160 | Aucune négation ; un plan sans personnage ne nomme aucun être ; aucun mot qui fait écrire (« credits ») |
| Un phénomène invisible ne se dessine pas : il faut écrire ce qu'on en voit | docs/103, règle R3 | Vent, chaleur et sons s'écrivent par leur effet visible |
| « tamarin » lu comme le singe (prouvé) ; rempart, cirque, piton, îlet, case, fanjan mesurés et non prouvés | docs/101 | `lexique_du_moteur` dans `canon/serie.json`, bloqué par `verif.py` |
| Le décor de la fiche est recopié dans le plan (branche et jungle de Ti-Jacques) | docs/103 § 4, docs/125 | Planches sur fond neutre ; « ignore the reference backdrop » |
| Deux personnages décrits, une seule image jointe : l'autre est inventé | `orchestrator.py`, 05/08/2026 | Refus d'envoyer un personnage sans image |
| Une image de scène comme départ : 4 plans sur 6 passent de faux à justes, sans toucher au prompt | docs/49 § 7.1 | `rendu.py cle`, puis `--image-debut` |
| Fiches empilées sur une image de départ : chimères | docs/119, docs/143 | À tester : `--sans-fiches` |
| Un plan a hérité du format carré de son image de départ (47 sur 288) | docs/103 § 8 | Image de départ refusée si elle n'est pas en 16:9 |
| Raccord automatique entre deux cadrages : dix plans rejouent le plan d'avant puis sautent | docs/157 § 3 | Aucun raccord, sauf si l'auteur écrit `+` |
| Dernière image posée en image de départ : jonction invisible. En simple référence : la couture se voit | docs/147, docs/159 § 5 | La suite d'un plan part de la dernière image, par `--start-image` ; sans elle, l'envoi est refusé |
| Plus le plan est long, plus il coupe ; le personnage ressemble puis s'effondre en fin de plan | docs/159, docs/157 § 4 | Contrôle du début, du milieu et de la fin ; plan long à couper en deux ; un seul cadrage par bloc (`verif.py`) |
| Les cadrages serrés coupent plus souvent (13 % en plan rapproché, 0 % en très large) | docs/158 § 3 | Le test GO / NO-GO contient deux gros plans (EP01_004, EP01_028) |
| La coupure est déjà dans le clip brut : la chercher tout de suite (`scdet`, seuil 15) | docs/157 § 1 | `rendu.py` mesure chaque clip à l'arrivée |
| Un personnage remplacé par un autre de la série, alors que le prompt nommait le bon | docs/162 | Ligne « Est-ce le bon ? » de la grille |
| Le prompt ne disait pas que le personnage parle : le bec se refermait après 1,2 s sur 4 s | docs/137 § 3, docs/140 | Réplique datée dans le prompt ; `--audio` pour la voix en référence |
| Clips 39 % plus sombres que les fiches ; un seul filtre pour tous, mesuré | docs/155 | `etalonnage.filtre`, vide tant qu'il n'est pas mesuré |
| Juger sur vignette : trois suspicions sur quatre tombent au zoom | docs/43 | Regarder en plein écran |
| Quatre tirages avec la même graine : quatre fois le même clip | docs/157 § 2 | Sans objet : aucune graine réglable ici |
| Un fichier neuf n'est pas la preuve d'un rendu neuf | docs/130 | La ligne s'écrit avant l'envoi ; l'identifiant du travail et l'adresse du résultat sont inscrits au registre ; le coût facturé se lit dans Higgsfield et se note (`noter --credits`) |

Consignes de Higgsfield reprises, lues le 26/12/2026 dans le guide de prompts de sa ligne de commande
(`github.com/higgsfield-ai/skills`, `higgsfield-generate/references/prompt-engineering.md`), sa page d'aide
« How do I use Seedance? » (`higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-use-seedance`) et son guide
« Seedance 2.5: Complete Prompting Guide » (`higgsfield.ai/blog/seedance-2-5-prompting-guide`) : sections
nommées dans un seul bloc de texte ; « @Image 1 » suivi du rôle de l'image ; ne pas redécrire ce qu'une image
montre ; formuler au positif ; une action par temps ; raccourcir plutôt qu'ajouter quand l'ordre se brouille ;
pas de marque dans un prompt.
