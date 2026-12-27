#!/usr/bin/env python3
"""Un rendu à la fois avec Higgsfield (commande `higgsfield`). Rien de payant ne part sans --accord.

Un envoi payant (plan, image clé, planche) s'écrit AVANT de partir : au registre pour un plan, au journal des images
pour une image (colonne « suivi » : envoyé, résultat attendu). Cette ligne ferme la porte et compte comme une prise,
jusqu'à ce que le résultat soit rangé (« reprendre » le retrouve sans repayer) ou que l'envoi soit abandonné en
nommant la cause (« noter --verdict NON_CONFORME --cause … »).

  python outils/rendu.py voir [--bloc ID]                  prochain plan : images jointes, réglages, prompt (gratuit)
  python outils/rendu.py planche --element Dodoli [--accord "..."]     planche de référence sur fond neutre
  python outils/rendu.py cle --bloc EP01_002 [--accord "..."]          image fixe du plan, pour juger avant la vidéo
  python outils/rendu.py lancer --bloc EP01_002 --accord "Jasmine, EP01_002"   génère ce plan, le range, le mesure (PAYANT)
  python outils/rendu.py reprendre [--bloc EP01_002 | --image Dodoli_v1.png]   retrouve le résultat d'un envoi resté sans
                         [--travail ID | --adresse URL]    fichier (gratuit) ; identifiant ou adresse lus dans « generate list »
  python outils/rendu.py controler --bloc EP01_002         refait les mesures du dernier fichier (gratuit)
  python outils/rendu.py noter --bloc EP01_002 --verdict NON_CONFORME --cause "deux caméléons"
  python outils/rendu.py noter --bloc EP01_002 --rien-a-redire         l'agent a regardé les trois instants
  python outils/rendu.py noter --bloc EP01_002 --fichier X.mp4 --modele M --accord "..."   plan fait sur le site
  python outils/rendu.py noter --image Dodoli_v1.png --credits N       crédits d'une image ; ou --verdict NON_CONFORME --cause

Estimation, avant de demander l'accord (aucun crédit, rien de généré) : voir --cout, cle --cout, planche --cout.
  ATTENTION : « higgsfield generate cost » téléverse chaque fichier joint (images de référence, voix, image de départ).
  Une estimation qui en joint un le dit, et demande --accord ; sans fichier joint, elle est libre.

Réservé à Kamil, dans son propre terminal (une signature qui ne vient pas d'un terminal est refusée : ce verrou
arrête une erreur, il ne résiste pas à un agent décidé ; pour un agent, ne jamais signer reste une règle absolue) :
  python outils/rendu.py noter --bloc EP01_002 --verdict CONFORME --par Kamil
  python outils/rendu.py noter --scene "3." --verdict CONFORME --par Kamil      toute une scène, une fois montée et vue
                                         (« montage.py --scene "3." --a-verifier » d'abord : la signature porte sur ses fichiers)
  python outils/rendu.py lot --scene "3." --par Kamil --motif "scène 3"         laisse la scène avancer sur le regard de l'agent

Options : --episode N  --credits N (avec « noter »)
          --modele, --resolution : seedance_2_5 et 720p par défaut pour un plan, nano_banana_flash et 2k pour une image
          --encore (plus de trois prises ou essais, ou nouvelle prise d'un bloc déjà vérifié : décision de Kamil, inscrite)
          --attente 30 (minutes laissées à la commande : « --wait-timeout »)
          --image-debut chemin (image 16:9 approuvée)  --sans-image-debut  --sans-fiches  --sans-decor
          --audio voix.wav (voix du bloc, pour essayer la synchro des bouches)
Variable HIGGSFIELD_BIN : chemin de la commande si elle n'est pas dans le PATH.
"""
import argparse, contextlib, csv, datetime, http.client, json, os, re, shutil, struct, subprocess, sys, types
import urllib.parse, urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
import composition
from ecriture import COLONNES, COLONNES_IMAGES, Verrouille, empreinte, enregistrer, journal, maintenant, ouvrir, verrou
from verif import (ABANDONNE, ATTENDU, IMAGES, JOURNAL_PLANCHES, PLANCHES, RACINE, RECU, RIEN_A_REDIRE, etat, humain,
                   images_du_plan, lire, liste_montee, lot, porte_fermee, regard, retenus, valides)

SEUIL_DE_COUPURE = 15.0      # pic de « scdet » : seuil d'usage de l'ancien projet, non calibré sur ce moteur
AUJOURD_HUI = lambda: datetime.date.today().isoformat()
A_VERIFIER = f"{ABANDONNE}, facturation à vérifier (higgsfield generate list, higgsfield account transactions)"
CREDITS_NOTES = f"{ABANDONNE}, crédits notés"

def lire_json(rel):
    return json.loads((RACINE / rel).read_text(encoding="utf-8"))

def rel(path):
    return path.relative_to(RACINE).as_posix()

def dimensions(path):
    """(largeur, hauteur) d'un PNG ou d'un JPEG, lues dans l'en-tête ; None si le format n'est pas reconnu."""
    d = Path(path).read_bytes()
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", d[16:24])
    if d[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(d) and d[i] == 0xFF:
            if d[i + 1] in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", d[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    return None

# ---------- appel à Higgsfield ----------
def binaire():
    b = os.environ.get("HIGGSFIELD_BIN") or shutil.which("higgsfield")
    if not b or not (Path(b).is_file() or shutil.which(b)):
        sys.exit("Commande « higgsfield » introuvable : npm install -g @higgsfield/cli puis higgsfield auth login"
                 + (f" (HIGGSFIELD_BIN = {b})" if b else ""))
    return [sys.executable, b] if b.endswith(".py") else [b]

def appeler(args, delai=None):
    """Lance la commande et rend (code, sortie, erreurs), sans jamais lever. code None : elle n'a pas pu être
    lancée, ou n'a rien rendu dans le délai (elle est alors arrêtée ; le travail, lui, continue chez Higgsfield)."""
    texte = lambda x: x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "")
    try:
        r = subprocess.run(binaire() + args, cwd=RACINE, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=delai)
        return r.returncode, r.stdout or "", r.stderr or ""
    except subprocess.TimeoutExpired as e:
        return None, texte(e.stdout), texte(e.stderr) + f"\n(rendu.py : aucune réponse après {delai} s, commande arrêtée)"
    except OSError as e:
        return None, "", f"(rendu.py : commande non lancée : {e})"
    except SystemExit as e:                      # commande devenue introuvable : le dire sans rien interrompre
        return None, "", f"(rendu.py : {e})"

def version_de_la_commande():
    """Prouve, sans rien envoyer, que la commande se lance : à faire AVANT d'écrire une ligne d'envoi."""
    code, sortie, erreurs = appeler(["--version"], delai=120)
    if code != 0:
        sys.exit("« higgsfield --version » ne répond pas : rien n'est parti. Répare la commande, puis relance.\n"
                 + (erreurs or sortie)[-800:])
    return (sortie.strip().splitlines() or ["version non lue"])[0]

def dire(*lignes):
    """Affiche sans jamais lever : après un envoi payant, rien ne doit interrompre l'inscription du rendu."""
    try:
        print("\n".join(lignes), flush=True)
    except OSError:
        pass

def alerter(*lignes):
    """Un incident se dit sur la sortie d'erreur, sans jamais lever."""
    try:
        sys.stderr.write("\n".join(lignes) + "\n")
        sys.stderr.flush()
    except OSError:
        pass

def objets_json(texte):
    """Tous les objets JSON trouvés dans un texte, même entourés de lignes de progression."""
    decodeur, i, trouves = json.JSONDecoder(), 0, []
    while True:
        m = re.compile(r"[\[{]").search(texte, i)
        if not m:
            return trouves
        try:
            objet, i = decodeur.raw_decode(texte, m.start())
            trouves.append(objet)
        except ValueError:
            i = m.start() + 1

def identifiant(objet):
    return next((str(objet[k]) for k in ("id", "job_id")
                 if isinstance(objet.get(k), (str, int)) and not isinstance(objet[k], bool) and str(objet[k]).strip()), None)

def lire_reponse(texte):
    """Ce qu'on reconnaît dans une réponse de la commande, dont la forme exacte n'a pas pu être lue sans compte :
    toutes les adresses « result_url », et pour chaque objet qui en porte une ou un « status » (ou qui est à la
    racine), son identifiant et son statut. Rend (adresses, travaux, statuts). Rien d'autre n'est supposé : ce qui
    n'est pas reconnu reste dans la sortie brute, gardée dans production/epNN/envois/."""
    adresses, travaux, statuts = [], [], []

    def voir(objet, racine=False):
        if isinstance(objet, list):
            for x in objet:
                voir(x, racine)
        elif isinstance(objet, dict):
            url = objet.get("result_url")
            for u in (url if isinstance(url, list) else [url]):
                if isinstance(u, str) and u.strip() and u.strip() not in adresses:
                    adresses.append(u.strip())
            if racine or "result_url" in objet or "status" in objet:
                if identifiant(objet) and identifiant(objet) not in travaux:
                    travaux.append(identifiant(objet))
                if isinstance(objet.get("status"), str) and objet["status"] not in statuts:
                    statuts.append(objet["status"])
            for v in objet.values():
                voir(v)
    voir(objets_json(texte), True)
    if not adresses:                             # JSON coupé ou abîmé : l'adresse peut s'y lire quand même
        for brut in re.findall(r'"result_url"\s*:\s*("(?:[^"\\]|\\.)+")', texte):
            with contextlib.suppress(ValueError):
                if json.loads(brut).strip() not in adresses:
                    adresses.append(json.loads(brut).strip())
    return adresses, travaux, statuts

