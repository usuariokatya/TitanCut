"""TitanCut · by TitanKatya19 — editor de vídeo que trabaja en tu PC.

  python app.py                              abre el editor
  python app.py nuevo CARPETA_O_ARCHIVOS...  crea y prepara un proyecto   [--fondos ...] [--formato 9:16] [--ritmo apurado] [--nombre X]
  python app.py lista                        proyectos
  python app.py guion ID                     frases numeradas (lo que lee Claude; x = ya quitada)
  python app.py aplicar ID plan.json         aplica las decisiones
  python app.py rotulo ID SEGUNDO "TEXTO" COLOR
  python app.py exportar ID [--maxima]
"""
import argparse, json, mimetypes, os, re, shutil, subprocess, sys, threading, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from motor import analisis, corte, medios, proyectos as pr, rotulos

AQUI = os.path.dirname(os.path.abspath(__file__)); PUERTO = int(os.environ.get("TITANCUT_PUERTO", 8719))
TIPOS = {".js": "text/javascript", ".css": "text/css", ".html": "text/html; charset=utf-8", ".webm": "video/webm", ".mp4": "video/mp4"}

DIALOGO = """import sys,json,tkinter as tk
from tkinter import filedialog as f
r=tk.Tk();r.withdraw();r.attributes('-topmost',True)
t=json.loads(sys.argv[1]);k=dict(title=t['titulo'],filetypes=[(t['nombre'],' '.join('*'+e for e in t['ext']))],parent=r)
print(json.dumps(list(f.askopenfilenames(**k))))"""


def elegir(tipo):
    t = dict(video=("Elige tus vídeos", "Vídeo", pr.VIDEO), voz=("Elige tus grabaciones de voz", "Voz", pr.SONIDO + pr.VIDEO), musica=("Elige la música", "Música", pr.SONIDO), imagen=("Elige tu marca de agua", "Imagen", (".png", ".webp", ".jpg")))[tipo]
    r = subprocess.run([sys.executable, "-c", DIALOGO, json.dumps(dict(titulo=t[0], nombre=t[1], ext=t[2]))], capture_output=True, text=True, creationflags=medios.OCULTA)
    if r.returncode: raise RuntimeError("No he podido abrir la ventana de archivos. Pega la ruta a mano.")
    return dict(rutas=json.loads(r.stdout or "[]"))


def a_guardar(q):
    def f(p):
        if not p.get("edicion"): raise RuntimeError("Aún se está preparando.")
        e = q["edicion"]; D = [m["dur"] for m in p["medios"]]
        e["clips"] = [dict(m=int(c["m"]), s=round(max(0, float(c["s"])), 3), e=round(min(D[int(c["m"])], float(c["e"])), 3), z=c.get("z", "no")) for c in e["clips"] if float(c["e"]) - float(c["s"]) > .03]
        if any(r["archivo"] not in {x["archivo"] for x in p["edicion"]["rotulos"]} for r in e.get("rotulos", [])): raise RuntimeError("Rótulo desconocido")
        hay = {x["archivo"] for x in e["rotulos"]}; tenia = set(q.get("rotulos_vistos", []))
        e["rotulos"] += [r for r in p["edicion"]["rotulos"] if r["archivo"] not in hay | tenia]      # terminó mientras editabas
        p["edicion"] = p["edicion"] | e
        if q.get("palabras"): p["palabras"] = q["palabras"]
        if q.get("nombre"): p["nombre"] = str(q["nombre"])[:80]
    pr.cambiar(q["id"], f); return dict(ok=1)


def a_recortar(q):
    p = pr.cargar(q["id"]); p["op"].update({k: q[k] for k in ("ritmo", "tomas", "cortar") if k in q}); c = pr.auto(p)
    def f(z): z["op"] = p["op"]; z["edicion"]["clips"] = c
    pr.cambiar(q["id"], f); return dict(clips=c)


def a_plano(q):
    import random
    p = pr.cargar(q["id"]); P = p["edicion"]["planos"]; j = int(q["j"]); s = analisis.elegir_plano(p["fondos"], P[j]["d"], [x for x in P], random.Random())
    s = pr.ligera_plano(q["id"], p, s); return dict(plano=s)


