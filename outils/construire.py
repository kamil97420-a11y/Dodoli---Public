#!/usr/bin/env python3
"""Régénère tous les fichiers dérivés à partir de canon/ et de production/epNN/decoupage.txt.

  python outils/construire.py               tout (épisodes découpés, dossiers, canon, scénarios)
  python outils/construire.py --episode 2   un seul épisode découpé

Ce qui est saisi à la main (decoupage.txt, registre.csv, droits.csv) n'est jamais écrasé :
registre.csv reçoit les blocs nouveaux et le prompt à jour des blocs pas encore rendus. Une ligne qui porte un
fichier (rendu, ou envoi encore sans résultat) n'est jamais touchée ; le registre s'écrit sous le même verrou que
rendu.py (outils/ecriture.py), pour ne pas effacer ce qu'un rendu en cours vient d'y inscrire.

L'identifiant d'un bloc est son rang dans le découpage. Si le nombre ou l'ordre des blocs change et qu'un plan déjà
rendu changerait ainsi de bloc, rien n'est régénéré : une signature suit son plan, pas son numéro.
"""
import argparse, collections, csv, difflib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
getattr(sys.stdout, "reconfigure", lambda **k: None)(errors="replace")   # console Windows
import composition
from ecriture import COLONNES, Verrouille, enregistrer, ouvrir, verrou
from verif import INTERDITS

RACINE = Path(__file__).resolve().parent.parent

def lire_json(rel):
    return json.loads((RACINE / rel).read_text(encoding="utf-8"))

def ecrire(rel, texte):
    p = RACINE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texte if texte.endswith("\n") else texte + "\n", encoding="utf-8")

def ecrire_csv(rel, entete, lignes):
    p = RACINE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n"); w.writerow(entete); w.writerows(lignes)

SERIE = lire_json("canon/serie.json")
PERSOS = lire_json("canon/personnages.json")
PAR_ELEMENT = {p["element"]: p for p in PERSOS}
ACCESSOIRES = lire_json("canon/accessoires.json")
LIEUX = lire_json("canon/lieux.json")
FICHES = lire_json("canon/fiches.json")
PALETTES = lire_json("canon/palettes.json")

def episodes():
    with open(RACINE / "canon/episodes.csv", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))

def tc(s, ms=False):
    if ms:
        h, r = divmod(int(round(s * 1000)), 3600000); m, r = divmod(r, 60000); sec, mil = divmod(r, 1000)
        return f"{h:02d}:{m:02d}:{sec:02d},{mil:03d}"
    return f"{int(s)//60:02d}:{int(s)%60:02d}"

def intention(action):
    a = action.lower()
    return next((v for k, v in SERIE["intentions_couleur"] if k in a), "")

# ---------- découpage -> plans ----------
def lire_decoupage(path):
    titre, cible, musiques, blocs, scene = "", 1200, collections.OrderedDict(), [], None
    for no, brut in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        l = brut.strip()
        if not l or l.startswith("#"):
            continue
        if l.startswith("titre:"): titre = l[6:].strip(); continue
        if l.startswith("cible:"): cible = int(l[6:]); continue
        if l.startswith("**"):
            code, nom, brief = [x.strip() for x in l[2:].split("|")]; musiques[code] = {"titre": nom, "brief": brief}; continue
        if l.startswith("=="):
            f = [x.strip() for x in l[2:].split("|")]
            scene = dict(titre=f[0], plaque=f[1], lumiere=f[2], musique=f[3], vertical="vertical" in f[4:]); continue
        suite = l.startswith("+")
        f = l.lstrip("+ ").split("|")
        if len(f) not in (5, 6) or scene is None:
            sys.exit(f"{path.name} ligne {no} : 5 champs (ou 6 avec un code de décor) sous une scène « == » attendus")
        blocs.append(dict(scene, suite=suite, duree=int(f[0]), camera=f[1], action=f[2], dialogue=f[3], sfx=f[4],
                          plaque=(f[5].strip() if len(f) == 6 else scene["plaque"]), plaque_de_scene=scene["plaque"]))
    return titre, cible, musiques, blocs