def contient(objet, texte):
    if isinstance(objet, str):
        return objet.strip() == texte.strip()
    return any(contient(v, texte) for v in (objet.values() if isinstance(objet, dict) else objet
                                             if isinstance(objet, list) else ()))

def travaux_du_prompt(objet, prompt):
    """Identifiants des travaux d'une réponse (« generate list ») qui portent ce prompt mot pour mot."""
    if isinstance(objet, list):
        return [t for x in objet for t in travaux_du_prompt(x, prompt)]
    if not isinstance(objet, dict):
        return []
    dedans = [t for v in objet.values() for t in travaux_du_prompt(v, prompt)]
    return dedans or ([identifiant(objet)] if identifiant(objet) and contient(objet, prompt) else [])

def telecharger(url, cible):
    """Range le résultat sous `cible` seulement s'il est arrivé en entier (longueur annoncée contre octets reçus,
    coupure en cours de transfert). Rend None, ou ce qui a manqué ; un fichier incomplet ne prend jamais le nom."""
    provisoire = cible.with_name(cible.name + ".part")
    try:
        cible.parent.mkdir(parents=True, exist_ok=True)
        demande = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (rendu.py)"})
        recu = 0
        with urllib.request.urlopen(demande, timeout=600) as src, open(provisoire, "wb") as dst:
            annonce = (src.headers.get("Content-Length") or "").strip() if src.headers else ""
            while True:
                morceau = src.read(1 << 20)
                if not morceau:
                    break
                dst.write(morceau)
                recu += len(morceau)
        if annonce.isdigit() and int(annonce) != recu:
            raise OSError(f"{recu} octets reçus sur {annonce} annoncés")
        if not recu:
            raise OSError("aucun octet reçu")
        if cible.exists():
            raise OSError(f"{cible.name} existe déjà : rien ne s'écrase")
        os.replace(provisoire, cible)
        return None
    except (OSError, ValueError, http.client.HTTPException) as e:
        with contextlib.suppress(OSError):
            provisoire.unlink()
        return f"{type(e).__name__} : {e}"

# ---------- la porte du brut : ce qu'un clip dit sans aucun modèle ----------
def mesurer(clip, duree, dossier):
    """Rend (verdict de la machine, mesures). « ok », « défaut : … » (fait certain), « à vérifier : … » (signal
    à regarder), « non mesuré … ». Trois images du clip sont posées dans `dossier` : début, milieu, fin."""
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return "non mesuré (ffmpeg absent)", {}
    sonde = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(clip)],
                           capture_output=True, text=True)
    try:
        info = json.loads(sonde.stdout)
        d, flux = float(info["format"]["duration"]), info["streams"][0]
    except (ValueError, KeyError, IndexError):
        return "défaut : fichier illisible", {}
    m = dict(duree_s=round(d, 2), largeur=flux["width"], hauteur=flux["height"], images_par_seconde=flux["r_frame_rate"])
    defauts, signaux = [], []
    if d < duree - 0.25:
        defauts.append(f"durée {d:.2f} s pour {duree} s")
    journal = subprocess.run(["ffmpeg", "-v", "info", "-i", str(clip), "-vf", "scdet=threshold=5", "-f", "null", "-"],
                             capture_output=True, text=True, errors="replace").stderr
    pics = [(float(s), float(t)) for s, t in re.findall(r"lavfi\.scd\.score:\s*([\d.]+),\s*lavfi\.scd\.time:\s*([\d.]+)", journal)]
    if pics:
        m["coupure_score_max"], m["coupure_instant_s"] = max(pics)
        if m["coupure_score_max"] >= SEUIL_DE_COUPURE:
            signaux.append(f"coupure probable à {m['coupure_instant_s']:.1f} s (score {m['coupure_score_max']:.1f}, "
                           f"seuil d'usage {SEUIL_DE_COUPURE:g})")
    dossier.mkdir(parents=True, exist_ok=True)
    instants = (("1_debut", min(0.5, d / 2)), ("2_milieu", d / 2), ("3_fin", max(d - 0.4, 0)))
    releves = []
    for nom, t in instants:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(clip), "-frames:v", "1", "-q:v", "2",
                        "-update", "1", str(dossier / f"{clip.stem}_{nom}.jpg")], capture_output=True)
        brut = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(clip), "-frames:v", "1", "-vf",
                               "scale=160:90", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(brut) >= 160 * 90 * 3:       # saturation et clarté moyennes (HSV), comme l'ancien projet les relevait
            sat = cla = 0.0
            for i in range(0, 160 * 90 * 3, 3):
                haut, bas = max(brut[i:i + 3]), min(brut[i:i + 3])
                cla += haut / 255
                sat += (haut - bas) / haut if haut else 0
            releves.append((sat / 14400, cla / 14400))
    if releves:
        m["saturation"] = round(sum(s for s, _ in releves) / len(releves), 3)
        m["clarte"] = round(sum(c for _, c in releves) / len(releves), 3)
        m["ecart_interne"] = round(max(max(s for s, _ in releves) - min(s for s, _ in releves),
                                       max(c for _, c in releves) - min(c for _, c in releves)), 3)
    (dossier / f"{clip.stem}.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    if defauts:
        return "défaut : " + " ; ".join(defauts + signaux), m
    return ("à vérifier : " + " ; ".join(signaux)) if signaux else "ok", m

def mesurer_image(path):
    """Ce qu'une image dit sans aucun modèle : elle s'ouvre, et elle a le format 16:9 demandé."""
    taille = dimensions(path)
    if not taille:
        return "non mesuré (ni PNG ni JPEG : dimensions non lues)"
    return (f"ok : {taille[0]}×{taille[1]}" if abs(taille[0] / taille[1] - 16 / 9) <= 0.03
            else f"à vérifier : {taille[0]}×{taille[1]}, pas le 16:9 demandé")

# ---------- registre et journaux ----------
def journaux(prod, media):
    """Les trois journaux d'envois payants : plans (registre de l'épisode), images clés de l'épisode, planches.
    Chacun dit où se range le résultat, où se garde la réponse brute, et comment « generate list » filtre ses travaux."""
    J = types.SimpleNamespace
    return [J(registre=prod / "registre.csv", dossier=media / "clips", envois=prod / "envois", filtre="--video", image=False),
            J(registre=prod / "images_cles.csv", dossier=media / "cles", envois=prod / "envois", filtre="--image", image=True),
            J(registre=JOURNAL_PLANCHES, dossier=PLANCHES / "essais", envois=PLANCHES / "essais/envois", filtre="--image", image=True)]

def vise(j, cle):
    """L'option qui désigne cet envoi dans « reprendre » et « noter »."""
    return f"--image {cle[1]}" if j.image else f"--bloc {cle[0]}"

def trace_de(j, nom):
    """Le journal brut d'un envoi : arguments, réponses de la commande, reprises."""
    return j.envois / (Path(nom).stem + ("_image" if j.image else "") + ".txt")

def inscriptible(path):
    """Sous Windows, un registre ouvert dans Excel est verrouillé : le savoir AVANT de payer."""
    try:
        with open(path, "a", encoding="utf-8"):
            return
    except OSError:
        sys.exit(f"{rel(path)} est verrouillé (ouvert dans Excel ?). Ferme-le, puis relance.")

REMIS_A_VIDE = ("fichier", "modele", "resolution", "graine", "credits", "accord_utilisateur", "envoye_le", "travail",
                "adresse_resultat", "suivi", "machine", "agent", "verdict", "cause_du_rejet", "valide_par", "date", "note")

def nouvelle_ligne(lignes, modele_de, garder=()):
    """Ajoute une ligne après la dernière ligne du même bloc : rien ne s'efface."""
    r = dict(modele_de, **{c: "" for c in REMIS_A_VIDE})
    r.update({k: modele_de[k] for k in garder})
    i = max(n for n, x in enumerate(lignes) if x["bloc"] == r["bloc"])
    lignes.insert(i + 1, r)
    return r

def modifier(registre, cle, note="", **valeurs):
    """Relit le registre (ou le journal d'images) sous verrou et n'y change que la ligne de cet envoi :
    (bloc ou sujet, fichier, date d'envoi). Ce qu'un autre outil ou Kamil a écrit ailleurs pendant l'attente du rendu
    reste intact."""
    with verrou():
        lignes, champs = ouvrir(registre)
        envois = [x for x in lignes if (x.get("bloc") or x.get("sujet"), x["fichier"]) == cle[:2]
                  and (x.get("envoye_le") or "").strip()]
        exacts = [x for x in envois if x["envoye_le"] == cle[2]] or envois      # date réécrite par un tableur : tolérée
        if len(exacts) != 1:
            raise LookupError(f"la ligne {cle[1]} (envoi du {cle[2]}) n'est plus dans {rel(registre)}")
        r = exacts[0]
        r.update(valeurs)
        if note:
            r["note"] = " | ".join(x for x in ((r.get("note") or "").strip(), note) if x)
        enregistrer(registre, lignes, champs)

def inscrire(registre, cle, **valeurs):
    """Comme `modifier`, sans jamais lever : après un envoi payant, un incident s'écrit et se dit, il n'arrête rien."""
    try:
        modifier(registre, cle, **valeurs)
        return True
    except (OSError, LookupError, csv.Error) as e:
        alerter(f"REGISTRE NON ÉCRIT ({e}). À reporter à la main sur la ligne {cle[1]} de {rel(registre)} :",
                *(f"  {k} = {v}" for k, v in valeurs.items()))
        return False

def tracer(fichier, *lignes):
    """Ajoute au journal brut d'un envoi (production/epNN/envois/). S'il ne s'écrit pas, le texte part sur la sortie
    d'erreur : une réponse qu'on n'a pas comprise ne se perd pas en silence."""
    try:
        fichier.parent.mkdir(parents=True, exist_ok=True)
        with open(fichier, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lignes) + "\n")
    except OSError as e:
        alerter(f"JOURNAL BRUT NON ÉCRIT ({e}) : {fichier}. Ce qu'il devait contenir :", *lignes)

