#!/usr/bin/env python3
"""Contrôle du canon et de la production. Lecture seule.

  python outils/verif.py                 état général (code 0 = rien de bloquant)
  python outils/verif.py --cadence       code 1 si un envoi (plan, image clé, planche) est sans résultat, ou si un
                                         rendu attend un regard
  python outils/verif.py --publication   code 1 tant que quelque chose interdit de publier : un rendu ou une image sans
                                         crédits notés, un montage final absent, illisible ou hors durée (ffprobe)
Option : --episode N
Le prompt contrôlé (longueur, mots interdits) est celui qui part : composé avec les images que rendu.py joindrait.
"""
import argparse, csv, json, re, shutil, subprocess, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
import composition

getattr(sys.stdout, "reconfigure", lambda **k: None)(errors="replace")   # console Windows
RACINE = Path(__file__).resolve().parent.parent
IMAGES = (".png", ".jpg", ".jpeg", ".webp")
PLANCHES = RACINE / "production/elements/planches"
JOURNAL_PLANCHES = PLANCHES / "essais/journal.csv"       # les planches payées ; les images clés : production/epNN/images_cles.csv
VERDICTS = {"non rendu", "CONFORME", "NON_CONFORME", "NON_MESURE", ""}
PAS_UN_HUMAIN = r"claude|gpt|gemini|agent|assistant|\bia\b|\bai\b|robot|auto|test"
RIEN_A_REDIRE = "rien à redire"
# Colonne « suivi » du registre : où en est un envoi payant. La ligne est écrite AVANT l'envoi (rendu.py lancer).
ATTENDU = "envoyé, résultat attendu"         # parti, rien de rangé : porte fermée, prise comptée
RECU = "reçu"                                # téléchargé en entier et mesuré
ABANDONNE = "abandonné"                      # rejet nommé d'un envoi sans résultat ; la facturation reste à vérifier

def _interdits():
    """Ce qu'un prompt ne doit pas contenir. Une seule source, le canon : négations et comparaisons (« like a
    net », « as a blanket » : elles font apparaître la chose nommée), marques (l'outil les rejette), mots qui
    font écrire du texte dans l'image, mots qu'un moteur lit de travers."""
    serie = json.loads((RACINE / "canon/serie.json").read_text(encoding="utf-8"))
    mots = (["no", "not", "never", "without", "like an?", "as an?"] + serie["noms_proscrits"]
            + serie["ecritures_proscrites"]["motifs"] + [x["motif"] for x in serie["lexique_du_moteur"]])
    return r"\b(" + "|".join(mots) + r")\b"

INTERDITS = _interdits()
# La ligne de caméra ne dit que le cadre et son mouvement : une lumière ou un second cadrage s'y glissent sans bruit.
CAMERA_LUMIERE = r"\b(light|lit|golden hour|sunset|sunrise|dawn|dusk|night|moon\w*|silhouettes?|shadows?)\b"
CAMERA_MOUVEMENT = r"\b(pan|tilt|push|pull|track\w*|crane|orbit|drift|zoom|dolly)"
CAMERA_ENCHAINEMENT = r"\bthen\b|\bto (?:an? )?(?:extreme|medium|wide|close)\b"

# Vocabulaire fermé de la ligne de caméra : cadres, angles, mouvements et leurs liaisons. Il vient des lignes du
# pilote (moins celles qui portaient une action, un sujet ou un lieu : constat EP01_011-a), plus les contraires des
# directions qui s'y trouvent (right, down, high, in, out). Un mot absent d'ici appartient à la ligne d'action.
CAMERA_MOTS = set("""shot view close-up two-shot macro medium wide extreme far huge static
    low high angle eye level overhead top-down aerial side faces close looking
    slow fast gentle handheld feel pan tilt push push-in pull pull-back back tracking track crane orbit drift zoom dolly
    up down left right in out to a then""".split())

