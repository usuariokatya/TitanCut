"""TitanCut · by TitanKatya19 — editor de vídeo que trabaja en tu PC.

  python app.py                              abre el editor en su ventana
  python app.py --navegador                  lo abre en el navegador
  python app.py nuevo CARPETA_O_ARCHIVOS...  crea y prepara un proyecto   [--fondos ...] [--formato 9:16] [--ritmo apurado] [--nombre X]
  python app.py lista                        proyectos
  python app.py guion ID                     frases numeradas (lo que lee Claude; x = ya quitada)
  python app.py aplicar ID plan.json         aplica las decisiones
  python app.py escenas                      animaciones 3D que hay y sus textos
  python app.py animar ID SEGUNDO ESCENA "texto 1" "texto 2"...  [--color verde] [--sin-fondo]
  python app.py version ID 9:16 [--desde 12] [--largo 60]     el mismo montaje en otro formato
  python app.py exportar ID [--maxima]
"""
import argparse, hmac, json, mimetypes, os, re, secrets, socket, socketserver, subprocess, sys, threading, time, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from motor import analisis, corte, medios, proyectos as pr, rotulos

AQUI = os.path.dirname(os.path.abspath(__file__)); PUERTO = int(os.environ.get("TITANCUT_PUERTO", 8719))
LLAVE = secrets.token_urlsafe(24)      # cambia cada vez que se abre: sin ella el servidor no responde a nadie
VENTANA = None; TOPE = 30_000_000; MAC = sys.platform == "darwin"
CABECERAS = {"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer", "Cross-Origin-Resource-Policy": "same-origin", "Cross-Origin-Opener-Policy": "same-origin",
             "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; media-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"}
TIPOS = {".js": "text/javascript", ".css": "text/css", ".html": "text/html; charset=utf-8", ".webm": "video/webm", ".mp4": "video/mp4"}

DIALOGO = """import sys,json,tkinter as tk
from tkinter import filedialog as f
r=tk.Tk();r.withdraw();r.attributes('-topmost',True)
t=json.loads(sys.argv[1]);k=dict(title=t['titulo'],filetypes=[(t['nombre'],' '.join('*'+e for e in t['ext']))],parent=r)
print(json.dumps(list(f.askopenfilenames(**k))))"""


def elegir(tipo):
    t = dict(video=("Elige tus vídeos", "Vídeo", pr.VIDEO), voz=("Elige tus grabaciones de voz", "Voz", pr.SONIDO + pr.VIDEO), musica=("Elige la música", "Música", pr.SONIDO), imagen=("Elige tu marca de agua", "Imagen", pr.IMAGEN))[tipo]
    if VENTANA:
        import webview
        r = VENTANA.create_file_dialog(webview.FileDialog.OPEN, allow_multiple=tipo in ("video", "voz"), file_types=(f"{t[1]} ({';'.join('*' + e for e in t[2])})",)); return dict(rutas=list(r or []))
    r = subprocess.run([sys.executable, "-c", DIALOGO, json.dumps(dict(titulo=t[0], nombre=t[1], ext=t[2]))], capture_output=True, text=True, creationflags=medios.OCULTA)
    if r.returncode: raise RuntimeError("No he podido abrir la ventana de archivos. Pega la ruta a mano.")
    return dict(rutas=json.loads(r.stdout or "[]"))


def soltados(q):
    """Rutas de lo que se acaba de arrastrar a la ventana. Las da el sistema a la ventana, no la página."""
    from webview.dom import _dnd_state as d
    for _ in range(20):
        if d["paths"]: break
        time.sleep(.1)
    time.sleep(.1); r = [x[1] for x in d["paths"]]; d["paths"].clear()
    return dict(rutas=[x for x in dict.fromkeys(r) if x.lower().endswith(pr.VIDEO + pr.SONIDO)] if VENTANA else [])


def a_guardar(q):
    def f(p):
        if not p.get("edicion"): raise RuntimeError("Aún se está preparando.")
        e = pr.revisar(p, q["edicion"]); hay = {x["archivo"] for x in e["rotulos"]}; tenia = set(q.get("rotulos_vistos", []))
        e["rotulos"] += [r for r in p["edicion"]["rotulos"] if r["archivo"] not in hay | tenia]      # terminó mientras editabas
        p["edicion"] = e
        if q.get("palabras"): p["palabras"] = pr.revisar_palabras(p, q["palabras"])
        if q.get("nombre"): p["nombre"] = str(q["nombre"])[:80]
    pr.cambiar(q["id"], f); return dict(ok=1)