def construire_plans(ep):
    titre, cible, musiques, bruts = lire_decoupage(RACINE / f"production/ep{ep:02d}/decoupage.txt")
    blocs, t = [], 0
    for n, b in enumerate(bruts, 1):
        dur, action = b["duree"], b["action"]
        ou = f"EP{ep:02d} bloc {n}"
        els, inconnus = composition.elements_de(action)
        if inconnus:
            sys.exit(f"{ou} : Element inconnu {inconnus}")
        if b["plaque"] not in LIEUX["plaques"]:
            sys.exit(f"{ou} : décor inconnu {b['plaque']}")
        if b["lumiere"] not in LIEUX["lumieres"]:
            sys.exit(f"{ou} : lumière « {b['lumiere']} » absente de canon/lieux.json")
        repliques = []
        for part in filter(None, b["dialogue"].split(" ~ ")):
            qui, texte = part.split(":", 1)
            cale = re.fullmatch(r"(.+?)\s*@\s*(\d+(?:[.,]\d+)?)", qui.strip())
            x = dict(speaker=(cale.group(1) if cale else qui).strip(), text=texte.strip())
            if cale: x["cale_s"] = float(cale.group(2).replace(",", "."))
            repliques.append(x)
        if repliques:
            besoin = [max(1.4, 0.42 * len(x["text"].split()) + 0.6) for x in repliques]
            if repliques[0]["speaker"] == "CHANSON": besoin = [dur - 1.0]
            pause = 0.35
            k = min(1.0, (dur - 1.0 - pause * (len(besoin) - 1)) / sum(besoin))
            cur = t + 0.6
            for x, d in zip(repliques, besoin):
                if "cale_s" in x: cur = t + x["cale_s"]
                x["start"] = round(cur, 2); x["end"] = round(cur + d * k, 2); cur = x["end"] + pause
                x["intention"] = intention(action) if x["speaker"] == "TI-JACQUES" else ""
                if x["end"] > t + dur + 0.01:
                    sys.exit(f"{ou} : « {x['text']} » finit après le bloc ; avance son calage (LOCUTEUR@secondes)")
        c = composition.pieces(dur, b["camera"], action, b["plaque"], b["lumiere"],
                               [(x["speaker"], x["text"], round(x["start"] - t, 2)) for x in repliques])
        if b["suite"] and not blocs:
            sys.exit(f"{ou} : « + » sur le premier bloc, il n'a rien à continuer")
        blocs.append(dict(
            id=f"EP{ep:02d}_{n:03d}", scene=b["titre"], debut=tc(t), fin=tc(t + dur), debut_s=t, duree_s=dur,
            decor_id=b["plaque"], decor=LIEUX["plaques"][b["plaque"]]["nom"],
            decor_de_la_scene=LIEUX["plaques"][bruts[n - 1]["plaque_de_scene"]]["nom"], lumiere=b["lumiere"], camera=b["camera"],
            action=action, elements=els, accessoires=[a["element"] for a in c["accessoires"]],
            references=els + [a["element"] for a in c["accessoires"]] + [b["plaque"]],
            composition=c, prompt=composition.composer(c), dialogue=repliques,
            bruitages=b["sfx"], musique=b["musique"], musique_titre=musiques[b["musique"]]["titre"],
            image_de_debut=(blocs[-1]["id"] + " (dernière image)") if b["suite"] else None,
            audio_du_rendu="couper (voix, musique et bruitages se montent à part)"))
        t += dur
    verticaux = []
    for bl, b in zip(blocs, bruts):
        if b["vertical"]:
            if verticaux and verticaux[-1]["nom"] == bl["scene"]:
                verticaux[-1]["duree_s"] = min(60, verticaux[-1]["duree_s"] + bl["duree_s"])
            else:
                verticaux.append(dict(nom=bl["scene"], debut_s=bl["debut_s"], duree_s=min(60, bl["duree_s"])))
    codes = sorted({b["decor_id"] for b in blocs})
    return dict(episode=ep, titre=titre, duree_s=t, duree_cible_s=cible, blocs_total=len(blocs),
                decors={c: LIEUX["plaques"][c] for c in codes}, musiques=musiques,
                extraits_verticaux=verticaux, blocs=blocs)