def camera_fautive(camera):
    """Ce qu'une ligne de caméra ne doit pas porter, ou None."""
    if re.search(CAMERA_LUMIERE, camera, re.I):
        return "la lumière s'écrit dans l'en-tête de scène, une seule par plan"
    if re.search(r"\binserts?\b", camera, re.I) or (re.search(CAMERA_ENCHAINEMENT, camera, re.I)
                                                    and not re.search(CAMERA_MOUVEMENT, camera, re.I)):
        return "un seul cadrage par bloc (un mouvement se nomme : pan, tilt, pull back ; un second cadrage = un autre bloc)"
    mots = [m for m in re.split(r"[\s,]+", camera.lower().strip()) if m]
    en_trop = next((" ".join(mots[i:]) for i, m in enumerate(mots) if m not in CAMERA_MOTS), None)
    if en_trop:
        return (f"la ligne de caméra ne dit que le cadre et son mouvement ; « {en_trop} » (action, sujet ou lieu) "
                "s'écrit dans la ligne d'action (mots admis : CAMERA_MOTS, outils/verif.py)")
    return None

def image_de(element, persos):
    """Planche adoptée par Kamil en premier, sinon l'image officielle du personnage."""
    for ext in IMAGES:
        p = PLANCHES / (element + ext)
        if p.is_file():
            return p
    ref = persos.get(element, {}).get("image_reference")
    return RACINE / ref if ref and (RACINE / ref).is_file() else None

def images_du_plan(b, persos, depart=False, sans=()):
    """([(élément, image)] jointes à l'envoi de ce bloc, dans l'ordre où elles partent ; éléments sans image).
    Une seule règle, pour l'envoi (rendu.py) et pour le contrôle du prompt tel qu'il part (ci-dessous)."""
    refs, manquantes = [], []
    for el in b["references"]:
        if el not in sans:
            img = image_de(el, persos)
            refs.append((el, img)) if img else manquantes.append(el)
    style = image_de("STYLE", {})
    if style and not depart:
        refs.append(("STYLE", style))
    return refs, manquantes

def prompt_qui_part(b, persos):
    """Le texte que « rendu.py lancer » enverrait aujourd'hui pour ce bloc, avec les images qu'il joindrait : c'est
    lui qui se mesure, pas le champ « prompt » de plans.json, composé sans image (constat EP01_007)."""
    depart = bool(b["image_de_debut"])
    return composition.composer(b["composition"], [el for el, _ in images_du_plan(b, persos, depart)[0]],
                                image_de_depart=depart)

def liste_montee(sortie, ep, scene):
    """Où « montage.py --scene … --a-verifier » écrit la liste exacte des fichiers montés, que « rendu.py noter
    --scene » relit avant d'accepter la signature de Kamil. `ep` : « EP01 »."""
    return Path(sortie) / (f"{ep}_A_VERIFIER_scene_" + re.sub(r"\W+", "_", scene).strip("_") + "_fichiers.json")

def lire(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))

def humain(nom):
    return bool(nom.strip()) and not re.search(PAS_UN_HUMAIN, nom, re.I)

def lot(ep_dir):
    """Les blocs que Kamil a signés en lot (production/epNN/lots.csv). Hors d'un lot, un rendu à la fois."""
    fichier = Path(ep_dir) / "lots.csv"
    if not fichier.is_file():
        return set()
    return {b for r in lire(fichier) if humain(r.get("par", "")) for b in r.get("blocs", "").split()}

def regard(r):
    """Un regard sur un rendu : l'acte signé d'une personne, ou un défaut nommé (par quiconque).
    « Pas mesuré » écrit par un agent n'est pas un regard : il n'ouvre rien et ne retire rien."""
    v = r.get("verdict", "").strip()
    if v == "NON_CONFORME" and r.get("cause_du_rejet", "").strip():
        return True
    return v in ("CONFORME", "NON_CONFORME", "NON_MESURE") and humain(r.get("valide_par", ""))

def par_fichier(lignes):
    fichiers = {}
    for r in lignes:
        if r.get("fichier", "").strip():
            fichiers.setdefault((r["bloc"].strip(), r["fichier"].strip()), []).append(r)
    return fichiers

def etat(rs):
    """Où en est UN fichier rendu, d'après toutes ses lignes. Trois provenances, jamais confondues :
    la machine (contrôles sans modèle), l'agent (il a regardé et n'a rien à redire), la main de Kamil."""
    dernier = lambda champ: next((r[champ].strip() for r in reversed(rs) if r.get(champ, "").strip()), "")
    regards = [r for r in rs if regard(r)]
    fin = regards[-1]["verdict"].strip() if regards else ""
    machine = dernier("machine") == "ok"
    return dict(vu=bool(regards), rejete=fin == "NON_CONFORME",
                machine=machine,
                agent=machine and dernier("agent").startswith(RIEN_A_REDIRE) and fin != "NON_CONFORME",
                main=fin == "CONFORME" and humain(regards[-1]["valide_par"]))

