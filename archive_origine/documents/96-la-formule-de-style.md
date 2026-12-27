# 96 — La formule de style : la campagne entière, et pourquoi rien n'est posé

**Date : 2026-08-21.** Une découverte, huit rendus, trois jugements, dix rendus
d'épreuve, une contre-épreuve, une variante écartée — et, au bout, **une mesure
qui retire au geste final son objet**.

La consigne disait : « *si l'épreuve conclut adoptable, pose la formule dans
`backend/data/series_bible.json` → `format.animation_style`. C'est la seule
source, rafraîchie en base à chaque démarrage.* »

**Ce champ n'atteint aucun des 12 553 prompts.** Mesuré deux fois, par deux
chemins indépendants, § 6. Y écrire la formule gagnante aurait changé **zéro**
rendu tout en laissant croire que le canon avait bougé.

> **RIEN N'A ÉTÉ POSÉ.** `series_bible.json` n'est pas modifié,
> `backend/canon/storyboard.py` non plus, aucun storyboard n'est réécrit,
> aucune image n'a été générée par ce document. Ce qui est écrit ici est une
> mesure et un refus motivé — § 8.

---

## 0. Le verdict, avant les détails

| question | réponse |
|---|---:|
| la formule actuelle écrase-t-elle le lieu ? | **oui**, vérifié à l'œil, § 1 |
| F7 garde-t-elle le lieu ET le style de l'utilisateur ? | **oui sur le plan témoin**, § 2 |
| F7 tient-elle sur d'autres plans ? | **3 gagne / 1 nul / 1 casse** sur 5, § 4 |
| verdict de l'épreuve elle-même | **« ADOPTABLE SOUS CONDITION »** |
| `format.animation_style` atteint-il un prompt de plan ? | **0 / 12 553** |
| poser F7 dans ce champ changerait combien de prompts ? | **0 image, 0 vidéo, 0 caractère** |
| le levier qui atteint vraiment le moteur | le **texte des 12 553 plans** (écrit à la main) + **un littéral de `orchestrator.py`** |
| le remplacer changerait combien de prompts ? | **12 553 / 12 553**, −1 291 349 caractères |
| ce levier a-t-il été éprouvé en composition ? | **non** — l'épreuve le déclare elle-même |
| formule posée au canon | **AUCUNE** |
| suite complète | **3 697 passés, 3 sautés, 0 échec** |

**Le résultat le plus important n'est pas le classement des huit formules.**
C'est que **le seul endroit du canon où la consigne demandait d'écrire est le
seul endroit du canon qui n'arrive jamais au moteur** — et que l'endroit qui y
arrive est du texte d'auteur, que nul agent ne réécrit sans l'utilisateur.

---

## 1. La découverte fondatrice, revérifiée à l'œil

Le plan `ép.1 s12_sh1` demande « *wide shot of the Roche Écrite path, every
ridge sharp* ». Deux témoins ont été rendus **avec la même graine
(739 759 973), le même workflow, le même nœud négatif** — seul le texte change :

| témoin | prompt | ce que j'ai vu, en pleine résolution |
|---|---|---|
| **T1** | le `full_text_prompt` du storyboard **mot pour mot** + la clause universelle de `orchestrator.py` (441 car.) | **une confiserie** : collines pastel, rochers en sucre, chemin beige, ciel de bonbon. **Aucun basalte, aucune arête.** |
| **T0** | le **cœur** du même plan, sans aucune formule (114 car.) | une crête herbeuse générique, photographique. Pas de confiserie — **et pas La Réunion non plus.** |
| **F0** | le lieu **décrit concrètement** (288 car.), sans formule | **basalte noir strié, troncs pâles de tamarin, ravine, forêt de nuages.** C'est La Réunion. |
| **F7** | la même description concrète, précédée de la formule médiane | **le même lieu, en 3D stylisée saturée.** Le lieu ET le style. |

**Deux causes, pas une.** La formule écrase le lieu — T1 le prouve. Mais le
texte du plan, seul, ne le porte pas non plus — T0 le prouve. **Ce sont F0 et
F7 qui rendent La Réunion, et ce que ces deux-là ont en plus, c'est une
description concrète du lieu que le storyboard n'a pas.** Le classement des
huit formules n'a de valeur que sur ce contenu-là.

