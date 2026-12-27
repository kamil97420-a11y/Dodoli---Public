# Dodoli — Canon complet

Fichier généré : modifier les JSON de `canon/`, puis `python outils/construire.py`.

## 1. La série
- **Titre** : Dodoli — Le Petit Dodo de l'Île Bourbon
- **Format** : 72 épisodes, 3 saisons de 24, 20 min, public 4-9 ans + écoute familiale
- **Mission** : Mission écologique déguisée en conte merveilleux : enchanter par l'aventure, éduquer subtilement sur la géographie réunionnaise et l'écologie insulaire, inspirer le respect du vivant, célébrer la culture créole.
- **Règles d'or** :
  1. MONTRER, NE PAS DIRE - les leçons écologiques surgissent de l'action, jamais de dialogues moralisateurs
  2. FAIRE RIRE - humour visuel et physique (slapstick gentil), jamais verbal/sarcastique
  3. LAISSER RESPIRER - alterner action intense et moments contemplatifs
  4. RESPECTER LES ENFANTS - pas de condescendance
  5. AUTHENTICITÉ RÉUNIONNAISE - décors, sons, personnages réels de l'île
- **Dialogues** : 10 mots maximum par réplique, montrer plutôt qu'expliquer, accent créole subtil et jamais caricatural.
- **Rythme** : accroche 30 s, acte 1 de 0 à 5 min, acte 2 de 5 à 15 min, acte 3 de 15 à 20 min, générique 60 s.

## 2. Saisons et palettes
- S1 — Les Origines (Hauts & Forêts) (ép. 1-24) : Éclosion de Dodoli, découverte des Hauts, faune terrestre endémique, formation du groupe. Palette {'dominant': '#1B4D3E', 'secondary': '#5C8A5C', 'accent': '#8B6F47'} — Verts profonds, mousses émeraude, brumes violettes, ocres volcaniques
- S2 — Gardiens de l'Océan (Littoral & Récif) (ép. 25-48) : Écosystèmes marins, pollution anthropique, protection du lagon, monde sous-marin. Palette {'dominant': '#1CA9C9', 'secondary': '#F4E9D8', 'accent': '#FF7A5C'} — Bleus turquoise, sables blancs et noirs, coraux colorés, couchers de soleil rouges
- S3 — Le Secret des Trois Cirques (La Quête Légendaire) (ép. 49-72) : Patrimoine culturel réunionnais, géographie des cirques, quête initiatique, harmonie cosmique. Palette {'dominant': '#2E6B3E', 'secondary': '#FFFFFF', 'accent': '#D4A017'} — Verts luxuriants, cascades blanches, falaises grises, lumière dorée

## 3. Style et charte de rendu
- Ligne de style des prompts : « Stylised 3D CGI animated film render, bright fully saturated colour, hard clean shading, crisp readable silhouettes. »
- Charte du 2026-09-03 : saturation cible 0.576, luminosité cible 0.755 ; la teinte reste celle de l'épisode.
- Formule d'origine (F7) : « Stylised 3D CGI render in the Pixar/DreamWorks tradition, bright fully saturated colour, hard clean shading, crisp readable silhouettes. »
- Campagne du 21/08/2026 (8 formules, même plan, même graine) : F7 garde le lieu et le style, zéro intrus ; les formules qui disent le public (« for very young children »), la rondeur ou « storybook » donnent une confiserie ou font entrer des enfants humains dans l'image.
- Higgsfield rejette les prompts qui citent une marque (statut « ip_detected », guide de prompts de sa ligne de commande) et un diffuseur relit le registre des prompts. Pour revenir à F7 : copier formule_F7 dans style_prompt et retirer les deux noms de noms_proscrits.

## 4. Identité sonore
- Instruments : kayamb, rouler, bobre, cordes occidentales
- Ambiances : vent dans les tamarins/bambous, ressac du lagon, cris authentiques (Tec-Tec, Papangue)
- Règle : Pas de bande sonore muette. Chaque silence doit être intentionnel.

## 5. Personnages