def images(journal):
    """Les lignes d'un journal d'images payées (vide s'il n'existe pas)."""
    return lire(journal) if Path(journal).is_file() else []

def images_en_cours(dossiers):
    """Images (clés des épisodes, planches) dont l'envoi payant n'a pas de résultat rangé."""
    return [r["fichier"] for j in [d / "images_cles.csv" for d in dossiers] + [JOURNAL_PLANCHES]
            for r in images(j) if (r.get("suivi") or "").startswith(ATTENDU)]

def en_cours(lignes):
    """Blocs dont un envoi payant n'a pas de résultat rangé, et que personne n'a abandonné en nommant la cause."""
    return sorted({bloc for (bloc, _), rs in par_fichier(lignes).items()
                   if any((r.get("suivi") or "").startswith(ATTENDU) for r in rs) and not etat(rs)["vu"]})

def attente(lignes, signes=()):
    """Blocs dont un fichier rendu attend encore un regard, ou dont l'envoi n'a pas encore de résultat : rien
    d'autre ne part avant. Dans un lot signé par Kamil, la validation de l'agent suffit pour avancer ; ailleurs,
    non. Un envoi sans résultat ne s'ouvre jamais par un lot."""
    ouverts = set(en_cours(lignes))
    return sorted({bloc for (bloc, _), rs in par_fichier(lignes).items()
                   if not etat(rs)["vu"] and not (bloc in signes and etat(rs)["agent"] and bloc not in ouverts)})

def porte(tous=None):
    """(envois sans résultat : blocs, images clés et planches ; blocs qui attendent un regard), sur tous les épisodes :
    la porte « un rendu à la fois »."""
    sans_resultat, a_regarder = [], []
    tous = tous if tous is not None else sorted(p.parent for p in (RACINE / "production").glob("ep*/registre.csv"))
    for d in tous:
        lignes = lire(d / "registre.csv")
        ouverts = en_cours(lignes)
        sans_resultat += ouverts
        a_regarder += [b for b in attente(lignes, lot(d)) if b not in ouverts]
    return sans_resultat + images_en_cours(tous), a_regarder

def porte_fermee(tous=None):
    """La phrase qui dit pourquoi rien ne part, ou None si la porte est ouverte."""
    sans_resultat, a_regarder = porte(tous)
    raisons = []
    if sans_resultat:
        raisons.append(f"envoi sans résultat pour {', '.join(sans_resultat)} (« rendu.py reprendre » le retrouve "
                       "sans repayer ; s'il est perdu : « noter --bloc … ou --image … --verdict NON_CONFORME --cause … »)")
    if a_regarder:
        raisons.append(f"{', '.join(a_regarder)} attend(ent) un regard (« rendu.py noter »)")
    return "PORTE FERMÉE : " + " ; ".join(raisons) + ". Aucun nouvel envoi avant." if raisons else None

def valides(lignes):
    """bloc -> fichier vérifié à la main. Le dernier regard porté sur un fichier fait foi."""
    return {bloc: fichier for (bloc, fichier), rs in par_fichier(lignes).items() if etat(rs)["main"]}

def retenus(lignes, signes=()):
    """bloc -> fichier à monter pour une vérification : celui que Kamil a vérifié, sinon celui que l'agent
    a validé dans un lot signé."""
    choix = {}
    for (bloc, fichier), rs in par_fichier(lignes).items():
        e = etat(rs)
        if e["main"] or (bloc in signes and e["agent"] and bloc not in valides(lignes)):
            choix[bloc] = fichier
    return choix

def provenances(lignes):
    n = Counter()
    for niveau in ("machine", "agent", "main"):
        n[niveau] = len({bloc for (bloc, _), rs in par_fichier(lignes).items() if etat(rs)[niveau]})
    return n