MEME_FICHIER = ("fichier", "modele", "resolution", "accord_utilisateur", "machine", "agent")

def signature(a):
    """Une signature vaut parce qu'une personne la donne : au clavier, dans son terminal."""
    if not sys.stdin.isatty():
        sys.exit("REFUSÉ : une signature (--par) se donne par la personne elle-même, dans son propre terminal "
                 "(PowerShell ou invite de commandes), ou à la main dans le fichier. "
                 "Un agent écrit NON_CONFORME avec sa cause, NON_MESURE, ou --rien-a-redire, sans --par.")
    if not humain(a.par or ""):
        sys.exit("REFUSÉ : --par avec le nom d'une personne (Kamil).")

def scene(plans, prefixe):
    blocs = [b for b in plans["blocs"] if b["scene"].startswith(prefixe)]
    if not blocs:
        titres = list(dict.fromkeys(b["scene"] for b in plans["blocs"]))
        sys.exit(f"Aucune scène ne commence par « {prefixe} ». Scènes : " + " | ".join(titres))
    return blocs

# ---------- préparer un plan ----------
def preparer(a, prod, media):
    plans = json.loads((prod / "plans.json").read_text(encoding="utf-8"))
    lignes = lire(prod / "registre.csv")
    ok = retenus(lignes, lot(prod))
    prises = {}
    for r in lignes:
        if r["fichier"].strip():
            prises.setdefault(r["bloc"], set()).add(r["fichier"].strip())
    quarantaine = [x["id"] for x in plans["blocs"] if x["id"] not in ok and len(prises.get(x["id"], ())) >= 3]
    if a.bloc:
        b = next((x for x in plans["blocs"] if x["id"] == a.bloc), None) or sys.exit(f"Bloc inconnu : {a.bloc}")
    else:                                   # le prochain plan à faire : ni retenu, ni en quarantaine
        b = next((x for x in plans["blocs"] if x["id"] not in ok and x["id"] not in quarantaine), None)
        if not b:
            sys.exit("Plus rien à lancer : " + (f"en quarantaine {', '.join(quarantaine)} (décision de Kamil)."
                                                 if quarantaine else "tous les plans sont retenus."))
    persos = {p["element"]: p for p in lire_json("canon/personnages.json")}
    notes = [f"En quarantaine (trois prises, décision de Kamil attendue) : {', '.join(quarantaine)}."] if quarantaine else []
    medias, depart, refus = [], None, []        # refus : ce qui interdit l'envoi payant de ce plan (« voir » le montre quand même)
    if a.image_debut:
        chemin = Path(a.image_debut)
        if not chemin.is_file():
            sys.exit(f"Image de départ introuvable : {a.image_debut}")
        taille = dimensions(chemin)
        if taille and abs(taille[0] / taille[1] - 16 / 9) > 0.03:
            sys.exit(f"REFUSÉ : l'image de départ fait {taille[0]}×{taille[1]} ; un plan 16:9 part d'une image 16:9 "
                     "(sinon le clip hérite du format de son image).")
        absolu = chemin.resolve()
        depart = rel(absolu) if RACINE in absolu.parents else str(absolu)
        notes.append(f"Image de départ : {depart}.")
    elif b["image_de_debut"] and not a.sans_image_debut:
        prec = b["image_de_debut"].split()[0]
        clip = media / "clips" / ok[prec] if prec in ok else None
        manque = (f"{prec} n'a pas de plan retenu" if not clip else
                  f"son clip retenu {rel(clip)} est absent du disque" if not clip.is_file() else
                  "ffmpeg est absent" if not shutil.which("ffmpeg") else "")
        if not manque:
            fin = media / "raccords" / f"{prec}_fin.png"
            fin.parent.mkdir(parents=True, exist_ok=True)
            r = subprocess.run(["ffmpeg", "-y", "-sseof", "-0.1", "-i", str(clip), "-frames:v", "1", "-update", "1",
                                str(fin)], capture_output=True)
            if r.returncode == 0 and fin.is_file():
                depart = rel(fin)
                notes.append(f"Suite du plan {prec} : départ sur sa dernière image.")
            else:
                manque = f"la dernière image de {rel(clip)} n'a pas pu être extraite"
        if manque:                              # une suite sans son image de départ ne raccorde pas : on ne paie pas pour ça
            refus.append(f"{b['id']} continue le plan {prec} (« + » dans le découpage), mais {manque}. Fais d'abord "
                         f"retenir {prec}, ou demande un départ libre : --sans-image-debut.")
            notes.append(f"Suite de {prec} demandée, mais {manque} : « lancer » refusera, sauf --sans-image-debut.")
    sans = ([b["decor_id"]] if a.sans_decor else []) + ([el for el in b["references"] if el in persos]
                                                        if a.sans_fiches and depart else [])
    refs, manquantes = images_du_plan(b, persos, bool(depart), sans)
    for el, img in refs:
        medias += ["--image-references", rel(img)]
        if el in persos and PLANCHES not in img.parents:
            notes.append(f"{el} : image officielle, avec son décor"
                         + (" et un défaut connu" if persos[el].get("consigne_planche") else "")
                         + f" (references/A_LIRE.txt). Planche sur fond neutre conseillée : « planche --element {el} ».")
    if a.audio:
        if not Path(a.audio).is_file():
            sys.exit(f"Fichier audio introuvable : {a.audio}")
        medias += ["--audio-references", str(Path(a.audio).resolve())]
        notes.append(f"Voix de référence jointe : {a.audio} (essai de synchro des bouches).")
    if depart:
        medias += ["--start-image", depart]
    prompt = composition.composer(b["composition"], [el for el, _ in refs], image_de_depart=bool(depart))
    # sans aucun média, seul le mode texte est admis ; avec un média, seul le mode à références les transmet
    args = ["generate", "create", a.modele, "--prompt", prompt, "--mode", "omni_reference" if medias else "t2v",
            "--aspect_ratio", "16:9", "--duration", str(b["duree_s"]), "--resolution", a.resolution,
            "--generate_audio", "false"] + medias
    return b, refs, manquantes, persos, prompt, args, notes, refus

def sans_visuel(manquantes, persos):
    """Un personnage sans image jointe serait inventé par le modèle : on ne paie pas pour ça."""
    absents = [el for el in manquantes if el in persos]
    if absents:
        sys.exit(f"REFUSÉ : aucun visuel de référence pour {', '.join(absents)}. Fais et adopte sa planche d'abord.")

def accord_donne(a, quoi):
    """Le texte de l'accord, ou le refus : absent, ou nommant d'autres blocs que ce qui partirait (constat V-09)."""
    accord = (a.accord or "").strip()
    if not accord:
        sys.exit(f"REFUSÉ : pas d'accord. --accord \"Jasmine, {quoi}\" (seulement si Kamil l'a donné).")
    nommes = sorted({x.upper() for x in re.findall(r"\bEP\d{2}_\d{3}\b", accord, re.I)})
    if nommes and quoi not in nommes:
        sys.exit(f"REFUSÉ : l'accord nomme {', '.join(nommes)} et c'est {quoi} qui partirait. Précise "
                 f"--bloc {nommes[0]}, ou demande à Kamil son accord pour {quoi}.")
    return accord

