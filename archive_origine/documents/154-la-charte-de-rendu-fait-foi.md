# 154 — La charte de rendu fait foi

*2026-09-03. Kamil : « est-ce qu'il serait pas pertinent de faire une feuille de
paramétrage global que chaque épisode viendrait parcourir […] je pense que
feuille par feuille est pas une bonne idée ? », puis « Implémente point 1, la
charte fait foi ».*

## Le défaut, mesuré sur les 72 épisodes

**Le style était déclaré 72 fois.** 71 épisodes disent « 3D Pixar/DreamWorks
CGI », un dit « Pixar/DreamWorks 3D CGI » — l'ordre des mots — et un ajoute
« authentic Reunion Island cloud forest ». **Trois rédactions font trois
séries.**

Et les palettes dérivent :

| | saturation | luminosité |
|---|---|---|
| étendue sur les 72 | 0,247 → 0,808 (**×3,3**) | 0,463 → 0,929 (**×2**) |
| saison 1 (médiane) | 0,498 | 0,602 |
| saison 2 (médiane) | 0,538 | **0,775** |
| saison 3 (médiane) | 0,487 | 0,728 |

**La saison 2 est 29 % plus claire que la saison 1.** C'est la dérive que Kamil
constate « d'une scène ou d'une saison à l'autre », et elle était écrite dans le
canon avant d'être dans les images.

## Ce que la charte fait

`backend/data/charte_de_rendu.json` porte **un** style pour les 72 épisodes, et
deux cibles de palette. `canon/charte_de_rendu.py` les applique **au moment de
composer, juste avant le moteur** — jamais dans la base. Même méthode que
`lexique_du_moteur` (`docs/101`) : on traduit au départ, on ne récrit pas le
texte de l'auteur.

**Les TEINTES restent celles de l'épisode.** Un volcan n'est pas une forêt de
nuages : imposer une couleur unique aux 72 aurait remplacé une dérive par une
faute. Seules la saturation et la luminosité **moyennes** sont ramenées aux
cibles, par un facteur multiplicatif — donc les rapports entre les trois
couleurs sont préservés aussi.

| | avant | après |
|---|---|---|
| saturation, médiane | 0,517 | **0,575** |
| saturation, écart-type | 0,112 | **0,038** |
| luminosité, médiane | 0,710 | **0,753** |
| luminosité, écart-type | 0,130 | **0,032** |

La dispersion est **divisée par 3** en saturation et par **4** en luminosité, et
la médiane **monte** dans les deux cas — ce qui est la seconde demande de Kamil,
aller vers le rendu vif des images d'Ovis.

## Une bande de tolérance a été essayée, et écartée

Le premier réflexe était une bande : « la palette doit tenir entre tel et tel ».
Trois bandes candidates ont été mesurées contre les 72 palettes — elles
signalaient **79 %, 81 % et 93 %** des épisodes. **Un contrôle qui accuse 80 %
n'est pas un contrôle, c'est un verdict sur toute la série, et personne ne le
lit.** La charte s'applique donc, elle ne condamne pas.

## L'erreur de catégorie évitée, et il faut l'écrire

La cible n'est **pas** la colorimétrie mesurée sur les fiches d'Ovis
(saturation 0,456 / luminosité 0,616). Cette mesure porte sur un **million de
pixels** d'une image rendue — ciel, roche, ombres. Une palette déclarée, ce sont
**trois couleurs**. Viser l'une avec l'autre tirait les saisons vives vers le
terne : `#1CA9C9` devenait `#3E7885`.

Les cibles viennent donc du **troisième quartile des 72 palettes de Kamil** — le
quartile haut et non la médiane, parce que viser la médiane assombrissait les
épisodes vifs.

## Ce qui reste à l'auteur

`visual_brief`, les **teintes**, `mood_keywords` — tout ce qui décrit
légitimement un lieu et un moment. Et `reference_styles` **reste écrit en
base** : il n'est simplement plus servi au moteur. « La charte fait foi » ne
veut pas dire « on efface ».

**Une dérogation demande une RAISON, pas un drapeau** : la clé
`palette_hors_charte` porte une phrase, et la palette part alors telle quelle.
Un booléen se met à `true` et personne ne sait plus pourquoi.

**Et le module énonçait cette règle sans l'appliquer** : `str(True)` vaut
« True », une chaîne non vide, qui passait pour un motif. Son propre test l'a
attrapé. `MINIMUM_D_UNE_RAISON = 10` refuse désormais « oui », « x » et
« nuit » — qui disent *quoi*, pas *pourquoi*.

`CHARTE_DE_RENDU=0` rétablit le comportement d'avant.
