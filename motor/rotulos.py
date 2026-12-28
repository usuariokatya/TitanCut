"""Busca Blender (gratis) y fabrica los rótulos 3D transparentes."""
import functools, glob, json, os, re, shutil, subprocess, sys
from PIL import Image
from . import medios

COLORES = ("rojo", "verde", "amarillo", "morado", "blanco")

_tec = lambda s: max(.8, min(2.4, len(s) * .06))      # lo que tarda en escribirse un texto; igual que en escenas3d.py
_dial = lambda C: sum(.55 + _tec(c.partition(":")[2].strip() or c) * .75 for c in C if c) + 1.4
# nombre: (título, [(campo, ejemplo)], color, duración)
ESCENAS = dict(
    rotulo=("Rótulo sin fondo", [("Texto (usa | para saltar de línea)", "ERROR|COMÚN")], "rojo", lambda C: 2.4),
    titular=("Titular", [("Primera línea", "¡HOLA,"), ("Segunda línea", "CHICOS!")], "amarillo", lambda C: 2.6),
    capitulo=("Capítulo", [("Número", "01"), ("Nombre", "/ME"), ("Debajo", "LA ACCIÓN")], "amarillo", lambda C: 2.4),
    contador=("Contador", [("Número", "60"), ("Palabra", "SEGUNDOS")], "amarillo", lambda C: 3.2),
    teclas=("Teclas: mal y bien", [("Título", "CÓMO UTILIZAR"), ("Tecla con ✗", "/ME"), ("Tecla con ✓", "/DO")], "amarillo", lambda C: 3.8),
    chat=("Chat que se escribe", [("Título", "ACCIÓN"), ("Mensaje", "/me saca la cartera y enseña el DNI")], "amarillo", lambda C: 2.3 + _tec(C[1])),
    dialogo=("Conversación", [("Quién: mensaje", "Tú escribes: /me registra la mochila"), ("Quién: respuesta", "Tú preguntas: /do ¿Qué encontraría?"), ("Quién: final (opcional)", "La otra persona: /do Un móvil y unas llaves")], "amarillo", _dial),
    prohibido=("Prohibido", [("Primera línea", "NUNCA DECIDAS"), ("Segunda línea", "POR EL OTRO"), ("Mensaje", "/me lo desarma y lo deja inconsciente"), ("Sello", "PROHIBIDO")], "rojo", lambda C: 3.1 + _tec(C[2])),
    bien=("Así sí", [("Título", "ASÍ SÍ"), ("Mensaje", "/me intenta quitarle el arma"), ("Remate", "DEJA QUE RESPONDA")], "verde", lambda C: 2.9 + _tec(C[1])),
    dni=("Carnet", [("Título", "DNI · LOS SANTOS"), ("Nombre", "DAKOTA REYES"), ("Ciudad", "LOS SANTOS"), ("Número", "19-0019")], "morado", lambda C: 3),
    dni_roto=("Carnet que se rompe", [("Título", "DNI · LOS SANTOS"), ("Nombre", "DAKOTA REYES"), ("Ciudad", "LOS SANTOS"), ("Número", "19-0019")], "morado", lambda C: 3.6),
    objeto=("Objeto 3D", [("Título", "REGISTRA"), ("Objeto: mochila, móvil o llaves", "mochila"), ("Debajo", "¿QUÉ HAY DENTRO?")], "morado", lambda C: 3),
    lista=("Lista con ✓", [("Primera (título: texto)", "/ME: La acción de tu personaje"), ("Segunda", "/DO: Lo que se ve alrededor"), ("Tercera (opcional)", "ROL: Nunca decidas por el otro")], "amarillo", lambda C: 2.2 + .6 * len([c for c in C if c])),
    suscribete=("Suscríbete", [("Arriba", "¿CUÁL ES EL PEOR"), ("Palabra grande", "/ME"), ("Debajo", "QUE HAS LEÍDO?")], "amarillo", lambda C: 3.6),
    cierre=("Cierre con tu nombre", [("Nombre", "TITANKATYA19"), ("Frase", "MÁS TRUCOS DE ROL")], "amarillo", lambda C: 3.4))
TINTE = dict(rojo=(46, 4, 10), verde=(3, 38, 27))


def ficha(escena, campos, color=None, fondo=True):
    """Comprueba el encargo y calcula su duración. Lo que no se rellena queda vacío."""
    if escena not in ESCENAS: raise RuntimeError(f"No existe la animación «{escena}». Hay: {', '.join(ESCENAS)}")
    n, F, c, d = ESCENAS[escena]
    if not isinstance(campos, (list, tuple)): raise RuntimeError("Los textos de la animación no son válidos.")
    C = [" ".join(str(x).split())[:60] for x in campos][:len(F)]; C += [""] * (len(F) - len(C))
    if not any(C): raise RuntimeError("Escribe al menos un texto.")
    return dict(escena=escena, campos=C, color=color if color in COLORES else c, fondo=bool(fondo), d=round(float(d(C)), 2), texto=" · ".join(x.replace("|", " ") for x in C if x)[:60])