def estimer(a, args, trace, quoi):
    """« higgsfield generate cost » : aucun crédit dépensé, rien de généré. Mais l'aide de la commande le dit :
    « Local file paths are auto-uploaded ». Une estimation qui joint un fichier l'ENVOIE donc chez Higgsfield, comme
    le texte du prompt : elle le dit avant, et demande l'accord (constat V-06). Sans fichier joint, elle est libre.
    Le coût lu est gardé dans `trace`."""
    fichiers = [x for drapeau, x in zip(args, args[1:])
                if drapeau in ("--image-references", "--audio-references", "--start-image")]
    accord = ""
    if fichiers:
        print(f"ESTIMATION AVEC TÉLÉVERSEMENT : « higgsfield generate cost » envoie chez Higgsfield {len(fichiers)} "
              "fichier(s) joint(s), en plus du texte du prompt (aide : « Local file paths are auto-uploaded ») :",
              *("  " + f for f in fichiers), sep="\n", flush=True)
        if not (a.accord or "").strip():
            sys.exit("REFUSÉ : pas d'accord pour ce téléversement. --accord \"…\" seulement si Kamil l'a donné pour "
                     "envoyer ces fichiers. Une estimation ne dépense aucun crédit et ne génère rien.")
        accord = accord_donne(a, quoi)
    commande = ["generate", "cost"] + args[2:]
    code, sortie, erreurs = appeler(commande, delai=600)
    tracer(trace, f"estimation pour {quoi} : {maintenant()}", "accord pour le téléversement : " + (accord or "(aucun fichier joint)"),
           "arguments : " + json.dumps(commande, ensure_ascii=False), f"code de retour : {code}", "--- sortie ---", sortie,
           "--- erreurs ---", erreurs)
    if code != 0:
        sys.exit("ESTIMATION NON OBTENUE (" + ("la commande n'a pas répondu" if code is None else f"code de retour {code}")
                 + ") : aucun coût n'est connu, ne demande pas l'accord sur un chiffre deviné.\n"
                 + (erreurs.strip() or sortie.strip())[-1500:])
    print("Coût annoncé par l'outil (rien n'est généré, aucun crédit dépensé) :\n" + (sortie.strip() or erreurs.strip())
          + f"\nGardé dans {rel(trace)}.")

def montrer(a, b, refs, manquantes, prompt, args, notes):
    print(f"{b['id']} · {b['scene']} · {b['duree_s']} s · {a.modele} {a.resolution} · "
          f"mode {args[args.index('--mode') + 1]} · son coupé")
    for i, (el, img) in enumerate(refs, 1):
        print(f"  image {i} : {el:<13} {rel(img)}")
    for el in manquantes:
        print(f"  SANS IMAGE : {el} (décrit par le texte seulement ; « rendu.py planche --element {el} »)")
    for n in notes:
        print("  " + n)
    print(f"  prompt ({len(prompt)} caractères) :\n{prompt}")

def lancer(a, prod, media):
    b, refs, manquantes, persos, prompt, args, notes, refus = preparer(a, prod, media)
    if a.action == "voir":
        montrer(a, b, refs, manquantes, prompt, args, notes)
        if a.cout:
            estimer(a, args, prod / "envois" / "estimations.txt", b["id"])
        return
    # --- tout ce qui peut refuser ou échouer se joue ICI, avant le moindre envoi ---
    if a.cout:
        sys.exit("lancer : --cout demande une estimation, pas un envoi. « rendu.py voir --bloc … --cout » d'abord, "
                 "puis « lancer » sans --cout. Rien n'est parti.")
    accord = accord_donne(a, b["id"])
    if a.credits is not None:
        sys.exit("lancer : --credits se note après le rendu, une fois la consommation lue dans Higgsfield "
                 f"(« noter --bloc {b['id']} --credits N »).")
    if refus:
        sys.exit("REFUSÉ : " + " ".join(refus))
    sans_visuel(manquantes, persos)
    registre, clips, envois = prod / "registre.csv", media / "clips", prod / "envois"

    def controler_le_registre():
        """Ce que le registre oppose à cet envoi. Joué deux fois : tout de suite, puis sous verrou, sur le registre
        relu, juste avant d'écrire la ligne d'envoi. Rend (lignes, colonnes, dernière ligne du bloc, nom, mentions)."""
        fermee = porte_fermee()
        if fermee:
            sys.exit(fermee)
        lignes, champs = ouvrir(registre)
        absentes = [c for c in COLONNES if c not in (champs or [])]
        if absentes:
            sys.exit(f"{rel(registre)} n'a pas les colonnes {', '.join(absentes)} : lance « python outils/construire.py », "
                     "puis relance. Rien n'est parti.")
        du_bloc = [r for r in lignes if r["bloc"] == b["id"]]
        if not du_bloc:
            sys.exit(f"{b['id']} n'a pas de ligne dans {rel(registre)} : lance « python outils/construire.py », "
                     "puis relance. Rien n'est parti.")
        prises = {r["fichier"].strip() for r in du_bloc if r["fichier"].strip()}    # un envoi sans résultat en est une
        mentions = []
        if len(prises) >= 3:
            if not a.encore:
                sys.exit(f"{b['id']} : déjà {len(prises)} prises. Quarantaine : corrige le découpage ou décide (--encore).")
            mentions.append(f"--encore : prise n° {len(prises) + 1}, au-delà de trois")
        deja = valides(lignes).get(b["id"])
        if deja:
            if not a.encore:
                sys.exit(f"REFUSÉ : {b['id']} est déjà vérifié à la main ({deja}). Une nouvelle prise payante se décide : "
                         "--encore, sur décision de Kamil.")
            mentions.append(f"--encore : nouvelle prise d'un bloc déjà vérifié à la main ({deja})")
        pris, n = {r["fichier"].strip() for r in lignes}, len(prises) + 1      # tout le registre : un bloc a pu être renuméroté
        while f"{b['id']}_v{n}.mp4" in pris or any(clips.glob(f"{b['id']}_v{n}.mp4*")):
            n += 1
        return lignes, champs, du_bloc[-1], f"{b['id']}_v{n}.mp4", mentions

    controler_le_registre()
    inscriptible(registre)
    for dossier in (clips, envois):
        try:
            dossier.mkdir(parents=True, exist_ok=True)
            essai = dossier / f".essai_{os.getpid()}"       # un nom par processus : deux lancements ne se gênent pas
            essai.write_bytes(b"")
            essai.unlink()
        except OSError as e:
            sys.exit(f"{rel(dossier)} n'est pas inscriptible ({e}). Rien n'est parti : corrige, puis relance.")
    version = version_de_la_commande()
    joints = [f"{el}={rel(img)}#{empreinte(img)}" for el, img in refs]
    if a.audio:
        joints.append(f"voix={a.audio}#{empreinte(a.audio)}")
    depart = args[args.index("--start-image") + 1] if "--start-image" in args else ""
    montrer(a, b, refs, manquantes, prompt, args, notes)
    # --- la ligne d'envoi : écrite sous verrou, sur le registre relu ; elle ferme la porte et compte comme une prise ---
    quand = maintenant()
    try:
        with verrou():
            lignes, champs, derniere, nom, mentions = controler_le_registre()
            if b["image_de_debut"] and a.sans_image_debut:
                mentions.append(f"--sans-image-debut : départ libre pour la suite de {b['image_de_debut'].split()[0]}")
            r = derniere if not derniere["fichier"].strip() else nouvelle_ligne(lignes, derniere)
            r.update({c: "" for c in REMIS_A_VIDE})
            r.update(scene=b["scene"], duree_s=b["duree_s"], elements=" ".join("@" + e for e in b["elements"]),
                     decor=b["decor_id"], references=" ".join(joints), fichier=nom, prompt_exact=prompt, modele=a.modele,
                     resolution=a.resolution, image_debut=depart, accord_utilisateur=accord, envoye_le=quand,
                     suivi=ATTENDU, note=" | ".join(mentions))
            enregistrer(registre, lignes, champs)
    except OSError as e:
        sys.exit(f"Ligne d'envoi non écrite dans {rel(registre)} ({e}). Rien n'est parti : corrige, puis relance.")
    fait = envoyer(a, journaux(prod, media)[0], (b["id"], nom, quand), args, version, b["duree_s"])
    sys.exit(0 if fait else 1)

def envoyer(a, j, cle, args, version, duree=0):
    """L'envoi payant d'une ligne DÉJÀ écrite au journal `j` (plan ou image). À partir d'ici rien n'interrompt
    l'inscription, et tout incident s'écrit et se dit. Rend True si le résultat est rangé, mesuré et inscrit."""
    nom, quand, trace = cle[1], cle[2], trace_de(j, cle[1])
    commande = args + ["--wait", "--wait-timeout", f"{a.attente}m", "--json"]
    suite = (f"  La ligne {nom} est écrite dans {rel(j.registre)} : porte fermée, prise comptée. NE RELANCE PAS.",
             f"  Retrouver le résultat sans repayer : python outils/rendu.py reprendre {vise(j, cle)}",
             f"  S'il n'existe pas, a échoué ou a été refusé : python outils/rendu.py noter {vise(j, cle)} "
             "--verdict NON_CONFORME --cause \"…\"",
             "  puis vérifie la facturation : higgsfield generate list, higgsfield account transactions.",
             f"  Réponse brute de la commande : {rel(trace)}")
    tracer(trace, f"envoi : {quand}", f"commande : {version}", "arguments : " + json.dumps(commande, ensure_ascii=False))
    try:
        code, sortie, erreurs = appeler(commande, delai=a.attente * 60 + 300)     # jamais plus court que --wait-timeout
    except KeyboardInterrupt:
        inscrire(j.registre, cle, note="rendu.py interrompu pendant l'attente du résultat")
        alerter("INTERROMPU pendant l'attente : l'envoi est parti, le travail continue chez Higgsfield.", *suite)
        sys.exit(130)
    tracer(trace, f"réponse : {maintenant()}", f"code de retour : {code}", "--- sortie ---", sortie, "--- erreurs ---", erreurs)
    adresses, travaux, statuts = lire_reponse(sortie)
    if not adresses:
        cause = ("la commande n'a pas répondu" if code is None else f"code de retour {code}" if code
                 else "réponse sans adresse de résultat (« result_url »)")
        if statuts:
            cause += f", statut « {', '.join(statuts)} »"
        inscrire(j.registre, cle, travail=" ".join(travaux), note=f"sans résultat à l'envoi : {cause}")
        alerter(f"L'ENVOI EST PARTI, AUCUN RÉSULTAT N'EST RANGÉ : {cause}.", (erreurs.strip() or sortie.strip())[-1500:], *suite)
        sys.exit(1)
    return recevoir(j, cle, duree, adresses, travaux, f"code de retour {code} malgré un résultat" if code else "")

