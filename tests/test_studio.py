"""Studio local, sans ComfyUI : un faux serveur répond à sa place (tests seulement)."""
import json, shutil, subprocess, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "outils"))
sys.dont_write_bytecode = True
import studio                                                                # noqa: E402

FFMPEG = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


class Faux(BaseHTTPRequestHandler):
    envois, clip = [], b""

    def log_message(self, *a):
        pass

    def repondre(self, corps):
        corps = corps if isinstance(corps, bytes) else json.dumps(corps).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def do_POST(self):
        corps = self.rfile.read(int(self.headers["Content-Length"]))
        if self.path == "/upload/image":
            return self.repondre({"name": "depart.png"})
        Faux.envois.append(json.loads(corps)["prompt"])
        self.repondre({"prompt_id": str(len(Faux.envois))})

    def do_GET(self):
        if self.path.startswith("/view"):
            return self.repondre(Faux.clip)
        if self.path == "/queue":
            return self.repondre({"queue_running": [], "queue_pending": []})
        if self.path == "/history":
            return self.repondre({str(i + 1): {"prompt": [i, str(i + 1), w], "status": {"status_str": "success"}}
                                  for i, w in enumerate(Faux.envois)})
        n = self.path.rsplit("/", 1)[1]
        self.repondre({n: {"status": {"status_str": "success"},
                           "outputs": {"15": {"images": [{"filename": "a.mp4", "subfolder": "", "type": "output"}]}}}})


class Studio(unittest.TestCase):
    def test_segments_bornes_et_longueurs_admises(self):
        for duree in (8, 10, 12, 13, 14, 15):
            s = studio.segments(duree)
            self.assertTrue(all((n - 1) % 4 == 0 and n <= studio.MAX_IMAGES for n in s), s)
            self.assertGreaterEqual(s[0] + sum(n - 1 for n in s[1:]), duree * 16)

    def test_une_adresse_distante_est_refusee(self):
        for adresse in ("https://api.exemple.com", "http://192.168.1.4:8188"):
            with self.assertRaises(SystemExit):
                studio.Comfy(adresse)

    def test_la_scene_d_une_minute_part_des_images_de_reference(self):
        liste = list(studio.plans(1, 60))
        self.assertGreaterEqual(sum(b["duree_s"] for b, *_ in liste), 60)
        for b, image, presents, _ in liste:
            self.assertEqual(bool(image), bool(presents), b["id"])
            texte = studio.composer_local(b["composition"])
            self.assertNotIn("@", texte)
            self.assertNotIn("says in", texte)

    @unittest.skipUnless(FFMPEG, "ffmpeg absent")
    def test_une_scene_complete_puis_reprise_sans_recalcul(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d)
        for dossier in ("outils", "canon", "production"):
            shutil.copytree(RACINE / dossier, d / dossier)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=64x32:r=16:d=5.1",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", str(d / "faux.mp4")], check=True)
        Faux.clip, Faux.envois = (d / "faux.mp4").read_bytes(), []
        serveur = ThreadingHTTPServer(("127.0.0.1", 0), Faux)
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        self.addCleanup(serveur.server_close)
        self.addCleanup(serveur.shutdown)
        cmd = [sys.executable, "-B", str(d / "outils/studio.py"), "scene", "--secondes", "16",
               "--adresse", f"http://127.0.0.1:{serveur.server_port}"]
        avant = (d / "production/ep01/registre.csv").read_bytes()
        r = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(Faux.envois), 6)                       # deux plans de 8 s, trois segments chacun
        sortie = d / "travail/studio/essai"
        self.assertAlmostEqual(studio.mesurer(sortie / "scene.mp4")["duree_s"], 16, delta=0.2)
        self.assertEqual((d / "production/ep01/registre.csv").read_bytes(), avant)
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        self.assertEqual(len(Faux.envois), 6)
        for segment in sortie.glob("EP01_002_s2_*.mp4"):            # coupure après le calcul, avant le fichier
            segment.unlink()
        self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        self.assertEqual(len(Faux.envois), 6)                       # repris dans l'historique, pas renvoyé


if __name__ == "__main__":
    unittest.main()