@functools.lru_cache(None)
def blender():
    f = os.environ.get("BLENDER") or shutil.which("blender")
    if f and os.path.isfile(f): return f
    if sys.platform == "darwin": return next((p for r in ("/Applications", os.path.expanduser("~/Applications")) for p in sorted(glob.glob(r + "/Blender*.app/Contents/MacOS/Blender"), reverse=True)), None)
    c = []
    for r in {os.environ.get("ProgramFiles", "C:/Program Files"), "C:/Program Files", "D:/Program Files", "E:/Program Files"}: c += glob.glob(r + "/Blender Foundation/*/blender.exe")
    for u in "CDE": c += glob.glob(f"{u}:/SteamLibrary/steamapps/common/Blender/blender.exe") + glob.glob(f"{u}:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe") + glob.glob(f"{u}:/Blender*/blender.exe")
    return max(c, key=lambda p: [int(x) for x in re.findall(r"\d+", p)]) if c else None


def fabricar(k, carpeta, nombre, W, H, fps=30, progreso=lambda x: None):
    """k = lo que devuelve ficha(). Deja nombre.mov (para exportar) y nombre.webm (vista previa), los dos con transparencia."""
    b = blender()
    if not b: raise RuntimeError("Para las animaciones 3D hace falta Blender (gratis, blender.org). Instálalo y vuelve a abrir TitanCut.")
    carpeta = os.path.abspath(carpeta); d = os.path.join(carpeta, "r3d_" + nombre); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); n = round(k["d"] * fps); cola = []; aqui = os.path.dirname(os.path.abspath(__file__)); simple = k["escena"] == "rotulo"
    try:
        if simple: a = [aqui + "/titulo3d.py", "--", k["campos"][0], k["color"], d, str(W), str(H), str(n), str(fps)]
        else:
            a = [aqui + "/escenas3d.py", "--", d + "/encargo.json"]
            with open(a[2], "w", encoding="utf-8") as f: json.dump(dict(escena=k["escena"], campos=k["campos"], color=k["color"], carpeta=d, w=W, h=H, n=n, fps=fps), f)
        p = subprocess.Popen([b, "-b", "--factory-startup", "--python-exit-code", "1", "--python", *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", creationflags=medios.OCULTA)
        for l in p.stdout:
            cola = (cola + [l])[-15:]
            if "Saved:" in l: progreso(len(os.listdir(d)) / n * .93)
        if p.wait(): raise RuntimeError("Blender: " + "".join(cola)[-600:])
        _unir(sorted(glob.glob(glob.escape(d) + "/f_*.png")), None if simple or not k["fondo"] else TINTE.get(k["color"], (24, 9, 54)), os.path.join(carpeta, nombre), W, H, fps, not simple)
    finally: shutil.rmtree(d, ignore_errors=True)


def _unir(F, tinte, base, W, H, fps, apaga):
    """Junta los fotogramas, con un velo de color detrás que entra y sale suave."""
    e = ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0"]; mac = ["-vf", "scale=iw/2:-2,format=bgra", "-c:v", "hevc_videotoolbox", "-alpha_quality", "0.8", "-q:v", "60", "-tag:v", "hvc1", base + "_mac.mov"]
    S = ["-c:v", "png", "-pred", "mixed", base + ".mov", "-vf", "scale=iw/2:-2", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "34", "-b:v", "0", "-deadline", "realtime", "-cpu-used", "8", base + ".webm"]
    p = subprocess.Popen([medios.ffmpeg(), "-hide_banner", "-y", "-v", "error", *e, *S], stdin=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=medios.OCULTA)
    try:
        for i, f in enumerate(F):
            with Image.open(f) as im: im = im.convert("RGBA")
            q = min(1, (len(F) - i) / (fps * .2)) if apaga else 1
            if q < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * q)))
            if tinte: im = Image.alpha_composite(Image.new("RGBA", im.size, (*tinte, int(188 * min(1, (i + 1) / (fps * .25), (len(F) - i) / (fps * .25))))), im)
            p.stdin.write(im.tobytes())
    except OSError: pass
    r = p.communicate()[1]
    if p.returncode: raise RuntimeError("ffmpeg: " + r.decode("utf-8", "replace")[-600:])
    if sys.platform == "darwin":      # la ventana de Mac (WebKit) no pinta la transparencia de VP9, pero sí la de HEVC
        try: medios.correr(["-i", base + ".mov", *mac])
        except RuntimeError: pass
