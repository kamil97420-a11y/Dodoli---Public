#!/usr/bin/env python3
"""Studio local : les plans d'un épisode rendus par ComfyUI sur CETTE machine, sans aucun service en ligne.

  python outils/studio.py installer --comfy CHEMIN/ComfyUI     # télécharge une fois les trois modèles (12,7 Go)
  python outils/studio.py plan   [--secondes 60]               # ce qui serait rendu, sans rien calculer
  python outils/studio.py scene  [--secondes 60]               # rend, assemble et mesure ; reprend où il s'est arrêté

Ce sont des ESSAIS : tout va dans travail/studio/ (hors git). Le registre de production n'est pas touché et aucun
plan n'est déclaré bon : seul Kamil le fait. ComfyUI doit tourner (voir docs/studio_local.md).
"""
import argparse, hashlib, json, shutil, subprocess, sys, time, urllib.parse, urllib.request, uuid
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "outils"))
sys.dont_write_bytecode = True
from composition import composer_local                                       # noqa: E402
from rendu import images_du_plan                                             # noqa: E402

LOCAL = ("127.0.0.1", "localhost", "::1")
IPS = 16                                    # images par seconde du modèle ; le montage sort en 24
MAX_IMAGES = 49                             # un segment : 3 s (81 images ont saturé 15 Go) ; --segment le change
# Licences : Wan 2.1 (1.3B) et Causal Forcing sont en Apache 2.0, usage commercial permis.
HF = "https://huggingface.co/Comfy-Org/"
MODELES = [
    ("models/diffusion_models/causal_forcing-framewise.safetensors",
     HF + "Causal-Forcing-Framewise/resolve/main/split_files/diffusion_models/causal_forcing-framewise.safetensors",
     "408c67a8c6725756f5be2c5cf2d5c584c15dd147f5a0c458be62dcb3efb78477"),
    ("models/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors",
     HF + "Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors",
     "c3355d30191f1f066b26d93fba017ae9809dce6c627dda5f6a66eaa651204f68"),
    ("models/vae/wan_2.1_vae.safetensors",
     HF + "Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors",
     "2fc39d31359a4b0a64f55876d8ff7fa8d780956ae2cb13463b0223e15148976b"),
]
NEGATIF = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，"
           "多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走")


