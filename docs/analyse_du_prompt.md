# Analyse des prompts

Deux prompts sont passés en revue : ta demande initiale, et la première version du prompt de lancement.
La version corrigée est dans `prompt_optimisé.txt`, à la racine.

## Ta demande initiale

| Axe | Ce qui bloque | Reformulation |
|---|---|---|
| Clarté | « Tous les éléments du dessin animé » : sources non nommées | « Le canon est dans le dépôt Dodoli---Studio, branche V5-Generation-Raccord ; les fiches officielles dans le dossier X » |
| Clarté | « En quelques clics », « réellement lancer » : pas de point d'arrivée | « Un pilote de 1200 s publié, puis un rythme mesuré » |
| Structure | Analyse, réécriture, production et publication en un bloc | Des phases, chacune avec un livrable et une validation |
| Contexte | Ni budget, ni valideur, ni échéance | « Plafond de N € par mois ; je valide chaque lot ; premier épisode en septembre » |
| Contexte | Higgsfield est payant et en ligne, contraire à « zéro coût, hors ligne » | « Pour la vidéo, j'abandonne le hors ligne » |
| Spécificité | « Plus pertinent, plus intelligent » n'est pas vérifiable | « Objectif visible en 3 min, le héros trouve la solution, un moment waouh par acte » |
| Spécificité | « Toutes les langues Netflix » : liste ouverte | « Vague 1 : FR, créole, EN » |
| Efficacité | Netflix présenté comme une plateforme où déposer | « Netflix : plus tard, par un producteur ou un agent » |

## La première version du prompt de lancement

| Axe | Défaut trouvé | Correction | Exemple |
|---|---|---|---|
| Clarté | « Produire un épisode publiable » sans dire qui déclare un plan bon | R3 | « Seul Kamil écrit CONFORME » |
| Clarté | Fichiers cités sans chemin, sources hors du dépôt | Lecture obligatoire, chemins réels | `production/ep01/decoupage.txt` |
| Structure | Règles d'image mêlées aux règles de conduite | Balise `<regles_de_prompt>` | « Formule au positif » |
| Contexte | Aucune mention du nouveau dépôt ni de ce qui est annulé | `<contexte>` | « Higgsfield remplace l'ancienne chaîne locale » |
| Contexte | Visibilité du dépôt non traitée | R8 et phase 0 | « Si le dépôt est public, ne pousse rien » |
| Contexte | La règle de formulation positive de ton projet n'était pas reprise, et les prompts du pilote contenaient « No text, no logo » | Règle ajoutée, 102 prompts refaits et testés | « Clean unmarked frame » |
| Spécificité | 97 blocs annoncés, personnages de test incomplets | 102 blocs, 8 blocs de test couvrant les 5 personnages | EP01_011 : exactement deux oiseaux |
| Spécificité | « 5 plans sur 6 » sans critère sur le héros | 7 sur 8 et Dodoli reconnaissable partout | |
| Efficacité | Prompt portant des détails que les fichiers portent déjà | Renvois vers `CLAUDE.md` et le kit | |

## La relecture du 26/12/2026 (soir)