def controler(ep_dir):
    errs = []
    plans = json.loads((ep_dir / "plans.json").read_text(encoding="utf-8"))
    serie = json.loads((RACINE / "canon/serie.json").read_text(encoding="utf-8"))
    persos = {p["element"]: p for p in json.loads((RACINE / "canon/personnages.json").read_text(encoding="utf-8"))}
    blocs, nom = plans["blocs"], ep_dir.name.upper()
    total = sum(b["duree_s"] for b in blocs)
    if total != plans["duree_cible_s"]: errs.append(f"{nom} : {total} s au lieu de {plans['duree_cible_s']} s")
    if len({b["id"] for b in blocs}) != len(blocs): errs.append(f"{nom} : identifiants en double")
    jamais = sorted(set(plans["musiques"]) - {b["musique"] for b in blocs})
    if jamais: errs.append(f"{nom} : musique déclarée mais jamais jouée {jamais}")
    lignes = []
    for b in blocs:
        if not 4 <= b["duree_s"] <= 30: errs.append(f"{b['id']} : durée {b['duree_s']} s hors 4–30")
        envoye = prompt_qui_part(b, persos)         # le texte tel qu'il part, images jointes comprises
        m = re.search(INTERDITS, envoye, re.I)
        if m: errs.append(f"{b['id']} : mot interdit dans le prompt envoyé « {m.group(0)} » (liste : canon/serie.json)")
        faute = camera_fautive(b["camera"])
        if faute: errs.append(f"{b['id']} : caméra « {b['camera']} » : {faute}")
        if len(envoye) > serie["prompt_max_caracteres"]:
            errs.append(f"{b['id']} : prompt envoyé de {len(envoye)} caractères (plafond {serie['prompt_max_caracteres']} ; "
                        "« rendu.py voir --bloc … » le montre)")
        errs += [f"{b['id']} : Element inconnu @{e}" for e in b["elements"] if e not in persos]
        for l in b["dialogue"]:
            lignes.append(l)
            if l["speaker"] != "CHANSON" and len([w for w in l["text"].split() if re.search(r"\w", w)]) > 10:
                errs.append(f"{b['id']} : plus de 10 mots « {l['text']} »")
    errs += [f"{nom} : répliques qui se chevauchent « {x['text']} » / « {y['text']} »"
             for x, y in zip(lignes, lignes[1:]) if y["start"] < x["end"]]

    reg = lire(ep_dir / "registre.csv")
    ids = {b["id"] for b in blocs}
    credits = 0.0
    for b in blocs:
        if not any(r["bloc"] == b["id"] for r in reg):
            errs.append(f"{b['id']} : sans ligne au registre (lance « python outils/construire.py »)")
    for i, r in enumerate(reg, 2):
        v, ou = r["verdict"].strip(), f"{nom} registre ligne {i}"
        if "suivi" not in r:
            errs.append(f"{nom} : registre sans les colonnes de l'envoi (lance « python outils/construire.py »)"); break
        if (r["suivi"] or "").startswith((ATTENDU, ABANDONNE)) and v == "CONFORME":
            errs.append(f"{ou} : CONFORME sur un envoi dont le résultat n'est pas arrivé (« rendu.py reprendre »)")
        if r["bloc"] not in ids and not r["fichier"].strip(): errs.append(f"{ou} : bloc inconnu {r['bloc']}")
        if v not in VERDICTS: errs.append(f"{ou} : verdict « {v} » (CONFORME, NON_CONFORME ou NON_MESURE)")
        if r["fichier"].strip() and not r["accord_utilisateur"].strip():
            errs.append(f"{ou} : rendu sans accord noté (colonne accord_utilisateur)")
        if v == "CONFORME":
            for col in ("fichier", "valide_par", "date", "modele"):
                if not r[col].strip(): errs.append(f"{ou} : CONFORME sans « {col} »")
            if r["valide_par"].strip() and not humain(r["valide_par"]):
                errs.append(f"{ou} : seul un humain peut écrire CONFORME (« {r['valide_par']} »)")
        if v == "NON_CONFORME" and not r["cause_du_rejet"].strip(): errs.append(f"{ou} : rejet sans cause")
        try: credits += float(r["credits"].replace(",", ".") or 0)
        except ValueError: errs.append(f"{ou} : crédits illisibles")
    durees = {b["id"]: b["duree_s"] for b in blocs}
    for (bloc, fichier), rs in par_fichier(reg).items():    # un bloc renuméroté ou recoupé après son rendu (constat V-08)
        rendu_pour = next((r["duree_s"].strip() for r in rs if (r.get("duree_s") or "").strip()), "")
        if bloc in durees and not etat(rs)["rejete"] and rendu_pour != str(durees[bloc]):
            errs.append(f"{bloc} : {fichier} a été rendu pour un bloc de {rendu_pour or '?'} s, le bloc qui porte cet "
                        f"identifiant en fait {durees[bloc]} s : le découpage a changé depuis. Rejette ce fichier "
                        "(« noter --verdict NON_CONFORME --cause … »), ou fais corriger le registre par Kamil.")
    cles = journal_d_images(ep_dir / "images_cles.csv", f"{nom} images_cles.csv", errs)
    if (ep_dir / "lots.csv").is_file():
        errs += [f"{nom} lots.csv : un lot se signe par une personne (« {r.get('par', '')} »)"
                 for r in lire(ep_dir / "lots.csv") if not humain(r.get("par", ""))]
    etats, ok = Counter(), valides(reg)
    for b in blocs:
        vs = [r["verdict"].strip() for r in reg if r["bloc"] == b["id"]]
        dernier = (vs[-1] or "sans verdict") if vs else "absent"
        etats["CONFORME" if b["id"] in ok else ("sans verdict valable" if dernier == "CONFORME" else dernier)] += 1
    droits = [r for r in lire(ep_dir / "droits.csv") if r["statut"].strip().lower() != "obtenu"]
    sans_credits = sum(1 for r in reg if r["fichier"].strip() and not r["credits"].strip()
                       and not any(x is not r and x["fichier"] == r["fichier"] and x["credits"].strip() for x in reg))
    return dict(nom=nom, blocs=blocs, total=total, lignes=len(lignes), etats=etats, credits=credits + cles["credits"],
                droits=droits, sans_credits=sans_credits, provenances=provenances(reg), attente=attente(reg, lot(ep_dir)),
                en_cours=en_cours(reg), cles=cles, cible=plans["duree_cible_s"], errs=errs)

