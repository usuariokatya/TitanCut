"""Busca Blender (gratis) y fabrica los rótulos 3D transparentes."""
import functools, glob, os, re, shutil, subprocess, sys
from . import medios

COLORES = ("rojo", "verde", "amarillo", "morado", "blanco")


@functools.lru_cache(None)
def blender():
    f = os.environ.get("BLENDER") or shutil.which("blender")
    if f and os.path.isfile(f): return f
    if sys.platform == "darwin": return next((p for r in ("/Applications", os.path.expanduser("~/Applications")) for p in sorted(glob.glob(r + "/Blender*.app/Contents/MacOS/Blender"), reverse=True)), None)
    c = []
    for r in {os.environ.get("ProgramFiles", "C:/Program Files"), "C:/Program Files", "D:/Program Files", "E:/Program Files"}: c += glob.glob(r + "/Blender Foundation/*/blender.exe")
    for u in "CDE": c += glob.glob(f"{u}:/SteamLibrary/steamapps/common/Blender/blender.exe") + glob.glob(f"{u}:/Program Files (x86)/Steam/steamapps/common/Blender/blender.exe") + glob.glob(f"{u}:/Blender*/blender.exe")
    return max(c, key=lambda p: [int(x) for x in re.findall(r"\d+", p)]) if c else None


def fabricar(texto, color, carpeta, nombre, W, H, dur=2.4, fps=30, progreso=lambda x: None):
    b = blender()
    if not b: raise RuntimeError("Para los rótulos 3D hace falta Blender (gratis, blender.org). Instálalo y vuelve a abrir TitanCut.")
    if color not in COLORES: color = "amarillo"
    carpeta = os.path.abspath(carpeta); d = os.path.join(carpeta, "r3d_" + nombre); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); n = round(dur * fps); cola = []
    try:
        p = subprocess.Popen([b, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(os.path.dirname(os.path.abspath(__file__)), "titulo3d.py"), "--", texto, color, d, str(W), str(H), str(n), str(fps)],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", creationflags=medios.OCULTA)
        for l in p.stdout:
            cola = (cola + [l])[-15:]
            if "Saved:" in l: progreso(len(os.listdir(d)) / n)
        if p.wait(): raise RuntimeError("Blender: " + "".join(cola)[-600:])
        ent = ["-framerate", str(fps), "-start_number", "0", "-i", d + "/f_%04d.png"]
        medios.correr(ent + ["-c:v", "qtrle", os.path.join(carpeta, nombre + ".mov")])
        medios.correr(ent + ["-vf", "scale=iw/2:-2", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "34", "-b:v", "0", "-deadline", "realtime", "-cpu-used", "8", os.path.join(carpeta, nombre + ".webm")])
        if sys.platform == "darwin":      # la ventana de Mac (WebKit) no pinta la transparencia de VP9, pero sí la de HEVC
            try: medios.correr(ent + ["-vf", "scale=iw/2:-2,format=bgra", "-c:v", "hevc_videotoolbox", "-alpha_quality", "0.8", "-q:v", "60", "-tag:v", "hvc1", os.path.join(carpeta, nombre + "_mac.mov")])
            except RuntimeError: pass
    finally: shutil.rmtree(d, ignore_errors=True)