def decalages(ep, plans):
    """Les plans déjà rendus que ce découpage ferait changer de bloc (constat V-08 de docs/phase0_audit.md) : une
    coupe, une insertion, un retrait ou un échange décale les identifiants, et la ligne « EP01_004 ; rendu ; CONFORME »
    désignerait un autre plan. L'ordre d'avant se lit dans plans.json, celui d'après dans le découpage. Un bloc
    reformulé à sa place (action, caméra, durée, réplique) n'est pas décalé."""
    d = RACINE / f"production/ep{ep:02d}"
    if not (d / "registre.csv").is_file():
        return []
    rendus = collections.OrderedDict()
    for r in ouvrir(d / "registre.csv")[0]:
        if (r.get("fichier") or "").strip() and r["fichier"].strip() not in rendus.setdefault(r["bloc"], []):
            rendus[r["bloc"]].append(r["fichier"].strip())
    if not rendus:
        return []
    try:
        anciens = json.loads((d / "plans.json").read_text(encoding="utf-8"))["blocs"]
    except (OSError, ValueError, KeyError):
        sys.stderr.write(f"ATTENTION : production/ep{ep:02d}/plans.json est absent ou illisible alors que le registre porte "
                         "des rendus : l'ordre d'avant n'est pas connu, un décalage des blocs n'a pas pu être contrôlé. "
                         "Lance « python outils/verif.py » et relis les lignes rendues.\n")
        return []
    nouveaux = plans["blocs"]
    contenu = lambda b: json.dumps([b["scene"], b["duree_s"], b["camera"], b["action"], b["bruitages"],
                                    [(l["speaker"], l["text"]) for l in b["dialogue"]]], ensure_ascii=False)
    devient = {}                            # rang d'avant -> rang d'après du même bloc ; None : retiré ou recoupé
    aligne = difflib.SequenceMatcher(None, [contenu(b) for b in anciens], [contenu(b) for b in nouveaux], autojunk=False)
    for _, i1, i2, j1, j2 in aligne.get_opcodes():
        for k in range(i2 - i1):            # « replace » de même longueur : blocs reformulés à leur place
            devient[i1 + k] = j1 + k if i2 - i1 == j2 - j1 else None
    touches = []
    for i, b in enumerate(anciens):
        j = devient.get(i)
        if b["id"] in rendus and j != i and i < len(nouveaux):
            touches.append(f"{b['id']} ({', '.join(rendus[b['id']])}) : "
                           + (f"ce plan deviendrait {nouveaux[j]['id']}" if j is not None else "ce plan est retiré ou recoupé")
                           + f", et {b['id']} désignerait « {nouveaux[i]['action'][:60]}… »")
    return touches

def registre(ep, plans):
    """À appeler sous `verrou()` : relit le registre, garde chaque ligne qui porte un fichier, récrit d'un coup."""
    chemin = RACINE / f"production/ep{ep:02d}/registre.csv"
    anciens = collections.OrderedDict()
    if chemin.is_file():
        for r in ouvrir(chemin)[0]:
            anciens.setdefault(r["bloc"], []).append(r)
    lignes = []
    for b in plans["blocs"]:
        a_jour = dict(scene=b["scene"], duree_s=b["duree_s"], elements=" ".join("@" + e for e in b["elements"]),
                      references=" ".join(b["references"]), decor=b["decor_id"], prompt_exact=b["prompt"], image_debut=b["image_de_debut"] or "")
        if b["id"] in anciens:
            for r in anciens.pop(b["id"]):
                if not r.get("fichier", "").strip():
                    r.update(a_jour)
                lignes.append(r)
        else:
            lignes.append(dict(a_jour, bloc=b["id"], verdict="non rendu"))
    for reste in anciens.values():          # bloc retiré du découpage : l'historique rendu est gardé
        lignes += [r for r in reste if r.get("fichier", "").strip()]
    enregistrer(chemin, [{c: r.get(c) or "" for c in COLONNES} for r in lignes], COLONNES)

