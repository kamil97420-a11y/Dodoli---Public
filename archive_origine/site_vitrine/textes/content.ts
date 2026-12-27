import canon from "./personnages.json";

/** Une fiche telle que la source unique la publie. Seul le bloc `site` sert
 *  ici : le reste (traits, arc, force, faiblesse, backstory…) est disponible
 *  pour une page de personnage plus riche, sans qu'il faille le ressaisir. */
type CanonPersonnage = {
  canon_id: string;
  site?: { nom_affiche: string; role: string; emoji: string; couleur: string;
           image: string; bio: string };
};

/**
 * content.ts — Contenu éditorial du site public Studio Dodoli.
 *
 * Rôle : source unique des textes/données affichés (navigation, héro, histoire
 * du studio, portfolio d'épisodes, services, équipe, contact). Centraliser ici
 * garde les composants purement présentationnels et facilite la traduction.
 * Univers : « Dodoli — Le Petit Dodo de l'Île Bourbon » (72 épisodes, canon
 * réunionnais : Roche Écrite, tamarins des hauts, Piton de la Fournaise, lagon).
 */

export const NAV_LINKS = [
  { href: "#hero", label: "Accueil" },
  { href: "#studio", label: "Le Studio" },
  { href: "#portfolio", label: "Épisodes" },
  { href: "#services", label: "Savoir-faire" },
  { href: "#team", label: "L'Équipe" },
  { href: "#contact", label: "Contact" },
] as const;

export const HERO = {
  kicker: "Studio d'animation jeunesse • Île de La Réunion",
  title: "Dodoli",
  subtitle: "Le Petit Dodo de l'Île Bourbon",
  tagline:
    "Un monde enchanté de couleurs, d'aventures et de tendresse — 72 épisodes pour émerveiller les 3-10 ans et rassurer leurs parents.",
  ctaPrimary: "Découvrir l'univers",
  ctaSecondary: "Voir les épisodes",
};

export const STUDIO_STORY = {
  title: "Un studio où la magie prend vie",
  intro:
    "Né sur les hauts de La Réunion, le Studio Dodoli imagine, dessine et anime les aventures d'un petit dodo au grand cœur. Chaque épisode mêle rendu 3D chaleureux, décors réunionnais authentiques et musique douce.",
  steps: [
    { icon: "✏️", title: "Écriture", text: "Des histoires tendres et malicieuses, pensées pour grandir sans jamais faire peur." },
    { icon: "🎨", title: "Direction artistique", text: "Couleurs vives et saturées, anatomie réelle du dodo, décors des Hauts et du lagon." },
    { icon: "🎬", title: "Animation", text: "Rendu 3D façon grand studio, mouvements doux et expressifs, cohérence à chaque plan." },
    { icon: "🎵", title: "Son & voix", text: "Voix enfantines chaleureuses et musique de l'île pour accrocher les tout-petits." },
  ],
};

export type Episode = {
  n: number;
  title: string;
  theme: string;
  decor: string;
  color: string; // classe de dégradé Tailwind pour la carte
  image: string; // illustration réelle générée par le studio (web/public/episodes)
};

// Titres/thèmes/décors repris tels quels de backend/data/episodes_master_list.csv
// (source unique du canon, cf. CLAUDE.md) — ne jamais inventer un épisode ici.
// Illustrations générées par le moteur image réel du studio (ComfyUI, conditionné
// sur la référence Dodoli), une par épisode phare — jusqu'ici ces cartes n'avaient
// qu'un dégradé + emoji.
export const EPISODES: Episode[] = [
  { n: 1, title: "L'œuf mystérieux de la Roche Écrite", theme: "Naissance", decor: "Roche Écrite", color: "from-dodo-sky to-neon-blue", image: "/episodes/ep1.jpg" },
  { n: 2, title: "La traversée du Volcan", theme: "Solidarité", decor: "Piton de la Fournaise", color: "from-dodo-coral to-dodo-orange", image: "/episodes/ep2.jpg" },
  { n: 3, title: "Le secret de la forêt de Bélouve", theme: "Guérison", decor: "Forêt de Bélouve", color: "from-dodo-mint to-neon-lime", image: "/episodes/ep3.jpg" },
  { n: 4, title: "Le chant du Tec-Tec", theme: "Acceptation", decor: "Hauts forestiers", color: "from-dodo-grape to-neon-violet", image: "/episodes/ep4.jpg" },
  { n: 5, title: "La brume de Grand Étang", theme: "Entraide", decor: "Grand Étang", color: "from-dodo-sky to-dodo-bubble", image: "/episodes/ep5.jpg" },
  { n: 6, title: "Le réveil du Piton des Neiges", theme: "Persévérance", decor: "Piton des Neiges", color: "from-dodo-sun to-dodo-coral", image: "/episodes/ep6.jpg" },
];

export type Service = {
  icon: string;
  title: string;
  text: string;
  accent: string; // classe de couleur d'accent
};

export const SERVICES: Service[] = [
  { icon: "📖", title: "Écriture & Storyboard", text: "Scénarios, découpage et storyboards animés, du synopsis à la bible d'épisode.", accent: "text-dodo-sky" },
  { icon: "🖌️", title: "Design de personnages", text: "Chartes graphiques cohérentes, palettes verrouillées, fidélité à la référence.", accent: "text-dodo-coral" },
  { icon: "🎞️", title: "Animation 3D & vidéo", text: "Rendu image + vidéo (texte→image→vidéo) piloté par notre studio maison.", accent: "text-dodo-grape" },
  { icon: "🎧", title: "Voix & musique", text: "Casting vocal enfantin, doublage, habillage sonore et musique originale.", accent: "text-dodo-mint" },
  { icon: "🌍", title: "Localisation", text: "Sous-titres et versions multilingues pour voyager au-delà de l'île.", accent: "text-dodo-orange" },
  { icon: "📺", title: "Diffusion", text: "Encodage multi-plateforme (YouTube Kids, TV, éducatif) et livraison clé en main.", accent: "text-dodo-bubble" },
];

