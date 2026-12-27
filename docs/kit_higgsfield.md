# Kit Higgsfield — de zéro à l'épisode publié

Faits vérifiés sur les pages officielles le 26/12/2026 ; prix et modèles changent vite, relis-les dans l'outil avant
de payer. **Rien n'a été testé avec un compte : aucun crédit dépensé.** Les règles de prompt viennent de deux
sources, citées dans `docs/heritage.md` : ce que l'ancien projet a mesuré sur ses propres rendus, et les guides de
Higgsfield.

## 0. Avant d'envoyer quoi que ce soit

- **Dépôt privé.** Il contient tes scripts, ton canon et tes personnages.
- **Entraînement.** Les conditions de Higgsfield (version du 16/12/2026, §4.4, relues le 26/12/2026) lui permettent
  d'entraîner ses modèles sur tes contenus, tes entrées et tes créations, sauf contrat Enterprise. Cela ne s'arrête,
  pour l'avenir, qu'en supprimant le contenu ou le compte ; ce qui a déjà servi ne se retire pas.
- **Ce qui part chez Higgsfield** : le texte de chaque prompt et chaque fichier joint (images officielles, planches,
  voix d'un comédien), dès une simple estimation de coût (§2). `higgsfield upload` n'a que `create` et `list` : rien
  pour retirer un fichier envoyé.
- **Abonnement au mois**, pas à l'année, tant que le pilote n'a pas prouvé le coût par minute.

## 1. Installation

**Dans Claude** : Paramètres → Connecteurs → « Add custom connector », coller l'URL, puis autoriser le compte.

```
https://mcp.higgsfield.ai/mcp
```

Ce qui se génère par le connecteur ou sur le site ne passe pas par `outils/rendu.py` : ni accord contrôlé, ni porte,
ni registre. Un plan fait là-bas s'inscrit ensuite avec `noter --fichier` (§6).

**Dans un terminal (Claude Code)** :

```bash
npm install -g @higgsfield/cli          # version relue : 1.2.5
higgsfield auth login
higgsfield account status               # formule et solde
higgsfield workspace list               # espaces de facturation ; puis workspace status, workspace set <id>
higgsfield model list                   # identifiants ouverts à ton compte
higgsfield model get seedance_2_5
higgsfield model get nano_banana_flash
```

Relu le 26/12/2026 dans l'aide de la commande 1.2.5 et sur les pages officielles (sources : `docs/phase0_audit.md` §4) :

- **Connexion par navigateur seulement.** `auth login` ouvre une page de connexion et attend son retour sur la machine
  même (option `--port`). Aucune clé d'API. Le jeton est de courte durée : relancer `higgsfield auth login` quand il
  expire. La commande doit donc tourner là où tu as un navigateur ; une séance distante sans navigateur ne peut pas
  se connecter telle quelle (déduit de la documentation, non essayé).
- **Abonnement payant requis**, pour la commande comme pour le connecteur.
- **Espace de facturation.** Les envois sont débités sur l'espace choisi (`higgsfield workspace status`,
  `workspace set <id>`). `rendu.py` ne lit ni l'espace ni le solde : lis-les avant de donner un accord.
- **`--wait` attend 10 minutes par défaut**, et un rendu peut durer plus ; le travail continue alors chez Higgsfield.
  `rendu.py` passe `--wait-timeout 30m` (réglable : `--attente`) et écrit sa ligne avant l'envoi (§6).
- **`generate cost` téléverse les fichiers locaux** qu'on lui joint (« Local file paths are auto-uploaded ») : une
  estimation n'est gratuite qu'en crédits (§2).
- **`npx skills add higgsfield-ai/skills` est retirée de ce bloc** : elle installe chez l'agent une consigne qui lui
  fait lancer `higgsfield generate create` lui-même, sans estimation de coût et hors de `rendu.py` (accord, porte,
  registre).

`model get` affiche les réglages réellement acceptés par ton compte. Avant le premier envoi payant, y vérifier les
cinq points dont dépend `outils/rendu.py` :

1. le mode `omni_reference` (et `t2v` pour un plan sans image) : documenté pour `seedance_2_5` ;
2. l'option `generate_audio` : documentée pour `seedance_2_5` ;
3. le nombre d'images de référence admises : le pilote en joint 4 au plus aujourd'hui (EP01_007), 5 si toutes les
   planches sont adoptées, 6 avec une image `STYLE` ;
4. le droit de joindre une image de départ **en plus** des références : non documenté, à lire dans `model get` ;
5. la longueur de prompt admise : non documentée, à lire dans `model get`. Le plus long du pilote part aujourd'hui à
   1 297 caractères (EP01_007), 1 392 si toutes les planches et `STYLE` sont adoptées ; `verif.py` bloque au-delà de
   1 400 (`canon/serie.json`).

