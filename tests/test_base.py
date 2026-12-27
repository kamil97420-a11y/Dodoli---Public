"""Cohérence de la base. `python -m unittest discover -s tests`"""
import csv, http.server, json, os, re, shutil, struct, subprocess, sys, tempfile, threading, time, unittest, zlib
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "outils"))
sys.dont_write_bytecode = True
FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))

def lire(rel, racine=RACINE):
    return json.loads((racine / rel).read_text(encoding="utf-8"))

def csv_(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))

def outil(racine, nom, *args, env=None):
    return subprocess.run([sys.executable, "-B", str(racine / "outils" / nom), *args], capture_output=True,
                          stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", env=env)

def bloc(n, racine=RACINE):
    return lire("production/ep01/plans.json", racine)["blocs"][n - 1]

def partie(prompt, etiquette):
    """Le texte d'une section du prompt (« LOCATION: … » jusqu'à la section suivante)."""
    m = re.search(etiquette + r": (.*?)(?= (?:GLOBAL STYLE|CHARACTERS|PROPS|LOCATION|SHOT 1|LIGHTING|SPEECH):|$)", prompt)
    return m.group(1) if m else None

def clip(path, duree, coupe=False):
    """Petit clip réel. `coupe` : deux images sans rapport collées au milieu (une coupure interne)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fin = ["-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", str(path)]
    if coupe:
        cmd = ["-f", "lavfi", "-i", f"testsrc2=s=160x90:r=24:d={duree / 2}", "-f", "lavfi", "-i",
               f"color=c=white:s=160x90:r=24:d={duree / 2}", "-filter_complex", "[0:v][1:v]concat=n=2:v=1"]
    else:
        cmd = ["-f", "lavfi", "-i", f"testsrc2=s=160x90:r=24:d={duree}"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *cmd, *fin], check=True)
    return path

def png(path, largeur, hauteur):
    def morceau(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    lignes = b"".join(b"\x00" + b"\x80\x80\x80" * largeur for _ in range(hauteur))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + morceau(b"IHDR", struct.pack(">IIBBBBB", largeur, hauteur, 8, 2, 0, 0, 0))
                     + morceau(b"IDAT", zlib.compress(lignes)) + morceau(b"IEND", b""))
    return path

class Canon(unittest.TestCase):
    def test_personnages(self):
        from verif import INTERDITS
        p = lire("canon/personnages.json")
        self.assertEqual(len(p), 28)
        self.assertEqual(len({x["element"] for x in p}), 28)
        for x in p:
            for champ in ("descripteur_en", "etiquette_en"):
                self.assertIsNone(re.search(INTERDITS, x[champ], re.I), (x["cle"], champ))

    def test_episodes(self):
        self.assertEqual(len(csv_(RACINE / "canon/episodes.csv")), 72)
        self.assertEqual(sorted(map(int, lire("canon/fiches.json"))), list(range(1, 73)))
        self.assertEqual(len(list((RACINE / "episodes").glob("EP*.md"))), 72)

    def test_monde_et_decors(self):
        from verif import INTERDITS
        n = 0
        for f in (RACINE / "canon/monde").glob("*.json"):
            n += len(json.loads(f.read_text(encoding="utf-8"))["entries"])
        self.assertEqual(n, 86)
        lieux = lire("canon/lieux.json")
        self.assertEqual(sum(k.startswith("D") for k in lieux["plaques"]), 53)
        for k, v in lieux["plaques"].items():       # ce qui part dans un prompt : mots prouvés seulement
            self.assertIsNone(re.search(INTERDITS, v["en"] + " " + v.get("pres", ""), re.I), k)
        for k, v in lieux["lumieres"].items():
            self.assertIsNone(re.search(INTERDITS, v, re.I), k)

    def test_les_interdits_ont_une_seule_source(self):
        """Négations, marques et mots lus de travers : une liste, dans le canon, relue par tous les outils."""
        from verif import INTERDITS
        for mot in ("without", "like a", "as a", "Pixar", "tamarin", "gnarled", "rampart", "remparts", "cirque", "islet"):
            self.assertIsNotNone(re.search(INTERDITS, f"a {mot} here", re.I), mot)
        for nom_propre in ("Piton de la Fournaise", "Piton des Neiges"):
            self.assertIsNone(re.search(INTERDITS, f"the {nom_propre} volcano", re.I), nom_propre)

    def test_style_sans_public_ni_marque_ni_lieu(self):
        """Campagne du 21/08/2026 (formule F7) et charte du 03/09 : le mot du public devient un sujet, le lieu
        n'entre pas dans le style ; Higgsfield rejette les marques (statut ip_detected)."""
        style = lire("canon/serie.json")["style_prompt"]
        self.assertIsNone(re.search(r"preschool|child|kid|toy|storybook|round|pixar|dreamworks|reunion", style, re.I), style)
        for mot in ("3D CGI", "fully saturated", "hard clean shading", "crisp readable silhouettes"):
            self.assertIn(mot, style)

class Pilote(unittest.TestCase):
    def test_duree_et_repliques(self):
        p = lire("production/ep01/plans.json")
        self.assertEqual((len(p["blocs"]), p["duree_s"]), (102, 1200))
        self.assertEqual(len(csv_(RACINE / "production/ep01/registre.csv")) >= 102, True)
        r = outil(RACINE, "verif.py", "--episode", "1")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_le_style_ouvre_chaque_prompt(self):
        style = lire("canon/serie.json")["style_prompt"]
        for b in lire("production/ep01/plans.json")["blocs"]:
            self.assertTrue(b["prompt"].startswith("GLOBAL STYLE: " + style), b["id"])

    def test_la_distribution_se_ferme_par_un_compte(self):
        self.assertIn("Characters present in frame: Dodoli, Ti-Jacques, Gros-Louis, Choka, Agave, exactly 5, "
                      "the complete cast of this shot", bloc(7)["prompt"])

    def test_une_liste_de_presents_se_lit_d_un_trait(self):
        """« Gros-Louis and Choka and Agave » : une double conjonction brouille qui est avec qui."""
        for b in lire("production/ep01/plans.json")["blocs"]:
            self.assertIsNone(re.search(r"\band [A-Z][\w-]* and [A-Z]", b["prompt"]), b["id"])

    def test_l_oeuf_est_joint_a_chaque_plan_qui_le_montre(self):
        """Un accessoire sans image jointe est réinventé à chaque plan. « The egg » en tête de phrase compte aussi."""
        avec = [b["id"] for b in lire("production/ep01/plans.json")["blocs"] if "OeufDore" in b["accessoires"]]
        for n in (1, 3, 20, 22):
            self.assertIn(f"EP01_{n:03d}", avec)
        self.assertEqual([i for i in avec if i > "EP01_022"], [])            # après l'éclosion, plus d'œuf à l'image

    def test_les_tailles_se_disent_en_mots(self):
        """« Dodoli 0.62, Mano 1 » ne dit rien à un moteur ; une fraction en mots se dessine."""
        self.assertIn("Heights compared with Dodoli: Ti-Jacques two thirds.", bloc(27)["prompt"])
        self.assertIn("Heights compared with Dodoli: Ti-Jacques two thirds, Gros-Louis a little shorter, "
                      "Choka and Agave half.", bloc(7)["prompt"])
        self.assertIn("Heights compared with Mano: Dodoli two thirds.", bloc(87)["prompt"])
        self.assertNotIn("Heights", bloc(2)["prompt"])                       # un seul personnage : rien à comparer
        self.assertEqual([b["id"] for b in lire("production/ep01/plans.json")["blocs"] if "Relative heights" in b["prompt"]], [])

    def test_un_plan_sans_personnage_ne_nomme_aucun_etre(self):
        p = bloc(1)["prompt"]
        self.assertNotIn("CHARACTERS:", p)
        self.assertIsNone(re.search(r"wildlife|character|creature|animal", p, re.I), p)

    def test_un_personnage_joint_en_image_n_est_pas_redecrit(self):
        """Higgsfield : « don't redescribe the input ». Une étiquette courte, pas la fiche entière."""
        p = bloc(2)["prompt"]
        self.assertIn("CHARACTERS: Ti-Jacques is the small round baby chameleon", p)
        self.assertNotIn("independently swivelling", p)
        maxi = lire("canon/serie.json")["prompt_max_caracteres"]
        longueurs = [len(b["prompt"]) for b in lire("production/ep01/plans.json")["blocs"]]
        self.assertLessEqual(max(longueurs), maxi)
        self.assertLess(sorted(longueurs)[len(longueurs) // 2], 900)

    def test_cadrage_serre_le_sol_cadrage_large_le_panorama(self):
        """docs/164 de l'ancien dépôt : le décor écrit dans le prompt remplace le plan."""
        self.assertNotIn("sea of clouds", partie(bloc(1)["prompt"], "LOCATION"))     # très gros plan sur l'œuf
        self.assertIn("basalt", partie(bloc(1)["prompt"], "LOCATION"))
        self.assertIn("sea of clouds", partie(bloc(5)["prompt"], "LOCATION"))        # vue aérienne

    def test_une_seule_lumiere_et_c_est_celle_du_plan(self):
        """docs/137 : un prompt qui dit le matin et le soir rend les deux, dans l'ordre."""
        for b in lire("production/ep01/plans.json")["blocs"]:
            lumiere = partie(b["prompt"], "LIGHTING")
            self.assertEqual(b["prompt"].count("LIGHTING:"), 1, b["id"])
            self.assertIsNone(re.search(r"sea of clouds|turquoise|pale", lumiere), (b["id"], lumiere))
            for moment in ("sunset", "night"):
                if re.search(rf"\b{moment}\b", b["action"], re.I):
                    self.assertIn(moment, lumiere.lower(), b["id"])

    def test_ti_jacques_n_a_qu_une_couleur_a_la_fois(self):
        """docs/151 : quatre couleurs offertes, une tirée au sort."""
        self.assertNotIn("emerald", partie(bloc(2)["prompt"], "CHARACTERS"))     # l'action dit « bright red »
        self.assertIn("emerald green skin", partie(bloc(10)["prompt"], "CHARACTERS"))

    def test_la_parole_a_l_image_est_datee(self):
        self.assertIn("SPEECH: At 0.6s Ti-Jacques says in French: “Oh non. Non, non, non !”", bloc(2)["prompt"])
        self.assertNotIn("SPEECH:", bloc(1)["prompt"])                           # Ti-Jacques parle hors champ
        self.assertNotIn("SPEECH:", bloc(6)["prompt"])                           # la chanson se monte au mixage

    def test_un_bloc_est_un_plan_continu(self):
        for b in lire("production/ep01/plans.json")["blocs"]:
            self.assertIn(f"SHOT 1, single continuous shot, {b['duree_s']} s:", b["prompt"], b["id"])
            self.assertIsNone(re.search(r"three-part|then cut|cut to", b["prompt"], re.I), b["id"])

    def test_aucun_raccord_que_l_auteur_n_a_pas_ecrit(self):
        """docs/157 : dix plans rejouaient le plan d'avant puis sautaient, à cause d'un raccord automatique."""
        self.assertEqual([b["id"] for b in lire("production/ep01/plans.json")["blocs"] if b["image_de_debut"]], [])

    def test_le_script_dit_le_decor_de_la_scene_et_celui_du_plan_qui_en_sort(self):
        script = (RACINE / "production/ep01/script.md").read_text(encoding="utf-8")
        self.assertIn("## Générique\n*Décor : Crête au-dessus des nuages · ", script)
        self.assertIn("**EP01_006** · 00:50 · 14 s · slow crane up · décor : L'île vue du ciel  \n", script)
        self.assertIn("**EP01_007** · 01:04 · 14 s · side tracking shot  \n", script)

    def test_le_pilote_ne_fait_entrer_ni_animal_hors_canon_ni_sosie_d_un_personnage(self):
        """Grenouilles et singes ne sont pas de la série ; un gecko anonyme serait pris pour Kréo, un poussin pour Dodoli."""
        texte = (RACINE / "production/ep01/decoupage.txt").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"frog|gecko|other chick|monkey", texte, re.I))

class Copie(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.copie = self.tmp / "base"
        shutil.copytree(RACINE, self.copie, ignore=shutil.ignore_patterns(".git", "media", "__pycache__"))
        self.reg = self.copie / "production/ep01/registre.csv"
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def ecrire_ligne(self, bloc=None, **valeurs):
        """Ce que Kamil ferait à la main dans le registre (première ligne, ou dernière ligne du bloc)."""
        lignes = csv_(self.reg)
        cible = [x for x in lignes if x["bloc"] == bloc][-1] if bloc else lignes[0]
        cible.update(valeurs)
        with open(self.reg, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=lignes[0].keys(), delimiter=";", lineterminator="\n")
            w.writeheader(); w.writerows(lignes)

    def signer_un_lot(self, *blocs):
        """Ce que Kamil signe pour laisser avancer une scène sur le regard de l'agent."""
        with open(self.copie / "production/ep01/lots.csv", "w", encoding="utf-8-sig", newline="") as fh:
            fh.write("date;par;motif;blocs\n2027-01-10;Kamil;essai de scène;" + " ".join(blocs) + "\n")

    def decoupage(self, ancien, nouveau):
        d = self.copie / "production/ep01/decoupage.txt"
        texte = d.read_text(encoding="utf-8")
        self.assertEqual(texte.count(ancien), 1, ancien)
        d.write_text(texte.replace(ancien, nouveau), encoding="utf-8")
        return outil(self.copie, "construire.py", "--episode", "1")

class Outils(Copie):
    def test_une_replique_se_cale_a_la_seconde(self):
        r = self.decoupage("|TI-JACQUES: Oh non. Non, non, non !|", "|TI-JACQUES@4: Oh non. Non, non, non !|")
        self.assertEqual(r.returncode, 0, r.stderr)
        b = bloc(2, self.copie)
        self.assertEqual(b["dialogue"][0]["start"], b["debut_s"] + 4)
        self.assertIn("SPEECH: At 4s Ti-Jacques says in French:", b["prompt"])
        self.assertEqual(outil(self.copie, "verif.py", "--episode", "1").returncode, 0)

    def test_une_replique_ne_deborde_pas_de_son_bloc(self):
        r = self.decoupage("|TI-JACQUES: Oh non. Non, non, non !|", "|TI-JACQUES@7: Oh non. Non, non, non !|")
        self.assertNotEqual(r.returncode, 0)                               # la réplique sortirait du bloc de 8 s

    def test_l_auteur_ecrit_la_suite_d_un_plan(self):
        """« + » en tête de ligne : même cadrage qui continue, donc départ sur la dernière image du bloc d'avant."""
        r = self.decoupage("\n10|low angle close-up|", "\n+10|low angle close-up|")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(bloc(4, self.copie)["image_de_debut"], "EP01_003 (dernière image)")

    def test_un_mot_lu_de_travers_arrete_le_controle(self):
        """Six mots français que l'ancien moteur lisait mal (rempart = muraille, îlet = île…)."""
        r = self.decoupage("looks up at the windy cliff top", "looks up at the windy rampart")
        self.assertIn("prompts à corriger : 1", r.stdout)
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)
        self.assertIn("rampart", v.stdout)

    def test_un_mot_qui_ferait_ecrire_a_l_image_arrete_le_controle(self):
        """« as the credits begin » demande au moteur d'écrire un générique dans le plan."""
        r = self.decoupage("looks up at the windy cliff top", "looks up at the windy cliff top as the credits begin")
        self.assertIn("prompts à corriger : 1", r.stdout)
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)
        self.assertIn("credits", v.stdout)

    def test_la_camera_ne_glisse_ni_seconde_lumiere_ni_second_cadrage(self):
        """Une scène = une lumière, un bloc = un cadrage. La ligne de caméra ne dit que le cadre et son mouvement."""
        d = self.copie / "production/ep01/decoupage.txt"
        origine = d.read_text(encoding="utf-8")
        self.assertEqual(origine.count("\n10|low angle close-up|"), 1)
        for camera, attendu in (("low angle close-up, golden hour", "lumière"),
                                ("low angle close-up, then grass insert", "cadrage"),
                                ("close-up on hands then face", "cadrage"),
                                ("close-up to medium", "cadrage")):
            d.write_text(origine.replace("\n10|low angle close-up|", f"\n10|{camera}|"), encoding="utf-8")
            self.assertEqual(outil(self.copie, "construire.py", "--episode", "1").returncode, 0)
            v = outil(self.copie, "verif.py", "--episode", "1")
            self.assertEqual(v.returncode, 1, camera)
            self.assertRegex(v.stdout, rf"EP01_004 : caméra .*{attendu}")
        d.write_text(origine.replace("\n10|low angle close-up|", "\n10|low angle close-up, then slow tilt up|"),
                     encoding="utf-8")                                   # un mouvement de caméra n'est pas un second cadrage
        self.assertEqual(outil(self.copie, "construire.py", "--episode", "1").returncode, 0)
        self.assertEqual(outil(self.copie, "verif.py", "--episode", "1").returncode, 0)

    def test_un_nom_proscrit_dans_le_canon_vaut_pour_tous_les_outils(self):
        f = self.copie / "canon/serie.json"
        serie = json.loads(f.read_text(encoding="utf-8"))
        serie["noms_proscrits"].append("basalt")
        f.write_text(json.dumps(serie, ensure_ascii=False), encoding="utf-8")
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)
        self.assertIn("basalt", v.stdout)

    def test_les_interdits_valent_aussi_pour_les_planches(self):
        """Un descripteur du canon part tel quel dans le prompt de sa planche (« no mask » y dessinerait un masque)."""
        f = self.copie / "canon/personnages.json"
        persos = json.loads(f.read_text(encoding="utf-8"))
        persos[0]["descripteur_en"] += ", no mask"
        f.write_text(json.dumps(persos, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(outil(self.copie, "construire.py").returncode, 0)
        v = outil(self.copie, "verif.py")
        self.assertEqual(v.returncode, 1)
        self.assertRegex(v.stdout, r"ERREUR : planche Dodoli : mot interdit « no »")

    def test_reconstruction_identique(self):
        avant = (self.copie / "production/ep01/plans.json").read_text(encoding="utf-8")
        r = outil(self.copie, "construire.py")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.copie / "production/ep01/plans.json").read_text(encoding="utf-8"), avant)

    def test_rendu_jamais_reecrit(self):
        self.ecrire_ligne(fichier="EP01_001.mp4", prompt_exact="PROMPT UTILISE", accord_utilisateur="Jasmine")
        self.assertEqual(outil(self.copie, "construire.py", "--episode", "1").returncode, 0)
        self.assertEqual(csv_(self.reg)[0]["prompt_exact"], "PROMPT UTILISE")

    def test_un_agent_ne_valide_pas(self):
        self.ecrire_ligne(fichier="EP01_001.mp4", accord_utilisateur="Jasmine", verdict="CONFORME",
                          valide_par="Claude", date="2027-01-10", modele="essai")
        r = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(r.returncode, 1)
        self.assertIn("seul un humain", r.stdout)

    def test_cadence(self):
        self.assertEqual(outil(self.copie, "verif.py", "--cadence").returncode, 0)
        self.ecrire_ligne(fichier="EP01_001.mp4", accord_utilisateur="Jasmine")
        self.assertEqual(outil(self.copie, "verif.py", "--cadence").returncode, 1)
        self.ecrire_ligne(verdict="NON_CONFORME", cause_du_rejet="deux caméléons")
        self.assertEqual(outil(self.copie, "verif.py", "--cadence").returncode, 0)

    def test_rendu_sans_accord(self):
        self.ecrire_ligne(fichier="EP01_001.mp4")
        r = outil(self.copie, "verif.py", "--episode", "1")
        self.assertIn("sans accord", r.stdout)

    def test_trois_provenances_de_la_validation(self):
        """Décision de Kamil des 12–14/09/2026 : validé par la machine, par l'agent, vérifié à la main."""
        commun = dict(accord_utilisateur="Jasmine", modele="essai", date="2027-01-10")
        self.ecrire_ligne("EP01_001", fichier="a.mp4", machine="ok", **commun)
        self.ecrire_ligne("EP01_002", fichier="b.mp4", machine="ok", agent="rien à redire", **commun)
        self.ecrire_ligne("EP01_003", fichier="c.mp4", machine="à vérifier : coupure probable à 3.1 s",
                          agent="rien à redire", **commun)                 # sans la machine, l'agent ne valide pas
        self.ecrire_ligne("EP01_004", fichier="d.mp4", machine="ok", verdict="CONFORME", valide_par="Kamil", **commun)
        r = outil(self.copie, "verif.py", "--episode", "1")
        self.assertIn("validé par la machine = 3 · validé par l'agent = 1 · vérifié à la main = 1", r.stdout)

