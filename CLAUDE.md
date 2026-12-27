# Dodoli — repères pour l'agent

Série d'animation 3D préscolaire (4–9 ans) « Dodoli — Le Petit Dodo de l'Île Bourbon » : 72 épisodes de 20 minutes,
ancrée à La Réunion. Ce dépôt repart d'une base saine : images et vidéos générées avec Higgsfield, voix et musique
par des humains, montage et contrôles en local. Langue de travail : français, réponses courtes et actionnables.

## Étape 0, avant le premier commit

1. Vérifier la visibilité : `gh api repos/<propriétaire>/<dépôt> --jq .visibility`.
2. Si le dépôt est **public** : ne rien commiter ni pousser (canon, scripts, images) avant que Kamil ait écrit qu'il
   accepte de les publier. Le dire en premier.

## Sources de vérité

| Quoi | Où |
|---|---|
| Canon : série, style, lexique, personnages, accessoires, décors, lumières, monde | `canon/*.json`, `canon/monde/` |
| Découpage d'un épisode (seul fichier d'épisode qu'on édite) | `production/epNN/decoupage.txt` |
| Composition d'un prompt (une seule fonction, pour l'aperçu et pour l'envoi) | `outils/composition.py` |
| Mots interdits dans un prompt (une seule liste) | `canon/serie.json`, lue par `outils/verif.py` |
| Fiches des 72 épisodes | `canon/fiches.json` |
| Suivi des rendus (tenu par `outils/rendu.py`) ; lots signés par Kamil ; droits | `production/epNN/registre.csv`, `lots.csv`, `droits.csv` |
| Suivi des images payées (tenu par `outils/rendu.py`) : images clés, planches | `production/epNN/images_cles.csv`, `production/elements/planches/essais/journal.csv` |
| Réponses brutes de la commande `higgsfield`, estimations de coût | `production/epNN/envois/`, `production/elements/planches/essais/envois/` |
| Fichiers dérivés (plans, sous-titres, feuilles de voix, listes, publication, dossiers) | régénérés par `outils/construire.py` : ne pas les éditer |
| Ancien dépôt | `archive_origine/` : lecture seule, ne fait pas foi |
| Mode d'emploi Higgsfield | `docs/kit_higgsfield.md` |
| Ce qui est repris, mesuré, abandonné, à trancher | `docs/heritage.md`, `canon/ecarts.md` |
| Audit de la base avant le premier envoi payant (26-27/12/2026) | `docs/phase0_audit.md` |

## Commandes

```bash
python outils/construire.py [--episode N]     # régénère les fichiers dérivés ; refuse si un plan rendu changerait de bloc
python outils/verif.py                        # contrôle général (prompt tel qu'il part), trois provenances de validation
python outils/verif.py --cadence              # un nouvel envoi peut-il partir ?
python outils/verif.py --publication          # peut-on publier ? (signatures, droits, crédits, envois, durée du montage)
python outils/rendu.py voir [--bloc ID]       # le plan : images jointes, réglages, prompt (gratuit, n'envoie rien)
python outils/rendu.py voir --bloc ID --cout [--accord "..."]    # coût annoncé : aucun crédit, mais TÉLÉVERSE les fichiers joints
python outils/rendu.py planche --element X [--cout] [--accord "..."]   # planche sur fond neutre (payant avec --accord)
python outils/rendu.py cle --bloc ID [--cout] [--accord "..."]         # image fixe d'un plan, avant de payer la vidéo
python outils/rendu.py lancer --bloc ID --accord "..."   # génère CE plan (payant), le range, le mesure, remplit le registre
python outils/rendu.py reprendre [--bloc ID | --image F] # retrouve le résultat d'un envoi resté sans fichier (gratuit)
python outils/rendu.py controler --bloc ID    # refait les mesures d'un clip (gratuit)
python outils/rendu.py noter --bloc ID --verdict NON_CONFORME --cause "..."     # ou --rien-a-redire ; crédits : --credits N
python outils/rendu.py noter --image F --credits N       # image payée : ses crédits, ou --verdict NON_CONFORME --cause "..."
python outils/montage.py --episode 1 [--scene "3." --a-verifier] [--maquette] [--verticaux] [--cible tv|web]
python -m unittest discover -s tests          # doit passer avant tout commit
```

## Règles non négociables