def a_exportar(q):
    if pr.vivo.get(q["id"], {}).get("fase"): raise RuntimeError("Este proyecto ya está trabajando.")
    pr.encolar("exportar", q["id"], maxima=bool(q.get("maxima"))); return dict(ok=1)


def a_rotulo(q):
    if not str(q["texto"]).strip(): raise RuntimeError("Escribe el texto del rótulo.")
    if not rotulos.blender(): raise RuntimeError("Para los rótulos 3D instala Blender (gratis, blender.org) y reinicia TitanCut.")
    if pr.vivo.get(q["id"], {}).get("fase"): raise RuntimeError("Este proyecto ya está trabajando.")
    pr.encolar("rotulo", q["id"], texto=str(q["texto"])[:60], color=q["color"], t=round(float(q["t"]), 3)); return dict(ok=1)


def a_aplicar(q): p = pr.cambiar(q["id"], lambda p: pr.aplicar(p, q["plan"])); return dict(clips=p["edicion"]["clips"], palabras=p["palabras"])


def a_abrir(q):
    f = pr.cargar(q["id"]).get("exportado")
    if f and os.path.exists(f): subprocess.Popen(["explorer", "/select,", os.path.normpath(f)]) if os.name == "nt" else webbrowser.open("file://" + os.path.dirname(f))
    return dict(ok=1)


def a_reintentar(q): pr.cambiar(q["id"], lambda p: p.update(estado="cola", error=None)); pr.encolar("preparar", q["id"]); return dict(ok=1)
def a_olvidar(q):
    if pr.vivo.get(q["id"], {}).get("error"): pr.vivo.pop(q["id"])
    return dict(ok=1)


POST = dict(elegir=lambda q: elegir(q["tipo"]), nuevo=lambda q: dict(id=pr.nuevo(q.get("nombre"), q["archivos"], q.get("fondos") or (), q["formato"], q.get("op"))["id"]), guardar=a_guardar, recortar=a_recortar, plano=a_plano,
            exportar=a_exportar, rotulo=a_rotulo, aplicar=a_aplicar, abrir=a_abrir, reintentar=a_reintentar, olvidar=a_olvidar, borrar=lambda q: pr.papelera(q["id"]) or dict(ok=1))