| Axe | Défaut trouvé | Correction | Exemple |
|---|---|---|---|
| Clarté | « Appelle-les par leur Element (@Dodoli) » : vrai sur le site, faux en ligne de commande, où rien ne relie ce nom à une image | Le prompt dit que les images sont jointes par `rendu.py` | « image 1 is TiJacques » en tête du prompt envoyé |
| Contexte | Le kit donnait `--mode t2v`, qui n'accepte aucune image | Mode `omni_reference`, interdit de `t2v` écrit dans le prompt | `--image-references ti-jacques.jpg` |
| Contexte | Aucun fait de l'outil n'était revérifié au démarrage | Phase 0 : lire `higgsfield model get` et signaler les écarts | « mode de référence, coupure du son, nombre d'images » |
| Spécificité | Phase 1 demandait des « Elements » sans dire où vont les images adoptées | Dossier nommé, copie faite par Kamil | `production/elements/planches/Dodoli.png` |
| Efficacité | La boucle demandait 14 colonnes saisies à la main par plan | Trois commandes : voir, lancer, noter | `rendu.py lancer --bloc EP01_002 --accord "Jasmine, EP01_002"` |
| Clarté | « Seul Kamil écrit CONFORME » ne reposait que sur la discipline de l'agent | R3 interdit de signer ; l'outil refuse une signature qui ne vient pas d'un terminal. Ce verrou arrête une erreur, pas un agent décidé : R3 reste ce qui tient | « REFUSÉ : une signature (--par) se donne par la personne elle-même » |
| Spécificité | Rien ne disait qu'un personnage qui parle doit bouger la bouche, ni comment recaler une réplique | Règle de prompt et syntaxe de calage | `TI-JACQUES@4: Oh non.` |
| Contexte | « Corrections d'outils » laissait un agent retirer un verrou pour avancer | Exception écrite dans `<autonomie>` | « les verrous d'accord, de cadence et de signature ne se modifient qu'avec mon accord » |
| Spécificité | Le test GO / NO-GO ne tranchait ni les bouches ni le 1080p | Deux questions ajoutées au livrable de la phase 2 | « méthode retenue pour les bouches et pour le 1080p » |

## La relecture contre l'ancien dépôt (26/12/2026, nuit)

Cette fois le prompt de lancement et les prompts d'image ont été confrontés à ce que DodoliStudio avait mesuré
(`docs/heritage.md`) et aux guides de Higgsfield.

| Axe | Défaut trouvé | Correction | Exemple |
|---|---|---|---|
| Clarté | Le prompt donnait des règles sans dire d'où elles venaient ni qu'elles restaient à prouver | `<contexte>` le dit, et la phase 2 rend un verdict règle par règle | « tient, ne tient pas, ou non vu » |
| Clarté | « Appelle-les par leur Element », « liste les tailles » : l'agent composait le prompt lui-même | Il n'écrit plus que l'action ; l'outil compose | « Tu n'écris jamais un prompt à la main » |
| Structure | Les prompts d'image étaient une suite de phrases sans repères | Sections nommées du guide Seedance, dans un seul bloc | `GLOBAL STYLE: … CHARACTERS: … SHOT 1 …` |
| Contexte | Style avec « preschool », « toy-like », « storybook », « Reunion Island » | Ta formule mesurée (F7), sans les noms de studios | « Stylised 3D CGI animated film render, bright fully saturated colour… » |
| Contexte | Ta décision des 12–14/09 sur la validation manquait | R2, R3 et la phase 3 : lot signé, regard de l'agent, ta vérification sur la scène montée | `rendu.py lot --scene "3." --par Kamil` |
| Contexte | Rien sur le décor de tes images officielles | Phase 1 : planches sur fond neutre, différences signalées | « ce que tu y vois de différent de l'image officielle » |
| Spécificité | Chaque personnage redécrit en 250 caractères alors que son image est jointe | Étiquette courte, image nommée et rôle dit | « @Image 1 is Ti-Jacques, the small round baby chameleon… » |
| Spécificité | « exactly these » sans compte ; plan vide qui nommait la faune | Compte fermé ; aucun être nommé dans un plan sans personnage | « exactly 2, the complete cast of this shot » |
| Spécificité | Phase 2 : huit blocs, sans dire quoi comparer | Six comparaisons ordonnées, du moins cher au plus cher | « avec l'image officielle, puis avec la planche » |
| Efficacité | Prompt médian de 1 080 caractères, jusqu'à 1 930 | 830 et 1 190 dans l'aperçu ; images nommées, le prompt qui part est plus long (kit §1 et §3) | — |
| Efficacité | Kamil devait regarder chaque plan avant le suivant | Un lot signé laisse avancer une scène ; il la regarde montée | — |
| Clarté | R7 « ne réécris pas un texte d'auteur » contredisait « reformule une action après un échec » | R7 nomme les textes d'auteur ; `<autonomie>` nomme la ligne d'action et sa limite | « même histoire, mêmes personnages, même lieu » |
| Spécificité | Dans le pilote, 7 lignes de caméra portaient une deuxième lumière ou un second cadrage, et une action demandait un générique à l'image | Règle écrite et bloquée par `verif.py` ; lignes reprises | « close-up, slow pan from his face to the grass » |
| Spécificité | Des actions ne se comprenaient qu'avec le bloc d'avant, ou décrivaient un son que le modèle ne rend pas | « Une action se lit seule », « ce qu'on voit d'un son » ; 37 lignes du pilote reprises, répliques inchangées | « the egg glows in two soft pulses » |

