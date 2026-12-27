# Phase 0 — annexe : audit détaillé de la base (26-27/12/2026)

Lecture seule : aucun fichier de la base modifié, aucun commit, aucun envoi payant, aucun compte connecté.
Quatre relecteurs indépendants ; chaque constat a été repris par un vérificateur chargé de le réfuter.
Les expériences qui écrivent (registre, lots, signatures d'essai) ont été faites sur des copies jetables, avec une fausse commande locale.
Les corrections proposées sont des propositions : aucune n'est appliquée. « Décide : Kamil » = dépense, canon, réplique, verrou ou forme des prompts.

## 1. Outils : argent et validation (rendu.py, verif.py, montage.py, construire.py)

Revue « argent et validation » des cinq outils, en lecture seule, sans dépense ni connexion. Tests : 64 passent en 24 s, aucun sauté sur cette machine. Tout a été reproduit sur des copies du dépôt avec une fausse commande pointée par HIGGSFIELD_BIN ; le dépôt réel est intact (git status inchangé, pas de media/).

Verdict : la base n'est pas prête pour le premier envoi payant. Trois blocages, tous dans rendu.py.
1. Un envoi peut partir sans laisser aucune trace (commande en échec, délai d'attente, interruption, réponse sans « result_url ») : la porte reste ouverte et la relance repaie (V-01).
2. Le registre est lu avant l'attente du rendu et réécrit en entier après : une signature de Kamil ou un autre rendu payé écrits entre-temps sont effacés ; deux « lancer » simultanés passent la porte (V-02).
3. Les images (planche, cle) n'ont ni prompt, ni modèle, ni crédits, ni estimation de coût au journal, alors que la phase 1 commence par elles (V-03).

Validation : le verrou de signature arrête un appel sans terminal, pas un agent décidé. Un pseudo-terminal (« script »), une écriture directe du CSV ou « --par Bob » suffisent, et verif.py compte le résultat comme « vérifié à la main » (V-04). C'est un garde-fou de bonne foi ; la base le présente comme incontournable.

Écarts avec l'aide de la commande 1.2.5 (V-06, V-07) : rien de ce que rendu.py envoie n'est contredit. La plupart des réglages en dur ne sont pas documentés par l'aide et restent à lire dans « model get » avec un compte. « generate cost » téléverse les fichiers locaux : « voir --cout », demandé en phase 0, envoie les images officielles sans accord.

Ce qui tient, vérifié : accord vide refusé ; porte fermée tant qu'un clip attend un regard ; trois prises ; signature refusée sans terminal ; aucune relance automatique. Montage entier sur 102 clips et sons de synthèse : 1200,000 s (28 800 images), -23,0 LUFS en tv et -14,0 LUFS en web mesurés sur le fichier final, extraits verticaux produits.

Non vérifié, faute de compte ou de machine : le comportement réel de la commande (code de retour au délai, forme du JSON, noms de paramètres acceptés) et tout Windows (lanceur .cmd, signature dans PowerShell ; les 4 tests de signature y sont sautés faute de os.openpty).

Mémoire : aucune note trouvée, rien n'en vient.

| Id | Gravité | Contre-vérification | Sujet |
|---|---|---|---|
| V-01 | bloquant | confirmé | Un envoi payant peut partir sans aucune trace : la porte reste ouverte et la relance repaie |
| V-02 | bloquant | confirmé | Le registre est lu avant l'attente du rendu et réécrit en entier après : signature, crédits ou rendu payé écrits entre-temps sont effacés |
| V-03 | important | confirmé | Images (planche, cle) : ni prompt, ni modèle, ni crédits, ni estimation de coût ; hors porte et hors limite de prises |
| V-04 | important | confirmé | Signature : le verrou arrête un appel sans terminal, pas un agent ; trois contournements reproduits |
| V-05 | important | confirmé | Registre vidéo : date d'envoi, crédits, fichiers joints et identifiant du travail ne sont pas inscrits ; la publication ne bloque pas sur les crédits manquants |
| V-07 | important | confirmé | Ce que rendu.py envoie : rien n'est contredit par l'aide, mais la plupart des réglages en dur n'y sont pas documentés |
| V-08 | important | confirmé | Couper ou insérer un bloc renumérote les suivants : une signature de Kamil passe à un autre plan |
| V-09 | important | confirmé | La commande d'exemple du README et du kit paie EP01_001 alors que l'accord cité nomme EP01_002 |
| V-10 | important | confirmé | « --encore », le texte de l'accord et la durée d'un lot ne reposent que sur la discipline |
| V-14 | important | confirmé | Tests : le faux outil réussit toujours ; aucun chemin d'échec payant, ni la porte de publication, ni le montage entier ne sont couverts |
| V-06 | mineur | confirmé | « voir --cout », annoncé gratuit et demandé en phase 0, téléverse les images de référence sans accord |
| V-11 | mineur | confirmé | « verif.py --publication » ne contrôle du montage que l'existence d'un fichier |
| V-12 | mineur | confirmé | Un plan « + » part, payant, sans son image de départ quand le plan d'avant n'est pas retenu |
| V-13 | mineur | confirmé | Un contrôle qui peut échouer est fait après l'envoi : bloc sans ligne au registre, plantage après paiement |
| V-15 | mineur | confirmé | Un téléchargement tronqué est tenu pour réussi ; une coupure en transfert par morceaux fait planter l'outil |

### V-01 — Un envoi payant peut partir sans aucune trace : la porte reste ouverte et la relance repaie

- Gravité : bloquant · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 337
- Extrait :

```
url = generer(args)
```

L'envoi part ligne 337, avant toute écriture au registre. Rien n'est inscrit dans trois cas : la commande rend un code différent de 0 (l. 96-98), la réponse n'a pas de clé « result_url » (l. 104-107), ou rendu.py est interrompu pendant l'attente (Ctrl-C, ou l'outil Bash d'un agent, qui coupe une commande au premier plan après 2 minutes par défaut et 10 au plus). « --wait » est envoyé sans « --wait-timeout » (l. 95). L'aide ne donne pas le délai par défaut de « create --wait » ; celui de « generate wait » est « default 10m0s » (aide l. 345), et le binaire contient « timeout after %s; last status %q ».

Reproduit sur une copie, avec une fausse commande qui crée le travail puis rend 1 : quatre fois « STUB_MODE=timeout python -B outils/rendu.py lancer --bloc EP01_002 --accord "Jasmine essai" ». Résultat : code 1 quatre fois, 4 « generate create » reçus, registre identique (même sha1 57b4091a… avant et après), 0 ligne EP01_002_v, et « verif.py --cadence » répond « Porte ouverte : un seul nouveau rendu peut partir. ». Même résultat avec une réponse complète sous une autre clé (STUB_MODE=autre_cle), et avec « timeout 2 python … lancer » (code 124, 1 envoi reçu, registre inchangé).

Non vérifié, faute de compte : ce que la vraie commande rend à l'expiration du délai, et la durée réelle d'un rendu de 15 s.

**Conséquence.** Un travail facturé peut n'avoir ni ligne, ni identifiant, ni prompt au registre (A4, A8). Rien n'empêche de relancer le même plan, et la limite de trois prises ne compte pas ces envois. Le seul garde-fou est une phrase du message d'erreur (« regarde higgsfield generate list »).

**Correction proposée.**

Inscrire avant l'envoi une ligne « envoyé, résultat attendu » (prompt exact, images, modèle, résolution, accord, date) qui ferme la porte et compte comme une prise. Y noter l'identifiant du travail dès qu'il est connu. Tant qu'une telle ligne n'est pas résolue (résultat retrouvé par « generate get » ou « generate list », ou échec constaté par Kamil), « lancer » refuse. Passer un « --wait-timeout » explicite. En phase 0 avec compte : lire ce que la commande rend quand le délai expire.

**Vérificateur.** Extrait exact (rendu.py l. 337) et mécanisme reproduit sur ma propre copie avec ma propre fausse commande : l'envoi part avant toute écriture, et les trois sorties sans trace existent bien (code différent de 0 l. 96-98, pas de « result_url » l. 104-107, interruption). La base connaît le cas mais ne le traite que par une phrase (message l. 97 et kit l. 213 : « lire higgsfield generate list avant de relancer »), donc pas de réfutation. Le cas de l'interruption ne dépend pas du comportement réel de la commande : l'outil Bash d'un agent coupe bien à 2 min par défaut, 10 min au plus. Reste non vérifiable sans compte : ce que la vraie commande rend à l'expiration du délai (le binaire contient « timeout after %s; last status %q », l'aide l. 345 « default 10m0s » ne vaut que pour « generate wait »). Gravité maintenue : la première image payante de la phase 1 passe déjà par « generer ».

Preuve du vérificateur :

```
Sur copie : 4 × « FAUX_MODE=echec … lancer --bloc EP01_002 --accord "Jasmine essai" » -> « code 1 » quatre fois, 4 appels reçus, sha1 du registre 57b4091ad8cd… identique avant et après, 0 ligne « EP01_002_v », puis « Porte ouverte : un seul nouveau rendu peut partir. » Réponse sous une autre clé : code 1, registre inchangé. « timeout 2 python … lancer » : code 124, 1 appel de plus reçu, registre inchangé.
```

### V-02 — Le registre est lu avant l'attente du rendu et réécrit en entier après : signature, crédits ou rendu payé écrits entre-temps sont effacés

- Gravité : bloquant · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 326
- Extrait :

```
lignes, champs = ouvrir(registre)
```

« lancer » charge le registre en mémoire (l. 326), attend la génération pendant des minutes (l. 337), puis réécrit tout le fichier à partir de cette copie (l. 346, « enregistrer(registre, lignes, champs) »). Aucun verrou de fichier, aucune relecture.

Essai A, sur une copie : pendant un « lancer --bloc EP01_002 » dont la fausse commande attend 4 s, j'ai fait « noter --bloc EP01_001 --credits 70 », puis une signature « noter --bloc EP01_001 --verdict CONFORME --par Kamil » (pseudo-terminal, copie d'essai). Pendant l'attente, le registre montre « EP01_001 | … | CONFORME | par: Kamil » et « crédits: 70 ». Après la fin du « lancer », il ne reste que « EP01_001 | EP01_001_v1.mp4 | NON_CONFORME | essai | crédits: - | par: - » : la signature et les crédits ont disparu, sans message.

Essai B : deux « lancer » lancés à 0,5 s d'écart (blocs EP01_002 et EP01_004). Les deux passent la porte, 2 envois sont reçus, les deux affichent « Plan enregistré », les deux clips sont sur le disque, mais le registre ne contient que « EP01_004_v1.mp4 ».

**Conséquence.** Une vérification de Kamil faite pendant qu'un rendu tourne est perdue (A2). Un rendu payé peut disparaître du registre alors que l'outil a dit « Plan enregistré » (A4, A8). « Un rendu à la fois » ne tient pas contre deux lancements simultanés (agent et sous-agent, ou deux terminaux). docs/heritage.md l. 32 parle d'un « registre en ajout seul » : le code réécrit le fichier entier.

**Correction proposée.**

Poser un fichier-verrou par épisode pendant tout « lancer » : un second « lancer » refuse, et « noter » attend ou refuse. Relire le registre juste avant chaque écriture et n'y modifier que la ligne du rendu en cours. La ligne écrite avant l'envoi (V-01) ferme en plus la porte au second lancement.

**Vérificateur.** Extrait exact (l. 326) ; l. 346 réécrit bien tout le fichier depuis la copie lue avant l'attente ; aucun verrou ni relecture dans rendu.py. Les deux essais sont reproduits. Le scénario est réaliste et même prévu par la base : Kamil signe « dans son propre terminal » pendant que l'agent laisse tourner un « lancer » de plusieurs minutes. docs/heritage.md l. 32 écrit bien « registre en ajout seul ». Rien dans verif.py ni dans les tests ne couvre le cas.

Preuve du vérificateur :

```
Essai A sur copie : pendant un « lancer --bloc EP01_002 » (pause 5 s), « noter --bloc EP01_001 --credits 70 » puis signature par pseudo-terminal. Pendant l'attente : « EP01_001 | EP01_001_v1.mp4 | CONFORME | | crédits: - | par: Kamil » et « crédits: 70 ». Après la fin du lancer : seule reste « EP01_001 | EP01_001_v1.mp4 | NON_CONFORME | essai | crédits: - | par: - ». Essai B : deux « lancer » à 0,5 s d'écart -> deux « Plan enregistré » (EP01_002_v1 et EP01_004_v1), 2 appels, 2 clips sur le disque, registre : seulement « EP01_004_v1.mp4 ».
```

### V-03 — Images (planche, cle) : ni prompt, ni modèle, ni crédits, ni estimation de coût ; hors porte et hors limite de prises

- Gravité : important (relecteur : bloquant) · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 486
- Extrait :

```
journal(registre_csv, ["sujet", "fichier", "accord_utilisateur", "date"],
```

Le journal des images n'a que quatre colonnes. Manquent, au regard de A4 : prompt exact, images jointes, modèle, crédits, mesure, verdict. verif.py ne lit ni images_cles.csv ni planches/essais/journal.csv, et « noter --credits » ne vise que les blocs du registre : les crédits des images ne se notent nulle part.

Aucune estimation n'existe pour une image : « generate cost » n'est appelé que par « voir --cout » (l. 316), donc pour la vidéo. La règle 1 de CLAUDE.md (« coût lu dans l'outil » avant de demander l'accord) ne peut pas être suivie par l'outil en phase 1.

Essais sur copie :
- Avec « PORTE FERMÉE : EP01_002 attend(ent) un regard », cinq « rendu.py cle --bloc EP01_027 --accord "Jasmine essai" » de suite rendent 0 (EP01_027_v1 à _v5), puis « planche --element TiJacques --accord … » rend 0. Ni la porte ni la limite de trois prises ne s'appliquent.
- Le journal contient « EP01_027;EP01_027_v1.png;Jasmine essai;2026-12-26 », rien d'autre.
- « cle --modele nano_banana_2 --resolution 1k » : la commande reçoit quand même ['generate', 'create', 'nano_banana_flash'] et « --resolution 2k ». Les deux options sont ignorées sans message (l. 501 en dur ; « --modele » est rangé dans « modele_note », que « cle » ne lit pas).
- Deux téléchargements échoués de suite écrivent deux lignes identiques « EP01_027;EP01_027_v1.png » : deux images payées sous le même nom.
- L'écriture du journal vient après l'envoi (l. 482 puis 486), sans le contrôle « inscriptible » fait pour la vidéo.

**Conséquence.** Dès la première planche de la phase 1, A4 est faux pour chaque image et A8 (crédits concordants) ne peut plus tomber juste. Kamil donne son accord sans coût lu dans l'outil. Un agent muni d'un accord peut enchaîner les images sans regard intermédiaire. Kamil peut croire avoir choisi un modèle d'image alors qu'un autre est facturé.

**Correction proposée.**

À décider par Kamil : (1) donner aux images les colonnes du registre (prompt exact, images jointes, modèle, résolution, crédits, date, verdict) et faire compter ces crédits par verif.py ; (2) ajouter une estimation avant accord pour « cle » et « planche » ; (3) dire si la porte et la limite de trois prises valent pour les images ; (4) refuser « --modele » et « --resolution » sur « cle » et « planche », ou les honorer, mais ne plus les ignorer en silence ; (5) numéroter d'après le journal, pas d'après les fichiers présents ; (6) contrôler que le journal est inscriptible avant l'envoi.

**Vérificateur.** Extrait exact (l. 486) et tous les faits reproduits : journal à quatre colonnes, images hors porte et hors limite de prises, « --modele » et « --resolution » ignorés en silence (l. 501 en dur), même nom de fichier inscrit deux fois après deux téléchargements échoués, aucun fichier de journal d'images lu par verif.py (grep sans résultat). Gravité abaissée : rien n'empêche la phase 1 et aucun crédit n'est perdu. L'estimation peut se lire à la main (« higgsfield generate cost nano_banana_flash … » avec le prompt que « planche » affiche sans accord), et A8 admet un écart expliqué. La porte pour les images est un choix de conception non écrit (le kit §5 point 1 prévoit lui-même plusieurs images clés de suite), pas un défaut prouvé. À trancher quand même AVANT la première image payante, car le prompt et les crédits non inscrits ne se rattrapent pas ensuite.

Preuve du vérificateur :

```
Sur copie, porte fermée (« PORTE FERMÉE : EP01_002 attend(ent) un regard ») : cinq « cle --bloc EP01_027 --accord … » rendent 0 (EP01_027_v1 à _v5.png), puis « planche --element TiJacques » rend 0. Journal : « EP01_027;EP01_027_v1.png;Jasmine essai;2026-12-27 ». « cle --modele nano_banana_2 --resolution 1k » -> reçu ['generate', 'create', 'nano_banana_flash'] et « 2k ». Deux échecs de téléchargement -> deux lignes « EP01_028;EP01_028_v1.png;… ».
```

### V-04 — Signature : le verrou arrête un appel sans terminal, pas un agent ; trois contournements reproduits

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 207
- Extrait :

```
if not sys.stdin.isatty():
```

La signature repose sur deux tests : l'entrée standard est un terminal (l. 207) et le nom ne ressemble pas à une machine (verif.py l. 47-48, « humain »). Rien ne prouve que c'est Kamil.

Reproduit sur une copie, depuis un shell d'agent (« stdin de ce shell est un terminal : False ») :
1. « python -B outils/rendu.py noter --bloc EP01_002 --verdict CONFORME --par Kamil » répond « REFUSÉ : une signature (--par)… ». La même commande enveloppée dans « script -qec "…" /dev/null » répond « EP01_002 : EP01_002_v1.mp4 -> CONFORME », et verif.py affiche « vérifié à la main = 1 », code 0.
2. « script -qec "python -B outils/rendu.py lot --blocs 'EP01_003 EP01_004' --par Kamil --motif essai" /dev/null » répond « Lot signé par Kamil » et écrit lots.csv.
3. Une ligne « CONFORME ; valide_par = Kamil » écrite directement dans registre.csv, pour un fichier qui n'existe pas, est comptée (« vérifié à la main = 2 », code 0). lots.csv s'écrit de la même façon.
« --par Bob » signe aussi un lot : le nom « Kamil » n'est exigé nulle part.

Les tests font la même chose : « os.openpty() » (tests/test_base.py l. 357) et écriture directe (« ecrire_ligne », « signer_un_lot »).

Verrouillé par le code : l'appel sans terminal, et les noms contenant claude, agent, test, auto… Repose sur la discipline : tout le reste. Non vérifié sous Windows.

**Conséquence.** Techniquement, un agent peut déclarer un plan bon ou signer un lot, et verif.py le comptera comme une vérification de Kamil (A2). CLAUDE.md règle 3 (« ces verrous ne se contournent pas ») et docs/heritage.md l. 12 (« que seul Kamil peut signer ») décrivent une règle de conduite, pas une propriété du code. La seule trace d'une fausse signature est l'historique git.

**Correction proposée.**

À décider par Kamil, sans rien retirer : (1) écrire dans CLAUDE.md et heritage.md que le verrou est un garde-fou contre l'erreur ; (2) si une preuve est voulue, lier chaque ligne CONFORME et chaque lot à quelque chose que l'agent ne détient pas : un secret tapé au clavier par Kamil, jamais stocké dans le dépôt ni dans l'environnement, dont verif.py contrôle l'empreinte calculée sur bloc + fichier + verdict + date ; ou des commits signés par Kamil pour toute ligne CONFORME et pour lots.csv ; (3) faire refuser par verif.py un CONFORME dont le fichier est absent ou jamais mesuré ; (4) restreindre « --par » aux noms que Kamil désigne.

**Vérificateur.** Extrait exact (l. 207). Contournements 1 et 2 reproduits depuis un shell sans terminal ; « --par Bob » signe un lot. Le troisième (écriture directe) n'est pas un contournement caché : rendu.py l. 209 l'annonce lui-même (« ou à la main dans le fichier ») et les tests l'emploient (« ecrire_ligne », « signer_un_lot »). Nuance pour la décision : aucun verrou local ne résiste à un agent qui a un shell (il peut aussi modifier verif.py) ; ce qui est réellement faux, ce sont les phrases « que seul Kamil peut signer » (heritage.md l. 12) et « lancé par un agent, il est refusé » (README l. 50-51, kit l. 187). Les deux corrections utiles et peu coûteuses : dire que c'est un garde-fou contre l'erreur, et faire refuser par verif.py un CONFORME sans fichier. Non vérifié sous Windows.

Preuve du vérificateur :

```
Sur copie : « stdin tty: False » ; « noter --bloc EP01_004 --verdict CONFORME --par Kamil » -> « REFUSÉ : une signature (--par)… » ; la même sous « script -qec "…" /dev/null » -> « EP01_004 : EP01_004_v1.mp4 -> CONFORME ». « script -qec "… lot --blocs 'EP01_003 EP01_005' --par Bob --motif essai" » -> « Lot signé par Bob : 2 blocs avancent sur le regard de l'agent » et lots.csv « 2026-12-27;Bob;essai;EP01_003 EP01_005 ». verif.py : « vérifié à la main = 1 », code 0. Avec 102 lignes CONFORME écrites à la main et aucun clip : « vérifié à la main = 102 ».
```

### V-05 — Registre vidéo : date d'envoi, crédits, fichiers joints et identifiant du travail ne sont pas inscrits ; la publication ne bloque pas sur les crédits manquants

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 339
- Extrait :

```
r.update(fichier=cible.name, prompt_exact=prompt, modele=a.modele,
```

