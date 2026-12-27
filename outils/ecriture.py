#!/usr/bin/env python3
"""Écrire le registre et les journaux sans rien perdre. Utilisé par rendu.py et construire.py.

Toute écriture suit le même chemin : un verrou exclusif court (un fichier créé en mode exclusif), une relecture
du fichier, la modification voulue, puis une écriture atomique (fichier provisoire, renommé d'un coup).
Deux outils lancés en même temps ne s'écrasent donc pas, et une lecture ne voit jamais un fichier à moitié écrit.
Le verrou est unique pour tout le dépôt : la porte « un rendu à la fois » se juge sur tous les épisodes.
"""
import contextlib, csv, datetime, hashlib, io, os, sys, time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
COLONNES = ["bloc", "scene", "duree_s", "elements", "references", "decor", "version", "modele", "resolution", "fichier",
            "prompt_exact", "image_debut", "graine", "credits", "accord_utilisateur",
            "envoye_le", "travail", "adresse_resultat", "suivi",      # l'envoi payant : quand, quel travail, où en est-il
            "machine", "agent", "verdict", "cause_du_rejet", "valide_par", "date", "note"]
# Journal d'une image payante (image clé : production/epNN/images_cles.csv ; planche : planches/essais/journal.csv).
COLONNES_IMAGES = ["sujet", "fichier", "prompt_exact", "references", "modele", "resolution", "credits", "accord_utilisateur",
                   "envoye_le", "travail", "adresse_resultat", "suivi", "machine", "verdict", "cause_du_rejet", "date", "note"]
VERROU = RACINE / "production" / "ecriture.verrou"
PERIME_S = 30                # une écriture dure quelques millisecondes : au-delà, l'outil qui tenait le verrou a planté

class Verrouille(OSError):
    """Le verrou d'écriture n'a pas pu être pris."""

def maintenant():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")

@contextlib.contextmanager
def verrou(attente_s=45):
    """Un seul outil écrit à la fois. Ne s'emboîte pas. Un verrou resté après un plantage est signalé puis repris."""
    fin = time.monotonic() + attente_s
    while True:
        try:
            VERROU.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(VERROU, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            pass
        except PermissionError as e:             # Windows : le verrou d'un autre outil est en train de disparaître
            if not VERROU.exists():
                raise Verrouille(f"Impossible de poser le verrou {VERROU} ({e}) : le dossier production/ doit être inscriptible.")
        try:
            age = time.time() - VERROU.stat().st_mtime
            qui = VERROU.read_text(encoding="utf-8", errors="replace").strip() or "inconnu"
        except OSError:
            continue                             # il vient d'être retiré : on réessaie tout de suite
        if age > PERIME_S:
            sys.stderr.write(f"VERROU ANCIEN : {VERROU.name} est resté en place ({qui}, il y a {age:.0f} s). L'outil qui "
                             "le tenait a dû planter : verrou repris. Relis la dernière ligne du registre.\n")
            with contextlib.suppress(OSError):
                os.unlink(VERROU)
            continue
        if time.monotonic() > fin:
            raise Verrouille(f"Une autre écriture est en cours ({qui}). Relance dans quelques secondes ; si rien d'autre "
                             f"ne tourne, le verrou sera repris de lui-même {PERIME_S} s après sa pose.")
        time.sleep(0.05)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(f"processus {os.getpid()}, {maintenant()}, {' '.join(sys.argv[1:2]) or Path(sys.argv[0]).name}")
        yield
    finally:
        with contextlib.suppress(OSError):
            os.unlink(VERROU)

def empreinte(path):
    """Dix caractères qui changent dès que le fichier change."""
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for morceau in iter(lambda: fh.read(1 << 20), b""):
            h.update(morceau)
    return h.hexdigest()[:10]

def ouvrir(path):
    """(lignes, colonnes) d'un fichier CSV du dépôt. Un journal d'images absent, ou d'avant, prend ses colonnes d'ici."""
    if not Path(path).is_file():
        return [], None
    with open(path, encoding="utf-8-sig", newline="") as fh:
        lecteur = csv.DictReader(fh, delimiter=";")
        lignes, champs = list(lecteur), lecteur.fieldnames
    if "sujet" in (champs or []) and champs != COLONNES_IMAGES:
        lignes, champs = [{c: r.get(c) or "" for c in COLONNES_IMAGES} for r in lignes], COLONNES_IMAGES
    return lignes, champs

def remplacer(path, texte):
    """Écriture atomique : le fichier est entier avant de prendre son nom."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", newline="", encoding="utf-8-sig") as fh:
        fh.write(texte)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)

def enregistrer(path, lignes, champs):
    """Réécrit un CSV d'un coup. À appeler sous `verrou()`, sur des lignes relues sous ce même verrou."""
    tampon = io.StringIO(newline="")
    w = csv.DictWriter(tampon, fieldnames=champs, delimiter=";", lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(lignes)
    remplacer(path, tampon.getvalue())

def journal(path, entete, ligne):
    """Ajoute une ligne à un journal (lots, images), sous verrou et d'un coup."""
    with verrou():
        path = Path(path)
        ancien = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
        tampon = io.StringIO(newline="")
        w = csv.writer(tampon, delimiter=";", lineterminator="\n")
        if not ancien.strip():
            w.writerow(entete)
        w.writerow(ligne)
        remplacer(path, ancien + ("" if ancien.endswith("\n") or not ancien else "\n") + tampon.getvalue())