Sont aussi écrits en dur dans `rendu.py`, sans être décrits par l'aide de la commande : `--aspect_ratio 16:9`,
`--duration` (8 à 15), `--resolution` (720p pour un plan, 2k pour une image), plusieurs `--image-references`. Pour les
planches et les images clés, lire de même `model get nano_banana_flash`. Un écart se corrige dans `rendu.py` avant de
dépenser. Aucun réglage de graine n'est documenté pour la vidéo : deux prises du même prompt diffèrent, et la colonne
`graine` du registre reste vide.

## 2. Modèles

Lus le 26/12/2026. Prix du site pour un clip avec son et sans référence ; couper le son ne change pas le coût, et
l'effet des références sur le coût n'est pas publié : seul `generate cost` le dit.

| Modèle | Identifiant pour la commande | Durée par clip | Résolution | Références | Crédits (10 s) |
|---|---|---|---|---|---|
| Seedance 2.6 | non publié : `higgsfield model list` | 4–30 s | 720p, 1080p, 4K ; pas de brouillon | 50 (30 images, 10 vidéos, 10 sons) | 80 (720p), 180 (1080p), 320 (4K) |
| Seedance 2.6 Flash | non publié : `model list` | 4–30 s | 720p, 1080p | 20 (10 images, 5 vidéos, 5 sons) | 30 (720p), 60 (1080p) |
| Seedance 2.5 | `seedance_2_5` | 4–30 s | 480p, 720p, 1080p par la commande | 50 sur le site ; par la commande : `model get` | 30 (480p), 70 (720p), 160 (1080p) |
| Kling 4.0 | non publié : `model list` | 3–30 s | 720p, 1080p ; 4K selon le centre d'aide | 10 images, 5 vidéos | chiffres contradictoires dans le billet officiel : à lire dans l'outil |
| Kling 4.5 Preview | non publié : `model list` | 3–45 s | brouillon 480p ou 1080p, pas de 720p | 10 images (blog du 14/12) ou 6 (journal du 17/12) | 10 (480p), 25 (1080p) : prix remisés jusqu'au 03/01/2027 |

Images (planches, images clés) : `nano_banana_flash` est l'identifiant de **Nano Banana 2** (résolutions `1k`, `2k`,
`4k` ; coût par image non publié, à lire dans `generate cost`). `nano_banana_2`, que cite l'aide de la commande, est
un alias de **Nano Banana Pro**, pas de Nano Banana 2.

Les blocs du pilote durent 8 à 15 s : tous ces modèles les acceptent. Seedance 2.5 demande la formule Plus ou
supérieure. `rendu.py` envoie les réglages documentés pour `seedance_2_5` (`--mode omni_reference` ou `t2v`,
`--generate_audio false`) ; rien ne dit qu'un autre modèle les accepte : lire son `model get` avant de passer
`--modele`.

**Une prise complète du pilote (1200 s)** : 9 600 crédits en 2.6 720p, 21 600 en 2.6 1080p, 8 400 en 2.5 720p,
19 200 en 2.5 1080p. Compter plusieurs prises. Le plus gros forfait individuel donne 9 000 crédits par mois, sans
report : une série hebdomadaire ne tient pas dans un forfait individuel (voir `rapport_refonte.md`). Des packs de
crédits, valables 90 jours, s'achètent avec un abonnement actif ; leur prix n'est pas public (onglet « Top-up
Credits » du compte).

Forfaits au mois (page des tarifs du 26/12/2026 ; dollars, clients des États-Unis, hors taxes) : Starter 270 crédits,
19 $ ; Plus 1 200 crédits, 47 $ le premier mois puis 59 $ ; Ultra 3 000, 79 $ puis 129 $ ; Ultra 6 000, 150 $ puis
250 $ ; Ultra 9 000, 225 $ puis 375 $. Le prix de ta région, les taxes et le prix du premier mois le jour de l'achat
se lisent sur le site, connecté.