STUB = r"""import json, os, sys, pathlib, time
# Fausse commande « higgsfield ». La forme de ses réponses est une hypothèse de test, pas celle de la vraie commande.
args = sys.argv[1:]
ici = pathlib.Path(os.environ["STUB_TRACE"]).parent
with open(ici / "appels.jsonl", "a", encoding="utf-8") as fh:
    fh.write(json.dumps(args) + "\n")
if args[:1] == ["--version"]:
    print("higgsfield 0.0.0 (fausse commande de test)"); sys.exit(0)
mode = os.environ.get("STUB_MODE", "")
etat = ici / "travaux.json"
travaux = json.loads(etat.read_text(encoding="utf-8")) if etat.exists() else []
if args[:2] == ["generate", "get"]:
    t = next((x for x in travaux if x["id"] == args[2]), None)
    if not t:
        sys.stderr.write("job not found\n"); sys.exit(1)
    if os.environ.get("STUB_SUITE") == "en_cours":
        t = {"id": t["id"], "status": "in_progress"}
    print(json.dumps(t)); sys.exit(0)
if args[:2] == ["generate", "list"]:
    print(json.dumps({"items": travaux, "cursor": None})); sys.exit(0)
if args[:2] != ["generate", "create"]:
    pathlib.Path(os.environ["STUB_TRACE"]).write_text(json.dumps(args), encoding="utf-8")
    if mode == "cout_refuse":
        sys.stderr.write("Error: not logged in\n"); sys.exit(1)
    print("fausse estimation : 4 credits"); sys.exit(0)
source = os.environ.get("STUB_MEDIA")
def fichier(nom):
    media = ici / (nom + (pathlib.Path(source).suffix if source else ".mp4"))
    media.write_bytes(pathlib.Path(source).read_bytes() if source else b"faux-clip-de-test")
    return media.as_uri()
n = len(travaux) + 1
t = {"id": f"job-{n}", "status": "completed", "result_url": os.environ.get("STUB_URL") or fichier(f"resultat{n}"),
     "params": {"prompt": args[args.index("--prompt") + 1]}}
if mode == "refus":                      # le travail existe, sans résultat
    t = {"id": t["id"], "status": "nsfw", "params": t["params"]}
if mode != "sans_trace":                 # le travail est créé côté serveur dès l'appel
    etat.write_text(json.dumps(travaux + [t]), encoding="utf-8")
time.sleep(float(os.environ.get("STUB_PAUSE", "0")))
feu = os.environ.get("STUB_FEU")         # le rendu se fait attendre jusqu'à ce que le test pose ce fichier
fin = time.time() + 120
while feu and not os.path.exists(feu) and time.time() < fin:
    time.sleep(0.05)
pathlib.Path(os.environ["STUB_TRACE"]).write_text(json.dumps(args), encoding="utf-8")
if mode == "echec":                      # la commande rend 1 sans rien dire d'utile
    sys.stderr.write("Error: connection reset by peer\n"); sys.exit(1)
if mode == "delai":                      # délai dépassé : l'identifiant est connu, le travail continue
    print(json.dumps({"id": t["id"], "status": "in_progress"}))
    sys.stderr.write("timed out waiting for job\n"); sys.exit(1)
if mode == "autre_cle":                  # réponse complète, sous une clé que rendu.py ne connaît pas
    print(json.dumps([{"uuid": t["id"], "state": "done", "output": t["result_url"]}])); sys.exit(0)
if mode == "sans_trace":                 # ni JSON, ni travail retrouvable dans la liste
    print("Done. See " + t["result_url"]); sys.exit(0)
if mode == "deux":                       # deux résultats pour un seul envoi
    print(json.dumps([t, {"id": "job-bis", "status": "completed", "result_url": fichier("resultat_bis")}])); sys.exit(0)
if mode == "bavard":                     # du texte autour du JSON
    print("Uploading 1 file...\n" + json.dumps(t) + "\nDone."); sys.exit(0)
print(json.dumps([t]))
"""

ATTENDU, RECU = "envoyé, résultat attendu", "reçu"

class AvecRendu(Copie):
    def env(self, media=None, **plus):
        env = {k: v for k, v in os.environ.items() if not k.startswith("STUB_")}
        faux = self.tmp / "faux_higgsfield.py"
        if not faux.exists():                    # jamais réécrite pendant qu'un autre lancement la lit
            faux.write_text(STUB, encoding="utf-8")
        env.update(HIGGSFIELD_BIN=str(faux), STUB_TRACE=str(self.tmp / "appel.json"), NO_PROXY="127.0.0.1,localhost",
                   no_proxy="127.0.0.1,localhost", **plus)
        if media:
            env["STUB_MEDIA"] = str(media)
        return env

    def rendu(self, *args, media=None, clavier=False, **plus):
        """Lance rendu.py comme un agent le ferait : sans clavier. `clavier=True` : comme une personne, dans un terminal.
        `plus` : réglages de la fausse commande (STUB_MODE, STUB_PAUSE, STUB_URL, STUB_SUITE)."""
        plus.setdefault("STUB_FEU", "")
        maitre, esclave = os.openpty() if clavier else (None, subprocess.DEVNULL)
        try:
            return subprocess.run([sys.executable, "-B", str(self.copie / "outils/rendu.py"), *args],
                                  env=self.env(media, **plus), stdin=esclave, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
        finally:
            if clavier:
                os.close(maitre); os.close(esclave)

    def en_fond(self, *args, **plus):
        """rendu.py lancé sans attendre sa fin : le rendu se fait attendre jusqu'à `self.feu_vert()`."""
        plus.setdefault("STUB_FEU", str(self.tmp / "feu_vert"))
        p = subprocess.Popen([sys.executable, "-B", str(self.copie / "outils/rendu.py"), *args], env=self.env(**plus),
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             encoding="utf-8", errors="replace")
        self.addCleanup(lambda: (p.poll() is None and p.kill(), p.communicate()))
        return p

    def feu_vert(self):
        (self.tmp / "feu_vert").write_text("", encoding="utf-8")

    def appel(self):
        return json.loads((self.tmp / "appel.json").read_text(encoding="utf-8"))

    def appels(self, *debut):
        """Tous les appels reçus par la fausse commande qui commencent par `debut`."""
        f = self.tmp / "appels.jsonl"
        tous = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines()] if f.exists() else []
        return [x for x in tous if x[:len(debut)] == list(debut)]

    def envois(self):
        return len(self.appels("generate", "create"))

    def lignes(self, bloc):
        return [x for x in csv_(self.reg) if x["bloc"] == bloc]

    def attendre(self, condition, delai=30):
        fin = time.time() + delai
        while time.time() < fin:
            try:
                if condition():
                    return
            except (OSError, ValueError, IndexError, KeyError):
                pass
            time.sleep(0.05)
        self.fail("condition jamais atteinte")

    def prompt_envoye(self):
        a = self.appel()
        return a[a.index("--prompt") + 1]

    def cadence(self):
        return outil(self.copie, "verif.py", "--cadence").returncode