### Personnages principals
#### Dodoli — @Dodoli
- **Rôle** : héros principal, le jeune dodo
- **Traits** : naïf, optimiste, maladroit physiquement, empathique
- **Âge** : 5
- **Force** : pureté de cœur, apprentissage rapide
- **Faiblesse** : inexpérience, précipitation
- **Arc** : d'enfant-dodo naïf (Ép.1) à Gardien Éternel (Ép.72)
- **Histoire** : Éclot d'un œuf magique découvert par Ti-Jacques à la Roche Écrite (Ép.1), sous le regard silencieux de Mano le Papangue. Grandit d'aventure en aventure jusqu'à devenir le Gardien Éternel de l'île (Ép.72).
- **Voix** : Voix d'enfant claire, curieuse, débit vif, phrases courtes, accent créole léger. Ralentit et descend d'un ton quand il réfléchit.
- **Taille (proposition, Dodoli = 1)** : 1.0
- **Palette** : {'primary': '#FF6FA0', 'secondary': '#4FC3E8', 'accent': '#F2924A'}
- **Descripteur** : round fluffy baby chick-like dodo, big round head as large as the body, spiral swirl of pink, sky-blue, green, yellow and orange bands on chest and belly, small rounded wings tipped blue and pink, flame-shaped crest from golden yellow to bright pink, large dark brown eyes with lashes, pastel blue-green face feathers, soft short orange-peach beak, short orange-peach legs
- **Façon de bouger** : Moves with an eager, slightly clumsy tumbling waddle — short quick steps that often overshoot into a stumble or a light trip-recovery hop, small rounded wings half-spread and paddling for balance, both feet on the ground. When excited, breaks into an enthusiastic bouncing run, whole body bobbing up and down with each stride, head thrust eagerly forward. When thoughtful or unsure, freezes mid-step with head tilted and one foot raised, then rocks gently side to side. Every motion reads as endearing, energetic and still learning.
- **Poses clés** : standing_curious, running_excited, sitting_thoughtful, helping_friend
- **Épisodes** : 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72
#### Ti-Jacques — @TiJacques
- **Rôle** : caméléon, meilleur ami de Dodoli
- **Traits** : pragmatique, casanier, très prudent
- **Âge** : 6
- **Force** : analyse fine des dangers
- **Faiblesse** : paranoïa, manque d'audace
- **Arc** : apprend à lâcher prise et embrasser l'aventure
- **Signature** : change de couleur avec ses émotions (rouge=panique, bleu=sérénité)
- **Histoire** : C'est lui qui découvre l'œuf magique et veille dessus malgré sa peur — premier ami de Dodoli, avant même sa naissance. Casanier des Hauts, il n'avait jamais quitté ses trois arbres familiers avant de suivre Dodoli.
- **Voix** : Voix nerveuse et aiguë qui devient grave et lente quand il se calme. Hésitations courtes. Sa couleur parle avant lui.
- **Taille (proposition, Dodoli = 1)** : 0.7
- **Palette** : {'primary': '#7CB342', 'secondary': '#558B2F', 'accent': '#FFD54F'}
- **Descripteur** : small round baby chameleon, oversized independently swivelling amber eyes, smooth bright emerald skin, two small coral-red spots on the tip of the snout, red-flushed chest, ringed green and rust-orange curled tail, tiny hands with pale claws
- **Façon de bouger** : Moves in slow, deliberate, hyper-careful increments — a rocking, swaying gait where each foot is placed only after a long pause, body tensed and ready to freeze completely still at the first sign of danger. The two independently swiveling eyes keep scanning in different directions even while the body stays motionless. When startled, snaps into a rigid full-body freeze rather than fleeing, gripping the nearest branch tighter with all four clawed hands. Only breaks into a quick nervous scurry when direct danger closes in, tail curling tighter with every step.
- **Poses clés** : climbing_tree, color_changing_panic, color_changing_calm, hesitating
- **Épisodes** : 1, 2, 3, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27, 28, 30, 32, 33, 36, 38, 40, 41, 42, 44, 47, 48, 49, 50, 51, 52, 54, 55, 56, 58, 61, 62, 64, 65, 66, 69
#### Zaza — @Zaza
- **Rôle** : paille-en-queue, intrépide
- **Traits** : audacieuse, rapide, leader
- **Âge** : 9
- **Histoire** : Paille-en-queue des falaises, blessée et secourue par Dodoli et Ti-Jacques au-dessus de Mafate (Ép.13). Vole en solitaire depuis toujours ; le groupe est la première attache qu'elle s'autorise, sans jamais renoncer à son ciel.
- **Voix** : Voix directe, encourageante, débit net, sourire dans la voix, jamais moqueuse.
- **Taille (proposition, Dodoli = 1)** : 1.1
- **Palette** : {'primary': '#F3E2A9', 'secondary': '#6D4C41', 'accent': '#E8A33D'}
- **Descripteur** : bold baby tropicbird, round body, warm cream-yellow down on head, chest and belly, golden tuft on top, large brown eyes each set in a soft dark grey-brown eye patch, short pale grey beak, solid chocolate-brown layered wings, two long slender cream-white tail streamers, golden-yellow legs, chest puffed forward
- **Façon de bouger** : Moves with confident, sharp, purposeful energy — quick decisive strides on the ground, chest forward, wings snapping open in one clean motion rather than a slow unfurl. In flight, cuts fast, precise banking dives and sudden accelerations rather than lazy soaring, wingbeats crisp and powerful. Lands in one decisive drop rather than a gentle glide, immediately squaring up to face the group. Every gesture — a wing point, a sharp head turn — reads as a command, never hesitant.
- **Poses clés** : diving_flight, leading_the_way, perched_alert, encouraging
- **Épisodes** : 11, 13, 16, 18, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 41, 42, 43, 44, 46, 48, 49, 50, 51, 54, 55, 56, 58, 61, 62, 63, 64, 66, 69
#### Gros-Louis — @GrosLouis
- **Rôle** : tangue, comique loyal
- **Traits** : rond, paresseux, amateur de goyaviers, loyal jusqu'à la mort
- **Âge** : 10
- **Signature** : peut se rouler en boule protectrice
- **Histoire** : Rencontré coincé entre deux roches du Piton de la Fournaise, sa goyave serrée contre lui (Ép.2). Depuis, il suit le groupe au rythme de ses siestes — et se découvre un courage insoupçonné à chaque coup dur.
- **Voix** : Voix lente, douce, un peu endormie, qui devient ferme d'un coup au moment héroïque.
- **Taille (proposition, Dodoli = 1)** : 0.8
- **Palette** : {'primary': '#A1887F', 'secondary': '#6D4C41', 'accent': '#8BC34A'}
- **Descripteur** : very round baby tenrec, warm brown back covered in soft rounded quills, three short cone quills standing together on top of the head, pale cream face and belly, rounded ears pink inside, dark maroon nose, rosy cheek circles, half-closed happy eyes
- **Façon de bouger** : Moves at an unhurried, rolling waddle — short stubby legs carrying a round heavy body in a slow side-to-side sway, head low and half-lidded eyes drooping with sleepiness, prone to stopping mid-stride to yawn or nap standing up. When true danger appears, the lazy waddle vanishes instantly: he snaps into a tight defensive ball-curl in a single fast motion, no wind-up — the one movement in his entire repertoire that is ever fast.
- **Poses clés** : napping, curling_into_ball, eating_guava, sudden_heroism
- **Épisodes** : 2, 9, 15, 18, 19, 20, 22, 23, 24, 26, 28, 31, 33, 38, 48, 49, 50, 54, 55, 56, 61, 62, 66, 69
#### Kréo — @Kreo
- **Rôle** : gecko vert, acrobate
- **Traits** : hyperactif, frimeur, cœur d'or
- **Âge** : 7
- **Histoire** : Gecko vert des lataniers de la côte (Ép.21), star autoproclamée des lianes. Frime pour masquer sa peur de ne pas compter ; auprès du groupe, il apprend qu'on peut briller en aidant.
- **Voix** : Voix très rapide, fanfaronne, rit de ses propres exploits.
- **Taille (proposition, Dodoli = 1)** : 0.45
- **Palette** : {'primary': '#4CAF50', 'secondary': '#2E7D32', 'accent': '#FFEE58'}
- **Descripteur** : tiny hyperactive baby green gecko, bright glossy green skin with fine scales, pale cream belly, a small curled green tuft on top of the head, large bright green eyes, wide grin with two tiny teeth, round orange toe pads, banded green tail
- **Façon de bouger** : Moves in constant, springy, acrobatic bursts — quick darting scurries along branches and vines, sudden vertical leaps, and mid-air twists shown off with a showman's flourish (a little extra spin even when unnecessary). Sticky toe pads let him cling and pause upside-down or sideways mid-pose to strike a proud stance before continuing. Never walks when he can leap; never leaps plainly when he can leap with flair.
- **Poses clés** : acrobatic_leap, showing_off, sticky_climb, proud_grin
- **Épisodes** : 21
#### Choka & Agave — @ChokaAgave
- **Rôle** : martins, chœur comique
- **Traits** : bavards, farceurs, commentent depuis les branches
- **Âge** : 5
- **Histoire** : Deux martins inséparables depuis l'éclosion, incapables de se taire plus de dix secondes. Perchés au-dessus de chaque aventure, ils commentent, se chamaillent, et préviennent parfois du danger sans le vouloir.
- **Voix** : Deux voix proches mais distinctes (Choka aiguë, Agave un peu plus basse) qui se coupent la parole.
- **Taille (proposition, Dodoli = 1)** : 0.55
- **Palette** : {'primary': '#3E2723', 'secondary': '#5D4037', 'accent': '#FDD835'}
- **Descripteur** : two small round mynah birds of the same size always together, Choka with a blue-black head and Agave with a plum-brown head, large bright-yellow skin patches around the eyes, short yellow-orange beaks, cream-yellow bellies, dark brown wings, orange legs
- **Façon de bouger** : Always move as a mirrored pair — short hopping steps along a branch, leaning toward each other mid-hop as if mid-whisper, heads bobbing and turning to face one another rather than outward. Punctuate their chatter with quick wing-flicks and feather-ruffles, hopping to swap positions when bickering. Rarely still: constant small fidgeting motions (head tilts, feather preening) even at rest.
- **Poses clés** : chattering, commenting_from_branch, bickering, gossiping
#### Mano le Papangue — @Mano
- **Rôle** : rapace, mentor spirituel
- **Traits** : sage, majestueux, énigmatique
- **Âge** : 50
- **Histoire** : Rapace solitaire qui veille sur la Roche Écrite depuis des générations. Témoin silencieux de l'éclosion de Dodoli, il guide le jeune dodo par énigmes, sans jamais tout révéler — le moment venu suffit.
- **Voix** : Voix posée, grave, lente, énigmatique. Peu de mots, chacun pesé.
- **Taille (proposition, Dodoli = 1)** : 1.6
- **Palette** : {'primary': '#6FC6E8', 'secondary': '#FF7FAE', 'accent': '#F2924A'}
- **Descripteur** : gentle dignified round bird wearing a sky-blue visor cap with a white band and a small pale blue tuft on top, white face with round pink cheeks, large dark brown eyes, short hooked orange beak, pale sky-blue body with a white feathered bib, one pair of wings graded from sky-blue through lavender to rose-pink, coral-red flanks and thighs, sturdy orange legs
- **Façon de bouger** : Moves with unhurried, deliberate grace — slow measured steps when grounded, each movement economical and calm. In flight, wide wingbeats are slow, powerful and silent, favoring long still glides with wings held in a steady gradient-fan over any rapid flapping. Turns his head slowly and fully toward whoever he addresses rather than a quick glance, conveying full, patient attention. Descends in one long silent glide rather than a sudden swoop, landing softly and precisely.
- **Poses clés** : perched_watching, wings_spread, silent_guidance, protective_swoop
- **Épisodes** : 1, 3, 11, 22, 71
#### Mémé Marguerite — @Marguerite
- **Rôle** : tortue marine centenaire, mentor de l'océan
- **Traits** : lente d'élocution, sage, nostalgique
- **Âge** : 100
- **Histoire** : Cent ans d'océan derrière elle, revenue pondre sur la plage où elle est née (Ép.24). Accueille le groupe au seuil du lagon et devient la mémoire vivante de la mer pour toute la Saison 2.
- **Voix** : Voix très lente, chaude, nostalgique, silences entre les phrases.
- **Taille (proposition, Dodoli = 1)** : 2.5
- **Palette** : {'primary': '#00897B', 'secondary': '#4E342E', 'accent': '#B2DFDB'}
- **Descripteur** : very old gentle sea turtle with a round baby-like face, amber-brown shell in hexagonal plates with small white barnacle clusters, pale cream wrinkled face, large pale blue eyes, rosy cheeks, dappled flippers
- **Façon de bouger** : Moves with slow, deliberate, unhurried grace through water — long gentle flipper strokes with pauses of stillness between them, drifting more than swimming. On land, movement is heavier and rarer: a slow methodical crawl. Every gesture is unhurried, matching her slow, weighted speech — she never startles, never rushes, and a full turn of her head takes a visible, deliberate moment.
- **Poses clés** : floating_serene, slow_speech, nostalgic_gaze, gentle_guidance
- **Épisodes** : 24, 26, 47