def journal_d_images(journal, ou, errs):
    """Ce qu'un journal d'images payées doit au contrôle : nombre, crédits notés, images sans crédits, envois sans
    résultat. Une image suit les règles d'un rendu : accord noté, crédits lisibles, rejet avec sa cause."""
    lignes = [r for r in images(journal) if (r.get("fichier") or "").strip()]
    credits = 0.0
    for i, r in enumerate(lignes, 2):
        if not (r.get("accord_utilisateur") or "").strip():
            errs.append(f"{ou} ligne {i} : image sans accord noté (colonne accord_utilisateur)")
        v = (r.get("verdict") or "").strip()
        if v not in ("", "NON_CONFORME"):
            errs.append(f"{ou} ligne {i} : verdict « {v} » (une image se rejette, NON_CONFORME avec sa cause ; elle ne "
                        "se déclare pas bonne ici : Kamil adopte une planche en la copiant)")
        if v == "NON_CONFORME" and not (r.get("cause_du_rejet") or "").strip():
            errs.append(f"{ou} ligne {i} : rejet sans cause")
        try: credits += float((r.get("credits") or "").replace(",", ".") or 0)
        except ValueError: errs.append(f"{ou} ligne {i} : crédits illisibles")
    return dict(nombre=len(lignes), credits=credits,
                sans_credits=[r["fichier"] for r in lignes if not (r.get("credits") or "").strip()],
                en_cours=[r["fichier"] for r in lignes if (r.get("suivi") or "").startswith(ATTENDU)])