class Rendu(AvecRendu):
    def test_rien_ne_part_sans_accord(self):
        r = self.rendu("lancer", "--bloc", "EP01_002")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("REFUS", r.stderr)
        self.assertFalse((self.tmp / "appel.json").exists())

    def test_commande_complete_puis_porte_fermee(self):
        r = self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.appel()
        self.assertEqual(a[a.index("--mode") + 1], "omni_reference")
        self.assertEqual(a[a.index("--duration") + 1], "8")
        self.assertEqual(a[a.index("--generate_audio") + 1], "false")
        self.assertIn("production/elements/references/ti-jacques.jpg", a)
        self.assertEqual(a[a.index("--wait") + 1:], ["--wait-timeout", "30m", "--json"])    # attente dite, jamais devinée
        ligne = [x for x in csv_(self.reg) if x["bloc"] == "EP01_002"][0]
        self.assertEqual(ligne["fichier"], "EP01_002_v1.mp4")
        self.assertEqual(ligne["prompt_exact"], self.prompt_envoye())
        self.assertEqual((ligne["suivi"], ligne["travail"]), (RECU, "job-1"))
        self.assertRegex(ligne["envoye_le"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$")
        self.assertTrue(ligne["adresse_resultat"].startswith("file:"))
        self.assertRegex(ligne["references"], r"^TiJacques=production/elements/references/ti-jacques\.jpg#[0-9a-f]{10}$")
        self.assertTrue((self.copie / "media/ep01/clips/EP01_002_v1.mp4").is_file())
        r = self.rendu("lancer", "--bloc", "EP01_004", "--accord", "Jasmine essai")
        self.assertIn("PORTE FERM", r.stderr)

    def test_chaque_image_jointe_a_son_role_dans_le_prompt(self):
        """Aide Higgsfield : « @Image 1 » et dire à quoi elle sert ; guide Seedance : ignorer le décor de la référence."""
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_007", "--accord", "Jasmine essai").returncode, 0)
        p = self.prompt_envoye()
        self.assertIn("CHARACTERS: @Image 1 is Dodoli,", p)
        self.assertIn("@Image 4 is Choka and Agave,", p)
        self.assertIn("ignore the reference backdrop", p)
        self.assertIsNone(re.search(r'["%\n]', p), "caractères que l'invite de commandes Windows abîme")

    def test_avec_une_image_de_depart_le_prompt_ne_redecrit_pas_le_cadre(self):
        debut = png(self.tmp / "cle.png", 1280, 720)
        r = self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai", "--image-debut", str(debut))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = self.prompt_envoye()
        self.assertNotIn("LOCATION:", p)
        self.assertNotIn("LIGHTING:", p)
        self.assertIn("SHOT 1, single continuous shot, 8 s:", p)
        self.assertIn("--start-image", self.appel())

    def test_une_image_de_depart_carree_est_refusee(self):
        """docs/103 de l'ancien dépôt : 47 plans sur 288 avaient hérité du format de leur ancre."""
        carre = png(self.tmp / "carre.png", 512, 512)
        r = self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai", "--image-debut", str(carre))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("16:9", r.stderr)
        self.assertFalse((self.tmp / "appel.json").exists())

    def test_sortie_coupee_apres_paiement(self):
        """Un agent qui écrit « | head » ferme la sortie pendant la génération : le rendu payé reste inscrit."""
        faux = self.tmp / "faux_higgsfield.py"
        faux.write_text(STUB, encoding="utf-8")
        env = dict(os.environ, HIGGSFIELD_BIN=str(faux), STUB_TRACE=str(self.tmp / "appel.json"), STUB_PAUSE="1")
        p = subprocess.Popen([sys.executable, "-B", "-u", str(self.copie / "outils/rendu.py"), "lancer", "--bloc",
                              "EP01_001", "--accord", "Jasmine essai"], env=env, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        for ligne in p.stdout:                              # lire jusqu'au prompt, puis ne plus écouter
            if ligne.startswith(b"  prompt ("):
                p.stdout.readline()
                break
        p.stdout.close()
        p.wait(timeout=60)
        self.assertTrue((self.tmp / "appel.json").exists())
        self.assertEqual(csv_(self.reg)[0]["fichier"], "EP01_001_v1.mp4")
        self.assertTrue((self.copie / "media/ep01/clips/EP01_001_v1.mp4").is_file())

    def test_un_defaut_nomme_rouvre_la_porte_et_les_credits_ne_se_comptent_qu_une_fois(self):
        lancer = lambda: self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai")
        self.assertEqual(lancer().returncode, 0)
        self.assertEqual(self.rendu("noter", "--bloc", "EP01_002", "--verdict", "NON_MESURE").returncode, 0)
        self.assertEqual(self.cadence(), 1)                 # « pas mesuré » par un agent n'ouvre rien
        self.assertNotEqual(lancer().returncode, 0)
        r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "NON_CONFORME", "--cause", "deux oeufs", "--credits", "56")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.cadence(), 0)                 # le défaut nommé ouvre, l'ancien verdict reste lisible
        self.assertEqual(self.rendu("noter", "--bloc", "EP01_002", "--credits", "56").returncode, 0)
        self.assertEqual(lancer().returncode, 0)
        lignes = [x for x in csv_(self.reg) if x["bloc"] == "EP01_002"]
        self.assertEqual([(x["fichier"], x["verdict"], x["credits"]) for x in lignes],
                         [("EP01_002_v1.mp4", "NON_MESURE", "56"), ("EP01_002_v1.mp4", "NON_CONFORME", ""),
                          ("EP01_002_v2.mp4", "", "")])
        for n in (2, 3):
            self.assertEqual(self.rendu("noter", "--bloc", "EP01_002", "--verdict", "NON_CONFORME", "--cause", "flou").returncode, 0)
            r = lancer()
            self.assertEqual(r.returncode, 0 if n == 2 else 1, r.stderr)
        self.assertIn("Quarantaine", r.stderr)              # trois prises, pas une de plus sans décision

    def test_quarantaine_puis_plan_suivant(self):
        for n in (1, 2, 3):
            self.assertEqual(self.rendu("lancer", "--accord", "Jasmine essai").returncode, 0)   # sans --bloc : le prochain
            self.assertEqual(self.rendu("noter", "--bloc", "EP01_001", "--verdict", "NON_CONFORME", "--cause", f"essai {n}").returncode, 0)
        self.assertEqual(len({x["fichier"] for x in csv_(self.reg) if x["bloc"] == "EP01_001"}), 3)
        r = self.rendu("voir")
        self.assertIn("EP01_002 ·", r.stdout.splitlines()[0])          # le bloc en quarantaine est sauté...
        self.assertIn("En quarantaine", r.stdout)                      # ...et signalé
        self.assertIn("EP01_001", r.stdout)

    def test_plan_sans_image_part_en_texte_seul(self):
        r = self.rendu("lancer", "--bloc", "EP01_001", "--accord", "Jasmine essai")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.appel()
        self.assertEqual(a[a.index("--mode") + 1], "t2v")
        self.assertNotIn("--image-references", a)

    def test_seule_une_personne_signe_et_un_rejet_retire(self):
        from verif import valides
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai").returncode, 0)
        for nom in ("Claude", "Kamil"):                                    # lancé par un programme : refusé
            r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "CONFORME", "--par", nom)
            self.assertNotEqual(r.returncode, 0, nom)
        self.assertEqual(valides(csv_(self.reg)), {})
        self.ecrire_ligne("EP01_002", verdict="CONFORME", valide_par="Kamil", date="2027-01-10")
        self.assertEqual(valides(csv_(self.reg)), {"EP01_002": "EP01_002_v1.mp4"})
        self.assertEqual(self.rendu("noter", "--bloc", "EP01_002", "--verdict", "NON_MESURE").returncode, 0)
        self.assertEqual(valides(csv_(self.reg)), {"EP01_002": "EP01_002_v1.mp4"})    # « pas mesuré » ne retire rien
        self.assertEqual(self.cadence(), 0)
        r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "NON_CONFORME", "--cause", "deux oeufs")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(valides(csv_(self.reg)), {})
        self.assertEqual([x["verdict"] for x in csv_(self.reg) if x["bloc"] == "EP01_002"],
                         ["CONFORME", "NON_MESURE", "NON_CONFORME"])
        self.assertEqual(outil(self.copie, "verif.py", "--episode", "1").returncode, 0)

    def test_images_sans_accord_ne_depensent_rien(self):
        for args in (["planche", "--element", "Dodoli"], ["cle", "--bloc", "EP01_027"]):
            r = self.rendu(*args)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse((self.tmp / "appel.json").exists(), args)

    def test_image_cle_avec_les_references(self):
        r = self.rendu("cle", "--bloc", "EP01_027", "--accord", "Jasmine essai")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.appel()
        self.assertEqual(a[2], "nano_banana_flash")
        self.assertEqual(a.count("--image-references"), 2)
        self.assertEqual(len(csv_(self.copie / "production/ep01/images_cles.csv")), 1)

    def test_une_image_cle_ne_porte_ni_replique_ni_duree(self):
        """Une réplique entre guillemets dans un prompt d'image risque de finir écrite dans l'image."""
        self.assertEqual(self.rendu("cle", "--bloc", "EP01_027", "--accord", "Jasmine essai").returncode, 0)
        p = self.prompt_envoye()
        self.assertTrue(p.startswith("Single still frame: the opening moment of the shot. GLOBAL STYLE: "), p[:90])
        self.assertIn("FRAME: Medium shot. Ti-Jacques shakes his head fast", p)
        for absent in ("SPEECH", "says in French", "continuous shot", "10 s"):
            self.assertNotIn(absent, p)
        self.assertTrue(p.endswith("Clean unmarked frame."))

    def test_une_image_de_style_adoptee_part_avec_chaque_plan(self):
        """« Veille à garder une uniformisation au rendu visuel » : une image validée donne le rendu de la série."""
        planches = self.copie / "production/elements/planches"
        planches.mkdir(parents=True, exist_ok=True)
        png(planches / "STYLE.png", 1280, 720)
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai").returncode, 0)
        a = self.appel()
        self.assertEqual(a[len(a) - 1 - a[::-1].index("--image-references") + 1], "production/elements/planches/STYLE.png")
        self.assertIn("@Image 2 is the style reference", self.prompt_envoye())

    def test_une_planche_adoptee_remplace_l_image_officielle(self):
        planches = self.copie / "production/elements/planches"
        planches.mkdir(parents=True, exist_ok=True)
        png(planches / "TiJacques.png", 1280, 720)
        png(planches / "OeufDore.png", 1280, 720)
        r = self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai")
        self.assertEqual(r.returncode, 0, r.stderr)
        a = self.appel()
        self.assertIn("production/elements/planches/TiJacques.png", a)
        self.assertNotIn("production/elements/references/ti-jacques.jpg", a)
        self.assertIn("PROPS: @Image 2 is the golden egg.", self.prompt_envoye())     # jointe : nommée, pas redécrite
        self.assertNotIn("image officielle", r.stdout)

    def test_sans_fiches_une_image_de_depart_part_seule(self):
        """À essayer au test GO / NO-GO : l'ancien moteur faisait des chimères en empilant les fiches sur une image."""
        debut = png(self.tmp / "cle.png", 1280, 720)
        r = self.rendu("lancer", "--bloc", "EP01_027", "--accord", "Jasmine essai", "--image-debut", str(debut), "--sans-fiches")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("--image-references", self.appel())
        self.assertNotIn("@Image", self.prompt_envoye())
        self.assertIn("Characters present in frame: Dodoli, Ti-Jacques, exactly 2", self.prompt_envoye())

    def test_un_fichier_illisible_est_un_defaut_que_la_machine_nomme(self):
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai").returncode, 0)
        machine = [x for x in csv_(self.reg) if x["bloc"] == "EP01_002"][0]["machine"]
        self.assertTrue(machine.startswith("défaut : fichier illisible" if FFMPEG else "non mesuré"), machine)
        r = self.rendu("noter", "--bloc", "EP01_002", "--rien-a-redire")
        self.assertNotEqual(r.returncode, 0)                # l'agent ne valide pas ce que la machine n'a pas validé

    def test_une_signature_de_lot_ou_de_scene_ne_se_donne_pas_par_un_programme(self):
        for args in (["lot", "--blocs", "EP01_001 EP01_002", "--par", "Kamil", "--motif", "scène 0"],
                     ["noter", "--scene", "0.", "--verdict", "CONFORME", "--par", "Kamil"]):
            r = self.rendu(*args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("REFUS", r.stderr)
        self.assertFalse((self.copie / "production/ep01/lots.csv").exists())

class Serveur(http.server.BaseHTTPRequestHandler):
    """Sert un fichier de 1000 octets en entier (« bon »), en n'en donnant que 100 malgré la longueur annoncée
    (« tronque »), ou par morceaux en coupant au milieu (« coupe »)."""
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        corps, mode = self.server.corps, self.server.mode
        self.send_response(200)
        if mode == "coupe":
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            self.wfile.write(b"64\r\n" + corps[:100] + b"\r\n")
        else:
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps if mode == "bon" else corps[:100])
        self.close_connection = True

    def log_message(self, *a):
        pass