def episode(ep):
    d = f"production/ep{ep:02d}"
    plans = construire_plans(ep)
    touches = decalages(ep, plans)
    if touches:
        sys.exit(f"REFUSÉ : ce découpage change le nombre ou l'ordre des blocs de l'épisode {ep}, et des plans déjà rendus "
                 "changeraient de bloc sans que personne les ait revus :\n  " + "\n  ".join(touches)
                 + "\nRien n'est régénéré. Que faire :\n"
                 "  1. Reformuler sans décaler : changer l'action, la caméra, la durée ou une réplique d'un bloc reste "
                 "permis, à nombre et ordre de blocs égaux.\n"
                 "  2. Couper, insérer ou retirer un bloc après le dernier bloc rendu, ou avant d'avoir rendu la suite.\n"
                 "  3. Si le décalage est voulu, c'est une décision de Kamil (une signature suit son plan, pas son numéro) : "
                 f"il reporte lui-même, dans {d}/registre.csv, le nouvel identifiant de chaque ligne rendue citée (colonne "
                 f"« bloc »), supprime {d}/plans.json (qui garde l'ancien ordre), puis relance construire.py et verif.py.")
    ecrire(f"{d}/plans.json", json.dumps(plans, ensure_ascii=False, indent=1))
    try:
        with verrou():
            registre(ep, plans)
    except Verrouille as e:
        sys.exit(f"registre de l'épisode {ep} non régénéré : {e}")
    blocs = plans["blocs"]

    srt, n = [], 0
    for b in blocs:
        for l in b["dialogue"]:
            n += 1
            texte = l["text"]
            if l["speaker"] == "CHANSON": texte = f"♪ {texte} ♪"
            elif b["elements"] and not any(l["speaker"] in PAR_ELEMENT[e]["repliques"] for e in b["elements"]):
                texte = f"(voix hors champ) {texte}"
            srt.append(f"{n}\n{tc(l['start'], True)} --> {tc(l['end'], True)}\n{texte}\n")
    ecrire(f"{d}/sous-titres_fr.srt", "\n".join(srt))

    voix = {nom: p for p in PERSOS for nom in p["repliques"]}
    par = collections.OrderedDict()
    for b in blocs:
        for i, l in enumerate(b["dialogue"], 1):
            par.setdefault(l["speaker"], []).append((b, i, l))
    for qui, items in par.items():
        if qui != "CHANSON" and qui not in voix:
            sys.exit(f"EP{ep:02d} : locuteur « {qui} » absent de canon/personnages.json")
        direction = voix[qui]["voix_fr"] if qui in voix else "Chanteurs sous contrat ; paroles dans canon/chanson.md."
        o = [f"# Feuille d'enregistrement — {qui} — EP{ep:02d}", "", f"**Direction** : {direction}",
             "Format : WAV 48 kHz 24 bits mono, pièce calme, 3 prises par réplique, nom de fichier imposé.", "",
             "| Fichier à rendre | Début | Durée max | Réplique | Intention | À l'image (description de travail) |",
             "|---|---|---|---|---|---|"]
        for b, i, l in items:
            o.append(f"| {b['id']}_L{i}.wav | {tc(l['start'])} | {l['end'] - l['start']:.1f} s | {l['text']} | {l.get('intention', '')} | {b['action']} |")
        ecrire(f"{d}/feuilles_voix/{qui}.md", "\n".join(o))

    ecrire_csv(f"{d}/liste_bruitages.csv", ["fichier", "debut", "duree_s", "bruitages", "ambiance_decor"],
               [[b["id"] + ".wav", b["debut"], b["duree_s"], b["bruitages"], b["decor"]] for b in blocs])
    spans = collections.OrderedDict()
    for b in blocs:
        s = spans.setdefault(b["musique"], [b["debut_s"], 0]); s[1] += b["duree_s"]
    ecrire_csv(f"{d}/musique_a_composer.csv", ["fichier", "titre", "debut", "duree_s", "brief"],
               [[k + ".wav", plans["musiques"][k]["titre"], tc(v[0]), v[1], plans["musiques"][k]["brief"]] for k, v in spans.items()])

    if not (RACINE / f"{d}/droits.csv").is_file():
        droits = [[f"voix/{q}", "voix", "", "cession écrite", "monde", "", "TV, streaming, web, réseaux", "", "à obtenir"] for q in par]
        droits += [[f"musique/{k}.wav", "musique", "", "cession ou licence écrite", "monde", "", "TV, streaming, web, réseaux", "", "à obtenir"] for k in spans]
        droits += [["sfx/", "bruitages", "", "banque sous licence", "monde", "", "TV, streaming, web, réseaux", "", "à obtenir"],
                   ["images et vidéos générées", "vidéo", "", "conditions de l'outil en vigueur", "", "", "", "copie datée des conditions", "à archiver"],
                   ["polices des titres", "police", "", "licence", "", "", "", "", "à obtenir"],
                   ["dessins des personnages", "dessin", "", "titularité", "", "", "", "", "à documenter"]]
        ecrire_csv(f"{d}/droits.csv", ["fichier", "type", "auteur", "licence_ou_cession", "territoires", "duree", "supports", "preuve", "statut"], droits)

    o = [f"# EP{ep:02d} — {plans['titre']} — script découpé ({tc(plans['duree_s'])}, {len(blocs)} blocs)", ""]
    scene = None
    for b in blocs:
        if b["scene"] != scene:
            scene = b["scene"]
            o += [f"## {scene}", f"*Décor : {b['decor_de_la_scene']} · {b['lumiere']} · musique : {b['musique_titre']}*", ""]
        ailleurs = f" · décor : {b['decor']}" if b["decor"] != b["decor_de_la_scene"] else ""
        o.append(f"**{b['id']}** · {b['debut']} · {b['duree_s']} s · {b['camera']}{ailleurs}  ")
        o.append(f"{b['action']}  ")
        o.append(f"*Son : {b['bruitages']}*")
        for l in b["dialogue"]:
            o.append(f"> **{l['speaker']}**{' (' + l['intention'] + ')' if l.get('intention') else ''} : {l['text']}")
        o.append("")
    ecrire(f"{d}/script.md", "\n".join(o))
    publication(ep, plans)

    interdits = sum(1 for b in blocs if re.search(INTERDITS, b["prompt"], re.I))
    mots = sum(len([w for w in l["text"].split() if re.search(r"\w", w)]) for b in blocs for l in b["dialogue"])
    print(f"EP{ep:02d} : {len(blocs)} blocs, {plans['duree_s']} s (cible {plans['duree_cible_s']}), {mots} mots, "
          f"prompts à corriger : {interdits}")
    return plans

