#!/usr/bin/env python3
"""Monte l'épisode. Aucun remplissage : un plan manquant arrête le montage.

  python outils/montage.py --episode 1                       montage publiable : seuls les plans vérifiés à la main
  python outils/montage.py --episode 1 --scene "3." --a-verifier
        une scène à regarder : plans vérifiés à la main, sinon validés par l'agent dans un lot signé (non publiable).
        La liste exacte des fichiers montés est écrite à côté (…_fichiers.json, avec une empreinte de chacun) :
        la signature de la scène (« rendu.py noter --scene ») porte sur ces fichiers-là, et sur aucun autre.

Les médias sont lus dans media/ep01/{clips,voix,musique,sfx} et écrits dans media/ep01/sortie.
Options : --maquette (tolère les sons manquants, non publiable)   --cible tv|web (-23 LUFS EBU R128, ou -14 LUFS)
          --verticaux   --largeur 1920 --hauteur 1080   --garder
L'étalonnage, s'il y en a un, se lit dans canon/serie.json (« etalonnage.filtre ») : le même pour tous les plans.
Besoin : ffmpeg et ffprobe dans le PATH.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
from ecriture import empreinte, maintenant
from verif import lire, liste_montee, lot, retenus, valides

RACINE = Path(__file__).resolve().parent.parent
CIBLES = {"tv": (-23.0, -1.0), "web": (-14.0, -1.0)}
FONDU = 0.5      # secondes, à l'ouverture et à la fermeture de l'épisode entier

def run(cmd, capture=False):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.exit("ffmpeg a échoué :\n" + " ".join(map(str, cmd))[:600] + "\n" + r.stderr[-1500:])
    return r.stderr if capture else r.stdout

def fondus(duree_du_dernier_plan):
    """Les deux filtres de l'épisode entier : ouverture sur le premier plan, fermeture sur le dernier.
    La fermeture s'achève une image avant la fin, pour que la toute dernière image soit noire."""
    depart = duree_du_dernier_plan - FONDU - 1 / 24
    return (f"fade=t=in:st=0:d={FONDU}", f"fade=t=out:st={depart:.4f}:d={FONDU}")

def duree(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).strip())

def stem(items, total, out, work):
    """items = [(fichier, début_s, durée_max_s ou None, décalage_dans_le_fichier_s)] -> WAV 48 kHz stéréo."""
    silence = ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=48000:cl=stereo"]
    if not items:
        run(["ffmpeg", "-y", *silence, str(out)]); return
    parts = []
    for n in range(0, len(items), 24):
        chunk = items[n:n + 24]
        cmd, filt = ["ffmpeg", "-y", *silence], []
        for i, (f, start, maxd, decalage) in enumerate(chunk, 1):
            cmd += ["-i", str(f)]
            chain = "aformat=sample_rates=48000:channel_layouts=stereo"
            if decalage:
                chain += f",atrim=start={decalage},asetpts=PTS-STARTPTS"
            if maxd:
                chain += f",atrim=0:{maxd},afade=t=in:d=0.4,afade=t=out:st={max(0, maxd - 1.0):.2f}:d=1.0"
            ms = int(round(start * 1000))
            filt.append(f"[{i}:a]{chain},adelay={ms}|{ms}[a{i}]")
        filt.append("[0:a]" + "".join(f"[a{i}]" for i in range(1, len(chunk) + 1)) +
                    f"amix=inputs={len(chunk) + 1}:duration=first:normalize=0[out]")
        part = work / f"{out.stem}_{n:04d}.wav"
        run(cmd + ["-filter_complex", ";".join(filt), "-map", "[out]", "-c:a", "pcm_s24le", str(part)])
        parts.append(part)
    if len(parts) == 1:
        shutil.copy(parts[0], out); return
    cmd = ["ffmpeg", "-y"]
    for p in parts: cmd += ["-i", str(p)]
    run(cmd + ["-filter_complex", f"amix=inputs={len(parts)}:duration=longest:normalize=0", "-c:a", "pcm_s24le", str(out)])