Chemins (sur disque, **hors git** — `exports/` ne se commite jamais) :
`exports/dodoli/_revues/style_T0_temoin.png`, `style_T1_temoin.png`,
`style_F0.png`, `style_F7.png`.

---

## 2. Les huit candidates

Plan témoin `ép.1 s12_sh1`, contenu identique dans les huit, **graine identique
dans les huit**, workflow `image_ovis_text_to_image_api.json`
(sha256 `b1cd8d4d…`), 1216×704, injection par
`backend/engines/image_engine.py::_inject_prompt_best_effort` et
`_inject_seed_best_effort`, **0 négation sur les huit** (vérifié par
`backend/canon/blocs.py::negations_dans` avant chaque soumission), négatif du
workflow **intact** (vérifié après injection).

| id | ce qu'elle teste | longueur | sort |
|---|---|---:|---|
| **F0** | témoin bas — le lieu seul | 0 | **écartée** : aucun style. C'est une photographie, hors du choix du 2026-07-29 |
| **F1** | témoin haut — la formule actuelle, en entier, à sa place | 327 | **écartée** : c'est elle la confiserie ; et un **singe orange en plein centre** |
| **F2** | F1 **moins** toute mention du public enfantin | 234 | écartée : gain faible, intrus toujours là |
| **F3** | F1 **moins** « warm and rounded shapes » / « smooth clean surfaces » | 276 | **écartée** : bien classée sur le style, mais **le même singe orange que F1** |
| **F4** | F1 **moins** le seul mot « storybook » | 317 | écartée : le mot seul ne suffit pas — 4,7 de distance à F1, la plus proche des sept |
| **F5** | F1 **mot pour mot**, mais tout **après** le lieu | 327 | écartée : la position seule ne répare rien (distance 9,7) |
| **F6** | une clause très courte, après le lieu | 54 | écartée : 0 intrus, mais un élément non demandé de plus que F7, et style plus faible |
| **F7** | 3D stylisé + couleur saturée, **sans** public, **sans** rondeur, **sans** storybook, **avant** le lieu | **137** | **retenue par l'épreuve** |

```
F7 = « Stylised 3D CGI render in the Pixar/DreamWorks tradition, bright fully
      saturated colour, hard clean shading, crisp readable silhouettes. »
```

Mesures descriptives, **sans seuil calibré**
(`quality/benchmark.py::_metrics_from_bytes`, Hasler & Süsstrunk) : F7 est **la
plus saturée des huit** — 105,6 de saturation, 78,4 de colorfulness, contre
**91,0 / 69,1** pour la formule actuelle. Le style de l'utilisateur n'est pas
perdu par F7 : il est **plus vif**.

Recette complète : `exports/dodoli/_revues/style_recette.json` (21 745 o, hors git).

---

## 3. Les trois jugements, et leur désaccord

Les huit rendus ont été lus **trois fois, sur trois questions séparées** :

| lecteur | question | tête du classement |
|---|---|---|
| **le lieu** | le basalte, les arêtes, les tamarins sont-ils là ? | F0, puis **F7** |
| **les intrus** | qu'y a-t-il dans l'image que le prompt ne demande pas ? | **F0, F6, F7 à 0 intrus** |
| **le style** | le choix du 2026-07-29 (3D Pixar/DreamWorks, couleurs vives saturées) est-il tenu ? | F1 et F3 en tête, **F7 6ᵉ** |

**Le troisième juge classe F7 sixième**, en pesant « détaillé » d'abord — et il
dit lui-même qu'elle passe **première** si l'on pèse « couleurs vives
saturées » d'abord, ce que les mesures soutiennent (105,6 contre 91,0).
**C'est la seule des huit qui soit dans les deux premières sur le lieu, à zéro
intrus, et porteuse du style.** Et les deux mieux classées sur le style, F1 et
F3, portent **le même singe orange au centre du sentier** ; F7 ne l'a pas.

---

## 4. L'épreuve sur cinq autres plans