# ---------- publication ----------
def publication(ep, plans):
    r = next(x for x in episodes() if int(x["Ep_Num"]) == ep)
    s = FICHES[str(ep)]
    chapitres, vus = [], set()
    for b in plans["blocs"]:
        if b["scene"] not in vus:
            vus.add(b["scene"]); nom = re.sub(r"^\d+\.\s*", "", b["scene"])
            chapitres.append(f"{b['debut']} {nom}")
    heros = [PAR_ELEMENT[e] for e in ("Dodoli", "TiJacques")]
    o = [f"# Publication EP{ep:02d} — {plans['titre']}", "",
         "Brouillon à relire. Rien ne se publie tant que `python outils/verif.py --publication` refuse.", "",
         "## YouTube", f"**Titre** : Dodoli | {plans['titre']} (épisode {ep}) | Dessin animé de La Réunion", "",
         "**Description** :", "```",
         f"{r['enjeu_v2']}.", "",
         f"Dans cet épisode : {s['objectif'][0].lower() + s['objectif'][1:]}.",
         f"Le savais-tu ? {s['fait']}.",
         f"Avec les grands : {s['securite'][0].lower() + s['securite'][1:]}.", "",
         "Dodoli, le petit dodo de l'île Bourbon : une série pour les 4 à 9 ans.",
         "Images réalisées avec une IA générative, sous direction artistique humaine.", "",
         "Chapitres :"] + chapitres + ["```", "",
         "**Public** : « Oui, conçue pour les enfants » (commentaires et publicité personnalisée coupés par YouTube).",
         "**Catégorie** : Film et animation. **Langue** : français. **Sous-titres** : `sous-titres_fr.srt` (à recaler sur le montage).",
         "**Contenu modifié ou synthétique** : animation manifestement irréelle ; vérifier la règle en vigueur avant la mise en ligne.", "",
         "## Vignette (2 propositions, 1280×720)",
         f"A. Close-up of @Dodoli ({heros[0]['descripteur_en']}) with a big surprised smile, @TiJacques peeking behind, golden egg, "
         f"sea of clouds. {SERIE['style_prompt']} {SERIE['consigne_fin']} Empty space on the left for the title.",
         f"B. @TiJacques holding the golden egg on the Roche Ecrite ledge, sunrise. {SERIE['style_prompt']} "
         f"{SERIE['consigne_fin']} Empty space on top for the title." if ep == 1 else
         f"B. Wide view of the episode set with the two friends small in the frame. {SERIE['style_prompt']}",
         "Le titre se compose ensuite dans un logiciel, avec une police sous licence.", "",
         "## Réseaux verticaux",
         "Extraits produits par `outils/montage.py --verticaux`, légende courte, mention « image générée avec une IA ».", "",
         "## Accessibilité", "Sous-titres pour sourds (bruits et locuteurs) ; audiodescription à commander pour un diffuseur.", ""]
    ecrire(f"production/ep{ep:02d}/publication.md", "\n".join(o))