class Argent(AvecRendu):
    """Constats V-01, V-02, V-05, V-07, V-09, V-10, V-12, V-13, V-15 de docs/phase0_audit.md : un envoi payant laisse
    toujours une ligne, ferme la porte, compte comme une prise, et se reprend sans repayer."""
    LANCER = ("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai")

    def envoi_en_attente(self, bloc="EP01_002"):
        l = self.lignes(bloc)[-1]
        self.assertEqual((l["fichier"], l["suivi"]), (f"{bloc}_v1.mp4", ATTENDU))
        self.assertEqual(self.cadence(), 1)
        return l

    def test_la_ligne_est_ecrite_avant_l_envoi_et_rien_d_ecrit_pendant_l_attente_n_est_perdu(self):
        self.ecrire_ligne("EP01_001", fichier="EP01_001_v1.mp4", accord_utilisateur="Jasmine", verdict="NON_CONFORME",
                          cause_du_rejet="essai")
        p = self.en_fond(*self.LANCER)
        self.attendre(lambda: self.envois() == 1)
        l = self.envoi_en_attente()                          # la commande n'a encore rien rendu, la ligne est là
        a = self.appels("generate", "create")[0]
        self.assertEqual(l["prompt_exact"], a[a.index("--prompt") + 1])
        self.assertEqual((l["modele"], l["resolution"], l["accord_utilisateur"]), ("seedance_2_5", "720p", "Jasmine essai"))
        self.assertRegex(l["envoye_le"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d")
        self.assertIn("ti-jacques.jpg", l["references"])
        for args in (("lancer", "--bloc", "EP01_004", "--accord", "Jasmine essai"),
                     ("cle", "--bloc", "EP01_027", "--accord", "Jasmine essai"),
                     ("planche", "--element", "Dodoli", "--accord", "Jasmine essai")):
            r = self.rendu(*args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("PORTE FERM", r.stderr, args)
        self.assertIn("EP01_002", outil(self.copie, "verif.py", "--cadence").stdout)
        self.assertEqual(self.rendu("noter", "--bloc", "EP01_001", "--credits", "70").returncode, 0)
        self.assertIsNone(p.poll(), "le rendu devait encore être en attente")
        self.feu_vert()
        self.assertEqual(p.communicate(timeout=60) and p.returncode, 0)
        self.assertEqual(self.envois(), 1)
        self.assertEqual(self.lignes("EP01_001")[0]["credits"], "70")            # la note prise pendant l'attente
        self.assertEqual(self.lignes("EP01_002")[-1]["suivi"], RECU)

    def test_deux_lancers_en_meme_temps_un_seul_part(self):
        a = self.en_fond(*self.LANCER)
        b = self.en_fond("lancer", "--bloc", "EP01_004", "--accord", "Jasmine essai")
        self.attendre(lambda: a.poll() is not None or b.poll() is not None)    # l'un des deux est refusé...
        self.attendre(lambda: self.envois() == 1)                               # ...pendant que l'autre attend son rendu
        self.feu_vert()
        sorties = {p: p.communicate(timeout=60) for p in (a, b)}
        self.assertEqual(sorted(p.returncode for p in sorties), [0, 1], sorties)
        self.assertEqual(self.envois(), 1)
        self.assertIn("PORTE FERM", next(s[1] for p, s in sorties.items() if p.returncode))
        self.assertEqual([x["suivi"] for x in csv_(self.reg) if x["fichier"]], [RECU])

    def test_commande_en_echec_la_ligne_reste_la_porte_se_ferme_et_reprendre_retrouve_le_travail(self):
        r = self.rendu(*self.LANCER, STUB_MODE="echec")
        self.assertEqual(r.returncode, 1)
        self.assertIn("reprendre --bloc EP01_002", r.stderr)
        self.envoi_en_attente()
        brut = (self.copie / "production/ep01/envois/EP01_002_v1.txt").read_text(encoding="utf-8")
        self.assertIn("connection reset by peer", brut)                          # la sortie brute est gardée
        for args in (self.LANCER, ("lancer", "--bloc", "EP01_004", "--accord", "Jasmine essai")):
            r = self.rendu(*args)
            self.assertIn("PORTE FERM", r.stderr)
        self.assertEqual(self.envois(), 1)                                        # la relance ne repaie pas
        r = self.rendu("controler", "--bloc", "EP01_002")
        self.assertNotEqual(r.returncode, 0)
        r = self.rendu("reprendre", "--bloc", "EP01_002")                         # sans identifiant : par la liste
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(self.appels("generate", "list")), 1)
        l = self.lignes("EP01_002")[-1]
        self.assertEqual((l["suivi"], l["travail"]), (RECU, "job-1"))
        self.assertTrue((self.copie / "media/ep01/clips/EP01_002_v1.mp4").is_file())
        self.assertEqual(self.envois(), 1)
        self.assertEqual(self.cadence(), 1)                                       # arrivé, mais pas encore regardé

    def test_delai_depasse_l_identifiant_est_garde_et_reprendre_attend_le_resultat(self):
        r = self.rendu(*self.LANCER, "--attente", "45", STUB_MODE="delai")
        self.assertEqual(r.returncode, 1)
        a = self.appel()
        self.assertEqual(a[a.index("--wait-timeout") + 1], "45m")
        self.assertEqual(self.envoi_en_attente()["travail"], "job-1")
        r = self.rendu("reprendre", STUB_SUITE="en_cours")                        # pas fini : rien ne change
        self.assertEqual(r.returncode, 1)
        self.assertIn("in_progress", r.stdout + r.stderr)
        self.envoi_en_attente()
        r = self.rendu("reprendre")                                               # sans --bloc : le seul envoi ouvert
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.appels("generate", "get"), [["generate", "get", "job-1", "--json"]] * 2)
        self.assertEqual(self.lignes("EP01_002")[-1]["suivi"], RECU)
        self.assertEqual(self.envois(), 1)

    def test_reponse_sans_adresse_puis_abandon_nomme_la_prise_compte_et_la_facturation_reste_a_verifier(self):
        for n in (1, 2, 3):
            r = self.rendu(*self.LANCER, STUB_MODE="refus")
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("nsfw", r.stderr)                                       # le statut lu est montré tel quel
            self.assertEqual(self.cadence(), 1)
            r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "CONFORME", "--par", "Kamil", "--modele", "x")
            self.assertNotEqual(r.returncode, 0)
            r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "NON_CONFORME", "--cause", "refusé (nsfw)")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("account transactions", r.stdout)
            self.assertEqual(self.cadence(), 0)
        l = self.lignes("EP01_002")
        self.assertEqual([x["fichier"] for x in l], [f"EP01_002_v{n}.mp4" for n in (1, 2, 3)])
        self.assertTrue(all(x["suivi"].startswith("abandonné, facturation à vérifier") for x in l), l)
        r = self.rendu(*self.LANCER)
        self.assertIn("Quarantaine", r.stderr)                                    # trois envois, trois prises
        self.assertEqual(self.envois(), 3)
        self.assertEqual(self.rendu("noter", "--bloc", "EP01_002", "--credits", "0").returncode, 0)
        self.assertEqual(self.lignes("EP01_002")[-1]["suivi"], "abandonné, crédits notés")

    def test_reponse_incomprise_la_sortie_brute_est_gardee_et_l_adresse_se_donne_a_la_main(self):
        r = self.rendu(*self.LANCER, STUB_MODE="autre_cle")
        self.assertEqual(r.returncode, 1)
        self.envoi_en_attente()
        self.assertIn("production/ep01/envois/EP01_002_v1.txt", r.stderr)
        brut = (self.copie / "production/ep01/envois/EP01_002_v1.txt").read_text(encoding="utf-8")
        self.assertIn('"output": "file:', brut)
        adresse = re.search(r'"output": "(file:[^"]+)"', brut).group(1)
        r = self.rendu("reprendre", "--bloc", "EP01_002", "--adresse", adresse)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        l = self.lignes("EP01_002")[-1]
        self.assertEqual((l["suivi"], l["adresse_resultat"]), (RECU, adresse))

    def test_sans_identifiant_ni_travail_dans_la_liste_reprendre_dit_quoi_faire(self):
        self.assertEqual(self.rendu(*self.LANCER, STUB_MODE="sans_trace").returncode, 1)
        r = self.rendu("reprendre")
        self.assertEqual(r.returncode, 1)
        self.assertIn("--travail", r.stderr)
        self.assertIn("NON_CONFORME", r.stderr)
        self.envoi_en_attente()

    def test_la_lecture_d_une_reponse_ne_suppose_pas_sa_forme(self):
        from rendu import lire_reponse, travaux_du_prompt, objets_json
        self.assertEqual(lire_reponse('[{"id": "a", "status": "completed", "result_url": "https://x/1.mp4"}]'),
                         (["https://x/1.mp4"], ["a"], ["completed"]))
        self.assertEqual(lire_reponse('{"job_id": 7, "jobs": [{"id": "b", "result_url": ["u1", "u2"], "user": {"id": "moi"}}]}'),
                         (["u1", "u2"], ["7", "b"], []))                          # l'identifiant d'autre chose n'est pas un travail
        self.assertEqual(lire_reponse('waiting...\n{"id": "c", "status": "queued"}\n{"id": "c", "status": "nsfw"}'),
                         ([], ["c"], ["queued", "nsfw"]))
        self.assertEqual(lire_reponse('{"id": "d", "result_url": "https://x/a\\u0026b.mp4", "coupé'),
                         (["https://x/a&b.mp4"], [], []))                         # JSON coupé : l'adresse se lit quand même
        self.assertEqual(lire_reponse("Error: not logged in"), ([], [], []))
        liste = objets_json('{"items": [{"id": "x", "params": {"prompt": "P"}}, {"id": "y", "params": {"prompt": "Q"}}]}')
        self.assertEqual(travaux_du_prompt(liste, "P"), ["x"])

    def test_du_texte_autour_du_json_n_empeche_pas_de_lire_la_reponse(self):
        self.assertEqual(self.rendu(*self.LANCER, STUB_MODE="bavard").returncode, 0)
        self.assertEqual(self.lignes("EP01_002")[-1]["suivi"], RECU)

    def test_deux_resultats_pour_un_envoi_aucun_n_est_perdu(self):
        r = self.rendu(*self.LANCER, STUB_MODE="deux")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        l = self.lignes("EP01_002")[-1]
        self.assertEqual(len(l["adresse_resultat"].split()), 2)
        self.assertEqual(l["travail"], "job-1 job-bis")
        clips = self.copie / "media/ep01/clips"
        self.assertEqual(sorted(p.name for p in clips.iterdir()), ["EP01_002_v1.mp4", "EP01_002_v1_r2.mp4"])
        self.assertIn("EP01_002_v1_r2.mp4", l["note"])
        self.assertIn("EP01_002_v1_r2.mp4", r.stdout)

    def telechargement(self, mode):
        serveur = http.server.HTTPServer(("127.0.0.1", 0), Serveur)
        serveur.corps, serveur.mode = b"x" * 1000, mode
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        adresse = f"http://127.0.0.1:{serveur.server_address[1]}/clip.mp4"
        r = self.rendu(*self.LANCER, STUB_URL=adresse)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TÉLÉCHARGEMENT", r.stderr)
        l = self.envoi_en_attente()
        self.assertEqual((l["adresse_resultat"], l["travail"], l["machine"]), (adresse, "job-1", ""))
        clips = self.copie / "media/ep01/clips"
        self.assertEqual(list(clips.iterdir()), [], "aucun fichier incomplet ne prend le nom du plan")
        serveur.mode = "bon"
        r = self.rendu("reprendre", "--bloc", "EP01_002")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((clips / "EP01_002_v1.mp4").stat().st_size, 1000)
        self.assertEqual(self.lignes("EP01_002")[-1]["suivi"], RECU)
        self.assertEqual(self.envois(), 1)

    def test_telechargement_tronque_la_longueur_annoncee_fait_foi(self):
        self.telechargement("tronque")

    def test_telechargement_coupe_en_cours_de_transfert(self):
        self.telechargement("coupe")

    def test_rendu_py_tue_pendant_l_attente_la_ligne_reste_et_le_travail_se_reprend(self):
        p = self.en_fond(*self.LANCER)
        self.attendre(lambda: self.envois() == 1 and (self.tmp / "travaux.json").exists())
        p.kill()
        p.wait(timeout=30)
        self.envoi_en_attente()
        self.feu_vert()
        self.attendre(lambda: (self.tmp / "appel.json").exists())                # la fausse commande, orpheline, a fini
        r = self.rendu("reprendre")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.lignes("EP01_002")[-1]["suivi"], RECU)
        self.assertEqual(self.envois(), 1)

    def test_si_le_registre_ne_s_ecrit_plus_apres_l_envoi_tout_est_dit_et_le_fichier_est_range(self):
        """Ligne d'envoi retirée à la main pendant l'attente : l'outil ne plante pas et ne se tait pas."""
        p = self.en_fond(*self.LANCER)
        self.attendre(lambda: self.envois() == 1 and self.lignes("EP01_002")[-1]["suivi"] == ATTENDU)
        self.ecrire_ligne("EP01_002", fichier="", envoye_le="", suivi="")
        self.feu_vert()
        sortie, erreurs = p.communicate(timeout=60)
        self.assertEqual(p.returncode, 1, erreurs)
        self.assertIn("REGISTRE NON ÉCRIT", erreurs)
        for attendu in ("adresse_resultat = file:", "travail = job-1", "suivi = reçu", "machine = "):
            self.assertIn(attendu, erreurs)
        self.assertTrue((self.copie / "media/ep01/clips/EP01_002_v1.mp4").is_file())
        self.assertIn("job-1", (self.copie / "production/ep01/envois/EP01_002_v1.txt").read_text(encoding="utf-8"))

    def test_un_fichier_range_a_la_main_resout_l_envoi(self):
        """Résultat téléchargé sur le site après un délai dépassé : on le range sous le nom prévu, puis « reprendre »."""
        self.assertEqual(self.rendu(*self.LANCER, STUB_MODE="sans_trace").returncode, 1)
        clips = self.copie / "media/ep01/clips"
        clips.mkdir(parents=True, exist_ok=True)
        (clips / "EP01_002_v1.mp4").write_bytes(b"clip range a la main")
        r = self.rendu("reprendre")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        l = self.lignes("EP01_002")[-1]
        self.assertEqual(l["suivi"], RECU)
        self.assertIn("déjà sur le disque", l["note"])
        self.assertEqual(self.cadence(), 1)

    def test_un_accord_qui_nomme_un_autre_bloc_est_refuse_avant_l_envoi(self):
        avant = self.reg.read_bytes()
        r = self.rendu("lancer", "--accord", "Jasmine, EP01_002")                 # sans --bloc : EP01_001 partirait
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_001", r.stderr)
        self.assertEqual((self.envois(), self.reg.read_bytes()), (0, avant))
        r = self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine, EP01_002")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_encore_s_inscrit_dans_la_ligne(self):
        for n in (1, 2, 3):
            self.assertEqual(self.rendu(*self.LANCER).returncode, 0)
            self.assertEqual(self.rendu("noter", "--bloc", "EP01_002", "--verdict", "NON_CONFORME", "--cause", "flou").returncode, 0)
        self.assertIn("Quarantaine", self.rendu(*self.LANCER).stderr)
        self.assertEqual(self.rendu(*self.LANCER, "--encore").returncode, 0)
        l = self.lignes("EP01_002")[-1]
        self.assertEqual(l["fichier"], "EP01_002_v4.mp4")
        self.assertIn("--encore", l["note"])
        self.assertEqual(self.lignes("EP01_002")[0]["note"], "")                  # une prise ordinaire n'en dit rien

    def test_un_nom_de_fichier_ne_sert_jamais_deux_fois_meme_apres_une_renumerotation_a_la_main(self):
        """Constat V-08, voie de sortie : Kamil reporte une ligne rendue sous un autre bloc ; son fichier garde son nom."""
        self.ecrire_ligne("EP01_005", fichier="EP01_002_v1.mp4", accord_utilisateur="Jasmine", verdict="NON_CONFORME",
                          cause_du_rejet="essai")
        self.assertEqual(self.rendu(*self.LANCER).returncode, 0)
        self.assertEqual(self.lignes("EP01_002")[-1]["fichier"], "EP01_002_v2.mp4")

    def test_un_bloc_deja_verifie_a_la_main_ne_repart_pas_sans_encore(self):
        self.ecrire_ligne("EP01_001", fichier="EP01_001_v1.mp4", accord_utilisateur="Jasmine", verdict="CONFORME",
                          valide_par="Kamil", date="2027-01-10", modele="essai", credits="56")
        r = self.rendu("lancer", "--bloc", "EP01_001", "--accord", "Jasmine essai")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("déjà vérifié", r.stderr)
        self.assertEqual(self.envois(), 0)
        r = self.rendu("lancer", "--bloc", "EP01_001", "--accord", "Jasmine essai", "--encore")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("déjà vérifié", self.lignes("EP01_001")[-1]["note"])

    def test_la_suite_d_un_plan_ne_part_pas_sans_son_image_de_depart(self):
        self.assertEqual(self.decoupage("\n10|low angle close-up|", "\n+10|low angle close-up|").returncode, 0)
        r = self.rendu("lancer", "--bloc", "EP01_004", "--accord", "Jasmine essai")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_003", r.stderr)
        self.assertIn("--sans-image-debut", r.stderr)
        self.assertEqual(self.envois(), 0)
        self.assertEqual(self.rendu("voir", "--bloc", "EP01_004").returncode, 0)  # « voir » montre toujours le plan
        r = self.rendu("lancer", "--bloc", "EP01_004", "--accord", "Jasmine essai", "--sans-image-debut")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("--start-image", self.appel())
        self.assertIn("--sans-image-debut", self.lignes("EP01_004")[-1]["note"])

    def test_tout_ce_qui_peut_echouer_echoue_avant_l_envoi(self):
        lignes = csv_(self.reg)
        def ecrire(garder, colonnes):
            with open(self.reg, "w", encoding="utf-8-sig", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n", extrasaction="ignore")
                w.writeheader(); w.writerows(x for x in lignes if garder(x))
        ecrire(lambda x: x["bloc"] != "EP01_004", list(lignes[0]))                # ligne du bloc disparue
        r = self.rendu("lancer", "--bloc", "EP01_004", "--accord", "Jasmine essai")
        self.assertIn("construire.py", r.stderr)
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)
        self.assertIn("EP01_004", v.stdout)
        ecrire(lambda x: True, [c for c in lignes[0] if c not in ("envoye_le", "suivi")])   # registre d'avant
        r = self.rendu(*self.LANCER)
        self.assertIn("construire.py", r.stderr)
        ecrire(lambda x: True, list(lignes[0]))
        (self.copie / "media").write_text("un fichier là où le dossier des clips doit se créer", encoding="utf-8")
        r = self.rendu(*self.LANCER)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("media", r.stderr)
        (self.copie / "media").unlink()
        r = self.rendu(*self.LANCER, "--credits", "56")                           # n'est plus ignoré en silence
        self.assertNotEqual(r.returncode, 0)
        absent = dict(self.env(), HIGGSFIELD_BIN=str(self.tmp / "absent.py"))
        r = subprocess.run([sys.executable, "-B", str(self.copie / "outils/rendu.py"), *self.LANCER], env=absent,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.envois(), 0)
        self.assertEqual([x for x in csv_(self.reg) if x["fichier"]], [])         # aucune ligne d'envoi laissée pour rien
        self.assertEqual(self.cadence(), 0)

    def test_construire_garde_la_ligne_d_un_envoi_en_attente(self):
        self.assertEqual(self.rendu(*self.LANCER, STUB_MODE="echec").returncode, 1)
        avant = self.envoi_en_attente()
        self.assertEqual(outil(self.copie, "construire.py", "--episode", "1").returncode, 0)
        self.assertEqual(self.envoi_en_attente(), avant)

    def test_la_publication_attend_les_credits_de_chaque_rendu(self):
        self.ecrire_ligne("EP01_001", fichier="EP01_001_v1.mp4", accord_utilisateur="Jasmine", verdict="NON_CONFORME",
                          cause_du_rejet="essai")
        interdit = lambda: next(x for x in outil(self.copie, "verif.py", "--publication", "--episode", "1").stdout.splitlines()
                                if "PUBLICATION INTERDITE" in x)
        self.assertIn("1 rendu(s) sans crédits notés", interdit())
        self.ecrire_ligne("EP01_001", credits="56")
        self.assertNotIn("sans crédits notés", interdit())

    def test_un_plan_fait_sur_le_site_ne_pretend_rien(self):
        r = self.rendu("noter", "--bloc", "EP01_003", "--fichier", "site.mp4", "--accord", "Jasmine, site")
        self.assertEqual(r.returncode, 0, r.stderr)
        l = self.lignes("EP01_003")[-1]
        self.assertEqual((l["resolution"], l["envoye_le"], l["suivi"]), ("", "", ""))
        self.assertNotIn("GLOBAL STYLE", l["prompt_exact"])

    def test_un_verrou_reste_apres_un_plantage_est_signale_puis_repris(self):
        v = self.copie / "production/ecriture.verrou"
        v.write_text("processus 1, hier", encoding="utf-8")
        os.utime(v, (time.time() - 600,) * 2)
        self.ecrire_ligne("EP01_001", fichier="EP01_001_v1.mp4", accord_utilisateur="Jasmine")
        r = self.rendu("noter", "--bloc", "EP01_001", "--verdict", "NON_CONFORME", "--cause", "essai")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("VERROU ANCIEN", r.stderr)
        self.assertFalse(v.exists())
        self.assertEqual(self.lignes("EP01_001")[-1]["verdict"], "NON_CONFORME")

    def test_un_verrou_tenu_fait_attendre_puis_refuse_sans_rien_ecrire(self):
        v = self.copie / "production/ecriture.verrou"
        v.write_text("processus 1, à l'instant", encoding="utf-8")
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import ecriture\n"
                "try:\n    with ecriture.verrou(attente_s=0.3): print('pris')\n"
                "except ecriture.Verrouille: print('refus')")
        r = subprocess.run([sys.executable, "-B", "-c", code, str(self.copie / "outils")], capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "refus", r.stderr)
        self.assertTrue(v.exists())

