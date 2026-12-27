# Piloter Dodoli avant d'industrialiser la série

## Mises à jour du 27/12/2026

Ce rapport est daté : son texte, ci-dessous, n'est pas réécrit. Ce qui a changé ou se précise depuis, relu sur les
pages officielles le 26/12/2026 (sources : `docs/phase0_audit.md` §4) :

- **Offre « illimitée »** : elle marche maintenant par le connecteur MCP dans Claude (conversation, Cowork), comme
  sur le site, mais pas en ligne de commande ni dans Claude Code. Sur les forfaits individuels, elle ne couvre que
  des modèles d'image, aucun Seedance, et l'automatisation reste interdite. La phrase « exclut MCP, CLI et
  automatisation » est donc dépassée pour le MCP.
- **Packs de crédits** : valables 90 jours, achetables avec un abonnement actif, prix non public. Une voie de plus
  entre le forfait et « Enterprise ou l'API », à chiffrer.
- **Ultra 9 000** : 225 $ le premier mois, puis 375 $.
- **Prix d'API cités** : les bornes basses (295 $ et 666 $ par épisode) sont des prix de solde, valables jusqu'au
  01/01/2027 ; hors solde, 425 $ et 954 $. Le prix de Seedance 2.5 est celui du 480p, celui de 2.6 du 720p.
- **Kling 4.5 Preview** : ses prix sont en promotion jusqu'au 03/01/2027.
- « Trois scripts » : `outils/` compte aujourd'hui quatre commandes et deux modules.

**Higgsfield peut fournir les plans de Dodoli, sous réserve d'un test sur ses animaux, mais ne garantit ni un épisode de 20 minutes par semaine, ni une diffusion sur Netflix.** La voie réaliste est hybride : scénario, dessin des personnages, voix et musique signés par des humains, images et vidéos générées par IA, le tout éprouvé par un pilote avant tout abonnement annuel. La vidéo d'un épisode de 1 200 s (102 blocs, trois prises) coûte **environ 140 à 830 $ en 720p/1080p au tarif annuel, 450 à 2 700 $ au tarif mensuel**, hors voix, musique et cachets. À un épisode par semaine, elle consomme 5 à 31 fois les crédits du plus gros forfait individuel. Commencez par YouTube, passez par un producteur pour la télévision et gardez Netflix pour la fin. Calendrier proposé : test en janvier 2027, pilote en février-mars, stock dès avril, lancement en septembre 2027. Deux points à traiter tôt : le régime d'aide publié par la Région couvre 2024-2026 et son renouvellement est à vérifier, et le canon contient des erreurs à corriger.

## La nouvelle base « Dodoli - Public » est prête à déposer

Elle repart sans l'ancien code : le canon devient des données (série, 28 personnages, décors, 86 entrées de monde, 72 fiches), le pilote un découpage de 102 blocs pour 20:00 et environ 490 mots, et trois scripts assurent la régénération des fichiers, le contrôle et le montage. La matière de l'ancien dépôt est archivée en lecture seule. Ce nouveau départ **annule le parc local Ovis et MiniMax ainsi que le fonctionnement hors ligne et sans coût** ; le détail est dans `heritage.md`. Aucun plan n'est généré.

À la dernière vérification, le dépôt `Dodoli---Public` était **public** et ne contenait qu'un README. Je n'ai pas pu changer ce réglage depuis mes outils : passez-le en privé avant d'y pousser le kit (Settings, Danger Zone, Change visibility).

## Le canon est riche, l'épisode de 20 minutes restait à écrire

L'analyse de l'ancien dépôt (commit `841d0b8` du 21 septembre 2026) montre une base solide : bible, 8 personnages principaux, 72 bibles et 72 storyboards. Ces derniers totalisent **12 553 plans et 1 046 minutes**, avec une médiane de 13 minutes. **Seuls 10 épisodes sur 72 atteignent environ 20 minutes.** L'épisode 1 en dure 24, avec 288 plans mais 143 mots de dialogue. La refonte commence donc par l'écriture : nouveau pilote et 72 fiches de 20 minutes, proposés à la signature d'un auteur, les textes d'origine restant intacts. Seul le pilote est découpé plan par plan.