# ---------- documents ----------
def fiche_md(r):
    s = FICHES[r["Ep_Num"]]
    return "\n".join([
        f"### {r['Ep_Num']}. {r['Titre']}  (saison {r['Saison']})",
        f"**Personnages** : {r['Personnages_Cles'].replace(';', ', ')} · **Décor** : {r['Decor_Principal']} · **Ton** : {r['Tone']}",
        f"**Objectif visible** : {s['objectif']}.", "",
        "| Temps | Ce qu'on voit |", "|---|---|",
        f"| 0:00–0:45 | {s['accroche']} |", "| 0:45–1:30 | Générique chanté |",
        f"| 1:30–6:00 | Premier essai raté : {s['essai']} |",
        f"| 6:00–12:00 | Exploration et pause contemplative : {s['respiration']} |",
        f"| 12:00–17:00 | Idée du héros : {s['idee']} |",
        f"| 17:00–19:00 | {s['resolution']} |", f"| 19:00–20:00 | {s['gag']} |", "",
        f"**Jeu avec le public** : {s['jeu']}. **Fait vrai glissé** : {s['fait']}. **Sécurité montrée** : {s['securite']}.", ""])

def origine(rel):
    p = RACINE / "archive_origine" / rel
    return json.loads(p.read_text(encoding="utf-8"))["content"] if p.is_file() else None