def suivre_l_extension(j, cle, vraie):
    """Le nom prévu d'une image finit par .png ; si le résultat est un JPEG ou un WebP, la ligne suit le fichier réel."""
    if not j.image or vraie not in IMAGES or vraie == Path(cle[1]).suffix.lower():
        return cle
    nouveau = Path(cle[1]).with_suffix(vraie).name
    return (cle[0], nouveau, cle[2]) if inscrire(j.registre, cle, fichier=nouveau, note=f"nom prévu : {cle[1]}") else cle

def recevoir(j, cle, duree, adresses, travaux=(), mention=""):
    """Range chaque résultat arrivé en entier, le mesure, l'inscrit. Rend True si tout est rangé et inscrit.
    L'adresse est écrite au journal AVANT le téléchargement : une coupure ne fait pas perdre un rendu payé."""
    registre = j.registre
    if adresses:
        cle = suivre_l_extension(j, cle, Path(urllib.parse.urlsplit(adresses[0]).path).suffix.lower())
    nom = cle[1]
    cible = j.dossier / nom
    connu = {k: " ".join(v) for k, v in (("adresse_resultat", adresses), ("travail", travaux)) if v}
    ecrit = inscrire(registre, cle, **connu) if connu else True
    if adresses:
        dire(*(f"Résultat : {u}" for u in adresses))
    en_plus, manques = [], []
    for i, url in enumerate(adresses, 1):       # plusieurs résultats pour un envoi : aucun n'est laissé de côté
        dest = cible if i == 1 else cible.with_name(f"{cible.stem}_r{i}{cible.suffix}")
        pb = None if dest.is_file() else telecharger(url, dest)
        if pb:
            manques.append(dest.name)
            alerter(f"TÉLÉCHARGEMENT ÉCHOUÉ pour {dest.name} ({pb}).", f"  Le rendu est payé ; son adresse est au journal : {url}")
        elif i > 1:
            en_plus.append(dest.name)
    notes = [mention] if mention else []
    if en_plus or len(adresses) > 1:
        notes.append(f"{len(adresses)} résultats pour un seul envoi ; rangés en plus : {', '.join(en_plus) or 'aucun'} "
                     "(à regarder aussi" + ("" if j.image else " ; pour en retenir un : noter --fichier") + ")")
    notes += [f"téléchargement échoué pour {n}" for n in manques]
    if not cible.is_file():
        inscrire(registre, cle, note=" ; ".join(notes))
        alerter(f"  Rien n'est rangé sous {rel(cible)} : la porte reste fermée.",
                f"  « python outils/rendu.py reprendre {vise(j, cle)} » retélécharge sans repayer.")
        return False
    try:
        machine = mesurer_image(cible) if j.image else mesurer(cible, duree, j.dossier.parent / "controle")[0]
    except Exception as e:                      # une mesure qui plante n'empêche pas d'inscrire un rendu payé
        machine = f"non mesuré (la mesure a échoué : {type(e).__name__} : {e})"
    ecrit = inscrire(registre, cle, machine=machine, suivi=RECU, note=" ; ".join(notes)) and ecrit
    autres = [f"AUTRES RÉSULTATS du même envoi, à regarder aussi : {', '.join(en_plus)}"] if en_plus else []
    if j.image:
        dire(f"Image enregistrée : {rel(cible)}", f"Machine : {machine}", *autres,
             f"Ouvre-la en grand. Un défaut : « rendu.py noter --image {nom} --verdict NON_CONFORME --cause \"…\" ». "
             f"Les crédits : « noter --image {nom} --credits N ».")
    else:
        dire(f"Plan enregistré : {rel(cible)}", f"Machine : {machine}",
             f"À regarder en grand : {rel(j.dossier.parent / 'controle')}/{cible.stem}_1_debut.jpg, _2_milieu.jpg, _3_fin.jpg",
             *autres, "Puis « rendu.py noter » : un défaut nommé, ou --rien-a-redire. Les crédits : « noter --credits N ».")
    return ecrit and not manques

def reprendre(a, prod, media):
    """Retrouve le résultat d'un envoi resté sans fichier (plan, image clé ou planche), sans rien renvoyer : lecture du
    travail chez Higgsfield (« generate get », « generate list » : gratuits), téléchargement en entier, mesure,
    inscription."""
    nomme = a.bloc or a.image
    envoyes = []                                # (journal, ses lignes, la ligne) de chaque envoi payant visé
    for j in journaux(prod, media):
        if not ((a.bloc and j.image) or (a.image and not j.image)):
            lignes = ouvrir(j.registre)[0]
            envoyes += [(j, lignes, r) for r in lignes if (r.get("envoye_le") or "").strip()
                        and (not a.bloc or r["bloc"] == a.bloc) and (not a.image or r["fichier"] == a.image)]
    ouverts = [e for e in envoyes if (e[2].get("suivi") or "").startswith(ATTENDU)]
    if nomme:                                   # nommé, un envoi abandonné se reprend aussi : son résultat a pu arriver depuis
        ouverts = ouverts or [e for e in envoyes if (e[2].get("suivi") or "").startswith(ABANDONNE)]
    if len(ouverts) != 1 and not (nomme and ouverts):
        sys.exit(f"Plusieurs envois sans résultat ({', '.join(e[2]['fichier'] for e in ouverts)}) : précise --bloc ou --image."
                 if ouverts else "Aucun envoi sans résultat à reprendre" + (f" pour {nomme}." if nomme else "."))
    j, lignes, r = ouverts[-1]
    registre, cle = j.registre, (r.get("bloc") or r["sujet"], r["fichier"], r["envoye_le"])
    cible, trace = j.dossier / r["fichier"], trace_de(j, r["fichier"])
    if j.image and not cible.is_file():         # image rangée à la main sous sa vraie extension
        autres = [x for x in j.dossier.glob(cible.stem + ".*") if x.suffix.lower() in IMAGES]
        if len(autres) == 1:
            cle = suivre_l_extension(j, cle, autres[0].suffix.lower())
            cible = j.dossier / cle[1]
    abandon = (f"  S'il est perdu, a échoué ou a été refusé : python outils/rendu.py noter {vise(j, cle)} "
               "--verdict NON_CONFORME --cause \"…\", puis vérifie la facturation (higgsfield account transactions).")
    dire(f"Reprise de {cle[1]} (envoyé le {r['envoye_le']}, accord « {r['accord_utilisateur']} ») : rien n'est renvoyé.")
    adresses, travaux, mention = [], [], ""
    if cible.is_file():
        if a.adresse or a.travail:
            sys.exit(f"{rel(cible)} est déjà sur le disque : « reprendre {vise(j, cle)} », sans autre option, le mesure et l'inscrit.")
        mention = "reprise : fichier déjà sur le disque (rangé à la main, ou téléchargé avant un arrêt)"
    elif a.adresse:
        adresses, mention = [a.adresse.strip()], "reprise : adresse donnée à la main"
    else:
        donnes = (a.travail or "").split()
        ids = donnes or r["travail"].split()
        connus = {t: x["fichier"] for x in lignes if x is not r for t in (x.get("travail") or "").split()}
        if any(t in connus for t in ids):
            sys.exit("REFUSÉ : " + " ; ".join(f"le travail {t} est déjà celui de {connus[t]}" for t in ids if t in connus) + ".")
        if not ids:                             # aucun identifiant n'a été lu à l'envoi : le chercher par son prompt
            liste = ["generate", "list", j.filtre, "--size", "50", "--json"]
            code, sortie, erreurs = appeler(liste, delai=300)
            tracer(trace, f"reprise, {' '.join(liste[:3])} : {maintenant()}", f"code de retour : {code}", "--- sortie ---", sortie,
                   "--- erreurs ---", erreurs)
            trouves = [t for t in dict.fromkeys(travaux_du_prompt(objets_json(sortie), r["prompt_exact"])) if t not in connus]
            if len(trouves) != 1:
                alerter(f"« higgsfield generate list » ne désigne pas ce travail ({len(trouves)} travail(aux) portent ce prompt"
                        + (f", code de retour {code}" if code else "") + f"). Réponse brute : {rel(trace)}",
                        (erreurs.strip() or sortie.strip())[-800:],
                        f"  Lis toi-même « higgsfield generate list {j.filtre} », puis :",
                        f"    python outils/rendu.py reprendre {vise(j, cle)} --travail <identifiant>",
                        f"    ou, si tu y lis l'adresse du résultat : reprendre {vise(j, cle)} --adresse <adresse>", abandon)
                sys.exit(1)
            ids, mention = trouves, "reprise : travail retrouvé par son prompt dans « generate list »"
        fraiches, statuts, lus, brut = [], [], [], ""
        for t in ids:                           # un envoi peut avoir rendu plusieurs travaux : chacun est relu
            code, sortie, erreurs = appeler(["generate", "get", t, "--json"], delai=300)
            tracer(trace, f"reprise, generate get {t} : {maintenant()}", f"code de retour : {code}", "--- sortie ---",
                   sortie, "--- erreurs ---", erreurs)
            u, _, st = lire_reponse(sortie)
            fraiches += [x for x in u if x not in fraiches]
            statuts += [x for x in st if x not in statuts] or ([] if code == 0 else [f"code de retour {code}"])
            lus += [t] if code == 0 or u else []
            brut = erreurs.strip() or sortie.strip()
            if donnes and not contient(objets_json(sortie), r["prompt_exact"]):
                mention = "reprise : travail donné à la main, prompt de la ligne non retrouvé dans sa réponse"
        if donnes and not mention:
            mention = "reprise : travail donné à la main"
        gardees = r["adresse_resultat"].split()  # une adresse fraîche vaut mieux que celle gardée, sans en perdre une
        adresses = fraiches if len(fraiches) >= len(gardees) else gardees
        travaux = ids if lus else []
        if not adresses:
            if travaux and travaux != r["travail"].split():
                inscrire(registre, cle, travail=" ".join(travaux), note=mention)
            alerter(f"Pas de résultat à ranger pour le travail {' '.join(ids)}"
                    + (f" : statut « {', '.join(statuts)} »" if statuts else "") + ".", brut[-800:],
                    "  S'il est encore en cours : relance « reprendre » dans quelques minutes (lecture gratuite).",
                    abandon, f"  Réponse brute : {rel(trace)}")
            sys.exit(1)
    try:
        duree = int(r.get("duree_s") or 0)      # la durée demandée à l'envoi, telle que la ligne la garde
    except ValueError:
        duree = 0
    fait = recevoir(j, cle, duree, adresses, travaux, mention)
    if fait and r["suivi"].startswith(ABANDONNE):
        dire("Cet envoi avait été abandonné (NON_CONFORME) : il reste rejeté tant que personne ne le rejuge.")
    sys.exit(0 if fait else 1)