Les références visuelles demandent un tri. `web/public/characters/` suit le canon, tandis que `frontend-site/assets/characters/` garde d'anciennes versions. Les fiches officielles (`exports/dodoli/references/`) ne sont pas dans git et le dépôt n'offre qu'une vue par personnage. Il faut des planches face, profil, dos et expressions, validées à l'œil avant d'entrer dans Higgsfield, comme l'exige déjà votre règle sur le cache de références. Côté récit, Zaza est introduite à l'épisode 11 puis de nouveau au 13. L'épisode 17, où Dodoli partait seul de nuit, est réécrit dans les nouvelles fiches, comme les situations à risque des épisodes 11, 38, 44 et 69 : à relire avant validation.

### Le canon doit dire vrai aux enfants

**Aucun dodo n'a vécu à La Réunion** : le « solitaire » local était [un ibis](https://en.wikipedia.org/wiki/R%C3%A9union_ibis). Présentez Dodoli comme un dodo imaginaire, venu par exemple d'un œuf de Maurice, et dites-le à l'écran. Dans `faune.json`, le tangue est identifié comme *Echinops telfairi* alors qu'il s'agit de *Tenrec ecaudatus* ([Techno-Science](https://www.techno-science.net/fr/definitions/tangue-animal)). C'est aussi [une espèce introduite](https://www.reunion.developpement-durable.gouv.fr/IMG/pdf/note_ap2026_vf.pdf). La « chauve-souris de Bourbon » n'est pas le seul mammifère indigène, puisque [l'île compte trois chauves-souris indigènes](https://www.reunion.developpement-durable.gouv.fr/IMG/pdf/guide_chiropteres_reunion.pdf). L'endormi vient [de Madagascar](https://fr.vikidia.org/wiki/Endormi_%28cam%C3%A9l%C3%A9on%29). Les pontes de tortues sont [devenues très rares](https://www.reunion.developpement-durable.gouv.fr/IMG/pdf/PNA_Tortues_marinesSOOI_Brochure_FR_bd.pdf) : l'épisode 26 doit montrer la distance, l'absence de lumière et le fait de ne rien toucher. Faites relire les 72 synopsis par un naturaliste (Muséum, SEOR, Kélonia) et par un spécialiste du créole.

Retirez aussi « Pixar/DreamWorks », présent dans le style injecté aux prompts vidéo (21 lignes de `series_bible.json`). Décrivez le rendu sans nom de studio. La base reprend votre formule de style mesurée le 21/08/2026 (F7), moins les deux noms ; elle écarte « formes rondes » et les mots du public, qui avaient donné une confiserie ou des enfants humains dans l'image (`docs/heritage.md`). Netflix refuse les sorties qui [recréent des éléments protégés](https://kidscreen.com/2025/08/28/netflix-releases-guidelines-for-using-generative-ai-in-content-production).

## Higgsfield fournit les plans, pas la cadence hebdomadaire

Le modèle phare, [Seedance 2.6](https://higgsfield.ai/blog/seedance-2-6-on-higgsfield), arrivé le 18 décembre, produit des clips de 4 à 30 s jusqu'en 4K à 24 images/s, avec image de début et de fin, 50 références et son natif. La constance des personnages passe par les [Elements](https://higgsfield.ai/blog/consistent-characters-locations), réutilisables avec `@nom`. Soul ID [vise les personnes](https://higgsfield.ai/creator-hub/help-center/ai-models/how-do-i-create-and-use-a-soul-id-character), pas Dodoli. Aucune source officielle ne prouve la tenue d'animaux de dessin animé : c'est le premier test.

Le pilotage est possible par [connecteur MCP ou CLI avec Claude Code](https://higgsfield.ai/enterprise-help-center/platform/integrations), ou par une [API prépayée distincte](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api). Je n'ai trouvé aucune chaîne « épisode complet » clé en main : le traitement par lots se programme. L'offre « illimitée » [exclut MCP, CLI et automatisation](https://higgsfield.ai/pricing.md).

### Coût vidéo d'un épisode de 20 minutes

Le calcul est le suivant : **102 blocs de 8 à 15 s = 1 200 s montées, × 3 prises = 3 600 s générées**. Un crédit vaut environ 0,0128 $ en Ultra 9000 annuel (115 $/mois) et 0,0417 $ en mensuel (375 $), [hors taxes](https://higgsfield.ai/pricing.md).

| Modèle (crédits/s) | Crédits | Annuel / mensuel |
|---|---|---|
| 2.6 Flash 720p (≈3) | 10 800 | 138 $ / 450 $ |
| 2.5 720p (7) | 25 200 | 322 $ / 1 050 $ |
| 2.6 720p (8) | 28 800 | 368 $ / 1 200 $ |
| Kling 4.5 1080p (7,75) | 27 900 | 357 $ / 1 163 $ |
| 2.5 1080p (16) | 57 600 | 736 $ / 2 400 $ |
| 2.6 1080p (18) | 64 800 | 828 $ / 2 700 $ |
| 2.6 4K (32) | 115 200 | 1 472 $ / 4 800 $ |

Les tarifs par seconde viennent de Higgsfield pour [Seedance 2.6](https://higgsfield.ai/blog/seedance-2-6-on-higgsfield) (Flash estimé d'après les remises) et [2.5](https://higgsfield.ai/blog/seedance-2-5-on-higgsfield-2026), et d'un [tiers pour Kling](https://aliteq.com/which-higgsfield-model-to-use), sans la promotion qui s'arrête le 3 janvier. Selon ce même type de source, le tarif annuel affiché [serait promotionnel](https://aliteq.com/higgsfield-seedance). Deux prises retirent un tiers, quatre en ajoutent un. Agrandir en 4K les seules 1 200 s retenues ajoute [environ 960 crédits](https://aliteq.com/which-higgsfield-model-to-use) (12 à 40 $). Au tarif annuel et à trois prises, les 72 épisodes iraient d'environ 10 000 $ à 60 000 $ en 720p/1080p. Images, voix, musique et essais sont exclus.

**La grande inconnue est le nombre de prises.** Sur vos 36 verdicts d'août, avec vos modèles locaux, 32 étaient non conformes et aucun conforme. Ce taux ne se transpose pas à Higgsfield, mais il interdit de budgéter avant mesure.

À 4,33 épisodes par mois, il faut **46 800 à 281 000 crédits**, contre 9 000 pour le plus gros forfait individuel, et les crédits [ne se reportent pas](https://higgsfield.ai/pricing.md). Restent Enterprise ou l'API. Aux [tarifs d'appel de l'API](https://open.higgsfield.ai/quick-start), le plancher est de 295 à 425 $ par épisode en 2.5 et de 666 à 954 $ en 2.6, résolution non précisée.

### Conditions et règles internes à trancher avant de payer

Vous gardez vos créations et pouvez les vendre, mais Higgsfield peut [entraîner ses modèles sur vos entrées et sorties](https://higgsfield.ai/terms-of-use-agreement), sauf contrat Enterprise. Le remboursement se limite à 7 jours sans crédit consommé, et un compte peut être suspendu. Sur [Trustpilot](https://www.trustpilot.com/review/higgsfield.ai), la note de 4/5 cache 19 % d'avis à une étoile, notamment pour crédits brûlés et remboursements refusés.

Ce virage contredit aussi vos règles. `CLAUDE.md` impose un rendu à la fois, un accord avant toute génération et aucun nouveau modèle sans demande argumentée ; le projet visait en plus le zéro coût, hors ligne et sans compte. Or 306 rendus par semaine font environ 44 par jour. À deux minutes de regard et de saisie par prise (hypothèse), le contrôle prend 10 heures hebdomadaires. Écrivez la dérogation avant le premier rendu.

## Une chaîne hybride : l'IA pour l'image, l'humain pour le sens

| Étape | Qui, avec quoi |
|---|---|
| Scénario, bible | Auteur nommé |
| Personnages | Graphiste qui redessine et signe |
| Images clés | Nano Banana + Elements |
| Vidéo | Seedance ou Kling, son non conservé |
| Voix | Comédiens (FR, créole), TTS ailleurs |
| Musique, bruitages | Compositeur + effets licenciés |
| Montage, mixage | ffmpeg, DaVinci Resolve |
| Contrôle | Regard humain plan par plan, registre |

**Reconstruisez tout le son au montage.** Un test de fin 2025, sur des versions antérieures, montrait des voix de modèles vidéo [changeant d'un clip à l'autre](https://labmarcel.substack.com/p/the-complete-guide-to-mascot-lipsync), et une musique incrustée empêche le doublage. La synchro labiale des mascottes reste fragile, surtout [sans bouche lisible](https://labmarcel.substack.com/p/the-complete-guide-to-mascot-lipsync) : testez les 8 personnages, puis gardez un seul master image pour toutes les langues. Higgsfield limite à [3 voix personnalisées](https://higgsfield.ai/blog/higgsfield-audio-ai-voice-tools), trop peu pour 8. ElevenLabs refuse les voix enfantines [dans sa bibliothèque](https://elevenlabs.io/docs/help-center/product/voices/voice-library/can-childrens-or-child-like-voices-be-added-to-the-voice-library/llms.txt) : lisez ses conditions ou faites jouer des adultes.

Pour la musique, commandez un thème, des motifs par personnage et une bibliothèque réutilisable. Eleven Music [exclut film, télévision et radio](https://elevenlabs.io/eleven-music-model-specific-terms) hors son offre Enterprise Music, Suno reste [visé par plusieurs procès](https://musicbusinessworldwide.com/suno-v6-ai-music-models-launch-in-partnership-with-wmg-bmg-and-believe), et une œuvre entièrement générée ne serait [pas déclarable à la SACEM](https://melodiza.com/blog-sacem-musique-ia-pdf-officiel) (source secondaire).

### Les langues arrivent par vagues

Livrez d'abord français, créole et anglais, puis espagnol et allemand, puis les autres sur demande d'un acheteur. Le doublage automatique ElevenLabs coûte [2,20 $ par minute source](https://elevenlabs.io/pricing/api), soit **44 $ par épisode et par langue**, environ 1 276 $ pour 29 langues. Avec environ 490 mots (150 mots/minute supposés) et des voix fixes, une synthèse en trois prises (une dizaine de minutes à [0,17-0,18 $](https://elevenlabs.io/pricing)) reviendrait à environ 2 $ par langue. La traduction et la relecture native, non chiffrées, pèseront davantage. YouTube propose aussi un [doublage automatique en 27 langues](https://blog.youtube/news-and-events/youtube-auto-dubbing-expressive-speech/) et accepte vos pistes.

**Le créole réunionnais doit rester humain.** La liste de doublage lue chez ElevenLabs [ne contient aucun créole](https://elevenlabs.io/docs/help-center/product/dubbing/which-languages-are-supported-in-dubbing). Choisissez une graphie, engagez un adaptateur, 4 à 8 comédiens locaux et un second relecteur natif. Les contrats doivent encadrer tout clonage de voix. L'acceptation de sous-titres `rcf` par les plateformes reste à vérifier.

## Chaque plateforme impose sa porte d'entrée

| Plateforme | Entrée | Exigence clé |
|---|---|---|
| YouTube / Kids | Directe | « Conçu pour les enfants » |
| TikTok / Reels | Directe | 9:16, mention IA |
| La 1ère / France TV | Via producteur (conseillé) | MXF HD, -23 LUFS |
| Prime / agrégateur | Sélection du service | Saison complète chez Filmhub |
| Netflix | Agent ou producteur | IMF, TTML, ≈ -27 LKFS |

**YouTube** vous rend responsable du classement [« conçu pour les enfants »](https://support.google.com/youtube/answer/9528076?hl=en), qui coupe [publicité personnalisée, commentaires, notifications et écrans de fin](https://support.google.com/youtube/answer/9632097?hl=en). Les contenus répétitifs ou produits à la chaîne [perdent la monétisation](https://support.google.com/youtube/answer/1311392?hl=en), à l'échelle de la chaîne. Dès le 1er février 2027, un nouveau candidat devra réunir [8 000 heures de visionnage en un an ou 20 millions de vues Shorts en 90 jours](https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/). Sur YouTube Kids, les contenus IA sont [réservés à un petit nombre de chaînes](https://fortune.com/2026/04/01/ai-slop-200-organizations-letter-youtube-google/) jugées de qualité. N'attendez donc ni revenus ni présence sur Kids la première année. Une animation clairement irréaliste échappe à la [déclaration de contenu modifié](https://support.google.com/youtube/answer/14328491?hl=en), mais évitez les décors photoréalistes présentés comme vrais.

**TikTok et Reels** servent à toucher les parents, avec des extraits courts. TikTok [encourage l'étiquetage IA](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content) et l'impose pour le réaliste ; Instagram [en dispense les cartoons évidents](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/). Étiquetez quand même.

**La télévision** passe en pratique par une société de production. Les formats cités par France Télévisions vont de [7 à 26 minutes](https://ecran-total.fr/et-quotidien/n-4975-annecy-2026-france-televisions-propose-de-lanimation-pour-tous-les-ages/), sans aucun 20 minutes : écrivez chaque épisode pour qu'un montage court reste possible. Le [cahier technique](https://static.francetelevisions.fr/inline-images/Annexe%20technique%20CDE%20fichiers%20HD%20VT%20PI%2024-01-2023_FR_1.pdf) (2023) demande du MXF 1920×1080 à -23 LUFS. Sa cadence image est ambiguë : Seedance 2.6 sortant en 24 images/s, réglez la conversion vers 25 dès le pilote.

**Netflix** [n'examine aucun envoi spontané](https://help.netflix.com/fr-ca/node/100386). Ses [principes IA](https://kidscreen.com/2025/08/28/netflix-releases-guidelines-for-using-generative-ai-in-content-production) d'août 2025 excluent l'entraînement sur les données de production, veulent que le généré reste temporaire et soumettent les personnages principaux à approbation écrite. Une exception existe (*L'Éternaute*), mais elle ne vaut pas droit d'entrée. Les [spécifications Netflix du tableau](https://dcp-solutions.co.uk/streaming-platform-delivery-specs-how-to-prepare-content-for-streamers-including-netflix-amazon-apple/) viennent d'un prestataire tiers. Chez Amazon, le fonds IA a retenu [des créateurs déjà établis](https://au.variety.com/2026/biz/global/amazon-mgm-studios-genai-creators-fund-greenlights-series-36993/). Filmhub accepte l'IA [au cas par cas](https://tribushare.com/pro/guides/how-to-distribute-ai-generated-film) et demande des [saisons complètes](https://help.filmhub.com/articles/2663759-review-our-content-policy).

Préparez un seul master d'archive : image UHD ou HD sans texte, pistes dialogues, musique et effets séparées, version sans dialogues (M&E), sous-titres SRT et TTML, synopsis par langue, visuels 16:9, 2:3 et 1:1, contrats, feuille musicale et journal IA.

## Sans auteurs humains, ni droits ni argent public

Aux États-Unis, [de simples prompts ne font pas un auteur](https://copyright.gov/newsnet/2025/1060.html). En France, un cabinet ne recensait en septembre [aucune décision au fond](https://www.schmitt-avocats.fr/ia-pas-auteurs-situation-septembre-2026/) sur une sortie d'IA ; il rapporte que le CSPLA, organe consultatif, écarte tout droit nouveau pour le pur synthétique. Vos fiches générées avec Ovis sont donc fragiles. **La réécriture livrée avec ce travail est elle aussi produite par IA** : un auteur humain doit réellement la retravailler, la signer et conserver ses versions.

Le CNC [refuse désormais ses aides](https://www.lofficieldesmetiers.fr/cinema-exclusion-des-aides-cnc-pour-les-oeuvres-100-ia-jo/) sans auteur humain du scénario et de la bible, sans auteur graphique pour l'animation et, pour l'aide à la musique, sans compositeur ; les voix synthétiques ne sont pas des dépenses éligibles. Son [aide sélective à l'animation](https://www.cnc.fr/professionnels/aides-et-financements/audiovisuel/production/animation-aide-selective-a-la-production_191244) exige en plus une société indépendante et l'engagement d'un diffuseur. Le [fonds pour les plateformes sociales](https://www.cnc.fr/professionnels/aides-et-financements/creation-numerique/fonds-daide-a-la-creation-pour-les-plateformes-sociales_2509048) offre 10 000 € en émergence aux créateurs de plus de 10 000 abonnés jamais aidés.

La [Région Réunion](https://regionreunion.com/IMG/pdf/regime_aide_2024-2026_-_la_re_union_vf.pdf) soutient les séries d'animation, avec une aide à l'écriture pour les auteurs et des aides à la production pour les sociétés locales expérimentées. Le régime d'aide d'État qui l'encadre couvre 2024-2026 et expire le 31 décembre ; je n'ai pas trouvé son successeur. Ce n'est pas une date limite de dépôt : demandez à la Région ce qui est prévu pour 2027.

L'[article 50 de l'AI Act](https://artificialintelligenceact.eu/article/50/) s'applique depuis le 2 août 2026. Pour une fiction évidente, l'obligation de mention reste légère, voire absente si rien ne peut passer pour authentique. Créditez tout de même : « Images réalisées avec une IA générative, sous direction artistique humaine ». Ne retirez aucun filigrane.

**Protégez le nom avant toute diffusion.** À l'INPI, une classe coûte [190 € et chaque classe en plus 40 €](https://www.weblex.fr/chiffres-cles/redevances-des-procedures-inpi-2026), soit 350 € pour cinq (vidéo, édition, vêtements, jouets, divertissement). La disponibilité de « Dodoli » n'est pas vérifiée. Les acheteurs peuvent aussi exiger une assurance erreurs et omissions, qui [ne répare pas des droits manquants](https://terms.law/AI-Media-Entertainment-Hub/ai-film-eo-insurance-rights-clearance/). Tenez par plan le prompt, le modèle, les prises, le choix et les retouches.

## Feuille de route : trois portes avant le lancement

| Échéance | Jalon |
|---|---|
| 28-31 déc. 2026 | Contacter la Région, trancher, rien à l'année |
| Janvier 2027 | Antériorité, INPI, canon, auteur, graphiste |
| **31 janv.** | **Porte 1 : test GO / NO-GO de 8 blocs (92 s)** |
| Février-mars | Pilote de 20 min, mesures réelles |
| **31 mars** | **Porte 2 : cadence, budget, contrat** |
| Avril-août | 1 épisode/semaine mis en stock |
| Juin | Dossier au producteur, puis La 1ère |
| **Sept. 2027** | **Porte 3 : lancement, ≥ 12 épisodes d'avance** |
| 2028 | Agrégateur, puis Netflix via intermédiaire |

Le test de 92 s en trois prises consomme 2 208 crédits en 2.6 720p (4 968 en 1080p) ; en 720p il tient dans [un mois d'Ultra 3000](https://higgsfield.ai/pricing.md) (129 $, 79 $ le premier mois). Il ne couvre que les 5 personnages du pilote ; les trois autres principaux se testent ensuite. Le pilote complet demande 10 800 à 28 800 crédits en 720p, soit jusqu'à un peu plus de trois mois d'Ultra 9000, ou l'API. À un épisode par semaine dès avril, les 24 épisodes de la saison 1 seraient prêts vers la mi-septembre, **si la porte 2 a prouvé cette cadence**.

| Risque bloquant | Ce qui le lève |
|---|---|
| Image IA finale chez Netflix | Accord écrit, contrat sans entraînement |
| Cadence hors forfaits | Enterprise ou API chiffrés |
| Personnages instables | Porte 1 avant tout achat |
| Ni droits ni aides | Auteurs, graphiste, compositeur |
| YouTube démonétise | Intrigues distinctes, peu de gabarits |
| Règles internes | Dérogation écrite |
| Dépôt public | Passage en privé avant le premier envoi |
| Nom déjà pris | Recherche d'antériorité |

### Ce que vous n'aviez pas évoqué

Sans commentaires ni notifications, l'audience se construit hors de la chaîne : parents, écoles, presse, site. La sécurité de l'enfant demande une grille par épisode (sorties seul, animaux sauvages, imitation dangereuse). L'accessibilité suppose sous-titres pour sourds et, pour la télévision, audiodescription en option. Sauvegardez chez vous masters, prompts et planches. Nommez enfin qui dirige, écrit, dessine, compose, monte et valide : leurs cachets ne sont pas chiffrés ici, et le budget total reste inconnu.

### Les décisions qui vous reviennent

| Décision | Ma recommandation |
|---|---|
| Mode de production | Hybride, auteurs humains |
| Un rendu à la fois | Lots signés après un plan-témoin validé |
| Abonnement | Mensuel jusqu'à la porte 2 |
| Qualité | 720p, puis 4K sur les prises gardées |
| Langues | FR, créole, EN ; ES et DE ensuite |
| Structure | Producteur réunionnais partenaire |
| Netflix | Objectif ultérieur, jamais une promesse |
| Format | 20 min, avec remontage court prévu |

## Conclusion

Le goulot d'étranglement de Dodoli n'est pas la génération, achetable à la seconde, mais le temps humain : écrire, dessiner, jouer, regarder et prouver. Les habitudes du projet (registre en ajout seul, validation à l'œil, historique git) deviennent un atout, car un journal plan par plan sert à la fois le droit d'auteur, les aides et l'assureur.

La dépense la plus évitable est un abonnement annuel pris avant d'avoir mesuré trois chiffres : prises par plan retenu, heures de relecture par épisode et coût par minute montée. S'ils ne tiennent pas fin mars, réduisez la durée ou la fréquence plutôt que l'exigence : un format court et régulier vaut mieux qu'une saison de 20 minutes interrompue à l'épisode 3. Rien n'a été testé sur un compte Higgsfield. Ce rapport n'est pas un avis juridique ; les prix, régimes d'aide et spécifications sont à reconfirmer avant signature.