def dossiers():
    par_cle = {p["cle"]: p for p in PERSOS}
    decor_serie = {v["nom"]: (k, v) for k, v in LIEUX["plaques"].items() if k.startswith("D")}
    for r in episodes():
        n = int(r["Ep_Num"])
        o = [f"# EP{n:02d} — {r['Titre']}", "", "## Liste maîtresse (origine)",
             f"- Synopsis : {r['Synopsis_Court']}", f"- Enjeu réécrit : {r['enjeu_v2']}", f"- Moment waouh : {r['moment_waouh']}",
             f"- Thème : {r['Theme_Principal']} · Ton : {r['Tone']} · Durée : {r['Durée_Min']} min",
             f"- Notes : {r['Notes_Production'] or '—'}", "", "## Fiche détaillée (réécriture proposée, à faire signer par un auteur)",
             fiche_md(r), "## Elements à charger"]
        for x in (y.strip() for y in r["Personnages_Cles"].split(";")):
            hits = [x] if x in par_cle else [k for k in par_cle if k.startswith(x)]
            o.append(f"- {x} : " + (f"@{par_cle[hits[0]]['element']} — {par_cle[hits[0]]['descripteur_en']}" if hits
                                    else "groupe ou figurants : choisir les Elements au découpage"))
        code, lieu = decor_serie[r["Decor_Principal"]]
        o += ["", f"## Décor : {r['Decor_Principal']} (code {code})", lieu["en"], ""]
        da = origine(f"contenu/direction_art/ep{n:02d}.json")
        if isinstance(da, dict):
            o += ["## Direction artistique (dépôt d'origine)", da.get("visual_brief", "")]
            if str(n) in PALETTES:
                o.append(f"- Palette ramenée à la charte : {PALETTES[str(n)]['palette']} ({PALETTES[str(n)]['motif']})")
            o += [f"- Ambiance : {', '.join(da.get('mood_keywords', []))}", ""]
        sb = origine(f"storyboards/ep{n:02d}.json")
        if sb:
            plans_ = sum(len(s.get("shots", [])) for s in sb["scenes"])
            secs = sum(x.get("duration_sec", 0) for s in sb["scenes"] for x in s.get("shots", []))
            o.append(f"## Matière du dépôt d'origine : {len(sb['scenes'])} scènes, {plans_} plans, {tc(secs)}")
            o.append("Source d'inspiration pour le découpage. Elle ne fait pas foi contre le canon et peut contenir des erreurs.")
            par_d, par_s = collections.defaultdict(list), {}
            for p_ in (origine(f"contenu/dialogue/ep{n:02d}.json") or {}).get("passes", []): par_d[p_.get("scene_id")].append(p_)
            for s in (origine(f"contenu/sound_design/ep{n:02d}.json") or {}).get("scenes", []): par_s[s.get("scene_id")] = s
            for s in sb["scenes"]:
                sid = s.get("scene_id")
                o += [f"### {sid} — {s.get('scene_heading', '')}", s.get("description", "")]
                for p_ in par_d.get(sid, []):
                    o.append(f"- **{p_.get('actor')}** : {' / '.join(p_.get('lines', []))}  *({p_.get('tone', '')})*")
                if sid in par_s:
                    x = par_s[sid]; m = x.get("music_cue") or {}
                    o.append(f"- Son : {x.get('ambiance', '')} · bruitages : {', '.join(x.get('sfx', []))} · musique : "
                             f"{', '.join(m.get('instruments', []))} ({m.get('tone', '')})")
                o.append("")
        cs = origine(f"contenu/casting/ep{n:02d}.json")
        if isinstance(cs, dict):
            o.append("## Casting (notes du dépôt d'origine)")
            o += [f"- **{x.get('character')}** : {x.get('voice_type', '')}. {x.get('direction_notes', '')}" for x in cs.get("roles", [])]
        script = origine(f"contenu/script/ep{n:02d}.json")
        if isinstance(script, str):
            o += ["", "## Script d'origine (texte du dépôt, non modifié)", "```", script, "```"]
        ecrire(f"episodes/EP{n:02d}.md", "\n".join(o))
    print("72 dossiers d'épisodes écrits.")

def canon_md():
    s = SERIE
    o = ["# Dodoli — Canon complet", "", "Fichier généré : modifier les JSON de `canon/`, puis `python outils/construire.py`.", "",
         "## 1. La série", f"- **Titre** : {s['titre']}", f"- **Format** : {s['format']}", f"- **Mission** : {s['mission']}",
         "- **Règles d'or** :"] + [f"  {i}. {g}" for i, g in enumerate(s["regles_d_or"], 1)]
    o += [f"- **Dialogues** : {s['dialogues']}", f"- **Rythme** : {s['rythme']}", "", "## 2. Saisons et palettes"]
    o += [f"- {x}" for x in s["saisons"]]
    o += ["", "## 3. Style et charte de rendu", f"- Ligne de style des prompts : « {s['style_prompt']} »", f"- {s['charte']}",
          f"- Formule d'origine (F7) : « {s['style_d_origine']['formule_F7']} »", f"- {s['style_d_origine']['ce_que_la_campagne_a_mesure']}",
          f"- {s['style_d_origine']['pourquoi_les_noms_sont_retires']}", "", "## 4. Identité sonore"] + [f"- {x}" for x in s["son"]]
    o += ["", "## 5. Personnages"]
    cat = None
    for p in PERSOS:
        if p["categorie"] != cat:
            cat = p["categorie"]; o.append(f"\n### Personnages {cat}s")
        o += [f"#### {p['cle']} — @{p['element']}"]
        for lib, k in (("Rôle", "role"), ("Traits", "traits"), ("Âge", "age"), ("Force", "force"), ("Faiblesse", "faiblesse"),
                       ("Arc", "arc"), ("Signature", "signature"), ("Histoire", "backstory"), ("Voix", "voix_fr"),
                       ("Taille (proposition, Dodoli = 1)", "taille_relative"), ("Palette", "palette"),
                       ("Descripteur", "descripteur_en"), ("Façon de bouger", "mouvement"), ("Poses clés", "poses"),
                       ("Épisodes", "episodes")):
            v = p.get(k)
            if v:
                if isinstance(v, list): v = ", ".join(str(x) for x in v)
                o.append(f"- **{lib}** : {v}")
    o += ["", "## 6. Le monde", "Matière de la bible du monde. Avant d'en reprendre une phrase dans un découpage, la passer au "
          "lexique du moteur (`canon/serie.json`) : `outils/verif.py` bloque les mots lus de travers."]
    n = 0
    for fp in sorted((RACINE / "canon/monde").glob("*.json")):
        d = json.loads(fp.read_text(encoding="utf-8"))
        o.append(f"\n### {d.get('title', fp.stem)}")
        for e in d["entries"]:
            n += 1; o.append(f"- **{e['name']}** : {e['prompt_block']}")
    o += ["", f"({n} entrées)", "", "## 7. Décors"]
    for k, v in LIEUX["plaques"].items():
        ep = f" (ép. {', '.join(v['episodes'])})" if v.get("episodes") else " (pilote)"
        o.append(f"- **{k} — {v['nom']}**{ep} : {v['en']}")
    o += ["", (RACINE / "canon/ecarts.md").read_text(encoding="utf-8")]
    ecrire("canon/CANON.md", "\n".join(o))

