"""Ataques contra la propia app. python -m unittest discover pruebas"""
import http.client, json, os, shutil, subprocess, sys, tempfile, threading, unittest
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RAIZ)
TMP = tempfile.mkdtemp(prefix="titancut_"); os.environ["TITANCUT_DATOS"] = os.path.join(TMP, "datos"); os.environ["TITANCUT_PUERTO"] = "8747"
import app
from motor import exportar, medios, proyectos as pr

pr.DATOS = os.path.join(TMP, "datos"); pr.DIR, pr.SALIDA = pr.DATOS + "/proyectos", pr.DATOS + "/exportados"      # nunca los datos reales

SECRETO = "ESTO-ES-PRIVADO-1234"


def pide(ruta, cuerpo=None, llave=True, **cab):
    c = http.client.HTTPConnection("127.0.0.1", app.PUERTO, timeout=20); h = {"Host": f"127.0.0.1:{app.PUERTO}", "X-TitanCut": "1"}
    if llave: h["Cookie"] = "tc=" + (app.LLAVE if llave is True else llave)
    h.update({k.replace("_", "-"): v for k, v in cab.items()}); h = {k: v for k, v in h.items() if v is not None}
    c.request("GET" if cuerpo is None else "POST", ruta, cuerpo if cuerpo is None or isinstance(cuerpo, (str, bytes)) else json.dumps(cuerpo), h); r = c.getresponse(); b = r.read(); c.close(); return r.status, b, r