### Personnages secondaires
#### Tec-Tec — @TecTec
- **Rôle** : tarier de La Réunion, petit oiseau messager des Hauts
- **Traits** : vif, bavard en trilles, toujours au courant de tout
- **Voix** : Trilles rapides ponctuées de mots très courts.
- **Taille (proposition, Dodoli = 1)** : 0.35
- **Palette** : {'primary': '#2B2B2B', 'secondary': '#E8703A', 'accent': '#FFFFFF'}
- **Descripteur** : tiny round bird, glossy black cap and throat, white crescent on each side of the neck, puffed rufous-orange chest, speckled brown back, short fine beak
- **Épisodes** : 4, 59
#### Tec-Tec royal — @TecTecRoyal
- **Rôle** : doyen légendaire des tec-tecs, apparition rare en altitude
- **Traits** : endurant, digne, inspirant
- **Voix** : Voix posée, souffle de montagne, phrases brèves.
- **Taille (proposition, Dodoli = 1)** : 0.45
- **Palette** : {'primary': '#2B2B2B', 'secondary': '#C9601E', 'accent': '#E8E8E8'}
- **Descripteur** : elder small bird, black cap frosted with silver feathers, burnt-orange chest, dark brown streaked wings, white neck crescent, calm amber eyes, very upright posture
- **Épisodes** : 59
#### Chèvre marronne — @ChevreMarronne
- **Rôle** : gardienne solitaire des sentiers du Dimitile
- **Traits** : farouche, fière, attachée à la mémoire des sentiers
- **Voix** : Voix rugueuse et chaleureuse, accent des Hauts.
- **Taille (proposition, Dodoli = 1)** : 2.0
- **Palette** : {'primary': '#8B5A2B', 'secondary': '#F4E4C1', 'accent': '#4A2E1A'}
- **Descripteur** : proud sturdy young feral goat, shaggy chestnut and cream coat, two small curved horns, chin tuft, long upright ears, sure-footed hooves, watchful amber eyes
- **Épisodes** : 7
#### Gardien de Hell-Bourg — @GardienHellBourg
- **Rôle** : vieil oiseau du village, teste la gentillesse des visiteurs
- **Traits** : malicieux, observateur, au fond très tendre
- **Voix** : Faussement bougon, puis tendre.
- **Taille (proposition, Dodoli = 1)** : 0.7
- **Palette** : {'primary': '#8E8E8E', 'secondary': '#F4914A', 'accent': '#D6273C'}
- **Descripteur** : round elderly bird, soft dove-grey plumage, shaggy crest, bright coral-orange beak and legs, sharp ruby-red eyes
- **Épisodes** : 53
#### Tangues — @Tangues
- **Rôle** : bande de tangues joueurs de la Plaine des Palmistes
- **Traits** : espiègles, grégaires, inventeurs de jeux
- **Voix** : Chœur de petits cris joyeux.
- **Taille (proposition, Dodoli = 1)** : 0.45
- **Palette** : {'primary': '#A1887F', 'secondary': '#6D4C41', 'accent': '#FFC107'}
- **Descripteur** : three small playful baby tenrecs, soft brown and cream quills, pointed snouts, bright round eyes, one with coral ear tips, one with a teal dab, one with a golden-yellow dab
- **Épisodes** : 10
#### Oiseau moqueur — @OiseauMoqueur
- **Rôle** : provocateur sportif des Hauts, défie les autres à la course
- **Traits** : taquin, compétiteur, beau joueur au fond
- **Voix** : Taquin, rythmé, jamais cruel.
- **Taille (proposition, Dodoli = 1)** : 0.6
- **Palette** : {'primary': '#B5451F', 'secondary': '#1A1A2E', 'accent': '#2E6FE8'}
- **Descripteur** : sleek small flycatcher, glossy blue-black crested cap, cobalt-blue eye rings and beak, chestnut-orange back and wings, perky tail tuft, cheeky grin
- **Épisodes** : 15
#### Pétrels — @Petrels
- **Rôle** : jeunes pétrels de Barau désorientés par les lumières
- **Traits** : fragiles, nocturnes, courageux
- **Voix** : Petits cris doux, inquiets puis rassurés.
- **Taille (proposition, Dodoli = 1)** : 0.5
- **Palette** : {'primary': '#9AA0A6', 'secondary': '#FFFFFF', 'accent': '#2B2B3A'}
- **Descripteur** : two fluffy silver-grey downy petrel chicks, dark charcoal caps, white faces and bellies, huge dark night eyes, tiny hooked tube beaks
- **Épisodes** : 20
#### Poisson-chirurgien — @Chirurgien
- **Rôle** : moniteur de natation improvisé du lagon
- **Traits** : patient, gentiment moqueur, pédagogue
- **Voix** : Bulles rieuses, encouragements brefs.
- **Taille (proposition, Dodoli = 1)** : 0.5
- **Palette** : {'primary': '#1CA9E0', 'secondary': '#F5D020', 'accent': '#FF7A1A'}
- **Descripteur** : disc-shaped baby surgeonfish, electric blue body, yellow back stripe and yellow tail, big round eyes, small algae-nibbling mouth
- **Épisodes** : 25
#### Bernard-l'hermite — @Bernard
- **Rôle** : récurrent du récif, éternel chercheur de coquille
- **Traits** : anxieux du logement, débrouillard, solidaire
- **Voix** : Pressé, comique, soupirs de soulagement.
- **Taille (proposition, Dodoli = 1)** : 0.35
- **Palette** : {'primary': '#FF7A59', 'secondary': '#F4E9D8', 'accent': '#2B6CB0'}
- **Descripteur** : small orange-red baby hermit crab in a too-big cream and coral striped spiral shell, two different-sized claws, bead eyes on wobbly stalks
- **Épisodes** : 28, 40, 45
#### Baleines — @Baleines
- **Rôle** : baleines à bosse de passage austral, mère et baleineau
- **Traits** : majestueuses, protectrices, voyageuses
- **Voix** : Chants longs et graves (sans paroles).
- **Taille (proposition, Dodoli = 1)** : 12.0
- **Palette** : {'primary': '#2B4C6B', 'secondary': '#EAF2F5', 'accent': '#7FB3D5'}
- **Descripteur** : humpback whale mother and calf, deep blue-grey huggable bodies, pale mottled bellies, long knobbly flippers, small bumps on head, tiny gentle eyes
- **Épisodes** : 29
#### Dauphins — @Dauphins
- **Rôle** : troupe acrobatique du large
- **Traits** : joueurs, soudés, généreux
- **Voix** : Sifflements joyeux.
- **Taille (proposition, Dodoli = 1)** : 2.5
- **Palette** : {'primary': '#7A8C99', 'secondary': '#F4F7F8', 'accent': '#1CA9C9'}
- **Descripteur** : pod of young spinner dolphins, glossy soft grey fading to cream belly, curved dorsal fins, long smiling snouts
- **Épisodes** : 31
#### Poissons-perroquets — @Perroquets
- **Rôle** : fabricants discrets du sable blanc du lagon
- **Traits** : besogneux, modestes, fiers de leur œuvre
- **Voix** : Croquements réguliers, explications simples.
- **Taille (proposition, Dodoli = 1)** : 0.7
- **Palette** : {'primary': '#1FAA8C', 'secondary': '#8E5FD1', 'accent': '#F4E9D8'}
- **Descripteur** : two plump parrotfish, overlapping scales in teal, emerald and violet, hard rounded beak mouths, trail of white sand
- **Épisodes** : 32
#### Tritons — @Tritons
- **Rôle** : grands coquillages marins (charonias), prédateurs naturels des étoiles épineuses
- **Traits** : lents, déterminés, gardiens de l'équilibre du récif
- **Voix** : Résonance de conque, mots pesés.
- **Taille (proposition, Dodoli = 1)** : 0.8
- **Palette** : {'primary': '#D9B382', 'secondary': '#7A4B2A', 'accent': '#1CA9C9'}
- **Descripteur** : giant triton sea snail, spiral shell in cream and chestnut swirls with a trumpet opening, small eye stalks, slow steady movement
- **Épisodes** : 34
#### Anguille — @Anguille
- **Rôle** : jeune anguille (z'amande) en migration vers l'océan
- **Traits** : timide, persévérante, reconnaissante
- **Voix** : Murmures d'eau, hésitante puis confiante.
- **Taille (proposition, Dodoli = 1)** : 0.9
- **Palette** : {'primary': '#D8C070', 'secondary': '#F4EBD0', 'accent': '#5B9BD5'}
- **Descripteur** : slim young freshwater eel, silvery yellow fading to cream belly, ribbon fin, tiny pectoral fins, round silvery-blue eyes
- **Épisodes** : 35
#### Requin — @Requin
- **Rôle** : jeune requin coincé dans une passe, incompris
- **Traits** : impressionnant malgré lui, doux, solitaire
- **Voix** : Grave, lente, timide.
- **Taille (proposition, Dodoli = 1)** : 2.0
- **Palette** : {'primary': '#8A9BA8', 'secondary': '#F4F7F8', 'accent': '#1A1A1A'}
- **Descripteur** : gentle baby blacktip reef shark, soft grey with white belly, rounded snout, big soulful eyes, black fin tips
- **Épisodes** : 37
#### Goéland — @Goeland
- **Rôle** : migrateur de passage, conteur des horizons lointains
- **Traits** : voyageur, conteur, philosophe
- **Voix** : Récit ample, images des pays lointains.
- **Taille (proposition, Dodoli = 1)** : 1.2
- **Palette** : {'primary': '#B8BEC4', 'secondary': '#FFFFFF', 'accent': '#F5C518'}
- **Descripteur** : round well-travelled young gull, dove-grey back, snow-white head and chest, yellow beak with a red spot, pale pink legs, tiny shell tucked in a wing
- **Épisodes** : 43
#### Chouchou — @Chouchou
- **Rôle** : esprit farceur des treilles de Salazie
- **Traits** : burlesque, généreux, imprévisible
- **Voix** : Jeux de mots créoles, rires en cascade.
- **Taille (proposition, Dodoli = 1)** : 0.8
- **Palette** : {'primary': '#8FBF5A', 'secondary': '#4F7942', 'accent': '#FFD54F'}
- **Descripteur** : little vine spirit with a plump pale-green chayote-gourd body, ridged skin, curly tendril hair and arms, leaf feet, wide gap-toothed grin
- **Épisodes** : 52
#### Brodeuses — @Brodeuses
- **Rôle** : araignées brodeuses de Cilaos, gardiennes des motifs anciens
- **Traits** : minutieuses, patientes, dépositaires des traditions
- **Voix** : Chuchotements réguliers, comme un métier à tisser.
- **Taille (proposition, Dodoli = 1)** : 0.3
- **Palette** : {'primary': '#C08497', 'secondary': '#F4E9D8', 'accent': '#FFFFFF'}
- **Descripteur** : two round fluffy garden spiders, dusty rose and cream, eight slender legs, tiny focused eyes, weaving a dewy lace web
- **Épisodes** : 57
#### Esprit protecteur — @Esprit
- **Rôle** : esprit gardien des pierres d'harmonie, épreuve avant chaque remise
- **Traits** : impartial, bienveillant, solennel
- **Voix** : Écho minéral, pose des questions.
- **Taille (proposition, Dodoli = 1)** : 2.0
- **Palette** : {'primary': '#2E2E33', 'secondary': '#D4A017', 'accent': '#FFF3C4'}
- **Descripteur** : soft rounded stone spirit of polished dark basalt, glowing golden seams, two calm glowing eyes, hovering above the ground
- **Épisodes** : 60, 67
#### Ancêtres — @Ancetres
- **Rôle** : voix des anciens gardiens gravées à Roche Plate
- **Traits** : mémoire vivante, apaisants, exigeants
- **Voix** : Chœur lointain, phrases rituelles.
- **Taille (proposition, Dodoli = 1)** : 1.5
- **Palette** : {'primary': '#2B2B2B', 'secondary': '#D4A017', 'accent': '#FFF3C4'}
- **Descripteur** : gentle glowing amber outlines of kind elder faces emerging from a dark rock wall, serene closed-lip smiles, drifting golden wisps
- **Épisodes** : 65

## 6. Le monde
Matière de la bible du monde. Avant d'en reprendre une phrase dans un découpage, la passer au lexique du moteur (`canon/serie.json`) : `outils/verif.py` bloque les mots lus de travers.

### Architecture créole de l'Île de la Réunion
- **Case créole** : Case créole — the traditional Réunion house: a low symmetric timber dwelling raised slightly off the ground, painted in soft pastels (sky blue, pale green, ochre, white), a corrugated-iron roof, a small planted front garden ('kour') behind a fence, fruit trees and flowers all around. Warm, human-scaled, colourful.
- **Varangue** : Varangue — the shaded front veranda that runs along the Creole case, slender turned timber posts, a cool threshold between house and garden where life happens: a rocking chair, potted plants, someone shelling grains in the shade.
- **Lambrequins** : Lambrequins — the delicate carved wooden lace that fringes the eaves, veranda and door surrounds of the Creole case: intricate white fretwork borders, scalloped and pierced like lace, the most iconic decorative signature of Réunion architecture.
- **Toit en tôle** : Toit en tôle — the corrugated-iron roof that crowns nearly every case, steeply pitched to throw off tropical downpours, painted brick-red, forest-green or grey and weathering to a warm rusted patina; drumming loudly under heavy rain.
- **Guétali** : Guétali — the little ornamental garden pavilion set at the corner of a bourgeois Creole property's street wall, roofed and trimmed with wooden lace, built so the family could sit and watch the street go by; a charming small folly.
- **Boutik chinois** : Boutik — the Chinese-run corner grocery of every Réunion neighbourhood, a small shop with a worn wooden counter, shelves crammed with tins, rice sacks, sweets and 'bonbon' jars, a hand-painted sign; the everyday social hub of the village.
- **Temple tamoul** : Temple tamoul — a vividly colourful Tamil (Malbar) Hindu temple, its gopuram tower crowded with brightly painted sculpted deities, red-and-white striped walls, fluttering flags; a dazzling marker of Réunion's Indian heritage in the sugarcane landscape.
- **Ruines de moulin à sucre** : Moulin à sucre — the roofless stone ruin of an old sugar mill standing amid the cane fields, a tall brick chimney climbing through a tangle of vines, rusting cast-iron gears half-swallowed by grass; a quiet, slightly melancholy relic of the island's sugar-plantation history.
- **Hôtel thermal (Hell-Bourg / Cilaos)** : Hôtel thermal — a grand, gently faded colonial-era spa hotel (Hell-Bourg, Cilaos), wide shaded verandas with fine wrought-iron balustrades, tall shuttered windows, built around the mountain's thermal spring water; a genteel echo of 19th-century 'ville d'eau' charm.
- **Phare de Bel-Air** : Phare de Bel-Air (Sainte-Suzanne) — the ONLY lighthouse on Réunion: a slender white masonry tower on the windward east coast, a glazed lantern room ringed by an outside gallery at the top, keeper's buildings at its foot, sugarcane growing right up to the base and black basalt shore below. Modest and isolated, a slender tower among the cane.

### Culture & vie créole de l'Île de la Réunion
- **Maloya & séga (kabar)** : Maloya & kabar — the deep percussion-and-chant roots music of Réunion (maloya, UNESCO heritage) and the lighter séga; played at a 'kabar', a warm night-time gathering where people sing, clap and dance by firelight and lantern, drums answering a lead voice.
- **Instruments traditionnels** : Instruments — the kayamb (a flat rectangular rattle of sugarcane stems filled with 'safran' seeds, swayed side to side), the rouler (a large barrel hand-drum the player sits astride), the bobre (a musical bow with a gourd resonator), plus triangle and shakers; the sound-world of maloya.
- **Cuisine créole** : Cuisine créole — a simmering 'cari' or 'rougail' in a heavy pot over the fire, served with mounded rice, 'grains' (lentils/beans) and fiery 'rougail' chutney; street snacks of bonbon piment and samoussas; baskets of letchis, mangoes and pineapples; the warm turmeric-gold 'safran péi' colour of island cooking.
- **Marché forain** : Marché forain — the lively open-air market (the famous Saint-Paul seafront one), rows of stalls heaped with tropical fruit, vegetables, spices and 'brèdes', woven vacoa baskets and bright pareos, the smell of samoussas frying, a cheerful crowd bargaining in Creole.
- **Métissage réunionnais** : Métissage — Réunion's people are a proud blend of African, Malagasy, Tamil-Indian, Muslim-Indian, Chinese and European roots (Kaf, Malbar, Zarab, Chinois, Yab, Créole), speaking Réunion Creole ('kréol'); a warm ideal of 'vivre ensemble', mirrored in temples, mosques, churches and pagodas side by side.
- **Fêtes (20 Désanm, Dipavali)** : Fêtes — '20 Désanm' (Fèt Kaf, 20 December, celebrating the 1848 abolition of slavery) fills the streets with maloya, dancing and shared food; 'Dipavali', the Tamil festival of lights, lines the roads of the east with tiny oil lamps, rangoli patterns, colour and fireworks.
- **Brodeuses de Cilaos (jour créole)** : Brodeuses de Cilaos — women seated on a shaded varangue in the thermal mountain town of Cilaos, patiently working the delicate 'jour créole' openwork embroidery on fine white cotton, threads drawn and gathered into intricate lace-like patterns passed down through generations.
- **Kont & sorbet (veillée de contes)** : Kont & sorbet — an evening 'veillée' where an elder gathers children close by lamplight or firelight to tell old Creole 'kont' tales, voices hushed and eyes wide, stories of ancestor spirits, guardian animals and island legends passed down unchanged from generation to generation.
- **Lentilles de Cilaos** : Lentilles de Cilaos — small terraced fields of delicate pale-green lentil plants clinging to the steep slopes inside the Cilaos cirque, the prized harvest laid out to dry on tarpaulins in the mountain sun, a fragile crop unique to this one high valley.
- **Ti Train Lontan (chemin de fer d'antan)** : Ti Train Lontan — the memory of the old coastal steam railway that once linked the island's towns, rusting rails and stone viaducts still traced along the shoreline and through short tunnels, a nostalgic echo of a slower, storied past.

### Faune de l'Île de la Réunion
- **Dodo (anatomie réelle — canon Dodoli)** : Anatomically real dodo — a large flightless bird the size of a turkey, plump rounded body, a big hooked down-curved beak, bare naked pinkish skin around the eyes, tiny useless vestigial wings, thick sturdy legs, a little curled tuft of tail feathers; soft grey-brown plumage. A believable extinct Mascarene bird, rendered with real weight and texture.
- **Tuit-tuit (Échenilleur de La Réunion)** : Tuit-tuit — the Réunion cuckooshrike, a small grey-and-white forest songbird found ONLY on the massif around Roche Écrite; the male has a fine black mask through the eye. Rare, shy, emblematic of the high highland cloud forest.
- **Papangue (Busard de Maillard)** : Papangue — the Réunion harrier, the island's only endemic raptor, soaring on broad wings along the ravines and remparts; adult male sharply black-and-white, female and juveniles chocolate brown. A majestic silhouette over the cirques.
- **Paille-en-queue (Phaéton)** : Paille-en-queue — the white-tailed tropicbird, a graceful pure-white seabird with two very long thin tail streamers and black wing markings, gliding and wheeling along the coastal cliffs and over the lagoon; nests on ledges deep in the ravines.
- **Oiseau blanc (Zoizo blan)** : Zoizo blan — the Réunion grey white-eye, a tiny quick endemic songbird with soft grey-brown plumage, moving in busy little flocks through the forest canopy and Creole gardens. One of the most common and beloved small birds of the island.
- **Gecko vert de Bourbon** : Gecko vert de Bourbon — the endemic Réunion day gecko, brilliant emerald green with red-orange dashes down the back and a blue ring around the eye, basking on tree-fern trunks, vacoa leaves and the warm wooden walls of Creole cases.
- **Endormi (caméléon)** : L'endormi — the local chameleon, moving with comic slowness along a branch, independently swivelling turret eyes, a tightly curled prehensile tail, colours shifting from leaf-green to warm ochre. A gentle, curious island creature.
- **Baleine à bosse** : Baleine à bosse — humpback whales that pass close to Réunion's west coast from June to October, breaching and slapping their long white pectoral fins offshore, mothers escorting calves in the deep blue beyond the reef.
- **Tortue verte** : Tortue verte — green sea turtles gliding over the coral of the lagoon and along the west-coast reefs (Saint-Leu, l'Hermitage), unhurried flipper strokes, sunlight rippling on their shells through clear turquoise water.
- **Tec-tec (Tarier de La Réunion)** : Tec-tec — the Réunion stonechat, a small perky endemic bird with a dark head, white half-collar and warm orange-buff breast, forever perched upright on a bracken frond or fence post in the hauts, flicking its tail and giving its sharp scolding 'tec-tec' call; the everyday chatterbox companion-bird of the highlands, unafraid of walkers.
- **Tangue (tenrec)** : Tangue — a small spiny hedgehog-like mammal (tenrec) with bristly greyish-brown fur, a pointed snout and tiny bright eyes, snuffling through leaf litter and undergrowth at dusk in the highland plains, curling into a tight spiny ball when startled; often seen in playful little troops.
- **Pétrel de Barau** : Pétrel de Barau — a critically endangered endemic seabird, sleek grey-above white-below, that nests in burrows high on the ridges near Piton des Neiges and flies far out to sea by day; young fledglings flying at night are sometimes dazzled and grounded by village lights, fragile and downy, needing gentle rescue back to the dark sky.
- **Dauphins (grand dauphin & dauphin long-bec)** : Dauphins — pods of spinner and bottlenose dolphins playing in the deep blue waters off the west coast (Saint-Gilles, Saint-Leu), riding bow waves, leaping and spinning clear of the surface, silver-grey flashes glimpsed beneath the turquoise swell, chattering clicks and whistles.
- **Poisson-perroquet** : Poisson-perroquet — a vividly coloured lagoon reef fish in turquoise, pink and gold, its fused beak-like teeth rasping algae off the coral with an audible crunch, leaving a fine trail of white sand behind it as it grazes unhurried over the reef.
- **Poisson-chirurgien** : Poisson-chirurgien — a flat oval reef fish in bands of blue and yellow, a small sharp 'scalpel' spine folded near the tail, moving in unhurried schools over the shallow reef flat of the lagoon, unbothered and curious around swimmers.
- **Anguille** : Anguille — a long, dark, sinuous river eel gliding between basalt boulders in the clear cool pools of a mountain 'bras rivière', mostly hidden by day, a rippling shadow that startles when disturbed.
- **Requin (silhouette au large)** : Requin — a shark glimpsed only as a calm distant grey silhouette gliding in the deep blue water beyond the reef line, always far off and calm: a quiet reminder that the ocean beyond the lagoon is wild and vast, framed with respect for a young audience.
- **Goéland / paille-en-queue des rochers** : Goéland — a white-and-grey seabird wheeling on stiff wings over the fishing harbours and coastal cliffs, riding the sea breeze with sharp calls, following boats in for scraps, a constant restless presence along the shore.
- **Martin** : Martin — a cheeky brown myna with a bold yellow eye-patch and bill, strutting and squabbling noisily in gardens, village squares and market stalls, always ready to race another bird to the last crumb; loud chattering calls, restless and endlessly competitive.
- **Chèvre marronne (du Dimitile)** : Chèvre marronne — a wiry, sure-footed feral goat with a shaggy brown-and-white coat, standing sentinel on a rocky outcrop of Le Dimitile (the historic plateau refuge of the Maroons above Saint-Louis), utterly at ease on near-vertical paths, watching walkers pass with a steady unblinking gaze.
- **Triton (lambi géant)** : Triton (lambi) — a magnificent giant spiral sea shell, cream and brown mottled, found washed onto the reef flat or the lagoon floor; blown like a horn it gives a deep resonant call once used to signal across the bay, a treasured, almost magical find.
- **Chauve-souris de Bourbon (Molosse)** : Chauve-souris de Bourbon — the island's only native land mammal, a small swift free-tailed bat roosting by day in lava tubes or under case roof eaves, pouring out at dusk in swirling numbers to hawk insects over the village lights and garden trees.
- **Cigale (chant du soir)** : Cigale — the loud rhythmic chorus of cicadas rising from the filao and mango trees as the light turns gold at dusk, an invisible wall of sound that signals the end of the day across the whole island, from the coast to the mid-slopes.

### Flore de l'Île de la Réunion
- **Tamarin des hauts** : Highland cloud-forest tree — the endemic highland cloud-forest tree of Réunion's cloud forests (Bébour-Bélouve, Bélouve plateau): massive twisted trunks draped in silvery lichen and moss, fine feathery blue-green foliage, whole groves wreathed in drifting mist. Ancient, magical, uniquely Réunionese: a broad twisted hardwood.
- **Fanjan (fougère arborescente)** : Fanjan — tall tree ferns filling the humid understory of the highland forest, a slender fibrous dark trunk crowned with a rosette of huge arching fronds and tightly coiled unfurling croziers, everything glistening with mist and dripping water.
- **Vacoa (pandanus)** : Vacoa — screwpine (pandanus), instantly recognisable with its cluster of stilt-like prop roots lifting the trunk off the ground and a spiral crown of long, stiff, spiny strap-leaves; grows on the coast and in the forest, its leaves woven into the island's traditional hats and bags.
- **Flamboyant** : Flamboyant — the flame tree, a wide spreading crown that bursts into a blaze of scarlet-orange flowers in the southern summer (December–January), delicate fern-like leaves; a signature splash of fire-red over Creole villages and roadsides.
- **Choka** : Choka — a giant agave-like rosette of thick sword-shaped leaves on the dry sunny slopes (the leeward 'Ouest' and the Grand Brûlé), sending up a spectacular tall branching flower stalk several metres high.
- **Canne à sucre** : Champs de canne — the rolling green sugarcane fields that blanket Réunion's mid-slopes and coastal plains, tall stalks waving in the trade wind, silvery feathery flowering plumes ('les flèches') in autumn; the working, cultivated face of the island.
- **Vanille Bourbon** : Vanille Bourbon — the famous vanilla orchid, a green climbing vine trained on support trees in the humid shaded 'east' (Saint-Philippe, Sainte-Suzanne), pale delicate flowers and long green pods; a proud, fragrant Réunion signature.
- **Géranium rosat** : Géranium rosat — the aromatic rose-geranium terraces of the western highlands (Petite France, on the road to Maïdo), rows of grey-green fragrant bushes worked for essential oil, small pink flowers, mist rolling in from the cirque below.
- **Chouchou (christophine)** : Chouchou — chayote vines trained over wide wooden trellises on steep terraced plots (Entre-Deux, Salazie), heart-shaped leaves and curling tendrils shading pale green pear-shaped fruit hanging in clusters; a humble, hard-working crop of the mid-slopes.
- **Letchis (vergers de Saint-Joseph)** : Letchis — lychee orchards of the south (Saint-Joseph, Petite-Île), glossy dark green trees hung with bright clusters of rough-skinned red fruit at December harvest, baskets piled high at roadside stalls, a sweet perfume in the warm summer air.
- **Forêt de bois de couleurs des bas** : Bois de couleurs — a rare surviving remnant of native lowland forest (Mare Longue, Saint-Philippe), a dense tangle of diverse endemic hardwoods with colourfully mottled trunks, hanging lianas and small bright berries, utterly different from the highland cloud forest above — the island's near-vanished original lowland green.
- **Songe (taro)** : Songe — broad glossy heart-shaped taro leaves crowding wet shaded stream banks and cultivated plots in the humid east, each leaf beading and shedding raindrops like quicksilver; a lush, dripping, deep-green understory plant.
- **Bambouseraie** : Bambouseraie — a tall swaying grove of bamboo in a humid eastern ravine, slender green canes arching overhead into a dappled tunnel of light, stems creaking and knocking softly together in the trade wind.
- **Végétation côtière** : Végétation côtière — the coastal fringe of Réunion: tall filaos (casuarina) with drooping needle foliage hissing in the trade wind, vacoas standing on their stilt roots, the purple-flowered creeper 'patate à Durand' running flat over the sand, silvery-leaved veloutier. Everything combed inland by the wind and salt-burnt on the seaward side: low, open and sparse.
- **Zone humide / étang littoral** : Zone humide — a Réunion coastal wetland (Étang de Saint-Paul, Étang du Gol): a still sheet of tea-coloured fresh water held behind a pebble bar, ringed by dense beds of reeds and papyrus taller than a person, half-submerged roots, floating leaves, herons and moorhens picking through the shallows, dragonflies over the surface. IMPORTANT: the Réunion wetland look is reed bed and still étang — freshwater reeds and papyrus rooted straight in the mud.

### Lumière, atmosphère & textures de l'Île de la Réunion
- **Mer de nuages** : Mer de nuages — the daily sea of clouds that wells up the slopes each afternoon as the trade winds meet the highlands, drowning the cirques and leaving only the peaks emerging like islands; soft diffuse silver light, cloud pouring silently over the ridges.
- **Lumière des alizés (heure dorée tropicale)** : Réunion light — clear, intense equatorial light brushed constantly by the south-east trade winds (alizés); at golden hour a warm low sun rakes across whatever the scene stands on, long soft shadows, foliage shivering and sparkling in the breeze.
- **Lagon turquoise & récif** : Lagon — the shallow turquoise coral lagoon of the sheltered west coast (l'Hermitage, Saint-Leu, Saint-Gilles), jade-clear water over pale coral sand, a bright line of white surf breaking on the reef beyond, coconut palms and filaos along the shore.
- **Sable noir basaltique** : Sable noir — the dramatic black volcanic sand beaches of the south (Étang-Salé, Grande Anse), dark glittering grains hot underfoot, wild surf throwing brilliant white foam against the black shore, basalt boulders and vacoa above the tide line.
- **Forêt humide & brume** : Forêt humide — the dripping highland cloud forest: every branch furred with moss and epiphytes, tree-fern understory glistening, shafts of soft light slanting through drifting mist, the deepest most saturated emerald greens, air thick and cool.
- **Texture du basalte** : Basalte — the ubiquitous volcanic rock: rough black vesicular basalt pocked with gas-bubble holes, ropey pahoehoe and razor-sharp clinker, dry-stone walls and 'galets' worn round by rivers; a hard, dark, tactile foundation to every Réunion scene.
- **Pluie tropicale & cyclone** : Pluie des hauts — sudden warm tropical downpours that hammer on the corrugated-iron roofs and instantly conjure hundreds of waterfalls down the remparts; steam rising off the warm ground afterwards, air washed brilliant and clean, dramatic cyclonic cloudscapes over the ocean.
- **Sources thermales (Cilaos / Salazie)** : Sources thermales — warm mineral spring water welling from mossy rock in Cilaos and Salazie, fine steam curling off the surface in the cool mountain morning, a gentle mineral scent in the air, collected in old stone basins fed straight from the mountain.
- **Ciel étoilé des hauts** : Ciel étoilé — the brilliant, almost unpolluted night sky of the highlands, a dense bright band of the Milky Way arching overhead, countless stars down to the horizon, the jagged black silhouette of the peaks cutting into the glittering dome above; cold, clear, silent mountain air.

### Relief de l'Île de la Réunion
- **Roche Écrite** : Roche Écrite — a high panoramic summit (2277 m) above Saint-Denis looking straight down into the cirques of Mafate and Salazie, reached through the high highland cloud forest; a cold windswept rocky ridge, the last refuge of the Tuit-tuit bird. (Recurring key location of the series.)
- **Les trois cirques (Mafate, Cilaos, Salazie)** : Les cirques — three vast natural amphitheatres (Mafate, Cilaos, Salazie) collapsed around Piton des Neiges, ringed by sheer green walls over a kilometre high; Mafate reachable only on foot or by helicopter, dotted with tiny 'îlet' hamlets, the basins often brimming with cloud.
- **Piton des Neiges** : Piton des Neiges — at 3070 m the highest peak of the Indian Ocean, an extinct volcano of bare reddish rock; hikers climb before dawn to watch sunrise ignite the summit above an endless sea of clouds, the whole island falling away below.
- **Piton de la Fournaise** : Piton de la Fournaise — 'le Volcan', one of the most active shield volcanoes on Earth: a vast black lunar caldera (Enclos Fouqué), gentle effusive eruptions fountaining orange lava and sending glowing rivers down the Grand Brûlé to the ocean, cooling into shining black basalt.
- **Remparts** : Remparts — the island's immense vertical cliff walls, hundreds of metres of bare or green-cloaked basalt that enclose the cirques and ravines, laced with thin hanging waterfalls after rain; a dizzying, monumental scale.
- **Trou de Fer** : Trou de Fer — a spectacular hidden canyon below the Bélouve forest where several rivers plunge in tall waterfalls into a deep green pit, walls draped in dripping vegetation, mist and rainbows rising from the abyss.
- **Coulées de lave / tunnels de lave** : Coulées de lave — the black basalt lava fields of the Grand Brûlé where flows have poured across the coast road to the sea, ropey shining pahoehoe and jagged clinker, dated year-markers on the tarmac, hollow lava tubes beneath, first pioneer ferns colonising the young rock.
- **Ravines & terre rouge** : Ravines — the deep erosion gullies that split the island's slopes, carrying seasonal torrents ('bras') over rounded basalt boulders and pale river 'galets', cutting through banks of warm red laterite earth; dry and stony in winter, roaring after cyclonic rain.
- **Le Dimitile** : Le Dimitile — a high windswept plateau above Saint-Louis, historic refuge of the Maroons (escaped enslaved people) who lived free in these highlands; wind-bent highland cloud-forest trees, narrow grazing paths along the rim, and sudden sheer views plunging into the Cilaos cirque below. A place of memory and quiet dignity.
- **Hell-Bourg (village thermal de Salazie)** : Hell-Bourg — a jewel-box Creole village deep in the cirque of Salazie, officially one of France's most beautiful villages: colourful old cases dressed in the finest carved lambrequins, a faded grand thermal spa hotel, cobbled lanes, hydrangea gardens, and the sheer green ramparts of the cirque rising close on every side.
- **Îlets de Mafate** : Îlets de Mafate — tiny scattered hamlets (La Nouvelle, Marla, Roche Plate) reachable only on foot or by helicopter, a handful of cases and terraced vegetable plots perched on ledges deep inside the roadless cirque of Mafate, wrapped in silence and towering green walls.
- **Vallée de Takamaka** : Vallée de Takamaka — a colossal amphitheatre valley above Saint-Benoît, carved by the Rivière des Marsouins: near-vertical walls smothered in dripping green, DOZENS of thin white waterfalls falling at once from the rim, permanent mist and spray, one of the rainiest places on Earth. Overwhelming vertical scale, the sky a narrow strip above.
- **Embouchure de rivière** : Embouchure — where a Réunion river reaches the sea: a wide bed of smooth grey basalt pebbles and black volcanic sand, the fresh water spreading in a visible brown-and-blue seam against the ocean swell, a shallow brackish pool held back by a pebble bar, vacoas and screwpines on the banks. Raw, open, wind-scoured: grey pebbles and black sand.
- **Cap Méchant** : Cap Méchant — the 'wicked cape' of the Sud Sauvage (Saint-Philippe): a low jagged shelf of BLACK basalt, still raw and sharp, hammered head-on by the open Indian Ocean; every swell bursts into white spray over the rock. Behind it a forest of wind-bent vacoas. Dramatic, dark, deafening — the opposite of a lagoon.
- **Voile de la Mariée** : Voile de la Mariée — the bridal-veil waterfall on the road into Salazie: several separate falls spilling down one immense green cliff in thin lace-like veils side by side across the rock face, the lowest fanning into drifting spray with a rainbow in it, ferns and moss on every ledge. Delicate and lacy, every thread thin.
- **Col du Taïbit** : Col du Taïbit — the high pass (2082 m) that is the only walking gate between Cilaos and Mafate: a narrow notch bitten out of the ridge, bare red-brown rock and low wind-flattened scrub, a sheer drop into a different cirque on each side, clouds physically pouring through the gap. Thin air, immense space, bare rock all round.
- **Plaine des Sables** : Plaine des Sables — the ochre-and-red volcanic sand desert on the way to the Piton de la Fournaise: a lunar plain of red then ochre then almost orange sand, punctuated by perfectly conical black cinder cones, bare sand and cinder alone for kilometres. The volcano sleeps on the horizon, exhaling only a thin white plume. IMPORTANT: this is a quiet cold high-altitude sand desert — cold cinder, wind ripples and low cones under a pale sky, the volcano asleep.

### Socle global — Île de la Réunion (Île Bourbon)
- **Identité de l'île** : Réunion Island landscape logic — a very young, very vertical volcanic island whose relief stacks in one sweep: humid green cloud-forest 'hauts' (highlands) above, sheer basalt cliffs and red-earth ravines below them, sugarcane and Creole villages on the mid-slopes.
- **Clé chromatique Réunion** : Signature Réunion palette — emerald and moss greens of the tree-fern forest, turquoise and jade only where water is already present in the shot, deep black vesicular basalt, warm red laterite earth, bright flamboyant crimson accents; every colour held at full saturation. Colour reference only; the shot keeps the light written for it.

(86 entrées)

## 7. Décors
- **L01 — Corniche de la Roche Écrite** (pilote) : narrow ledge of dark basalt high on a sheer mountain cliff, a sea of clouds far below, wind-shaped highland cloud-forest trees draped with lichen, patches of red laterite
- **L02 — Nid de fougères** (pilote) : sheltered hollow of soft fern between mossy basalt rocks under tall tree ferns
- **L03 — Sentier et flaque** (pilote) : rocky highland path with a clear rain puddle, cushions of emerald moss, young tree ferns
- **L04 — Crête au-dessus des nuages** (pilote) : wide windswept ridge path above a sea of clouds, low heather and mossy rocks, sheer green cliff walls in the distance
- **L05 — Forêt de fanjans** (pilote) : forest of giant tree ferns with a broad fallen mossy trunk and tall shafts of sunlight
- **L06 — Crevasse** (pilote) : narrow mossy rock crevice at the foot of a dark basalt wall, warm glow coming from inside
- **L07 — Bassin clair** (pilote) : shallow clear rock pool, ankle deep, with turquoise water and smooth round pebbles, ferns all around
- **L08 — Bord de falaise venteux** (pilote) : high cliff top with a clump of fern near the edge, a strong root and a safe flat rock set back from the edge, grey mist drifting
- **L09 — Nid de nuit** (pilote) : cosy hollow of soft fern under tall tree ferns, starry sky above
- **L10 — Champ de lave au loin** (pilote) : vast dark ropy lava field on the slopes of the Piton de la Fournaise volcano, faint warm glow in distant cracks
- **L11 — L'île vue du ciel** (pilote) : the whole volcanic island seen from the sky, green mountain peaks and deep valleys, a turquoise lagoon along the coast
- **L12 — Ciel au-dessus de la crête** (pilote) : open sky above a dark mountain ridge, a big round moon
- **D01 — Roche Écrite - Falaises** (ép. 1) : high windswept rocky ridge of the Roche Ecrite looking down into deep green valleys ringed by cliffs, sea of clouds, lichen-draped highland trees
- **D02 — Piton de la Fournaise** (ép. 2, 18) : dark ropy basalt lava flows on the slopes of an active volcano, ochre gravel, faint steam, wide open sky
- **D03 — Forêt de Bélouve** (ép. 3) : primeval cloud forest with giant tree ferns, moss-covered trunks, soft mist and filtered light
- **D04 — Hauts forestiers** (ép. 4) : highland forest of wind-shaped lichen-covered trees and tree ferns, narrow earth path
- **D05 — Grand Étang** (ép. 5) : calm mountain lake ringed by steep forested slopes, low mist on the water, pebbly shore
- **D06 — Piton des Neiges** (ép. 6, 49, 68, 70) : bare reddish volcanic summit above a sea of clouds, rough scoria, huge sky
- **D07 — Dimitile** (ép. 7) : mountain crest path lined with dry grass and shrubs overlooking a deep green valley
- **D08 — Vallée de Takamaka** (ép. 8) : deep green valley with many thin waterfalls, mossy boulders and spray rainbows
- **D09 — Forêts des Hauts** (ép. 9, 15) : sunny highland forest clearing with yellow strawberry guava bushes and tree ferns
- **D10 — Plaine des Palmistes** (ép. 10) : wide misty plain dotted with palm trees, wet red earth and tall grass
- **D11 — Hauts de l'île** (ép. 11) : open highland slopes with mossy rocks, low stumps and drifting clouds
- **D12 — Trou de Fer** (ép. 12) : vast hidden canyon with several tall waterfalls plunging into a green pit, dripping walls, rainbows
- **D13 — Au-dessus de Mafate** (ép. 13) : high cliff top above the deep roadless valley of Mafate, tiny hamlets on green plateaus far below
- **D14 — Maïdo** (ép. 14) : viewpoint rim over a huge cliff-ringed valley at sunset with a shallow dark cave entrance
- **D15 — Forêt de bambous** (ép. 16) : tall green bamboo grove swaying in the wind, golden light between the stems
- **D16 — Nuit des Hauts** (ép. 17) : highland forest at night under a brilliant starry sky
- **D17 — Étang Salé** (ép. 19) : black volcanic sand beach with wind-bent casuarina trees and blue ocean
- **D18 — Côte la nuit** (ép. 20) : rocky coast at night with a few warm village lights and the Milky Way
- **D19 — Végétation côtière** (ép. 21) : coastal vegetation with red latan palms, pandanus screw pines and black rocks
- **D20 — Hauts divers montage** (ép. 22) : collage of highland places: ridge, pool, tree-fern forest and summit in soft memory light
- **D21 — Falaises du Sud Sauvage** (ép. 23) : black basalt sea cliffs with crashing blue swell and green pandanus, safe path set well back
- **D22 — Plage et lagon** (ép. 24) : golden coral-sand beach and calm turquoise lagoon with the reef line offshore
- **D23 — Lagon** (ép. 25, 28, 30, 31, 32, 40, 41) : shallow clear turquoise lagoon with white sand and small coral heads
- **D24 — Plage de nidification** (ép. 26) : quiet moonlit sandy beach with low coastal plants and gentle waves
- **D25 — Barrière de corail** (ép. 27) : colourful living coral reef underwater with sunbeams and many small fish
- **D26 — Large** (ép. 29) : deep blue open ocean off the island with the mountains small on the horizon
- **D27 — Réserve marine** (ép. 33) : marine reserve lagoon with coral patches, small floating markers and clear water
- **D28 — Récif** (ép. 34, 37, 45) : rocky coral reef with branching corals, narrow passes and blue water
- **D29 — Embouchure** (ép. 35) : river mouth where clear fresh water meets the sea over round pebbles
- **D30 — Mangrove** (ép. 36) : calm lagoon-side wetland of the Etang de Saint-Paul with reeds, papyrus and young fish in clear shallows
- **D31 — Littoral** (ép. 38, 47) : island shoreline with small Creole houses, corrugated roofs and palm trees under a changing sky
- **D32 — Phare** (ép. 39) : white coastal lighthouse of Bel-Air at Sainte-Suzanne above a pebble shore at dusk
- **D33 — Anse Cascade** (ép. 42) : Anse des Cascades: small waterfalls dropping near a little cove with palm grove and fishing boats
- **D34 — Côte** (ép. 43) : rocky island coast with tide pools and wide open sea
- **D35 — Lagon la nuit** (ép. 44) : night lagoon with glowing blue plankton sparkles under the stars
- **D36 — Cap Méchant** (ép. 46) : rugged black lava cape with tall white sea spray, grassy safe ground set back
- **D37 — Côte vers montagnes** (ép. 48) : road of the island rising from the sea through sugar cane fields to green mountains
- **D38 — Salazie** (ép. 50, 54) : lush green valley of Salazie with countless waterfalls and steep cliff walls
- **D39 — Voile de la Mariée** (ép. 51) : many thin lace-like waterfalls side by side on an immense green cliff with drifting spray
- **D40 — Treilles de chouchous** (ép. 52) : dense green chayote trellises on terraced hillsides with dappled light
- **D41 — Hell-Bourg** (ép. 53) : colourful old Creole village street with carved roof fringes, hydrangeas and green cliff walls behind
- **D42 — Entre cirques** (ép. 55) : narrow high ridge path between two deep valleys, clouds on both sides, wide safe ledge for resting
- **D43 — Cilaos** (ép. 56, 57, 60) : sunlit valley of Cilaos ringed by towering golden cliffs, village roofs and terraces
- **D44 — Cilaos souterrain** (ép. 58) : warm rock grotto with turquoise thermal water and soft steam
- **D45 — Cilaos montagne** (ép. 59) : steep mountain path above Cilaos with flat resting spot and clouds below
- **D46 — Col du Taïbit** (ép. 61) : rocky mountain pass between two deep valleys with sharp pebbles and hardy shrubs
- **D47 — Mafate** (ép. 62, 63, 67) : silent roadless valley of Mafate with small hamlets, footpaths and immense cliff walls
- **D48 — Marla** (ép. 64) : high green plateau of Marla in thick drifting fog with a few wooden huts
- **D49 — Roche Plate** (ép. 65) : large dark rock wall at Roche Plate carved with imaginary legendary symbols
- **D50 — Rivière des Galets** (ép. 66) : wide pebble riverbed between high walls with a clear stream and marked rocks
- **D51 — Volcan** (ép. 69) : volcanic landscape at dusk with a distant lava fountain seen from a safe ridge
- **D52 — Piton des Neiges sommet** (ép. 71) : flat summit of the Piton des Neiges at sunset, circle of stones above a sea of golden clouds
- **D53 — Île Bourbon entière** (ép. 72) : aerial view of the whole volcanic island from summits to turquoise lagoon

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