def a_recortar(q):
    if q.get("ritmo") not in corte.RITMO: raise RuntimeError("Ritmo no válido")
    p = pr.cargar(q["id"]); p["op"].update(ritmo=q["ritmo"], tomas=bool(q.get("tomas")), cortar=bool(q.get("cortar", True))); c = pr.auto(p)
    def f(z): z["op"] = p["op"]; z["edicion"]["clips"] = c
    pr.cambiar(q["id"], f); return dict(clips=c)


def a_plano(q):
    import random
    p = pr.cargar(q["id"]); P = p["edicion"]["planos"]; j = int(q["j"])
    if not 0 <= j < len(P): raise RuntimeError("Ese plano no existe.")
    s = analisis.elegir_plano(p["fondos"], P[j]["d"], [x for x in P], random.Random())
    s = pr.ligera_plano(q["id"], p, s); return dict(plano=s)


def a_exportar(q):
    if pr.vivo.get(q["id"], {}).get("fase"): raise RuntimeError("Este proyecto ya está trabajando.")
    pr.encolar("exportar", q["id"], maxima=bool(q.get("maxima"))); return dict(ok=1)


def con_blender():
    if not rotulos.blender(): raise RuntimeError("Para las animaciones 3D instala Blender (gratis, blender.org) y reinicia TitanCut.")


def a_rotulo(q):
    k = rotulos.ficha(q["escena"], q["campos"], q.get("color"), q.get("fondo", True)); con_blender()
    if pr.vivo.get(q["id"], {}).get("fase"): raise RuntimeError("Este proyecto ya está trabajando.")
    pr.cargar(q["id"]); pr.encolar("rotulo", q["id"], k=k, t=round(pr.num(q["t"], 0, 1e5, 0), 3)); return dict(ok=1)


def aplicar(i, plan):
    """Cortes y colores al momento; las animaciones 3D quedan en cola."""
    if not isinstance(plan, dict): raise RuntimeError("El plan no es válido.")
    if plan.get("animaciones"): con_blender()
    A = []
    def f(p): pr.aplicar(p, plan); A.extend(pr.animaciones(p, plan))
    p = pr.cambiar(i, f)
    for t, k in A: pr.encolar("rotulo", i, k=k, t=t)
    return p, len(A)


def a_aplicar(q): p, n = aplicar(q["id"], q["plan"]); return dict(clips=p["edicion"]["clips"], palabras=p["palabras"], animaciones=n)


def a_abrir(q):
    f = pr.cargar(q["id"]).get("exportado")
    if f and os.path.exists(f):
        if os.name == "nt": subprocess.Popen(["explorer", "/select,", os.path.normpath(f)])
        elif MAC: subprocess.Popen(["open", "-R", os.path.abspath(f)])
        else: webbrowser.open("file://" + os.path.dirname(f))
    return dict(ok=1)


def a_version(q): return dict(id=pr.version(q["id"], q["formato"], pr.num(q.get("desde"), 0, 1e5, 0), pr.num(q.get("largo"), 0, 1e5, 0))["id"])


def a_reintentar(q): pr.cambiar(q["id"], lambda p: p.update(estado="cola", error=None)); pr.encolar("preparar", q["id"]); return dict(ok=1)
def a_olvidar(q):
    if pr.vivo.get(q["id"], {}).get("error"): pr.vivo.pop(q["id"])
    return dict(ok=1)


POST = dict(elegir=lambda q: elegir(q["tipo"]), soltados=soltados, nuevo=lambda q: dict(id=pr.nuevo(q.get("nombre"), q["archivos"], q.get("fondos") or (), q["formato"], q.get("op"))["id"]), guardar=a_guardar, recortar=a_recortar, plano=a_plano,
            exportar=a_exportar, rotulo=a_rotulo, aplicar=a_aplicar, version=a_version, abrir=a_abrir, reintentar=a_reintentar, olvidar=a_olvidar, borrar=lambda q: pr.papelera(q["id"]) or dict(ok=1))