class Images(AvecRendu):
    """Constats V-03, V-06, C-04, C-11 de docs/phase0_audit.md : une image payée (image clé, planche) suit le chemin
    d'un plan. Ligne écrite avant l'envoi, porte, trois essais par sujet, reprise, crédits, estimation."""
    CLE = ("cle", "--bloc", "EP01_027", "--accord", "Jasmine essai")
    PLANCHE = ("planche", "--element", "Dodoli", "--accord", "Jasmine essai")

    def journal(self, planches=False):
        f = self.copie / ("production/elements/planches/essais/journal.csv" if planches else "production/ep01/images_cles.csv")
        return csv_(f) if f.is_file() else []

    def publication(self):
        return next(x for x in outil(self.copie, "verif.py", "--publication", "--episode", "1").stdout.splitlines()
                    if "PUBLICATION INTERDITE" in x)

    def test_la_ligne_d_une_image_est_ecrite_avant_l_envoi_et_ferme_la_porte(self):
        p = self.en_fond(*self.CLE)
        self.attendre(lambda: self.envois() == 1)
        l, = self.journal()                                  # la commande n'a encore rien rendu, la ligne est là
        a = self.appels("generate", "create")[0]
        self.assertEqual((l["sujet"], l["fichier"], l["suivi"]), ("EP01_027", "EP01_027_v1.png", ATTENDU))
        self.assertEqual(l["prompt_exact"], a[a.index("--prompt") + 1])
        self.assertEqual((l["modele"], l["resolution"], l["accord_utilisateur"]), ("nano_banana_flash", "2k", "Jasmine essai"))
        self.assertRegex(l["envoye_le"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d")
        self.assertRegex(l["references"], r"^Dodoli=production/elements/references/dodoli\.jpg#[0-9a-f]{10} TiJacques=\S+#[0-9a-f]{10}$")
        self.assertEqual(a[a.index("--wait") + 1:], ["--wait-timeout", "30m", "--json"])
        v = outil(self.copie, "verif.py", "--cadence")
        self.assertEqual(v.returncode, 1)
        self.assertIn("EP01_027_v1.png", v.stdout)
        for args in (("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai"),
                     ("cle", "--bloc", "EP01_002", "--accord", "Jasmine essai"), self.PLANCHE):
            r = self.rendu(*args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("PORTE FERM", r.stderr, args)
        self.assertIsNone(p.poll(), "l'image devait encore être en attente")
        self.feu_vert()
        self.assertEqual(p.communicate(timeout=60) and p.returncode, 0)
        self.assertEqual(self.envois(), 1)
        l, = self.journal()
        self.assertEqual((l["suivi"], l["travail"]), (RECU, "job-1"))
        self.assertTrue(l["adresse_resultat"].startswith("file:"))
        self.assertTrue((self.copie / "media/ep01/cles/EP01_027_v1.png").is_file())
        self.assertEqual(self.cadence(), 0)                  # une image reçue ne ferme pas la porte

    def test_une_planche_suit_le_meme_chemin(self):
        r = self.rendu(*self.PLANCHE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        l, = self.journal(planches=True)
        self.assertEqual((l["sujet"], l["fichier"], l["suivi"], l["modele"], l["resolution"]),
                         ("Dodoli", "Dodoli_v1.png", RECU, "nano_banana_flash", "2k"))
        self.assertEqual(l["prompt_exact"], self.prompt_envoye())
        self.assertRegex(l["references"], r"^Dodoli=production/elements/references/dodoli\.jpg#[0-9a-f]{10}$")
        self.assertTrue((self.copie / "production/elements/planches/essais/Dodoli_v1.png").is_file())
        self.assertIn("Dodoli_v1", l["machine"] + r.stdout)

    def test_une_image_ne_part_pas_quand_un_rendu_attend_un_regard(self):
        """Oubli 1 du vérificateur de cohérence : une planche partait porte fermée."""
        self.ecrire_ligne("EP01_001", fichier="EP01_001_v1.mp4", accord_utilisateur="Jasmine")
        self.assertEqual(self.cadence(), 1)
        for args in (self.CLE, self.PLANCHE):
            r = self.rendu(*args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("PORTE FERM", r.stderr, args)
        self.assertEqual(self.envois(), 0)
        self.assertEqual(self.journal() + self.journal(planches=True), [])

    def test_trois_essais_par_sujet_pas_un_de_plus_sans_decision(self):
        for n in (1, 2, 3):
            self.assertEqual(self.rendu(*self.CLE).returncode, 0)
        r = self.rendu(*self.CLE)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--encore", r.stderr)
        self.assertEqual(self.envois(), 3)
        self.assertEqual(self.rendu("cle", "--bloc", "EP01_002", "--accord", "Jasmine essai").returncode, 0)   # autre sujet
        self.assertEqual(self.rendu(*self.CLE, "--encore").returncode, 0)
        essais = [x for x in self.journal() if x["sujet"] == "EP01_027"]
        self.assertEqual([x["fichier"] for x in essais], [f"EP01_027_v{n}.png" for n in (1, 2, 3, 4)])
        self.assertIn("--encore", essais[-1]["note"])
        self.assertEqual(essais[0]["note"], "")

    def test_image_en_echec_la_ligne_reste_et_reprendre_retrouve_le_travail(self):
        r = self.rendu(*self.CLE, STUB_MODE="echec")
        self.assertEqual(r.returncode, 1)
        self.assertIn("reprendre --image EP01_027_v1.png", r.stderr)
        l, = self.journal()
        self.assertEqual(l["suivi"], ATTENDU)
        self.assertEqual(self.cadence(), 1)
        brut = (self.copie / "production/ep01/envois/EP01_027_v1_image.txt").read_text(encoding="utf-8")
        self.assertIn("connection reset by peer", brut)
        self.assertIn("PORTE FERM", self.rendu(*self.CLE).stderr)
        self.assertEqual(self.envois(), 1)                   # la relance ne repaie pas
        r = self.rendu("reprendre")                          # le seul envoi ouvert, retrouvé par son prompt
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.appels("generate", "list"), [["generate", "list", "--image", "--size", "50", "--json"]])
        l, = self.journal()
        self.assertEqual((l["suivi"], l["travail"]), (RECU, "job-1"))
        self.assertTrue((self.copie / "media/ep01/cles/EP01_027_v1.png").is_file())
        self.assertEqual((self.envois(), self.cadence()), (1, 0))

    def test_delai_depasse_pour_une_planche_l_identifiant_est_garde(self):
        r = self.rendu(*self.PLANCHE, "--attente", "45", STUB_MODE="delai")
        self.assertEqual(r.returncode, 1)
        a = self.appel()
        self.assertEqual(a[a.index("--wait-timeout") + 1], "45m")
        l, = self.journal(planches=True)
        self.assertEqual((l["suivi"], l["travail"]), (ATTENDU, "job-1"))
        r = self.rendu("reprendre", "--image", "Dodoli_v1.png", STUB_SUITE="en_cours")
        self.assertEqual(r.returncode, 1)
        self.assertIn("in_progress", r.stdout + r.stderr)
        r = self.rendu("reprendre", "--image", "Dodoli_v1.png")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.appels("generate", "get"), [["generate", "get", "job-1", "--json"]] * 2)
        self.assertEqual(self.journal(planches=True)[0]["suivi"], RECU)
        self.assertEqual(self.envois(), 1)

    def test_image_sans_adresse_puis_abandon_nomme_l_essai_compte_et_le_nom_n_est_jamais_repris(self):
        for n in (1, 2, 3):
            r = self.rendu(*self.CLE, STUB_MODE="refus")
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertIn("nsfw", r.stderr)
            self.assertEqual(self.cadence(), 1)
            r = self.rendu("noter", "--image", f"EP01_027_v{n}.png", "--verdict", "NON_CONFORME", "--cause", "refusé (nsfw)")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("account transactions", r.stdout)
            self.assertEqual(self.cadence(), 0)
        l = self.journal()
        self.assertEqual([x["fichier"] for x in l], [f"EP01_027_v{n}.png" for n in (1, 2, 3)])    # jamais deux fois le même nom
        self.assertTrue(all(x["suivi"].startswith("abandonné, facturation à vérifier") for x in l), l)
        self.assertEqual({(x["verdict"], x["cause_du_rejet"]) for x in l}, {("NON_CONFORME", "refusé (nsfw)")})
        self.assertIn("--encore", self.rendu(*self.CLE).stderr)                               # trois envois, trois essais
        self.assertEqual(self.envois(), 3)
        self.assertIn("3 image(s) sans crédits notés", self.publication())
        for n in (1, 2, 3):
            self.assertEqual(self.rendu("noter", "--image", f"EP01_027_v{n}.png", "--credits", "0").returncode, 0)
        self.assertEqual(self.journal()[-1]["suivi"], "abandonné, crédits notés")
        self.assertNotIn("image(s) sans crédits", self.publication())

    def telechargement(self, mode):
        serveur = http.server.HTTPServer(("127.0.0.1", 0), Serveur)
        serveur.corps, serveur.mode = b"x" * 1000, mode
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        adresse = f"http://127.0.0.1:{serveur.server_address[1]}/image.png"
        r = self.rendu(*self.CLE, STUB_URL=adresse)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TÉLÉCHARGEMENT", r.stderr)
        l, = self.journal()
        self.assertEqual((l["suivi"], l["adresse_resultat"], l["travail"]), (ATTENDU, adresse, "job-1"))
        cles = self.copie / "media/ep01/cles"
        self.assertEqual(list(cles.iterdir()), [], "aucun fichier incomplet ne prend le nom de l'image")
        self.assertEqual(self.cadence(), 1)
        serveur.mode = "bon"
        r = self.rendu("reprendre", "--image", "EP01_027_v1.png")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((cles / "EP01_027_v1.png").stat().st_size, 1000)
        self.assertEqual((self.journal()[0]["suivi"], self.envois()), (RECU, 1))

    def test_image_tronquee_la_longueur_annoncee_fait_foi(self):
        self.telechargement("tronque")

    def test_image_coupee_en_cours_de_transfert(self):
        self.telechargement("coupe")

    def test_deux_images_en_meme_temps_une_seule_part(self):
        a = self.en_fond(*self.CLE)
        b = self.en_fond(*self.PLANCHE)
        self.attendre(lambda: a.poll() is not None or b.poll() is not None)
        self.attendre(lambda: self.envois() == 1)
        self.feu_vert()
        sorties = {p: p.communicate(timeout=60) for p in (a, b)}
        self.assertEqual(sorted(p.returncode for p in sorties), [0, 1], sorties)
        self.assertEqual(self.envois(), 1)
        self.assertIn("PORTE FERM", next(s[1] for p, s in sorties.items() if p.returncode))
        self.assertEqual([x["suivi"] for x in self.journal() + self.journal(planches=True)], [RECU])

    def test_modele_et_resolution_donnes_sont_honores_et_inscrits(self):
        r = self.rendu(*self.CLE, "--modele", "nano_banana_2", "--resolution", "1k")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.appel()
        self.assertEqual((a[2], a[a.index("--resolution") + 1]), ("nano_banana_2", "1k"))
        self.assertEqual((self.journal()[0]["modele"], self.journal()[0]["resolution"]), ("nano_banana_2", "1k"))
        r = self.rendu("planche", "--element", "Goyave", "--accord", "Jasmine essai", "--modele", "nano_banana_2")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        a = self.appel()
        self.assertEqual((a[2], a[a.index("--resolution") + 1]), ("nano_banana_2", "2k"))       # défaut inchangé
        self.assertEqual(self.journal(planches=True)[0]["modele"], "nano_banana_2")

    def test_les_credits_d_une_image_se_notent_et_la_publication_les_attend(self):
        self.assertEqual(self.rendu(*self.CLE).returncode, 0)
        self.assertEqual(self.rendu(*self.PLANCHE).returncode, 0)
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 0, v.stdout)
        self.assertIn("EP01_027_v1.png", v.stdout)           # listée : image sans crédits
        self.assertIn("Dodoli_v1.png", v.stdout)
        self.assertIn("2 image(s) sans crédits notés", self.publication())
        r = self.rendu("noter", "--image", "EP01_027_v1.png", "--credits", "4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rendu("noter", "--image", "Dodoli_v1.png", "--credits", "2,5").returncode, 2)   # argparse : un nombre
        self.assertEqual(self.rendu("noter", "--image", "Dodoli_v1.png", "--credits", "2.5").returncode, 0)
        self.assertEqual((self.journal()[0]["credits"], self.journal(planches=True)[0]["credits"]), ("4", "2.5"))
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertIn("crédits notés : 4", v.stdout)         # comptés avec ceux des vidéos de l'épisode
        self.assertIn("crédits notés : 2.5", v.stdout)       # les planches, communes à tous les épisodes
        self.assertNotIn("image(s) sans crédits", self.publication())
        r = self.rendu("noter", "--image", "inconnue.png", "--credits", "1")
        self.assertNotEqual(r.returncode, 0)

    def test_une_image_ne_se_declare_pas_bonne_par_l_outil(self):
        self.assertEqual(self.rendu(*self.CLE).returncode, 0)
        for args in (("--verdict", "CONFORME", "--par", "Kamil"), ("--rien-a-redire",), ("--verdict", "NON_CONFORME")):
            r = self.rendu("noter", "--image", "EP01_027_v1.png", *args)
            self.assertNotEqual(r.returncode, 0, args)
        r = self.rendu("noter", "--image", "EP01_027_v1.png", "--verdict", "NON_CONFORME", "--cause", "deux Dodoli")
        self.assertEqual(r.returncode, 0, r.stderr)
        l, = self.journal()
        self.assertEqual((l["verdict"], l["cause_du_rejet"], l["suivi"]), ("NON_CONFORME", "deux Dodoli", RECU))

    def test_une_estimation_qui_joint_un_fichier_le_dit_et_demande_l_accord(self):
        """Constat V-06. Aide de la commande : « Local file paths are auto-uploaded. »"""
        couts = lambda: self.appels("generate", "cost")
        for args in (("cle", "--bloc", "EP01_027", "--cout"), ("planche", "--element", "Dodoli", "--cout"),
                     ("voir", "--bloc", "EP01_007", "--cout")):
            r = self.rendu(*args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertIn("REFUS", r.stderr, args)
            self.assertIn("dodoli.jpg", r.stdout, args)      # ce qui partirait est dit avant
            self.assertEqual(couts(), [], args)
        r = self.rendu("cle", "--bloc", "EP01_027", "--cout", "--accord", "Jasmine, estimation EP01_027")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fausse estimation : 4 credits", r.stdout)
        c, = couts()
        self.assertEqual((c[2], c.count("--image-references"), c[c.index("--resolution") + 1]), ("nano_banana_flash", 2, "2k"))
        self.assertEqual((self.envois(), self.journal()), (0, []))                             # --cout n'envoie jamais de rendu
        r = self.rendu("voir", "--bloc", "EP01_007", "--cout", "--accord", "Jasmine, estimation EP01_007")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(couts()[-1].count("--image-references"), 4)
        garde = (self.copie / "production/ep01/envois/estimations.txt").read_text(encoding="utf-8")
        self.assertIn("fausse estimation : 4 credits", garde)                                   # le coût lu est gardé
        self.assertIn("Jasmine, estimation EP01_007", garde)
        # sans fichier joint, l'estimation reste libre
        for args in (("voir", "--cout"), ("planche", "--element", "Goyave", "--cout")):
            n = len(couts())
            r = self.rendu(*args)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(len(couts()), n + 1, args)
            self.assertNotIn("--image-references", couts()[-1])
        r = self.rendu("voir", "--bloc", "EP01_007", "--cout", "--accord", "Jasmine, EP01_002")   # accord pour un autre bloc
        self.assertNotEqual(r.returncode, 0)
        r = self.rendu("voir", "--cout", STUB_MODE="cout_refuse")
        self.assertNotEqual(r.returncode, 0)                 # une estimation non obtenue ne passe pas pour un coût
        self.assertIn("not logged in", r.stdout + r.stderr)
        r = self.rendu("lancer", "--bloc", "EP01_002", "--cout", "--accord", "Jasmine essai")
        self.assertNotEqual(r.returncode, 0)                 # « --cout » ne se glisse pas dans un envoi payant
        self.assertEqual((self.envois(), self.cadence()), (0, 0))

    def test_le_resultat_garde_sa_vraie_extension(self):
        jpg = self.tmp / "resultat.jpg"
        jpg.write_bytes(b"\xff\xd8\xff\xc0\x00\x11\x08\x04\x80\x08\x00\x03" + b"\x00" * 20)      # en-tête JPEG 2048×1152
        r = self.rendu(*self.CLE, media=jpg)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        l, = self.journal()
        self.assertEqual((l["fichier"], l["suivi"]), ("EP01_027_v1.jpg", RECU))
        self.assertIn("2048×1152", l["machine"])
        self.assertEqual([p.name for p in (self.copie / "media/ep01/cles").iterdir()], ["EP01_027_v1.jpg"])
        self.assertEqual(self.rendu(*self.CLE, media=jpg).returncode, 0)
        self.assertEqual(self.journal()[-1]["fichier"], "EP01_027_v2.jpg")

    def test_tout_ce_qui_peut_echouer_pour_une_image_echoue_avant_l_envoi(self):
        (self.copie / "production/elements/references/dodoli.jpg").rename(self.tmp / "dodoli.jpg")
        r = self.rendu(*self.PLANCHE)                        # image de référence déclarée mais absente
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("dodoli.jpg", r.stderr)
        r = self.rendu(*self.CLE)                            # personnage sans visuel : refus inchangé
        self.assertIn("aucun visuel", r.stderr)
        (self.tmp / "dodoli.jpg").rename(self.copie / "production/elements/references/dodoli.jpg")
        (self.copie / "production/ep01/images_cles.csv").mkdir()                              # journal non inscriptible
        r = self.rendu(*self.CLE)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("images_cles.csv", r.stderr)
        (self.copie / "production/ep01/images_cles.csv").rmdir()
        r = self.rendu("cle", "--bloc", "EP01_027", "--accord", "Jasmine, EP01_002")           # accord pour un autre bloc
        self.assertNotEqual(r.returncode, 0)
        r = self.rendu(*self.CLE, "--credits", "4")          # se note après, n'est plus ignoré en silence
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual((self.envois(), self.journal(), self.cadence()), (0, [], 0))

    def test_un_journal_d_avant_garde_ses_lignes_et_prend_les_nouvelles_colonnes(self):
        f = self.copie / "production/ep01/images_cles.csv"
        f.write_text("sujet;fichier;accord_utilisateur;date\nEP01_027;EP01_027_v1.png;Jasmine;2026-12-26\n", encoding="utf-8-sig")
        self.assertEqual(self.rendu(*self.CLE).returncode, 0)
        l = self.journal()
        self.assertEqual([(x["fichier"], x["accord_utilisateur"], x["date"]) for x in l],
                         [("EP01_027_v1.png", "Jasmine", "2026-12-26"), ("EP01_027_v2.png", "Jasmine essai", "")])
        self.assertIn("2 image(s) sans crédits notés", self.publication())

class Suite(Copie):
    """Constats V-08, V-11, EP01_007, EP01_011-a et C-08 de docs/phase0_audit.md."""

    def couper_le_bloc(self, n):
        """Coupe le bloc n en deux moitiés, la seconde avec « + » : le geste que le kit recommande au test."""
        d = self.copie / "production/ep01/decoupage.txt"
        lignes = d.read_text(encoding="utf-8").split("\n")
        blocs = [i for i, l in enumerate(lignes) if re.match(r"\+?\d+\|", l)]
        i = blocs[n - 1]
        duree, reste = lignes[i].lstrip("+").split("|", 1)
        champs = reste.split("|")
        champs[2] = ""                                       # la réplique reste sur la première moitié
        lignes[i:i + 1] = [f"{int(duree) // 2}|{reste}", f"+{int(duree) - int(duree) // 2}|" + "|".join(champs)]
        d.write_text("\n".join(lignes), encoding="utf-8")
        return outil(self.copie, "construire.py", "--episode", "1")

    def test_construire_refuse_de_decaler_un_bloc_deja_rendu(self):
        self.ecrire_ligne("EP01_004", fichier="EP01_004_v1.mp4", accord_utilisateur="Jasmine", verdict="CONFORME",
                          valide_par="Kamil", date="2027-01-10", modele="essai")
        d = self.copie / "production/ep01/decoupage.txt"
        avant = {f: (self.copie / "production/ep01" / f).read_bytes() for f in ("plans.json", "registre.csv", "script.md")}
        origine = d.read_text(encoding="utf-8")
        r = self.couper_le_bloc(1)                           # 103 blocs : l'ancien EP01_003 deviendrait EP01_004
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_004", r.stderr)
        self.assertIn("EP01_004_v1.mp4", r.stderr)
        self.assertIn("EP01_005", r.stderr)                  # où irait le plan rendu
        self.assertIn("Kamil", r.stderr)                     # quoi faire
        for f, contenu in avant.items():                     # rien n'est régénéré
            self.assertEqual((self.copie / "production/ep01" / f).read_bytes(), contenu, f)
        d.write_text(origine, encoding="utf-8")
        r = self.couper_le_bloc(10)                          # après le dernier bloc rendu : rien de rendu ne bouge
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(lire("production/ep01/plans.json", self.copie)["blocs"]), 103)
        r = self.decoupage("stretches his curled tail to catch the rolling egg", "stretches his tail to catch the rolling egg")
        self.assertEqual(r.returncode, 0, r.stderr)          # reformuler l'action d'un bloc rendu reste permis

    def test_construire_refuse_aussi_un_bloc_rendu_retire_ou_deplace(self):
        self.ecrire_ligne("EP01_004", fichier="EP01_004_v1.mp4", accord_utilisateur="Jasmine", verdict="NON_CONFORME",
                          cause_du_rejet="flou")
        d = self.copie / "production/ep01/decoupage.txt"
        origine = d.read_text(encoding="utf-8")
        lignes = origine.split("\n")
        blocs = [i for i, l in enumerate(lignes) if re.match(r"\+?\d+\|", l)]
        sans = lignes[:blocs[1]] + lignes[blocs[1] + 1:]     # EP01_002 retiré : EP01_004 désignerait l'ancien EP01_005
        d.write_text("\n".join(sans), encoding="utf-8")
        r = outil(self.copie, "construire.py", "--episode", "1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_004", r.stderr)
        echange = list(lignes)                               # même nombre de blocs, ordre changé
        echange[blocs[3]], echange[blocs[4]] = lignes[blocs[4]], lignes[blocs[3]]
        d.write_text("\n".join(echange), encoding="utf-8")
        r = outil(self.copie, "construire.py", "--episode", "1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_004", r.stderr)
        d.write_text(origine, encoding="utf-8")
        self.assertEqual(outil(self.copie, "construire.py", "--episode", "1").returncode, 0)

    def test_verif_signale_un_rendu_dont_la_duree_n_est_plus_celle_du_bloc(self):
        self.ecrire_ligne("EP01_004", fichier="EP01_004_v1.mp4", accord_utilisateur="Jasmine", verdict="CONFORME",
                          valide_par="Kamil", date="2027-01-10", modele="essai", duree_s="8")
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)
        self.assertRegex(v.stdout, r"ERREUR : .*EP01_004_v1\.mp4.*8 s.*10 s")
        self.ecrire_ligne("EP01_004", verdict="NON_CONFORME", cause_du_rejet="flou", valide_par="")
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 0, v.stdout)          # une prise rejetée n'est plus montée : rien à signaler

    @unittest.skipUnless(FFMPEG, "ffmpeg et ffprobe nécessaires")
    def test_la_publication_mesure_le_montage_final(self):
        """Constat V-11 : un fichier vide suffisait à lever « aucun montage final »."""
        sortie = self.copie / "media/ep01/sortie"
        sortie.mkdir(parents=True)
        final = sortie / "EP01_FR_web.mp4"
        def interdit():
            return next(x for x in outil(self.copie, "verif.py", "--publication", "--episode", "1").stdout.splitlines()
                        if "PUBLICATION INTERDITE" in x)
        def video(secondes):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=black:s=16x16:r=1:d={secondes}",
                            "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", str(final)], check=True)
        self.assertIn("aucun montage final", interdit())
        final.write_bytes(b"")
        self.assertIn("EP01_FR_web.mp4 illisible", interdit())
        video(900)
        self.assertRegex(interdit(), r"EP01_FR_web\.mp4 dure 900\.\d+ s .*1199.*1201")
        video(1200)
        self.assertNotIn("EP01_FR_web.mp4", interdit())
        self.assertNotIn("aucun montage final", interdit())

    def test_verif_mesure_le_prompt_tel_qu_il_part(self):
        """Constat EP01_007 : la longueur et les mots interdits se jugent sur le texte envoyé, images jointes comprises."""
        f = self.copie / "canon/serie.json"
        serie = json.loads(f.read_text(encoding="utf-8"))
        dans_plans = len(bloc(7, self.copie)["prompt"])
        voir = outil(self.copie, "rendu.py", "voir", "--bloc", "EP01_007").stdout
        envoye = int(re.search(r"prompt \((\d+) caractères\)", voir).group(1))
        self.assertGreater(envoye, dans_plans)
        serie["prompt_max_caracteres"] = envoye - 1          # le texte de plans.json passe, celui qui part dépasse
        f.write_text(json.dumps(serie, ensure_ascii=False), encoding="utf-8")
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)
        self.assertIn(f"EP01_007 : prompt envoyé de {envoye} caractères", v.stdout)
        serie["prompt_max_caracteres"] = envoye
        serie["consigne_reference"] = "Identity locked to each reference, without the reference backdrop."
        f.write_text(json.dumps(serie, ensure_ascii=False), encoding="utf-8")
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)                    # un interdit qui n'arrive qu'avec une image jointe
        self.assertIn("EP01_007 : mot interdit dans le prompt envoyé « without »", v.stdout)
        self.assertNotIn("EP01_001 : mot interdit", v.stdout)                                  # plan sans image jointe

    FAUTIVES = ("medium shot, the birds drop into frame", "medium shot, the birds crash into frame",
                "medium shot, both facing camera", "far wide shot on the lava field", "close-up two-shot with egg",
                "two-shot, facing camera", "medium shot, facing camera", "close-up, slow pan from his face to the grass",
                "close-up, slow tilt up from his hands to his face", "close-up on the leaf pouch", "close-up on the pouch")

    def test_la_camera_ne_porte_ni_action_ni_sujet_ni_lieu(self):
        """Constat EP01_011-a : neuf lignes de caméra du pilote répétaient l'action, nommaient un sujet ou un lieu."""
        from verif import camera_fautive
        for camera in self.FAUTIVES:
            self.assertIn("cadre et son mouvement", camera_fautive(camera) or "", camera)
        for b in lire("production/ep01/plans.json")["blocs"]:
            self.assertIsNone(camera_fautive(b["camera"]), (b["id"], b["camera"]))
        for camera in ("medium shot", "far wide shot", "close-up", "two-shot", "close-up, slow pan", "close-up, slow tilt up",
                       "close-up, slow pull back to a medium shot", "two-shot, faces close", "high angle, slow push in",
                       "wide shot, slow pan right", "low angle close-up, then slow tilt up"):
            self.assertIsNone(camera_fautive(camera), camera)
        d = self.copie / "production/ep01/decoupage.txt"
        origine = d.read_text(encoding="utf-8")
        self.assertEqual(origine.count("\n10|low angle close-up|"), 1)
        d.write_text(origine.replace("\n10|low angle close-up|", "\n10|low angle close-up on his tail|"), encoding="utf-8")
        self.assertEqual(outil(self.copie, "construire.py", "--episode", "1").returncode, 0)
        v = outil(self.copie, "verif.py", "--episode", "1")
        self.assertEqual(v.returncode, 1)
        self.assertRegex(v.stdout, r"EP01_004 : caméra .*« on his tail »")

    def test_les_douze_lignes_de_camera_du_pilote_sont_corrigees(self):
        """Les neuf de l'audit, et les trois « close-up on the (leaf) pouch » relevées par son vérificateur."""
        cameras = {b["id"]: b["camera"] for b in lire("production/ep01/plans.json")["blocs"]}
        attendu = {11: "medium shot", 42: "medium shot", 54: "medium shot", 101: "medium shot", 99: "far wide shot",
                   19: "close-up", 62: "two-shot", 75: "close-up, slow pan", 81: "close-up, slow tilt up",
                   61: "close-up", 68: "close-up", 77: "close-up"}
        self.assertEqual({n: cameras[f"EP01_{n:03d}"] for n in attendu}, attendu)

    def test_la_planche_d_un_duo_demande_deux_personnages(self):
        """Constat C-08 : « one character » et « the same single design » pour Choka et Agave."""
        self.assertEqual(outil(self.copie, "construire.py").returncode, 0)
        planches = {e["element"]: e["prompt_planche"] for e in lire("production/elements/elements.json", self.copie)}
        duo = planches["ChokaAgave"]
        self.assertIn("Character model sheet of two characters: two small round mynah birds", duo)
        self.assertIn("keeps its own head colour in every view", duo)
        for faux in ("one character", "single design"):
            self.assertNotIn(faux, duo)
        self.assertIn("Character model sheet of one character:", planches["Dodoli"])
        self.assertIn("Every view shows the same single design.", planches["Dodoli"])
        self.assertEqual(lire("production/elements/elements.json", self.copie), lire("production/elements/elements.json"))
        r = outil(self.copie, "rendu.py", "planche", "--element", "ChokaAgave")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("@Image 1 shows the two characters", r.stdout)
        self.assertNotIn("is the character", r.stdout)
        self.assertIn("@Image 1 is the character", outil(self.copie, "rendu.py", "planche", "--element", "Dodoli").stdout)