def duree_du_montage(fichier):
    """Durée d'un montage en secondes, lue par ffprobe ; None s'il est illisible."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(fichier)],
                           capture_output=True, text=True, timeout=300)
        return float(r.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        return None

def montage_final(sortie, nom, cible):
    """Ce qui, dans le montage final lui-même, interdit de publier (constat V-11) : absent, illisible, hors durée.
    Sans ffprobe, il n'est pas mesuré, et « pas mesuré » ne vaut pas « conforme »."""
    finals = [f for f in (sortie / f"{nom}_FR_{c}.mp4" for c in ("tv", "web")) if f.is_file()]
    if not finals:
        return ["aucun montage final"]
    if not shutil.which("ffprobe"):
        return [f"montage final non mesuré (ffprobe absent : la durée de {', '.join(f.name for f in finals)} n'est pas contrôlée)"]
    bloque = []
    for f in finals:
        d = duree_du_montage(f)
        if d is None:
            bloque.append(f"montage {f.name} illisible (ffprobe n'en lit pas la durée)")
        elif abs(d - cible) > 1:
            bloque.append(f"montage {f.name} dure {d:.2f} s (attendu : entre {cible - 1} et {cible + 1} s)")
    return bloque

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cadence", action="store_true")
    ap.add_argument("--publication", action="store_true")
    ap.add_argument("--episode", type=int)
    a = ap.parse_args()
    tous = sorted(p.parent for p in (RACINE / "production").glob("ep*/plans.json"))
    if a.cadence:
        fermee = porte_fermee(tous)
        if fermee:
            print(fermee)
            sys.exit(1)
        print("Porte ouverte : un seul nouveau rendu peut partir."); return
    dirs = [RACINE / f"production/ep{a.episode:02d}"] if a.episode else tous
    code, erreurs_planches = 0, []
    planches = journal_d_images(JOURNAL_PLANCHES, "planches/essais/journal.csv", erreurs_planches)   # communes à tous les épisodes
    for d in dirs:
        r = controler(d)
        n = r["provenances"]
        print(f"{r['nom']} : {len(r['blocs'])} blocs, {r['total']} s, {r['lignes']} répliques")
        print("  blocs : " + ", ".join(f"{k} = {v}" for k, v in sorted(r["etats"].items())))
        print(f"  validé par la machine = {n['machine']} · validé par l'agent = {n['agent']} · vérifié à la main = {n['main']}")
        print(f"  crédits notés : {r['credits']:g} · rendus sans crédits notés : {r['sans_credits']} · "
              f"envois sans résultat : {len(r['en_cours'])} · en attente d'un regard : "
              f"{len(r['attente']) - len(r['en_cours'])} · droits à obtenir : {len(r['droits'])}")
        cles = r["cles"]
        if cles["nombre"]:
            print(f"  images clés payées : {cles['nombre']} · crédits notés : {cles['credits']:g} (comptés ci-dessus) · "
                  f"sans crédits notés : {', '.join(cles['sans_credits']) or 'aucune'} · envois sans résultat : {len(cles['en_cours'])}")
        for e in r["errs"][:40]: print("  ERREUR :", e)
        if r["errs"]: code = 1
        if a.publication:
            bloque = []
            manque = len(r["blocs"]) - r["etats"].get("CONFORME", 0)
            if manque: bloque.append(f"{manque} blocs sans plan vérifié à la main (CONFORME signé)")
            if r["droits"]: bloque.append(f"{len(r['droits'])} droits non obtenus")
            if r["sans_credits"]:
                bloque.append(f"{r['sans_credits']} rendu(s) sans crédits notés (« rendu.py noter --bloc … --credits N », "
                              "lus dans « higgsfield account transactions »)")
            sans = cles["sans_credits"] + planches["sans_credits"]
            if sans:
                bloque.append(f"{len(sans)} image(s) sans crédits notés ({', '.join(sans[:6])}{' …' if len(sans) > 6 else ''} : "
                              "« rendu.py noter --image FICHIER --credits N »)")
            ouverts = r["en_cours"] + cles["en_cours"] + planches["en_cours"]
            if ouverts: bloque.append(f"{len(ouverts)} envoi(s) sans résultat")
            bloque += montage_final(RACINE / "media" / d.name / "sortie", r["nom"], r["cible"])
            if r["errs"] or erreurs_planches: bloque.append(f"{len(r['errs']) + len(erreurs_planches)} erreur(s)")
            print("  PUBLICATION INTERDITE : " + " ; ".join(bloque) if bloque else
                  "  Aucun blocage automatique. Restent : visionnage complet, mention IA, déclaration « contenu pour enfants ».")
            if bloque: code = 1
    if planches["nombre"]:
        print(f"Planches payées : {planches['nombre']} · crédits notés : {planches['credits']:g} · sans crédits notés : "
              f"{', '.join(planches['sans_credits']) or 'aucune'} · envois sans résultat : {len(planches['en_cours'])}")
    for e in erreurs_planches:
        print("ERREUR :", e); code = 1
    if not a.episode:                       # les planches partent telles quelles vers le modèle d'images
        for e in json.loads((RACINE / "production/elements/elements.json").read_text(encoding="utf-8")):
            m = re.search(INTERDITS, e["prompt_planche"], re.I)
            if m:
                print(f"ERREUR : planche {e['element']} : mot interdit « {m.group(0)} » (corriger son descripteur dans canon/)"); code = 1
    dossiers = len(list((RACINE / "episodes").glob("EP*.md")))
    if dossiers != 72:
        print(f"ERREUR : {dossiers} dossiers d'épisodes au lieu de 72"); code = 1
    sys.exit(code)

if __name__ == "__main__":
    main()