def controler(a, prod, media):
    if not a.bloc:
        sys.exit("controler : --bloc obligatoire")
    plans = json.loads((prod / "plans.json").read_text(encoding="utf-8"))
    b = next((x for x in plans["blocs"] if x["id"] == a.bloc), None) or sys.exit(f"Bloc inconnu : {a.bloc}")
    registre = prod / "registre.csv"
    du_fichier = lambda lignes, nom: [x for x in lignes if x["bloc"] == a.bloc and x["fichier"] == nom]
    rendus = [x for x in ouvrir(registre)[0] if x["bloc"] == a.bloc and x["fichier"].strip()]
    if not rendus:
        sys.exit(f"{a.bloc} : aucun fichier à mesurer.")
    r = rendus[-1]
    if any((x.get("suivi") or "").startswith((ATTENDU, ABANDONNE)) for x in du_fichier(rendus, r["fichier"])):
        sys.exit(f"{a.bloc} : le résultat de {r['fichier']} n'est pas arrivé. « rendu.py reprendre --bloc {a.bloc} » d'abord.")
    clip = media / "clips" / r["fichier"]
    if not clip.is_file():
        sys.exit(f"{rel(clip)} est absent : range le fichier, puis relance.")
    machine, mesures = mesurer(clip, b["duree_s"], media / "controle")
    with verrou():                              # mesuré hors verrou ; seule la ligne de ce fichier change, sur le registre relu
        lignes, champs = ouvrir(registre)
        cibles = du_fichier(lignes, r["fichier"])
        if not cibles:
            sys.exit(f"{a.bloc} : la ligne de {r['fichier']} a disparu du registre pendant la mesure. Rien n'est écrit.")
        cibles[-1]["machine"] = r["machine"] = machine
        enregistrer(registre, lignes, champs)
    print(f"{a.bloc} : {r['fichier']} -> machine : {r['machine']}")
    print("  " + " · ".join(f"{k} = {v}" for k, v in mesures.items()))

def montage_regarde(a, prod, media, blocs, choix):
    """La signature d'une scène porte sur ce que Kamil a regardé : le montage « --a-verifier » de cette scène, dont
    montage.py a écrit la liste exacte des fichiers, avec leur empreinte. Refus si cette liste manque, si le montage
    n'est plus celui de la liste, si un fichier retenu n'y figure pas ou a changé depuis. Rend le nom du montage."""
    liste = liste_montee(media / "sortie", prod.name.upper(), a.scene)
    refaire = (f"python outils/montage.py --episode {a.episode} --scene \"{a.scene}\" --a-verifier, regarde le fichier "
               "produit, puis signe avec le même --scene.")
    try:
        montee = json.loads(liste.read_text(encoding="utf-8"))
        vus = {x["bloc"]: (x["fichier"], x["empreinte"]) for x in montee["plans"]}
        nom, marque = montee["montage"], montee["empreinte"]
    except (OSError, ValueError, KeyError, TypeError):
        sys.exit(f"REFUSÉ : pas de liste des fichiers montés ({rel(liste)}) : rien ne dit ce qui a été regardé. "
                 "Monte d'abord la scène : " + refaire)
    ecarts = []
    if not (liste.parent / nom).is_file() or empreinte(liste.parent / nom) != marque:
        ecarts.append(f"le montage {nom} est absent, ou n'est plus celui de la liste")
    for b in blocs:
        retenu, vu = choix[b["id"]], vus.get(b["id"])
        if not vu or vu[0] != retenu:
            ecarts.append(f"{b['id']} : {retenu} est retenu, le montage montrait {vu[0] if vu else 'autre chose (bloc absent)'}")
        elif not (media / "clips" / retenu).is_file() or empreinte(media / "clips" / retenu) != vu[1]:
            ecarts.append(f"{b['id']} : {retenu} a changé depuis le montage, ou n'est plus sur le disque")
    if ecarts:
        sys.exit("REFUSÉ : la signature porte sur ce que tu as regardé, et la scène n'est plus celle du montage.\n  "
                 + "\n  ".join(ecarts) + "\nRemonte la scène : " + refaire)
    return f"{nom}, monté le {montee.get('date', '?')}"

def noter_image(a, prod, media):
    """Crédits d'une image payée, ou défaut nommé (qui abandonne aussi un envoi resté sans résultat). Sous `verrou()`.
    Une image ne se déclare pas bonne ici : une planche s'adopte par Kamil seul, qui la copie dans planches/."""
    if (a.par or a.rien_a_redire or a.fichier or a.bloc or a.scene or a.accord or a.modele_note or a.resolution_donnee
            or a.verdict not in (None, "NON_CONFORME") or (a.verdict is None and a.credits is None)):
        sys.exit("noter --image FICHIER : --credits N, ou --verdict NON_CONFORME --cause \"…\". Une image ne se déclare "
                 "pas bonne par l'outil : Kamil adopte une planche en la copiant dans production/elements/planches/, "
                 "et approuve une image clé en la donnant à --image-debut.")
    if a.verdict and not (a.cause or "").strip():
        sys.exit("NON_CONFORME : --cause obligatoire.")
    trouvees = [(j, lignes, r) for j in journaux(prod, media)[1:] for lignes in [ouvrir(j.registre)[0]]
                for r in lignes if r["fichier"] == a.image]
    if len(trouvees) != 1:
        sys.exit(f"{a.image} : " + ("aucune image de ce nom" if not trouvees else "plusieurs lignes portent ce nom")
                 + f" dans {rel(prod / 'images_cles.csv')} ni {rel(JOURNAL_PLANCHES)} (autre épisode : --episode N).")
    j, lignes, r = trouvees[0]
    if a.verdict:
        if r["verdict"].strip():                # second avis : le premier reste lisible
            r["note"] = " | ".join(x for x in (r["note"].strip(), f"avis du {r['date']} : {r['cause_du_rejet']}") if x)
        r.update(verdict="NON_CONFORME", cause_du_rejet=a.cause.strip(), date=AUJOURD_HUI())
        if r["suivi"].startswith(ATTENDU):
            r["suivi"] = A_VERIFIER             # abandon nommé d'un envoi sans résultat : la porte se rouvre
    if a.credits is not None:
        r["credits"] = f"{a.credits:g}"
        if r["suivi"].startswith(ABANDONNE):
            r["suivi"] = CREDITS_NOTES
    enregistrer(j.registre, lignes, COLONNES_IMAGES)
    print(f"{a.image} -> " + " · ".join(x for x in (r["verdict"], f"crédits : {r['credits']}" if r["credits"] else "") if x))
    if r["suivi"] == A_VERIFIER:
        print("Envoi sans résultat, abandonné : l'essai reste compté. Vérifie la facturation (higgsfield generate list, "
              f"higgsfield account transactions), puis note-la : « noter --image {a.image} --credits N » (0 si rien n'a été "
              f"débité).\nSi le résultat arrive plus tard : « rendu.py reprendre --image {a.image} ».")
    elif not r["credits"].strip():
        print("Crédits non notés pour cette image : ajoute --credits N (consommation lue dans Higgsfield).")