class Ataques(unittest.TestCase):
    @classmethod
    def setUpClass(k):
        os.makedirs(pr.DIR); k.s = app.Servidor(("127.0.0.1", app.PUERTO), app.Web); threading.Thread(target=k.s.serve_forever, daemon=True).start()
        k.v = TMP + "/v.mp4"; medios.correr(["-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=3", "-f", "lavfi", "-i", "anullsrc=r=48000:d=3", "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                                             "-metadata", "location=+40.4168-003.7038/", "-metadata", "title=" + SECRETO, "-metadata", "comment=" + SECRETO, k.v])
        with open(TMP + "/secreto.txt", "w") as f: f.write(SECRETO)
        with open(os.path.join(pr.DATOS, "config.json"), "w") as f: f.write("{}")
        k.id = pr.nuevo("<img src=x onerror=alert(1)>", [k.v])["id"]; pr.uno(); assert pr.cargar(k.id)["estado"] == "listo", pr.cargar(k.id)

    @classmethod
    def tearDownClass(k): k.s.shutdown(); k.s.server_close(); shutil.rmtree(TMP, ignore_errors=True)

    def test_sin_llave_no_hay_nada(self):
        for r in ("/", "/api/proyectos", "/web/app.js", f"/media?id={self.id}&f=proyecto.json"):
            for ll in (False, "mala", ""): self.assertEqual(pide(r, llave=ll)[0], 403, r)
        self.assertEqual(pide("/entrar?k=mala", llave=False)[0], 403); self.assertEqual(pide("/api/nuevo", {}, llave=False)[0], 403)
        e, _, r = pide("/entrar?k=" + app.LLAVE, llave=False); self.assertEqual(e, 303); self.assertIn("HttpOnly; SameSite=Strict", r.getheader("Set-Cookie"))

    def test_otra_web_no_puede_entrar(self):
        self.assertEqual(pide("/api/proyectos", Host="malo.com")[0], 403)      # DNS rebinding
        self.assertEqual(pide("/entrar?k=" + app.LLAVE, llave=False, Host="malo.com")[0], 403)
        for s in ("cross-site", "same-site"): self.assertEqual(pide("/api/proyectos", Sec_Fetch_Site=s)[0], 403)
        self.assertEqual(pide("/api/borrar", {"id": self.id}, X_TitanCut=None)[0], 403)      # CSRF
        r = pide("/")[2]; self.assertEqual(r.getheader("X-Frame-Options"), "DENY"); self.assertIn("default-src 'none'", r.getheader("Content-Security-Policy")); self.assertIsNone(r.getheader("Access-Control-Allow-Origin"))

    def test_no_se_sale_de_su_carpeta(self):
        for f in ("../../config.json", "..%5C..%5Cconfig.json", "C:/Windows/win.ini", "%2e%2e/%2e%2e/config.json", "//localhost/c$/Windows/win.ini", "", "."): self.assertIn(pide(f"/media?id={self.id}&f={f}")[0], (400, 404), f)
        for i in ("..", "../..", "a" * 10 + "%2f..", "", "CON"): self.assertEqual(pide(f"/media?id={i}&f=config.json")[0], 400, i)
        for r in ("/web/../app.py", "/web/%2e%2e/app.py", "/marca/..%5capp.py", "/web//windows/win.ini", "/datos/config.json", "/app.py"): self.assertEqual(pide(r)[0], 404, r)
        self.assertEqual(pide("/web/app.js")[0], 200)

    def test_peticiones_rotas(self):
        for c in ("{", "[]", "null", "5", '"x"', b"\xff\xfe"): self.assertEqual(pide("/api/guardar", c)[0], 400, c)
        self.assertEqual(pide("/api/guardar", "{}", Content_Length="99999999999")[0], 413); self.assertEqual(pide("/api/guardar", "{}", Content_Length="-1")[0], 413)
        for a in ("nuevo", "exportar", "plano", "rotulo", "version", "aplicar", "recortar", "abrir", "borrar", "elegir"): self.assertEqual(pide("/api/" + a, {})[0], 400, a)
        self.assertEqual(pide("/api/__class__", {})[0], 404)
        e, b, r = pide(f"/media?id={self.id}&f=ligera_0.mp4", Range="bytes=9999999999-"); self.assertEqual(e, 416)
        self.assertEqual(len(pide(f"/media?id={self.id}&f=ligera_0.mp4", Range="bytes=0-9")[1]), 10)

    def test_ordenes_escondidas_en_los_ajustes(self):
        mal = "1,movie=C\\:/Windows/win.ini"; p = pr.cargar(self.id); e = p["edicion"]
        e.update(fps=mal, relleno=mal, clips=[dict(m=99, s=-5, e="nan", z=mal), dict(m=0, s=0, e=2, z=mal), dict(m=0, s="inf", e=1e99)], rotulos=[dict(archivo="../../../x.mov", t=mal, d=1)])
        e["marca"].update(tam=mal, op=mal, pos=mal); e["musica"].update(vol=mal); e["subs"].update(tam=mal, y=mal, fuente="../x", estilo=mal, color=mal)
        self.assertEqual(pide("/api/guardar", dict(id=self.id, edicion=e))[0], 200); g = pr.cargar(self.id); self.assertNotIn("movie", json.dumps(g["edicion"])); self.assertEqual(g["edicion"]["rotulos"], []); self.assertEqual(len(g["edicion"]["clips"]), 1)
        e["musica"]["ruta"] = TMP + "/secreto.txt"; self.assertEqual(pide("/api/guardar", dict(id=self.id, edicion=e))[0], 400)

    def test_video_trampa(self):
        sec = TMP.replace("\\", "/") + "/secreto.txt"; web = []
        import http.server
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(s): web.append(s.path); s.send_response(404); s.end_headers()
            def log_message(s, *a): pass
        h = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=h.serve_forever, daemon=True).start(); u = f"http://127.0.0.1:{h.server_port}/robo"
        for n, t in dict(hls=f"#EXTM3U\n#EXT-X-TARGETDURATION:9\n#EXTINF:9,\n{u}\n#EXTINF:9,\nfile:///{sec}\n#EXT-X-ENDLIST\n", concat=f"ffconcat version 1.0\nfile '{self.v}'\nfile '{sec}'\n", sdp=f"v=0\no=- 0 0 IN IP4 127.0.0.1\ns=x\nc=IN IP4 127.0.0.1\nt=0 0\nm=video 5004 RTP/AVP 96\n", dash=f'<?xml version="1.0"?><MPD xmlns="urn:mpeg:dash:schema:mpd:2011" mediaPresentationDuration="PT9S"><Period><AdaptationSet><Representation id="1" bandwidth="1"><BaseURL>{u}</BaseURL></Representation></AdaptationSet></Period></MPD>').items():
            for ext in (".mp4", ".mkv"):
                with open(f"{TMP}/{n}{ext}", "w") as f: f.write(t)
                self.assertRaises(RuntimeError, medios.datos, f"{TMP}/{n}{ext}"); self.assertEqual(pide("/api/nuevo", dict(archivos=[f"{TMP}/{n}{ext}"], formato="16:9"))[0], 400)
        for x in (u, "concat:" + sec, "-version", "subfile,,start,0,end,9,,:" + sec): self.assertRaises(RuntimeError, medios.datos, x)
        h.shutdown(); h.server_close(); self.assertEqual(web, [], "ffmpeg ha salido a internet")

    def test_lo_exportado_no_lleva_datos_tuyos(self):
        self.assertIn(SECRETO.encode(), open(self.v, "rb").read())      # el original sí los lleva
        p = pr.cargar(self.id); p["edicion"]["clips"] = [dict(m=0, s=0, e=1, z="lento")]; f = TMP + "/x.mp4"; exportar.exportar(p, pr.carpeta(self.id), f); b = open(f, "rb").read()
        for x in (SECRETO, "+40.4168", "\\Users\\" + os.environ.get("USERNAME", "@@"), TMP): self.assertNotIn(x.encode(), b)

    def test_nombres_peligrosos(self):
        for n in ("../../fuera", "CON", "a:b|c?", "...", 'x" & calc & "'):
            f = pr.salida(dict(nombre=n)); self.assertEqual(os.path.dirname(os.path.abspath(f)), os.path.abspath(pr.SALIDA), n); open(f, "wb").close(); self.assertTrue(os.path.isfile(f), n); os.remove(f)

    def test_animaciones(self):
        from motor import rotulos
        for k, (n, F, c, d) in rotulos.ESCENAS.items():
            q = rotulos.ficha(k, [x[1] for x in F]); self.assertTrue(1 < q["d"] < 12, k); self.assertEqual(q["color"], c); self.assertTrue(os.path.isfile(app.AQUI + f"/web/escenas/{k}.jpg"), k); self.assertGreater(rotulos.ficha(k, ["x"])["d"], 1)
        q = rotulos.ficha("chat", ["a" * 999, "\n\x00 b", "sobra"], "../rojo"); self.assertEqual((len(q["campos"]), len(q["campos"][0]), q["color"]), (2, 60, "amarillo"))
        for m in (("../x", ["a"]), ("chat", []), ("chat", "texto"), ("chat", ["", " "])): self.assertRaises(RuntimeError, rotulos.ficha, *m)
        W = [dict(m=0, s=x, e=x + .3, w=t) for x, t in ((.1, "uno."), (1, "dos."), (2, "tres."))]; p = dict(palabras=W, edicion=dict(clips=[dict(m=0, s=0, e=.5), dict(m=0, s=1.9, e=2.9)]))
        a = lambda f: dict(frase=f, escena="titular", campos=["x"]); self.assertEqual([t for t, _ in pr.animaciones(p, dict(animaciones=[a(2), a(1)]))], [.5]); self.assertEqual(len(pr.animaciones(p, dict(animaciones=[a(0), a(2)]))), 1); self.assertRaises(RuntimeError, pr.animaciones, p, dict(animaciones=[a(9)]))

    def test_cerrar_y_reabrir(self):
        for _ in range(3):
            s = app.Servidor(("127.0.0.1", app.PUERTO + 1), app.Web); threading.Thread(target=s.serve_forever, daemon=True).start()
            c = http.client.HTTPConnection("127.0.0.1", app.PUERTO + 1, timeout=5); c.request("GET", "/"); c.getresponse().read(); self.assertRaises(OSError, app.Servidor, ("127.0.0.1", app.PUERTO + 1), app.Web); s.shutdown(); s.server_close(); c.close()

    def test_miniaturas_y_arrastrar(self):
        e, b, r = pide(f"/tira?id={self.id}&f=ligera_0.mp4"); self.assertEqual((e, b[:2]), (200, b"\xff\xd8")); self.assertEqual(pide(f"/tira?id={self.id}&f=ligera_0.mp4", llave=False)[0], 403)
        for f in ("../../config.json", "proyecto.json", "audio_0.wav", "ligera_9.mp4", "ligera_0.mp4%00", "..%5cligera_0.mp4", ""): self.assertEqual(pide(f"/tira?id={self.id}&f={f}")[0], 400, f)
        from webview.dom import _dnd_state as d; d["paths"][:] = [("a.mp4", "C:/a.mp4"), ("b.exe", "C:/b.exe")]; v = app.VENTANA
        try:
            app.VENTANA = object(); self.assertEqual(json.loads(pide("/api/soltados", {})[1])["rutas"], ["C:/a.mp4"]); self.assertEqual(d["paths"], [])
        finally: app.VENTANA = v

    def test_planos_no_se_pierden(self):
        f = os.path.join(pr.carpeta(self.id), "plano_2_613331_285.mp4"); open(f, "w").close(); g = lambda a=None: pr.archivo_plano(self.id, 2, 6133.31, 2.855, a)
        for a in ("plano_2_613331_285.mp4", "plano_2_613331_286.mp4", None, "../../config.json", "plano_2_613331_285.mp4/../x", 7): self.assertEqual(g(a), "plano_2_613331_285.mp4", a)
        os.remove(f); self.assertRegex(g("../../config.json"), r"^plano_2_613331_28[56]\.mp4$")

    def test_version_corta(self):
        n = pr.version(self.id, "9:16", .5, 1); self.assertEqual(n["formato"], "9:16"); self.assertAlmostEqual(sum(c["e"] - c["s"] for c in n["edicion"]["clips"]), 1, places=2)
        self.assertEqual(pr.cargar(self.id)["formato"], "16:9"); self.assertRaises(RuntimeError, pr.version, self.id, "9:16", 500)


if __name__ == "__main__": unittest.main()