Après un « lancer » réussi sur copie, la ligne EP01_002 vaut : 'references': 'TiJacques', 'credits': '', 'date': '', 'note': ''. Au regard de A4 :
- date : vide à l'inscription ; elle n'est écrite qu'avec un verdict (l. 442). C'est donc la date du verdict, pas celle de l'envoi.
- crédits : jamais écrits par « lancer ». « --credits » passé à « lancer » est ignoré sans message (a.credits n'est lu que dans « noter »). L'estimation de « voir --cout » n'est gardée nulle part.
- images jointes : la colonne contient le nom de l'élément, pas le fichier parti. Une planche adoptée porte toujours le même nom (TiJacques.png) : on ne saura plus quelle image a servi à quel rendu.
- ni identifiant du travail, ni adresse du résultat, alors que docs/heritage.md l. 94 demande de « Vérifier la tâche et le coût facturé ».

verif.py affiche « rendus sans crédits notés » mais ne bloque pas dessus : sur ma copie à 102 plans signés, « crédits notés : 0 · rendus sans crédits notés : 102 », et « --publication » ne retient que « 24 droits non obtenus ».

« noter --fichier » (plan fait sur le site) écrit resolution = '720p' par défaut (l. 414) et garde le prompt de la base dans prompt_exact : le registre affirme deux choses que l'outil ne connaît pas.

**Conséquence.** A4 n'est pas tenu par l'outil pour la date et les crédits. A8 dépend d'une saisie manuelle que rien n'exige. Sans identifiant de travail, rapprocher le registre de « higgsfield account transactions » se fait de mémoire.

**Correction proposée.**

À l'inscription : date de l'envoi, identifiant du travail, adresse du résultat, chemin (ou empreinte) de chaque fichier joint, estimation annoncée. Après le rendu : crédits débités lus dans « higgsfield account transactions » (commande présente dans l'aide, lecture gratuite), ou « à lire » tant que ce n'est pas fait. « verif.py --publication » bloque tant qu'un rendu n'a pas ses crédits. « noter --fichier » laisse la résolution vide si elle n'est pas donnée et marque le prompt « non connu d'ici ».

**Vérificateur.** Extrait exact (l. 339) ; la date n'est écrite qu'avec un verdict (l. 442) ; « --credits » n'est lu que dans « noter » (l. 443) ; aucun identifiant de travail ni adresse n'est gardé. verif.py l. 164-165 compte les rendus sans crédits mais la publication (l. 195-201) ne bloque pas dessus. Nuance : la base assume la saisie manuelle (prompt_optimisé.txt l. 100 « Note les crédits consommés (noter --credits) », message de rendu.py l. 448), donc c'est une faiblesse au regard d'A4 et A8, pas une contradiction. Le plus utile à corriger avant de payer : l'identifiant du travail, qui sert aussi à V-01.

Preuve du vérificateur :

```
Sur copie, après « lancer --bloc EP01_002 --accord … --credits 56 » : {'fichier': 'EP01_002_v1.mp4', 'references': 'TiJacques', 'credits': '', 'date': '', 'note': ''}. « noter --bloc EP01_003 --fichier site.mp4 --accord … » sans résolution : {'modele': '', 'resolution': '720p', 'prompt_exact': 'GLOBAL STYLE: Stylised 3D CGI…'}. Avec 102 lignes signées : « crédits notés : 0 · rendus sans crédits notés : 102 ».
```

### V-07 — Ce que rendu.py envoie : rien n'est contredit par l'aide, mais la plupart des réglages en dur n'y sont pas documentés

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 289
- Extrait :

```
args = ["generate", "create", a.modele, "--prompt", prompt, "--mode", "omni_reference" if medias else "t2v",
```

CONFORME à l'aide : sous-commandes « generate create », « generate cost », « generate list » ; drapeaux « --image-references », « --audio-references », « --start-image » (l. 243) ; chemins locaux (l. 245) ; « --wait » (l. 247) ; « --json » global (l. 41) ; forme « --name value » (l. 242).

CONTREDIT par l'aide : rien.

NON DOCUMENTÉ par l'aide, à lire dans « model list » et « model get » avec un compte :
- Identifiants « seedance_2_5 » et « nano_banana_flash ». L'aide ne cite que seedance_2_0 et nano_banana_2. Les deux chaînes existent dans le binaire 1.2.5, ce qui ne dit pas qu'ils sont ouverts au compte.
- « --mode omni_reference », « --mode t2v », « --generate_audio false » : absents des chaînes du binaire, donc définis côté serveur.
- « --aspect_ratio » : l'aide n'écrit que « --aspect-ratio », avec un tiret, pour un workflow (l. 360).
- « --duration » de 8 à 15, « --resolution 720p » (vidéo) et « 2k » (image).
- Répétition de « --image-references », jusqu'à 5 par plan du pilote. Le binaire contient « Model accepts a single image input. »
- « omni_reference » avec une seule image de départ (« --sans-fiches »).
- Forme de la sortie « --wait --json ». Le binaire contient json:"result_url", l'hypothèse est plausible. L'aide dit « result URL(s) » au pluriel et rendu.py ne prend que la première (l. 100) : avec deux résultats (STUB_MODE=deux), un seul fichier est rangé et inscrit.
- Délai par défaut de « --wait » (voir V-01).

JAMAIS REGARDÉ par rendu.py : l'espace de facturation (aide l. 37, « workspace  Select billing workspace ») et le solde, que la règle 1 de CLAUDE.md exige avant de demander l'accord.

Le kit §1 ne demande de vérifier que cinq points. Le binaire contient « Unknown params: » : un nom faux est sans doute refusé avant création, non vérifié.

**Conséquence.** Un réglage refusé fait échouer le premier envoi : au mieux rien n'est facturé, au pire on retombe sur V-01. Un second résultat payé serait perdu sans message. Une facturation sur le mauvais espace ne se verrait qu'au rapprochement des crédits.

**Correction proposée.**

Phase 0, compte connecté, avant tout accord : lire « model list », « model get seedance_2_5 », « model get nano_banana_flash », « workspace status », « account status », et cocher la liste ci-dessus en plus des cinq points du kit. Tout écart se corrige dans rendu.py avant de dépenser. Faire afficher par « voir » l'espace de facturation et le solde, et refuser une réponse à plusieurs résultats tant qu'ils ne sont pas tous inscrits.

**Vérificateur.** Extrait exact (l. 289). Chaque ligne d'aide citée est conforme au fichier d'aide de la version 1.2.5 (l. 37, 41, 242, 243, 245, 247, 345, 360). L'aide ne nomme que « seedance_2_0 » et « nano_banana_2 » ; « omni_reference », « t2v » et « generate_audio » sont absents de l'aide et de l'extraction des chaînes du binaire (0 occurrence) ; « seedance_2_5 », « nano_banana_flash », json:"result_url", « Unknown params: » et « Model accepts a single image input. » y figurent. rendu.py ne lit ni espace de facturation ni solde (grep « account|workspace » sans résultat dans outils/). Le constat est donc exact, mais il ne prouve aucun défaut : c'est une liste à cocher en phase 0, et savoir si ces réglages sont acceptés reste invérifiable sans compte. Précision : le plus grand nombre de références nommées est 5 (EP01_007), 6 avec une image STYLE adoptée, ce qui concorde avec le kit (« 6 au plus »).

Preuve du vérificateur :

```
Aide l. 247 : « Use --wait to block until each job finishes and print the result URL(s). » ; l. 360 : « …reframe --video ./source.mp4 --aspect-ratio 9:16 --resolution 720p --wait ». Sur copie, réponse à deux résultats : un seul « Résultat : … » et un seul fichier « EP01_002_v1.mp4 » rangé (rendu.py l. 100 ne prend que la première adresse).
```

### V-08 — Couper ou insérer un bloc renumérote les suivants : une signature de Kamil passe à un autre plan

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `outils/construire.py`, ligne 117
- Extrait :

```
id=f"EP{ep:02d}_{n:03d}", scene=b["titre"], debut=tc(t), fin=tc(t + dur), debut_s=t, duree_s=dur,
```

L'identifiant d'un bloc est son rang dans decoupage.txt. Le registre garde les lignes rendues sous leur ancien identifiant (l. 150-154) : après une insertion, elles désignent un autre plan.

Reproduit sur copie. EP01_004 (« @TiJacques, still bright red, stretches his curled tail and catches th… ») reçoit une ligne « EP01_004_v1.mp4 ; CONFORME ; Kamil ». EP01_001 (8 s) est ensuite coupé en 4 s + 4 s, le second avec « + », puis « construire.py --episode 1 » (103 blocs, 1200 s). Après : EP01_004 = « The egg starts rolling down the slope of the ledge… » (l'ancien EP01_003), et le registre porte toujours « EP01_004 | EP01_004_v1.mp4 | CONFORME | Kamil » avec l'ancien prompt. « verif.py --episode 1 » : « CONFORME = 1 », « vérifié à la main = 1 », code 0.

Ce geste est celui que le kit recommande au test GO / NO-GO (§5, point 5 : « le couper en deux blocs dont le second commence par + »).

**Conséquence.** Sans aucune signature nouvelle, un clip validé pour un plan devient le plan « vérifié à la main » d'un autre. Le montage le placera au mauvais endroit et la publication le comptera (A2). Les clips payés des blocs suivants (EP01_085, EP01_099 au test) se décalent d'un rang.

**Correction proposée.**

construire.py refuse de renuméroter quand des lignes du registre ont un fichier, sauf correspondance explicite ancien identifiant → nouveau, relue par Kamil. Ou bien un identifiant stable écrit dans decoupage.txt. En complément, verif.py signale une ligne rendue dont la durée ou l'action ne correspond plus au bloc qui porte son identifiant.

**Vérificateur.** Extrait exact (construire.py l. 117) : l'identifiant est le rang du bloc, et « registre() » (l. 150-154) garde les lignes rendues sous l'ancien identifiant. Reproduit. Le geste déclencheur est bien celui du kit §5 point 5 (couper EP01_083 décalerait EP01_085 et EP01_099, deux blocs du test). Rien dans verif.py ne compare la ligne rendue au bloc qui porte son identifiant. Sur « qui décide » : un identifiant stable écrit dans decoupage.txt change le seul fichier que l'auteur édite, et la correspondance touche la validité d'une signature ; ce choix revient à Kamil, pas à l'agent.

Preuve du vérificateur :

```
Sur copie : EP01_004 (« @TiJacques, still bright red, stretches his curled tail and catches th… ») reçoit « EP01_004_v1.mp4 -> CONFORME ». EP01_001 coupé en 4 s + « +4 », « construire.py --episode 1 » -> « 103 blocs, 1200 s ». Après : EP01_004 = « The egg starts rolling down the slope of the ledge… » et le registre porte « EP01_004 | EP01_004_v1.mp4 | CONFORME | Kamil | …Low angle close-up. Ti-Jacques, still bright red, stretches his curled t… ». verif.py : « CONFORME = 1 … vérifié à la main = 1 », code 0.
```

### V-09 — La commande d'exemple du README et du kit paie EP01_001 alors que l'accord cité nomme EP01_002

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `README.md`, ligne 43
- Extrait :

```
py outils\rendu.py lancer --accord "Jasmine, EP01_002"
```

La même ligne figure dans docs/kit_higgsfield.md l. 174. Sans « --bloc », « lancer » prend « le prochain plan », et le texte de l'accord n'est pas lu.

Reproduit sur une copie neuve : « python -B outils/rendu.py lancer --accord "Jasmine, EP01_002" » affiche « EP01_001 · 0. Accroche · 8 s · seedance_2_5 720p · mode t2v · son coupé » puis « Plan enregistré : media/ep01/clips/EP01_001_v1.mp4 ». La ligne suivante de la boucle documentée, « noter --bloc EP01_002 … », répond « EP01_002 : aucun fichier à juger. ».

**Conséquence.** En suivant la documentation à la lettre, le premier envoi payant génère un plan sans personnage (EP01_001, hors des 8 blocs du test GO / NO-GO) sous un accord donné pour EP01_002.

**Correction proposée.**

Ajouter « --bloc EP01_002 » aux exemples de README.md l. 43 et de docs/kit_higgsfield.md l. 174. Le contrôle par le code (l'accord doit nommer le bloc envoyé) est proposé en V-10 et relève de Kamil.

**Vérificateur.** Extrait exact (README.md l. 43), même ligne dans docs/kit_higgsfield.md l. 174. Sans « --bloc », « preparer » prend le premier bloc non retenu (rendu.py l. 233-234), et le texte de l'accord n'est comparé à rien (l. 319). Reproduit sur copie neuve. Coût : une prise payée d'un plan hors du test, inscrite sous un accord qui nomme un autre bloc.

Preuve du vérificateur :

```
« python -B outils/rendu.py lancer --accord "Jasmine, EP01_002" » -> « EP01_001 · 0. Accroche · 8 s · seedance_2_5 720p · mode t2v · son coupé » puis « Plan enregistré : media/ep01/clips/EP01_001_v1.mp4 » ; registre : 'fichier': 'EP01_001_v1.mp4', 'accord_utilisateur': 'Jasmine, EP01_002'. « noter --bloc EP01_002 … » -> « EP01_002 : aucun fichier à juger. », code 1.
```

### V-10 — « --encore », le texte de l'accord et la durée d'un lot ne reposent que sur la discipline

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 329
- Extrait :

```
if len(prises) >= 3 and not a.encore:
```

Trois verrous sont plus faibles que la règle écrite.

1. « --encore » est décrit « sur décision de Kamil » (l. 552) mais c'est un simple drapeau : ni terminal, ni « --par », ni trace. Sur copie, après trois prises rejetées, « lancer --bloc EP01_002 --accord "Jasmine essai" » répond « déjà 3 prises. Quarantaine… ». La même commande avec « --encore », lancée sans terminal, répond « Plan enregistré : media/ep01/clips/EP01_002_v4.mp4 », et la ligne v4 a « note: (vide) ».

2. L'accord est une chaîne non vide (l. 319), sans lien avec ce qui part. Sur copie, « lancer --bloc EP01_002 --accord "Jasmine, EP01_002 720p" --resolution 4k --model kling_4_0 » est accepté (« kling_4_0 4k · mode omni_reference »). « --model », abrégé de « --modele », passe par l'abréviation d'argparse. Modèle et résolution ne sont comparés à rien.

3. Un lot ne se referme jamais : verif.py l. 55 réunit tous les blocs de toutes les lignes de lots.csv. Une scène signée puis vérifiée reste ouverte au seul regard de l'agent pour toutes ses prises futures.

Verrouillé par le code : accord vide refusé, porte, trois prises sans « --encore ». Tout le reste est de la discipline. Par construction, un agent ouvre aussi la porte seul par un « NON_CONFORME --cause » (choix voulu, couvert par un test).

**Conséquence.** Un agent peut dépasser trois prises, changer de modèle ou de résolution (donc de prix) sous un accord donné pour autre chose, et continuer dans un lot ancien, sans que le registre garde la trace d'une décision de Kamil.

**Correction proposée.**

À décider par Kamil : (1) « --encore » exige la même signature que « lot » et s'inscrit au registre (qui, quand, pourquoi) ; (2) « lancer » refuse si l'accord ne nomme pas le bloc envoyé, et affiche modèle, résolution et estimation en demandant que l'accord les reprenne ; (3) un lot porte une fin (date, nombre d'envois, ou clôture à la signature de la scène).

**Vérificateur.** Extrait exact (l. 329). Les points 1 et 2 sont reproduits ; le point 3 est lu dans verif.py l. 55 (union de toutes les lignes de lots.csv, sans date ni fin) et l. 87-88. Nuance : la phrase « sans que le registre garde la trace » ne vaut que pour « --encore » (note vide). Pour le modèle et la résolution, le registre garde les deux et le texte de l'accord, donc l'écart se lit après coup ; l'accord en texte libre est le choix écrit de la base (CLAUDE.md règle 1 : « L'accord se note dans la colonne »). Le point le plus net est « --encore », que l'aide l. 552 dit « sur décision de Kamil » sans rien exiger.

Preuve du vérificateur :

```
Sur copie, après trois prises rejetées : « EP01_002 : déjà 3 prises. Quarantaine : corrige le découpage ou décide (--encore). » ; avec « --encore », sans terminal : « Plan enregistré : media/ep01/clips/EP01_002_v4.mp4 », note ''. « lancer --bloc EP01_004 --accord "Jasmine, EP01_002 720p" --resolution 4k --model kling_4_0 » -> « EP01_004 · 0. Accroche · 10 s · kling_4_0 4k · mode omni_reference » et « Plan enregistré », ligne « EP01_004_v1.mp4 kling_4_0 4k | Jasmine, EP01_002 720p ».
```

### V-14 — Tests : le faux outil réussit toujours ; aucun chemin d'échec payant, ni la porte de publication, ni le montage entier ne sont couverts

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `tests/test_base.py`, ligne 344
- Extrait :

```
print(json.dumps([{"id": "1", "status": "completed", "result_url": media.as_uri()}]))
```

« python -m unittest discover -s tests » : 64 tests, OK, 24 s, aucun sauté ici.

Couvert : refus sans accord ; porte fermée après un rendu ; trois prises ; refus de signature sans terminal, pour un plan, un lot et une scène ; nom de machine refusé même au clavier ; trois provenances ; sortie coupée après paiement ; mesures de la machine ; montage d'une scène.

Non couvert, parmi A à D :
- commande en échec, délai dépassé ou réponse sans « result_url » (V-01) ;
- écriture concurrente du registre et deux « lancer » simultanés (V-02) ;
- contenu des journaux d'images, « planche » avec accord, échec de téléchargement (V-03, V-15) ;
- « voir --cout » et ce qu'il transmet (V-06) ;
- présence de « --wait » et « --json », plusieurs résultats (V-07) ;
- renumérotation (V-08) ;
- « --encore », « --audio », « --sans-decor », « --resolution », « --episode » autre que 1 ;
- « verif.py --publication » et droits.csv (aucune occurrence de « publication » ni de « droits » dans le fichier) ;
- montage entier, « --cible web », « --verticaux », « --maquette », toute mesure LUFS ;
- fichier verrouillé (« inscriptible »).

Les tests de signature prouvent eux-mêmes qu'un programme signe avec un pseudo-terminal (l. 357), et « ecrire_ligne » qu'une écriture directe vaut signature. La classe Signature est sautée quand os.openpty manque (l. 570), donc sous Windows, la machine de Kamil d'après le README : non vérifié ici.

**Conséquence.** « Tous les tests passent » (A3) ne dit rien des chemins où l'argent ou une validation se perdent. Une correction de V-01 à V-03 ne serait protégée par aucun test.

**Correction proposée.**

Ajouter un mode d'échec au faux outil (code 1 après création, réponse sans adresse, deux résultats, attente longue) et un test par constat V-01, V-02, V-03, V-08, V-12, V-13 avant de les corriger. Ajouter un test de « --publication » (fichier vide, montage périmé) et un test de montage entier court avec mesure ffprobe et ebur128.

**Vérificateur.** Extrait exact (tests/test_base.py l. 344) : le faux outil ne sait que réussir. Suite relancée sur copie. Recherche dans le fichier de tests : 0 occurrence de « publication », « droits », « encore », « --audio », « sans-decor », « --resolution », « --cout », « --wait », « --json », « verticaux », « maquette », « LUFS », « inscriptible » ; « planche » n'apparaît que dans le test sans accord (l. 500). Le seul montage testé est celui d'une scène (l. 668-686). La classe Signature est bien sautée sans os.openpty (l. 570), donc sous Windows : non vérifié ici.

Preuve du vérificateur :

```
Sur copie : « Ran 64 tests in 23.638s » puis « OK ». L. 357 : « maitre, esclave = os.openpty() if clavier else (None, subprocess.DEVNULL) ».
```

### V-06 — « voir --cout », annoncé gratuit et demandé en phase 0, téléverse les images de référence sans accord

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 316
- Extrait :

```
r = higgsfield(["generate", "cost"] + args[2:])
```

L'aide de « generate cost » (l. 268) dit : « For models, params and media flags match generate create. Local file paths are auto-uploaded. » Or « voir --cout » passe à « cost » les mêmes drapeaux de média que l'envoi.

Essai sur copie, sans --accord : « python -B outils/rendu.py voir --bloc EP01_007 --cout ». La fausse commande reçoit ['generate', 'cost', 'seedance_2_5'] avec quatre chemins locaux : production/elements/references/dodoli.jpg, ti-jacques.jpg, gros-louis.jpg, choka-agave.jpg. Avec « --audio », la voix d'un comédien partirait de la même façon (l. 283).

prompt_optimisé.txt demande de lancer « python outils/rendu.py voir --cout » en phase 0 (« aucune dépense »), et CLAUDE.md classe la commande « (gratuit) ». docs/kit_higgsfield.md §0 rappelle que les conditions du service lui permettent d'entraîner ses modèles sur les entrées.

Chaque « voir --cout », « lancer » et « cle » renvoie les mêmes fichiers : aucun identifiant de téléversement n'est réutilisé, alors que l'aide (l. 245) accepte un UUID.

Non vérifié, faute de compte : si un téléversement est facturé, et combien de temps il est conservé. Aujourd'hui la commande échouerait, aucun compte n'étant connecté.

**Conséquence.** Dès que le compte sera connecté, une simple estimation enverra les images officielles des personnages au service, sans le mot « Jasmine » ni question posée. Ce n'est pas une dépense de crédits connue, mais c'est un envoi irréversible que la base présente comme sans effet.

**Correction proposée.**

Kamil dit si les images peuvent partir pour une estimation. Sinon : estimer sans média, en signalant que le prix peut différer, ou demander un accord distinct pour le téléversement. Dans tous les cas, l'écrire dans CLAUDE.md et le kit (« gratuit en crédits, mais téléverse les images »), et envisager un téléversement unique (« higgsfield upload create ») dont l'identifiant est réutilisé et noté.

**Vérificateur.** Extrait exact (l. 316) et aide l. 268 lue : « Local file paths are auto-uploaded. » Mais le titre va trop loin : la commande de la phase 0 telle qu'écrite (« voir --cout », sans --bloc) prend EP01_001, plan sans personnage en mode t2v, et ne joint AUCUNE image. Le téléversement ne concerne que « voir --bloc X --cout » sur un plan à images. Les mêmes images partiront de toute façon en phase 1, avec accord. Le téléversement réel par « cost » repose sur la phrase de l'aide : non observable sans compte. Reste vrai et utile : écrire dans CLAUDE.md et le kit que « gratuit » veut dire sans crédits, pas sans envoi, et que le texte du prompt part aussi au service.

Preuve du vérificateur :

```
Sur copie : « voir --cout » -> « EP01_001 · 0. Accroche · 8 s · seedance_2_5 720p · mode t2v », reçu ['generate', 'cost', 'seedance_2_5', '--prompt', '--mode', 't2v', '--aspect_ratio', '16:9', '--duration', '8', '--resolution', '720p', '--generate_audio', 'false'] (aucun média). « voir --bloc EP01_007 --cout » -> reçu ['generate', 'cost', 'seedance_2_5'] avec dodoli.jpg, ti-jacques.jpg, gros-louis.jpg, choka-agave.jpg.
```

### V-11 — « verif.py --publication » ne contrôle du montage que l'existence d'un fichier

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/verif.py`, ligne 200
- Extrait :

```
if not any((sortie / f"{r['nom']}_FR_{c}.mp4").is_file() for c in ("tv", "web")): bloque.append("aucun montage final")
```

Reproduit sur copie : 102 lignes CONFORME écrites à la main, droits.csv passé à « obtenu », aucun clip sur le disque, et media/ep01/sortie/EP01_FR_web.mp4 vide (0 octet). « python -B outils/verif.py --publication --episode 1 » répond « Aucun blocage automatique. Restent : visionnage complet… », code 0, avec « validé par la machine = 0 » et « rendus sans crédits notés : 102 ».

Ne sont pas contrôlés :
- la durée du montage (A1). montage.py écrit le fichier final (l. 198-199) puis seulement sort en « Durée finale hors tolérance. » (l. 228-229) : un montage hors tolérance reste sur le disque sous son nom publiable. Lu dans le code, non reproduit.
- la fraîcheur : un montage fait avant un rejet ou une nouvelle prise reste accepté.
- le son (A6) : le rapport écrit la cible (« Cible sonore : -23.0 LUFS »), pas une mesure du fichier produit.
- l'existence et la mesure des clips signés, et les crédits (A8).

À décharge, sur un épisode entier de synthèse (102 clips, 120 voix, 13 musiques) monté dans une copie : 1200,000 s et 28 800 images, -23,0 LUFS en tv et -14,0 LUFS en web mesurés par ebur128 sur les fichiers finaux, trois extraits verticaux produits. L'outil de montage tient donc A1 et A6 ; c'est la porte de publication qui ne le vérifie pas.

**Conséquence.** « Aucun blocage automatique » peut s'afficher pour un montage vide, périmé ou hors durée, et sans crédits notés. A1, A6 et A8 reposent sur la relecture du rapport, pas sur la porte.

**Correction proposée.**

« verif.py --publication » mesure lui-même le fichier (ffprobe : durée entre 1199 et 1201 s ; ebur128 : -23 ou -14 LUFS à ±0,5), exige qu'il soit plus récent que le registre et que chaque clip signé existe et soit mesuré, et bloque tant qu'un rendu est sans crédits. montage.py écrit le final sous un nom provisoire et ne le renomme qu'après le contrôle de durée ; le rapport donne la mesure du fichier, pas seulement la cible.

**Vérificateur.** Extrait exact (verif.py l. 200) et essai reproduit avec un fichier de 0 octet. montage.py écrit bien le fichier final (l. 198-199) avant de sortir sur « Durée finale hors tolérance. » (l. 229), et le rapport donne la cible, pas une mesure (« Cible sonore : … LUFS »). Une maquette, nommée « _MAQUETTE », n'est pas acceptée par la porte. Gravité abaissée pour le calendrier seulement : rien à corriger avant les phases 2 ou 3, la porte de publication ne sert qu'en phase 5, et son message annonce lui-même « Restent : visionnage complet ». À corriger avant la phase 5. Je n'ai pas refait l'essai « à décharge » sur un épisode entier de synthèse.

Preuve du vérificateur :

```
Sur copie (102 lignes CONFORME écrites à la main, droits à « obtenu », aucun clip) : d'abord « PUBLICATION INTERDITE : aucun montage final », code 1 ; après création de media/ep01/sortie/EP01_FR_web.mp4 vide (0 octet) : « crédits notés : 0 · rendus sans crédits notés : 102 » puis « Aucun blocage automatique. Restent : visionnage complet, mention IA, déclaration « contenu pour enfants ». », code 0.
```

### V-12 — Un plan « + » part, payant, sans son image de départ quand le plan d'avant n'est pas retenu

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 264
- Extrait :

```
notes.append(f"Suite de {prec} demandée, mais il n'a pas encore de plan retenu lisible : départ libre.")
```

Reproduit sur copie : EP01_004 passé en « + » dans decoupage.txt, puis « construire.py --episode 1 ». « python -B outils/rendu.py lancer --bloc EP01_004 --accord "Jasmine essai" », alors qu'EP01_003 n'a aucun plan retenu, affiche la note « départ libre » puis « Plan enregistré : media/ep01/clips/EP01_004_v1.mp4 ». La commande reçue n'a pas de « --start-image », et le registre porte image_debut = ''.

Le même repli s'applique sans le dire si ffmpeg est absent ou si le clip retenu n'est pas sur le disque (l. 255).

Le pilote n'a aujourd'hui aucun bloc « + » (un test le vérifie). Le cas apparaît dès qu'on suit le kit §5, point 5.

**Conséquence.** Une prise payée, comptée dans les trois, pour un plan qui ne peut pas raccorder : exactement le défaut que le « + » doit éviter (docs/heritage.md l. 84-85).

**Correction proposée.**

« lancer » refuse un bloc « + » tant que le bloc d'avant n'a pas de plan retenu et lisible, sauf « --sans-image-debut » demandé explicitement. « voir » continue d'afficher la note.

**Vérificateur.** Extrait exact (l. 264) et essai reproduit : le plan « + » part sans « --start-image » quand le bloc d'avant n'est pas retenu. Gravité abaissée : le pilote n'a aucun bloc « + » aujourd'hui (test l. 177-179), la note « départ libre » est affichée par « voir », que la boucle documentée lance avant chaque accord, et le coût est d'une prise. Le cas arrivera toutefois en phase 2 (kit §5 point 5) : le refus proposé est simple et se décide en même temps que V-08.

Preuve du vérificateur :

```
Sur copie, EP01_004 passé en « + » puis « construire.py » : « lancer --bloc EP01_004 --accord … » affiche « Suite de EP01_003 demandée, mais il n'a pas encore de plan retenu lisible : départ libre. » puis « Plan enregistré : media/ep01/clips/EP01_004_v1.mp4 » ; commande reçue sans « --start-image » (mode omni_reference) ; registre : image_debut = ''.
```

### V-13 — Un contrôle qui peut échouer est fait après l'envoi : bloc sans ligne au registre, plantage après paiement

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · décide : agent
- Où : `outils/rendu.py`, ligne 338
- Extrait :

```
r = du_bloc[-1] if not du_bloc[-1]["fichier"].strip() else nouvelle_ligne(lignes, du_bloc[-1])
```

« du_bloc » est calculé avant l'envoi (l. 327) mais n'est utilisé qu'après (l. 338). Si le bloc existe dans plans.json sans ligne au registre (ligne effacée à la main, fusion git, « construire.py » non relancé), l'outil plante après avoir payé.

Reproduit sur copie, ligne EP01_004 retirée du registre : « verif.py --episode 1 » rend 0 (le bloc est compté « absent », sans erreur). « python -B outils/rendu.py lancer --bloc EP01_004 --accord "Jasmine essai" » se termine par « IndexError: list index out of range », avec 1 envoi reçu par la fausse commande et 0 ligne EP01_004 au registre.

Même famille, lu dans le code : « cible.parent.mkdir » (l. 111) est hors du « try », et « mesurer » peut lever. Dans les deux cas la ligne « Résultat : {url} » (l. 355) n'est jamais affichée, et l'adresse n'est écrite nulle part.

**Conséquence.** Rendu payé, non inscrit, porte ouverte : le même effet que V-01, par une autre cause.

**Correction proposée.**

Avant l'envoi : refuser si le bloc n'a pas de ligne au registre ou si une colonne attendue manque, et créer le dossier des clips. Après l'envoi : écrire l'adresse du résultat au registre avant de télécharger, et entourer le téléchargement et la mesure pour que rien n'interrompe l'inscription. verif.py traite un bloc « absent » du registre comme une erreur.

**Vérificateur.** Extrait exact (l. 338) : « du_bloc » est calculé l. 327 et utilisé seulement après l'envoi. Reproduit. Gravité abaissée : il faut un registre abîmé à la main ou par une fusion (une ligne de bloc disparue), que « construire.py » recrée à chaque passage (registre(), branche « else » : ligne « non rendu »). Précision sur la « même famille » : si « mkdir » (l. 111) ou « mesurer » lève, le rendu est déjà inscrit (première écriture l. 350, avant le téléchargement) et la porte se ferme ; seule l'adresse du résultat n'est pas affichée. Correction peu coûteuse (contrôle avant l'envoi), à faire avec V-01.

Preuve du vérificateur :

```
Sur copie, ligne EP01_004 retirée : verif.py -> « blocs : absent = 1, non rendu = 101 », code 0. « lancer --bloc EP01_004 --accord "Jasmine essai" » -> « IndexError: list index out of range », 1 appel reçu par la fausse commande, 0 ligne EP01_004 au registre.
```

### V-15 — Un téléchargement tronqué est tenu pour réussi ; une coupure en transfert par morceaux fait planter l'outil

- Gravité : mineur · contre-vérification : **confirmé** · décide : agent
- Où : `outils/rendu.py`, ligne 114
- Extrait :

```
with urllib.request.urlopen(demande, timeout=600) as src, open(cible, "wb") as dst:
```

Essai local sur 127.0.0.1, par appel direct de rendu.telecharger depuis une copie (Python 3.13) :
- « Content-Length 1000, 100 octets envoyés -> telecharger rend True ; fichier de 100 octets » ;
- « chunked coupé au milieu -> EXCEPTION NON RATTRAPÉE http.client.IncompleteRead » (seuls OSError et ValueError sont rattrapés, l. 116), fichier de 0 octet laissé.

Dans le premier cas, la machine dira « défaut : fichier illisible » ou « durée … » pour un clip qui est peut-être bon sur le serveur. L'adresse du résultat n'est conservée nulle part pour le reprendre.

**Conséquence.** Une prise payée et peut-être bonne est rejetée et comptée dans les trois, puis repayée. Dans le second cas, l'outil s'arrête avant d'afficher l'adresse.

**Correction proposée.**

Comparer la taille reçue à l'en-tête Content-Length, rattraper http.client.HTTPException, télécharger sous un nom provisoire puis renommer, et garder l'adresse du résultat au registre (voir V-13) pour reprendre sans repayer.

**Vérificateur.** Extrait exact (l. 114) ; seuls OSError et ValueError sont rattrapés (l. 116). Les deux cas sont reproduits sur 127.0.0.1 par appel direct de rendu.telecharger depuis une copie (Python 3.13.18). Précision : dans « lancer », le rendu est déjà inscrit avant le téléchargement (l. 350), donc la porte se ferme dans les deux cas ; ce qui se perd est l'adresse du résultat (jamais écrite au registre) et, dans le premier cas, une prise peut-être bonne comptée comme défaut.

Preuve du vérificateur :

```
« Content-Length 1000, 100 envoyés -> True 100 octets » ; « chunked coupé -> EXCEPTION http.client IncompleteRead | fichier 0 octets ».
```

### Ce que le vérificateur ajoute

Deux points manqués dans le périmètre des verrous, tous deux reproduits sur copie.

1. /home/user/Dodoli---Public/outils/rendu.py l. 390 (« choix = retenus(lignes, lot(prod)) ») et l. 399-400 : la signature d'une scène signe ce qui est retenu AU MOMENT de la signature, pas ce que contenait le montage que Kamil a regardé. Rien ne lie « noter --scene » au fichier EP01_A_VERIFIER_scene_N.mp4 (ni liste des clips montés, ni comparaison de dates). Essai : scène 0 en lot, montage « --a-verifier » produit ; ensuite l'agent rejette EP01_002_v1, génère EP01_002_v2 (« Machine : ok »), écrit « --rien-a-redire » ; puis signature de la scène -> « 5 plans vérifiés à la main par Kamil » et le registre porte « EP01_002_v2.mp4 | CONFORME | Kamil | vérifié sur la scène montée « 0. Accroche » », alors que ce clip est plus récent que le montage (clip 00:18:01.63, montage 00:18:01.38) et n'y a jamais figuré. Un plan que Kamil n'a pas vu devient « vérifié à la main » (A2). Gravité : important, à corriger avant la phase 3. Décision : Kamil (verrou de signature). Piste : le montage « --a-verifier » écrit la liste exacte des fichiers montés, et « noter --scene » refuse si un fichier retenu n'y est pas ou est plus récent.

2. /home/user/Dodoli---Public/outils/rendu.py l. 327-330 : « lancer --bloc » ne regarde que le nombre de prises. Sur un bloc déjà vérifié à la main, une nouvelle prise payante part sans refus ni avertissement. Essai : EP01_001_v1 « CONFORME | Kamil », porte ouverte, « lancer --bloc EP01_001 --accord "Jasmine essai" » -> « Plan enregistré : media/ep01/clips/EP01_001_v2.mp4 ». Gravité : mineur (une prise). Décision : Kamil.

Correction au relecteur, déjà portée dans V-06 : la commande de phase 0 « voir --cout » sans « --bloc » ne joint aucune image (EP01_001 part en mode t2v).

Méthode : toutes les expériences ont été faites sur des copies sous /tmp/claude-0/s/549322996591/scratchpad/agents/verif-verrous/, avec une fausse commande locale, sans réseau ni compte. Dans le dépôt réel je n'ai fait que lire ; j'y ai lancé « git status » deux fois, ce qui a pu rafraîchir .git/index sans toucher à aucun fichier suivi. Le fichier d'aide de la commande (/tmp/claude-0/s/549322996591/scratchpad/higgsfield_cli_1.2.5_aide.txt) a été lu tel que déposé, et recoupé avec l'extraction des chaînes du binaire ; je n'ai pas relancé la commande. Rien dans ce rapport ne vient de la mémoire de l'utilisateur.

## 2. Les 102 prompts du pilote

Les 102 prompts ont été lus en entier. `python outils/verif.py --episode 1` ne signale aucune erreur : tout ce qui suit passe la machine aujourd'hui.

Contrôles mécaniques sans défaut :
- 16 blocs en t2v, aucun ne porte de personnage.
- 4 images jointes au plus (EP01_007), sous les 6 visés par le kit.
- Prompt le plus long : 1 297 caractères (plafond 1 400).
- Comptes « exactly N » justes partout, y compris l'élément double Choka et Agave ; « @Image N » bien numérotés.
- Aucune réplique de plus de 10 mots, aucun chevauchement, aucune CHANSON dans SPEECH, aucun mot du lexique ni mot d'écriture proscrit.

Le défaut le plus coûteux : 7 des 8 blocs du test GO / NO-GO portent au moins un défaut de prompt (EP01_002, 004, 011, 027, 028, 085, 099). Seul EP01_083 est propre. Le test serait payé sur des prompts qui échouent pour une autre raison que celle qu'il mesure.

25 constats : 4 bloquants (tous dans le test), 14 importants, 7 mineurs. Les familles principales :
- **Action qui ne se lit pas seule** : « the news », « the pale path », « the leaf », « the pink feather », « still ».
- **Lieu contredit par l'action** : la branche et les trois arbres de Ti-Jacques sur une crête de bruyère sans arbre.
- **Son écrit comme son** : EP01_038 et EP01_012 n'ont presque rien de visible.
- **SPEECH impossible à montrer** : personnage endormi, tête dans la crevasse, silhouette, reflet.
- **Ligne de caméra qui porte de l'action** : `verif.py` ne le voit pas.
- **Plusieurs couleurs pour Ti-Jacques** dans un même plan.
- **Mots qui dessinent ce qu'ils nomment** : « the audience », « Little highland birds ».

34 reformulations ont été passées en mémoire dans `composition.pieces` / `composer` et contre `verif.INTERDITS` : aucune ne déclenche un interdit, et PROPS et l'étiquette de couleur sortent comme attendu. Les constats renvoient à ces 34 par « éprouvée » ; toute autre réécriture proposée ne l'a pas été. Aucun fichier du dépôt n'a été écrit.

Non signalé car déclaré connu : accessoires et décors « SANS IMAGE » (kit §4), images officielles avec décor, noms de studios retirés, tailles en mots à éprouver sur EP01_027. Aucune note de mémoire n'a servi.

| Id | Gravité | Contre-vérification | Sujet |
|---|---|---|---|
| EP01_002 | important | confirmé | Test GO/NO-GO : Ti-Jacques sur « a branch » alors que le lieu est une corniche, œuf jamais posé |
| EP01_085 | important | confirmé | Test GO/NO-GO : une seconde lumière dans l'action de Mano contredit LIGHTING |
| EP01_027 | important | confirmé | Ti-Jacques a plusieurs couleurs dans un même plan (dont le bloc qui teste les tailles) |
| EP01_011-a | important | confirmé | La ligne de caméra porte de l'action, un sujet ou un lieu (9 blocs, dont deux du test) |
| EP01_004 | important | confirmé | Test GO/NO-GO : « still », et un panorama dans un gros plan en contre-plongée |
| EP01_023 | important | confirmé | « The golden shell » sans œuf dans le prompt : PROPS absent, lecture « coquillage » possible |
| EP01_058 | important | confirmé | Actions qui ne se lisent pas seules : état, objet ou lieu hérité du bloc d'avant (7 blocs) |
| EP01_066 | important | confirmé | La solution de Dodoli au bassin ne se comprend pas : « the leaf » non posée, geste illisible |
| EP01_084 | important | confirmé | « the pink feather » / « the glowing feather » jamais située dans 4 prompts |
| EP01_045 | important | confirmé | Branche et « trois arbres » de Ti-Jacques sur une crête de bruyère sans arbre |
| EP01_101 | important | confirmé | « wave goodbye to the audience » : un public nommé peut apparaître à l'image |
| EP01_020 | important | confirmé | SPEECH demandé à un personnage endormi, caché, minuscule ou réduit à une silhouette (10 blocs) |
| EP01_075 | important | confirmé | Réplique calée à 0,6 s alors que l'action la place à la fin du plan (4 blocs nets) |
| EP01_053 | important | confirmé | Deux personnages « in frame » avec tailles et réplique, alors que l'action ne montre qu'un reflet |
| EP01_032 | important | confirmé | Une liste de trois actions dans un seul bloc (et quatre autres blocs chargés) |
| EP01_007 | important | confirmé | verif.py mesure un prompt qui n'est pas celui qui part (86 blocs sur 102) |
| EP01_051 | mineur | incertain | Des oiseaux hors de la petite faune admise, dans un plan sans image jointe |
| EP01_038 | mineur | confirmé | Sons écrits comme sons, sans rien de visible (6 blocs, dont deux presque entièrement sonores) |
| EP01_081 | mineur | confirmé | L'action regarde « the cliff top behind him » alors que le lieu annoncé est le haut de la falaise |
| EP01_031 | mineur | confirmé | La demi-coquille passe du nid de fougères au sentier rocheux |
| EP01_100 | mineur | confirmé | Lumière ou heure écrite dans l'action : trois cas qui concurrencent LIGHTING, huit qui la doublent |
| EP01_060 | mineur | confirmé | La plaque L06 garde « warm glow coming from inside » après la sortie de l'éclat |
| EP01_090 | mineur | confirmé | Formulations ambiguës ou figurées qu'un moteur peut dessiner au pied de la lettre |
| EP01_012 | mineur | confirmé | Répliques à signaler, sans les réécrire : absent nommé, majuscules |
| EP01_072 | mineur | réfuté | Gestes au bord du vide ou vers l'eau, imitables : à trancher avant de payer |

### EP01_002 — Test GO/NO-GO : Ti-Jacques sur « a branch » alors que le lieu est une corniche, œuf jamais posé

- Gravité : important (relecteur : bloquant) · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 27
- Extrait :

```
@TiJacques walks calmly along a branch, then freezes, his skin flashing bright red as both eyes swivel to the egg.
```

La LOCATION envoyée est « narrow ledge of dark basalt high on a sheer mountain cliff, a sea of clouds far below… ». L'action met le sujet sur « a branch » sans la relier à la corniche. « the egg » n'est posé nulle part : PROPS le décrit, rien ne dit où il est. L'image jointe de Ti-Jacques a pour décor « jungle turquoise, branche » (production/elements/references/A_LIRE.txt). verif.py laisse passer.

**Conséquence.** Le modèle a deux lieux et la branche de l'image de référence à recopier : plan en jungle probable, œuf placé au hasard. Le bloc teste le changement de couleur ; il échouerait sur le décor. Une prise de 8 s perdue et un test faussé.

**Correction proposée.**

@TiJacques walks calmly along a low lichen-draped branch above the dark basalt ledge, then freezes, his skin flashing bright red as both eyes swivel down to a golden egg resting on the ledge. (éprouvée : PROPS œuf conservé, étiquette sans couleur)

**Vérificateur.** Extrait exact (decoupage.txt:27). Sur une copie, « rendu.py voir --bloc EP01_002 » donne bien la corniche en LOCATION, « a branch » dans l'action, et l'œuf décrit en PROPS sans être situé. verif.py sort en code 0. Deux réserves. (1) « Deux lieux » est exagéré : la plaque L01 contient déjà des arbres, une branche y a sa place. « Plan en jungle probable » ne se vérifie pas sans rendu. (2) Le vrai enjeu est ailleurs : le kit §5 étape 1 se sert de ce bloc pour juger si le décor de l'image officielle (« jungle turquoise, branche ») est recopié. Une branche demandée par l'action brouille ce diagnostic, et la correction proposée la garde. Gravité ramenée à « important » : c'est un bloc de phase 2, rien n'empêche la phase 1, et l'image clé passe avant la vidéo.

Preuve du vérificateur :

```
Prompt envoyé : « LOCATION: narrow ledge of dark basalt high on a sheer mountain cliff, a sea of clouds far below, wind-shaped highland cloud-forest trees draped with lichen, patches of red laterite. SHOT 1, single continuous shot, 8 s: Wide shot, static. Ti-Jacques walks calmly along a branch, then freezes, his skin flashing bright red as both eyes swivel to the egg. » A_LIRE.txt : « Ti-Jacques : jungle turquoise, branche. » Kit l.155-156 : « Sur EP01_002, deux fois […] Le décor de l'image officielle est-il recopié ? »
```

### EP01_085 — Test GO/NO-GO : une seconde lumière dans l'action de Mano contredit LIGHTING

- Gravité : important (relecteur : bloquant) · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 136
- Extrait :

```
@Mano lands on a rock, calm and dignified, golden light behind him.
```

Le prompt envoyé porte à la fois « golden light behind him » dans l'action et « LIGHTING: sunset, low orange sun from the left, long warm shadows ». Deux directions (derrière, à gauche) et deux teintes (doré, orangé). verif.py ne contrôle la lumière que dans la ligne de caméra : il laisse passer.

**Conséquence.** Un contre-jour met Mano en silhouette. Le bloc teste justement sa casquette et ses ailes dégradées : elles deviennent illisibles et la prise de 13 s ne dit rien.

**Correction proposée.**

@Mano lands on a rock and folds his wings, calm and dignified. (éprouvée)

**Vérificateur.** Extrait exact (decoupage.txt:136). Le prompt envoyé porte deux directions de lumière. La règle existe (kit §3 l.84). verif.py ne contrôle la lumière que dans la ligne de caméra (verif.py:126), et le test de la lumière unique (tests/test_base.py:152-160) ne regarde que « sunset » et « night » dans l'action. La mise en silhouette de Mano reste une conjecture sans rendu. La leçon mesurée (docs/137) portait sur deux heures différentes, pas sur deux directions à la même heure. Bloc de phase 2 : « important ».

Preuve du vérificateur :

```
Prompt envoyé : « SHOT 1, single continuous shot, 13 s: Low angle. Mano lands on a rock, calm and dignified, golden light behind him. LIGHTING: sunset, low orange sun from the left, long warm shadows. » Kit l.84 : « Une seule lumière : heure, direction, ombres ». « python outils/verif.py » : code 0, aucune erreur.
```

### EP01_027 — Ti-Jacques a plusieurs couleurs dans un même plan (dont le bloc qui teste les tailles)

- Gravité : important (relecteur : bloquant) · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 64
- Extrait :

```
@TiJacques shakes his head fast, his skin cycling through colours; @Dodoli giggles and tries to copy him.
```

Le kit §3 écrit « Ti-Jacques n'a qu'une couleur par plan » (leçon docs/151 : quatre couleurs offertes, une tirée au sort). Trois blocs en demandent plusieurs :
- EP01_027 (l. 64) : « cycling through colours ». Cette formule n'est pas dans intentions_couleur de canon/serie.json, et l'intention de sa réplique est vide dans plans.json.
- EP01_062 (l. 107) : « @TiJacques's skin turns yellow, then blue ».
- EP01_098 (l. 153) : « skin flashing every colour ».
EP01_047 (l. 88) enchaîne deux couleurs nommées (« fades from red to orange »).
À noter, sans savoir si c'est voulu : l'étiquette remet « emerald green skin » dès le bloc suivant (047 finit orange, 048 s'ouvre vert dans la même scène). verif.py laisse passer.

**Conséquence.** EP01_027 est le bloc du test qui éprouve les tailles relatives. La couleur tirée au sort y ajoute une seconde cause d'échec, contre la règle du test « une seule chose changée à la fois ». EP01_062 dépend de l'ordre jaune puis bleu pour ses trois répliques : si le modèle n'en rend qu'une, le plan est à refaire.

**Correction proposée.**

- EP01_027 : @TiJacques shakes his head fast, his skin flashing bright yellow; @Dodoli giggles and shakes his head too. (éprouvée)
- EP01_062 : couper en deux blocs, jaune puis bleu, le second en « + », en gardant 13 s au total.
- EP01_098 : une seule couleur, par exemple « skin flashing bright yellow ».
Les répliques ne changent pas.

**Vérificateur.** Les quatre extraits sont exacts (l.64, 107, 153, 88) et la règle du kit existe (l.85). L'intention de la réplique de 027 est bien vide dans plans.json, et 048 reprend bien « emerald green skin ». Mais la base se contredit plus qu'elle n'est en défaut : canon/serie.json enregistre comme intentions voulues « flashing every colour » (sursaut, 098), « turns yellow » (inquiétude puis apaisement, 062) et « red to orange » (047). Le jeu des couleurs de 062 est le « jeu avec le public » de la fiche de l'épisode. Seule la formule de 027 est hors canon. La leçon docs/151 portait sur l'étiquette, pas sur une action qui décrit un changement. La grille §7 ne rejette que le changement « sans que l'action le dise » : « cycling through colours » ne fait donc pas rejeter la prise. Effet de bord de la correction proposée pour 027 : l'intention de la feuille de voix devient « alerte » pour « Ah non ! Ami. Juste ami. ».

Preuve du vérificateur :

```
plans.json EP01_027 : 'intention': ''. EP01_062 : intention « inquiétude puis apaisement ». EP01_098 : « sursaut ». serie.json:147 « flashing every colour », :155 « turns yellow ». Kit l.241 : « Ti-Jacques change de couleur sans que l'action le dise ». Après correction sur copie, EP01_027 : intention « alerte ».
```

### EP01_011-a — La ligne de caméra porte de l'action, un sujet ou un lieu (9 blocs, dont deux du test)

- Gravité : important (relecteur : bloquant) · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 40
- Extrait :

```
12|medium shot, the birds drop into frame|@ChokaAgave drop onto a branch, chattering excitedly and pointing with their wings.
```

Le prompt envoyé dit deux fois la même chose : « Medium shot, the birds drop into frame. Choka and Agave drop onto a branch ». camera_fautive de verif.py ne cherche qu'une lumière ou un second cadrage : il laisse passer. Même défaut ailleurs :
- EP01_042 (l. 83) : « medium shot, the birds crash into frame ».
- EP01_054 (l. 97) : « medium shot, both facing camera », puis l'action « turn to the camera ». Ils sont déjà de face et se tournent.
- EP01_099 (l. 154) : « far wide shot on the lava field », puis « Far away on the dark lava field… far off ». Le lieu est dit trois fois avec LOCATION.
- EP01_019 (l. 52) : « close-up two-shot with egg », pour exactly 1 personnage.
- EP01_062 (l. 107) : « two-shot, facing camera ».
- EP01_101 (l. 156) : « medium shot, facing camera ».
- EP01_075 (l. 124) : « slow pan from his face to the grass ».
- EP01_081 (l. 130) : « slow tilt up from his hands to his face ». Dans ces deux derniers, « his » précède le sujet.

**Conséquence.** EP01_011 teste « exactement deux oiseaux » : « the birds » puis « Choka and Agave » peuvent se lire comme deux groupes. « two-shot » appelle un second personnage dans un plan qui en compte un. EP01_011 et EP01_099 sont dans le test.

**Correction proposée.**

Ne garder que le cadre et son mouvement, la mise en scène allant dans l'action :
- 011, 042, 054, 101 : « medium shot »
- 099 : « far wide shot »
- 019 : « close-up »
- 062 : « two-shot »
- 075 : « close-up, slow pan »
- 081 : « close-up, slow tilt up »
Action de 099 : On the dark lava field, a half-eaten guava rolls past two black rocks and tiny @GrosLouis wiggles between them. (éprouvée)
Étendre camera_fautive pour bloquer ce cas reviendrait à Kamil.

**Vérificateur.** Les neuf lignes de caméra citées sont exactes (l.40, 83, 97, 154, 52, 107, 156, 124, 130). verif.py les laisse passer : camera_fautive ne cherche qu'une lumière ou un second cadrage (verif.py:34-41). Le cas le plus solide est 019 : « two-shot » avec « exactly 1 » dans le même prompt. Trois réserves. « From his face to the grass » et « from his hands to his face » décrivent un mouvement de caméra, ce que la règle admet. La lecture « deux groupes d'oiseaux » en 011 est une conjecture, face à « exactly 2, the complete cast ». Le relevé est incomplet : trois autres lignes portent aussi un sujet (« close-up on the leaf pouch » l.106, « close-up on the pouch » l.115 et 126). Blocs de phase 2 et 3, rien de démontré sans rendu : « important ».

Preuve du vérificateur :

```
Prompt envoyé 011 : « Medium shot, the birds drop into frame. Choka and Agave drop onto a branch, chattering excitedly… ». Prompt envoyé 019 : « Characters present in frame: Ti-Jacques, exactly 1 […] Close-up two-shot with egg. » Prompt envoyé 099 : « Far wide shot on the lava field. Far away on the dark lava field, […] tiny Gros-Louis, far off ». CLAUDE.md : « La ligne de caméra ne dit que le cadre et son mouvement ».
```

### EP01_004 — Test GO/NO-GO : « still », et un panorama dans un gros plan en contre-plongée

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 29
- Extrait :

```
@TiJacques, still bright red, stretches his curled tail and catches the egg just before the edge, holding tight to a sturdy root, clouds rolling far below.
```

Trois défauts que verif.py laisse passer :
- « still » renvoie au bloc d'avant, que le modèle ne voit pas. EP01_003 (l. 28) a le même : « @TiJacques, still bright red, scrambles after it ».
- Le cadre est « Low angle close-up », avec la LOCATION proche « a flat ledge of dark basalt with red laterite grit in its cracks ». L'action demande pourtant « clouds rolling far below » : une contre-plongée ne voit pas ce qui est en dessous, et un cadrage serré a le sol proche.
- Trois choses à la fois dans un gros plan : la queue attrape, la main tient la racine, les nuages roulent.

**Conséquence.** Le bloc teste « gros plan, queue qui rattrape l'œuf ». Le modèle peut élargir pour montrer les nuages, ou couper : docs/heritage.md note que les cadrages serrés coupent plus souvent.

**Correction proposée.**

- EP01_004 : @TiJacques, bright red, grips a sturdy root with both hands and stretches his curled tail to catch the rolling egg at the rim of the flat basalt ledge. (éprouvée)
- EP01_003 : retirer « still » (« @TiJacques, bright red, scrambles after it »).
Le bord lui-même relève du constat EP01_072.

**Vérificateur.** Extraits exacts (l.29 et l.28). Le point fort : composition.py retire le panorama de LOCATION en cadrage serré (composition.py:90, règle du kit l.83 « dix tirages, dix échecs »), et l'action le remet avec « clouds rolling far below », en contre-plongée. « Still » est sans grand risque : le modèle rend simplement « bright red ». La correction proposée se construit et passe verif.py sur copie.

Preuve du vérificateur :

```
Prompt envoyé : « LOCATION: a flat ledge of dark basalt with red laterite grit in its cracks. SHOT 1, single continuous shot, 10 s: Low angle close-up. Ti-Jacques, still bright red, stretches his curled tail and catches the egg just before the edge, holding tight to a sturdy root, clouds rolling far below. » heritage.md:87 : « Les cadrages serrés coupent plus souvent (13 % en plan rapproché, 0 % en très large) ».
```

### EP01_023 — « The golden shell » sans œuf dans le prompt : PROPS absent, lecture « coquillage » possible

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 60
- Extrait :

```
The golden shell opens into an aurora of colours washing over the cliff walls, and three glowing shell shards spin up into the sky.
```

Le motif d'OeufDore (« \begg\b… ») ne voit pas « shell » : le prompt t2v envoyé n'a en PROPS que « Each shard is… ». « The golden shell » se lit alors seul, sans œuf. Même mot sans ancrage dans :
- EP01_025 (l. 62) : « the golden speckled shell ».
- EP01_031 (l. 70) : « the open half of the golden shell ».
Autre point, dont je ne sais pas s'il est voulu : ce bloc passe en L01 (corniche), alors que l'œuf a été posé dans le nid L02 en EP01_009 et s'y fend en EP01_022. verif.py laisse passer.

**Conséquence.** C'est le moment waouh de l'acte : un coquillage doré ou une coquille sans forme d'œuf à 14 s. Sans description commune, la coquille change entre 023, 025 et 031.

**Correction proposée.**

- EP01_023 : A golden egg cracks open into an aurora of colours washing over the cliff walls, and three glowing shell shards spin up into the sky. (éprouvée : PROPS reçoit l'œuf entier, juste puisque l'œuf s'ouvre pendant le plan)
- EP01_025 : In the bottom half of a golden speckled eggshell sits newborn @Dodoli with a small curved piece of eggshell resting on top of his head; he blinks and sneezes a puff of glitter. (éprouvée : « eggshell » ne déclenche pas l'œuf entier)
- EP01_031 : @Dodoli stands up in the open bottom half of a golden eggshell, wobbles, and lands back on his bottom. (éprouvée)
Le choix L01 ou L02 pour 023 revient à Kamil.

**Vérificateur.** Extraits exacts (l.60, 62, 70). Le motif de l'œuf (accessoires.json:5) ne voit pas « shell », et le prompt t2v de 023 n'a que les éclats en PROPS. Le saut L01/L02 est réel : l'œuf est posé en L02 (l.38) et s'y fend (l.59), 023 porte « |L01 ». Deux réserves. La lecture « coquillage » est atténuée : PROPS dit déjà « eggshell ». Surtout, la correction dite « éprouvée » pour 023 casse un test de la base : elle fait entrer l'œuf entier dans 023, alors que tests/test_base.py:120 pose « après l'éclosion, plus d'œuf à l'image ». Vu sur copie : construire.py et verif.py passent, unittest échoue. La correction ne relève donc pas du seul agent tant que ce choix n'est pas rouvert.

Preuve du vérificateur :

```
Prompt envoyé 023 (mode t2v) : « PROPS: Each shard is a curved golden piece of eggshell the size of a leaf, glowing warmly. […] Extreme wide shot. The golden shell opens into an aurora of colours… ». Après correction sur copie : « FAIL: test_l_oeuf_est_joint_a_chaque_plan_qui_le_montre — AssertionError: Lists differ: ['EP01_023'] != [] ».
```

### EP01_058 — Actions qui ne se lisent pas seules : état, objet ou lieu hérité du bloc d'avant (7 blocs)

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 103
- Extrait :

```
@TiJacques pulls on @Dodoli's feet, the little legs stretching comically long, then @Dodoli pops out and both roll onto a cushion of moss.
```

Rien dans ce prompt ne dit que Dodoli est coincé la tête dans la crevasse : « pops out » n'a pas d'objet. Même famille, que verif.py laisse passer :
- EP01_064 (l. 111) : « stretches his curled tail across the way ». Le chemin de qui ? Dodoli n'est pas dans le plan.
- EP01_055 (l. 98) : « points down the pale path ». Un chemin pâle, alors que ce sont les fleurs qui le sont.
- EP01_076 (l. 125) : « In the lull ».
- EP01_070 (l. 117) : « looks up at the windy cliff top where the third shard blinks », avec une LOCATION de bassin et un vent invisible.
- EP01_044 (l. 85) : « looks at the pale flowers ».
- EP01_030 (l. 67) : « taps the water… the reflection… the puddle », aucun n'est posé.

**Conséquence.** Le modèle improvise ce qu'il ne peut pas savoir : Dodoli tiré par les pieds en plein air, un chemin blanc, une queue tendue vers rien. Une prise perdue par bloc.

**Correction proposée.**

- 058 : @TiJacques pulls on the feet of @Dodoli, who is stuck head first in the rock crevice; the little legs stretch comically long, then @Dodoli pops out and both roll onto a cushion of moss.
- 064 : @TiJacques, skin a serious deep blue, stretches his curled tail out straight above the flat stone edge of the pool.
- 055 : @TiJacques points with his curled tail down a path lined with pale grey flowers and @Dodoli follows him.
- 076 : While the tall grass stands still, @Dodoli stays well back on the flat rock and hooks the clump of fern with a long stem, bending it toward him while @TiJacques holds him; the glowing shard rolls out to them.
- 070 : @TiJacques looks up at a high cliff top far above the ferns, where a tiny golden light blinks; his skin turns pale.
- 044 : « looks at pale grey flowers beside the path ».
- 030 : « taps a rain puddle with his foot; his own reflection breaks… ».
Les cinq premières sont éprouvées.

**Vérificateur.** Les sept extraits sont exacts (l.103, 111, 98, 125, 117, 85, 67) et la règle existe (« Une action se lit seule »). Vérifié dans les prompts envoyés : 064 n'a qu'un personnage (« exactly 1 ») et « across the way » ne désigne rien ; 070 garde la LOCATION du bassin. Deux réserves. Pour 058, la LOCATION (vue large, car « side view ») nomme déjà la crevasse : seul « coincé » manque. La correction « éprouvée » de 070 retire la chaîne « looks up at the windy cliff top », dont deux tests se servent : unittest échoue sur copie. « Une prise perdue par bloc » reste une estimation.

Preuve du vérificateur :

```
Prompt envoyé 058 : « LOCATION: narrow mossy rock crevice at the foot of a dark basalt wall, warm glow coming from inside. […] Side view. Ti-Jacques pulls on Dodoli's feet […] then Dodoli pops out ». Prompt 064 : « Close-up. Ti-Jacques stretches his curled tail across the way ». Après correction de 070 sur copie : « AssertionError: 0 != 1 : looks up at the windy cliff top » (tests/test_base.py:242 et :250).
```

### EP01_066 — La solution de Dodoli au bassin ne se comprend pas : « the leaf » non posée, geste illisible

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 113
- Extrait :

```
Sitting safely on the flat edge beside @TiJacques, @Dodoli patiently steers the leaf with a long stem and lifts the shard out of the water on it.
```

« the leaf » vient du bloc d'avant (EP01_065, « a floating leaf »). EP01_063 place l'éclat « at the bottom of the ankle-deep rock pool » : une feuille qui flotte, guidée depuis le bord, ne peut pas le soulever du fond. Un lecteur humain ne voit pas le geste non plus. verif.py laisse passer.

**Conséquence.** C'est l'instant où le héros trouve la solution de la scène 7, sur 14 s. Le modèle inventera un geste, sans doute Dodoli dans l'eau, ce que la scène veut justement éviter.

**Correction proposée.**

Sitting safely on the flat edge beside @TiJacques, @Dodoli holds a long stem and gently pushes a broad floating leaf under the glowing shard in the ankle-deep water, then draws leaf and shard to the edge. (éprouvée)
La mécanique de la solution est à confirmer par l'auteur.

**Vérificateur.** Extrait exact (l.113). « The leaf » n'est posée que dans le bloc d'avant (l.112 « a floating leaf »), et l.110 place l'éclat « at the bottom of the ankle-deep rock pool ». Le prompt envoyé de 066 ne contient ni feuille flottante ni fond. L'incohérence mécanique (une feuille qui flotte soulève un objet posé au fond) se lit sans rendu. La solution du héros relève bien de l'auteur. La correction proposée se construit et passe verif.py sur copie.

Preuve du vérificateur :

```
Prompt envoyé 066 : « Medium side shot. Sitting safely on the flat edge beside Ti-Jacques, Dodoli patiently steers the leaf with a long stem and lifts the shard out of the water on it. » decoupage.txt:110 : « The second shard shines at the bottom of the ankle-deep rock pool ».
```

### EP01_084 — « the pink feather » / « the glowing feather » jamais située dans 4 prompts

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 135
- Extrait :

```
@Dodoli looks down at the glowing feather, amazed.
```

L'étiquette de Dodoli dit seulement « a rainbow spiral on his chest ». La plume rose n'est située que dans EP01_028 et EP01_083 (« one pink feather of his chest spiral »). Elle arrive avec « the » et sans lieu dans :
- EP01_084 (l. 135).
- EP01_093 (l. 146) : « the pink feather glows softly ».
- EP01_100 (l. 155) : « the pink feather lights up his face ».
- EP01_101 (l. 156) : « The pink feather and the three shards glow ».
verif.py laisse passer.

**Conséquence.** Une plume peut apparaître au sol, en l'air ou sur la crête de Dodoli. Le motif de fin de chaque épisode (thème de la plume) ne raccorde pas d'un plan à l'autre.

**Correction proposée.**

- 084 : @Dodoli looks down at the glowing pink feather in his chest spiral, amazed.
- 093 : @Dodoli and @TiJacques lie back in the fern nest while fireflies drift and one pink feather of the chest spiral of @Dodoli glows softly.
- 100 : @Dodoli's eyes pop open and one pink feather of his chest spiral lights up his face.
- 101 : voir le constat EP01_101.
Toutes éprouvées.

**Vérificateur.** Les quatre extraits sont exacts (l.135, 146, 155, 156). L'étiquette de Dodoli ne dit que « a rainbow spiral on his chest » (personnages.json). La plume n'est rattachée à la spirale que dans 028 (l.65) et 083 (l.134). Le prompt envoyé de 084 ne dit pas où est la plume. L'endroit où le modèle la mettrait reste une conjecture, mais le manque est un fait et la correction ne coûte rien.

Preuve du vérificateur :

```
Prompt envoyé 084 : « CHARACTERS: @Image 1 is Dodoli, the round fluffy dodo chick with a rainbow spiral on his chest and a yellow-to-pink crest. […] Close-up. Dodoli looks down at the glowing feather, amazed. » decoupage.txt:21 : « thème de la plume : 5 notes claires (rendez-vous de chaque épisode) ».
```

### EP01_045 — Branche et « trois arbres » de Ti-Jacques sur une crête de bruyère sans arbre

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 86
- Extrait :

```
@TiJacques grips his branch with all his claws, skin red, shaking his head.
```

La scène 4 est en L04. Sa vue large est « wide windswept ridge path above a sea of clouds, low heather and mossy rocks, sheer green cliff walls in the distance », son sol proche « a ridge path of dark rock with low heather and moss » : aucun arbre. Or :
- EP01_045 : « his branch ».
- EP01_047 (l. 88, plan rapproché) : « looks at his three trees… and he climbs down », sans dire de quoi il descend.
- EP01_048 (l. 89, gros plan) : « picks one leaf from his favourite tree ».
- EP01_051 (l. 94) : « a fallen branch beside the path ».
verif.py laisse passer.

**Conséquence.** Le modèle dessine soit la crête sans arbre (Ti-Jacques agrippé à rien), soit un arbre différent à chaque plan. La réplique « mes trois arbres » perd son image sur 37 s de scène.

**Correction proposée.**

Deux voies, à choisir.
(a) Ajouter les trois petits arbres à la plaque L04, ou créer une plaque pour ces plans (canon).
(b) Écrire l'arbre dans chaque action :
- 045 : @TiJacques grips the branch of a small wind-shaped tree beside the ridge path with all his claws, skin red, shaking his head.
- 047 : On a low branch, @TiJacques looks around at his three small wind-shaped trees, then at @Dodoli; his skin fades from red to orange and he climbs down the trunk.
- 048 : @TiJacques picks one leaf from a small wind-shaped tree beside the path and tucks it under his arm, looking back once.
Les trois sont éprouvées.

**Vérificateur.** Extraits exacts (l.86, 88, 89, 94). La scène 4 est bien en L04 (l.82), et ni la vue large ni le sol proche de L04 ne contiennent d'arbre (lieux.json:20-21). Les prompts envoyés de 045, 047 et 048 demandent « his branch », « his three trees », « his favourite tree » sur une crête de bruyère. Le total de 37 s est exact (12 + 12 + 13). Le choix entre modifier la plaque et réécrire les actions touche le canon : il revient bien à Kamil.

Preuve du vérificateur :

```
Prompt envoyé 045 : « LOCATION: wide windswept ridge path above a sea of clouds, low heather and mossy rocks, sheer green cliff walls in the distance. […] Medium shot. Ti-Jacques grips his branch with all his claws, skin red, shaking his head. » Prompt 048 : « LOCATION: a ridge path of dark rock with low heather and moss. […] picks one leaf from his favourite tree ».
```

### EP01_101 — « wave goodbye to the audience » : un public nommé peut apparaître à l'image

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 156
- Extrait :

```
The pink feather and the three shards glow one after another while @Dodoli and @TiJacques wave goodbye to the audience.
```

« the audience » nomme un public. La leçon docs/96 de docs/heritage.md : « for very young children » avait mis une douzaine d'enfants humains dans l'image. « the three shards » n'est pas situé non plus (la poche n'est pas nommée). Moindre, et non vérifié : « turn to the camera » (EP01_054, l. 97) et « looks at the camera » (EP01_062, l. 107) nomment une caméra. verif.py laisse passer.

**Conséquence.** Des spectateurs, peut-être des enfants réels, dans le dernier plan à personnages du pilote (15 s) : rejet certain pour un contenu jeunesse.

**Correction proposée.**

One pink feather of the chest spiral of @Dodoli and the three shards glow one after another while @Dodoli and @TiJacques look straight ahead and wave goodbye. (éprouvée)
Caméra : « medium shot ».

**Vérificateur.** Extrait exact (l.156). Le mot « audience » part bien dans le prompt, et la leçon citée existe (heritage.md:68). Elle portait sur la formule de style, mais l'analogie tient : un public nommé peut être dessiné. « Rejet certain » est trop fort : l'apparition de spectateurs ne se vérifie pas sans rendu. « The three shards » n'est en effet pas situé (PROPS ne porte que l'éclat, pas la poche). « Turn to the camera » (l.97) et « looks at the camera » (l.107) existent, le relecteur les donne lui-même comme non vérifiés.

Preuve du vérificateur :

```
Prompt envoyé 101 : « Medium shot, facing camera. The pink feather and the three shards glow one after another while Dodoli and Ti-Jacques wave goodbye to the audience. » heritage.md:68 : « “for very young children” a mis une douzaine d'enfants humains sur la coulée de lave ».
```

### EP01_020 — SPEECH demandé à un personnage endormi, caché, minuscule ou réduit à une silhouette (10 blocs)

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/composition.py`, ligne 78
- Extrait :

```
if qui in VOIX and VOIX[qui][0]["element"] in els:
```

La composition écrit la réplique dès que le personnage est nommé dans l'action, même si son bec ne peut pas se voir ou si l'action dit le contraire :
- EP01_020 (découpage l. 55) : « sleeps curled around the softly glowing egg », avec « At 0.6s Ti-Jacques says ».
- EP01_057 (l. 102) : la tête dans la crevasse, « his bottom sticking out ».
- EP01_013 (l. 42) : « hides his face behind both little hands ».
- EP01_053 (l. 96) : simple reflet dans une goutte.
- EP01_021 (l. 56) : « the silhouette of @Mano glides… across the big round moon ».
- EP01_005 (l. 30) : « Huge aerial pull-back. Tiny… ».
- EP01_099 (l. 154) : « tiny @GrosLouis, far off ».
- EP01_028 (l. 65) : gros plan sur une plume du torse.
- EP01_100 (l. 155) : très gros plan sur les yeux.
- EP01_094 (l. 147) : « hums softly with his beak barely open ».
verif.py ne contrôle pas ce cas.

**Conséquence.** Pour faire parler le personnage, le modèle le réveille, lui sort la tête de la crevasse, lui découvre le visage ou recadre sur lui (coupure dans un plan continu). Sinon la section SPEECH ne sert à rien et brouille le prompt. EP01_028 et EP01_099 sont dans le test.

**Correction proposée.**

Permettre à l'auteur de marquer une réplique « posée au mixage » : un signe dans decoupage.txt que composition.py lit pour ne pas l'écrire dans SPEECH, comme il le fait déjà pour les voix hors champ. À défaut, pour EP01_020, écrire Ti-Jacques éveillé puis qui ferme les yeux. Aucune réplique n'est à toucher.

**Vérificateur.** Extrait exact (composition.py:78). Les dix blocs ont été vérifiés dans les prompts envoyés : chacun porte « At 0.6s … says » alors que l'action cache, endort ou éloigne le locuteur. La base n'a qu'un moyen d'écarter une réplique du prompt : l'absence du personnage dans l'action (commentaire « hors champ : la voix se pose au mixage »). Le kit compte ces plans parmi les « 81 des 102 plans [qui] montrent un personnage qui parle ». Ce que fera le modèle (réveiller, recadrer) reste une conjecture. Toucher composition.py relève bien de Kamil.

Preuve du vérificateur :

```
Prompt envoyé 020 : « Slow overhead shot. Ti-Jacques sleeps curled around the softly glowing egg under a sky full of stars. […] SPEECH: At 0.6s Ti-Jacques says in French: “Juste cette nuit. Après, je rentre.” ». Prompt 057 : « gets stuck with his bottom sticking out […] SPEECH: At 0.6s Dodoli says ». Prompt 021 : « the silhouette of Mano glides silently across the big round moon […] SPEECH: At 0.6s Mano says ».
```

### EP01_075 — Réplique calée à 0,6 s alors que l'action la place à la fin du plan (4 blocs nets)

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 124
- Extrait :

```
DODOLI: Un... deux... trois... l'herbe se relève !
```

Sans « @secondes », construire.py cale la première réplique à 0,6 s (ligne 105 : « cur = t + 0.6 »). Le prompt envoyé dit donc « At 0.6s Dodoli says » sur un plan de 14 s où l'herbe ne se relève qu'à la fin. Même décalage dans :
- EP01_034 (l. 73) : « Attends-moi ! », avant que le papillon ne parte.
- EP01_037 (l. 76) : « Do... do... li ! », avant les deux hoquets.
- EP01_046 (l. 87) : « Tu viens, ami ? », avant de partir, trébucher et se retourner.
L'en-tête du découpage prévoit le calage « après avoir vu le plan », mais l'instant est écrit dans le prompt de la première prise payée. verif.py laisse passer.

**Conséquence.** Le bec bouge au début, la cause arrive dix secondes plus tard. Au mixage, la voix doit suivre le bec : la réplique tombe à contretemps, ou le plan se refait.

**Correction proposée.**

Poser un calage provisoire avant la première prise :
- 075 : « DODOLI@8: »
- 034 : « DODOLI@7: »
- 037 : « DODOLI@6: »
- 046 : « DODOLI@9: »
Chacun finit avant la fin du bloc selon la formule de construire.py. Ce sont des estimations, à corriger après le plan. Le texte des répliques ne change pas.

**Vérificateur.** Extrait exact (l.124) et mécanisme exact (construire.py:105 « cur = t + 0.6 »). Sur 075, la réplique finit vers 4,1 s d'un plan de 14 s où l'herbe ne se relève qu'à la fin. La base connaît ce défaut par construction : le calage se fait « après avoir vu le plan » (en-tête l.4, kit §6 l.219-223), et la méthode des bouches est une décision ouverte de canon/ecarts.md. Le constat reste utile pour ces quatre blocs, où le sens de la réplique dépend d'un événement tardif. Les quatre calages proposés ont été éprouvés sur copie : construire.py les accepte, aucune réplique ne déborde.

Preuve du vérificateur :

```
Prompt envoyé 075 : « …until the grass slowly stands back up. […] SPEECH: At 0.6s Dodoli says in French: “Un... deux... trois... l'herbe se relève !” ». Après calage sur copie : 075 de 8,0 à 11,54 s sur 14 ; 034 de 7,0 à 8,44 sur 13 ; 037 de 6,0 à 8,28 sur 12 ; 046 de 9,0 à 11,28 sur 13.
```

### EP01_053 — Deux personnages « in frame » avec tailles et réplique, alors que l'action ne montre qu'un reflet

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 96
- Extrait :

```
A single dew drop slides down a fern frond, showing @Dodoli and @TiJacques upside down inside it.
```

Le prompt envoyé joint deux images et écrit « Characters present in frame: Dodoli, Ti-Jacques, exactly 2 », « Heights compared with Dodoli: Ti-Jacques two thirds », puis une réplique de Dodoli. Tout cela pour un très gros plan d'une goutte. « inside it » peut aussi se lire au sens propre : les deux personnages dans la goutte. La LOCATION proche (« a ridge path of dark rock with low heather and moss ») n'a pas de fougère. verif.py laisse passer.

**Conséquence.** Le modèle doit choisir entre la goutte et deux personnages entiers qui parlent : plan large à deux avec une goutte en décor, ou deux miniatures enfermées dans l'eau. 12 s perdues.

**Correction proposée.**

A single dew drop slides down a fern frond; the tiny upside-down reflections of @Dodoli and @TiJacques shimmer on its surface. (éprouvée)
La réplique reste hors SPEECH si le constat EP01_020 est retenu.

**Vérificateur.** Extrait exact (l.96). Le prompt envoyé joint deux images, compte deux personnages, compare leurs tailles et date une réplique, pour un très gros plan sur une goutte. La LOCATION proche de L04 n'a pas de fougère. « Inside it » peut se lire au sens propre. Ce que le modèle choisira reste une conjecture, mais la contradiction interne du prompt est un fait. La correction proposée se construit et passe verif.py sur copie.

Preuve du vérificateur :

```
Prompt envoyé 053 : « Characters present in frame: Dodoli, Ti-Jacques, exactly 2, the complete cast of this shot. Heights compared with Dodoli: Ti-Jacques two thirds. LOCATION: a ridge path of dark rock with low heather and moss. […] Extreme close-up. A single dew drop slides down a fern frond, showing Dodoli and Ti-Jacques upside down inside it. […] SPEECH: At 0.6s Dodoli says in French: “C'est grand, ici.” »
```

### EP01_032 — Une liste de trois actions dans un seul bloc (et quatre autres blocs chargés)

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 71
- Extrait :

```
@Dodoli makes three comic tries: tumbling head over tail, bouncing on both feet, sliding on moss, each ending in a new funny pose.
```

Règle du projet : un bloc = un plan continu et une action ; « le moteur illustre la liste » (docs/164). Ici trois essais, trois poses, et « tries » sans objet : essayer quoi ? Marcher, mais ce n'est pas écrit. Blocs chargés de la même façon :
- EP01_019 (l. 52) : l'œuf tremble deux fois, trois tapes, trois tremblements.
- EP01_047 (l. 88) : regarde, regarde, change de couleur, descend.
- EP01_046 (l. 87) : part, trébuche, se relève, se retourne.
- EP01_007 (l. 34) : cinq personnages « hop one by one… each doing the little two-step dance ».
verif.py laisse passer.

**Conséquence.** Sur 14 s, le modèle coupe entre les trois essais ou n'en rend qu'un. Selon docs/heritage.md, plus le plan est long, plus il coupe.

**Correction proposée.**

EP01_032, en un seul mouvement : @Dodoli tries to walk on the rocky path: he bounces on both feet, slides on a cushion of moss and ends flat on his back, feet in the air, delighted. (éprouvée)
Ou deux blocs de 7 s, le second en « + ». Les autres blocs sont à alléger de la même façon si le test montre des coupures.

**Vérificateur.** Extrait exact (l.71), et les quatre autres blocs cités aussi (l.52, 88, 87, 34). La règle applicable est celle du kit l.86 (« Un bloc = un plan continu, une action »). La leçon docs/164 citée porte sur une liste de lieux, pas d'actions : l'appui est un peu forcé. La fiche de l'épisode confirme que « tries » veut dire marcher, et soutient la chute proposée. Passer de trois essais à un seul change ce que le plan raconte : c'est bien à Kamil.

Preuve du vérificateur :

```
Prompt envoyé 032 : « Side tracking shot. Dodoli makes three comic tries: tumbling head over tail, bouncing on both feet, sliding on moss, each ending in a new funny pose. » canon/fiches.json:5 : « "essai": "Dodoli veut marcher et finit les quatre fers en l'air" ».
```

### EP01_007 — verif.py mesure un prompt qui n'est pas celui qui part (86 blocs sur 102)

- Gravité : important (relecteur : mineur) · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/verif.py`, ligne 128
- Extrait :

```
if len(b["prompt"]) > serie["prompt_max_caracteres"]:
```

Le champ « prompt » de plans.json est composé sans image jointe (« Ti-Jacques is the small round… »). rendu.py envoie « @Image N is… » plus « Identity locked to each reference, ignore the reference backdrop. ». Les deux textes diffèrent sur 86 blocs, de 75 à 105 caractères : EP01_007 fait 1 192 caractères dans plans.json et 1 297 à l'envoi. La longueur et les mots interdits sont donc contrôlés sur le texte non envoyé. Rien n'est faux aujourd'hui : 1 297 reste sous 1 400 et les ajouts ne contiennent aucun interdit.

**Conséquence.** La marge réelle est de 103 caractères, pas de 208. Un bloc à cinq images plus long passerait verif.py et dépasserait le plafond à l'envoi.

**Correction proposée.**

Faire contrôler par verif.py le texte tel que rendu.py le compose, ou retrancher la surcharge des références du plafond.

**Vérificateur.** Reproduit sur copie avec composition.composer et les images que rendu.py joindrait aujourd'hui : 86 blocs sur 102 diffèrent, de 75 à 105 caractères ; EP01_007 fait 1 192 caractères dans plans.json et 1 297 à l'envoi. Aucun mot interdit dans les 102 textes envoyés. Je relève la gravité, parce que le relecteur n'a compté que l'état actuel. La phase 1 fait adopter des planches d'accessoires et de décors, et le kit prévoit une image STYLE jointe à tous les plans : composition.py ajoute alors « shows this place: » et la phrase de style. Avec toutes les références et STYLE, EP01_007 atteint 1 392 caractères : 8 sous le plafond, que verif.py croit tenu avec 208 de marge. La limite réelle du modèle n'est pas lisible sans compte (kit l.37, à comparer en phase 0).

Preuve du vérificateur :

```
Sortie du script sur copie : « blocs différents: 86 sur 102 / écarts min/max: 75 105 / max plans: (1192, 'EP01_007') / max envoyé: (1297, 'EP01_007') ». Pire cas calculé : « toutes refs + STYLE: […] (1392, 'EP01_007') » ; sans STYLE : 1 324. verif.py:128 : « if len(b["prompt"]) > serie["prompt_max_caracteres"]: ».
```

### EP01_051 — Des oiseaux hors de la petite faune admise, dans un plan sans image jointe

- Gravité : mineur (relecteur : important) · contre-vérification : **incertain** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 94
- Extrait :

```
Little highland birds and bright butterflies hop and flutter in rhythm along a fallen branch beside the path.
```

CLAUDE.md limite la petite faune aux papillons, lucioles et libellules ; « tout autre animal se demande », et jamais un animal qui ressemble à un personnage. Ici, des petits oiseaux sans espèce, en mode t2v. La série a des personnages petits oiseaux ronds (Choka et Agave, Tec-Tec). canon/ecarts.md n° 10 place le tuit-tuit du pilote dans la bande-son, pas à l'image. verif.py laisse passer.
Les autres animaux nommés sont admis : papillon (034), libellules (067, 069), lucioles (093).

**Conséquence.** Des oiseaux qui ressemblent à Choka et Agave, sans eux, dans la scène où ils n'apparaissent pas. Le plan serait à rejeter à la grille (« est-ce le bon ? ») : 13 s perdues.

**Correction proposée.**

Bright butterflies flutter in rhythm above the low heather beside the path, rising and dipping together. (éprouvée)
Ou garder les oiseaux, si Kamil les accorde, en nommant une espèce du canon bien distincte des personnages.

**Vérificateur.** L'extrait est exact (l.94) et le bloc part bien en t2v. Mais la règle est citée de façon trop étroite. CLAUDE.md dit « celle de canon/monde/ et des scripts d'origine (papillons, lucioles, libellules) », et canon/monde/faune.json contient des petits oiseaux des Hauts : tuit-tuit (l.41), zoizo blan (l.115), tec-tec (l.258). Le titre « hors de la petite faune admise » est donc réfuté. Reste le second motif : des oiseaux sans espèce, en texte seul, peuvent ressembler à Tec-Tec ou à Choka et Agave. Cela ne se juge que sur un rendu. La piste utile est celle que le relecteur donne en repli : nommer une espèce du canon, distincte des personnages.

Preuve du vérificateur :

```
CLAUDE.md : « Petite faune : celle de `canon/monde/` et des scripts d'origine (papillons, lucioles, libellules) ; tout autre animal se demande. » faune.json:54 : « Tuit-tuit — the Réunion cuckooshrike, a small grey-and-white forest songbird found ONLY on the massif around Roche Écrite ». Prompt envoyé 051 (t2v) : « Little highland birds and bright butterflies hop and flutter in rhythm along a fallen branch beside the path. »
```

### EP01_038 — Sons écrits comme sons, sans rien de visible (6 blocs, dont deux presque entièrement sonores)

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 77
- Extrait :

```
@TiJacques repeats the new name, delighted; on a branch above him, @ChokaAgave flap and squawk it back, arguing with each other.
```

Dans EP01_038, tout est son (« repeats », « squawk it back », « arguing ») et « the new name » renvoie au bloc d'avant. Même famille :
- EP01_012 (l. 41) : « fly off shouting the news… as the news travels ».
- EP01_011 (l. 40) : « chattering excitedly and pointing with their wings », sans dire vers quoi (l'œuf n'est pas dans ce prompt).
- EP01_040 (l. 79) : « Belly rumbling ».
- EP01_094 (l. 147) : « hums softly », alors que SPEECH lui fait dire une réplique à 0,6 s.
- EP01_037 (l. 76) : « sings ». L'effet visible y est donné, le mot reste.
Le kit §3 prévient : le son est coupé, et un « hum » écrit peut devenir des notes dessinées. verif.py laisse passer.

**Conséquence.** Des plans sans action lisible (038, 012), ou des notes de musique et des ondes dessinées dans l'image. EP01_011 est dans le test.

**Correction proposée.**

- 038 : @TiJacques looks up with a wide delighted smile; on a branch above him, @ChokaAgave flap their wings and bob their heads at each other, beaks opening in turn.
- 012 : @ChokaAgave fly off over the tall tree ferns, beaks wide open; far away, the fern fronds shake one clump after another in a line across the forest.
- 011 : @ChokaAgave drop onto a branch, beaks opening fast, each pointing a wing down at the fern nest below.
- 040 : @Dodoli pats his round belly, then spots a ripe yellow-green guava with a small bite already taken on the moss; he waits while @TiJacques checks it.
- 094 : @Dodoli, eyes half closed, rocks gently with his beak barely open while @TiJacques sways slowly beside him.
Toutes éprouvées.

**Vérificateur.** Les six extraits sont exacts (l.77, 41, 40, 79, 147, 76) et la règle est écrite dans l'en-tête du découpage (l.3) et dans le kit (l.99-100). Mais « plans sans action lisible » est exagéré. 012 montre l'envol et les fougères qui frémissent en chaîne, soit exactement l'effet visible demandé. 038 montre « flap », et ses trois personnages ont chacun une réplique en SPEECH : « squawk » y vaut « bec qui parle ». Le seul cas net est 094 : « hums softly with his beak barely open » à côté d'une réplique à 0,6 s, et « hum » est le mot que le kit signale. « News » en 012 mérite d'être retiré, les corrections proposées le font.

Preuve du vérificateur :

```
Prompt envoyé 094 : « Dodoli, eyes half closed, hums softly with his beak barely open while Ti-Jacques sways gently beside him. […] SPEECH: At 0.6s Dodoli says in French: “C'était quoi, avant mon œuf ?” ». Prompt 012 : « fly off shouting the news; far away, the ferns rustle one after another as the news travels ». Kit l.100 : « un “hum” écrit dans l'action peut devenir des notes dessinées ».
```

### EP01_081 — L'action regarde « the cliff top behind him » alors que le lieu annoncé est le haut de la falaise

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 130
- Extrait :

```
@TiJacques looks at his own trembling hands, then up at the cliff top behind him, surprised and proud as his skin turns gold.
```

EP01_080 (l. 129) fait redescendre les deux amis (« walk back from the cliff top »), mais 081 et 082 restent en L08. La LOCATION envoyée pour 081 est « a safe flat rock with a strong root, set back from the cliff edge » : c'est le sommet. L'action place pourtant le sommet derrière et au-dessus de lui. verif.py laisse passer.

**Conséquence.** Une falaise qui se dresse derrière un personnage censé être dessus : géographie fausse par rapport aux blocs 071 à 079.

**Correction proposée.**

Soit donner à 081 et 082 un décor en contrebas (colonne décor de la ligne), soit ne pas nommer le sommet : @TiJacques looks at his own trembling hands, then lifts his head, surprised and proud as his skin turns gold. (éprouvée, caméra « close-up, slow tilt up »)

**Vérificateur.** Extrait exact (l.130). 080 fait redescendre les deux amis (l.129 « walk back from the cliff top »), mais 081 et 082 restent en L08. Le prompt envoyé de 081 pose Ti-Jacques sur le rocher du sommet et lui fait regarder « the cliff top behind him ». La réplique « J'étais tout là-haut » suppose qu'il est plus bas. Incohérence de géographie visible à la lecture.

Preuve du vérificateur :

```
Prompt envoyé 081 : « LOCATION: a safe flat rock with a strong root, set back from the cliff edge. […] Ti-Jacques looks at his own trembling hands, then up at the cliff top behind him ». lieux.json:40 : « high cliff top with a clump of fern near the edge, a strong root and a safe flat rock set back from the edge ».
```

### EP01_031 — La demi-coquille passe du nid de fougères au sentier rocheux

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 70
- Extrait :

```
@Dodoli stands up in the open half of the golden shell, wobbles, and lands back on his bottom.
```

EP01_025 (l. 62) montre Dodoli dans sa coquille en L02 (« sheltered hollow of soft fern… »). EP01_031 ouvre la scène 3 en L03 : la LOCATION envoyée est « rocky highland path with a clear rain puddle, cushions of emerald moss, young tree ferns », et Dodoli y est encore dans la coquille. verif.py laisse passer.

**Conséquence.** Faux raccord visible au montage entre 030 et 031 : la coquille a changé d'endroit sans que Dodoli ait marché.

**Correction proposée.**

Ajouter « |L02 » en fin de la ligne 70 pour garder le nid sur ce seul bloc, ou confirmer que le saut de lieu est voulu.

**Vérificateur.** Extrait exact (l.70). 025 montre la coquille en L02 (l.62), et 031 ouvre la scène 3 en L03 avec Dodoli encore dans la coquille. Le constat est même en dessous de la réalité, voir oublis : en 029-030, Dodoli est déjà sorti et se sert de sa patte au bord d'une flaque, avant de « découvrir » ses pattes en 031.

Preuve du vérificateur :

```
Prompt envoyé 031 : « LOCATION: rocky highland path with a clear rain puddle, cushions of emerald moss, young tree ferns. […] Dodoli stands up in the open half of the golden shell ». Prompt 025 : « LOCATION: sheltered hollow of soft fern between mossy basalt rocks under tall tree ferns. […] In the bottom half of the golden speckled shell sits newborn Dodoli ».
```

### EP01_100 — Lumière ou heure écrite dans l'action : trois cas qui concurrencent LIGHTING, huit qui la doublent

- Gravité : mineur · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 155
- Extrait :

```
In the dark, @Dodoli's eyes pop open and the pink feather lights up his face.
```

Concurrence avec LIGHTING :
- EP01_100 : « In the dark », contre « night, deep blue moonlight from above ».
- EP01_078 (l. 127) : un arc-en-ciel géant, sous « soft flat grey light under drifting mist ».
- EP01_021 (l. 56) : la lune est dans le cadre et Mano en silhouette, contre « moonlight from above ».
Simple doublon, cohérent avec LIGHTING :
- EP01_005 (l. 30) : « as the sun rises ».
- EP01_018 (l. 51) : « catch the sunset ».
- EP01_020 (l. 55) : « under a sky full of stars », en plongée.
- EP01_036 (l. 75) : « morning light beaming ».
- EP01_088 (l. 139) : « the orange sky ».
- EP01_089 (l. 140) : « The sunset spreads ».
- EP01_093 (l. 146) : « the night nest ».
- EP01_102 (l. 157) : « at night ».
Autre doublon : EP01_050 (l. 93) et EP01_056 (l. 99) redisent la LOCATION mot pour mot dans l'action. verif.py laisse passer.

**Conséquence.** Risque faible pour les doublons. Pour 100, le noir complet efface Dodoli. Pour 078, l'arc-en-ciel sort terne.

**Correction proposée.**

- 100 : retirer « In the dark ».
- 078 : écrire la percée, par exemple « The mist parts, a shaft of sun breaks through and a giant rainbow arches across the whole cliff » (non éprouvée).
- 036 : retirer « morning light beaming and ».
Les autres peuvent attendre le test.

**Vérificateur.** Les treize extraits sont exacts (l.155, 127, 56, 30, 51, 55, 75, 139, 140, 146, 157, 93, 99). La base tolère expressément les doublons cohérents : son test n'exige que l'accord entre « sunset » ou « night » de l'action et LIGHTING. Les trois « concurrences » sont réelles à la lecture. Leurs effets (Dodoli effacé, arc-en-ciel terne) restent des conjectures.

Preuve du vérificateur :

```
Prompt envoyé 100 : « Extreme close-up. In the dark, Dodoli's eyes pop open and the pink feather lights up his face. LIGHTING: night, deep blue moonlight from above. » Prompt 078 (t2v) : « The mist opens into a giant rainbow across the whole cliff. LIGHTING: late afternoon, soft flat grey light under drifting mist. » tests/test_base.py:158-160 : « for moment in ("sunset", "night") […] self.assertIn(moment, lumiere.lower(), b["id"]) ».
```

### EP01_060 — La plaque L06 garde « warm glow coming from inside » après la sortie de l'éclat

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `canon/lieux.json`, ligne 30
- Extrait :

```
narrow mossy rock crevice at the foot of a dark basalt wall, warm glow coming from inside
```

La vue large de L06 décrit un état de l'histoire : la lueur de l'éclat dans la crevasse. EP01_059 (découpage l. 104) le sort (« fishes out the glowing shard »). La même LOCATION repart pourtant dans EP01_060 (l. 105) et EP01_062 (l. 107), où l'éclat est dehors puis dans la poche. C'est aussi une lumière écrite dans LOCATION, à côté de « soft green light » en LIGHTING.

**Conséquence.** Une crevasse qui luit encore après qu'on en a retiré la lumière : petit faux raccord sur deux plans.

**Correction proposée.**

Retirer « warm glow coming from inside » de la plaque L06 : la lueur est déjà portée par l'action de 057 et par PROPS.

**Vérificateur.** Extrait exact (canon/lieux.json:30). 059 sort l'éclat de la crevasse (l.104), et la même vue large, avec sa lueur, repart dans les prompts envoyés de 060 et 062. C'est aussi une lumière écrite dans LOCATION à côté de celle de LIGHTING. Modifier la plaque touche le canon : c'est à Kamil.

Preuve du vérificateur :

```
Prompt envoyé 060 : « LOCATION: narrow mossy rock crevice at the foot of a dark basalt wall, warm glow coming from inside. […] The shard touches a pale flower […] LIGHTING: midday in the undergrowth, soft green light filtering down through the fronds. » Même LOCATION dans le prompt de 062.
```

### EP01_090 — Formulations ambiguës ou figurées qu'un moteur peut dessiner au pied de la lettre

- Gravité : mineur · contre-vérification : **confirmé** · décide : agent
- Où : `production/ep01/decoupage.txt`, ligne 141
- Extrait :

```
@TiJacques sits beside @Dodoli, skin calm blue, both looking at the far lagoon.
```

- EP01_090 : « skin calm blue » suit « Dodoli » ; l'apposition peut colorer Dodoli. « the far lagoon » est un mot marin sur la crête L04, comme « the far sea horizon » en EP01_095 (l. 148). La leçon docs/144 dit que le vocabulaire marin fait peindre la mer ; ici la mer lointaine semble voulue.
- EP01_035 (l. 74) : « beams » peut se lire comme des rayons.
- EP01_065 (l. 112) : « eyes light up with an idea », en plongée où les yeux ne se voient pas.
- EP01_028 (l. 65, bloc du test) : « flickers faintly », lueur ou frémissement ?
verif.py laisse passer.

**Conséquence.** Un Dodoli bleu, des yeux qui s'allument, un lagon au pied de la crête : défauts isolés, une prise chacun.

**Correction proposée.**

- 090 : @TiJacques, his skin calm blue, sits beside @Dodoli, both looking at the far lagoon. (éprouvée)
- 035 : « smiles wide as his skin turns sunny green ».
- 065 : « @Dodoli lifts his head, wings up ».
- 028 : « glows faintly for a moment, then dims ».

**Vérificateur.** Les extraits sont exacts (l.141, 148, 74, 112, 65). Dans le prompt envoyé de 090, « skin calm blue » suit bien « Dodoli ». La mer lointaine est voulue ici : 089 montre le lagon en L11, et la leçon docs/144 admet « lagoon » là où la mer est voulue. Les lectures au pied de la lettre (« beams », « eyes light up », « flickers ») sont plausibles mais ne se vérifient pas sans rendu. La correction de 090 se construit sur copie et garde l'intention « calme ».

Preuve du vérificateur :

```
Prompt envoyé 090 : « Two-shot, side. Ti-Jacques sits beside Dodoli, skin calm blue, both looking at the far lagoon. » heritage.md:73 : « “waves”, “lagoon” seulement où la mer est voulue ». Après correction sur copie : intention de la réplique = « calme ».
```

### EP01_012 — Répliques à signaler, sans les réécrire : absent nommé, majuscules

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 41
- Extrait :

```
AGAVE: Ti-Jacques a pondu !
```

Le SPEECH de EP01_012 nomme Ti-Jacques, absent du plan (« Choka, Agave, exactly 2 »). Celui de EP01_038 (l. 77) nomme trois fois Dodoli, absent (« Dodoli ? », « Dodu-lit ! », « Mais non, Dodoli ! »). EP01_097 (l. 152) envoie une réplique tout en capitales : « DIS-LE MOINS FORT ! ». Je n'ai pas pu vérifier si un nom placé entre guillemets fait apparaître le personnage. verif.py laisse passer.

**Conséquence.** Risque faible : l'absent peut apparaître, ou les capitales être écrites à l'image. À surveiller à la grille de contrôle de ces trois blocs.

**Vérificateur.** Extrait exact (l.41). Le SPEECH envoyé de 012 nomme Ti-Jacques, absent d'un plan fermé sur « Choka, Agave, exactly 2 ». Celui de 097 porte bien « DIS-LE MOINS FORT ! » en capitales. Petite inexactitude pour 038 : « Dodoli » y est dit deux fois, la troisième réplique est « Dodu-lit ! ». L'effet d'un nom entre guillemets ne se vérifie pas sans rendu, le relecteur le dit lui-même. Ce sont des répliques : à signaler, pas à réécrire.

Preuve du vérificateur :

```
Prompt envoyé 012 : « Characters present in frame: Choka, Agave, exactly 2 […] SPEECH: At 0.6s Agave says in French: “Ti-Jacques a pondu !” ». Prompt 038 : « At 0.6s Ti-Jacques says in French: “Dodoli ?” At 2.4s Choka says in French: “Dodu-lit !” At 4.2s Agave says in French: “Mais non, Dodoli !” ». Prompt 097 : « “DIS-LE MOINS FORT !” ».
```

### EP01_072 — Gestes au bord du vide ou vers l'eau, imitables : à trancher avant de payer

- Gravité : mineur (relecteur : important) · contre-vérification : **réfuté** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 121
- Extrait :

```
@Dodoli hurries forward, a gust pushes him back and loose pebbles skitter toward the edge.
```

CLAUDE.md demande « aucun geste dangereux imitable », et canon/ecarts.md n° 8 a déjà remplacé une corniche par une souche basse à l'épisode 11. Restent dans le pilote :
- EP01_072 : le poussin court vers le bord d'une falaise dans les rafales.
- EP01_003 (l. 28) : course sur « the slope of the ledge », avec la LOCATION « narrow ledge… high on a sheer mountain cliff ».
- EP01_004 (l. 29) : « catches the egg just before the edge ».
- EP01_063 (l. 110) : « bounces on the edge, ready to jump », réplique « Je saute ! ». Le saut est nommé, le modèle peut le montrer.
- EP01_057 (l. 102) : se coince la tête la première dans une crevasse.
La scène 8 est par ailleurs bien tenue (« safe flat rock set back from the edge » en 073, 075, 076). verif.py ne contrôle pas ce point.

**Conséquence.** Un plan réussi techniquement mais refusé à la relecture « contenu pour enfants » : la prise est payée pour rien. EP01_004 est dans le test.

**Correction proposée.**

- 063 : The second shard shines at the bottom of the ankle-deep rock pool; @Dodoli bounces on his toes on the flat stone edge, wings out, eyes fixed on the shard. (éprouvée ; la réplique reste)
- 072 : @Dodoli takes two quick steps across the flat rock, a gust pushes him back onto his bottom and loose pebbles skitter away through the tall grass. (éprouvée)
- 003 et 004 : garder le péril de l'accroche ou l'éloigner du bord, au choix de l'auteur.

**Vérificateur.** Les extraits sont exacts, mais la question « à trancher » l'est déjà dans le canon, que le relecteur n'a pas consulté. La fiche de l'épisode 1 fait de l'œuf qui roule vers le vide l'accroche (003, 004), et du bord de falaise la leçon de sécurité : 072 est l'approche que 073 corrige (« DODOLI ! Recule ! », puis Ti-Jacques le tient). Le bassin est écrit « ankle deep » dans la plaque, et « Je saute ! » reçoit aussitôt « Stop. On regarde d'abord. ». Ce n'est pas le cas de l'écart n° 8, où le héros sautait réellement d'une corniche. Reste un point de rédaction, mineur : « ready to jump » nomme le saut, que le modèle peut dessiner ; la reformulation proposée pour 063 est raisonnable. 057 (tête dans la crevasse) n'est traité nulle part.

Preuve du vérificateur :

```
canon/fiches.json:4 : « "accroche": "L'œuf roule vers le vide, Ti-Jacques le rattrape avec sa queue" » ; :12 : « "securite": "Au bord d'une falaise, on recule et on reste avec un grand" ». lieux.json:35 : « shallow clear rock pool, ankle deep ». decoupage.txt:111 : « TI-JACQUES: Stop. On regarde d'abord. »
```

### Ce que le vérificateur ajoute

1) Des corrections dites « éprouvées » cassent trois tests de la base. Elles n'ont été passées qu'à construire.py et verif.py, alors que CLAUDE.md exige que unittest passe avant tout commit. Reproduit sur copie (48 remplacements appliqués, base saine à 64 tests OK) : « Ran 64 tests — FAILED (failures=3) ». La correction de 023 (« A golden egg cracks open… ») contredit tests/test_base.py:120, « self.assertEqual([i for i in avec if i > "EP01_022"], []) # après l'éclosion, plus d'œuf à l'image ». La correction de 070 supprime la chaîne « looks up at the windy cliff top », que tests/test_base.py:242 et :250 exigent une fois exactement dans le découpage. Ces deux corrections demandent donc de toucher aux tests, et pour 023 de rouvrir un choix de la base.

2) Ordre du récit entre 026 et 031, que le relecteur n'a vu que comme un saut de lieu (EP01_031). Dodoli est déjà sorti de sa coquille et se sert de sa patte en 029-030 (production/ep01/decoupage.txt:66-67, « finds his own reflection in a rain puddle », « taps the water with his foot […] peeks behind the puddle »). Ces deux plans sont dans la scène L02, dont la plaque n'a pas de flaque : la flaque appartient à L03 (canon/lieux.json:15). Puis, en 031 (decoupage.txt:70), il « stands up in the open half of the golden shell » et dit « Des pattes ! ». À signaler à l'auteur : déplacer 029-030 après 031, ou changer leur décor.

3) Le canon de l'épisode n'a pas été consulté. canon/fiches.json:4 (accroche : l'œuf roule vers le vide) et :12 (sécurité : « Au bord d'une falaise, on recule et on reste avec un grand ») tranchent déjà l'essentiel de EP01_072. canon/monde/faune.json:41, :115 et :258 (tuit-tuit, zoizo blan, tec-tec) contredisent la lecture « papillons, lucioles, libellules seulement » de EP01_051.

État du dépôt : rien n'y a été écrit. Toutes les expériences ont été faites sur deux copies sous /tmp/claude-0/s/549322996591/scratchpad/agents/verif-prompts/ (copie et copie2). Aucun appel payant, aucun --accord.

## 3. Cohérence des documents, du canon et du pilote

Base cohérente sur l'essentiel, mais 1 piège payant, 12 points à régler avant les phases 1 à 3, et 27 décisions ouvertes. Dépôt non modifié (git status identique avant et après) ; rien d'envoyé, aucun --accord.

Ce qui tient (vérifié par calcul ou par les outils) :
- Pilote : 102 blocs, 1200 s, blocs de 8 à 15 s, 120 répliques, 486 mots (« environ 490 »), réplique la plus longue 8 mots. `python outils/verif.py` rend le code 0.
- Test GO / NO-GO : les 8 blocs existent, totalisent 92 s (8+10+12+10+12+15+13+12) et couvrent les 5 personnages du pilote. Ce que le kit dit de chacun correspond au bloc réel.
- Fichiers dérivés : 120 sous-titres identiques aux 120 répliques (textes et temps), feuilles de voix 53+44+6+6+5+5+1 = 120, 102 bruitages, 13 repères de musique sommant à 1200 s, 24 lignes de droits, chapitres de publication.md exacts.
- Arithmétique du kit (§2, §5) et du rapport : aucune erreur trouvée. Recalculé : 9 600 / 21 600 / 8 400 / 19 200 ; 644 / 736 / 1 656 ; 2 208 / 4 968 ; tableau des 7 modèles (crédits et dollars) ; 46 800 à 281 000 ; 5 à 31 fois ; 306 rendus, 44 par jour, 10 h ; 44 $ et 1 276 $ ; 350 € ; 12 553 plans, 1 046 min, médiane 13, 10 épisodes à 20 min.
- Toutes les options citées dans les documents existent dans les `--help` des outils. Les 5 personnages du pilote ont une image de référence ; 86 entrées de monde, 28 personnages, 72 fiches.

Ce qui ne tient pas, du plus grave au moins grave :
- C-01 : l'exemple de commande copié tel quel paie EP01_001 sous un accord qui nomme EP01_002.
- Avant la phase 1 : statut des 8 images officielles (C-03), modèle d'image non vérifié et sans estimation de coût (C-04), planches Gros-Louis et Choka & Agave contradictoires (C-07, C-08), mot d'accord (C-10), dépôt entièrement hors git (C-12).
- Avant la phase 2 : EP01_002 ne peut pas répondre à sa première comparaison (C-05), le protocole dépasse la limite de trois prises et le coût annoncé (C-06).
- Avant la phase 3 : continuité flaque / coquille (C-09), contenu pour enfants (C-13), faits à faire relire (C-14).

Non vérifié : la visibilité GitHub (pas de requête extérieure), l'identifiant `nano_banana_flash` et les options de la commande `higgsfield` (non installée ici), les prix (aucun compte), les tests unitaires (non lancés).

Mémoire : aucune note à lire, rien d'utilisé.

| Id | Gravité | Contre-vérification | Sujet |
|---|---|---|---|
| C-01 | bloquant | confirmé | L'exemple de commande paie EP01_001 sous un accord qui nomme EP01_002 |
| C-OUVERT | bloquant | confirmé | Inventaire des décisions ouvertes, de la plus bloquante à la moins bloquante |
| C-12 | bloquant | confirmé | Toute la base est hors git, et le dépôt est annoncé public |
| C-03 | important | confirmé | Les 8 images « officielles » : la base dit à la fois qu'elles font foi et que les vraies fiches sont ailleurs |
| C-04 | important | confirmé | Planches et images clés : modèle d'image en dur, hors des cinq points de la phase 0, sans estimation de coût |
| C-06 | important | confirmé | Test GO / NO-GO : les six comparaisons dépassent la limite de trois prises et le coût annoncé ; couverture étroite |
| C-07 | important | confirmé | Planche de Gros-Louis : trois consignes qui se contredisent sur les yeux et les mains |
| C-08 | important | confirmé | Planche de Choka & Agave : « one character » pour deux oiseaux |
| C-09 | important | confirmé | Continuité du pilote : la flaque avant les premiers pas, dans le mauvais décor ; les « trois arbres » sur une crête sans arbre |
| C-10 | important | confirmé | Mot d'accord : « Jasmine » seul, ou « équivalent explicite » |
| C-11 | important | confirmé | Les images payées (planches, images clés) n'ont ni prompt, ni modèle, ni crédits au journal : A4 et A8 intenables |
| C-13 | important | confirmé | Contenu pour enfants : ce que le découpage désamorce déjà, et ce qui reste à décider |
| C-14 | important | confirmé | Faits sur La Réunion et la nature dans le pilote : liste à faire relire (rien n'est tranché ici) |
| C-05 | mineur | confirmé | EP01_002 ne peut pas dire si le décor de la référence est recopié : l'action demande elle-même une branche |
| C-15 | mineur | confirmé | Blocs du pilote qui contredisent les règles d'écriture du kit |
| C-16 | mineur | confirmé | Commande de musique et droits : un « bond » qui n'existe plus, une reprise chantée sans repère, un « chœur d'enfants », pas de ligne pour les auteurs |
| C-17 | mineur | confirmé | Descripteurs d'accessoires qui nomment une chose absente par comparaison de taille |
| C-18 | mineur | confirmé | canon/monde : deux corrections annoncées qui ne sont pas (entièrement) dans les données |
| C-19 | mineur | confirmé | Rythme : trois grilles différentes, et l'objectif du pilote arrive vers 8 minutes |
| C-20 | mineur | confirmé | Petites divergences entre documents |

### C-01 — L'exemple de commande paie EP01_001 sous un accord qui nomme EP01_002

- Gravité : bloquant · contre-vérification : **confirmé** · décide : agent
- Où : `README.md`, ligne 43
- Extrait :

```
py outils\rendu.py lancer --accord "Jasmine, EP01_002"
```

Même exemple dans docs/kit_higgsfield.md:174 : « python outils/rendu.py lancer --accord "Jasmine, EP01_002"           # payant : UN plan ». Aucun des deux ne passe `--bloc`. Sans `--bloc`, outils/rendu.py:233-234 prend « le prochain plan à faire : ni retenu, ni en quarantaine ». Vérifié : `python outils/rendu.py voir` affiche aujourd'hui « EP01_001 · 0. Accroche · 8 s · seedance_2_5 720p · mode t2v · son coupé ». Le texte de l'accord n'est pas comparé au bloc : rendu.py:319 ne teste que s'il est vide.

**Conséquence.** La commande copiée telle quelle génère et facture EP01_001, alors que l'accord inscrit au registre nomme EP01_002. La ligne suivante de l'exemple (`noter --bloc EP01_002`, README:44, kit:175-176) échoue faute de fichier, et EP01_001 reste en attente d'un regard : la porte se ferme. En phase 2, aucun des 8 blocs du test n'est « le prochain plan ».

**Correction proposée.**

Ajouter `--bloc EP01_002` aux exemples (README:42-44, kit:173-176) et écrire les commandes de la phase 2 avec `--bloc`. En option, faire refuser par `lancer` un accord qui ne contient pas l'identifiant du bloc : cela touche le verrou d'accord, donc décision de Kamil.

**Vérificateur.** Extraits exacts (README.md:43, docs/kit_higgsfield.md:174) et effet reproduit sur une copie, avec une fausse commande locale à la place de `higgsfield` : rien n'est parti vers l'extérieur. L'accord « Jasmine, EP01_002 » a payé EP01_001, la commande `noter --bloc EP01_002` de l'exemple a échoué, et la porte s'est fermée sur EP01_001. Les tests passent toujours `--bloc` (tests/test_base.py:383) ; seuls les exemples des docs l'oublient. Gravité gardée : c'est une dépense hors accord, donc R1. Elle ne mord qu'à la première vidéo (phase 2) et coûte une prise de 8 s.

Preuve du vérificateur :

```
rendu.py:233 « else:                                   # le prochain plan à faire : ni retenu, ni en quarantaine ». rendu.py:319 « if not (a.accord or "").strip(): ». Sortie sur la copie après `lancer --accord "Jasmine, EP01_002"` : « Plan enregistré : media/ep01/clips/EP01_001_v1.mp4 » ; registre : « EP01_001 | EP01_001_v1.mp4 | Jasmine, EP01_002 | seedance_2_5 » ; puis « EP01_002 : aucun fichier à juger. » et « PORTE FERMÉE : EP01_001 attend un regard. »
```

### C-OUVERT — Inventaire des décisions ouvertes, de la plus bloquante à la moins bloquante

- Gravité : bloquant · contre-vérification : **confirmé** · décide : Kamil
- Où : `canon/ecarts.md`, ligne 35
- Extrait :

```
## Décisions encore ouvertes
```

1. Visibilité du dépôt et accord écrit de publier (CLAUDE.md:9-11, prompt_optimisé.txt:42, README.md:8, rapport_refonte.md:9). Bloque tout commit et push : phase 0. Voir C-12.
2. Les 8 images de references/ sont-elles bien les officielles ? (heritage.md:16 et 39, A_LIRE.txt:18 contre ecarts.md:24). Bloque la phase 1. Voir C-03.
3. Noms de studios dans le style : ecarts.md:15 (n° 11, « à confirmer ») et ecarts.md:37-40. La ligne de style part dans chaque planche et chaque prompt : phase 1.
4. Formule d'abonnement, budget mensuel, date du premier épisode (ecarts.md:47 ; kit:13 « Abonnement au mois » ; kit:51 « formule Plus ou supérieure »). Phase 1, première dépense.
5. Modèle vidéo pour l'essai et pour le final (prompt_optimisé.txt:76-77) et modèle d'image des planches et images clés (rendu.py:501 et 521). Phase 1. Voir C-04.
6. Accepter que Higgsfield puisse entraîner ses modèles sur les entrées (kit:11-12, rapport:51) avant d'y envoyer les images officielles. Phase 1.
7. Mot d'accord : « Jasmine » seul, ou « équivalent explicite » (CLAUDE.md:47 contre prompt_optimisé.txt:29). Phase 1. Voir C-10.
8. Où Kamil regarde et signe. La signature exige son propre terminal (rendu.py:207-210) et `media/` est hors git (.gitignore:1). Cette séance tourne sur une machine Linux distante ; je n'ai pas pu vérifier comment le registre et les clips arrivent sur son poste. Phase 2.
9. Protocole du test : limite de trois prises contre les six comparaisons, vidéos lancées avec ou sans image de départ, bloc qui remplace EP01_002 pour la question du décor recopié. Phase 2. Voir C-05, C-06.
10. Planches ou images officielles (ecarts.md:41-42). Se tranche en phase 2, bloque la phase 3.
11. Bouches : réplique écrite ou voix jointe (ecarts.md:48-49). Se tranche en phase 2 sur EP01_011. L'essai `--audio` demande un enregistrement que personne n'est désigné pour fournir. Bloque la phase 3, et l'ordre voix / images de la phase 4.
12. Définition finale : 1080p généré ou 720p agrandi (ecarts.md:50) ; le rapport recommande « 720p, puis 4K sur les prises gardées » (rapport:148). Phase 2, bloque la phase 3.
13. Tailles relatives : « tranchées » (ecarts.md:18 et 33) mais « proposition » (CANON.md:47), et « non mesuré : à éprouver sur EP01_027 » (kit:82). Phase 2.
14. Régime de validation : un rendu à la fois, ou lot signé (ecarts.md:43-45 ; rapport:146). Phase 3.
15. Relecture du découpage par Kamil avant toute génération (CLAUDE.md:117), avec la continuité (C-09) et le contenu pour enfants (C-13). Phase 3.
16. Voix : comédiens des 8 principaux, langues de la première sortie (ecarts.md:46) ; contrat à faire relire par un juriste (kit:256). Phase 4.
17. Auteur humain qui signe la bible et le pilote (bible_narrative.md:1, EP01.md:10, rapport:100) ; auteur-compositeur de la chanson (chanson.md:3) ; déclaration SACEM (kit:265). Phase 4, et critère A7 de la phase 6.
18. Étalonnage (ecarts.md:51). Phase 5.
19. Titre et générique de fin hors outil, polices sous licence (kit:283-284, droits.csv:24) ; conversion 24 vers 25 images/s (kit:277). Phases 5 et 6.
20. Relecture par un naturaliste et par un locuteur créole (rapport:19) ; graphie du créole « choisie au départ » (kit:298). Phase 6 ; plus tôt pour ce qui change une image. Voir C-14.
21. Marque : antériorité et dépôt (kit:311, rapport:108). Phase 6.
22. Ordre de publier (prompt_optimisé.txt:112). Phase 6.
23. Épisode 36 « mangrove », titre à changer : ecarts.md:6 (n° 2, « à trancher »). Phase 7.
24. « Pétroglyphes » de Roche Plate : ecarts.md:10 (n° 6, « à trancher »). Phase 7.
25. Fiches réécrites des épisodes 11, 17, 38, 44, 69, « à relire avant validation » (rapport:15). Phase 7.
26. Rythme hebdomadaire, Enterprise ou API (prompt_optimisé.txt:18-19, rapport:47). Aucune phase : après les mesures du pilote.
27. Producteur partenaire, Netflix, remontage court (rapport:143-152). Aucune phase.

**Conséquence.** Les points 1 à 7 doivent être répondus avant la première dépense. Les points 8 à 13 conditionnent la lecture du test GO / NO-GO. Le prompt de lancement limite la phase 0 à trois questions : les trois premières sont à choisir parmi 1 à 7.

**Correction proposée.**

Poser à Kamil, en phase 0 : (1) dépôt privé ou accord de publier, (2) confirmation des 8 images officielles, (3) formule, budget et modèles vidéo et image. Joindre le reste de la liste au livrable.

**Vérificateur.** L'extrait est exact et les renvois que j'ai ouverts existent tous aux lignes citées (ecarts.md, prompt_optimisé.txt, kit, rapport, heritage, CANON.md:47, bible_narrative.md:1, EP01.md:10, chanson.md:3, droits.csv:24). Les 8 puces de « Décisions encore ouvertes » et les lignes « à trancher » ou « à confirmer » du tableau (n° 2, 6, 11) sont toutes reprises. Deux réserves : le point 1 est classé le plus bloquant ici alors que C-12 n'est noté qu'« important » ; le point 8 (où Kamil signe) mérite un constat à part, voir les oublis.

Preuve du vérificateur :

```
canon/ecarts.md:35 « ## Décisions encore ouvertes » ; ecarts.md:47 « - Budget mensuel de génération et date du premier épisode publié. » ; ecarts.md:15 « … Retiré des prompts. La remettre = modifier `style_prompt` dans `serie.json`. | à confirmer | » ; canon/CANON.md:47 « - **Taille (proposition, Dodoli = 1)** : 1.0 » ; prompt_optimisé.txt:141 « … pose au plus 3 questions, les plus bloquantes d'abord. »
```

### C-12 — Toute la base est hors git, et le dépôt est annoncé public

- Gravité : bloquant (relecteur : important) · contre-vérification : **confirmé** · décide : Kamil
- Où : `CLAUDE.md`, ligne 69
- Extrait :

```
12. **Hors git, un travail n'existe pas** : proposer un commit après chaque changement du canon, d'un découpage ou
```

`git status --short` : tout est non suivi (« ?? canon/ », « ?? docs/ », « ?? outils/ », « ?? production/ », « ?? episodes/ », « ?? tests/ », « ?? CLAUDE.md », le prompt), README.md est modifié, et l'historique ne contient que « f7bdd86 Initial commit ». README.md:8 : « **Dépôt à garder privé** : il contient les scripts, le canon et les images des personnages. » docs/rapport_refonte.md:9 : « le dépôt `Dodoli---Public` était **public** et ne contenait qu'un README ». Je n'ai pas interrogé GitHub (aucune requête extérieure) ; le cadre de la tâche dit aussi le dépôt public.

**Conséquence.** La base n'existe que dans cette copie de travail. CLAUDE.md:10-11 interdit de commiter tant que Kamil n'a pas écrit qu'il accepte de publier. Sans synchronisation, Kamil ne peut pas non plus signer depuis son poste.

**Correction proposée.**

Kamil passe le dépôt en privé, ou écrit qu'il accepte la publication. Ensuite, premier commit de la base.

**Vérificateur.** L'état local est exact : 10 entrées non suivies, README.md modifié, un seul commit, et la branche distante de travail ne contient que ce commit. Je n'ai pas vérifié la visibilité sur GitHub, par respect de la consigne de ne rien envoyer dehors ; elle reste à lire par `gh api`. Gravité relevée : toute la base n'existe que dans la copie de travail d'une séance distante, CLAUDE.md interdit de commiter avant la réponse de Kamil, et le relecteur classe lui-même ce point n° 1 de son inventaire. C'est la première question à poser.

Preuve du vérificateur :

```
`git status --short` : « M README.md », « ?? .gitignore », « ?? CLAUDE.md », « ?? archive_origine/ », « ?? canon/ », « ?? docs/ », « ?? episodes/ », « ?? outils/ », « ?? production/ », « ?? "prompt_optimis\303\251.txt" », « ?? tests/ ». `git log --oneline origin/claude/vibrant-albattani-cfz763` : « f7bdd86 Initial commit ». CLAUDE.md:69 (extrait exact) ; README.md:8 « **Dépôt à garder privé** : il contient les scripts, le canon et les images des personnages. »
```

### C-03 — Les 8 images « officielles » : la base dit à la fois qu'elles font foi et que les vraies fiches sont ailleurs

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `docs/heritage.md`, ligne 39
- Extrait :

```
- Les fiches officielles `exports/dodoli/references/` : absentes de git, à copier à la main depuis ta machine.
```

heritage.md:16 ajoute : « Les fiches d'origine ont été produites avec Ovis ; elles restent la référence visuelle tant que Kamil n'en désigne pas d'autres. » À l'inverse, canon/ecarts.md:24 : « | Images de référence | Les 8 images de `production/elements/references/` font foi. | », décision prise par « délégation de Kamil » (ecarts.md:18). production/elements/references/A_LIRE.txt:18 laisse le doute ouvert : « Si tes fiches d'origine (exports/dodoli/references) diffèrent, elles se comparent avant toute planche. » Mesuré : dodoli.jpg fait 1000×540, les sept autres 1000×1000. À l'œil, Dodoli a un duvet et un jardin d'aspect photographique, les autres un rendu lisse ; la ligne de style demande « hard clean shading ».

**Conséquence.** La phase 1 paierait 5 planches de personnages d'après des images dont la base doute elle-même. Si les fiches d'origine diffèrent, planches et test sont à refaire.

**Correction proposée.**

Kamil confirme par écrit que ces 8 fichiers sont les officiels, ou fournit les fiches d'origine pour comparaison avant toute planche. Aligner ensuite heritage.md:16 et 39 et A_LIRE.txt:18.

**Vérificateur.** Les quatre textes cités sont exacts et se contredisent bien : deux disent que les 8 images font foi, deux renvoient à des fiches d'origine absentes. La décision d'ecarts.md est prise « par délégation », donc pas par Kamil lui-même. Dimensions mesurées : dodoli.jpg 1000×540, les sept autres 1000×1000. J'ai ouvert 4 des 8 images : Dodoli a bien un duvet et un jardin d'aspect photographique, Gros-Louis et Choka & Agave un rendu lisse. Aucune image de archive_origine/ ne porte ces noms : l'origine des 8 fichiers ne se retrouve pas dans la base. À poser avant la première planche.

Preuve du vérificateur :

```
heritage.md:16 « Les fiches d'origine ont été produites avec Ovis ; elles restent la référence visuelle tant que Kamil n'en désigne pas d'autres. » ; heritage.md:39 (extrait exact) ; ecarts.md:18 « ## Personnages : traits tranchés le 26/12/2026 (délégation de Kamil) » ; ecarts.md:24 « | Images de référence | Les 8 images de `production/elements/references/` font foi. | » ; A_LIRE.txt:18 « Si tes fiches d'origine (exports/dodoli/references) diffèrent, elles se comparent avant toute planche. »
```

### C-04 — Planches et images clés : modèle d'image en dur, hors des cinq points de la phase 0, sans estimation de coût

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `outils/rendu.py`, ligne 521
- Extrait :

```
args = ["generate", "create", "nano_banana_flash", "--prompt", prompt, "--aspect_ratio", "16:9",
```

Même modèle en dur pour l'image clé (rendu.py:501), en « 2k ». docs/kit_higgsfield.md:34-35 : « Avant le premier envoi payant, y vérifier les cinq points dont dépend `outils/rendu.py` : le mode `omni_reference`, l'option `generate_audio`, … ». Ces cinq points concernent tous le modèle vidéo, et le tableau du kit §2 ne liste que des modèles vidéo. Or les premiers envois payants sont des images : 9 planches en phase 1 (prompt_optimisé.txt:82-83), puis 9 images clés (kit:155). Testé : `rendu.py planche --element GrosLouis --cout` et `rendu.py cle --bloc EP01_002 --cout` répondent seulement « Rien n'est parti (pas de --accord). ». Pour ces deux actions, `--cout`, `--modele` et `--resolution` sont ignorés. Non vérifié : l'existence de l'identifiant `nano_banana_flash`, la commande `higgsfield` n'étant pas installée ici.

**Conséquence.** R1 demande le « coût en crédits lu dans l'outil » avant « Jasmine » : l'outil ne le donne pas pour au moins 18 images. Le nom du modèle n'est vérifié nulle part (R9). Le coût des images n'est dans aucun budget (rapport_refonte.md:43 : « Images, voix, musique et essais sont exclus »).

**Correction proposée.**

En phase 0, lire aussi `higgsfield model get` et le coût du modèle d'image. Faire honorer `--cout` et `--modele` par `planche` et `cle`. Ajouter une ligne « image » au tableau du kit §2.

**Vérificateur.** Le modèle d'image est en dur aux deux endroits, et `--cout` n'est lu que dans `lancer` (rendu.py:315). Pour `planche` et `cle`, la sortie reproduite est bien « Rien n'est parti (pas de --accord). », sans estimation. Le nom `nano_banana_flash` n'apparaît que dans rendu.py et dans un test ; aucun document ne dit d'où il vient. Nuance : la phase 0 demande déjà « la liste des modèles » (prompt_optimisé.txt:73), ce qui permet de vérifier l'identifiant, et un agent peut appeler `higgsfield generate cost` à la main. L'existence de l'identifiant reste invérifiable sans la commande ni un compte.

Preuve du vérificateur :

```
rendu.py:501 « args = ["generate", "create", "nano_banana_flash", "--prompt", prompt, "--aspect_ratio", "16:9", "--resolution", "2k"] » ; rendu.py:521 (extrait exact) ; rendu.py:315-316 « if a.cout: / r = higgsfield(["generate", "cost"] + args[2:]) » (dans `lancer` seulement) ; tests/test_base.py:509 « self.assertEqual(a[2], "nano_banana_flash") » ; rapport_refonte.md:43 « Images, voix, musique et essais sont exclus. »
```

### C-06 — Test GO / NO-GO : les six comparaisons dépassent la limite de trois prises et le coût annoncé ; couverture étroite

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `docs/kit_higgsfield.md`, ligne 160
- Extrait :

```
4. **Image de départ**, sur EP01_027 : avec les personnages joints, puis `--sans-fiches`. L'ancien moteur fabriquait
```

(a) Prises. kit:167 : « **GO** si 7 blocs sur 8 sont conformes en 3 prises au plus ». rendu.py:329-330 refuse au-delà : « déjà {len(prises)} prises. Quarantaine ». EP01_027 consomme 3 prises par le seul protocole : une à l'étape 2, deux à l'étape 4. Au premier échec, il faut `--encore`, « sur décision de Kamil ».
(b) Coût. kit:157 : « Une prise coûte 644 crédits en 2.5 720p (736 en 2.6 720p, 1 656 en 2.6 1080p) ». Les calculs sont justes (92 × 7, × 8, × 18), comme ceux de rapport_refonte.md:124 (276 s × 8 = 2 208 ; × 18 = 4 968). Mais ces chiffres ne comptent que 8 vidéos. Les comparaisons ajoutent au minimum, en 2.5 : EP01_027 deux fois (140), EP01_011 avec voix si besoin (84), un plan en 1080p (128 à 240). Total sans aucun échec : environ 1 000 à 1 100 crédits, plus 9 images clés au prix inconnu.
(c) Ambiguïté. kit:131-132 dit de lancer la vidéo depuis l'image clé approuvée ; l'étape 4 ne teste l'image de départ que sur EP01_027. Le kit ne dit pas si les 8 vidéos de l'étape 2 partent d'une image clé.
(d) Couverture, comptée sur plans.json. Un seul bloc du test (EP01_027) joint deux images de personnages, alors que 38 blocs du pilote (449 s, 37 %) montrent 2 à 5 êtres. Aucun des 16 blocs sans personnage (185 s) n'est testé ; ils partent en mode `t2v` (rendu.py:289). L'accessoire PocheFeuille (5 blocs) est absent du test.

**Conséquence.** Le test se bloque en quarantaine sur EP01_027 dès la première reprise. Son budget est sous-estimé d'au moins un tiers. Un GO peut être prononcé sans avoir vu un plan à trois personnages ou plus.

**Correction proposée.**

Écrire le protocole bloc par bloc, avec les commandes, le nombre de prises et les crédits. Dire si les comparaisons comptent dans les trois prises. Ajouter un bloc à plusieurs personnages (EP01_038 ou EP01_050) et un bloc sans personnage.

**Vérificateur.** Extraits et calculs exacts : 8 blocs, 92 s, 644, 736 et 1 656 crédits. Un seul bloc du test joint deux images de personnages ; 16 blocs sans personnage (185 s) et PocheFeuille (5 blocs) sont hors test. Trois corrections. (1) Les 38 blocs à 2 êtres ou plus font 463 s (38,6 %), pas 449 s. (2) « Budget sous-estimé d'au moins un tiers » ne tient que face à « une prise = 644 » : le rapport budgète trois prises (2 208 crédits en 2.6 720p), plus que les 1 000 à 1 100 calculés. Reste vrai : les comparaisons et les images ne sont chiffrées nulle part. (3) « EP01_027 consomme 3 prises » dépend de l'ambiguïté du point (c) : si la vidéo de l'étape 2 part déjà de l'image clé, c'est 2 prises.

Preuve du vérificateur :

```
kit:160 (extrait exact) ; kit:167 « **GO** si 7 blocs sur 8 sont conformes en 3 prises au plus… » ; rendu.py:329-330 « if len(prises) >= 3 and not a.encore: / sys.exit(f"{b['id']} : déjà {len(prises)} prises. Quarantaine… » ; rapport_refonte.md:124 « Le test de 92 s en trois prises consomme 2 208 crédits en 2.6 720p (4 968 en 1080p) ». Comptage sur plans.json : « >=2 etres 38 463 », « sans perso 16 185 », test = 92 s.
```

### C-07 — Planche de Gros-Louis : trois consignes qui se contredisent sur les yeux et les mains

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `canon/personnages.json`, ligne 358
- Extrait :

```
"consigne_planche": "Both paws are empty and both eyes are open in every view.",
```

Le descripteur du même personnage (personnages.json:305) se termine par « rosy cheek circles, half-closed happy eyes ». Le prompt produit (production/elements/elements.json:32, vu par `rendu.py planche --element GrosLouis`) contient donc à la fois « half-closed happy eyes » et « both eyes are open in every view ». Il commence par « @Image 1 is the character: keep its exact design, colours and proportions » alors que l'image jointe montre les yeux fermés et la goyave dans les mains (vu sur gros-louis.jpg), puis demande « Both paws are empty ». Troisième version dans A_LIRE.txt:15 : « yeux ouverts sur au moins une vue ».

**Conséquence.** La planche de Gros-Louis fait partie de la phase 1. Avec ce prompt, le résultat est imprévisible et la prise payée risque d'être inutilisable.

**Correction proposée.**

Trancher l'état des yeux, puis aligner le descripteur, la consigne de planche et A_LIRE.txt. Demander « keep its design » sans « exact » quand la consigne retire un élément de l'image.

**Vérificateur.** Les trois consignes existent telles que citées, et le prompt de planche affiché par l'outil (gratuit, sans accord) contient à la fois « half-closed happy eyes » et « both eyes are open in every view », derrière « keep its exact design ». J'ai ouvert gros-louis.jpg : yeux fermés, goyave tenue à deux mains. Le coût en jeu est une image, mais la planche fixe l'identité d'un personnage principal.

Preuve du vérificateur :

```
personnages.json:305 « …rosy cheek circles, half-closed happy eyes", » ; personnages.json:358 (extrait exact) ; A_LIRE.txt:15 « Gros-Louis : mains libres (la goyave est un accessoire à part) et yeux ouverts sur au moins une vue. » ; rendu.py:520 « "@Image 1 is the character: keep its exact design, colours and proportions, and replace its backdrop. " »
```

### C-08 — Planche de Choka & Agave : « one character » pour deux oiseaux

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `outils/construire.py`, ligne 396
- Extrait :

```
prompt_planche=(f"Character model sheet of one character: {p['descripteur_en']}. Four full-body views side by side "
```

Le gabarit est le même pour un duo. production/elements/elements.json:48 donne : « Character model sheet of one character: two small round mynah birds of the same size always together, Choka with a blue-black head and Agave with a plum-brown head… » puis « Every view shows the same single design. » L'envoi ajoute « @Image 1 is the character ». Le canon fixe pourtant `effectif` à 2, et le test juge sur EP01_011 « exactement deux oiseaux » (kit:146).

**Conséquence.** La planche du duo peut fusionner les deux oiseaux, ou leur donner la même tête, alors que la seule différence canon est la teinte de la tête. Sur choka-agave.jpg, cette différence est déjà faible à l'œil.

**Correction proposée.**

Dans construire.py, écrire « of two characters » et « each bird keeps its own head colour in every view » quand `effectif` vaut 2, avec le test correspondant. Le gabarit est dans construire.py, pas dans composition.py.

**Vérificateur.** Le gabarit est identique pour tous les personnages, et la sortie de `planche --element ChokaAgave` le montre : « one character », « two small round mynah birds », puis « the same single design ». L'effectif canon est bien 2 (personnages.json:447). Sur choka-agave.jpg, la différence de teinte entre les deux têtes est faible à l'œil. Aucun test ne fixe ce texte. Réserve sur qui décide : le gabarit n'est pas dans composition.py, mais il change ce que demande une image payée qui deviendra la référence d'un personnage ; le montrer à Kamil reste prudent.

Preuve du vérificateur :

```
construire.py:396 (extrait exact) ; sortie : « Character model sheet of one character: two small round mynah birds of the same size always together, Choka with a blue-black head and Agave with a plum-brown head… Every view shows the same single design. Clean unmarked sheet. »
```

### C-09 — Continuité du pilote : la flaque avant les premiers pas, dans le mauvais décor ; les « trois arbres » sur une crête sans arbre

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 70
- Extrait :

```
10|medium shot|@Dodoli stands up in the open half of the golden shell, wobbles, and lands back on his bottom.|DODOLI: Des pattes !|pop creux
```

Ce bloc (EP01_031) ouvre la scène « 3. Les premiers pas | L03 ». Dodoli y est encore dans la coquille et se lève pour la première fois. Or les deux blocs précédents le montrent déjà debout hors de la coquille. decoupage.txt:66 : « @Dodoli finds his own reflection in a rain puddle and bows politely to it ». decoupage.txt:67 : « @Dodoli taps the water with his foot… and he peeks behind the puddle, searching. » Ces deux blocs sont dans la scène L02 (« Nid de fougères », sans flaque). La flaque est dans L03 (lieux.json:15 : « rocky highland path with a clear rain puddle… »), qui sert aux 11 blocs suivants, où aucune action ne l'utilise, et d'abord à EP01_031, où la coquille devrait être dans le nid.
Même genre d'écart en scène 4, sur L04 (lieux.json:20 : « wide windswept ridge path above a sea of clouds, low heather and mossy rocks… »). decoupage.txt:86 : « @TiJacques grips his branch with all his claws ». Lignes 88-89 : « his three trees », « his favourite tree ».

**Conséquence.** EP01_029 et 030 recevront un lieu sans flaque, EP01_031 une flaque et un sentier à la place du nid. Les plans de Ti-Jacques et de ses arbres recevront une crête nue. Ces prises seront payées puis rejetées pour « Lieu ».

**Correction proposée.**

Soit déplacer la limite de scène (flaque en L03, premier lever en L02), soit donner un décor par bloc avec le sixième champ. Créer ou choisir un décor avec trois arbres pour les blocs 045 à 048.

**Vérificateur.** Les lignes citées sont exactes et les prompts composés le montrent : EP01_029 et 030 reçoivent le nid de fougères avec une flaque dans l'action ; EP01_031 reçoit le sentier à flaque avec la coquille ; EP01_045 à 048 reçoivent une crête de bruyère avec « his branch », « his three trees », « his favourite tree ». Réserve : « payées puis rejetées pour Lieu » est une supposition. L'action nomme la flaque et les arbres, le modèle peut les dessiner. Le fond du constat est un raccord de récit (la coquille change de lieu, les arbres n'ont pas de décor), donc une décision de Kamil. Aucun de ces blocs n'est dans le test.

Preuve du vérificateur :

```
decoupage.txt:70 (extrait exact) ; decoupage.txt:66 « @Dodoli finds his own reflection in a rain puddle and bows politely to it… » ; plans.json, EP01_031 : « LOCATION: rocky highland path with a clear rain puddle, cushions of emerald moss, young tree ferns. … Dodoli stands up in the open half of the golden shell » ; EP01_045 : « LOCATION: wide windswept ridge path above a sea of clouds, low heather and mossy rocks… Ti-Jacques grips his branch with all his claws »
```

### C-10 — Mot d'accord : « Jasmine » seul, ou « équivalent explicite »

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `CLAUDE.md`, ligne 47
- Extrait :

```
1. **Aucune génération payante sans l'accord de Kamil** (mot « Jasmine » ou équivalent explicite) pour un lot
```

prompt_optimisé.txt:29 : « R1. Aucune génération payante sans mon mot « Jasmine », donné dans ce chat pour un lot précis. » README.md:14 : « Rien ne se génère sans le mot « Jasmine ». » CLAUDE.md admet un équivalent, les deux autres non. L'outil ne tranche pas : rendu.py:319 accepte tout texte non vide.

**Conséquence.** Après le premier message, c'est CLAUDE.md qui sert (analyse_du_prompt.md:69-70). Un agent peut y lire qu'un « oui, vas-y » vaut accord de dépense.

**Correction proposée.**

Choisir une seule formule et l'écrire à l'identique dans CLAUDE.md, le prompt et le README. Cela touche le verrou d'accord.

**Vérificateur.** Les trois formulations diffèrent bien, et l'outil accepte tout texte non vide. Le prompt de lancement place CLAUDE.md au-dessus de tout sauf des messages de Kamil (prompt_optimisé.txt:24), et l'analyse dit que CLAUDE.md sert à toutes les séances suivantes. Nuance : CLAUDE.md exige tout de même un équivalent « explicite » et « pour un lot précis ».

Preuve du vérificateur :

```
CLAUDE.md:47 (extrait exact) ; prompt_optimisé.txt:29 « R1. Aucune génération payante sans mon mot « Jasmine », donné dans ce chat pour un lot précis. » ; README.md:14 « Rien ne se génère sans le mot « Jasmine ». » ; analyse_du_prompt.md:69-70 « le prompt sert au premier message, `CLAUDE.md` à toutes les séances suivantes. »
```

### C-11 — Les images payées (planches, images clés) n'ont ni prompt, ni modèle, ni crédits au journal : A4 et A8 intenables

- Gravité : important · contre-vérification : **confirmé** · décide : agent
- Où : `outils/rendu.py`, ligne 486
- Extrait :

```
journal(registre_csv, ["sujet", "fichier", "accord_utilisateur", "date"],
```

prompt_optimisé.txt:124-125 : « A4. Chaque fichier généré a au registre : prompt exact, images jointes, modèle, crédits, accord, mesure de la machine, verdict, date. » prompt_optimisé.txt:129 : « A8. Les crédits du registre concordent avec la consommation affichée par Higgsfield ». Pour une planche (`planches/essais/journal.csv`) ou une image clé (`images_cles.csv`), le journal n'a que quatre colonnes. `noter --credits` ne s'applique qu'à un bloc vidéo (rendu.py:443-444). Ces deux journaux ne figurent pas dans les sources de vérité de CLAUDE.md:22.

**Conséquence.** Dès la phase 1, la consommation affichée par Higgsfield dépassera le registre du montant des images, sans trace du prompt envoyé ni des images jointes.

**Correction proposée.**

Ajouter au journal des images : prompt, modèle, résolution, images jointes, crédits. Ajouter un moyen de noter les crédits d'une image, avec le test. Citer les deux journaux dans CLAUDE.md.

**Vérificateur.** Reproduit sur la copie avec la fausse commande locale : le journal d'une planche et celui d'une image clé n'ont que quatre colonnes, et `noter --credits` exige un bloc vidéo. verif.py ne compte que les crédits de registre.csv. Les deux journaux ne figurent pas dans les sources de vérité de CLAUDE.md:22.

Preuve du vérificateur :

```
rendu.py:486 (extrait exact). Journaux obtenus sur la copie : « sujet;fichier;accord_utilisateur;date / Goyave;Goyave_v1.png;essai local sur copie;2026-12-26 » et « EP01_002;EP01_002_v1.png;essai local sur copie;2026-12-26 ». prompt_optimisé.txt:124-125 « A4. Chaque fichier généré a au registre : prompt exact, images jointes, modèle, crédits, accord, mesure de la machine, verdict, date. »
```

### C-13 — Contenu pour enfants : ce que le découpage désamorce déjà, et ce qui reste à décider

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 157
- Extrait :

```
15|slow aerial drift|Over the sleeping island at night, a single small pink light travels slowly along the dark ridge.|CHANSON: Un pas, deux pas, mon île|reprise douce|L11
```

Déjà désamorcé :
- Bord de corniche (blocs 003 à 005) : Ti-Jacques se tient à une racine, puis « Bon... on recule. » (ligne 30).
- Saut dans l'eau (063 à 066) : « Je saute ! » est arrêté par « Stop. On regarde d'abord. » (lignes 110-111) ; le bassin est « ankle-deep » ; Dodoli est « Sitting safely on the flat edge » et se sert d'une tige.
- Falaise venteuse (071 à 076) : « DODOLI ! Recule ! », « safe flat rock », Mano veille, on attend l'accalmie, puis respiration à deux (ligne 131).
- Fruit trouvé (040) : « Je peux goûter ? » puis « Celui-là, je connais. Oui. »
- publication.md:14 : « au bord d'une falaise, on recule et on reste avec un grand ».
Reste à décider :
1. Bloc 102 (ligne citée) : après « Quelqu'un a besoin de nous ! » (ligne 155), une lumière rose voyage de nuit sur la crête. Est-ce un départ de nuit sans adulte ? Le rapport (ligne 15) dit que l'épisode 17 a été réécrit pour cette raison.
2. Bloc 099 (ligne 154) : « au secours ! », de nuit, sur un champ de lave dont le décor a un « faint warm glow in distant cracks », sans résolution avant la fin.
3. Bloc 073 (ligne 122) : retenir un ami par les plumes au bord du vide est un geste imitable. Mano ne dit pas de s'éloigner (ligne 123).
4. Bloc 072 (ligne 121) : le héros court vers le bord dans la rafale.
5. Blocs 057-058 (lignes 102-103) : tête la première dans une crevasse, coincé, tiré par les pieds.
6. Bloc 040 (ligne 79) : la goyave est déjà mordue par un inconnu.
7. Peur : rouge vif et « J'ai peur. » (ligne 122) ; « Les lumières mangent l'île ! » (ligne 83).
Je n'ai rien tranché.

**Conséquence.** Ces points changent ce que les plans racontent. Les traiter après la phase 3 oblige à repayer les plans.

**Correction proposée.**

Kamil dit, bloc par bloc, ce qu'il garde. Préciser au moins ce que montre le bloc 102, et si Mano doit dire de reculer.

**Vérificateur.** Toutes les lignes citées existent et disent ce que le relecteur rapporte, pour la part déjà désamorcée comme pour les sept questions. Il ne tranche rien, ce qui est conforme au cadre. Une nuance sur le point 3 : le texte place le geste « on the safe flat rock », et le décor L08 met ce rocher en retrait du bord ; « au bord du vide » est donc un peu fort. Le point 1 est le plus net : l'épisode 17 a été réécrit pour un départ seul de nuit, et le dernier plan du pilote peut se lire ainsi.

Preuve du vérificateur :

```
decoupage.txt:157 (extrait exact) ; decoupage.txt:155 « DODOLI: Quelqu'un a besoin de nous ! » ; decoupage.txt:122 « @TiJacques, bright red, holds @Dodoli's tail feathers with both hands and braces against a strong root on the safe flat rock. » ; decoupage.txt:123 « MANO: Le vent se lit, petit dodo. » ; rapport_refonte.md:15 « L'épisode 17, où Dodoli partait seul de nuit, est réécrit dans les nouvelles fiches »
```

### C-14 — Faits sur La Réunion et la nature dans le pilote : liste à faire relire (rien n'est tranché ici)

- Gravité : important · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/publication.md`, ligne 13
- Extrait :

```
Le savais-tu ? Le tuit-tuit ne vit que dans le massif de la Roche Écrite.
```

Déjà tranché par canon/ecarts.md : dodo de conte (n° 1) ; Choka & Agave sont des martins (n° 3) ; tangue de fantaisie qui se met en boule (n° 5) ; caméléon et tangue jamais présentés comme endémiques (n° 7), et le pilote ne le fait pas ; tuit-tuit en bande-son (n° 10) ; Mano d'après son image, casquette canon.
À faire relire par un naturaliste :
1. Le fait cité ci-dessus, la réplique « écoute le tuit-tuit » (decoupage.txt:95) et l'origine de l'enregistrement du chant.
2. Un caméléon installé à l'altitude de la Roche Écrite (« mes trois arbres », ligne 86).
3. Des martins dans les Hauts.
4. Mano, rapace, qui plane de nuit devant la lune (ligne 56) ; « cri lointain d'un papangue » (ligne 30).
5. Une goyave jaune-vert en forme de poire trouvée dans les Hauts (ligne 79) et sur la lave (ligne 154) : goyave ou goyavier ? statut d'espèce envahissante ?
6. Petite faune : papillon bleu vif (ligne 73), libellules (lignes 114 et 116), lucioles (ligne 146), « little highland birds » (ligne 94), grillons. Les mots papillon et luciole sont absents de canon/monde/.
7. Le lagon visible depuis la crête au coucher du soleil (lignes 140-141).
8. Décors : latérite rouge sur la corniche de basalte, bruyère basse, « faint warm glow in distant cracks » sur un champ de lave où vit un animal (lieux.json:5, 20, 50).
9. Un tangue sur la lave du Piton de la Fournaise, à l'autre bout de l'île.
À faire relire par un locuteur créole :
1. « rouler » (decoupage.txt:11) contre « roulèr » (kit:264).
2. « séga léger » (ligne 16) à côté d'instruments du maloya.
3. Le jeu de mots « Dodu-lit » (ligne 77), les noms Ti-Jacques, Choka, Mémé.
4. La direction « accent créole léger » (personnages.json) et l'annonce de casting (kit:253-254).
5. La graphie à choisir (kit:298).

**Conséquence.** Un fait corrigé après la phase 3 fait repayer les plans où il se voit (lagon, goyave, faune). Un fait faux publié contredit la promesse du rapport, section « Le canon doit dire vrai aux enfants » (rapport_refonte.md:17).

**Correction proposée.**

Envoyer cette liste aux relecteurs avant la phase 3 pour ce qui se voit à l'image, avant la phase 6 pour le reste.

**Vérificateur.** L'extrait et les renvois sont exacts. Vérifié par recherche : « papillon » et « luciole » sont absents de canon/monde/ ; « dragonflies » y figure (flore.json:394). Aucun texte du pilote ne dit « endémique ». Nuance sur la petite faune : CLAUDE.md:101-102 autorise expressément papillons, lucioles et libellules ; ce n'est pas une contradiction de la base, seulement une question pour le naturaliste. Le constat est une liste à faire relire, il ne présente aucun fait comme faux. Les faits naturalistes eux-mêmes ne sont pas vérifiables depuis le dépôt.

Preuve du vérificateur :

```
publication.md:13 (extrait exact) ; decoupage.txt:95 « TI-JACQUES: Chut... écoute le tuit-tuit. » ; decoupage.txt:11 « un roulement de rouler qui monte » contre kit:264 « kayamb, roulèr, bobre et cordes légères » ; lieux.json:50 « vast dark ropy lava field on the slopes of the Piton de la Fournaise volcano, faint warm glow in distant cracks » ; rapport_refonte.md:19 « Faites relire les 72 synopsis par un naturaliste (Muséum, SEOR, Kélonia) et par un spécialiste du créole. »
```

### C-05 — EP01_002 ne peut pas dire si le décor de la référence est recopié : l'action demande elle-même une branche

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 27
- Extrait :

```
8|wide shot, static|@TiJacques walks calmly along a branch, then freezes, his skin flashing bright red as both eyes swivel to the egg.|TI-JACQUES: Oh non. Non, non, non !|souffle coupé, branche qui grince
```

docs/kit_higgsfield.md:155-156 choisit ce bloc pour la première comparaison : « Sur EP01_002, deux fois : avec l'image officielle, puis avec la planche. Le décor de l'image officielle est-il recopié ? ». Le décor de cette image est une branche (A_LIRE.txt:5 : « Ti-Jacques : jungle turquoise, branche. » ; vu sur ti-jacques.jpg : il est assis sur une branche). La grille du kit:237 rejette un plan si « la jungle, la branche ou le fond coloré de l'image jointe est recopié ».

**Conséquence.** Une branche à l'image est à la fois ce que le plan demande et le défaut recherché. La comparaison la moins chère du test ne tranche pas la question « planches ou images officielles ».

**Correction proposée.**

Faire cette comparaison sur un bloc de Ti-Jacques sans branche (EP01_009 ou EP01_013, tous deux en L02), ou retirer la branche de l'action d'EP01_002. Les deux changent le test ou ce que le plan raconte.

**Vérificateur.** Les extraits sont exacts : l'action d'EP01_002 demande une branche, l'image officielle en montre une, et la grille compte la branche recopiée comme défaut. Mais la comparaison ne devient pas muette : l'autre part du décor de la référence (la jungle turquoise) n'est pas demandée par le plan, dont le lieu est une corniche de basalte au-dessus des nuages. « Ne tranche pas » est donc trop fort ; la branche seule est ambiguë. Remède : une image clé de plus sur un bloc sans branche. Même piège, non relevé, sur EP01_011 : l'action dit « drop onto a branch » et l'image de Choka & Agave montre une branche.

Preuve du vérificateur :

```
decoupage.txt:27 (extrait exact) ; A_LIRE.txt:5 « Ti-Jacques : jungle turquoise, branche. » ; kit:237 « | Décor de la référence | la jungle, la branche ou le fond coloré de l'image jointe est recopié | » ; lieux.json:5 « narrow ledge of dark basalt high on a sheer mountain cliff, a sea of clouds far below… » ; decoupage.txt:40 « @ChokaAgave drop onto a branch, chattering excitedly… »
```

### C-15 — Blocs du pilote qui contredisent les règles d'écriture du kit

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 147
- Extrait :

```
15|close-up two-shot|@Dodoli, eyes half closed, hums softly with his beak barely open while @TiJacques sways gently beside him.|DODOLI: C'était quoi, avant mon œuf ?|fredonnement
```

(a) docs/kit_higgsfield.md:100 : « Le son du modèle est coupé, et un « hum » écrit dans l'action peut devenir des notes dessinées ». L'action dit « hums softly », « beak barely open », et le prompt ajoute « SPEECH: At 0.6s Dodoli says in French ».
(b) Même conflit en decoupage.txt:55 : « @TiJacques sleeps curled around the softly glowing egg… » avec la réplique « Juste cette nuit. Après, je rentre. » Le prompt demande à un personnage endormi de parler.
(c) kit:84 : « Une seule lumière : heure, direction, ombres ». Le bloc de test EP01_085 (decoupage.txt:136) écrit « golden light behind him », alors que la lumière de la scène est « sunset, low orange sun from the left » (lieux.json:464).
(d) kit:85 : « Ti-Jacques n'a qu'une couleur par plan ». Plusieurs blocs en demandent deux ou plus, dont deux du test : EP01_002 (ligne 27, « flashing bright red ») et EP01_027 (ligne 64, « cycling through colours ») ; aussi la ligne 107 (« turns yellow, then blue »).

**Conséquence.** Sur ces blocs, un échec ne dira pas si la règle est fausse ou si le bloc l'enfreint. (c) et (d) touchent trois blocs du test.

**Correction proposée.**

Reformuler la règle du kit:85 (« une couleur par instant, dite par l'action »). Retirer « golden light behind him ». Décider si un personnage endormi ou qui fredonne garde sa réplique à l'image, ou si elle passe en voix hors champ.

**Vérificateur.** (a), (b) et (c) sont exacts : les prompts composés d'EP01_094 et d'EP01_020 portent bien « hums softly » ou « sleeps » avec une ligne SPEECH, et EP01_085 ajoute « golden light behind him » à un soleil couchant venu de la gauche. (d) est en partie déjà traité par la base : la grille n'en fait un défaut que si Ti-Jacques change de couleur « sans que l'action le dise », et l'étiquette ne donne le vert que si l'action ne nomme aucune couleur. EP01_002 ne nomme qu'une couleur, le rouge. Restent contraires à la lettre du kit:85 les lignes 64, 88 et 107.

Preuve du vérificateur :

```
decoupage.txt:147 (extrait exact) ; plans.json, EP01_020 : « Ti-Jacques sleeps curled around the softly glowing egg… SPEECH: At 0.6s Ti-Jacques says in French: “Juste cette nuit. Après, je rentre.” » ; decoupage.txt:136 « @Mano lands on a rock, calm and dignified, golden light behind him. » ; lieux.json:464 « sunset, low orange sun from the left, long warm shadows » ; kit:241 « Ti-Jacques change de couleur sans que l'action le dise »
```

### C-16 — Commande de musique et droits : un « bond » qui n'existe plus, une reprise chantée sans repère, un « chœur d'enfants », pas de ligne pour les auteurs

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `production/ep01/decoupage.txt`, ligne 20
- Extrait :

```
** M10 | Le vent | nappes de cordes, silence juste avant le bond
```

(a) La scène 8, que M10 couvre, n'a aucun bond : Dodoli reste « well back on the flat rock » et tire la fougère avec une tige (decoupage.txt:125).
(b) decoupage.txt:143 place « CHANSON: Un pas, deux pas, mon île|chanson reprise » dans la scène 9, dont la musique est M11 : « thème de la plume : 5 notes claires » (ligne 21). Aucun repère de musique_a_composer.csv ne porte cette reprise, alors que la feuille CHANSON la demande aux chanteurs (EP01_092_L1.wav, 17:44).
(c) decoupage.txt:12 : « chœur d'enfants adultes-comédiens ou voix chantées sous contrat ». La formule peut se lire comme un chœur d'enfants, contre R10 (« aucun enfant réel », prompt_optimisé.txt:44) et l'annonce de casting (« comédiennes et comédiens adultes », kit:253).
(d) droits.csv a bien 24 lignes, mais aucune pour le texte de la chanson ni pour le scénario, alors que chanson.md:3 dit « texte original à faire relire et mettre en musique par un auteur-compositeur » et bible_narrative.md:1 « proposition à faire signer par un auteur ».

**Conséquence.** Le compositeur recevrait une commande qui cite un saut au bord d'une falaise et oublie une reprise chantée. Le critère A7 pourrait être rempli sans cession sur les textes.

**Correction proposée.**

Corriger les commandes M10, M11 et M02 dans decoupage.txt, puis relancer construire.py. Ajouter à droits.csv les lignes « scénario et dialogues » et « paroles de la chanson ».

**Vérificateur.** Les quatre points sont exacts. La scène 8 (musique M10) ne contient aucun bond. La reprise chantée d'EP01_092 tombe sous M11, dont la commande ne parle que du thème de la plume ; les deux autres reprises sont couvertes (M08, M13). « chœur d'enfants adultes-comédiens » est ambigu. droits.csv a 24 lignes de données, aucune pour le texte de la chanson ni pour le scénario.

Preuve du vérificateur :

```
decoupage.txt:20 (extrait exact) ; decoupage.txt:125 « @Dodoli stays well back on the flat rock and pulls the fern closer with a long stem » ; decoupage.txt:133 « == 9. La spirale s'allume | L04 | coucher de soleil orangé | M11 | vertical » et :143 « CHANSON: Un pas, deux pas, mon île|chanson reprise » ; feuilles_voix/CHANSON.md:12 « | EP01_092_L1.wav | 17:44 | 12.0 s | Un pas, deux pas, mon île | » ; chanson.md:3 « (texte original à faire relire et mettre en musique par un auteur-compositeur) »
```

### C-17 — Descripteurs d'accessoires qui nomment une chose absente par comparaison de taille

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `canon/accessoires.json`, ligne 6
- Extrait :

```
"descripteur_en": "the egg is a golden hen-sized egg with a smooth shell speckled with soft dots of light"
```

CLAUDE.md:92 : « Formuler **au positif** et sans comparaison. Une négation, un « like a… » ou un « as a… » fait apparaître la chose nommée. » « hen-sized » nomme une poule dans les 16 plans de l'œuf, dont les blocs de test EP01_002 et EP01_004. accessoires.json:12 écrit de même « the size of a leaf » pour les éclats. C'est un risque déduit de la règle, pas un défaut constaté : rien n'a été rendu, et verif.py ne bloque pas ces formes.

**Conséquence.** Si la règle mesurée par l'ancien projet vaut aussi ici, une poule ou une feuille peut entrer dans l'image.

**Correction proposée.**

À surveiller sur l'image clé d'EP01_002. Si une poule apparaît, donner la taille par rapport à Ti-Jacques, déjà dans le plan. C'est un changement du canon.

**Vérificateur.** Les textes sont exacts, et verif.py ne bloque que « like an? » et « as an? » (verif.py:24) : « hen-sized » et « the size of a leaf » passent. Le descripteur de l'œuf part bien dans les prompts (vu dans EP01_001 et EP01_002), 16 blocs joignent OeufDore. Le relecteur le dit lui-même : c'est un risque déduit de la règle. L'effet sur l'image ne se connaît qu'en regardant un rendu.

Preuve du vérificateur :

```
accessoires.json:6 (extrait exact) ; accessoires.json:12 « each shard is a curved golden piece of eggshell the size of a leaf, glowing warmly » ; CLAUDE.md:92 « Formuler **au positif** et sans comparaison. Une négation, un « like a… » ou un « as a… » fait apparaître la chose nommée. » ; prompt d'EP01_002 : « PROPS: The egg is a golden hen-sized egg with a smooth shell speckled with soft dots of light. »
```

### C-18 — canon/monde : deux corrections annoncées qui ne sont pas (entièrement) dans les données

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `canon/monde/faune.json`, ligne 571
- Extrait :

```
"prompt_block": "Chauve-souris de Bourbon — the island's only native land mammal, a small swift free-tailed bat roosting by day in lava tubes or under case roof eaves,
```

(a) docs/rapport_refonte.md:19 : « La « chauve-souris de Bourbon » n'est pas le seul mammifère indigène, puisque l'île compte trois chauves-souris indigènes ». La donnée dit toujours l'inverse (aussi faune.json:566), et canon/ecarts.md n'a aucune ligne sur ce point.
(b) ecarts.md:9 déclare le tangue corrigé en *Tenrec ecaudatus* (« tranché, appliqué »), mais faune.json:275 garde l'alias « lesser hedgehog tenrec ». À ma connaissance, c'est le nom anglais d'*Echinops telfairi*, l'espèce écartée ; à faire confirmer par le naturaliste.
Hors pilote : aucun de ces deux textes n'entre dans un prompt d'EP01.

**Conséquence.** La base se contredit sur deux faits que le rapport cite comme exemples d'erreurs à ne pas dire aux enfants. Risque pour les épisodes suivants (phase 7).

**Correction proposée.**

Ajouter la chauve-souris au tableau d'ecarts.md et corriger faune.json:566 et 571. Faire relire l'alias du tangue.

**Vérificateur.** Les deux données contredisent ce que le rapport et ecarts.md annoncent. ecarts.md n'a aucune ligne sur la chauve-souris (recherche sans résultat). Aucun de ces deux textes n'entre dans plans.json (0 occurrence de « native land mammal » ou « hedgehog »). Que « lesser hedgehog tenrec » désigne l'espèce écartée est aussi ce que je sais, mais je ne l'ai pas vérifié en ligne ; à confirmer par le naturaliste.

Preuve du vérificateur :

```
faune.json:571 (extrait exact) ; faune.json:566 « "island's only native land mammal", » ; faune.json:275 « "lesser hedgehog tenrec", » ; ecarts.md:9 « Le tangue était identifié comme *Echinops telfairi* ; le tangue de La Réunion est *Tenrec ecaudatus*, introduit. | Fiche naturaliste corrigée… | tranché, appliqué | » ; rapport_refonte.md:19 « La « chauve-souris de Bourbon » n'est pas le seul mammifère indigène »
```

### C-19 — Rythme : trois grilles différentes, et l'objectif du pilote arrive vers 8 minutes

- Gravité : mineur · contre-vérification : **confirmé** · décide : Kamil
- Où : `canon/bible_narrative.md`, ligne 11
- Extrait :

```
| Épisode 1 : 18 plans d'aube avant l'action, 143 mots de dialogue | Accroche dans les 15 premières secondes, un objectif clair dans les 3 premières minutes |
```

(a) canon/serie.json:13 : « accroche 30 s, … générique 60 s ». bible_narrative.md:37-38 : accroche 0:00–0:45, générique 0:45–1:30. Pilote : accroche 50 s, générique 40 s (publication.md:20-22 : « 00:00 Accroche », « 00:50 Générique », « 01:30 Le gardien malgré lui »).
(b) L'objectif de la fiche (« Rallumer les couleurs de l'île avec trois éclats de coquille ») n'est posé qu'à la scène « 4. Les trois éclats », à 07:58 (publication.md:28). Avant, l'enjeu est de garder l'œuf.
(c) La grille de la bible place la plume qui s'illumine entre 17:00 et 19:00 (ligne 42) ; le pilote la place à 15:56 (publication.md:33).
Ce sont des écarts d'auteur : je les signale, je ne les corrige pas.

**Conséquence.** Les épisodes suivants s'écriront « sur le modèle d'ep01 » (CLAUDE.md:112) et d'après la bible : deux modèles qui ne disent pas la même chose.

**Correction proposée.**

Kamil dit laquelle des trois grilles fait foi et si l'objectif en deux temps du pilote est voulu. Aligner ensuite serie.json ou la bible.

**Vérificateur.** Les trois grilles diffèrent comme décrit, et les chapitres générés du pilote placent l'objectif de la fiche à 07:58 et la plume à 15:56. La fiche EP01.md reprend d'ailleurs la grille de la bible (0:00–0:45, 17:00–19:00), que le découpage ne suit pas. Écart d'auteur, signalé sans être corrigé : conforme au cadre.

Preuve du vérificateur :

```
bible_narrative.md:11 (extrait exact) ; serie.json:13 « "rythme": "accroche 30 s, acte 1 de 0 à 5 min, acte 2 de 5 à 15 min, acte 3 de 15 à 20 min, générique 60 s.", » ; bible_narrative.md:37-38 « | 0:00–0:45 | Accroche… | » et « | 0:45–1:30 | Générique chanté | » ; publication.md:21, 28, 33 « 00:50 Générique », « 07:58 Les trois éclats », « 15:56 La spirale s'allume »
```

### C-20 — Petites divergences entre documents

- Gravité : mineur · contre-vérification : **confirmé** · décide : agent
- Où : `docs/rapport_refonte.md`, ligne 7
- Extrait :

```
et trois scripts assurent la régénération des fichiers, le contrôle et le montage
```

(a) « trois scripts » contre « cinq outils (outils/) » (prompt_optimisé.txt:9, heritage.md:11) ; outils/ en contient cinq.
(b) docs/analyse_du_prompt.md:25 cite la balise `<regles_de_prompt_video>` ; le prompt a `<regles_de_prompt>` (prompt_optimisé.txt:47).
(c) kit §6, étape 4 (lignes 184-186) donne quatre questions à l'agent ; CLAUDE.md:77-82 en donne cinq. Il manque « La troisième image montre-t-elle encore le personnage… ».
(d) kit:78 annonce un prompt médian de 830 caractères et un plus long de 1 190. C'est la forme d'aperçu (mesuré : 827 et 1 192). La forme envoyée, images nommées, fait 902 en médiane et 1 297 au plus, et 1 392 si toutes les planches et STYLE.png sont adoptés, pour un plafond de 1 400 (serie.json:95). verif.py:128 ne contrôle que l'aperçu.
(e) canon/CANON.md:37 : « Personnages principals ».
(f) episodes/EP01.md:27-30, « Elements à charger », ne liste que Dodoli, Ti-Jacques et Mano ; le pilote emploie aussi ChokaAgave (7 blocs) et GrosLouis (2 blocs). personnages.json:440 donne « "episodes": [] » pour Choka & Agave.
(g) canon/charte_de_rendu.json:2 dit « Elle fait foi : la composition la lit AVANT… » et la ligne 39 cite « backend/orchestrator.py::_build_video_prompt » : ce chemin n'existe pas ici, et aucun outil ne lit ce fichier.
(h) prompt_optimisé.txt:107 demande de mesurer les clips « contre les planches » ; `rendu.py controler` ne mesure que des clips.

**Conséquence.** Aucune ne bloque. (d) laisse 8 caractères de marge avant le plafond sans contrôle à l'envoi. (f) peut faire oublier deux personnages à qui prépare la phase 1 d'après EP01.md.

**Correction proposée.**

Corriger (a), (b), (c), (e) dans les textes ou dans construire.py. Faire contrôler par verif.py la longueur de la forme envoyée. Compléter « Elements à charger » depuis le découpage. Marquer la charte comme archive ou la brancher.

**Vérificateur.** Les huit points sont vérifiés. Longueurs recalculées avec composition.py : aperçu 826,5 de médiane et 1 192 au plus ; forme envoyée aujourd'hui 902 et 1 297 ; 1 392 si toutes les planches et STYLE.png sont adoptés, pour un plafond de 1 400. Nuance sur (d) : le kit:37 annonce déjà « environ 1 400 caractères une fois les images nommées » ; ce qui manque est le contrôle de cette forme, verif.py:128 et le test ne mesurant que l'aperçu. Aucun outil ni test ne lit charte_de_rendu.json, et le dossier backend/ n'existe pas.

Preuve du vérificateur :

```
rapport_refonte.md:7 (extrait exact) ; analyse_du_prompt.md:25 « Balise `<regles_de_prompt_video>` » contre prompt_optimisé.txt:47 « <regles_de_prompt> » ; CANON.md:37 « ### Personnages principals » ; verif.py:128 « if len(b["prompt"]) > serie["prompt_max_caracteres"]: » ; charte_de_rendu.json:39 « backend/orchestrator.py::_build_video_prompt, juste avant l'envoi au moteur » ; calcul : « envoi actuel 902.0 1297 EP01_007 », « tout adopte + STYLE 944.5 1392 EP01_007 »
```

### Ce que le vérificateur ajoute

Trois points manqués, plus une note de méthode.

1. Les images payées échappent à la porte « un rendu à la fois ». `image()` (outils/rendu.py:476) ne teste que « if not (accord or "").strip(): » ; le contrôle « PORTE FERMÉE » n'existe que dans `lancer` (rendu.py:321-323), comme la limite de trois prises. Reproduit sur la copie : une planche est partie alors que `verif.py --cadence` répondait « PORTE FERMÉE : EP01_001 attend(ent) un regard. » Neuf planches puis neuf images clés peuvent donc s'enchaîner sans regard, contre CLAUDE.md:50. C'est un verrou de cadence : décision de Kamil.

2. Rien ne dit où Kamil signe, et le GO en dépend. Le relecteur le range au point 8 de son inventaire, sans constat propre. `CONFORME` exige un terminal tenu par une personne (rendu.py:207 « if not sys.stdin.isatty(): »), le test demande « 7 blocs sur 8 conformes » (kit:167), `media/` est hors git (.gitignore:1) et la base n'est pas commitée. Dans une séance distante, Kamil n'a ni les clips ni ce terminal : sans chemin écrit (dépôt et médias sur son poste, ou signature à la main dans registre.csv), la phase 2 ne peut pas conclure. À classer bloquant pour la phase 2.

3. La comparaison « 1080p contre 720p agrandi » n'a pas d'outil. kit:165 « génération 1080p contre plan 720p agrandi » et ecarts.md:50 la demandent, mais aucune commande d'agrandissement n'existe dans outils/ (recherche de « agrand » et « upscal » : aucun résultat). L'agrandir demande un modèle ou un service de plus, donc une demande argumentée (CLAUDE.md:58) et un coût que seul le rapport évoque (rapport_refonte.md:43 « environ 960 crédits »).

Note de méthode : par une erreur d'enchaînement, trois commandes gratuites (`planche --element GrosLouis --cout`, `cle --bloc EP01_002 --cout`, `noter --bloc EP01_002 --rien-a-redire`) ont tourné dans le vrai dépôt au lieu de la copie, sans `--accord`. Rien n'est parti et rien n'a été écrit : aucun fichier modifié après 23:40, pas de dossier media/, `git status` inchangé. Toutes les expériences qui écrivent ont été faites sous /tmp/claude-0/s/549322996591/scratchpad/agents/verif-coherence/, avec une fausse commande locale, sans compte ni réseau.

## 4. Faits Higgsfield relus sur ses pages officielles le 26/12/2026

Lecture faite le 26/12/2026 sur les pages officielles (pricing.md « Last updated: 2026-12-26 », blog, centre d'aide en .md, changelog RSS, conditions « Last updated: December 16, 2026 », console API, README/MODELS.md du dépôt public de la commande, skill officielle 0.14.0, paquet npm 1.2.5) et sur l'aide intégrée 1.2.5. Aucun compte, aucune dépense, dépôt non modifié. Pages enregistrées sous /tmp/claude-0/s/549322996591/scratchpad/agents/faits/ (sous-dossiers hc/, gh/, npm_tgz/).

Aucun constat bloquant pour la phase 0. L'essentiel des chiffres de la base est CONFIRMÉ : crédits Seedance 2.6 (80/180/320) et 2.5 (70/160), Flash 30/60 (désormais écrit en clair par Higgsfield), forfaits Ultra 3000 (129 $, 79 $ le premier mois) et Ultra 9000 (375 $ / 115 $ annuel), absence de report, Plus minimum pour Seedance 2.5, adresse MCP, paquet @higgsfield/cli (1.2.5 = dernière version npm), entraînement sur entrées et sorties sauf Enterprise (lu directement, §4.4), remboursement 7 jours, statuts nsfw / ip_detected, mode omni_reference / t2v, option generate_audio, identifiant nano_banana_flash et résolution 2k.

Huit points à traiter avant la phase 1 ou 2 (tous « important ») :
1. `rendu.py voir --cout`, présenté comme gratuit, téléverse les images de référence chez Higgsfield (l'aide dit « Local file paths are auto-uploaded ») : envoi du canon sans accord, sous des conditions qui autorisent l'entraînement.
2. `--wait` attend 10 minutes par défaut et rendu.py ne passe pas `--wait-timeout` : un travail payé peut finir hors registre.
3. Aucune page publique ne donne l'identifiant de Seedance 2.6, 2.6 Flash, Kling 4.0 ni Kling 4.5 Preview ; les paramètres écrits en dur dans rendu.py ne sont documentés que pour seedance_2_5.
4. Des essais bien moins chers existent et la base ne les cite pas : Seedance 2.5 en 480p / Draft (3 crédits/s), Seedance 2.6 Flash 720p (3 crédits/s), Kling 4.5 Preview Draft 480p (1 crédit/s, prix remisé).
5. Promotions datées : Kling 4.5 à -68 % jusqu'au 03/01/2027 (donnée embarquée dans la page tarifs), soldes de Noël 25-28/12, soldes API jusqu'au 01/01 ; les bornes basses du rapport sont des prix de solde.
6. Le rapport dit que l'illimité exclut le MCP : c'est devenu faux (il marche sur le site et par MCP dans Claude, Cowork, ChatGPT ; pas en ligne de commande ni dans Claude Code).
7. Le rapport oublie les packs de crédits (valables 90 jours) entre le forfait et Enterprise / API.
8. `npx skills add higgsfield-ai/skills` (kit §1) installe une skill dont les consignes contredisent les règles du projet (« Don't pre-estimate cost ») et qui contourne rendu.py ; la connexion est uniquement par navigateur avec rappel local, donc impossible telle quelle depuis une session distante sans navigateur.

Hors périmètre, non vérifié : si Kamil travaille sous Windows, la commande npm est un lanceur .cmd ; le passage de prompts contenant « & » ou des guillemets par ce lanceur est à essayer avec `generate cost` avant tout envoi payant.

Rien dans la mémoire utilisateur ne portait sur cette tâche (index vide).

### Modèles et prix lus

```
Lu le 26/12/2026. « cr » = crédits. Prix du site pour un clip 16:9 avec son et sans référence ; l'effet des références sur le coût n'est pas publié.

VIDÉO
Modèle | identifiant de la commande | durée | résolutions | références | crédits | source
Seedance 2.6 | NON PUBLIÉ (servi par le choix « auto » de la 1.2.5) | 4-30 s | 720p, 1080p, 4K ; pas de brouillon | 50 = 30 images + 10 vidéos + 10 sons | 8 / 18 / 32 cr par s (80 / 180 / 320 les 10 s) | blog seedance-2-6-on-higgsfield (18/12) ; blog how-to-make-videos-with-seedance-2-6 ; changelog 18/12
Seedance 2.6 Flash | NON PUBLIÉ | 4-30 s | 720p, 1080p | 20 = 10 images + 5 vidéos + 5 sons | 3 / 6 cr par s (30 / 60 les 10 s) | mêmes pages
Seedance 2.5 | seedance_2_5 (modes t2v, omni_reference, video_edit, video_extension) | 4-30 s | site : Draft 480p, 720p, 1080p, 4K ; commande : 480p, 720p, 1080p | 50 = 30 images + 10 vidéos + 10 sons | 30 (480p) / 70 (720p) / 160 (1080p) / 280 (4K) les 10 s ; essai Higgsfield : 5 s 1080p = 80 cr, 15 cr avec --draft true | blog seedance-2-5-on-higgsfield-2026 (prix « verified in November 2026 ») ; blog higgsfield-cli (16/10) ; README et skill 0.14.0
Seedance 2.5 Flash | non publié | 4-30 s | 480p, 720p | non lu | non lu | centre d'aide how-do-i-use-seedance ; changelog 12/11 (« not available in the US »)
Seedance 2.0 | seedance_2_0 (modes std, fast) | 4-15 s | 480p à 4K | 9 images, 3 vidéos, 3 sons, 12 au total | 60 les 10 s en 720p | MODELS.md ; blog seedance-2-5-pricing-2026
Kling 4.5 Preview (« Kling 4.5 » dans le blog) | NON PUBLIÉ | 3-45 s | Draft 480p ou 1080p seulement | images : 10 (blog 14/12) ou 6 (changelog 17/12) ; pas de vidéo | 1 cr/s en Draft, 2,5 cr/s en 1080p, prix relevés le 14/12 pendant une remise de 68 % qui finit le 03/01/2027 | blog kling-4-5-on-higgsfield ; code de la page /pricing
Kling 4.0 | NON PUBLIÉ | 3-30 s | 720p, 1080p (blog 20/10) ; 4K (centre d'aide 15/12) | 15 = 10 images + 5 vidéos ; 10 images clés | contradictoire dans le même billet : 13,75 ou 25 cr pour 5 s en 720p ; 20 ou 37,5 en 1080p | blog kling-4-0-on-higgsfield
Kling 4.0 Flash | non publié | 3-20 s | 720p | 10 images, 5 vidéos | « lower », non chiffré | changelog 04/11
Kling 3.0 | kling3_0 (--mode std|pro|4k, --sound on|off) | 3-15 s | jusqu'à 4K | image de départ et de fin | non lu | README, model-catalog.md

IMAGE
Modèle | identifiant | résolutions | références | crédits par image | source
Nano Banana 2 | nano_banana_flash | 1k (défaut), 2k, 4k ; 16:9 accepté | 14 sur le site | NON PUBLIÉ | MODELS.md ; centre d'aide how-do-i-use-nano-banana
Nano Banana Pro | nano_banana_2 (alias de nano_banana_pro) | jusqu'à 4K | 14 | 2 cr pour une image 16:9 de 2752 × 1536 (essai Higgsfield du 16/10) | blog higgsfield-cli ; SKILL.md
Nano Banana 3 | NON PUBLIÉ ; « on the web and in Higgsfield MCP », déploiement progressif | 1K, 2K, 4K, 8K | 14 | 1,25 / 1,75 / 3,5 / 11 | blog nano-banana-3-on-higgsfield (08/12)
Nano Banana 2.1 | NON PUBLIÉ | jusqu'à 4K | 14 | non lu | centre d'aide
Nano Banana 2 Lite | nano_banana_2_lite | 1K | 14 | non lu | MODELS.md
Nano Banana | nano_banana | non lu | 8 | non lu | centre d'aide

FORFAITS (pricing.md, dollars, clients des États-Unis, hors taxes)
Starter 270 cr : 19 $. Plus 1 200 cr : 47 $ le premier mois puis 59 $ ; 30 $/mois en annuel. Ultra 3 000 : 79 $ puis 129 $ ; 45 $ annuel. Ultra 6 000 : 150 $ puis 250 $ ; 80 $ annuel. Ultra 9 000 : 225 $ puis 375 $ ; 115 $ annuel (prix de liste 387 $). Team 1 000 cr par siège : 55 $. Scale 2 500 cr par siège : 119,99 $. Crédits d'abonnement sans report ; packs et recharge automatique valables 90 jours, prix non public.

API (open.higgsfield.ai/pricing, solde jusqu'au 01/01/2027 00:00 UTC)
Seedance 2.6 : 0,265 $/s, 0,185 en solde (720p). Seedance 2.6 Flash : 0,120, 0,084. Seedance 2.5 : 0,118, 0,082 (480p). Kling 4.5 Preview : 0,049, 0,034 (480p).
```

### Ce que seul un compte connecté dira

Seul un compte connecté le dira.

`higgsfield model list` (et `--video`, `--image`) :
- l'identifiant exact de Seedance 2.6, Seedance 2.6 Flash, Kling 4.0, Kling 4.0 Flash, Kling 4.5 Preview, Nano Banana 2.1 et Nano Banana 3 ;
- si ces modèles sont ouverts à ce compte et à sa région (déploiement progressif ; certaines fonctions de Seedance 2.5 sont fermées aux États-Unis) ;
- si `seedance_2_5` et `nano_banana_flash` existent toujours sous ces noms.

`higgsfield model get <modèle>` pour seedance_2_5, pour l'identifiant de 2.6 et de Flash, pour Kling, pour nano_banana_flash :
- les valeurs admises de `--mode` (omni_reference et t2v existent-ils pour 2.6 ?) et le nom exact de l'option de son (`generate_audio` pour 2.6 et Kling ?) ;
- le droit de joindre `--start-image` en même temps que des `--image-references`, et si l'image de départ compte dans le plafond ;
- le nombre maximal d'images de référence par envoi, par la commande, pour chaque modèle (Kling 4.5 : 6 ou 10) ;
- la longueur maximale du prompt, si le schéma en déclare une (aucune n'est publiée pour Seedance) ;
- les durées admises (8 à 15 s en valeurs libres ou liste fermée) et les résolutions offertes par la commande (480p, 720p, 1080p ; 4K ?) ;
- l'existence et la forme du brouillon (`--draft true` ou `--resolution 480p`) et la façon de refaire un brouillon retenu en 1080p ;
- l'existence d'un paramètre de graine ; `bitrate_mode` et son défaut ;
- pour nano_banana_flash : plafond de références et valeurs de `--resolution` (2k).

`higgsfield generate cost …` (attention : il téléverse les fichiers locaux, voir F-06a) :
- le coût réel d'un bloc avec 1 à 6 images jointes, son coupé, en 720p (les prix publiés valent « sans référence ») ;
- le coût d'une image Nano Banana 2 en 2K avec références ;
- le prix de Kling 4.5 Preview après la fin de la remise du 3 janvier ;
- le coût d'un brouillon 480p.

`higgsfield account status` et `higgsfield account transactions` :
- le forfait réellement actif, le solde, la date de remise à zéro des crédits ;
- si un refus (nsfw, ip_detected) ou un échec Seedance est bien recrédité, et en combien de temps.

`higgsfield workspace list` / `workspace status` : sur quel workspace les envois sont facturés.

Sur le site, connecté : le prix applicable à la région de Kamil et les taxes, le prix du premier mois le jour de l'achat, le prix des packs de crédits (onglet « Top-up Credits »), les modèles illimités actifs (« Active unlimited models »), le nombre de travaux simultanés du forfait.

À l'essai seulement : le temps réel d'un rendu de 15 s avec références (par rapport aux 10 minutes de `--wait`), le code de sortie et la forme JSON de la commande sur un refus ou un délai dépassé, la possibilité de se connecter depuis une machine sans navigateur, le comportement du lanceur npm sous Windows avec un prompt contenant « & » ou des guillemets, l'effet de `--generate_audio false` sur la synchro des lèvres quand une voix est jointe.

| Id | Gravité | Contre-vérification | Sujet |
|---|---|---|---|
| F-06a | important | confirmé | `voir --cout` téléverse les images de référence |
| F-06b | important | confirmé | Délai d'attente par défaut de `--wait` : 10 minutes |
| F-01 | important | confirmé | Identifiants (job_type) des modèles vidéo |
| F-12a | important | confirmé | Essais moins chers absents de la base (Draft 480p, Flash, Kling 4.5 Preview) |
| F-05b | important | confirmé | Packs de crédits : une voie oubliée entre forfait et Enterprise |
| F-06c | important | confirmé | `npx skills add higgsfield-ai/skills` : consignes contraires aux règles du projet |
| F-06d | important | confirmé | Ligne de commande : paquet, connexion, workspace, débit |
| F-12b | mineur | confirmé | Promotions datées de décembre 2026 et fin au 3 janvier |
| F-05a | mineur | confirmé | Ce que l'offre « illimitée » exclut |
| F-02 | mineur | confirmé | Tableau des modèles vidéo du kit §2 : durées, résolutions, références, crédits |
| F-04 | mineur | confirmé | Les cinq points du kit §1 dont dépend rendu.py |
| F-03 | mineur | confirmé | Modèle d'image écrit en dur |
| F-05c | mineur | confirmé | Forfaits, prix, crédits mensuels, accès aux modèles |
| F-08 | mineur | confirmé | API prépayée distincte |
| F-09 | mineur | confirmé | Conditions : entraînement, droits sur les sorties, remboursement |
| F-10 | mineur | confirmé | Refus (nsfw, ip_detected) et facturation |
| F-11 | mineur | confirmé | Elements et Soul ID |
| F-07 | mineur | confirmé | Connecteur MCP |

### F-06a — `voir --cout` téléverse les images de référence

- Gravité : important · contre-vérification : **confirmé** · statut du fait : contredit
- Où dans la base : docs/kit_higgsfield.md:59-60 ; CLAUDE.md:35 ; outils/rendu.py:316 (`r = higgsfield(["generate", "cost"] + args[2:])`, args contenant `--image-references <chemin local>` posés ligne 275)
- Ce que dit la base :

```
« `python outils/rendu.py voir --cout` appelle `higgsfield generate cost`, qui rend l'estimation sans rien lancer » et « voir [--cout] … estimation (gratuit) »
```

Gratuit en crédits, mais pas sans envoi : l'aide 1.2.5 de `generate cost` dit que les chemins locaux sont téléversés. Chaque `voir --cout` envoie donc jusqu'à 6 images officielles (plus la voix si `--audio`) sur le compte Higgsfield, sans `--accord`, et les conditions (§4.4) autorisent l'entraînement sur les « Inputs ». Le kit §0 s'intitule « Avant d'envoyer quoi que ce soit » et ne le dit pas. Non testé avec un compte : je n'ai pas vu si un second appel re-téléverse les mêmes fichiers. Décision Kamil (envoi du canon) ; piste : estimer sans médias ou avec des identifiants d'upload déjà approuvés.

Citation de la source :

```
Estimate credits without creating a job. For models, params and media flags match generate create. Local file paths are auto-uploaded.
```

Source : /tmp/claude-0/s/549322996591/scratchpad/higgsfield_cli_1.2.5_aide.txt (lignes 267-268) ; conditions : https://higgsfield.ai/terms-of-use-agreement

**Vérificateur.** Extraits exacts et reproduits. Sur une copie, avec une fausse commande qui affiche ses arguments, `rendu.py voir --bloc EP01_027 --cout` appelle bien `generate cost … --image-references production/elements/references/dodoli.jpg --image-references …/ti-jacques.jpg` (chemins locaux), sans `--accord`. L'aide 1.2.5 et le binaire lui-même disent que ces chemins sont téléversés. Deux corrections au constat : (1) « chaque `voir --cout` » est trop fort : le premier plan proposé par défaut, EP01_001, part en `--mode t2v` sans aucune image (reproduit) ; l'envoi ne concerne que les plans à image jointe. (2) Je n'ai pas vu le téléversement se produire (il faut un compte) : la preuve est le texte de l'aide, pas une observation. À ajouter : `higgsfield upload` n'a que `create` et `list` (aide l. 381-383), donc rien pour retirer un fichier envoyé ; et `prompt_optimisé.txt:75` ordonne « Lance « python outils/rendu.py voir --cout » » en phase 0 « aucune dépense ». La base ne traite le cas nulle part (aucun « upload/télévers » dans kit, CLAUDE.md, rendu.py, verif.py).

Preuve du vérificateur :

```
outils/rendu.py:275 `medias += ["--image-references", rel(img)]` ; :283 `medias += ["--audio-references", str(Path(a.audio).resolve())]` ; :316 `r = higgsfield(["generate", "cost"] + args[2:])`. CLAUDE.md:35 « voir [--cout] # prochain plan : images jointes, prompt, estimation (gratuit) ». Aide 1.2.5 l. 267-268 : « Estimate credits without creating a job. / For models, params and media flags match generate create. Local file paths are auto-uploaded. » (relu aussi par `hf generate cost --help`, réseau coupé). Conditions §4.4, page rechargée : « Your Content, Inputs, and Outputs may be used by Company to train… ».
```

### F-06b — Délai d'attente par défaut de `--wait` : 10 minutes

- Gravité : important · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : outils/rendu.py:95-98 ; l'inscription au registre vient après `url = generer(args)` (rendu.py, fonction lancer) ; docs/kit_higgsfield.md:213
- Ce que dit la base :

```
`r = higgsfield(args + ["--wait", "--json"])` sans `--wait-timeout` ; en cas d'échec : « La commande a échoué. Avant de relancer, regarde `higgsfield generate list` »
```

Le défaut est 10 min (README : « `--wait-timeout` | max wait duration (default `10m`) » ; aide 1.2.5 : `generate wait --timeout … (default 10m0s)`). Higgsfield écrit qu'une vidéo peut dépasser ce délai, que la commande rend alors « timed out waiting for job » et que le travail continue côté serveur. Dans rendu.py, ce cas sort par `sys.exit` avant toute écriture : le plan payé n'est ni au registre, ni compté dans les trois prises, ni vu par la porte de cadence, tant que quelqu'un ne l'inscrit pas avec `noter --fichier`. Le message d'erreur oriente bien vers `generate list`, mais rien n'empêche une relance. Correction simple à proposer : passer `--wait-timeout 20m` ou plus (valeur citée par Higgsfield) ; elle touche rendu.py, donc décision Kamil.

Citation de la source :

```
The --wait flag waits 10 minutes by default, and 1080p video can take longer. The job keeps running on the server. higgsfield generate get <job_id> shows its status, and --wait-timeout 20m raises the limit to 20 minutes.
```

Source : https://higgsfield.ai/blog/higgsfield-cli

**Vérificateur.** Citation retrouvée mot pour mot dans le billet officiel (FAQ « Why did my video command time out? », publié le 19/10/2026). Le défaut de 10 min est aussi dans le README officiel et dans l'aide 1.2.5. Dans rendu.py, `generer` sort par `sys.exit` avant toute écriture : `url = generer(args)` (l. 337) précède le premier `enregistrer` (l. 346), et `inscriptible(registre)` (l. 336) ne fait que tester l'écriture. Le plan payé n'est donc ni au registre ni vu par la porte tant que personne ne fait `noter --fichier`. La base traite le cas à moitié : le message d'erreur et kit:213 disent de lire `generate list` avant de relancer ; rien ne règle la cause (aucun `--wait-timeout` dans le dépôt). Le billet montre qu'un clip de 5 s en 1080p a dépassé 10 min : ce ne sera pas un cas rare. À noter : le guide de dépannage officiel conseille « Bump --timeout 30m or retry », et « retry » créerait un second travail payant. Non exécuté par moi : je n'ai pas appelé `lancer --accord`, même sur copie ; la preuve est la lecture du code.

Preuve du vérificateur :

```
outils/rendu.py:95 `r = higgsfield(args + ["--wait", "--json"])` ; :97 « La commande a échoué. Avant de relancer, regarde `higgsfield generate list` : un travail a pu partir et être facturé. » Blog : « The --wait flag waits 10 minutes by default, and 1080p video can take longer. The job keeps running on the server. higgsfield generate get <job_id> shows its status, and --wait-timeout 20m raises the limit to 20 minutes. » et « the call ended with "timed out waiting for job" while the job kept running on the server ». README : « | `--wait-timeout` | max wait duration (default `10m`) | ». Aide l. 345 : « --timeout duration    max wait duration (default 10m0s) ».
```

### F-01 — Identifiants (job_type) des modèles vidéo

- Gravité : important · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : outils/rendu.py:554 et 289-291 ; docs/kit_higgsfield.md:51-53
- Ce que dit la base :

```
« a.modele = a.modele_note or "seedance_2_5" » ; « La documentation de la commande (octobre–novembre 2026) décrit `seedance_2_5` ; l'identifiant de la version 2.6 se lit dans `higgsfield model list`. »
```

`seedance_2_5` est bien l'identifiant documenté (README du dépôt public, blog CLI du 19/10/2026, skill 0.14.0). Aucune page publique lue aujourd'hui ne donne l'identifiant de Seedance 2.6, de 2.6 Flash, de Kling 4.0 ni de Kling 4.5 Preview : le README liste `seedance_2_5`, `seedance_2_0`, `seedance_2_0_mini`, `seedance1_5`, `kling3_0`, `kling3_0_turbo`, `kling2_6` ; MODELS.md n'a même pas de fiche seedance_2_5. Une recherche web sur « seedance_2_6 » ne renvoie rien d'officiel. L'aide 1.2.5 confirme seulement que 2.6 est servi par le choix automatique : « Video uses Seedance 2.6, or 2.5 for drafts and 480p ». Conséquence : les paramètres écrits en dur ligne 289-291 (`--mode omni_reference|t2v`, `--generate_audio false`) ne sont documentés que pour seedance_2_5 ; pour Kling 3.0 le README montre d'autres noms (`--mode pro --sound off`). Passer `--modele` vers 2.6 ou Kling peut donc être refusé par la validation (refus local, sans dépense d'après la skill : « The CLI returns an error and does not submit »). Le kit §2 présente ces modèles comme des options alors que rendu.py ne sait piloter que le schéma de 2.5 : à vérifier avec `model get` avant de choisir le modèle final.

Citation de la source :

```
| `seedance_2_5` | Seedance 2.5 |
```

Source : https://raw.githubusercontent.com/higgsfield-ai/cli/main/README.md

**Vérificateur.** Extraits de la base exacts (rendu.py:554 et 289-291, kit:51-53). README officiel rechargé : la table liste `seedance_2_5`, `seedance_2_0`, `seedance_2_0_mini`, `seedance1_5`, `kling3_0`, `kling3_0_turbo`, `kling2_6` et rien d'autre pour ces familles ; MODELS.md (« Video (22) ») n'a pas de fiche `seedance_2_5`. Ma propre recherche web sur « seedance_2_6 » ne renvoie aucun identifiant officiel. L'exemple Kling du README emploie bien `--duration 5 --mode pro --sound off`. La phrase « The CLI returns an error and does not submit » existe, mais dans references/model-catalog.md (l. 239), pas dans SKILL.md. Nuance contre le constat : la base prévoit déjà la vérification (kit:34-38 « Un écart se corrige dans `rendu.py` avant de dépenser » ; prompt_optimisé.txt:73-75). Nuance qui l'aggrave : le même passage de la doc dit qu'une valeur hors liste peut être corrigée sans refus (« Adjustments — a non-fatal coercion… the CLI picks the closest match and continues ») ; tout écart n'est donc pas refusé avant dépense.

Preuve du vérificateur :

```
outils/rendu.py:554 `a.modele = a.modele_note or "seedance_2_5"` ; :289-291 `"--mode", "omni_reference" if medias else "t2v", … "--generate_audio", "false"`. README l. 307 : « | `seedance_2_5` | Seedance 2.5 | ». Aide 1.2.5 l. 250 : « Video uses Seedance 2.6, or 2.5 for drafts and 480p. »
```

### F-12a — Essais moins chers absents de la base (Draft 480p, Flash, Kling 4.5 Preview)

- Gravité : important · contre-vérification : **confirmé** · statut du fait : changé
- Où dans la base : docs/kit_higgsfield.md:212 et 157 ; aucun mot « draft » ni coût 480p dans kit, rapport ou rendu.py (recherche faite)
- Ce que dit la base :

```
« 720p pour les essais » ; « Une prise coûte 644 crédits en 2.5 720p (736 en 2.6 720p, 1 656 en 2.6 1080p) »
```

Les trois chiffres du kit sont exacts (92 s × 7, 8, 18). Mais Higgsfield recommande lui-même d'essayer moins cher : (1) Seedance 2.5 en 480p coûte 30 crédits les 10 s, soit 276 crédits la prise de 92 s au lieu de 644 ; depuis le 11/12/2026, « 480p Draft » est un réglage de qualité de 2.5 et le brouillon retenu se refait en 1080p en gardant prompt, références et réglages (sur le site ; par la commande, le blog d'octobre montre `--draft true`, 15 crédits pour 5 s). (2) Seedance 2.6 Flash 720p : 3 crédits/s, 276 crédits la prise, mais 10 images au plus et c'est un autre modèle que 2.6. (3) Kling 4.5 Preview Draft 480p : 1 crédit/s (prix remisé, voir F-12b). Seedance 2.6 n'a pas de brouillon : « Neither has a Draft mode, and the lowest quality is 720p ». Limite : un brouillon 480p juge la composition, pas la définition, et la règle du kit « un plan validé en 720p ne se refait pas en 1080p » reste à trancher pour le passage brouillon → final. Décision Kamil (dépense, modèle d'essai).

Citation de la source :

```
Lowering the resolution stretches the credit budget further. A 10-second Seedance 2.5 clip at 480p uses 30 credits, or $1.47, compared with 70 credits and $3.43 at 720p.
```

Source : https://higgsfield.ai/blog/seedance-2-5-pricing-2026 ; https://higgsfield.ai/creator-hub/changelog#seedance-2-5-draft-quality ; https://higgsfield.ai/creator-hub/changelog#seedance-2-6

**Vérificateur.** Citation retrouvée mot pour mot (billet du 20/10/2026, modifié le 10/11). Chiffres du kit exacts (92 × 7 = 644 ; × 8 = 736 ; × 18 = 1 656 ; 92 × 3 = 276). Journal officiel rechargé : 11/12/2026 « Draft Mode is now a quality option in Seedance 2.5… pick 480p Draft in the Quality setting… A draft you like can still be upscaled to 1080p » ; 18/12 « Neither has a Draft mode, and the lowest quality is 720p » ; Flash « up to 10 images, 5 videos, and 5 audio clips ». Billet CLI : « 80 credits for a full render and 15 credits with --draft true ». La base n'a aucun « draft » ni coût 480p (seul kit:47 cite « 480p » comme résolution). Précision utile que le relecteur n'a pas donnée : aucun changement de code n'est requis pour l'essai en 2.5 480p, `--resolution` n'a pas de liste fermée (rendu.py:537) ; reproduit sur copie, `voir --resolution 480p --cout` transmet `--resolution 480p`. Nuance : la formule du journal est « upscaled to 1080p », pas « refait en gardant prompt, références et réglages » (cette formule n'est pas dans la page rechargée).

Preuve du vérificateur :

```
docs/kit_higgsfield.md:212 « 720p pour les essais. Un plan validé en 720p ne se « refait » pas en 1080p » ; :157 « Une prise coûte 644 crédits en 2.5 720p (736 en 2.6 720p, 1 656 en 2.6 1080p) ». Blog : « Lowering the resolution stretches the credit budget further. A 10-second Seedance 2.5 clip at 480p uses 30 credits, or $1.47, compared with 70 credits and $3.43 at 720p. »
```

### F-05b — Packs de crédits : une voie oubliée entre forfait et Enterprise

- Gravité : important · contre-vérification : **confirmé** · statut du fait : contredit
- Où dans la base : docs/rapport_refonte.md:47 ; docs/kit_higgsfield.md:56-57
- Ce que dit la base :

```
« il faut 46 800 à 281 000 crédits, contre 9 000 pour le plus gros forfait individuel, et les crédits ne se reportent pas. Restent Enterprise ou l'API. » ; kit : « une série hebdomadaire ne tient pas dans un forfait individuel »
```

Les 9 000 crédits et l'absence de report sont confirmés (« Subscription credits do not roll over and expire at the end of each credit cycle »). Mais il existe une troisième voie : packs de crédits et recharge automatique, achetables avec un abonnement actif, valables 90 jours (donc reportables d'un mois sur l'autre), « with discount » sur les forfaits payants. Leur prix n'est pas public : il se lit dans l'onglet « Top-up Credits » du compte. Le budget de la porte 2 doit comparer forfait + packs, Enterprise et API. Une seule souscription par compte (« Each account supports one active subscription at a time »).

Citation de la source :

```
Credit Pack credits are valid for 90 days from purchase, and if you cancel your subscription, they stay available on the free plan.
```

Source : https://higgsfield.ai/creator-hub/help-center/credits/how-credit-packs-work

**Vérificateur.** Citation retrouvée mot pour mot. La même page dit qu'un abonnement actif est requis et que tailles et prix se lisent dans l'onglet « Top-up Credits ». pricing.md : « Credit top-ups with discount » (forfaits Plus et Ultra), « buy credit packs to generate more media without changing your current subscription », « Subscription credits do not roll over and expire at the end of each credit cycle ». Page des forfaits rechargée : « Each account supports one active subscription at a time. If you need more credits… upgrade your plan or add Credit Packs. » Le mot « contredit » est un peu fort : la phrase du kit sur le forfait seul reste vraie ; c'est le « Restent Enterprise ou l'API » du rapport qui oublie une voie. Le prix des packs n'étant pas public, personne ne peut dire aujourd'hui si cette voie tient le budget : c'est une question à poser, pas une solution acquise.

Preuve du vérificateur :

```
docs/rapport_refonte.md:47 « contre 9 000 pour le plus gros forfait individuel, et les crédits [ne se reportent pas]… Restent Enterprise ou l'API. » ; docs/kit_higgsfield.md:56-57 « une série hebdomadaire ne tient pas dans un forfait individuel ». Centre d'aide : « Credit Pack credits are valid for 90 days from purchase, and if you cancel your subscription, they stay available on the free plan. »
```

### F-06c — `npx skills add higgsfield-ai/skills` : consignes contraires aux règles du projet

- Gravité : important · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/kit_higgsfield.md:31 ; à rapprocher de CLAUDE.md règle 1 (« Avant de le demander : nombre de générations, modèle, résolution, coût lu dans l'outil, solde ») et règle 6
- Ce que dit la base :

```
Bloc d'installation : « npx skills add higgsfield-ai/skills »
```

La commande existe et est bien la voie officielle. Mais elle installe dans l'agent une skill « higgsfield-generate » (version 0.14.0 lue aujourd'hui) qui lui dit de ne pas estimer le coût, de choisir seul un modèle et de lancer `higgsfield generate create … --wait` directement, donc hors de rendu.py (accord, cadence, trois prises, registre). Elle se déclenche sur des demandes comme « make a video ». La base n'en a pas besoin : rendu.py appelle la commande lui-même. À retirer du kit ou à encadrer ; décision Kamil (nouvel outil, verrous). Le centre d'aide précise aussi que cette commande installe la CLI en même temps.

Citation de la source :

```
5. Don't pre-estimate cost or optimize for cheaper models unless the user asks. Prefer the quality default first.
```

Source : https://raw.githubusercontent.com/higgsfield-ai/skills/main/higgsfield-generate/SKILL.md

**Vérificateur.** Citation retrouvée mot pour mot dans SKILL.md (version 0.14.0). Même fichier : déclencheurs « "generate an image", "make a video", "animate this photo"… », règle 6 « Pass `--wait` to `generate create`… », règle 4 « Pick a sane default model », et `allowed-tools: Bash`. Cela contredit CLAUDE.md règle 1 (« coût lu dans l'outil » avant de demander l'accord) et court-circuite rendu.py. Deux faits que le relecteur n'a pas donnés : INSTALL.md dit que la commande « Installs all eight skills » (neuf sont listées, dont `higgsfield-websites` qui construit et déploie des sites, et `higgsfield-soul-id`) ; et le centre d'aide confirme qu'elle sert aussi à mettre la CLI à jour (« Update to the latest CLI version by re-running npx skills add higgsfield-ai/skills »). rendu.py n'a besoin que du binaire (`shutil.which("higgsfield")`, l. 65). La ligne n'apparaît qu'en kit:31 ; ni CLAUDE.md ni prompt_optimisé.txt ne la demandent.

Preuve du vérificateur :

```
docs/kit_higgsfield.md:31 « npx skills add higgsfield-ai/skills ». SKILL.md l. 48 : « 5. Don't pre-estimate cost or optimize for cheaper models unless the user asks. Prefer the quality default first. » CLAUDE.md règle 1 : « Avant de le demander : nombre de générations, modèle, résolution, coût lu dans l'outil, solde. »
```

### F-06d — Ligne de commande : paquet, connexion, workspace, débit

- Gravité : important · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/kit_higgsfield.md:26-30 ; outils/rendu.py:67 (message d'installation)
- Ce que dit la base :

```
« npm install -g @higgsfield/cli », « higgsfield auth login », « higgsfield account status », « higgsfield model list »
```

Paquet : @higgsfield/cli, dernière version npm = 1.2.5 (celle de l'aide fournie) ; son installation télécharge un binaire depuis les releases GitHub (install.js lu, non exécuté). Connexion : uniquement OAuth par navigateur avec rappel local (« Start browser-based OAuth login », option `--port` « Loopback callback port ») ; pas de clé d'API (« No API key »), et aucune connexion par jeton ou par code n'est documentée. `auth token` affiche le jeton, mais aucune page ne dit comment en fournir un. Le jeton est de courte durée (« tokens are short-lived. Re-run `higgsfield auth login` »). Introuvable sur le site officiel, un tiers (billet DEV Community) décrit un contournement par redirection de port : non lu en entier, non vérifié. Conséquence pratique : une session distante sans navigateur ne peut pas se connecter telle quelle ; la commande doit tourner là où Kamil a un navigateur. Un abonnement payant est requis (« A paid Higgsfield subscription »). Workspace : groupe `workspace` (list, set, status, unset dans 1.2.5 ; le blog d'octobre disait `workspace select`, le nom a changé) ; un compte personnel n'en montrait qu'un, « Private ». La base ne vérifie pas le workspace avant d'envoyer. Débit : travaux simultanés selon le forfait (Starter 2 vidéos / 4 images ; Plus mensuel 6 / 8 ; Plus annuel et Ultra « Unlimited paid parallel generations ») ; erreur « HTTP 429 — too many requests. Back off. » ; aucun chiffre de débit publié pour la commande (conditions §1.5 : limites modifiables sans préavis).

Citation de la source :

```
No API key. You sign in through the browser with a regular Higgsfield account.
```

Source : https://higgsfield.ai/blog/higgsfield-cli ; https://registry.npmjs.org/@higgsfield%2fcli/latest ; aide 1.2.5 lignes 72-80

**Vérificateur.** Vérifié point par point. npm : `@higgsfield/cli` 1.2.5, `postinstall: node install.js`, qui télécharge depuis `https://github.com/higgsfield-ai/cli/releases/download/v${VERSION}/…`. Connexion : aide l. 73 « Start browser-based OAuth login », l. 80 « --port int   Loopback callback port » ; billet : « A paid Higgsfield subscription. » ; README : « tokens are short-lived. Re-run `higgsfield auth login`. » Workspace : aide l. 428-431 (list, set, status, unset) contre « workspace select » dans le billet et « list / select / unset » dans le README. Aucun « workspace » dans le dépôt. Débit : pricing.md « Parallel generations: up to 2 Videos, 4 Images » (Starter), « up to 6 Videos, 8 Images » (Plus mensuel), « Unlimited paid parallel generations » ; dépannage : « Higgsfield API error (HTTP 429) — too many requests. Back off. » Ma recherche web ne trouve, pour une machine sans navigateur, que le billet tiers déjà signalé : aucune source officielle contraire. Complément non documenté, vu dans le binaire par `strings` : variables `HIGGSFIELD_CREDENTIALS_PATH`, `HIGGSFIELD_WORKSPACE_ID`, `HIGGSFIELD_OAUTH_REDIRECT_URI` ; je n'ai rien testé. La conséquence (une session distante ne peut pas se connecter telle quelle) est une déduction solide, pas une observation.

Preuve du vérificateur :

```
docs/kit_higgsfield.md:26-30 « npm install -g @higgsfield/cli / higgsfield auth login / higgsfield account status / higgsfield model list / higgsfield model get seedance_2_5 » ; outils/rendu.py:67 « Commande « higgsfield » introuvable : npm install -g @higgsfield/cli puis higgsfield auth login ». Blog : « No API key. You sign in through the browser with a regular Higgsfield account. »
```

### F-12b — Promotions datées de décembre 2026 et fin au 3 janvier

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/rapport_refonte.md:38, 43 et 47
- Ce que dit la base :

```
« Kling 4.5 1080p (7,75) » crédits/s, « d'un tiers pour Kling, sans la promotion qui s'arrête le 3 janvier » ; « Aux tarifs d'appel de l'API, le plancher est de 295 à 425 $ par épisode en 2.5 et de 666 à 954 $ en 2.6, résolution non précisée »
```

La date du 3 janvier est confirmée par une donnée embarquée dans la page tarifs officielle (pas par un texte) : remise de 68 % sur Kling 4.5 du 14/12/2026 au 03/01/2027 23:59:59 UTC. Le blog officiel du 14/12 donne 2,5 crédits/s en 1080p et 1 crédit/s en Draft 480p sans dire que c'est remisé ; 2,5 ÷ 0,32 ≈ 7,8, ce qui recoupe les 7,75 du rapport (source tierce). Le prix hors promotion n'est écrit nulle part sur le site : à lire dans `generate cost` après le 3 janvier. Autres dates lues : « christmas_sale », 70 %, du 25 au 28/12/2026 (même donnée embarquée ; son lien avec le prix annuel affiché n'est pas prouvé, mais pricing.md donne pour Ultra 9000 annuel « $115/mo … (list price $387/mo) », soit 70 % de moins) ; soldes API jusqu'au 1er janvier 00:00 UTC. Les bornes basses du rapport pour l'API (295 $ et 666 $) sont donc des prix de solde : hors solde, 425 $ et 954 $. La résolution est en fait précisée : le prix 2.5 est celui du 480p, le prix 2.6 celui du 720p, donc les deux lignes ne se comparent pas. Le prix « 79 $ le premier mois » est lui aussi une offre à durée limitée (changelog du 11/11 : « Offers change over time »). Une donnée embarquée cite aussi un « seedance_2_5_cashback » (fin le 01/01/2027 pour l'annuel), sans aucune explication publique : je ne peux pas dire ce qu'il donne. Tout chiffrage de janvier doit être relu le jour de l'achat.

Citation de la source :

```
source:"generation_price_discount",datetimes:{starts_at:"2026-12-14T00:00:00Z",ends_at:"2027-01-03T23:59:59Z"},params:{kling_4_5_percent_off:68,happy_wan_percent_off:70,…} — et, sur la console API : « Save 30% on Seedance 2.6 … Sale until Jan 1, 00:00 UTC »
```

Source : https://higgsfield.ai/pricing (code source de la page) ; https://higgsfield.ai/blog/kling-4-5-on-higgsfield ; https://open.higgsfield.ai/pricing

**Vérificateur.** Faits exacts. La donnée embarquée est bien dans le code de la page tarifs ; la citation du relecteur en retire seulement les marqueurs de sérialisation (`$R[46]=`). Kling 4.5 : « 2.5 credits per second at 1080p and 1 credit per second at 480p » (billet du 14/12/2026). Console API : « Save 30% on Seedance 2.6… Sale until Jan 1, 00:00 UTC », 2.6 « from $0.265/s » soldé « $0.185/s », 2.5 « from $0.118/s » soldé « $0.082/s ». J'ai vérifié que le prix d'appel de 2.5 est celui du 480p : `configuration_label:"480p", detail:"$0.0824 / sec", original_amount:"0.1177", discount_expires_at:"2027-01-01T00:00:00Z"`. 3 600 s × 0,082 = 295 $ ; × 0,118 = 425 $ ; × 0,185 = 666 $ ; × 0,265 = 954 $ : les bornes basses du rapport sont bien des prix de solde. Non retrouvé : « Offers change over time » (absent de la page du journal rechargée). Gravité ramenée à « mineur » : la base dit déjà de relire les prix avant de payer (kit:3-4 ; CLAUDE.md « Lire la liste des modèles et les prix dans l'outil ; ne rien inventer »), le rapport signale déjà que le tarif annuel « serait promotionnel », et le budget se mesure à la porte 2.

Preuve du vérificateur :

```
docs/rapport_refonte.md:38 « | Kling 4.5 1080p (7,75) | 27 900 | 357 $ / 1 163 $ | » ; :47 « le plancher est de 295 à 425 $ par épisode en 2.5 et de 666 à 954 $ en 2.6, résolution non précisée ». Page tarifs : `source:"generation_price_discount",datetimes:$R[46]={starts_at:"2026-12-14T00:00:00Z",ends_at:"2027-01-03T23:59:59Z"},params:$R[47]={kling_4_5_percent_off:68,happy_wan_percent_off:70,…}` et `source:"christmas_sale",…ends_at:"2026-12-28T00:00:00Z"…discount_percent:70`.
```

### F-05a — Ce que l'offre « illimitée » exclut

- Gravité : mineur (relecteur : important) · contre-vérification : **confirmé** · statut du fait : changé
- Où dans la base : docs/rapport_refonte.md:27
- Ce que dit la base :

```
« L'offre « illimitée » exclut MCP, CLI et automatisation »
```

La page citée par le rapport dit aujourd'hui l'inverse pour le MCP : l'illimité et les générations gratuites marchent sur le site et par MCP dans Claude (chat), Cowork et ChatGPT ; ils ne marchent pas en ligne de commande, dans Claude Code, Canvas ni Supercomputer. L'automatisation reste interdite (« designed for personal, human use only - automation tools … are strictly prohibited »). Le blog CLI d'octobre disait encore « Unlimited models : No » pour le MCP : la règle a changé depuis. Portée pour le projet : sur les forfaits individuels, l'illimité ne couvre que des modèles d'image (Nano Banana 365 jours, Nano Banana 3 en 2K pendant 7 jours…) et 4 brouillons gratuits Kling 4.5 en 480p ; aucun Seedance. Les planches et images clés faites à la main sur le site ou dans Claude (chat) pourraient donc ne rien coûter, alors que `rendu.py planche` / `cle` (ligne de commande) débitent toujours des crédits. Les vidéos restent payantes partout.

Citation de la source :

```
Unlimited and free generations are available on the web and via MCP (Claude, ChatGPT). Not in CLI, Canvas, or Supercomputer.
```

Source : https://higgsfield.ai/pricing.md

**Vérificateur.** Citation retrouvée mot pour mot dans pricing.md (« Last updated: 2026-12-26 »), et plus bas : « via MCP in Claude chat, Cowork, and ChatGPT. Not in CLI, Canvas, or Supercomputer ». Le rapport (l. 27) est donc dépassé pour le MCP ; l'automatisation reste interdite (« designed for personal, human use only - automation tools… are strictly prohibited »). « Claude Code » n'est pas dans pricing.md : cette précision vient du centre d'aide (« In Claude Code, CLI, Canvas, and Supercomputer, generations deduct credits »), que j'ai rechargé. Le billet CLI du 19/10 porte bien « Unlimited models : No ». Gravité ramenée à « mineur » : l'illimité ne couvre aucun Seedance, l'économie ne porte que sur des images à quelques crédits, et passer par le site ou le chat sort du journal tenu par rendu.py.

Preuve du vérificateur :

```
docs/rapport_refonte.md:27 « L'offre « illimitée » [exclut MCP, CLI et automatisation](https://higgsfield.ai/pricing.md). » pricing.md l. 38 : « Unlimited and free generations are available on the web and via MCP (Claude, ChatGPT). Not in CLI, Canvas, or Supercomputer. »
```

### F-02 — Tableau des modèles vidéo du kit §2 : durées, résolutions, références, crédits

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/kit_higgsfield.md:43-49
- Ce que dit la base :

```
« Seedance 2.6 | 4–30 s | 720p, 1080p, 4K | 50 | 80 (720p), 180 (1080p), 320 (4K) » ; « Seedance 2.6 Flash | non revérifiée | 720p, 1080p | 20 | environ 30 et 60 (déduit des remises) » ; « Seedance 2.5 | 4–30 s | 480p, 720p, 1080p | à lire avec `model get` | 70 (720p), 160 (1080p) » ; « Kling 4.0 | 3–30 s | jusqu'à 4K | 10 images, 5 vidéos » ; « Kling 4.5 Preview | 3–45 s | jusqu'à 1080p | non revérifiées »
```

Tout ce qui est chiffré est exact. Précisions à reporter : (1) Seedance 2.6 : « 50 » = 30 images, 10 vidéos, 10 sons. (2) Flash : durée 4 à 30 s ; « 20 » = 10 images, 5 vidéos, 5 sons ; 30 et 60 crédits sont maintenant écrits en clair (« Seedance 2.6 Flash costs 3 at 720p and 6 at 1080p »). (3) Seedance 2.5 : jusqu'à 50 références dont 30 images ; le site ajoute le 480p à 30 crédits et le 4K à 280 crédits les 10 s, mais la doc de la commande s'arrête à 1080p (« Supports 4–30s output up to 1080p »). (4) Kling 4.0 : le blog du 20/10 dit 720p et 1080p, le centre d'aide du 15/12 dit 4K ; crédits contradictoires dans le même billet (13,75 puis 25 pour 5 s en 720p). (5) Kling 4.5 Preview : seulement Draft 480p ou 1080p, pas de 720p ; références : 10 images selon le blog du 14/12, 6 selon le changelog du 17/12 (le pilote en joint jusqu'à 6) ; 2,5 crédits/s en 1080p et 1 crédit/s en Draft (prix remisé, F-12b) ; « Availability: all paid plans ». Réserve générale : ces prix valent pour un clip « with sound and no references » ; le son coupé ne change pas le coût (« The sound toggle doesn't change the cost »), mais l'effet des références sur le coût n'est écrit nulle part pour Seedance (pour Kling 4.0 : « The credit cost may vary depending on the number of reference inputs you add »). Seul `generate cost` le dira.

Citation de la source :

```
Credits scale with length and resolution: Seedance 2.6 costs 8 credits per second at 720p, 18 at 1080p and 32 at 4K, and Seedance 2.6 Flash costs 3 at 720p and 6 at 1080p. Bitrate doesn't change the price.
```

Source : https://higgsfield.ai/blog/how-to-make-videos-with-seedance-2-6 ; https://higgsfield.ai/blog/seedance-2-6-on-higgsfield ; https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026 ; https://higgsfield.ai/blog/kling-4-5-on-higgsfield ; https://higgsfield.ai/creator-hub/changelog#kling-4-5-reference

**Vérificateur.** Les lignes 45-49 du kit sont citées exactement, et les chiffres tiennent. Journal du 18/12/2026 : « clips of 4 to 30 seconds », « up to 30 images, 10 videos, and 10 audio clips », Flash « up to 10 images, 5 videos, and 5 audio clips, and tops out at 1080p ». Seedance 2.5 : « 10 seconds, 480p 30 credits… 720p 70 credits… 1080p 160 credits… 4K 280 credits ». Kling (billet du 14/12) : 4.0 « 30 seconds », « 720p, 1080p or 4K », « Up to 10 images » ; 4.5 « 45 seconds », « 480p draft, 1080p final ». Journal du 17/12 : « up to 6 images can guide a video ». « The sound toggle doesn't change the cost of a generation » est dans la page d'aide Seedance ; « with sound and no references » dans le billet 2.6. Non vérifié par moi : la contradiction de crédits du billet Kling 4.0 (13,75 puis 25), page hors des sources données.

Preuve du vérificateur :

```
docs/kit_higgsfield.md:45 « | Seedance 2.6 | 4–30 s | 720p, 1080p, 4K | 50 | 80 (720p), 180 (1080p), 320 (4K) | ». Blog : « Credits scale with length and resolution: Seedance 2.6 costs 8 credits per second at 720p, 18 at 1080p and 32 at 4K, and Seedance 2.6 Flash costs 3 at 720p and 6 at 1080p. Bitrate doesn't change the price. »
```

### F-04 — Les cinq points du kit §1 dont dépend rendu.py

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/kit_higgsfield.md:34-37 ; outils/rendu.py:289-291
- Ce que dit la base :

```
« le mode `omni_reference`, l'option `generate_audio`, le nombre d'images de référence admises (6 au plus dans le pilote), le droit de joindre une image de départ en plus des références, et la longueur de prompt admise (… environ 1 400 caractères …) »
```

Pour seedance_2_5 : (a) confirmé, quatre modes `t2v` / `omni_reference` / `video_edit` / `video_extension`, et `t2v` n'accepte aucun média (cohérent avec rendu.py:289 et kit:206). (b) confirmé : `--generate_audio` règle le son de sortie. (c) confirmé : jusqu'à 50 références dont 30 images ; 6 passent largement. (d) non confirmé noir sur blanc : la doc liste les rôles `start_image`, `end_image`, `image_references` pour le même mode et dit d'utiliser `omni_reference` « for reference inputs, including start/end frames », sans écrire que les deux se cumulent dans un même envoi (pour seedance_2_0, MODELS.md le laisse entendre : « At most 9 image references are allowed (counting start_image and end_image) »). À lire dans `model get`. (e) introuvable : aucune longueur maximale publiée pour Seedance. Deux consignes officielles se contredisent : le guide de la commande, que heritage.md cite, dit « Keep it under ~200 tokens. Models distort with very long prompts » (le prompt médian de 830 caractères est à cette limite, le plus long la dépasse) ; le guide Seedance 2.5 dit « As long as the scene needs » avec des exemples bien plus longs. Seul Kling 4.0 a un chiffre (« Up to 8,000 tokens »). Le centre d'aide prévient : « Very long or complex prompts and heavy input files can fail or take longer than usual ». À noter pour le test GO / NO-GO : le même guide Seedance 2.5 écrit que les exclusions explicites aident (« Explicitly excluding what shouldn't appear … prevents more failures than adding more positive description does »), à l'inverse de la règle « aucune négation » que la base tient de l'ancien moteur et du guide de la commande ; ce n'est pas un défaut, c'est une variable à éprouver, décision Kamil.

Citation de la source :

```
`seedance_2_5` accepts `--audio-references` (or `--audio`) in `omni_reference` mode. Its `--generate_audio` flag separately controls output audio.
```

Source : https://raw.githubusercontent.com/higgsfield-ai/skills/main/higgsfield-generate/references/media-inputs.md ; …/higgsfield-generate/SKILL.md ; …/references/prompt-engineering.md ; https://higgsfield.ai/blog/seedance-2-5-prompting-guide

**Vérificateur.** Citation retrouvée mot pour mot (media-inputs.md l. 85). (a) SKILL.md l. 100 : « Modes `t2v` / `omni_reference` / `video_edit` / `video_extension`; use `omni_reference` for reference inputs, including start/end frames; `t2v` accepts no media. » (b) confirmé. (c) « Up to 50 references » est dans le billet 2.5 ; « dont 30 images » ne s'y trouve pas, seulement par renvoi du billet 2.6 (« keeps the same… reference limit as Seedance 2.5 ») : valable pour le site, pas prouvé pour la commande. (d) et (e) : rien d'écrit, comme le dit le relecteur ; pour seedance_2_0, MODELS.md l. 615 porte bien « At most 9 image references are allowed (counting start_image and end_image). » Les deux consignes contraires existent : prompt-engineering.md « Keep it under ~200 tokens. Models distort with very long prompts. » ; guide Seedance 2.5 « How long should a Seedance 2.5 prompt be? As long as the scene needs. » et « Explicitly excluding what shouldn't appear, modern artifacts, music, dialogue, prevents more failures than adding more positive description does. » La base renvoie déjà ces cinq points à `model get` (kit:34-38, prompt_optimisé.txt:73-75) : rien à corriger avant d'avoir un compte.

Preuve du vérificateur :

```
docs/kit_higgsfield.md:35-37 « le mode `omni_reference`, l'option `generate_audio`, le nombre d'images de référence admises (6 au plus dans le pilote), le droit de joindre une image de départ en plus des références, et la longueur de prompt admise ». media-inputs.md : « `seedance_2_5` accepts `--audio-references` (or `--audio`) in `omni_reference` mode. Its `--generate_audio` flag separately controls output audio. »
```

### F-03 — Modèle d'image écrit en dur

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : outils/rendu.py:501 et 521-522
- Ce que dit la base :

```
`args = ["generate", "create", "nano_banana_flash", "--prompt", prompt, "--aspect_ratio", "16:9", "--resolution", "2k"]`
```

`nano_banana_flash` est l'identifiant de Nano Banana 2, celui que Higgsfield conseille pour les personnages de dessin animé ; `nano_banana_2`, cité par l'aide, est un alias de Nano Banana Pro (« The id `nano_banana_2` is an alias for Nano Banana Pro, not Nano Banana 2 »). Les paramètres de rendu.py sont valides d'après MODELS.md : `--aspect_ratio` accepte 16:9, `--resolution` accepte 1k, 2k, 4k (défaut 1k), `--image-references` se répète. Références : 14 au plus sur le site pour Nano Banana 2 (la doc de la commande dit « 1+ references, often up to 8 » pour la plupart des modèles d'image). Coût : non publié pour Nano Banana 2 ; repères officiels : Nano Banana Pro en 16:9 2K = 2 crédits (essai Higgsfield du 16/10), Nano Banana 3 = 1,25 (1K), 1,75 (2K), 3,5 (4K), 11 (8K). Modèles d'image existants aujourd'hui : Nano Banana 3 (08/12/2026, « on the web and in Higgsfield MCP », déploiement progressif), Nano Banana Pro, 2.1, 2, 2 Lite, Nano Banana ; le centre d'aide dit que pour une série avec le même visage, « Nano Banana 2.1 holds it most reliably ». Identifiants de 2.1 et 3 : dans aucune doc publique.

Citation de la source :

```
| `--resolution` | false | `1k` | `1k`, `2k`, `4k` |
```

Source : https://raw.githubusercontent.com/higgsfield-ai/cli/main/MODELS.md (section « nano_banana_flash — Nano Banana 2 ») ; https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-use-nano-banana ; https://higgsfield.ai/blog/nano-banana-3-on-higgsfield

**Vérificateur.** Citation exacte, section « nano_banana_flash — Nano Banana 2 » de MODELS.md ; `--aspect_ratio` y admet `16:9` et `--image-references` est « (repeated) ». SKILL.md l. 92 : « The id `nano_banana_2` is an alias for Nano Banana Pro, not Nano Banana 2 ». Centre d'aide : « For a series with the same face or product, Nano Banana 2.1 holds it most reliably » et « In Nano Banana 3, Nano Banana Pro, Nano Banana 2, Nano Banana 2.1, and Nano Banana 2 Lite, up to 14 ». Billet Nano Banana 3 : « 1.25 credits at 1K, 1.75 credits at 2K, 3.5 credits at 4K, and 11 credits at 8K ». Non retrouvé tel quel : « on the web and in Higgsfield MCP » pour Nano Banana 3 (le billet dit « Nano Banana 3 is in the Higgsfield MCP model list » et « rolling out gradually »). Rien à corriger dans rendu.py.

Preuve du vérificateur :

```
outils/rendu.py:501 `args = ["generate", "create", "nano_banana_flash", "--prompt", prompt, "--aspect_ratio", "16:9", "--resolution", "2k"]`. MODELS.md : « | `--resolution` | false | `1k` | `1k`, `2k`, `4k` | ».
```

### F-05c — Forfaits, prix, crédits mensuels, accès aux modèles

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/rapport_refonte.md:124 et 31 ; docs/kit_higgsfield.md:51-52
- Ce que dit la base :

```
« un mois d'Ultra 3000 (129 $, 79 $ le premier mois) » ; « Ultra 9000 annuel (115 $/mois) et … mensuel (375 $) » ; « Seedance 2.5 demande la formule Plus ou supérieure »
```

Lu sur pricing.md daté du jour. Individuels : Free (0 crédit), Starter 270 crédits à 19 $, Plus 1 200 (47 $ le premier mois puis 59 $ ; 30 $/mois en annuel), Ultra 3 000 (79 $ puis 129 $ ; 45 $ annuel), Ultra 6 000 (150 $ puis 250 $ ; 80 $ annuel), Ultra 9 000 (225 $ le premier mois puis 375 $ ; 115 $ annuel, prix de liste 387 $). Le rapport omet les 225 $ du premier mois d'Ultra 9000. Équipes : Team (2-9 sièges, 1 000 crédits par siège), Scale (5-15, 2 500), Enterprise sur devis. Plus et Ultra : « All Seedance models » ; Starter : seulement « Seedance 2.0 Fast & 2.0 Mini access ». Ligne de commande et MCP : aucun palier particulier, il faut un abonnement payant actif. Prix en dollars pour un client des États-Unis, hors taxes : « Prices in other regions can differ » ; le prix applicable à La Réunion se lit sur /pricing une fois connecté. Les annuels renouvellent les crédits tous les 30 jours. Le « sans entraînement sur vos données » n'est inclus que dans Enterprise (« Not included » pour Team et Scale).

Citation de la source :

```
Ultra, 3,000 credits per month: $45/mo billed annually ($540 per year), or $79 for the first month on monthly billing, then $129/mo.
```

Source : https://higgsfield.ai/pricing.md ; https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-use-seedance

**Vérificateur.** Citation retrouvée mot pour mot dans pricing.md (« Last updated: 2026-12-26 »). Tableau : « | Ultra | 9,000 | $225 first month, then $375/mo | $115/mo, billed $1,380 yearly (list price $387/mo) | » ; Starter « Seedance 2.0 Fast & 2.0 Mini access » ; Plus et Ultra « All Seedance models » ; Team et Scale « Not included: No training on your data », Enterprise « No training on your data » ; « Prices in other regions can differ ». Les trois extraits de la base sont exacts, et le rapport omet bien les 225 $ du premier mois d'Ultra 9000.

Preuve du vérificateur :

```
docs/rapport_refonte.md:124 « un mois d'Ultra 3000 … (129 $, 79 $ le premier mois) » ; :31 « Ultra 9000 annuel (115 $/mois) et 0,0417 $ en mensuel (375 $) ». pricing.md l. 10 : « Ultra, 3,000 credits per month: $45/mo billed annually ($540 per year), or $79 for the first month on monthly billing, then $129/mo. »
```

### F-08 — API prépayée distincte

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/rapport_refonte.md:27 et 47
- Ce que dit la base :

```
« une API prépayée distincte » ; « Restent Enterprise ou l'API »
```

Elle existe, hors abonnement : compte séparé, clé d'API créée sur open.higgsfield.ai, solde en dollars (recharge minimale 5 $, fonds valables un an), vidéo facturée à la seconde ; les crédits du forfait ne s'y transfèrent pas. Prix lus aujourd'hui : Seedance 2.6 à partir de 0,265 $/s (0,185 $ en solde, 720p) ; Seedance 2.6 Flash 0,120 $/s (0,084) ; Seedance 2.5 à partir de 0,118 $/s (0,082, en 480p) ; Kling 4.5 Preview 0,049 $/s (0,034, 480p) ; solde jusqu'au 1er janvier 00:00 UTC. Trois faits utiles que la base n'a pas : les échecs ne sont pas facturés (« You're only charged for generations that finish successfully ») ; la console a un réglage « Exclude outputs from training » (il ne couvre que les résultats, pas les entrées) ; 20 requêtes simultanées dès la création d'une clé. La page des limites de débit de la doc API a renvoyé 403 : non lue. C'est un autre service que la commande `higgsfield` : rendu.py ne sait pas l'appeler.

Citation de la source :

```
A subscription on higgsfield.ai and the API are two separate products with separate billing. Your plan, credits, and Unlimited access belong to your higgsfield.ai account and don't apply to the API, which runs on its own balance in US dollars.
```

Source : https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api ; https://open.higgsfield.ai/pricing

**Vérificateur.** Citation retrouvée mot pour mot, suivie de « Plan credits can't be moved to the API balance. » Même page : « the minimum top-up is $5 », « You're only charged for generations that finish successfully. If a request fails, its cost returns to your balance automatically. », « turn on Exclude outputs from training. It applies to the results of your generations. », « Creating a key unlocks 20 concurrent requests. » Prix relus sur la console (voir F-12b). Non vérifié par moi : la durée de validité d'un an des fonds et la page des limites de débit.

Preuve du vérificateur :

```
docs/rapport_refonte.md:27 « ou par une [API prépayée distincte] » ; :47 « Restent Enterprise ou l'API. » Centre d'aide : « A subscription on higgsfield.ai and the API are two separate products with separate billing. Your plan, credits, and Unlimited access belong to your higgsfield.ai account and don't apply to the API, which runs on its own balance in US dollars. »
```

### F-09 — Conditions : entraînement, droits sur les sorties, remboursement

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/kit_higgsfield.md:11-12 ; docs/rapport_refonte.md:51
- Ce que dit la base :

```
« Les conditions de Higgsfield lui permettent d'entraîner ses modèles sur tes entrées et tes créations, sauf contrat Enterprise (lecture via une source tierce, à relire dans les conditions). » ; « Le remboursement se limite à 7 jours sans crédit consommé »
```

Relu directement dans les conditions (mise à jour du 16/12/2026), §4.4 : la mention « source tierce » du kit peut être levée. Entraînement sur contenu, entrées et sorties ; exception pour les contrats Enterprise ; on ne l'arrête pour l'avenir qu'en supprimant le contenu ou le compte, et ce qui a déjà servi ne se retire pas (§16.5 c). Droits : Higgsfield ne revendique ni entrées ni sorties et ne restreint pas l'usage commercial ; les sorties ne sont pas garanties uniques. Remboursement, §9.3 : 7 jours après l'achat initial, aucun crédit utilisé, frais de service jusqu'à 6 %, pas pour les renouvellements. Ajout : §17.2 donne aux consommateurs de l'EEE un droit de rétractation de 14 jours, perdu dès que la fourniture commence ; son application à Kamil dépend de son statut (consommateur ou professionnel), que je n'ai pas vérifié. La ligne de commande et le MCP relèvent des « Developer Terms » (§11) : tout ce qu'un agent génère est imputé au titulaire du compte.

Citation de la source :

```
You acknowledge and agree that Your Content, Inputs, and Outputs may be used by Company to train, develop, enhance, evolve, and improve its (and its affiliates') AI models, algorithms, and related technology, products and services. Different terms apply to enterprise and business customers who use the Service under an Enterprise Agreement (see Section 1.3); under those agreements, Company does not use the customer's content to train or improve its AI models
```

Source : https://higgsfield.ai/terms-of-use-agreement

**Vérificateur.** Citation retrouvée mot pour mot dans les conditions (« Last updated: December 16, 2026 »), suivie de « and that content is handled as confidential ». §9.3 : « You may request a refund within seven (7) days of your initial purchase… provided no Credits… have been… », « a service fee not exceeding six percent (6%) », « only to initial purchases, not renewals ». §17.2 : « Right of Withdrawal (EU/EEA and UK Consumers)… within fourteen (14) days ». §11.1 : « applies to you if you access or use the Service through the API, MCP, CLI ». La réserve « lecture via une source tierce » de kit:12 peut être levée. Non relu par moi : §16.5 c (ce qui a déjà servi à l'entraînement ne se retire pas).

Preuve du vérificateur :

```
docs/kit_higgsfield.md:11-12 « Les conditions de Higgsfield lui permettent d'entraîner ses modèles sur tes entrées et tes créations, sauf contrat Enterprise (lecture via une source tierce, à relire dans les conditions). » Conditions §4.4 : « You acknowledge and agree that Your Content, Inputs, and Outputs may be used by Company to train, develop, enhance, evolve, and improve its (and its affiliates') AI models… under those agreements, Company does not use the customer's content to train or improve its AI models ».
```

### F-10 — Refus (nsfw, ip_detected) et facturation

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/kit_higgsfield.md:213-214 et 77 ; outils/rendu.py:105-106
- Ce que dit la base :

```
« Une réponse sans fichier peut être un refus (`nsfw`, `ip_detected`). » ; « Higgsfield rejette les marques (statut `ip_detected`) »
```

Les deux statuts sont documentés tels quels pour la commande ; sur le site ils s'affichent « NSFW » et « Protected content detected ». Facturation, que la base ne dit pas : pour la plupart des modèles, les crédits d'une génération refusée ou échouée reviennent automatiquement, en quelques minutes ; Grok fait exception. Rien d'écrit spécifiquement pour Seedance : à contrôler dans `higgsfield account transactions` après un refus. Le code de sortie de la commande sur un refus n'est pas documenté. Contourner un filtre viole les conditions : reformuler, sans insister.

Citation de la source :

```
For most models, credits for a flagged generation are returned automatically, and the tile shows **Credits refunded**. Every charge and refund is recorded in **Manage Account** → **Usage**.
```

Source : https://higgsfield.ai/creator-hub/help-center/troubleshooting/content-flagged-as-nsfw ; https://raw.githubusercontent.com/higgsfield-ai/skills/main/higgsfield-generate/references/prompt-engineering.md (« Models reject prompts with `nsfw` or `ip_detected` terminal status. »)

**Vérificateur.** Les deux citations existent mot pour mot (page d'aide, et prompt-engineering.md : « Models reject prompts with `nsfw` or `ip_detected` terminal status. »). Page « stuck or failed » rechargée : « For most models, yes: the credits come back automatically, usually within a few minutes… Grok is an exception: credits are deducted the moment a generation starts. » et « Attempts to bypass safety filters violate the Terms of Use. » Rien de propre à Seedance : exact. La base traite déjà le cas côté outil (message de rendu.py:105-106).

Preuve du vérificateur :

```
docs/kit_higgsfield.md:213-214 « Une réponse sans fichier peut être un refus (`nsfw`, `ip_detected`). » ; outils/rendu.py:105 « Réponse sans « result_url » : le travail a pu échouer ou être refusé (statuts « nsfw », « ip_detected »). » Centre d'aide : « For most models, credits for a flagged generation are returned automatically, and the tile shows Credits refunded. Every charge and refund is recorded in Manage Account → Usage. »
```

### F-11 — Elements et Soul ID

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : contredit
- Où dans la base : docs/kit_higgsfield.md:134-136 ; docs/rapport_refonte.md:25
- Ce que dit la base :

```
« Sur le site (higgsfield.ai), l'équivalent d'une planche s'appelle un Element … La commande du terminal n'a pas d'Elements : elle prend des images. … Soul ID vise des personnes réelles : ne pas l'utiliser. »
```

Elements : confirmé pour la commande (aucun groupe « element » dans l'aide 1.2.5, seulement `soul-id`, `upload`, `project`…). À ajouter : les Elements s'utilisent aussi par le MCP, en les nommant (« Soul characters and reference Elements: characters, products, locations, and voices »), donc pas « seulement sur le site ». Soul ID : la raison donnée par la base est trop forte. Le centre d'aide parle bien de photos d'une personne (« 20 or more photos of one person »), mais un billet officiel sur les séries animées recommande Soul ID pour un personnage inventé ou stylisé. Rien d'officiel sur des animaux de dessin animé, et Soul ID sert les modèles d'image Soul, pas Seedance directement : la consigne « ne pas l'utiliser » peut rester, mais comme choix à éprouver, pas comme interdiction du service.

Citation de la source :

```
Step 1: Lock the character's identity in Soul ID. Train Soul ID on 20+ consistent reference portraits of the character. For an invented or stylized character, create the portrait set first, then train Soul ID on those references.
```

Source : https://higgsfield.ai/blog/keep-characters-consistent-ai-animated-series ; https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-connect-higgsfield-to-ai-agent ; https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-create-and-use-a-soul-id-character

**Vérificateur.** Citation retrouvée mot pour mot (billet officiel du 05/10/2026 sur les séries animées). Le centre d'aide dit bien « Train it once on 20 or more photos of one person (up to 80) » et présente Soul ID comme « the character-consistency layer of Higgsfield's native Soul models ». Page agents : « Soul characters and reference Elements: characters, products, locations, and voices ». L'aide 1.2.5 n'a aucun groupe « element ». « Contredit » est trop fort : le kit ne dit pas que les Elements n'existent que sur le site, et sa consigne (« ne pas l'utiliser ») peut rester ; seule la raison donnée (« vise des personnes réelles ») est trop absolue. Aucune source officielle sur des animaux de dessin animé : exact.

Preuve du vérificateur :

```
docs/kit_higgsfield.md:135-136 « La commande du terminal n'a pas d'Elements : elle prend des images. … Soul ID vise des personnes réelles : ne pas l'utiliser. » Blog : « Step 1: Lock the character's identity in Soul ID. Train Soul ID on 20+ consistent reference portraits of the character. For an invented or stylized character, create the portrait set first, then train Soul ID on those references. »
```

### F-07 — Connecteur MCP

- Gravité : mineur · contre-vérification : **confirmé** · statut du fait : confirmé
- Où dans la base : docs/kit_higgsfield.md:17-21 et 216-217
- Ce que dit la base :

```
« Paramètres → Connecteurs → « Add custom connector », coller l'URL … https://mcp.higgsfield.ai/mcp »
```

Adresse confirmée par quatre pages officielles ; une requête sans connexion répond 401 {"error":"Unauthorized"} : le serveur existe. Il permet images, vidéos, 3D, son, agrandissement, Soul, Elements, solde, liste des générations, projets ; quelques outils restent réservés au site. Abonnement payant actif requis, mêmes crédits et mêmes tarifs que le site, aucune clé d'API. Un fichier local passe par une fenêtre de téléversement ouverte par l'agent. Depuis Claude Code, c'est la commande qui est prévue, pas le connecteur, et les générations y débitent toujours des crédits. Changement daté : l'ancien mode d'enregistrement des clients (DCR) est coupé le 1er janvier 2027 ; rien à régler pour un utilisateur de Claude, sinon une reconnexion possible (« Users should keep the client up to date and sign in again if it asks »). Aucun plafond de dépense intégré : « Agents have no built-in credit cap ».

Citation de la source :

```
**MCP connector URL:** https://mcp.higgsfield.ai/mcp
```

Source : https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp ; https://higgsfield.ai/blog/higgsfield-mcp-moves-to-cimd

**Vérificateur.** Citation retrouvée mot pour mot. Ma requête sans connexion vers l'adresse répond 401. Même page : « To generate from a coding agent such as Claude Code, Cursor, or Codex, use the Higgsfield CLI » et « In Claude Code, that's expected: generations there deduct credits ». Billet CIMD : « DCR is switched off on January 1, 2027 », « Users should keep the client up to date and sign in again if it asks. » Page agents : « Agents have no built-in credit cap. Give the agent a rule in the conversation… » Non vérifié par moi : la fenêtre de téléversement ouverte par l'agent pour un fichier local.

Preuve du vérificateur :

```
docs/kit_higgsfield.md:17-21 « **Dans Claude** : Paramètres → Connecteurs → « Add custom connector », coller l'URL, puis autoriser le compte. … https://mcp.higgsfield.ai/mcp ». Centre d'aide : « MCP connector URL: https://mcp.higgsfield.ai/mcp ».
```

### Ce que le vérificateur ajoute

Trois points dans le périmètre du relecteur, non relevés.

1. La voix d'un comédien envoyée comme « Input » (décision Kamil, important). docs/kit_higgsfield.md:224-225 : « `rendu.py lancer --audio voix.wav` joint la voix enregistrée, que Higgsfield destine à la synchro des lèvres. Si elle tient sur des becs, les voix s'enregistrent **avant** les images. » Le même kit, l. 256-257, exige au contrat l'« interdiction d'entraîner ou de cloner une voix par IA sans accord séparé et rémunéré ». Or les conditions §4.4 (relues) autorisent l'entraînement sur les « Inputs », sauf contrat Enterprise. La base se contredit : cette méthode ne peut pas être proposée sans l'accord écrit du comédien ou un contrat sans entraînement. Le relecteur cite `--audio` dans F-06a, sans faire ce lien.

2. Les paramètres corrigés en silence ne sont pas lus (décision Kamil, touche rendu.py). La documentation officielle (references/model-catalog.md, l. 237-238) dit : « Adjustments — a non-fatal coercion… the CLI picks the closest match and continues. The adjustments map is included in the response. » outils/rendu.py ne lit jamais ce champ (aucun « adjust » dans outils/) et inscrit au registre la valeur demandée : l. 339-341, `r.update(… modele=a.modele, … resolution=a.resolution, …)`. Si une résolution, une durée ou un format est ramené à une autre valeur, le registre dira autre chose que ce qui a été payé. L'exemple documenté porte sur `aspect_ratio` ; je n'ai pas pu vérifier quels paramètres sont concernés pour Seedance (il faut un compte).

3. `prompt_optimisé.txt:75` ordonne « Lance « python outils/rendu.py voir --cout » » en phase 0, intitulée « aucune dépense » (l. 71). Avec F-06a, c'est la ligne à corriger en premier : elle fait envoyer images et prompt au service dès que le plan visé a une image jointe. À moindre degré : le binaire 1.2.5 contient `HIGGSFIELD_TELEMETRY`, `HIGGSFIELD_DISABLE_TELEMETRY` et `HIGGSFIELD_SENTRY_DSN` (vu par `strings`), sans un mot dans le README ; je n'ai pas pu voir ce qui est transmis.

Pour mémoire : fichiers de vérification sous /tmp/claude-0/s/549322996591/scratchpad/agents/verif-faits/ (pages rechargées dans pages/, copie du dépôt dans copie/). Rien n'a été modifié dans /home/user/Dodoli---Public ; aucun appel avec `--accord`, aucune connexion à un compte. La mémoire utilisateur était vide et n'a rien apporté.