Les règles d'argent, de validation et de sécurité sont répétées exprès dans le prompt et dans `CLAUDE.md` : le
prompt sert au premier message, `CLAUDE.md` à toutes les séances suivantes.

## La relecture du 27/12/2026 (audit de phase 0)

L'audit (`docs/phase0_audit.md`) a confronté le prompt et les documents aux outils et aux pages de Higgsfield.

| Axe | Défaut trouvé | Correction | Exemple |
|---|---|---|---|
| Clarté | L'exemple de commande payait EP01_001 sous un accord qui nommait EP01_002 | Le bloc est nommé partout ; l'outil refuse un accord qui en nomme un autre | `rendu.py lancer --bloc EP01_002 --accord "Jasmine, EP01_002"` |
| Contexte | La phase 0 présentait `voir --cout` comme gratuit, alors qu'il téléverse les images jointes | Phase 0 : estimation sur EP01_001, sans image ; ailleurs, accord demandé | « ESTIMATION AVEC TÉLÉVERSEMENT » |
| Contexte | Rien sur un envoi payé resté sans résultat | R2 et phase 3 : ne pas relancer, `rendu.py reprendre` | « L'ENVOI EST PARTI, AUCUN RÉSULTAT N'EST RANGÉ » |
| Spécificité | A4 demandait au registre ce que les images payées n'avaient pas | Les images ont leur journal ; A4 le dit | `production/ep01/images_cles.csv` |
| Clarté | Les documents disaient que le verrou de signature ne se contourne pas | Dit tel quel : il arrête une erreur ; la règle reste absolue pour l'agent | `CLAUDE.md`, règle 3 |

## Résumé des changements

- Point 1 : le prompt démarre un dépôt autonome, avec des chemins qui existent.
- Point 2 : la validation humaine, l'accord de dépense et le rendu unitaire sont explicites et testés par les outils.
- Point 3 : les leçons de ton ancien projet sont devenues des règles de prompt.
- Point 4 : les personnages partent en images jointes ; le prompt interdit le mode texte seul et fait vérifier l'outil en phase 0.
- Point 5 : un plan se génère, se range et se note en trois commandes ; rien ne part sans accord.
- Point 6 : l'outil refuse une signature qui ne vient pas d'un terminal (garde-fou contre l'erreur, pas une preuve),
  et la parole à l'image a une règle et un réglage.
- Point 7 : les prompts d'image suivent ce que ton ancien projet a mesuré (style, longueur, lieu, lumière, couleur de Ti-Jacques, compte des présents) et la forme que Higgsfield recommande.
- Point 8 : l'agent n'écrit plus de prompt ; il écrit l'action, l'outil compose et contrôle.
- Point 9 : ta décision de septembre sur la validation est reprise : machine, agent, puis toi sur la scène montée, par lot signé.
- Point 10 : le pilote applique ses propres règles (une lumière, un cadrage, une action qui se lit seule, un son rendu visible), et l'outil vérifie celles qui se vérifient.
- Point 11 : un envoi payant laisse sa trace avant de partir (plans et images), ne se relance pas, et une estimation qui téléverse des images demande l'accord.