export type Member = {
  name: string;
  role: string;
  emoji: string;
  color: string;
  image: string; // portrait réel généré par le studio (web/public/characters)
  bio: string;   // trait de personnalité, aligné sur series_bible.json::characters
};

// LA SOURCE UNIQUE (2026-08-26). Ces huit fiches étaient écrites À LA MAIN ici,
// TROISIÈME copie des mêmes personnages après `backend/data/series_bible.json`
// (narratif, indexé par nom) et `backend/canon/storyboard.py` (visuel, indexé
// par slug). Les commentaires que ce bloc portait gardent la trace du coût :
// Mano a dû être corrigé deux fois, et son portrait le décrivait encore en
// rapace brun-doré deux semaines après la révision du canon du 2026-07-29.
//
// Kamil, le 2026-08-26 : « je ne veux plus de divergences d'origine sur le
// pulling des informations, tout doit être centralisé et le site web viendrait
// piocher dans cet emplacement ».
//
// `personnages.json` est GÉNÉRÉ depuis `backend/data/canon/personnages.json`
// par `python scripts/canon_personnages.py exporte`. Ne pas l'éditer à la main :
// l'édition serait écrasée au prochain export, et la divergence renaîtrait.
// Le `visual_prompt` en est volontairement absent — c'est un outil de
// production qui pilote un moteur d'image, pas un contenu de page publique.
export const TEAM: Member[] = (canon.personnages as CanonPersonnage[])
  .filter((p) => p.site)
  .map((p) => ({
    name: p.site!.nom_affiche,
    role: p.site!.role,
    emoji: p.site!.emoji,
    color: p.site!.couleur,
    image: p.site!.image,
    bio: p.site!.bio,
  }));


export const CONTACT = {
  title: "Racontons une histoire ensemble",
  text: "Diffuseur, éducateur, partenaire ou simple curieux ? Écris-nous, on adore les nouvelles aventures.",
  email: "bonjour@studio-dodoli.re",
};

export const SITE = {
  name: "Studio Dodoli",
  description:
    "Studio d'animation jeunesse de l'Île de La Réunion — les aventures colorées de Dodoli, le petit dodo de l'Île Bourbon.",
  url: "https://studio-dodoli.re",
};

/** Chiffres-clés animés (compteurs qui montent à l'entrée dans l'écran). */
export const STATS: { value: number; suffix: string; label: string }[] = [
  { value: 72, suffix: "", label: "Épisodes d'aventures" },
  { value: 8, suffix: "", label: "Héros attachants" },
  { value: 20, suffix: " min", label: "Par épisode" },
  { value: 100, suffix: "%", label: "Île de La Réunion" },
];

/** Mots joyeux du bandeau défilant (ruban infini). */
export const MARQUEE_WORDS = [
  "Aventure", "Tendresse", "Couleurs", "Île Bourbon", "Imagination",
  "Amitié", "Nature", "Émerveillement", "Musique", "Créativité",
];

/** Points de réassurance pour les parents prescripteurs. */
export const PARENTS: { icon: string; title: string; text: string; color: string }[] = [
  { icon: "🛡️", title: "Sans publicité", text: "Aucune pub, aucun piège : un espace calme et sûr pour les tout-petits.", color: "from-dodo-sky to-neon-blue" },
  { icon: "🎯", title: "Pensé pour les 3-10 ans", text: "Rythme doux, histoires courtes, jamais de violence ni de peur.", color: "from-dodo-mint to-neon-lime" },
  { icon: "💛", title: "Des valeurs positives", text: "Amitié, respect de la nature, curiosité et confiance en soi.", color: "from-dodo-sun to-dodo-orange" },
  { icon: "🤝", title: "Fait avec soin", text: "Chaque épisode est écrit, dessiné et validé à la main, avec cœur.", color: "from-dodo-grape to-neon-violet" },
];

/**
 * Témoignages — VIDE, ET C'EST LA SEULE VALEUR JUSTE AUJOURD'HUI.
 *
 * CE TABLEAU PORTAIT TROIS TÉMOIGNAGES FABRIQUÉS (retirés le 2026-08-22,
 * docs/112) : « Sophie, Maman de Léa », « M. Payet, Enseignant, Saint-Denis »
 * et « Karim, Papa de deux petits », inventés le 2026-07-22 avec la section
 * (commit e378652). Ils étaient servis EN PUBLIC, sur `/`, sous le titre « Ce
 * qu'en disent les familles » et cinq étoiles — alors qu'aucun épisode n'est
 * sorti : les 36 verdicts signés de l'utilisateur sont 32 NON_CONFORME, 4
 * NON_MESURE, zéro CONFORME (docs/47, docs/48). Aucune famille n'a pu dire ça.
 *
 * C'est le cas d'école de la règle du lot : *ce contenu peut-il être servi
 * comme s'il était vrai ?* — ici il l'était, à des inconnus, pas seulement à
 * l'utilisateur. Un faux avis n'est pas une maquette d'intégration.
 *
 * LA SECTION N'EST PAS SUPPRIMÉE : `Testimonials.tsx` ne rend plus RIEN tant
 * que ce tableau est vide, titre et étoiles compris. Le jour où de vraies
 * paroles arrivent — la table `audience_feedback` existe déjà et en porte une,
 * écrite à la main — il suffit de les poser ici pour que la section revienne.
 */
export const TESTIMONIALS: { quote: string; author: string; role: string; emoji: string }[] = [];