18 rendus, **même graine dans chaque paire**, même workflow, même négatif, et
**le contenu écrit à la main n'est jamais réécrit** : seules la tête (38 car.)
et la queue (**200 car.** — l'épreuve écrit 199, voir § 6.2) de style sont
retirées — mécaniquement identiques sur **406 plans sur 406** de l'ép. 1 +
ép. 2, et, mesuré ici, sur **12 553 sur 12 553** de tout le projet (§ 6.2).

| plan | nature | actuelle | F7 | verdict |
|---|---|---|---|---|
| **P1** ép.1 `s13_sh2` | décor | **5 primates à face bleue** sur la crête | 0 intrus, sous-bois mesurablement plus sombre (31,0 % de pixels < 50 contre 16,9 %) | **F7 gagne** |
| **P2** ép.1 `s12_sh2` | personnage | poussin blanc à crête rouge : une poule | corps en œuf rose, crête rouge | **nul — les deux échouent** |
| **P3** ép.1 `s5_sh17` | très gros plan | œil d'une créature générique | **DEUX VISAGES HUMAINS**, sur 2 graines / 2 | **F7 casse** |
| **P4** ép.1 `s1_sh2` | brume / première lumière | mesas pastel, 2 arbres non demandés | arêtes dures, ombre bleue profonde, 0 intrus | **F7 gagne nettement** |
| **P5** ép.2 `s2_sh6` | Piton de la Fournaise | végétation verte + lave incandescente | croûte de basalte cordée, **0 végétation**, 0 intrus | **F7 gagne** |

F7 est plus saturée sur **5 plans sur 5** (+18 à +30 points) et porte plus de
pixels sombres sur **5 sur 5**.

### 4.1 Ce que j'ai vu moi-même, en pleine résolution, et qui nuance

J'ai rouvert les paires plutôt que de recopier le rapport. Trois nuances, à
charge :

- **P1** : le texte demande « *deep dark tamarin cloud forest* ». **Ni l'une ni
  l'autre ne rend un tamarin des hauts** — les deux rendent une jungle
  tropicale générique et lumineuse. F7 gagne parce qu'elle **retire les cinq
  primates**, pas parce qu'elle rend le lieu.
- **P4** : l'image F7 est belle et contrastée, mais ce sont des **mesas à
  sommet plat**, un canyon américain — **pas la Roche Écrite**. Le gain est sur
  le style et les intrus, jamais sur le lieu.
- **P5** : F7 retire la végétation, c'est vrai et c'est net. Mais **les deux
  rendent une lave INCANDESCENTE** là où le texte dit « *old cooled lava
  flows* » — et « jamais une lave en fusion à ciel ouvert » est précisément
  l'intention d'auteur de l'épisode 2 que `docs/86` cite comme fondatrice.
  **F7 y est moins fausse, elle n'y est pas juste.**

**Sur les cinq plans, F7 réduit les intrus et rehausse le contraste ; elle ne
fait apparaître La Réunion sur aucun.** Le lieu manque parce que le texte des
plans ne le décrit pas — c'est exactement la conclusion que l'épreuve porte
elle-même : « *la condition porte sur le TEXTE des plans, pas sur la
formule* ».

### 4.2 L'échec de P3, et la contre-épreuve qui le retourne

Les deux visages humains ne sont **pas du tirage** : rejoué sur une autre
graine, F7 rend deux visages d'hommes de profil, avec oreille, col et chemise.
Deux graines sur deux. Or le texte de `s5_sh17` dit « *the same skin* » et **ne
nomme aucun animal** : l'anaphore renvoie au plan précédent, que le moteur ne
voit pas.

Contre-épreuve **P6** (`ép.1 s4_sh7`), même cadrage, texte qui **nomme**
l'animal (« *extreme close-up of chameleon skin* ») :

- **F7** → un caméléon juste : œil-tourelle à paupière écailleuse concentrique,
  casque, écailles granuleuses, crête dorsale ;
- **actuelle** → anatomie fausse **et un filigrane de texte** en haut à gauche,
  alors que le négatif du workflow dit déjà « watermark, text overlay, logo ».

**Dès que le texte nomme son sujet, F7 fait mieux.** La formule actuelle ne
réussissait P3 qu'en *compensant* un trou du texte ; F7 cesse de compenser et
le trou devient visible. Population concernée, mesurée : **3 plans sur 406
(0,7 %)** renvoient à un être animé sans le nommer — `s5_sh17`, `s8_sh17`,
`s10_sh14`.

---

## 5. Les formules ÉCARTÉES, et leur raison — pour qu'on ne les reprenne pas

Une voie morte non écrite se reprend dans six mois.

| voie | pourquoi elle est morte |
|---|---|
| **F0 — supprimer toute formule** | le style est **un CHOIX de l'utilisateur** (2026-07-29), pas un défaut. F0 rend une photographie. |
| **F4 — retirer le seul mot « storybook »** | mesuré : distance 4,7 à la formule actuelle, la plus faible des sept. Un mot ne fait pas la confiserie. |
| **F5 — déplacer la formule après le lieu** | la position seule ne répare rien (distance 9,7 à F1). Ce n'est pas un problème d'ordre. |
| **F6 — formule ultra-courte (54 car.)** | 0 intrus, mais **un élément non demandé de plus que F7** et le style le plus faible des huit. |
| **F1 / F3 — les mieux classées sur le style** | portent **le même singe orange au centre du sentier**. Vu à l'œil, pas mesuré par un instrument. |
| **F7c — F7 + « for very young children »** | **écartée** : répare le très gros plan, mais **casse le décor** (7 intrus et un oiseau, plus que l'actuelle) et **casse gravement le volcan** — *une douzaine d'ENFANTS HUMAINS marchent sur la coulée de lave, dont un poussant un caddie*. **Le mot du PUBLIC devient du SUJET.** Elle échange un défaut rare (3 plans sur 406) contre un défaut général. |
| **écrire F7 dans `format.animation_style`** | **écartée par la mesure** : 0 prompt sur 12 553 changerait — § 6.1 et § 7.1. |
| **réécrire les 12 553 têtes et queues** | **pas écartée : hors du pouvoir d'un agent.** C'est du texte servi en `manual_override`, et « un passage qui porte une intention d'auteur ne se touche pas ». Le coût et le gain sont chiffrés au § 7.2 ; la décision appartient à l'utilisateur. |

---

## 6. CE QUE LA CAMPAGNE N'AVAIT PAS MESURÉ : où vit la formule de style

L'épreuve le déclarait dans ses propres limites — « *l'effet sur les 12 553
prompts composés : non mesuré* ». Il l'est ici, en lecture seule, base en
`mode=ro`, aucune image ouverte, aucun modèle chargé.

### 6.1 Le champ que la consigne nommait n'atteint AUCUN prompt

```
plans composés ................................ 12 553
prompts contenant `format.animation_style` ........... 0
```

La cause est en clair dans le code, et elle est **voulue** :

```python
# backend/orchestrator.py
if animation_style and _style_deja_present(" | ".join(parts)):
    animation_style = ""
```

`_style_deja_present` (`backend/orchestrator.py`, jumelé dans
`backend/app.py`) rend `True` dès **deux** occurrences de
`("rainbow-saturated", "pixar/dreamworks", "never muted")`. Or le texte de
chaque plan porte « Pixar/DreamWorks » **deux fois à lui seul** — une dans la
tête, une dans la queue : le prompt composé en compte **3 à 8** (3 sur 5 638
plans, 4 sur 4 847, jusqu'à 8 sur 40). La condition est donc vraie **12 553
fois sur 12 553**, et la formule de la bible est effacée avant d'être ajoutée.

**Ce n'est pas un bug** : c'est le correctif du 2026-08-03, qui a supprimé le
champ d'arc-en-ciel obtenu à force de répéter le même terme. Il fait exactement
ce qu'il annonce. Mais sa conséquence n'avait jamais été comptée :
**`format.animation_style` est un champ mort pour la génération de plans.**

Les autres chemins où il pourrait vivre ont été vérifiés un par un :

| chemin | verdict |
|---|---|
| `app.py::_build_character_prompt` (les 8 fiches de personnage) | **mort aussi** — les 8 `visual_prompt` déclenchent `_style_deja_present` (2 ou 3 marqueurs chacun) |
| `agents/character_design.py`, `agents/livre.py` | **morts** — ce sont des prompts de LLM, et `LLM_MODE=off` |
| `engines/keyvisual.py::build_key_visual_prompt` | **vivant** — appendu sans condition. C'est la vignette d'épisode, jamais un plan. |
| `canon/episode_style_guide.py::build_default_style_guide` | valeur par défaut de `decor_style` ; `prompt_suffix` rend `""` tant qu'aucune charte n'est sauvegardée |

**Une phrase du dépôt est démentie par cette mesure, et elle est SIGNALÉE, pas
réécrite.** `CLAUDE.md` dit, à la section « Sources de vérité » : la direction
visuelle est « *portée par `bible["format"]["animation_style"]` (**injectée dans
tous les prompts vidéo**)* ». Elle est injectée dans **0 prompt sur 12 553**,
image comme vidéo. C'est cette phrase qui a désigné le champ à corriger, et
c'est elle qu'il faudrait corriger la première — mais `CLAUDE.md` porte les
consignes de l'utilisateur, et un agent ne le réécrit pas de sa propre
initiative. « En cas de conflit doc ↔ code, la constante Python fait foi sur le
document » (`docs/42 § 11.1`) : le code fait foi ici, et le document attend son
accord.

### 6.2 Ce qui atteint réellement le moteur, et d'où ça vient

Compté sur les 12 553 prompts composés avec les couches réelles de la
production :

| ce que la découverte met en cause | dans le prompt composé | **d'où ça vient** |
|---|---:|---|
| `storybook` | **12 553** | la **queue de style** du texte de chaque plan |
| `suited for very young children` | **12 553** | la même queue |
| `warm and rounded shapes` | **12 553** | **un littéral de `backend/orchestrator.py`** — `parts.append("Child-friendly, gentle and reassuring throughout, warm and rounded shapes.")`, 74 car. |
| `child-friendly` | **12 553** | le même littéral |
| `3D Pixar/DreamWorks-style CGI render, ` (tête, 38 car.) | **12 553** | le texte de chaque plan |
| `Pixar/DreamWorks`, toutes formes | **12 553** | plan + `direction_art` de **72 épisodes sur 72** + `chara_design` de **64** |
| `rainbow-saturated` | **6 196** | `chara_design` (54 épisodes), `direction_art` (1) |
| `format.animation_style` | **0** | — |

La tête est exacte sur **12 553 / 12 553**. La queue, recomptée ici depuis son
premier mot (« *Bright* ») jusqu'à la fin du texte, vaut **exactement 200
caractères sur 12 487 plans** ; les **66 autres** portent la même queue suivie
d'une phrase de plus (64 variantes distinctes, de 249 à 274 car.). « storybook »
est présent **exactement une fois** sur les 12 553.

**L'épreuve annonçait « 199 car. » : le nombre juste est 200** (201 avec
l'espace qui la précède). L'écart d'un caractère ne change aucune de ses
conclusions — son découpage se fait sur la chaîne, pas sur sa longueur — mais un
nombre faux se corrige là où on le lit.

**Les trois mots que la découverte accuse — « storybook », « warm rounded
shapes », « suited for very young children » — arrivent au moteur sur 100 % des
plans, par trois portes, et aucune des trois n'est le champ du canon que la
consigne nommait.** Deux sont du texte d'auteur ; la troisième est un littéral
de code, sur 12 553 plans, jamais éprouvé isolément.

### 6.3 La bible ATTEINT bien le moteur — par un autre champ, et il porte une négation

`backend/data/series_bible.json` n'est pas un fichier mort. Son champ
`secondary_characters` (20 fiches) est injecté par la couche « Canon
personnages secondaires (bible) » de `_build_video_prompt`. Mesuré :
**4 129 prompts composés portent « photorealistic », sur 43 épisodes** — et
**3 932 d'entre eux le reçoivent de cette couche-là** (les autres viennent de
`chara_design`). Or :

```
secondary_characters : 20/20 portent « never photorealistic, never muted or desaturated »
                       20/20 portent une négation (backend.canon.blocs::negations_dans)
characters           :  4/8 portent une négation
```

Le fichier et la copie en base sont **identiques à l'empreinte près**
(`ca92a100c350294b`) : ce n'est pas un défaut de rafraîchissement, c'est le
contenu lui-même. `docs/91` l'avait nommé — « *la moitié du travail restant sur
la négation tient dans UNE formule, présente dans 20 des 20 fiches
secondaires* » — sans que le lien soit fait avec la formule de style : **c'est
la même formule, dans le même fichier, à quelques lignes du champ qu'on voulait
corriger.**

**Le seul champ de `series_bible.json` qui n'arrive jamais au moteur est celui
que la consigne désignait comme « la seule source ».**

---

## 7. La portée, mesurée des deux côtés

Simulation en mémoire — **aucune écriture**, ni la bible ni les storyboards du
dépôt ne sont touchés. Les deux passes (image et vidéo) sont mesurées chacune
sur son budget (`PROMPT_LENGTH_WARN_CHARS` = 11 000, `…_VIDEO` = 13 000),
jamais fondues.

### 7.1 Si F7 était posée dans `format.animation_style`

| | |
|---|---:|
| prompts image qui changent | **0 / 12 553** |
| prompts vidéo qui changent | **0 / 12 553** |
| variation de longueur, totale | **0 caractère** |
| hors budget image, avant → après | **1 086 → 1 086** |
| hors budget vidéo, avant → après | **923 → 923** |
| plans qui franchissent / quittent le budget | **0 / 0** |

Les deux nombres de départ sont exactement ceux de `docs/91` — la mesure se
raccorde à l'ancre existante.

### 7.2 Si la tête et la queue étaient remplacées par F7 dans le texte des plans

C'est le levier que l'épreuve a réellement actionné. **Il n'est pas posé** ; il
est chiffré pour que la décision soit possible.

| | |
|---|---:|
| plans où la découpe est mécaniquement possible | **12 553 / 12 553** |
| prompts image qui changent | **12 553** |
| variation de longueur, totale | **−1 291 349 caractères** |
| variation par plan : médiane / maximum / minimum | **−102 / −102 / −3 229** |
| hors budget image, avant → après | **1 086 → 1 042** (**44 quittent, 0 entrent**) |
| hors budget vidéo, avant → après | **923 → 881** (**42 quittent, 0 entrent**) |
| négation introduite par F7 | **0** (`blocs::negations_dans` ET `quality/garde_negation.py`) |
| mot de lieu dans une formule de portée SÉRIE | **0** (`blocs::lieu_dans` — la règle qui aurait tué « turquoise lagoon ») |

**Et un effet de bord, petit mais réel : 3 plans sur 12 553.**

| plan | distribution AVANT | distribution APRÈS |
|---|---|---|
| `ep27/s8_sh4` | Dodoli, Ti-Jacques, Zaza — **3** | Dodoli — **1** |
| `ep51/s10_sh6` | Dodoli, Ti-Jacques, Zaza — **3** | Dodoli, Ti-Jacques — **2** |
| `ep52/s11_sh7` | Dodoli, Ti-Jacques, Zaza, Gros-Louis — **4** | Dodoli, Ti-Jacques — **2** |

La cause est nommée par le code lui-même : `_detect_shot_character_ids` et
`_classer_par_pertinence` lisent `prompt_auteur`, **c'est-à-dire le
`full_text_prompt` entier, queue de style comprise**, et le commentaire en
place avertit déjà que les clauses ajoutées « *nomment des matières que
`_classer_par_pertinence` lit comme des indices d'espèce* ». La garde a été
posée pour l'enrichissement ; **la tête et la queue de style, ajoutées
mécaniquement, y échappent**. Sur ces trois plans, retirer la queue fait perdre
une à deux fiches de personnage et fait écrire « exactly 1 » là où le plan dit
« all three ».

**Ce n'est pas une raison de ne pas le faire — c'est une raison de le mesurer
plan par plan si on le fait.** 3 sur 12 553, tous nommés ici.

---

## 8. LE REFUS : ce qui n'est pas posé, et pourquoi

**Aucune formule n'est écrite au canon.** Trois raisons, dans l'ordre de force.

1. **L'endroit nommé est vide de conséquence — sauf là où personne n'a
   mesuré.** Écrire F7 dans `format.animation_style` change 0 prompt sur
   12 553 (§ 7.1). Le faire, puis annoncer « la formule est au canon », serait
   donner à un geste sans effet l'apparence d'une correction — la faute exacte
   que ce dépôt s'interdit depuis « 288 images conformes » (`docs/68`) et « non
   mesuré n'est jamais conforme » (`docs/32`). **Et « sans effet » n'est pas
   « sans risque »** : ce champ est le seul que `keyvisual.py` appende **sans
   condition**, et il alimente aussi le `decor_style` par défaut des chartes
   d'épisode et les 72 bibles de production. Le changer modifierait donc **les
   72 vignettes d'épisode** — un format 16:9 avec personnages que **pas un des
   18 rendus n'a éprouvé**. Le seul endroit où le geste aurait un effet est
   précisément celui où l'épreuve ne dit rien.
2. **L'endroit qui a de la conséquence est du texte d'auteur.** Les 12 553
   têtes et queues sont servies en `manual_override`. « Un passage qui porte
   une intention d'auteur ne se touche pas » — et trois documents d'affilée ont
   refusé une réécriture de masse, avec raison. Le quatrième ne la fera pas
   davantage.
3. **Ce qui reste — le littéral de `orchestrator.py` — n'a pas été éprouvé.**
   `"Child-friendly, gentle and reassuring throughout, warm and rounded
   shapes."` est **le seul porteur du vocabulaire mis en cause qui soit du
   CODE**, sur 12 553 plans sur 12 553. Il serait modifiable sans toucher une
   ligne d'auteur. Mais **l'épreuve ne l'a pas isolé** : ses 18 rendus le
   portaient du côté « actuelle » et ne le portaient pas du côté F7, mélangé au
   reste. On ne sait donc pas ce qu'il fait **seul**. Le changer sur cette base
   serait adopter par déduction ce qu'on avait promis de trancher par mesure.

À quoi s'ajoute que **l'épreuve elle-même conclut « ADOPTABLE SOUS
CONDITION »**, et que la consigne dit, pour ce cas : *ne pose rien*. Sur les
cinq plans, F7 n'a fait apparaître le lieu réunionnais sur **aucun** (§ 4.1) ;
elle a retiré des intrus et rehaussé le contraste. C'est un gain réel. Ce n'est
pas « quelque chose de parfait », et le présenter comme tel serait le seul vrai
manquement possible ici.

---

## 9. Ce qu'il faudrait pour trancher

Par ordre de rendement.

1. **Une épreuve en COMPOSITION, pas en texte isolé.** Rendre les mêmes plans
   avec `orchestrator._build_video_prompt` réel — socle world_bible, fiches
   figées, direction_art, clause de cohésion, littéral final — dans deux
   variantes : témoin, et littéral final neutralisé. **Une variable, une
   seule.** C'est la seule mesure qui dise ce que le littéral de code fait par
   lui-même, et c'est le seul levier qu'un agent puisse actionner sans toucher
   au texte de l'utilisateur.
2. **Le plan à personnage, avec son ancre.** Les 18 rendus sont passés par le
   workflow texte→image. En production, un plan à personnage est ancré
   (`qwen-image-edit` + fiche). **P2 (« nul, les deux échouent ») n'a donc
   éprouvé que la moitié du dispositif** — et l'ancre est justement ce qui
   porte l'identité.
3. **Une décision de l'utilisateur sur les 12 553 têtes et queues.** Sont-elles
   du contenu d'auteur, ou un gabarit ajouté mécaniquement ? Elles sont
   **identiques au caractère près sur 12 553 plans sur 12 553**, ce qui plaide
   pour le gabarit — mais **c'est à lui de le dire**, pas à un agent de le
   déduire. Coût et gain sont au § 7.2 ; le gain principal est **44 plans qui
   quittent le budget de l'encodeur**, et 0 qui y entrent.
4. **La négation des 20 fiches secondaires de la bible** (§ 6.3) : 3 932
   prompts, la moitié du travail que `docs/91` déclare restant sur la négation,
   et **la même formule que celle qu'on cherchait à corriger**. Corriger *cela*
   dans `series_bible.json` aurait un effet mesurable — au contraire de
   `format.animation_style`.
5. **Le trou de texte de 3 plans** (`s5_sh17`, `s8_sh17`, `s10_sh14`) :
   l'anaphore « the same skin » ne dit rien au moteur. Se **signale**, ne se
   réécrit pas.
6. **`_style_deja_present` mérite d'être relu.** Il fait aujourd'hui taire un
   champ de canon sur 100 % des plans, en silence. Que ce soit correct ne
   dispense pas de le **dire** : ni le studio, ni le pré-vol, ni A1 ne
   signalent qu'un champ de la bible n'est jamais servi.

---

## 10. Ce qui reste imparfait — dit, pas enjolivé

- **Aucun des 18 rendus n'a été vu par l'utilisateur.** Deux agents les ont
  regardés ; aucun œil humain, aucun `VerdictHumain` signé.
- **Aucun instrument du dépôt n'a tourné dessus** : ni `intrusion`, ni
  `doublons`, ni l'identité DINOv2, ni `conformite_semantique`. Les « 0 intrus »
  sont des lectures à l'œil, pas des mesures.
- **Les mesures de saturation n'ont aucun seuil calibré.** Elles décrivent ;
  elles ne tranchent pas.
- **Toutes les preuves de la campagne sont hors git** : `exports/` ne se commite
  jamais. Les 18 rendus, les 4 recettes et les 6 montages existent sur le disque
  de l'utilisateur et **nulle part ailleurs** — « un travail qui n'est pas dans
  git n'existe pas » vaut aussi pour celui-ci. Ce document est la seule trace
  versionnée de la campagne.
- **La recette des huit déclare elle-même une réserve sur l'accord de
  génération** : « *je n'ai pas vu les mots de l'utilisateur lui-même* ». Elle
  est reprise ici plutôt que tue.
- **Le lieu n'est toujours pas rendu.** C'est le point dur : F7 améliore les
  intrus et le contraste, **et le tamarin des hauts, la Roche Écrite et la lave
  refroidie manquent des deux côtés, sur cinq plans sur cinq.** La cause mesurée
  est le **texte** des plans, et c'est là qu'est le vrai chantier.

---

## 11. Vérifications de non-régression

| contrôle | résultat |
|---|---|
| `pytest -q` | **3 697 passés, 3 sautés, 0 échec** (12 min 16 s) — la référence de `docs/95`, au test près |
| `ruff check .` | **All checks passed!** |
| `etat_des_prompts.py --comparer` | **aucun écart** sur les deux portées — rien n'a bougé, et c'est le but |
| `audit_documentaire` (A1) | **44 constats**, tous préexistants — aucun neuf imputable à ce document ; les 4 `docs/NN`, les 12 fichiers et les 12 symboles ou constantes qu'il cite ont été vérifiés un par un |
| ancre de `mesure_de_reference_prompts.json` | **intacte** : 0 fichier de composition modifié depuis elle, critères identiques, storyboards identiques — **rien à ré-ancrer**, puisque rien n'a bougé |
| `series_bible.json` | **non modifié** (8 personnages, 20 secondaires, accents intacts) |
| `backend/canon/storyboard.py` | **non modifié** |
| `backend/data/storyboards/*.json` | **non modifiés** (72 fichiers) |
| écritures en base | **aucune** — toutes les lectures en `mode=ro` |
| images générées | **aucune** |

---

## 12. Traces laissées

Deux, et les voici. **Ce document et sa ligne d'index**, d'une part. Et **7
lignes `audit_documentaire` dans `studio_diagnostics.jsonl`**, d'autre part —
écrites par la vérification A1 du § 11, qui journalise ses familles de constats
à chaque passe. Elles ne portent aucun constat imputable à ce document.

Les mesures des § 6 et § 7, elles, ont tourné en lecture seule depuis le
répertoire de travail temporaire ; elles n'ont écrit ni dans le dépôt, ni dans
`exports/`, ni dans le journal.

Les fichiers de la campagne (`exports/dodoli/_revues/style_*.png`,
`formule_*.png`, `style_recette.json`, `formule_recette*.json`,
`formule_verdict.json`, `formule_mesures_descriptives.json`) préexistent à ce
document ; ils sont nommés ici pour être retrouvables, et **ils ne sont pas
suivis par git**.