def scenarios_md(plans1):
    o = [(RACINE / "canon/bible_narrative.md").read_text(encoding="utf-8"), "", (RACINE / "canon/chanson.md").read_text(encoding="utf-8"),
         "", "## Les 72 épisodes, fiche par fiche", ""]
    saison = None
    for r in episodes():
        if r["Saison"] != saison:
            saison = r["Saison"]; o += [f"## Saison {saison} — {SERIE['titres_saisons'][saison]}", ""]
        o.append(fiche_md(r))
    o += [(RACINE / "production/ep01/script.md").read_text(encoding="utf-8")]
    ecrire("docs/scenarios.md", "\n".join(o))

def elements():
    style = SERIE["style_prompt"]
    def planche(p):
        """Un duo (effectif 2 : Choka et Agave) reste un duo : deux personnages, chacun sa tête (constat C-08)."""
        duo = p.get("effectif") == 2
        return (f"Character model sheet of {'two characters' if duo else 'one character'}: {p['descripteur_en']}. "
                "Four full-body views side by side (front, three-quarter, side, back) and a row of four expressions "
                f"(joy, surprise, fear, calm). Whole body in every view. Plain light grey background, even soft front light. {style} "
                + ("Both characters appear together in every view, and each keeps its own head colour in every view. " if duo
                   else "Every view shows the same single design. ")
                + f"{p.get('consigne_planche', '')} Clean unmarked sheet.").replace("  ", " ")
    el = [dict(element=p["element"], nom=p["cle"], type="personnage", taille_relative=p["taille_relative"],
               descripteur=p["descripteur_en"], prompt_planche=planche(p))
          for p in PERSOS]
    el += [dict(element=a["element"], nom=a["element"], type="accessoire",
                prompt_planche=f"Prop reference sheet: {a['descripteur_en']}. Three views side by side on a plain light grey background, even soft front light. {style} Clean unmarked sheet.")
           for a in ACCESSOIRES]
    el += [dict(element=k, nom=v["nom"], type="decor",
                prompt_planche=f"Uninhabited landscape, wide establishing view: {v['en']}. Clear even daylight. {style} {SERIE['consigne_fin']}")
           for k, v in LIEUX["plaques"].items()]
    ecrire("production/elements/elements.json", json.dumps(el, ensure_ascii=False, indent=1))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", type=int)
    a = ap.parse_args()
    if a.episode:
        episode(a.episode); return
    decoupes = sorted(int(p.parent.name[2:]) for p in (RACINE / "production").glob("ep*/decoupage.txt"))
    plans = {n: episode(n) for n in decoupes}
    elements(); dossiers(); canon_md(); scenarios_md(plans.get(1))

if __name__ == "__main__":
    main()