class Web(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(s, *a): pass

    def local(s):      # nadie de fuera: ni otra máquina ni otra web abierta en el navegador
        return s.headers.get("Host") in (f"127.0.0.1:{PUERTO}", f"localhost:{PUERTO}")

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
            if not s.local(): return s.datos(dict(error="Solo local"), 403)
            u = urlparse(s.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}; r = u.path
            if r == "/": return s.archivo(AQUI + "/web/index.html", AQUI + "/web")
            if r.startswith(("/web/", "/marca/")): return s.archivo(AQUI + r, os.path.join(AQUI, r.split("/")[1]))
            if r == "/api/proyectos": return s.datos(dict(proyectos=pr.lista(), blender=bool(rotulos.blender())))
            if r == "/api/proyecto": return s.datos(pr.cargar(q["id"]) | dict(vivo=pr.vivo.get(q["id"])))
            if r == "/api/vivo": return s.datos(pr.vivo.get(q["id"]) or {})
            if r == "/api/guion": return s.datos(dict(texto=pr.guion(pr.cargar(q["id"]))))
            if r == "/media": return s.archivo(os.path.join(pr.carpeta(q["id"]), q["f"]), pr.carpeta(q["id"]))
            if r == "/musica":
                f = pr.cargar(q["id"])["edicion"]["musica"]["ruta"]; return s.archivo(f, os.path.dirname(f)) if f.lower().endswith(pr.SONIDO) else s.datos({}, 404)
            if r == "/marca-propia":
                f = pr.cargar(q["id"])["edicion"]["marca"].get("ruta") or AQUI + "/marca/marca_agua.png"; return s.archivo(f, os.path.dirname(f)) if f.lower().endswith((".png", ".webp", ".jpg")) else s.datos({}, 404)
            s.datos(dict(error="No existe"), 404)
        except (ConnectionError, BrokenPipeError): pass
        except Exception as e: s.datos(dict(error=str(e)), 400)

    def do_POST(s):
        try:
            x = s.rfile.read(int(s.headers.get("Content-Length", 0)))
            if not s.local() or s.headers.get("X-TitanCut") != "1": return s.datos(dict(error="Solo local"), 403)
            f = POST.get(urlparse(s.path).path[5:])
            if not f: return s.datos(dict(error="No existe"), 404)
            s.datos(f(json.loads(x or "{}")))
        except ConnectionError: pass
        except Exception as e:
            if not isinstance(e, RuntimeError): traceback.print_exc()
            s.datos(dict(error=str(e) if isinstance(e, RuntimeError) else f"Algo ha fallado: {e}"), 400)


class Servidor(ThreadingHTTPServer):
    allow_reuse_address = False; daemon_threads = True


def navegadores():
    """Chrome, Edge o Brave: los tres saben abrir una web como si fuera un programa."""
    try: import winreg
    except ImportError: return
    for n in ("msedge.exe", "chrome.exe", "brave.exe"):
        for r in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try: f = winreg.QueryValue(r, "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\App Paths\\" + n).strip('"')
            except OSError: continue
            if os.path.isfile(f): yield f


def ventana(url):
    f = next(navegadores(), None)
    if f: subprocess.Popen([f, "--app=" + url, "--window-size=1440,900"])
    else: webbrowser.open(url)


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
    if hasattr(sys.stdout, "reconfigure"): sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) == 1 or sys.argv[1] == "--sin-ventana":
        url = f"http://127.0.0.1:{PUERTO}/"
        try: s = Servidor(("127.0.0.1", PUERTO), Web)
        except OSError: print("TitanCut ya estaba abierto."); return ventana(url)
        pr.arrancar(); print(f"TitanCut · by TitanKatya19\nAbierto en {url}\nNo cierres esta ventana mientras editas o exportas.", flush=True)
        if len(sys.argv) == 1: ventana(url)
        try: s.serve_forever()
        except KeyboardInterrupt: return
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); z = a.add_subparsers(dest="que", required=True)
    n = z.add_parser("nuevo"); n.add_argument("archivos", nargs="+"); n.add_argument("--fondos", nargs="+", default=[]); n.add_argument("--formato", default="16:9"); n.add_argument("--ritmo", default="normal", choices=list(corte.RITMO)); n.add_argument("--nombre"); n.add_argument("--musica", action="store_true")
    z.add_parser("lista")
    for c in ("guion", "aplicar", "rotulo", "exportar"): z.add_parser(c).add_argument("id")
    z.choices["aplicar"].add_argument("plan"); z.choices["exportar"].add_argument("--maxima", action="store_true")
    for c in ("t", "texto", "color"): z.choices["rotulo"].add_argument(c)
    a = a.parse_args(); os.makedirs(pr.DIR, exist_ok=True)
    try:
        if a.que == "nuevo": p = pr.nuevo(a.nombre, expandir(a.archivos, pr.SONIDO if a.fondos else pr.VIDEO), expandir(a.fondos, pr.VIDEO), a.formato, dict(ritmo=a.ritmo, musica=a.musica)); esperar(); print("ID", p["id"]); print(pr.guion(pr.cargar(p["id"])))
        elif a.que == "lista": [print(p["id"], p["estado"], f"{p['dur']:.0f}s", p["nombre"]) for p in pr.lista()]
        elif a.que == "guion": print(pr.guion(pr.cargar(a.id)))
        elif a.que == "aplicar":
            plan = json.load(open(a.plan, encoding="utf-8")); p = pr.cambiar(a.id, lambda p: pr.aplicar(p, plan)); print(f"Listo: {corte.duracion(p['edicion']['clips']):.1f} s")
        elif a.que == "rotulo": pr.encolar("rotulo", a.id, texto=a.texto, color=a.color, t=float(a.t)); esperar(); print("Rótulo listo")
        else: pr.encolar("exportar", a.id, maxima=a.maxima); esperar(); print(pr.cargar(a.id)["exportado"])
    except (RuntimeError, OSError, ValueError) as e: sys.exit(f"ERROR: {e}")


if __name__ == "__main__": main()