**Essais moins chers** (à décider par toi : c'est un autre réglage, donc un autre accord) : Seedance 2.5 en 480p coûte
3 crédits par seconde, soit 276 crédits pour les 92 s du test au lieu de 644 ; `--resolution 480p` passe tel quel.
Un brouillon 480p juge la composition, pas la définition. Aussi à 3 crédits par seconde : Seedance 2.6 Flash en 720p
(10 images au plus, et c'est un autre modèle que 2.6).

**Estimer le coût avant tout envoi** : `python outils/rendu.py voir --bloc ID --cout` (et `cle --bloc ID --cout`,
`planche --element X --cout`) appelle `higgsfield generate cost`, qui rend l'estimation sans rien générer ni débiter.
Mais il **téléverse les fichiers joints** du plan (images de référence, voix, image de départ), et le texte du prompt
part aussi : l'outil l'annonce, liste les fichiers et refuse sans `--accord`. Sans fichier joint (EP01_001, une
planche d'accessoire), l'estimation est libre. Le coût lu est gardé dans `production/ep01/envois/estimations.txt`
(planches : `production/elements/planches/essais/envois/estimations.txt`). Sur le site, lire le bouton « Generate ».

## 3. Ce qu'un prompt contient, et pourquoi

Le prompt se compose tout seul (`outils/composition.py`) à partir de `decoupage.txt` et du canon. Sa forme suit le
guide Seedance de Higgsfield : un seul bloc de texte, à sections nommées.

```
GLOBAL STYLE: … CHARACTERS: @Image 1 is Ti-Jacques, the small round baby chameleon… Identity locked to each
reference, ignore the reference backdrop. Characters present in frame: Ti-Jacques, exactly 1, the complete cast of
this shot. PROPS: … LOCATION: … SHOT 1, single continuous shot, 8 s: Wide shot, static. … LIGHTING: dawn, low
golden sun from the right, long soft shadows. SPEECH: At 0.6s Ti-Jacques says in French: “…” Clean unmarked frame.
```

| Règle | D'où elle vient |
|---|---|
| Style court, sans mot du public (« preschool »), sans « toy », « storybook » ni lieu | Ta campagne du 21/08/2026 : ces mots deviennent des sujets (confiserie, enfants humains dans l'image). Formule F7 gardée, moins les noms de studios |
| Aucun nom de studio | Higgsfield rejette les marques (statut `ip_detected`). La formule d'origine reste dans `canon/serie.json` |
| Un personnage joint en image n'est pas redécrit : une étiquette courte | Higgsfield : « don't redescribe the input ». Aperçu (`plans_et_prompts.md`) : prompt médian 824 caractères contre 1 080 ; le plus long : 1 192 contre 1 930. Tel qu'il part, images nommées : 899 et 1 297 (§1) |
| « ignore the reference backdrop » | Tes 8 images officielles ont un décor ; l'ancien moteur le recopiait |
| La liste des présents se ferme par un compte (« exactly 2 ») | « the three characters » avait donné deux enfants humains ; un compte se dessine, une interdiction non |
| Un plan sans personnage ne nomme aucun être | « no character yet » avait fait apparaître une créature |
| Les tailles se disent en mots (« Ti-Jacques two thirds ») | Choix de cette base, non mesuré : à éprouver sur EP01_027. Les tailles viennent de `canon/personnages.json` |
| Cadrage serré : le sol proche ; cadrage large : le panorama | Le décor écrit dans le prompt remplaçait le plan (dix tirages, dix échecs) |
| Une seule lumière : heure, direction, ombres | Un prompt qui disait le matin et la nuit rendait les deux, dans l'ordre |
| Ti-Jacques n'a qu'une couleur par plan | Quatre couleurs offertes, une tirée au sort : bleu, vert, bleu dans une même scène |
| Un bloc = un plan continu, une action | Coupures internes ; Higgsfield : « one main action per beat » |
| La ligne de caméra ne dit que le cadre et son mouvement : ni lumière, ni second cadrage, ni action, ni sujet, ni lieu | « close-up, then insert » demande une coupure ; « golden hour » ajoute une deuxième lumière. `verif.py` bloque tout mot hors de son vocabulaire de caméra |
| La réplique est datée (« At 0.6s … says ») | Le bec se refermait après 1,2 s sur une réplique de 4 s quand le prompt ne disait rien |
| Ni négation, ni comparaison (« like a… », « as a… »), ni mot lu de travers (rempart, cirque, piton, îlet, case, fanjan, tamarin), ni mot qui fait écrire (« credits », « caption », « logo ») | `outils/verif.py` bloque ; les listes sont dans `canon/serie.json` |

Higgsfield décrit deux formes : les sections nommées de son guide Seedance 2.5, retenues ici (le style en tête, comme
dans ta formule F7), et l'ordre court de son centre d'aide (sujet et action, puis lieu et lumière, puis caméra, puis
style). Si les plans suivent mal l'action au test GO / NO-GO, c'est la première chose à essayer : une seule
fonction à changer, `composer` dans `outils/composition.py`, avec ton accord.

Écrire un bloc dans `decoupage.txt` :

- nommer le **sol** sous le sujet, et l'**espèce** quand une partie du corps remplit le cadre ;
- donner au vent, à la chaleur ou à un **son** sa **conséquence visible** : l'herbe se couche, l'œuf pulse deux
  fois. Le son du modèle est coupé, et un « hum » écrit dans l'action peut devenir des notes dessinées ;
- écrire une action qui **se lit seule** : le modèle ne voit pas le bloc d'avant (« with each clump », « the
  sound » ne lui disent rien) ;
- un détail écrit dans la phrase du plan pèse ; une liste ajoutée derrière est illustrée telle quelle.

## 4. Références : planches et images clés

Le modèle ne connaît pas Dodoli : il le dessine d'après les **images jointes**. `outils/rendu.py` les joint tout
seul (personnages, accessoires, décor), les nomme dans le prompt, et prend pour chacun
`production/elements/planches/<Element>.png` si tu en as adopté une, sinon l'image officielle.

**Tes 8 images officielles ont toutes un décor** (palmiers et mer derrière Mano, jungle derrière Ti-Jacques, jardin
derrière Dodoli). Une **planche** montre le même personnage, en entier, sur fond neutre. À préparer pour le pilote :

1. Accessoires : `OeufDore`, `Eclats`, `PocheFeuille`, `Goyave` (l'œuf revient dans 16 plans : sans planche, il change).
2. Personnages : `TiJacques`, `Mano`, `GrosLouis` (leur image porte en plus un défaut), puis `Dodoli`, `ChokaAgave`.
3. Décors `L01` à `L12` : facultatifs. Utiles quand une scène a beaucoup de plans ; `--sans-decor` les écarte.
4. Facultatif : `STYLE.png`, une image validée qui donne le rendu de la série ; elle est jointe à tous les plans.

```bash
python outils/rendu.py planche --element TiJacques                                  # affiche le prompt, n'envoie rien
python outils/rendu.py planche --element TiJacques --cout --accord "Jasmine, estimation planche TiJacques"
python outils/rendu.py planche --element TiJacques --accord "Jasmine, planche TiJacques"       # payant
python outils/rendu.py noter --image TiJacques_v1.png --credits N                   # les crédits lus dans Higgsfield
```

L'essai arrive dans `production/elements/planches/essais/`. Tu le regardes ; s'il est bon, tu le copies en
`production/elements/planches/TiJacques.png`. À vérifier : `production/elements/references/A_LIRE.txt`.

**Une image payée suit le chemin d'un plan** (planche comme image clé) :

- `--cout` donne l'estimation ; elle téléverse l'image jointe, donc demande `--accord` (§2). Une planche d'accessoire
  ou de décor, sans image jointe, s'estime librement.
- L'envoi demande `--accord`, et l'accord ne doit pas nommer un autre bloc. Il est refusé tant qu'un plan attend un
  regard ou qu'un envoi est sans résultat.
- La ligne s'écrit **avant** l'envoi, avec le prompt exact, les images jointes, le modèle et la résolution :
  `production/elements/planches/essais/journal.csv` pour une planche, `production/ep01/images_cles.csv` pour une
  image clé. Sans résultat : `rendu.py reprendre --image <fichier>`, jamais un second envoi (§6).
- Trois essais par sujet (un élément, un bloc). Le quatrième demande `--encore`, sur ta décision.
- `nano_banana_flash` en `2k` par défaut ; `--modele` et `--resolution` sont transmis et inscrits.
- La machine vérifie seulement que l'image s'ouvre et qu'elle est en 16:9. L'outil ne déclare jamais une image
  bonne : tu adoptes une planche en la copiant, tu approuves une image clé en la donnant à `--image-debut`. Un
  défaut se note : `noter --image <fichier> --verdict NON_CONFORME --cause "…"`.
- **Une image reçue ne ferme pas la porte** : la suivante peut partir sans que personne l'ait regardée. La regarder
  avant d'en demander une autre reste la règle (un rendu à la fois).
- `verif.py --publication` refuse tant qu'une image payée n'a pas ses crédits notés.

**Une planche redessine le personnage : si elle le déforme, garde l'image officielle.** L'ancien projet avait écarté
le détourage des fiches parce qu'il coûtait l'identité ; ici c'est ton œil qui tranche, planche par planche.

**L'image clé** (`rendu.py cle --bloc …`) est une image fixe du plan, faite avec les mêmes références. Elle coûte bien
moins qu'une vidéo, et c'était le remède le mieux mesuré de l'ancien projet : 4 plans sur 6 passés de faux à justes
en partant d'une image de scène, sans toucher au prompt. Si elle est bonne :
`rendu.py lancer --bloc … --image-debut <chemin>` ; le prompt ne décrit alors plus que le mouvement.

**Sur le site** (higgsfield.ai), l'équivalent d'une planche s'appelle un **Element** : on l'enregistre une fois, puis
on tape `@` sous le champ du prompt ; le connecteur les utilise aussi, en les nommant. La commande du terminal n'a
pas d'Elements : elle prend des images. Un plan fait sur le site s'inscrit avec `rendu.py noter --fichier` (§6).
**Soul ID** : ne pas l'utiliser ici. C'est un choix de cette base, pas une interdiction du service : Higgsfield le
décrit pour les photos d'une personne et le conseille aussi pour un personnage inventé ; il sert ses modèles d'image
Soul, pas Seedance, et rien d'officiel ne porte sur des animaux de dessin animé.

## 5. Test GO / NO-GO (porte avant toute production)

8 blocs, 92 s, les 5 personnages du pilote.

| Bloc | Ce qu'il teste |
|---|---|
| EP01_002 | Ti-Jacques, changement de couleur |
| EP01_004 | Gros plan, queue qui rattrape l'œuf |
| EP01_011 | Choka & Agave : exactement deux oiseaux, trois répliques |
| EP01_027 | Dodoli et Ti-Jacques, tailles relatives |
| EP01_028 | Gros plan sur Dodoli, spirale du torse ; plan voisin du précédent |
| EP01_083 | 15 secondes, spirale et éclats, identité de Dodoli |
| EP01_085 | Mano, casquette canon et ailes dégradées |
| EP01_099 | Gros-Louis au loin, de nuit |

Dans cet ordre, du moins cher au plus cher, **une seule chose changée à la fois** :

1. **Images clés des 8 blocs.** Sur EP01_002, deux fois : avec l'image officielle, puis avec la planche. Le décor de
   l'image officielle est-il recopié ? La planche garde-t-elle le personnage ?
2. **Vidéos.** Une prise coûte 644 crédits en 2.5 720p (736 en 2.6 720p, 1 656 en 2.6 1080p ; 276 en 2.5 480p,
   §2), aux prix publiés sans référence : le coût réel se lit avec `--cout`. Regarder EP01_027 et EP01_028 l'un
   après l'autre : même lieu, même lumière ? Sinon, faire la planche du décor `L02` et rejouer.
3. **Bouches**, sur EP01_011 : le bec bouge-t-il au moment écrit ? Sinon, essayer `--audio voix.wav` (§6).
4. **Image de départ**, sur EP01_027 : avec les personnages joints, puis `--sans-fiches`. L'ancien moteur fabriquait
   des chimères quand on empilait les fiches sur une image de départ.
5. **Tenue dans la durée**, sur EP01_083 : regarder entre 5 et 8 s (là où Higgsfield situe la plupart des défauts)
   et la dernière seconde (le personnage qui s'évapore). Si un plan long lâche, le couper en deux blocs dont le
   second commence par `+` (§6). Couper un bloc décale les identifiants suivants : `construire.py` refuse dès qu'un
   plan déjà rendu changerait ainsi de bloc, et dit quoi faire (la coupe se décide avec toi).
6. **Définition finale**, sur un plan validé : génération 1080p contre plan 720p agrandi.

**GO** si 7 blocs sur 8 sont conformes en 3 prises au plus, et si Dodoli reste reconnaissable partout.
Sinon : corriger références, découpage ou modèle, sans lancer la suite.

À fixer par toi avant la phase 2 (audit, C-06) : chaque essai compte. L'outil arrête un bloc à trois prises et un
sujet à trois essais d'image ; les comparaisons des étapes 1 à 6 en demandent davantage sur certains blocs (donc
`--encore`, sur ta décision) et coûtent plus qu'« une prise ». « Conforme » veut dire signé par toi, dans ton
terminal : il faut donc que tu aies les clips sous les yeux (`media/` est hors git).

## 6. Boucle de production

```bash
python outils/rendu.py voir --bloc EP01_002                                           # gratuit, n'envoie rien
python outils/rendu.py voir --bloc EP01_002 --cout --accord "Jasmine, estimation EP01_002"   # téléverse l'image jointe
python outils/rendu.py lancer --bloc EP01_002 --accord "Jasmine, EP01_002"            # payant : CE plan
python outils/rendu.py noter --bloc EP01_002 --rien-a-redire                          # l'agent, après avoir regardé
python outils/rendu.py noter --bloc EP01_002 --verdict CONFORME --par Kamil --credits 56     # toi, dans ton terminal
```

1. `voir` : le plan, ses images jointes, ses réglages, son prompt. Sans `--bloc`, c'est le premier bloc ni retenu
   ni en quarantaine. `--cout` ajoute l'estimation de Higgsfield (§2).
2. `lancer` : nomme toujours le bloc (`--bloc`), sinon c'est ce premier bloc qui part. Il refuse sans `--accord`, si
   l'accord nomme un autre bloc que celui qui partirait, tant qu'un envoi est sans résultat ou qu'un plan attend un
   regard, après trois prises, pour un personnage sans image, et pour une suite `+` sans son image de départ. Tout
   ce qui peut refuser refuse **avant** l'envoi. Puis il écrit la ligne au registre (`suivi` : « envoyé, résultat
   attendu », avec la date, le prompt exact et les images jointes), envoie, range le plan dans `media/ep01/clips/`,
   **le mesure** et complète la ligne. La réponse brute de la commande reste dans `production/ep01/envois/`.
3. **La machine** (ffmpeg seul) dit `ok`, `défaut : …` (fichier illisible, trop court) ou `à vérifier : coupure
   probable à 3,1 s`. Elle pose trois images du clip dans `media/ep01/controle/` : début, milieu, fin.
4. **L'agent** ouvre ces trois images en grand et répond, dans cet ordre : combien d'êtres vivants, lesquels ; dedans
   ou dehors, où ; chaque personnage ressemble-t-il à sa référence ; y a-t-il quelque chose que le plan ne demande
   pas ; la troisième image montre-t-elle encore le personnage, au même endroit, à la même heure. Un défaut nommé :
   `--verdict NON_CONFORME --cause "…"`. Rien, et la machine dit `ok` : `--rien-a-redire`. Un doute : `NON_MESURE`.
   Hors d'un lot signé, `--rien-a-redire` ne rouvre pas la porte : elle attend ton regard, ou un défaut nommé.
5. **Toi** : `CONFORME` se tape dans ton propre terminal. L'outil refuse une signature qui ne vient pas d'un
   terminal, ou sous un nom de machine : ce verrou arrête une erreur, il ne résiste pas à un agent décidé. Ce qui
   tient, c'est la règle 3 de `CLAUDE.md`, absolue pour l'agent ; une signature au registre n'est pas une preuve.
6. **Les crédits** : `rendu.py` ne lit ni le solde ni le coût facturé. Après chaque envoi, lis-les
   (`higgsfield account transactions`) et note-les : `noter --bloc EP01_002 --credits N`.

**Un envoi sans résultat ne se relance jamais.** Si la commande échoue, dépasse son délai (`--attente`, 30 minutes
par défaut) ou répond sans fichier, la ligne est déjà au registre : la porte est fermée et la prise est comptée.

```bash
python outils/rendu.py reprendre --bloc EP01_002                     # retrouve le résultat, sans repayer
python outils/rendu.py reprendre --bloc EP01_002 --travail <id>      # ou --adresse <URL>, lus dans « generate list »
python outils/rendu.py noter --bloc EP01_002 --verdict NON_CONFORME --cause "refusé : ip_detected"    # abandon nommé
```

`reprendre` interroge `higgsfield generate get` et `generate list` : s'il dit que le travail est encore en cours,
le relancer quelques minutes plus tard. Une réponse sans fichier peut être un refus (`nsfw`, `ip_detected`) :
reformuler, sans insister. Higgsfield dit rendre automatiquement les crédits d'un refus pour la plupart des modèles ;
rien n'est écrit pour Seedance. Après un abandon, vérifier `higgsfield account transactions`, puis noter
(`--credits N`, 0 si rien n'a été débité). Un téléchargement incomplet n'est jamais rangé, et un second résultat du
même envoi est gardé à côté (`_r2`).

**Trois provenances, jamais confondues** (ta décision des 12–14/09/2026) : validé par la machine, validé par
l'agent, vérifié à la main. `python outils/verif.py` les compte. Seule la troisième permet de publier.

**Un rendu à la fois reste la règle** (22/08/2026). Pour ne pas regarder chaque plan avant le suivant, tu signes un
**lot** ; la scène avance alors sur le regard de l'agent, et tu la vérifies une fois montée :

```bash
python outils/rendu.py lot --scene "3." --par Kamil --motif "scène 3"          # toi, dans ton terminal
python outils/montage.py --episode 1 --scene "3." --a-verifier                 # la scène montée, non publiable
python outils/rendu.py noter --scene "3." --verdict CONFORME --par Kamil       # toi, si elle est bonne
```

Un plan qui ne va pas dans la scène montée se rejette seul (`noter --bloc … --verdict NON_CONFORME --cause "…"`) :
il sort du montage et se refait. Chaque envoi demande toujours `--accord`.

À savoir :

- **Jamais `--mode t2v` pour un plan à personnage** : ce mode n'accepte aucune image. `rendu.py` choisit seul.
- La durée est celle du bloc. Le son du modèle est coupé : voix, musique et bruitages se montent à part.
- **Suite d'un plan** : une ligne de `decoupage.txt` qui commence par `+` continue le cadrage du bloc d'avant et part
  de sa dernière image. Sans `+`, aucun raccord : l'ancien projet a mesuré que raccorder deux cadrages différents
  fait rejouer le plan d'avant puis sauter.
- Trois prises au plus, en changeant une seule chose ; un envoi sans résultat compte. Ensuite : quarantaine, cause
  notée, décision. `--encore` (quatrième prise, ou nouvelle prise d'un bloc déjà vérifié) n'est qu'une option
  inscrite dans la ligne : elle ne se passe que sur ta décision.
- 720p pour les essais (ou 480p, §2, sur ta décision). Un plan validé en 720p ne se « refait » pas en 1080p : c'est
  un autre plan, à revalider.
- Ferme `registre.csv` dans Excel avant de lancer : l'outil vérifie qu'il peut écrire avant d'envoyer.
- Sans terminal (connecteur dans Claude, ou site) : `rendu.py voir` donne le prompt et les images à joindre dans
  l'ordre ; générer là-bas, ranger le fichier dans `media/ep01/clips/`, puis
  `noter --bloc … --fichier X.mp4 --modele M --accord "…"` et `controler`. L'accord est obligatoire ; le prompt et
  les réglages réels de ce plan ne sont pas connus du registre.

**Les bouches.** 81 des 102 plans montrent un personnage qui parle. Le prompt donne la réplique et son instant, pour
que la bouche bouge quand la voix du comédien arrivera.

- Si le bec bouge ailleurs : `TI-JACQUES@4: Oh non.` dans `decoupage.txt` (4 s après le début du bloc), puis
  `construire.py`. Le montage et le prompt suivent.
- Autre méthode : `rendu.py lancer --audio voix.wav` joint la voix enregistrée, que Higgsfield destine à la synchro
  des lèvres. Si elle tient sur des becs, les voix s'enregistrent **avant** les images. **À décider avant** : la
  voix part alors chez Higgsfield comme une entrée, que ses conditions lui permettent d'utiliser pour entraîner
  (§0), ce que le contrat de voix du §8 interdit sans accord séparé.

## 7. Grille de contrôle d'un clip (plein écran, en entier)

| Question | Rejet si |
|---|---|
| Qui est là ? compter | un personnage manque, se double ou apparaît |
| Est-ce le bon ? | un autre personnage de la série a pris sa place |
| Identité | couleurs, silhouette, motif ou accessoire changés (la casquette de Mano est canon) |
| Tailles | rapport entre personnages faux |
| Anatomie | pattes, yeux, ailes, queue en trop ou fondus |
| Intrus | humain, visage inventé, singe, animal hors canon, vêtement, intérieur, palmier ou mer dans les Hauts |
| Décor de la référence | la jungle, la branche ou le fond coloré de l'image jointe est recopié |
| Lieu | le plan montre un autre lieu que celui demandé, ou glisse vers un paysage |
| Coupure | le plan saute vers une autre image (voir l'instant donné par la machine) |
| Fin de plan | le personnage disparaît, fond ou change dans la dernière seconde |
| Lumière et couleur | l'heure change en cours de plan ; Ti-Jacques change de couleur sans que l'action le dise |
| Cadre | texte, sous-titre, logo, filigrane |
| Action | le geste demandé n'a pas lieu |
| Parole | le personnage qui parle garde la bouche fermée, ou un autre parle à sa place |
| Enfant | violence, peur forte, geste dangereux imitable |

Familles de défauts déjà vues : `canon/defauts_connus.json`.

## 8. Voix

Feuilles prêtes dans `production/ep01/feuilles_voix/`. Annonce de casting :

> Série d'animation 4–9 ans à La Réunion. Recherche comédiennes et comédiens adultes capables de jouer de jeunes
> animaux, en français avec une couleur créole légère, et en créole réunionnais. Essai : 3 répliques jointes.

Contrat à faire relire par un juriste : cession écrite (droits, supports, territoires, durée), doublage et extraits,
crédit, et interdiction d'entraîner ou de cloner une voix par IA sans accord séparé et rémunéré.

## 9. Musique et bruitages

`production/ep01/musique_a_composer.csv` donne 13 repères avec leur durée, `liste_bruitages.csv` un son par bloc.

Brief compositeur : thème « Un pas, deux pas, mon île » (paroles : `canon/chanson.md`), motif de l'œuf à deux notes,
motif de la plume à cinq notes, chanson de marche, berceuse ; kayamb, roulèr, bobre et cordes légères ; versions avec
et sans voix, stems séparés. Vérifier la déclaration SACEM avec le compositeur.

## 10. Montage

```bash
python outils/montage.py --episode 1 --cible tv --verticaux
```

Sorties dans `media/ep01/sortie/` : vidéo, mix, pistes voix, musique, bruitages, musique et bruitages (pour le
doublage), sous-titres, extraits verticaux, rapport. Regarder l'épisode entier avec et sans son.

- Le montage publiable ne prend que les plans **vérifiés à la main**. Il ouvre et ferme par un fondu d'une demi-seconde.
- `--scene "3." --a-verifier` monte une scène avec les plans retenus (vérifiés à la main, ou validés par l'agent
  dans un lot signé) : non publiable. Il écrit à côté la liste des fichiers montés, avec leur empreinte ;
  `noter --scene "3." --verdict CONFORME --par Kamil` ne signe que ces fichiers, et refuse si la liste manque ou si
  un plan a changé depuis.
- `verif.py --publication` refuse tant qu'il reste un bloc non vérifié à la main, un droit non obtenu, un rendu ou
  une image payée sans crédits notés, un envoi sans résultat, ou un montage final absent, illisible ou hors durée
  (1200 s à une seconde près, lu par ffprobe ; sans ffprobe : « non mesuré », donc refus). Il ne mesure pas le
  niveau sonore du fichier final (le rapport de montage donne la cible, pas une mesure) et ne sait pas si le montage
  a été refait après le dernier changement d'un plan : remonter juste avant de publier.
- 24 images/s ; une livraison télévision en 25 images/s se convertit chez le prestataire.
- Un plan plus court que son bloc de moins de 0,25 s est complété par sa dernière image ; au-delà, refus.
- **Étalonnage** : si les clips sortent plus sombres ou plus ternes que les planches (c'était le cas de l'ancien
  moteur, de 39 %), un seul filtre s'applique à tous les plans. `rendu.py controler` donne saturation et clarté de
  chaque clip ; le filtre s'écrit dans `canon/serie.json` (`etalonnage.filtre`) et le rapport de montage le cite.
  Vide par défaut : il se mesure sur tes clips, il ne se devine pas.
- Titre et générique de fin : non incrustés par l'outil. À composer dans un logiciel de montage, avec les polices
  de `archive_origine/marque/polices/`.

## 11. Langues

Vague 1 : français, créole réunionnais, anglais. Vague 2 : espagnol, allemand. Vague 3, à la demande d'un diffuseur :
portugais, italien, néerlandais, polonais, japonais, coréen et autres.

Prompt de traduction :

```
Traduis ces sous-titres français en {LANGUE}. Public 4-9 ans, répliques courtes, noms propres conservés,
chansons adaptées pour être chantées. Rends un SRT aux mêmes timecodes et la liste des passages à faire relire.
```

Le créole réunionnais est écrit et joué par des locuteurs natifs, avec une graphie choisie au départ. Les bouches
sont animées sur le français (`canon/serie.json`, `langue_des_bouches`).

## 12. Publication

- **Habillage** : l'ancien site utilisait Fredoka (titres) et Nunito (texte), dans `archive_origine/marque/polices/`.
- **YouTube** : `production/ep01/publication.md` (titre, description, chapitres, vignettes, réglages). Déclarer
  « conçue pour les enfants » : commentaires, notifications et publicité personnalisée sont coupés.
- **TikTok et Reels** : extraits verticaux, mention d'IA.
- **Télévision** (La 1ère, France Télévisions) : passer par un producteur ; livraison selon son cahier technique
  (le document de 2023 demande MXF HD et -23 LUFS).
- **Netflix** : aucun envoi spontané ; agent ou producteur, livraison IMF, règles propres sur l'IA.

Avant toute mise en ligne : `python outils/verif.py --publication`, marque vérifiée et déposée, droits obtenus.

## 13. Dossier diffuseur, site et livre

```
À partir du canon et de ce qui est réellement produit, monte un dossier de 8 pages pour une société de production
française : promesse, public, bible, personnages, 72 résumés, pilote, budget mesuré, calendrier, outils d'IA et leur
rôle, apports humains, état des droits et de la marque. N'affirme rien qui ne soit pas au registre.
```

```
Crée le site vitrine statique de la série à partir de canon/ et d'archive_origine/site_vitrine/ : accueil,
personnages, épisodes, parents et enseignants. Sans traceur ni collecte de données d'enfants. Accessible (WCAG AA).
```

```
Adapte l'épisode {N} en album illustré de 24 pages pour les 4-6 ans : une phrase ou deux par page, description de
chaque image avec les personnages du canon, couverture, page « le savais-tu ». Ne génère aucune image sans accord.
```

## 14. Écrire un nouvel épisode

```
Écris production/ep{NN}/decoupage.txt à partir de episodes/EP{NN}.md, sur le modèle d'ep01. Total 1200 s, blocs de
8 à 15 s, un plan continu et une action principale par bloc, répliques de 10 mots au plus, Dodoli trouve la
solution, un moment waouh par acte, les 5 rituels, aucun geste dangereux imitable. Chaque action se lit seule et dit :
le sol sous le sujet, ce qu'on voit du vent, de la chaleur ou d'un son, la couleur de Ti-Jacques quand elle compte.
La ligne de caméra ne dit que le cadre et son mouvement. Une scène = un lieu et une lumière ; si l'heure change,
ouvre une nouvelle scène. Petite faune : celle de canon/monde/ et de la matière d'origine de l'épisode ; jamais un
animal qui ressemble à un personnage (un gecko, c'est Kréo). Lance construire.py puis verif.py
et liste les écarts au canon. Ne génère aucune image.
```