def noter(a, prod, media):
    """Appelé sous `verrou()` (voir main) : le registre est relu, une ligne change, il est récrit d'un coup."""
    registre = prod / "registre.csv"
    lignes, champs = ouvrir(registre)
    if a.par:
        signature(a)
    if a.scene:                 # Kamil a regardé la scène montée : chaque plan retenu reçoit sa signature
        if a.verdict != "CONFORME" or not a.par:
            sys.exit("REFUSÉ : --scene sert à la vérification de Kamil (--verdict CONFORME --par Kamil). "
                     "Un rejet se note plan par plan, avec --bloc et --cause.")
        plans = json.loads((prod / "plans.json").read_text(encoding="utf-8"))
        choix = retenus(lignes, lot(prod))
        blocs = scene(plans, a.scene)
        sans = [b["id"] for b in blocs if b["id"] not in choix]
        if sans:
            sys.exit(f"Scène incomplète : aucun plan retenu pour {', '.join(sans)}.")
        montage = montage_regarde(a, prod, media, blocs, choix)
        for b in blocs:
            r = [x for x in lignes if x["bloc"] == b["id"] and x["fichier"] == choix[b["id"]]][-1]
            if r["verdict"].strip() not in ("", "non rendu"):
                r = nouvelle_ligne(lignes, r, MEME_FICHIER)
            r.update(verdict="CONFORME", cause_du_rejet="", valide_par=a.par, date=AUJOURD_HUI(),
                     note=f"vérifié sur la scène montée « {b['scene']} » ({montage})")
        enregistrer(registre, lignes, champs)
        print(f"{len(blocs)} plans vérifiés à la main par {a.par} : {blocs[0]['id']} à {blocs[-1]['id']}, "
              f"tels que montés dans {montage}.")
        return
    if not a.bloc:
        sys.exit("noter : --bloc (ou --scene pour la vérification de Kamil) obligatoire")
    du_bloc = [r for r in lignes if r["bloc"] == a.bloc]
    if not du_bloc:
        sys.exit(f"Bloc inconnu : {a.bloc}")
    if a.fichier:
        if not (a.accord or "").strip():
            sys.exit("noter --fichier : --accord obligatoire")
        r = du_bloc[-1] if not du_bloc[-1]["fichier"].strip() else nouvelle_ligne(lignes, du_bloc[-1])
        r.update({c: "" for c in REMIS_A_VIDE})
        r.update(fichier=a.fichier, accord_utilisateur=a.accord.strip(), modele=a.modele_note or "",
                 resolution=a.resolution_donnee or "", references="", image_debut="",
                 prompt_exact="(fait hors de rendu.py : prompt, images jointes et date d'envoi non connus d'ici)")
        if not (media / "clips" / a.fichier).is_file():
            print(f"Attention : {a.fichier} n'est pas encore dans {rel(media / 'clips')}.")
        else:
            print(f"Mesure-le : « rendu.py controler --bloc {a.bloc} ».")
    else:
        rendus = [x for x in du_bloc if x["fichier"].strip()]
        if not rendus:
            sys.exit(f"{a.bloc} : aucun fichier à juger.")
        r = rendus[-1]
    # la ligne écrite à l'envoi de ce fichier, si rendu.py l'a envoyé : son suivi dit si le résultat est arrivé
    envoi = next((x for x in du_bloc if x["fichier"] == r["fichier"] and (x.get("envoye_le") or "").strip()), None)
    sans_resultat = envoi is not None and envoi["suivi"].startswith((ATTENDU, ABANDONNE))
    if a.rien_a_redire:
        machine = etat([x for x in du_bloc if x["fichier"] == r["fichier"]] or [r])["machine"]
        if not machine:
            sys.exit(f"REFUSÉ : la machine n'a pas validé ce fichier (« {r['machine'] or 'non mesuré'} »). "
                     "Nomme le défaut (NON_CONFORME --cause), ou laisse Kamil regarder.")
        r["agent"] = f"{RIEN_A_REDIRE} aux trois instants, {AUJOURD_HUI()}"
    if a.verdict:
        if a.verdict == "CONFORME" and not a.par:
            sys.exit("CONFORME : --par avec le nom d'une personne (Kamil), dans son propre terminal.")
        if a.verdict == "NON_CONFORME" and not (a.cause or "").strip():
            sys.exit("NON_CONFORME : --cause obligatoire.")
        if a.verdict == "CONFORME" and sans_resultat:
            sys.exit(f"REFUSÉ : le résultat de {r['fichier']} n'est pas arrivé, il n'y a rien à déclarer bon. "
                     f"« rendu.py reprendre --bloc {a.bloc} » d'abord.")
        if r["verdict"].strip() not in ("", "non rendu"):      # second avis : l'ancien verdict reste lisible
            r = nouvelle_ligne(lignes, r, MEME_FICHIER)
        if a.modele_note:
            r["modele"] = a.modele_note
        if a.verdict == "CONFORME" and not r["modele"].strip():
            sys.exit("CONFORME : précise --modele.")
        r.update(verdict=a.verdict, cause_du_rejet=a.cause or "", valide_par=a.par or "", date=AUJOURD_HUI())
        if envoi is not None and envoi["suivi"].startswith(ATTENDU) and regard(r):
            envoi["suivi"] = A_VERIFIER             # abandon nommé d'un envoi sans résultat : la porte se rouvre
    if a.credits is not None:
        next(x for x in lignes if x["bloc"] == a.bloc and x["fichier"] == r["fichier"])["credits"] = f"{a.credits:g}"
        if envoi is not None and envoi["suivi"].startswith(ABANDONNE):
            envoi["suivi"] = CREDITS_NOTES
    enregistrer(registre, lignes, champs)
    print(f"{a.bloc} : {r['fichier'] or '(sans fichier)'} -> {r['verdict'] or r['agent'] or 'à regarder'}")
    if envoi is not None and envoi["suivi"] == A_VERIFIER:
        print(f"Envoi sans résultat, abandonné : la prise reste comptée. Vérifie la facturation (higgsfield generate list, "
              f"higgsfield account transactions), puis note-la : « noter --bloc {a.bloc} --credits N » (0 si rien n'a été débité).\n"
              f"Si le résultat arrive plus tard : « rendu.py reprendre --bloc {a.bloc} ».")
    if r["fichier"].strip() and not any(x["credits"].strip() for x in lignes if x["fichier"] == r["fichier"]):
        print("Crédits non notés pour ce fichier : ajoute --credits N (consommation lue dans Higgsfield).")

def signer_un_lot(a, prod):
    """Le lot est l'exception à « un rendu à la fois », et il se signe : qui, pourquoi, quels blocs."""
    signature(a)
    if not (a.motif or "").strip():
        sys.exit("lot : --motif obligatoire (pourquoi ce lot).")
    plans = json.loads((prod / "plans.json").read_text(encoding="utf-8"))
    connus = {b["id"] for b in plans["blocs"]}
    blocs = [b["id"] for b in scene(plans, a.scene)] if a.scene else (a.blocs or "").split()
    inconnus = [b for b in blocs if b not in connus]
    if not blocs or inconnus:
        sys.exit("lot : --scene \"3.\" ou --blocs \"EP01_009 EP01_010\"" + (f" (inconnus : {inconnus})" if inconnus else ""))
    journal(prod / "lots.csv", ["date", "par", "motif", "blocs"], [AUJOURD_HUI(), a.par, a.motif.strip(), " ".join(blocs)])
    print(f"Lot signé par {a.par} : {len(blocs)} blocs avancent sur le regard de l'agent. "
          "Chaque envoi demande toujours --accord, et la publication ta vérification.")

