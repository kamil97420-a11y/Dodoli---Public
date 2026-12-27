# Dodoli — Le Petit Dodo de l'Île Bourbon

Base de production de la série : 72 épisodes de 20 minutes pour les 4–9 ans.
Images et vidéos avec Higgsfield, voix et musique humaines, montage et contrôles en local.

**État** : pilote découpé (102 blocs, 20:00), 72 fiches d'épisodes, canon en données. Aucun plan n'est encore généré.
Rien n'a été essayé avec un compte Higgsfield, ni sous Windows (audit : `docs/phase0_audit.md`).

**Dépôt à garder privé** : il contient les scripts, le canon et les images des personnages.

## Démarrer avec une IA (Claude Code ou équivalent)

1. Déposer ces fichiers à la racine du dépôt.
2. Coller tout le contenu de `prompt_optimisé.txt`.
3. Répondre aux questions de la phase 0. Rien ne se génère sans le mot « Jasmine ».

## Démarrer à la main (Windows)

```bat
winget install Python.Python.3.12
winget install Gyan.FFmpeg
py outils\verif.py
py -m unittest discover -s tests
```

La commande `higgsfield` et sa connexion : `docs/kit_higgsfield.md` §1.

## Arborescence

| Dossier | Contenu |
|---|---|
| `canon/` | Série, style, lexique, 28 personnages, accessoires, décors, lumières, monde (86 entrées), 72 fiches, `CANON.md` lisible |
| `production/ep01/` | Découpage, plans et prompts, registre, droits, sous-titres, feuilles de voix, sons, publication ; créés au besoin : `images_cles.csv` (journal des images clés payées), `envois/` (réponses brutes de la commande, estimations), `lots.csv` |
| `production/elements/` | Prompts de planches, images officielles des 8 principaux, planches adoptées, essais de planches et leur journal |
| `episodes/` | Un dossier par épisode (EP01 à EP72) |
| `outils/` | `construire.py`, `verif.py`, `rendu.py`, `montage.py`, et leurs modules `composition.py`, `ecriture.py` (Python 3.9+, ffmpeg) |
| `tests/` | Contrôles de cohérence de la base et des outils |
| `docs/` | Kit Higgsfield, scénarios, héritage, rapport, analyse du prompt, audit de phase 0 |
| `archive_origine/` | Matière de l'ancien dépôt, en lecture seule |
| `media/` | Créé au besoin, ignoré par git : clips, images clés, images de contrôle, voix, musique, bruitages, montages |

## La boucle de rendu

```bat
py outils\rendu.py voir --bloc EP01_002
py outils\rendu.py voir --bloc EP01_002 --cout --accord "Jasmine, estimation EP01_002"
py outils\rendu.py lancer --bloc EP01_002 --accord "Jasmine, EP01_002"
py outils\rendu.py noter --bloc EP01_002 --verdict CONFORME --par Kamil --credits 56
```

1. `voir` est gratuit et n'envoie rien : le plan, ses images jointes, son prompt. Avec `--cout`, Higgsfield annonce
   le coût sans rien générer ni débiter, mais la commande **téléverse les fichiers joints** du plan (images de
   référence, voix, image de départ) : l'outil le dit et demande `--accord`. Sans fichier joint, l'estimation est libre.
2. `lancer` est payant : un seul plan, celui de `--bloc` (sans `--bloc`, le premier bloc à faire : toujours le
   nommer). Il refuse sans `--accord`, si l'accord nomme un autre bloc que celui qui partirait, tant qu'un envoi est
   sans résultat ou qu'un plan attend un regard, et après trois prises. La ligne s'écrit au
   registre **avant** l'envoi. Le clip est mesuré à l'arrivée, et trois images (début, milieu, fin) sont posées dans
   `media\ep01\controle\`.
3. Regarder en plein écran, puis `noter`. Un rejet demande `--cause`. `CONFORME` se tape par Kamil, dans son propre
   terminal. L'outil refuse une signature qui ne vient pas d'un terminal : ce verrou arrête une erreur, il ne résiste
   pas à un agent décidé. Pour un agent, ne jamais signer reste une règle absolue (`CLAUDE.md`, règle 3).
4. Nouvelle prise d'un bloc : nouvelle ligne, l'ancienne reste. Détail : `docs/kit_higgsfield.md` §6.

Si la commande échoue, dépasse son délai (30 minutes, `--attente`) ou répond sans fichier, **ne pas relancer** : la
ligne est déjà au registre, la porte est fermée, la prise est comptée.

```bat
py outils\rendu.py reprendre --bloc EP01_002
py outils\rendu.py noter --bloc EP01_002 --verdict NON_CONFORME --cause "refusé par Higgsfield"
```

`reprendre` retrouve le résultat sans repayer. La seconde ligne abandonne un envoi perdu, en nommant la cause ; la
facturation se lit ensuite dans `higgsfield account transactions` et se note (`noter --bloc EP01_002 --credits N`).

Les images payées (`rendu.py planche --element X`, `rendu.py cle --bloc ID`) suivent le même chemin : `--cout`,
`--accord`, porte, trois essais par sujet, ligne écrite avant l'envoi, `reprendre --image F`,
`noter --image F --credits N`.

Pour laisser une scène avancer sans regarder chaque plan, Kamil signe un lot, regarde la scène montée, puis la signe :

```bat
py outils\rendu.py lot --scene "3." --par Kamil --motif "scène 3"
py outils\montage.py --episode 1 --scene "3." --a-verifier
py outils\rendu.py noter --scene "3." --verdict CONFORME --par Kamil
```

La signature d'une scène porte sur les fichiers du montage regardé : elle est refusée si la scène n'a pas été montée
avec `--a-verifier`, ou si un plan a changé depuis.

## Montage

```bat
py outils\montage.py --episode 1 --verticaux
py outils\verif.py --publication
```

Le montage publiable ne prend que les plans vérifiés à la main, et refuse s'il manque un plan ou un son.
`--maquette` tolère les sons manquants et marque le fichier non publiable. `--cible tv` vise -23 LUFS (EBU R128),
`--cible web` -14 LUFS ; les exigences d'un diffuseur se lisent dans son cahier des charges.
`verif.py --publication` refuse tant qu'un bloc n'est pas vérifié à la main, qu'un droit manque, qu'un rendu ou une
image payée n'a pas ses crédits notés, qu'un envoi est sans résultat, ou que le montage final est absent, illisible
ou hors durée.