class Web(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(s, *a): pass

    def end_headers(s):
        for k, v in CABECERAS.items(): s.send_header(k, v)
        super().end_headers()

    def local(s):
        """Tres cerrojos: solo este PC, solo nuestra propia página y solo quien tenga la llave de esta sesión."""
        if s.headers.get("Host") not in (f"127.0.0.1:{PUERTO}", f"localhost:{PUERTO}"): return False
        if s.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"): return False
        m = re.search(r"(?:^|;\s*)tc=([\w-]+)", s.headers.get("Cookie", "")); return bool(m) and hmac.compare_digest(m[1], LLAVE)

    def datos(s, o, cod=200):
        b = json.dumps(o, ensure_ascii=False).encode(); s.send_response(cod); s.send_header("Content-Type", "application/json; charset=utf-8"); s.send_header("Content-Length", str(len(b))); s.send_header("Cache-Control", "no-store"); s.end_headers(); s.wfile.write(b)

    def archivo(s, f, base):
        f, base = os.path.realpath(f), os.path.realpath(base)
        if not f.startswith(base + os.sep) or not os.path.isfile(f): return s.datos(dict(error="No existe"), 404)
        n = os.path.getsize(f); a, b = 0, n - 1; r = re.fullmatch(r"bytes=(\d*)-(\d*)", s.headers.get("Range", ""))
        if r and (r[1] or r[2]):
            if r[1]: a = int(r[1]); b = min(b, int(r[2])) if r[2] else b
            else: a = max(0, n - int(r[2]))
            if a >= n or a > b: s.send_response(416); s.send_header("Content-Range", f"bytes */{n}"); s.send_header("Content-Length", "0"); return s.end_headers()
        s.send_response(206 if r else 200); s.send_header("Content-Type", TIPOS.get(os.path.splitext(f)[1], mimetypes.guess_type(f)[0] or "application/octet-stream")); s.send_header("Accept-Ranges", "bytes"); s.send_header("Content-Length", str(b - a + 1))
        if r: s.send_header("Content-Range", f"bytes {a}-{b}/{n}")
        s.send_header("Cache-Control", "no-cache"); s.end_headers()
        with open(f, "rb") as h:
            h.seek(a); q = b - a + 1
            while q > 0:
                x = h.read(min(q, 1 << 18))
                if not x: break
                s.wfile.write(x); q -= len(x)

    def do_GET(s):
        try:
            u = urlparse(s.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}; r = u.path
            if r == "/entrar" and s.headers.get("Host") in (f"127.0.0.1:{PUERTO}", f"localhost:{PUERTO}") and hmac.compare_digest(q.get("k", "").encode(), LLAVE.encode()):
                s.send_response(303); s.send_header("Set-Cookie", f"tc={LLAVE}; HttpOnly; SameSite=Strict; Path=/"); s.send_header("Location", "/"); s.send_header("Content-Length", "0"); return s.end_headers()
            if not s.local(): return s.datos(dict(error="Abre TitanCut desde su icono."), 403)
            if r == "/": return s.archivo(AQUI + "/web/index.html", AQUI + "/web")
            if r.startswith(("/web/", "/marca/")): return s.archivo(AQUI + r, os.path.join(AQUI, r.split("/")[1]))
            if r == "/api/proyectos": return s.datos(dict(proyectos=pr.lista(), blender=bool(rotulos.blender()), escenas=[dict(id=k, nombre=v[0], campos=v[1], color=v[2]) for k, v in rotulos.ESCENAS.items()]))
            if r == "/api/proyecto":
                p = pr.cargar(q["id"])
                for x in (p.get("edicion") or {}).get("planos") or []: x["archivo"] = pr.archivo_plano(p["id"], x["f"], x["s"], x["d"], x.get("archivo"))
                return s.datos(p | dict(vivo=pr.vivo.get(q["id"])))
            if r == "/api/vivo": return s.datos(pr.vivo.get(q["id"]) or {})
            if r == "/api/guion": return s.datos(dict(texto=pr.guion(pr.cargar(q["id"]))))
            if r == "/media": return s.archivo(os.path.join(pr.carpeta(q["id"]), q["f"]), pr.carpeta(q["id"]))
            if r == "/tira": return s.archivo(pr.tira(q["id"], q["f"]), pr.carpeta(q["id"]))
            if r == "/musica":
                f = pr.cargar(q["id"])["edicion"]["musica"]["ruta"]; return s.archivo(f, os.path.dirname(f)) if f.lower().endswith(pr.SONIDO) else s.datos({}, 404)
            if r == "/marca-propia":
                f = pr.cargar(q["id"])["edicion"]["marca"].get("ruta") or AQUI + "/marca/marca_agua.png"; return s.archivo(f, os.path.dirname(f)) if f.lower().endswith(pr.IMAGEN) else s.datos({}, 404)
            s.datos(dict(error="No existe"), 404)
        except (ConnectionError, BrokenPipeError): pass
        except Exception as e: s.datos(dict(error=str(e)), 400)

    def do_POST(s):
        try:
            n = s.headers.get("Content-Length", "0"); s.close_connection = True
            if not n.isdigit() or int(n) > TOPE: return s.datos(dict(error="Demasiado grande"), 413)
            x = s.rfile.read(int(n)); s.close_connection = False
            if not s.local() or s.headers.get("X-TitanCut") != "1": return s.datos(dict(error="Solo local"), 403)
            f = POST.get(urlparse(s.path).path[5:])
            if not f: return s.datos(dict(error="No existe"), 404)
            q = json.loads(x or "{}")
            if not isinstance(q, dict): raise RuntimeError("Petición no válida")
            s.datos(f(q))
        except ConnectionError: pass
        except Exception as e:
            if isinstance(e, (KeyError, TypeError, IndexError, ValueError, AttributeError)): return s.datos(dict(error="Falta algún dato o no es válido."), 400)
            if not isinstance(e, RuntimeError): traceback.print_exc()
            s.datos(dict(error=str(e) if isinstance(e, RuntimeError) else f"Algo ha fallado: {e}"), 400)


class Servidor(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"; daemon_threads = True      # en Mac, sin esto no deja reabrir hasta pasados un par de minutos
    def handle_error(s, *a): pass
    def server_bind(s):      # el de Python busca el nombre del equipo en la red: en Mac eso pide un permiso que no hace falta
        socketserver.TCPServer.server_bind(s); s.server_name, s.server_port = s.server_address[:2]


def abierto():
    try: socket.create_connection(("127.0.0.1", PUERTO), .4).close(); return True
    except OSError: return False


def mensaje(t):
    print(t)
    if os.name == "nt" and getattr(sys, "frozen", False):
        import ctypes; ctypes.windll.user32.MessageBoxW(0, t, "TitanCut", 0x40)
    elif MAC and getattr(sys, "frozen", False): subprocess.run(["osascript", "-e", "on run a", "-e", 'display dialog (item 1 of a) with title "TitanCut" buttons {"Vale"} default button 1', "-e", "end run", t], capture_output=True)


def escritorio(url):
    """La ventana del programa (WebView2 en Windows, WebKit en Mac: los dos vienen con el sistema)."""
    global VENTANA
    import webview
    webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True
    VENTANA = webview.create_window("TitanCut", url, width=1440, height=900, min_size=(1000, 640), background_color="#0c0c0d", text_select=True)
    def cerrar():
        if any(v.get("fase") for v in list(pr.vivo.values())):
            t = "Hay un vídeo a medias. Si cierras ahora, la exportación se pierde. ¿Cerrar?"
            if MAC:      # aquí ya estamos en el hilo de la ventana: el diálogo normal se quedaría esperándose a sí mismo
                from webview.platforms.cocoa import BrowserView; return bool(BrowserView.display_confirmation_dialog("Cerrar", "Cancelar", t))
            return VENTANA.create_confirmation_dialog("TitanCut", t)
        time.sleep(.1); return True
    try: from webview.dom import _dnd_state; _dnd_state["num_listeners"] = 1      # que la ventana apunte las rutas de lo que se arrastra
    except ImportError: pass
    VENTANA.events.closing += cerrar; webview.start(private_mode=True, **({} if MAC else dict(icon=AQUI + "/marca/icono.ico")))


def expandir(L, ext):
    r = []
    for f in L: r += sorted(os.path.join(f, x) for x in os.listdir(f) if x.lower().endswith(ext)) if os.path.isdir(f) else [f]
    return [os.path.abspath(x) for x in r]


def esperar():
    ult = None
    def mira():
        nonlocal ult
        for v in list(pr.vivo.values()):
            if v.get("fase") and v["fase"] != ult: ult = v["fase"]; print("·", ult, flush=True)
    while not pr.cola.empty():
        h = threading.Thread(target=pr.uno); h.start()
        while h.is_alive(): h.join(.4); mira()
    e = [v["error"] for v in pr.vivo.values() if v.get("error")]
    if e: sys.exit("ERROR: " + e[0])


def main():
    if sys.stdout is None or MAC and getattr(sys, "frozen", False) and len(sys.argv) == 1:      # programa instalado: no hay consola, se apunta en un registro
        os.makedirs(pr.DATOS, exist_ok=True); sys.stdout = sys.stderr = open(os.path.join(pr.DATOS, "registro.txt"), "w", encoding="utf-8", buffering=1)
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) == 1 or sys.argv[1] in ("--sin-ventana", "--navegador"):
        try:
            if abierto(): raise OSError
            s = Servidor(("127.0.0.1", PUERTO), Web)
        except OSError: return mensaje("TitanCut ya está abierto. Busca su ventana.")
        pr.arrancar(); url = f"http://127.0.0.1:{PUERTO}/entrar?k={LLAVE}"
        if len(sys.argv) == 1:
            threading.Thread(target=s.serve_forever, daemon=True).start()
            try: return escritorio(url)
            except ImportError: threading.Thread(target=s.shutdown).start(); print("Falta la ventana: abre TitanCut.bat (o TitanCut.command en Mac) otra vez para instalarla."); return
        print("TitanCut · by TitanKatya19\nNo cierres esta ventana mientras editas o exportas.", flush=True)
        if sys.argv[1] == "--navegador": webbrowser.open(url)
        else: print(url, flush=True)
        try: s.serve_forever()
        except KeyboardInterrupt: pass
        return
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); z = a.add_subparsers(dest="que", required=True)
    n = z.add_parser("nuevo"); n.add_argument("archivos", nargs="+"); n.add_argument("--fondos", nargs="+", default=[]); n.add_argument("--formato", default="16:9"); n.add_argument("--ritmo", default="normal", choices=list(corte.RITMO)); n.add_argument("--nombre"); n.add_argument("--musica", action="store_true")
    z.add_parser("lista")
    z.add_parser("escenas")
    for c in ("guion", "aplicar", "animar", "exportar"): z.add_parser(c).add_argument("id")
    z.choices["aplicar"].add_argument("plan"); z.choices["exportar"].add_argument("--maxima", action="store_true")
    r = z.choices["animar"]; r.add_argument("t", type=float); r.add_argument("escena"); r.add_argument("textos", nargs="+"); r.add_argument("--color"); r.add_argument("--sin-fondo", action="store_true")
    v = z.add_parser("version"); v.add_argument("id"); v.add_argument("formato"); v.add_argument("--desde", type=float, default=0); v.add_argument("--largo", type=float, default=0)
    a = a.parse_args(); os.makedirs(pr.DIR, exist_ok=True)
    if a.que not in ("lista", "guion", "escenas") and abierto(): sys.exit("ERROR: cierra la ventana de TitanCut antes de usar este comando.")
    try:
        if a.que == "nuevo": p = pr.nuevo(a.nombre, expandir(a.archivos, pr.SONIDO if a.fondos else pr.VIDEO), expandir(a.fondos, pr.VIDEO), a.formato, dict(ritmo=a.ritmo, musica=a.musica)); esperar(); print("ID", p["id"]); print(pr.guion(pr.cargar(p["id"])))
        elif a.que == "lista": [print(p["id"], p["estado"], f"{p['dur']:.0f}s", p["nombre"]) for p in pr.lista()]
        elif a.que == "guion": print(pr.guion(pr.cargar(a.id)))
        elif a.que == "aplicar":
            plan = json.load(open(a.plan, encoding="utf-8")); p, n = aplicar(a.id, plan); esperar(); print(f"Listo: {corte.duracion(p['edicion']['clips']):.1f} s" + (f" y {n} animaciones" if n else ""))
        elif a.que == "version": p = pr.version(a.id, a.formato, a.desde, a.largo); esperar(); print("ID", p["id"])
        elif a.que == "escenas": [print(f"{k}: {' | '.join(c for c, _ in v[1])}   ({v[2]})") for k, v in rotulos.ESCENAS.items()]
        elif a.que == "animar": k = rotulos.ficha(a.escena, a.textos, a.color, not a.sin_fondo); con_blender(); pr.cargar(a.id); pr.encolar("rotulo", a.id, k=k, t=a.t); esperar(); print(f"Animación lista ({k['d']} s)")
        else: pr.encolar("exportar", a.id, maxima=a.maxima); esperar(); print(pr.cargar(a.id)["exportado"])
    except (RuntimeError, OSError, ValueError) as e: sys.exit(f"ERROR: {e}")


if __name__ == "__main__":
    import multiprocessing; multiprocessing.freeze_support(); main()