def image(a, j, sujet, prompt, refs, quoi):
    """Une image payante (image clé, planche) suit le chemin d'un plan : estimation avec --cout, accord, porte, trois
    essais par sujet, ligne écrite au journal AVANT l'envoi, numéro pris d'après le journal, reprise sans repayer.
    `refs` : [(élément, image jointe)]. Rend True si l'image est rangée et inscrite, None si rien n'est parti."""
    args = ["generate", "create", a.modele_note or "nano_banana_flash", "--prompt", prompt, "--aspect_ratio", "16:9",
            "--resolution", a.resolution_donnee or "2k"]
    for _, img in refs:
        args += ["--image-references", rel(img)]
    if a.cout:
        return estimer(a, args, j.envois / "estimations.txt", quoi)
    if not (a.accord or "").strip():
        print("Rien n'est parti (pas de --accord). Estimation du coût : --cout.")
        return None
    # --- tout ce qui peut refuser ou échouer se joue ICI, avant le moindre envoi ---
    accord = accord_donne(a, quoi)
    if a.credits is not None:
        sys.exit("--credits se note après le rendu, une fois la consommation lue dans Higgsfield (« noter --image … --credits N »).")
    absentes = [rel(img) for _, img in refs if not img.is_file()]
    if absentes:
        sys.exit(f"REFUSÉ : image de référence absente du disque ({', '.join(absentes)}). Sans elle, le modèle inventerait "
                 "le sujet. Rien n'est parti.")

    def controler_le_journal():
        """Ce que la porte et le journal opposent à cet envoi. Joué deux fois, comme pour un plan : tout de suite,
        puis sous verrou, sur le journal relu, juste avant d'écrire la ligne. Rend (lignes, nom prévu, mentions)."""
        fermee = porte_fermee()
        if fermee:
            sys.exit(fermee)
        try:
            lignes, champs = ouvrir(j.registre)
        except (OSError, csv.Error) as e:
            sys.exit(f"{rel(j.registre)} ne se lit pas ({e}). Rien n'est parti : corrige, puis relance.")
        if champs and champs != COLONNES_IMAGES:
            sys.exit(f"{rel(j.registre)} n'a pas les colonnes d'un journal d'images (« sujet », « fichier », …). Rien n'est "
                     "parti : range ce fichier ailleurs, puis relance.")
        essais = [r["fichier"] for r in lignes if r["sujet"] == sujet and r["fichier"].strip()]   # un envoi sans résultat en est un
        mentions = []
        if len(essais) >= 3:
            if not a.encore:
                sys.exit(f"{sujet} : déjà {len(essais)} essais d'image payés. Pas un de plus sans décision de Kamil "
                         "(--encore, inscrit dans la ligne).")
            mentions.append(f"--encore : essai n° {len(essais) + 1}, au-delà de trois")
        pris, n = {Path(r["fichier"]).stem for r in lignes}, len(essais) + 1
        while f"{sujet}_v{n}" in pris or any(j.dossier.glob(f"{sujet}_v{n}.*")):
            n += 1                              # jamais deux images payées sous le même nom
        return lignes, f"{sujet}_v{n}.png", mentions

    controler_le_journal()
    if j.registre.exists():
        inscriptible(j.registre)
    for dossier in (j.registre.parent, j.dossier, j.envois):
        try:
            dossier.mkdir(parents=True, exist_ok=True)
            essai = dossier / f".essai_{os.getpid()}"
            essai.write_bytes(b"")
            essai.unlink()
        except OSError as e:
            sys.exit(f"{rel(dossier)} n'est pas inscriptible ({e}). Rien n'est parti : corrige, puis relance.")
    version = version_de_la_commande()
    joints = [f"{el}={rel(img)}#{empreinte(img)}" for el, img in refs]
    quand = maintenant()
    try:
        with verrou():                          # la ligne d'envoi : elle ferme la porte et compte comme un essai
            lignes, nom, mentions = controler_le_journal()
            lignes.append(dict(sujet=sujet, fichier=nom, prompt_exact=prompt, references=" ".join(joints), modele=args[2],
                               resolution=args[args.index("--resolution") + 1], accord_utilisateur=accord, envoye_le=quand,
                               suivi=ATTENDU, note=" | ".join(mentions)))
            enregistrer(j.registre, lignes, COLONNES_IMAGES)
    except OSError as e:
        sys.exit(f"Ligne d'envoi non écrite dans {rel(j.registre)} ({e}). Rien n'est parti : corrige, puis relance.")
    if not envoyer(a, j, (sujet, nom, quand), args, version):
        sys.exit(1)
    return True

def cle(a, prod, media):
    """Image fixe du plan, avec les mêmes images jointes : on juge l'identité et le décor avant de payer la vidéo.
    C'est le remède le mieux mesuré de l'ancien projet : 4 plans sur 6 passés de faux à justes par une image de scène."""
    if not a.bloc:
        sys.exit("cle : --bloc obligatoire")
    b, refs, manquantes, persos, _, _, _, _ = preparer(a, prod, media)
    prompt = composition.composer(b["composition"], [el for el, _ in refs], image_fixe=True)
    print(f"Image clé {b['id']} · {a.modele_note or 'nano_banana_flash'} {a.resolution_donnee or '2k'} · {len(refs)} image(s) "
          "jointe(s)" + (f" · sans image : {', '.join(manquantes)}" if manquantes else ""))
    for i, (el, img) in enumerate(refs, 1):
        print(f"  image {i} : {el:<13} {rel(img)}")
    print(prompt)
    if (a.accord or "").strip() and not a.cout:
        sans_visuel(manquantes, persos)
    if image(a, journaux(prod, media)[1], b["id"], prompt, refs, b["id"]):
        dire(f"Si Kamil approuve cette image clé : « rendu.py lancer --bloc {b['id']} --image-debut <ce fichier> ».")

def planche(a, prod, media):
    catalogue = {e["element"]: e for e in lire_json("production/elements/elements.json")}
    e = catalogue.get(a.element) or sys.exit(f"Element inconnu : {a.element}. Voir production/elements/elements.json")
    perso = {p["element"]: p for p in lire_json("canon/personnages.json")}.get(a.element, {})
    ref = perso.get("image_reference")
    prompt = e["prompt_planche"].replace('"', "'").replace("\n", " ")
    if ref:                                     # un duo reste un duo (constat C-08)
        prompt = (("@Image 1 shows the two characters: keep their exact designs, colours and proportions, and replace the "
                   "backdrop. " if perso.get("effectif") == 2 else
                   "@Image 1 is the character: keep its exact design, colours and proportions, and replace its backdrop. ")
                  + prompt)
    print(f"Planche {a.element} · {a.modele_note or 'nano_banana_flash'} {a.resolution_donnee or '2k'} · image jointe : "
          f"{ref or 'aucune'}\n{prompt}")
    if image(a, journaux(prod, media)[2], a.element, prompt, [(a.element, RACINE / ref)] if ref else [], f"la planche {a.element}"):
        dire(f"S'il te convient, Kamil le copie en {rel(PLANCHES)}/{a.element}.png (ou .jpg) : lui seul adopte une planche.")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["voir", "lancer", "reprendre", "controler", "noter", "lot", "planche", "cle"])
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--bloc")
    ap.add_argument("--image", help="noter, reprendre : nom du fichier d'une image payée (image clé ou planche)")
    ap.add_argument("--scene", help="début du titre de la scène, par exemple \"3.\"")
    ap.add_argument("--blocs", help="lot : identifiants séparés par des espaces")
    ap.add_argument("--motif", help="lot : pourquoi")
    ap.add_argument("--modele", dest="modele_note", help="seedance_2_5 par défaut pour un plan, nano_banana_flash pour une image")
    ap.add_argument("--resolution", help="720p par défaut pour un plan, 2k pour une image")
    ap.add_argument("--accord")
    ap.add_argument("--verdict", choices=["CONFORME", "NON_CONFORME", "NON_MESURE"])
    ap.add_argument("--rien-a-redire", action="store_true", help="l'agent a regardé début, milieu et fin")
    ap.add_argument("--cause")
    ap.add_argument("--par")
    ap.add_argument("--credits", type=float)
    ap.add_argument("--fichier")
    ap.add_argument("--element")
    ap.add_argument("--cout", action="store_true", help="voir, cle, planche : demander l'estimation à l'outil (ne génère "
                    "rien ; téléverse les fichiers joints, donc --accord s'il y en a)")
    ap.add_argument("--image-debut", help="image de départ 16:9 approuvée par Kamil")
    ap.add_argument("--sans-image-debut", action="store_true")
    ap.add_argument("--sans-fiches", action="store_true", help="avec une image de départ : ne pas joindre les personnages")
    ap.add_argument("--sans-decor", action="store_true", help="ne pas joindre la planche du décor")
    ap.add_argument("--audio", help="voix du bloc (wav), jointe comme référence sonore")
    ap.add_argument("--encore", action="store_true",
                    help="dépasser trois prises, ou refaire un bloc déjà vérifié : décision de Kamil, inscrite dans la ligne")
    ap.add_argument("--attente", type=int, default=30, metavar="MINUTES",
                    help="temps laissé à la commande pour rendre le résultat (--wait-timeout) ; 30 par défaut")
    ap.add_argument("--travail", help="reprendre : identifiant du travail, lu dans « higgsfield generate list »")
    ap.add_argument("--adresse", help="reprendre : adresse du résultat, lue dans « higgsfield generate get <id> »")
    a = ap.parse_args()
    a.modele = a.modele_note or "seedance_2_5"
    a.resolution_donnee, a.resolution = a.resolution, a.resolution or "720p"
    if a.attente < 1:
        sys.exit("--attente : au moins 1 minute.")
    nom = f"ep{a.episode:02d}"
    prod, media = RACINE / "production" / nom, RACINE / "media" / nom
    if a.action == "planche":
        if not a.element:
            sys.exit("planche : --element obligatoire")
        return planche(a, prod, media)
    if not (prod / "plans.json").is_file():
        sys.exit(f"{nom} n'est pas découpé : écris production/{nom}/decoupage.txt puis lance construire.py")
    if a.action == "lot":
        return signer_un_lot(a, prod)
    if a.action == "noter":                     # lecture, décision et écriture sous un seul verrou court
        with verrou():
            return (noter_image if a.image else noter)(a, prod, media)
    return {"cle": cle, "controler": controler, "reprendre": reprendre}.get(a.action, lancer)(a, prod, media)

if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:      # sortie coupée (« | head ») pendant l'affichage, donc avant tout envoi payant
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(1)
    except Verrouille as e:
        sys.exit(str(e))