@unittest.skipUnless(hasattr(os, "openpty"), "pas de pseudo-terminal sur ce système")
class Signature(AvecRendu):
    """Ce que seul Kamil peut faire : les mêmes commandes, tapées dans un terminal."""

    def test_kamil_valide_un_plan_dans_son_terminal(self):
        from verif import valides
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai").returncode, 0)
        r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "CONFORME", "--par", "Kamil", clavier=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(valides(csv_(self.reg)), {"EP01_002": "EP01_002_v1.mp4"})

    def test_meme_au_clavier_un_nom_de_machine_ne_signe_pas(self):
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai").returncode, 0)
        r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "CONFORME", "--par", "Claude", clavier=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(csv_(self.reg)[1]["verdict"], "")

    def test_une_signature_donnee_pendant_l_attente_d_un_rendu_n_est_pas_perdue(self):
        """Constat V-02 : Kamil signe dans son terminal pendant que l'agent laisse tourner un « lancer »."""
        from verif import valides
        self.ecrire_ligne("EP01_001", fichier="EP01_001_v1.mp4", accord_utilisateur="Jasmine", modele="essai",
                          verdict="NON_CONFORME", cause_du_rejet="essai")
        p = self.en_fond("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai")
        self.attendre(lambda: self.envois() == 1)
        r = self.rendu("noter", "--bloc", "EP01_001", "--verdict", "CONFORME", "--par", "Kamil", clavier=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIsNone(p.poll(), "le rendu devait encore être en attente")
        self.feu_vert()
        self.assertEqual(p.communicate(timeout=60) and p.returncode, 0)
        self.assertEqual(valides(csv_(self.reg)), {"EP01_001": "EP01_001_v1.mp4"})
        self.assertEqual(self.lignes("EP01_002")[-1]["suivi"], RECU)

    def test_meme_kamil_ne_declare_pas_bon_un_rendu_qui_n_est_pas_arrive(self):
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai", STUB_MODE="echec").returncode, 1)
        r = self.rendu("noter", "--bloc", "EP01_002", "--verdict", "CONFORME", "--par", "Kamil", clavier=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reprendre", r.stderr)
        self.assertEqual(self.cadence(), 1)

    def test_kamil_signe_un_lot_par_scene(self):
        r = self.rendu("lot", "--scene", "0.", "--par", "Kamil", "--motif", "accroche", clavier=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        lots = csv_(self.copie / "production/ep01/lots.csv")
        self.assertEqual([(x["par"], x["blocs"]) for x in lots], [("Kamil", "EP01_001 EP01_002 EP01_003 EP01_004 EP01_005")])

    @unittest.skipUnless(FFMPEG, "ffmpeg et ffprobe nécessaires")
    def test_kamil_verifie_une_scene_montee_d_une_seule_signature(self):
        """Oubli 1 du vérificateur des verrous : la signature porte sur les fichiers du montage que Kamil a regardé,
        pas sur ce qui est retenu au moment où il signe."""
        from verif import valides
        scene = [b for b in lire("production/ep01/plans.json")["blocs"] if b["scene"].startswith("0.")]
        clips = self.copie / "media/ep01/clips"
        for b in scene:
            clip(clips / f"{b['id']}_v1.mp4", b["duree_s"])
            self.ecrire_ligne(b["id"], fichier=f"{b['id']}_v1.mp4", machine="ok", agent="rien à redire",
                              accord_utilisateur="Jasmine", modele="essai")
        signer = lambda: self.rendu("noter", "--scene", "0.", "--verdict", "CONFORME", "--par", "Kamil", clavier=True)
        monter = lambda: outil(self.copie, "montage.py", "--episode", "1", "--scene", "0.", "--a-verifier",
                               "--largeur", "320", "--hauteur", "180")
        self.assertNotEqual(signer().returncode, 0, "hors lot, ces plans ne sont pas retenus : rien à signer")
        self.signer_un_lot(*[b["id"] for b in scene])
        r = signer()                                        # retenus, mais aucun montage : rien n'a été regardé
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("montage.py", r.stderr)
        self.assertEqual(valides(csv_(self.reg)), {})
        self.assertEqual(monter().returncode, 0)
        liste = json.loads((self.copie / "media/ep01/sortie/EP01_A_VERIFIER_scene_0_fichiers.json").read_text(encoding="utf-8"))
        self.assertEqual([(x["bloc"], x["fichier"]) for x in liste["plans"]], [(b["id"], f"{b['id']}_v1.mp4") for b in scene])
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{10}", x["empreinte"]) for x in liste["plans"]))
        # une nouvelle prise retenue après le montage : Kamil ne l'a pas vue
        clip(clips / "EP01_002_v2.mp4", 8)
        self.ecrire_ligne("EP01_002", fichier="EP01_002_v2.mp4")
        r = signer()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_002_v2.mp4", r.stderr)
        self.ecrire_ligne("EP01_002", fichier="EP01_002_v1.mp4")
        # un fichier remplacé sous le même nom après le montage
        garde = (clips / "EP01_003_v1.mp4").read_bytes()
        clip(clips / "EP01_003_v1.mp4", 10, coupe=True)
        r = signer()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_003_v1.mp4", r.stderr)
        self.assertEqual(valides(csv_(self.reg)), {})
        (clips / "EP01_003_v1.mp4").write_bytes(garde)
        montage = self.copie / "media/ep01/sortie/EP01_A_VERIFIER_scene_0.mp4"
        garde = montage.read_bytes()
        montage.write_bytes(garde + b"autre montage")       # le fichier regardé n'est plus celui de la liste
        r = signer()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("EP01_A_VERIFIER_scene_0.mp4", r.stderr)
        self.assertEqual(valides(csv_(self.reg)), {})
        montage.write_bytes(garde)
        r = signer()                                        # ce qui est retenu est ce qui a été monté
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(sorted(valides(csv_(self.reg))), [b["id"] for b in scene])
        signees = [x for x in csv_(self.reg) if x["verdict"] == "CONFORME"]
        self.assertTrue(all("scène montée" in x["note"] and x["valide_par"] == "Kamil" for x in signees), signees)
        self.assertTrue(all("EP01_A_VERIFIER_scene_0.mp4" in x["note"] for x in signees), signees)

@unittest.skipUnless(FFMPEG, "ffmpeg et ffprobe nécessaires")
class Brut(AvecRendu):
    """La porte du brut (docs/157 de l'ancien dépôt) : juger le clip dès qu'il arrive, avec ffmpeg seul."""

    def test_un_clip_sain_est_valide_par_la_machine_et_montre_trois_instants(self):
        sain = clip(self.tmp / "sain.mp4", 8)
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai", media=sain).returncode, 0)
        self.assertEqual([x for x in csv_(self.reg) if x["bloc"] == "EP01_002"][0]["machine"], "ok")
        images = sorted(p.name for p in (self.copie / "media/ep01/controle").glob("EP01_002_v1_*.jpg"))
        self.assertEqual(images, ["EP01_002_v1_1_debut.jpg", "EP01_002_v1_2_milieu.jpg", "EP01_002_v1_3_fin.jpg"])

    def test_une_coupure_interne_est_signalee_sans_etre_jugee(self):
        coupe = clip(self.tmp / "coupe.mp4", 8, coupe=True)
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai", media=coupe).returncode, 0)
        ligne = [x for x in csv_(self.reg) if x["bloc"] == "EP01_002"][0]
        self.assertRegex(ligne["machine"], r"^à vérifier : coupure probable à 4\.\d s")
        self.assertEqual(ligne["verdict"], "")              # un seuil d'usage signale, il ne condamne pas

    def test_un_clip_trop_court_est_un_defaut(self):
        court = clip(self.tmp / "court.mp4", 6)
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai", media=court).returncode, 0)
        self.assertIn("défaut : durée 6.00 s pour 8 s", [x for x in csv_(self.reg) if x["bloc"] == "EP01_002"][0]["machine"])

    def test_l_episode_s_ouvre_et_se_ferme_sur_une_image_noire(self):
        """Un fondu qui s'achève après la dernière image la laisse grise ; un programme finit au noir."""
        import montage
        plan, fondu = clip(self.tmp / "plan.mp4", 8), self.tmp / "fondu.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(plan), "-vf",
                        "fps=24," + ",".join(montage.fondus(8)) + ",format=yuv420p", "-frames:v", "192", str(fondu)],
                       check=True)

        def clarte(image):
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(fondu), "-vf", f"select=eq(n\\,{image}),signalstats,"
                                "metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"],
                               capture_output=True, text=True)
            return float(re.search(r"YAVG=([\d.]+)", r.stdout).group(1))
        self.assertGreater(clarte(96), 40)                  # le milieu du plan est visible
        self.assertLess(clarte(0), 17)                      # 16 = noir en vidéo
        self.assertLess(clarte(191), 17)                    # la toute dernière image

    def test_un_clip_range_a_la_main_se_mesure_apres_coup(self):
        """Plan fait sur le site : on le range, on l'inscrit, puis la machine le mesure comme les autres."""
        clip(self.copie / "media/ep01/clips/EP01_002_site.mp4", 8)
        r = self.rendu("noter", "--bloc", "EP01_002", "--fichier", "EP01_002_site.mp4", "--modele", "seedance_2_6",
                       "--accord", "Jasmine, site")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rendu("controler", "--bloc", "EP01_002").returncode, 0)
        ligne = [x for x in csv_(self.reg) if x["bloc"] == "EP01_002"][0]
        self.assertEqual((ligne["machine"], ligne["modele"]), ("ok", "seedance_2_6"))

    def test_le_regard_de_l_agent_n_ouvre_la_porte_que_dans_un_lot_signe(self):
        """« Un rendu à la fois » reste la règle ; le lot est l'exception, et il se signe (décision du 22/08/2026)."""
        sain = clip(self.tmp / "sain.mp4", 8)
        self.assertEqual(self.rendu("lancer", "--bloc", "EP01_002", "--accord", "Jasmine essai", media=sain).returncode, 0)
        self.assertEqual(self.rendu("noter", "--bloc", "EP01_002", "--rien-a-redire").returncode, 0)
        self.assertEqual(self.cadence(), 1)
        self.signer_un_lot("EP01_001", "EP01_002", "EP01_003")
        self.assertEqual(self.cadence(), 0)
        self.assertIn("validé par l'agent = 1", outil(self.copie, "verif.py", "--episode", "1").stdout)

    def test_une_scene_validee_par_l_agent_se_monte_pour_etre_verifiee(self):
        """« Je ferai une vérification sur chaque scène une fois assemblée » (Kamil, 12/09/2026)."""
        scene = [b for b in lire("production/ep01/plans.json")["blocs"] if b["scene"].startswith("0.")]
        for b in scene:
            clip(self.copie / "media/ep01/clips" / f"{b['id']}_v1.mp4", b["duree_s"])
            self.ecrire_ligne(b["id"], fichier=f"{b['id']}_v1.mp4", machine="ok", agent="rien à redire",
                              accord_utilisateur="Jasmine", modele="essai", date="2027-01-10")
        a_verifier = ["--episode", "1", "--scene", "0.", "--a-verifier", "--largeur", "320", "--hauteur", "180"]
        r = outil(self.copie, "montage.py", *a_verifier)
        self.assertNotEqual(r.returncode, 0, "hors d'un lot signé, le regard de l'agent ne suffit pas")
        self.signer_un_lot(*[b["id"] for b in scene])
        r = outil(self.copie, "montage.py", *a_verifier)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sortie = self.copie / "media/ep01/sortie/EP01_A_VERIFIER_scene_0.mp4"
        duree = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                      str(sortie)], capture_output=True, text=True).stdout)
        self.assertAlmostEqual(duree, sum(b["duree_s"] for b in scene), delta=0.1)
        final = outil(self.copie, "montage.py", "--episode", "1", "--largeur", "320", "--hauteur", "180")
        self.assertNotEqual(final.returncode, 0)            # le montage publiable attend la vérification de Kamil
        self.assertIn("REFUS", final.stdout)

if __name__ == "__main__":
    unittest.main()