1. **Aucune génération payante sans l'accord de Kamil** (mot « Jasmine » ou équivalent explicite) pour un lot
   précis. Avant de le demander : nombre de générations, modèle, résolution, coût lu dans l'outil, solde.
   L'accord se note dans la colonne `accord_utilisateur`. Ne jamais passer `--accord` à `rendu.py` sans cet accord.
   À chaque envoi, nommer le bloc (`--bloc`) : l'outil refuse un accord qui en nomme un autre. Changer de modèle ou
   de résolution demande un nouvel accord (l'outil ne le contrôle pas). Une estimation `--cout` ne dépense aucun
   crédit mais téléverse chez Higgsfield les fichiers joints du plan (images, voix) : elle demande aussi l'accord de
   Kamil. `--encore` (plus de trois prises ou essais, ou nouvelle prise d'un bloc déjà vérifié) ne se passe que sur
   sa décision.
2. **Un rendu à la fois.** `verif.py --cadence` doit répondre « Porte ouverte ». Un envoi (plan, image clé, planche)
   s'écrit au registre ou au journal avant de partir : la porte est fermée tant qu'il est sans résultat, puis tant
   que le clip attend un regard. Un envoi sans résultat ne se relance jamais : `rendu.py reprendre` le retrouve sans
   repayer ; s'il est perdu ou refusé, `noter … --verdict NON_CONFORME --cause "…"` l'abandonne, et la facturation se
   vérifie. Le lot est l'exception, et seul Kamil le signe (`rendu.py lot`, dans son terminal) : dans un lot, la
   porte s'ouvre sur ton regard.
3. **Un agent constate un défaut, seul Kamil déclare un plan bon.** L'agent écrit `NON_CONFORME` (avec la cause),
   `NON_MESURE`, ou `--rien-a-redire`. Il n'écrit jamais `CONFORME`, ne signe jamais (`--par`), n'écrit pas dans
   `lots.csv`. `rendu.py` refuse une signature qui ne vient pas d'un terminal : ce verrou arrête une erreur, il ne
   résiste pas à un agent décidé. La règle, elle, reste absolue pour l'agent : aucune signature, par aucun moyen,
   ni par l'outil ni en écrivant dans les fichiers.
4. **Trois états** : `CONFORME`, `NON_CONFORME`, `NON_MESURE`. « Pas mesuré » ne vaut pas « conforme ».
   **Trois provenances** : validé par la machine, validé par l'agent, vérifié à la main. Seule la dernière publie.
5. **Aucun placeholder, aucun mock.** Un plan non rendu est déclaré non rendu.
6. **Aucun nouvel outil, modèle, abonnement ou service sans demande argumentée et accord** : quoi, pourquoi,
   ce qu'il remplace, coût, conditions, repli. S'il annule une décision, le dire en premier.
7. **Rien ne s'efface** : nouvelle version = nouvelle ligne et nouveau fichier.
8. **Intention d'auteur** : répliques, chansons, résumés et bible se signalent, ils ne se réécrivent pas sans accord.
   La ligne d'action d'un bloc (en anglais, pour le modèle) se reformule après un échec, sans changer ce que le
   plan raconte.
9. **Images officielles intouchables.** Une planche se génère d'après elles et s'adopte par Kamil seul (il la copie
   dans `production/elements/planches/`). Un trait constant venu d'une image se demande avant d'être traité en
   défaut. La casquette bleue de Mano est canon.
10. **Identité avant décor** : un beau décor avec un personnage méconnaissable est un échec.
11. **Aucun modèle de langage appelé par le code du dépôt.** L'écriture se fait à la demande, en conversation.
12. **Hors git, un travail n'existe pas** : proposer un commit après chaque changement du canon, d'un découpage,
    du registre ou d'un journal d'images. Les médias (`media/`) sont ignorés par git et sauvegardés à part. Commit et
    push sur demande.

## Après chaque rendu : ton regard

`rendu.py lancer` mesure le clip et pose trois images dans `media/epNN/controle/` (début, milieu, fin). Ouvre-les en
grand, une par une, et réponds dans cet ordre, sans te demander « y a-t-il un défaut ? » :

1. Combien d'êtres vivants vois-tu, et lesquels ? Compare à la ligne « Characters present in frame » du prompt.
2. Est-ce dehors ? Où ? Compare à `LOCATION`.
3. Chaque personnage a-t-il les couleurs, la forme et l'accessoire de son image de référence ? Est-ce bien lui, et
   pas un autre personnage de la série ?
4. Qu'y a-t-il dans l'image que le plan ne demande pas (humain, singe, vêtement, texte, décor de la référence) ?
5. La troisième image montre-t-elle encore le personnage, au même endroit, à la même heure ?

Un défaut que tu peux nommer : `noter --verdict NON_CONFORME --cause "…"`. Rien à redire sur les trois, et la
machine dit `ok` : `noter --rien-a-redire`. Tu n'as pas pu voir ou tu doutes : `NON_MESURE`. Trois images ne sont
pas le clip : ton regard trie, il ne valide pas. Hors d'un lot signé, `--rien-a-redire` ne rouvre pas la porte : elle
attend le regard de Kamil, ou un défaut nommé.

Une image clé ou une planche s'ouvre en grand elle aussi. Un défaut : `noter --image F --verdict NON_CONFORME
--cause "…"`. Une image ne se déclare jamais bonne par l'outil : Kamil adopte une planche en la copiant, et approuve
une image clé en la donnant à `--image-debut`. Après chaque envoi, note les crédits lus dans Higgsfield (`--credits N`).

## Prompts image et vidéo

- Ne compose jamais un prompt à la main : écris l'action dans `decoupage.txt`, puis `construire.py`. Pour changer la
  forme de tous les prompts, change `outils/composition.py`, avec son test.
- Formuler **au positif** et sans comparaison. Une négation, un « like a… » ou un « as a… » fait apparaître la chose nommée.
- **Court.** Le moteur suit la phrase du plan ; une liste ajoutée derrière est illustrée telle quelle.
- Dans l'action : le **sol** sous le sujet, ce qu'on **voit** du vent, de la chaleur ou d'un son (l'herbe se couche,
  l'œuf pulse), l'**espèce** quand une partie du corps remplit le cadre, la **couleur de Ti-Jacques** quand elle compte.
- Une action **se lit seule** : le modèle ne voit pas le bloc d'avant.
- La ligne de caméra ne dit que le **cadre et son mouvement** : ni lumière, ni second cadrage, ni action, ni sujet,
  ni lieu. `verif.py` bloque tout mot hors de son vocabulaire de caméra (`CAMERA_MOTS`).
- Une scène = un lieu et une lumière. Si l'heure change, ouvrir une nouvelle scène.
- Un bloc = un plan continu et une action. Un changement de cadrage = un nouveau bloc. `+` en tête de ligne
  seulement pour continuer le même cadrage ; cette suite ne part pas tant que le plan d'avant n'est pas retenu.
- L'identifiant d'un bloc est son rang. Couper, insérer ou retirer un bloc décale les suivants : `construire.py`
  refuse si un plan déjà rendu changerait ainsi de bloc. Reformuler un bloc à sa place reste permis.
- `verif.py` mesure le prompt **tel qu'il part**, images nommées : 1 400 caractères au plus (`canon/serie.json`).
- Ne jamais nommer un absent. Petite faune : celle de `canon/monde/` et des scripts d'origine (papillons, lucioles,
  libellules) ; tout autre animal se demande. Jamais un animal qui ressemble à un personnage : un gecko, c'est Kréo.
- Le modèle dessine un personnage d'après les **images jointes**. Jamais `--mode t2v` pour un plan à personnage.
- Jamais de nom de studio, d'artiste ni d'œuvre, ni de mot qui fait écrire dans l'image (« credits », « caption »).
  Ces listes et les mots lus de travers sont dans `canon/serie.json`.
- Le son du modèle vidéo est coupé : voix, musique et bruitages se montent à part.
- Lire la liste des modèles et les prix dans l'outil ; ne rien inventer.

## Ajouter l'épisode N

1. Lire `episodes/EPNN.md` (fiche réécrite et matière d'origine) et `canon/CANON.md`.
2. Écrire `production/epNN/decoupage.txt` sur le modèle d'`ep01` : blocs de 8 à 15 s, total 1200 s, une action
   principale par bloc, répliques de 10 mots au plus, le héros trouve la solution, un moment waouh par acte, les
   rituels de `canon/bible_narrative.md`, aucun geste dangereux imitable.
3. Si un décor, une lumière ou un personnage manque, le proposer dans `canon/` : un décor a une vue large (`en`) et
   un sol proche (`pres`) ; un personnage a une étiquette courte (`etiquette_en`).
4. `python outils/construire.py`, `python outils/verif.py`, puis relecture par Kamil avant toute génération.