def workflow(texte, largeur, hauteur, images, graine, depart, prefixe):
    """Workflow au format API, câblé comme le modèle officiel « causal forcing » de ComfyUI (4 étapes, cfg 1)."""
    w = {
        "1": ("UNETLoader", {"unet_name": "causal_forcing-framewise.safetensors", "weight_dtype": "default"}),
        "2": ("CLIPLoader", {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan"}),
        "3": ("VAELoader", {"vae_name": "wan_2.1_vae.safetensors"}),
        "4": ("CLIPTextEncode", {"clip": ["2", 0], "text": texte}),
        "5": ("CLIPTextEncode", {"clip": ["2", 0], "text": NEGATIF}),
    }
    taille = {"width": largeur, "height": hauteur, "length": images, "batch_size": 1}
    if depart:
        w["6"] = ("LoadImage", {"image": depart})
        w["7"] = ("ARVideoI2V", {"model": ["1", 0], "vae": ["3", 0], "start_image": ["6", 0], **taille})
        modele, latent = ["7", 0], ["7", 1]
    else:
        w["7"] = ("EmptyARVideoLatent", taille)
        modele, latent = ["1", 0], ["7", 0]
    w.update({
        "8": ("RandomNoise", {"noise_seed": graine}),
        "9": ("SamplerARVideo", {"num_frame_per_block": 1}),
        "10": ("BasicScheduler", {"model": modele, "scheduler": "simple", "steps": 4, "denoise": 1.0}),
        "11": ("CFGGuider", {"model": modele, "positive": ["4", 0], "negative": ["5", 0], "cfg": 1.0}),
        "12": ("SamplerCustomAdvanced", {"noise": ["8", 0], "guider": ["11", 0], "sampler": ["9", 0],
                                         "sigmas": ["10", 0], "latent_image": latent}),
        "13": ("VAEDecode", {"samples": ["12", 0], "vae": ["3", 0]}),
        "14": ("CreateVideo", {"images": ["13", 0], "fps": float(IPS)}),
        "15": ("SaveVideo", {"video": ["14", 0], "filename_prefix": prefixe, "format": "auto", "codec": "auto"}),
    })
    return {k: {"class_type": c, "inputs": i} for k, (c, i) in w.items()}


class Comfy:
    def __init__(self, adresse):
        if urllib.parse.urlsplit(adresse).hostname not in LOCAL:
            sys.exit(f"REFUSÉ : {adresse} n'est pas cette machine. Le studio ne parle qu'à un ComfyUI local.")
        self.base = adresse.rstrip("/")
        self.ouvrir = urllib.request.build_opener(urllib.request.ProxyHandler({})).open   # jamais de mandataire

    def _json(self, chemin, donnees=None, entetes=None):
        req = urllib.request.Request(self.base + chemin, data=donnees, headers=entetes or {})
        try:
            with self.ouvrir(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            sys.exit(f"ComfyUI refuse {chemin} : {e.code} {e.read().decode(errors='replace')[:2000]}")
        except OSError as e:
            sys.exit(f"ComfyUI ne répond pas sur {self.base} ({e}). Démarre-le : docs/studio_local.md")

    def televerser(self, image):
        nom = hashlib.sha256(image.read_bytes()).hexdigest()[:16] + image.suffix.lower()
        bord = uuid.uuid4().hex
        corps = (f'--{bord}\r\nContent-Disposition: form-data; name="image"; filename="{nom}"\r\n'
                 f"Content-Type: application/octet-stream\r\n\r\n").encode() + image.read_bytes() \
            + f'\r\n--{bord}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{bord}--\r\n'.encode()
        return self._json("/upload/image", corps, {"Content-Type": f"multipart/form-data; boundary={bord}"})["name"]

    def deja_envoye(self, w):
        """Le même calcul, encore en file ou déjà fait : une coupure de ce script ne le fait pas recommencer."""
        file = self._json("/queue")
        for e in file.get("queue_running", []) + file.get("queue_pending", []):
            if e[2] == w:
                return e[1]
        for travail, h in self._json("/history").items():
            if h.get("prompt", [None] * 3)[2] == w and h.get("status", {}).get("status_str") != "error":
                return travail

    def rendre(self, w, sortie, limite_s):
        travail = self.deja_envoye(w)
        if not travail:
            corps = json.dumps({"prompt": w, "client_id": uuid.uuid4().hex}).encode()
            travail = self._json("/prompt", corps, {"Content-Type": "application/json"})["prompt_id"]
        fin = time.time() + limite_s
        while time.time() < fin:
            h = self._json(f"/history/{travail}").get(travail)
            if h:
                if h.get("status", {}).get("status_str") == "error":
                    sys.exit(f"ComfyUI a échoué (travail {travail}) : {json.dumps(h['status'])[:2000]}")
                fichiers = [f for o in h.get("outputs", {}).values() for v in o.values() if isinstance(v, list)
                            for f in v if isinstance(f, dict) and str(f.get("filename", "")).endswith((".mp4", ".webm"))]
                if not fichiers:
                    sys.exit(f"Aucune vidéo dans la réponse (travail {travail}).")
                q = urllib.parse.urlencode({k: fichiers[0].get(k, "") for k in ("filename", "subfolder", "type")})
                partiel = sortie.with_suffix(".part")
                with self.ouvrir(f"{self.base}/view?{q}", timeout=600) as r, open(partiel, "wb") as fh:
                    shutil.copyfileobj(r, fh)
                partiel.replace(sortie)
                return
            time.sleep(2)
        sys.exit(f"Délai dépassé (travail {travail}). ComfyUI calcule peut-être encore ; --limite-min pour attendre plus.")


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg : " + r.stderr[-1500:])


def segments(duree_s, maximum=MAX_IMAGES):
    """Découpe un plan en segments (longueurs 4k+1, imposées par le modèle)."""
    reste, liste = duree_s * IPS, []
    while reste > 0:
        neuves = min(reste, maximum - 1)
        liste.append((neuves + 2) // 4 * 4 + 1)
        reste -= neuves
    return liste


def plans(episode, secondes, maximum=MAX_IMAGES):
    blocs = json.loads((RACINE / f"production/ep{episode:02d}/plans.json").read_text(encoding="utf-8"))["blocs"]
    persos = {p["element"]: p for p in json.loads((RACINE / "canon/personnages.json").read_text(encoding="utf-8"))}
    total = 0
    for b in blocs:
        if total >= secondes:
            return
        total += b["duree_s"]
        presents = [el for el in b["references"] if el in persos]
        image = None
        if presents:            # l'identité d'abord : on part de l'image du premier personnage cité
            trouvees = dict(images_du_plan(b, persos, False, [r for r in b["references"] if r != presents[0]])[0])
            image = trouvees.get(presents[0]) or sys.exit(f"{b['id']} : {presents[0]} n'a pas d'image de référence.")
        yield b, image, presents, segments(b["duree_s"], maximum)


def mesurer(video):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf",
                        "freezedetect=n=0.003:d=2,blackdetect=d=0.5:pix_th=0.05", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True).stdout.strip()
    return {"duree_s": round(float(d or 0), 2), "images_figees": r.stderr.count("freeze_start"),
            "noirs": r.stderr.count("black_start")}


def scene(a):
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("ffmpeg et ffprobe sont nécessaires.")
    comfy = Comfy(a.adresse)
    dossier = RACINE / "travail" / "studio" / a.nom
    dossier.mkdir(parents=True, exist_ok=True)
    precedent, rapport = None, []
    for b, image, presents, longueurs in plans(a.episode, a.secondes, a.segment):
        texte, morceaux, secondes = composer_local(b["composition"]), [], []
        depart = precedent if b["image_de_debut"] and precedent else image
        for i, n in enumerate(longueurs):
            graine = a.graine + int(b["id"].split("_")[1]) * 10 + i
            if i:
                depart = dossier / f"{b['id']}_s{i - 1}_fin.png"
                ffmpeg("-sseof", "-0.2", "-i", morceaux[-1], "-update", "1", "-q:v", "1", depart)
            cle = hashlib.sha256(json.dumps([texte, a.largeur, a.hauteur, n, graine,
                                             hashlib.sha256(depart.read_bytes()).hexdigest() if depart else None])
                                 .encode()).hexdigest()[:12]
            sortie = dossier / f"{b['id']}_s{i}_{cle}.mp4"
            if not sortie.exists():              # reprise : un segment déjà rendu à l'identique n'est pas refait
                print(f"{b['id']} segment {i + 1}/{len(longueurs)} : {n} images…", flush=True)
                t = time.time()
                nom = comfy.televerser(depart) if depart else None
                comfy.rendre(workflow(texte, a.largeur, a.hauteur, n, graine, nom, f"studio/{b['id']}_{cle}"),
                             sortie, a.limite_min * 60)
                secondes.append(round(time.time() - t))
                print(f"  fait en {secondes[-1]} s", flush=True)
            morceaux.append(sortie)
        plan = dossier / f"{b['id']}.mp4"
        entrees = [x for m in morceaux for x in ("-i", m)]
        # La première image d'une suite répète la dernière du segment d'avant : on la retire.
        filtres = "".join(f"[{i}:v]{'trim=start_frame=1,' if i else ''}setpts=PTS-STARTPTS[v{i}];"
                          for i in range(len(morceaux)))
        filtres += "".join(f"[v{i}]" for i in range(len(morceaux))) + \
            f"concat=n={len(morceaux)}:v=1,fps=24,scale=1280:720:force_original_aspect_ratio=increase:flags=lanczos," \
            "crop=1280:720,tpad=stop_mode=clone:stop_duration=1[v]"
        ffmpeg(*entrees, "-filter_complex", filtres, "-map", "[v]", "-t", b["duree_s"], "-an",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", plan)
        for k, t in (("debut", 0.1), ("milieu", b["duree_s"] / 2), ("fin", b["duree_s"] - 0.2)):
            ffmpeg("-ss", t, "-i", plan, "-frames:v", "1", "-update", "1", dossier / f"{b['id']}_{k}.png")
        fin = dossier / f"{b['id']}_raccord.png"
        ffmpeg("-sseof", "-0.2", "-i", plan, "-update", "1", fin)
        precedent = fin
        rapport.append({"bloc": b["id"], "duree_prevue_s": b["duree_s"], "personnages": presents,
                        "personnages_sans_image": presents[1:], "depart": depart.name if depart else None,
                        "prompt": texte, "calcul_s": sum(secondes), **mesurer(plan)})
        (dossier / "rapport.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
    liste = dossier / "liste.txt"
    liste.write_text("".join(f"file '{x['bloc']}.mp4'\n" for x in rapport), encoding="utf-8")
    ffmpeg("-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", dossier / "scene.mp4")
    print(f"Scène : {dossier / 'scene.mp4'} — {mesurer(dossier / 'scene.mp4')}")
    print("Essai non validé : à regarder en entier. rapport.json dit ce qui a été demandé plan par plan.")


def empreinte(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as fh:
        for bloc in iter(lambda: fh.read(1 << 22), b""):
            h.update(bloc)
    return h.hexdigest()


def installer(a):
    racine = Path(a.comfy)
    if not (racine / "main.py").is_file():
        sys.exit(f"{racine} n'est pas un dossier ComfyUI (main.py absent). Voir docs/studio_local.md.")
    for rel, url, attendu in MODELES:
        cible = racine / rel
        if cible.is_file() and empreinte(cible) == attendu:
            print(f"déjà là : {rel}")
            continue
        cible.parent.mkdir(parents=True, exist_ok=True)
        partiel = cible.with_name(cible.name + ".part")
        deja = partiel.stat().st_size if partiel.exists() else 0
        req = urllib.request.Request(url, headers={"Range": f"bytes={deja}-"} if deja else {})
        print(f"téléchargement : {rel}" + (f" (reprise à {deja >> 20} Mo)" if deja else ""), flush=True)
        with urllib.request.urlopen(req, timeout=120) as r, open(partiel, "ab" if r.status == 206 else "wb") as fh:
            shutil.copyfileobj(r, fh, 1 << 22)
        if empreinte(partiel) != attendu:
            sys.exit(f"Empreinte fausse pour {rel} : supprime {partiel} et recommence.")
        partiel.replace(cible)
    print("Les trois modèles sont en place et vérifiés.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=("installer", "plan", "scene"))
    ap.add_argument("--comfy", help="dossier ComfyUI (installer)")
    ap.add_argument("--adresse", default="http://127.0.0.1:8188", help="ComfyUI local")
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--secondes", type=int, default=60, help="durée visée (on finit le plan entamé)")
    ap.add_argument("--largeur", type=int, default=640, help="multiple de 16 (832 pour du 480p)")
    ap.add_argument("--hauteur", type=int, default=368, help="multiple de 16 (480 pour du 480p)")
    ap.add_argument("--segment", type=int, default=MAX_IMAGES, choices=range(17, 82, 4), metavar="N",
                    help="images par segment (17 à 81, de 4 en 4) : moins = moins de mémoire, plus de raccords")
    ap.add_argument("--graine", type=int, default=20261227)
    ap.add_argument("--nom", default="essai", help="sous-dossier de travail/studio/")
    ap.add_argument("--limite-min", type=float, default=180, help="attente maximale par segment")
    a = ap.parse_args()
    if a.action == "installer":
        return installer(a) if a.comfy else ap.error("installer demande --comfy CHEMIN")
    if a.action == "scene":
        return scene(a)
    total = 0
    for b, image, presents, longueurs in plans(a.episode, a.secondes, a.segment):
        total += b["duree_s"]
        print(f"{b['id']} {b['duree_s']:>3} s  segments {longueurs}  "
              f"départ : {image.name if image else 'aucun (texte seul)'}"
              + (f"  — sans image pour : {', '.join(presents[1:])}" if presents[1:] else ""))
    print(f"Total : {total} s, rendu en {a.largeur}x{a.hauteur} à {IPS} images/s, sorti en 1280x720 à 24.")


if __name__ == "__main__":
    main()