def normaliser(src, dst, cible, fondus=None):
    i, tp = CIBLES[cible]
    base = f"loudnorm=I={i}:TP={tp}:LRA=11"
    queue = f",afade=t=in:d={FONDU},afade=t=out:st={fondus - FONDU}:d={FONDU}" if fondus else ""
    log = run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", base + ":print_format=json", "-f", "null", "-"], capture=True)
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    if m["input_i"] in ("-inf", "inf"):
        shutil.copy(src, dst); return None
    second = (base + f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-i", str(src), "-af", second + queue, "-ar", "48000", "-c:a", "pcm_s24le", str(dst)])
    return float(m["input_i"])

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--episode", type=int, default=1)
    for nom_ in ("clips", "voix", "musique", "sfx", "sortie"):
        ap.add_argument(f"--{nom_}", type=Path)
    ap.add_argument("--cible", choices=CIBLES, default="tv")
    ap.add_argument("--scene", help="début du titre de la scène à monter seule, par exemple \"3.\"")
    ap.add_argument("--a-verifier", action="store_true", help="prend aussi les plans validés par l'agent dans un lot signé")
    ap.add_argument("--maquette", action="store_true")
    ap.add_argument("--verticaux", action="store_true")
    ap.add_argument("--largeur", type=int, default=1920)
    ap.add_argument("--hauteur", type=int, default=1080)
    ap.add_argument("--garder", action="store_true", help="garder les fichiers intermédiaires")
    a = ap.parse_args()
    ep = f"EP{a.episode:02d}"
    prod, media = RACINE / "production" / ep.lower(), RACINE / "media" / ep.lower()
    a.plans, a.registre = prod / "plans.json", prod / "registre.csv"
    for nom_ in ("clips", "voix", "musique", "sfx", "sortie"):
        setattr(a, nom_, getattr(a, nom_) or media / nom_)
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} introuvable. Windows : winget install Gyan.FFmpeg, puis rouvrir le terminal.")

    plans = json.loads(a.plans.read_text(encoding="utf-8"))
    tous = plans["blocs"]
    blocs = [b for b in tous if b["scene"].startswith(a.scene)] if a.scene else tous
    if not blocs:
        sys.exit(f"Aucune scène ne commence par « {a.scene} ». Scènes : " + " | ".join(dict.fromkeys(b["scene"] for b in tous)))
    t0, total = blocs[0]["debut_s"], sum(b["duree_s"] for b in blocs)
    entier = len(blocs) == len(tous)
    brouillon = a.maquette or a.a_verifier
    registre = lire(a.registre)
    ok = retenus(registre, lot(prod)) if a.a_verifier else valides(registre)
    a_la_main = valides(registre)
    manquants, courts, figes = [], [], []
    for b in blocs:
        f = ok.get(b["id"])
        path = a.clips / f if f else None
        if not path or not path.is_file():
            manquants.append(b["id"])
        elif duree(path) < b["duree_s"] - 0.25:
            courts.append(f"{b['id']} ({duree(path):.2f} s au lieu de {b['duree_s']} s)")
        elif duree(path) < b["duree_s"] - 0.02:
            figes.append(b["id"])
    if manquants or courts:
        quoi = "retenu (vérifié à la main, ou validé par l'agent dans un lot signé)" if a.a_verifier else "vérifié à la main (CONFORME signé)"
        print(f"MONTAGE REFUSÉ : {len(manquants)} bloc(s) sans plan {quoi}, {len(courts)} plan(s) trop court(s).")
        if manquants: print("  manquants : " + ", ".join(manquants[:30]) + (" …" if len(manquants) > 30 else ""))
        if courts: print("  trop courts : " + ", ".join(courts[:30]))
        if manquants and not a.a_verifier:
            print("  Pour regarder une scène validée par l'agent avant de la signer : --scene \"N.\" --a-verifier")
        sys.exit(1)

    voix, sons, musiques, absents, debordements = [], [], [], [], []
    for b in blocs:
        for i, l in enumerate(b["dialogue"], 1):
            f = a.voix / f"{b['id']}_L{i}.wav"
            if not f.is_file(): absents.append(str(f)); continue
            d, slot = duree(f), l["end"] - l["start"]
            if d > slot + 0.35: debordements.append(f"{f.name} : {d:.1f} s pour {slot:.1f} s")
            voix.append((f, l["start"] - t0, None, 0))
        f = a.sfx / f"{b['id']}.wav"
        if f.is_file(): sons.append((f, b["debut_s"] - t0, b["duree_s"], 0))
        else: absents.append(str(f))
    debuts = {}                                     # chaque musique commence au premier bloc de l'épisode qui la porte
    for b in tous:
        debuts.setdefault(b["musique"], b["debut_s"])
    spans = {}
    for b in blocs:
        s = spans.setdefault(b["musique"], [b["debut_s"], 0]); s[1] += b["duree_s"]
    for k, (start, d) in spans.items():
        f = a.musique / f"{k}.wav"
        if f.is_file():
            if entier and duree(f) < d - 2: debordements.append(f"{f.name} : musique plus courte ({duree(f):.0f} s) que la scène ({d} s)")
            musiques.append((f, start - t0, d, start - debuts[k]))
        else: absents.append(str(f))
    if absents and not brouillon:
        print(f"MONTAGE REFUSÉ : {len(absents)} fichier(s) son absent(s). Exemples : " + ", ".join(absents[:8]))
        print("Pour un brouillon de travail non publiable : --maquette")
        sys.exit(1)

    out = a.sortie; work = out / "_travail"; work.mkdir(parents=True, exist_ok=True)
    nom = ep + ("_A_VERIFIER" if a.a_verifier else "_MAQUETTE" if a.maquette else "_FR")
    if a.scene:
        nom += "_scene_" + re.sub(r"\W+", "_", a.scene).strip("_")

    montes = liste_montee(out, ep, a.scene) if a.a_verifier and a.scene else None
    if montes and montes.is_file():
        montes.unlink()                             # l'ancienne liste ne vaut plus dès qu'on remonte la scène
    marques = {b["id"]: empreinte(a.clips / ok[b["id"]]) for b in blocs} if montes else {}
    etalonnage = json.loads((RACINE / "canon/serie.json").read_text(encoding="utf-8")).get("etalonnage", {}).get("filtre", "").strip()
    liste = []
    for n, b in enumerate(blocs):
        vf = (f"scale={a.largeur}:{a.hauteur}:force_original_aspect_ratio=decrease:flags=lanczos,"
              f"pad={a.largeur}:{a.hauteur}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,"
              f"tpad=stop_mode=clone:stop_duration=1")              # chaque segment fait exactement sa durée
        if etalonnage:
            vf += "," + etalonnage
        if entier and n == 0:
            vf += "," + fondus(b["duree_s"])[0]
        if entier and n == len(blocs) - 1:
            vf += "," + fondus(b["duree_s"])[1]
        seg = work / f"{b['id']}.mp4"
        run(["ffmpeg", "-y", "-i", str(a.clips / ok[b["id"]]), "-an", "-vf", vf + ",format=yuv420p",
             "-frames:v", str(b["duree_s"] * 24), "-c:v", "libx264", "-preset", "medium", "-crf", "17", str(seg)])
        liste.append(f"file '{seg.name}'")
    (work / "liste.txt").write_text("\n".join(liste) + "\n", encoding="utf-8")
    video = work / "video.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "liste.txt"), "-c", "copy", str(video)])

    s_voix, s_mus, s_sfx = out / f"{nom}_stem_voix.wav", out / f"{nom}_stem_musique.wav", out / f"{nom}_stem_bruitages.wav"
    stem(voix, total, s_voix, work); stem(musiques, total, s_mus, work); stem(sons, total, s_sfx, work)
    me = out / f"{nom}_stem_musique_et_bruitages.wav"   # indispensable pour doubler dans d'autres langues
    run(["ffmpeg", "-y", "-i", str(s_mus), "-i", str(s_sfx), "-filter_complex", "amix=inputs=2:duration=first:normalize=0",
         "-c:a", "pcm_s24le", str(me)])
    mix = work / "mix.wav"
    run(["ffmpeg", "-y", "-i", str(s_voix), "-i", str(s_mus), "-i", str(s_sfx), "-filter_complex",
         "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[m];"
         "[v][m][2:a]amix=inputs=3:duration=first:normalize=0", "-c:a", "pcm_s24le", str(mix)])
    final_wav = out / f"{nom}_mix_{a.cible}.wav"
    avant = normaliser(mix, final_wav, a.cible, total if entier else None)
    final = out / (f"{nom}.mp4" if a.scene or a.a_verifier else f"{nom}_{a.cible}.mp4")
    run(["ffmpeg", "-y", "-i", str(video), "-i", str(final_wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest", str(final)])
    srt = a.plans.parent / "sous-titres_fr.srt"
    if entier and srt.is_file(): shutil.copy(srt, out / f"{nom}.fr.srt")

    if a.verticaux and entier:
        for n_, v in enumerate(plans["extraits_verticaux"], 1):
            w = int(a.hauteur * 9 / 16) // 2 * 2
            run(["ffmpeg", "-y", "-ss", str(v["debut_s"]), "-i", str(final), "-t", str(v["duree_s"]), "-vf",
                 f"crop={w}:{a.hauteur},scale=1080:1920,setsar=1", "-c:v", "libx264", "-crf", "18", "-c:a", "aac",
                 str(out / f"{nom}_vertical_{n_}.mp4")])

    d = duree(final)
    par_l_agent = [b["id"] for b in blocs if b["id"] not in a_la_main]
    if a.a_verifier:
        statut = (f"À VÉRIFIER par Kamil, ne pas publier. {len(par_l_agent)} plan(s) validé(s) par l'agent seulement. "
                  + (f"Si la scène est bonne : python outils/rendu.py noter --scene \"{a.scene}\" --verdict CONFORME --par Kamil"
                     if a.scene else "Vérifier scène par scène (--scene)."))
    elif a.maquette:
        statut = "MAQUETTE, ne pas publier"
    else:
        statut = "monté ; contrôle humain complet et droits.csv requis avant publication"
    rapport = [f"Fichier : {final.name}", f"Durée : {d:.2f} s (attendu {total} s)", f"Cible sonore : {CIBLES[a.cible][0]} LUFS"
               + (f" (mix d'origine {avant:.1f} LUFS)" if avant is not None else " (mix silencieux)"),
               f"Sons absents : {len(absents)}", f"Alertes : {len(debordements)}", *debordements,
               f"Plans complétés par une image figée (moins de 0,25 s) : {len(figes)}" + (" — " + ", ".join(figes) if figes else ""),
               "Étalonnage : " + (etalonnage or "aucun"),
               "Statut : " + statut]
    (out / f"{nom}_rapport.txt").write_text("\n".join(rapport) + "\n", encoding="utf-8")
    print("\n".join(rapport))
    if abs(d - total) > 1.0:
        sys.exit("Durée finale hors tolérance.")
    if montes:                                      # ce que Kamil va regarder : sa signature portera sur ces fichiers
        changes = [b["id"] for b in blocs if empreinte(a.clips / ok[b["id"]]) != marques[b["id"]]]
        if changes:
            sys.exit(f"Un clip a changé pendant le montage ({', '.join(changes)}) : remonte la scène.")
        montes.write_text(json.dumps(dict(scene=a.scene, montage=final.name, empreinte=empreinte(final), date=maintenant(),
                                         plans=[dict(bloc=b["id"], fichier=ok[b["id"]], empreinte=marques[b["id"]])
                                                for b in blocs]), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"Liste des fichiers montés : {montes.name} (la signature de la scène porte sur eux).")
    if not a.garder:
        shutil.rmtree(work, ignore_errors=True)

if __name__ == "__main__":
    main()
