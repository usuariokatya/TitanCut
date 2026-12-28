"""Proyectos en disco y cola de trabajo: se preparan y exportan de uno en uno, también de noche."""
import json, math, os, random, re, shutil, sys, threading, time, queue, traceback, uuid
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from . import analisis, corte, exportar, medios, rotulos

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _datos():
    """Programa instalado: Vídeos/TitanCut (Películas/TitanCut en Mac). Desde el código: ./datos. Se puede cambiar en ~/.titancut.json"""
    if os.environ.get("TITANCUT_DATOS"): return os.environ["TITANCUT_DATOS"]
    try:
        with open(os.path.join(os.path.expanduser("~"), ".titancut.json"), encoding="utf-8") as f: return json.load(f)["datos"]
    except (OSError, ValueError, KeyError): pass
    return os.path.join(os.path.expanduser("~"), "Movies" if sys.platform == "darwin" else "Videos", "TitanCut") if getattr(sys, "frozen", False) else os.path.join(RAIZ, "datos")


DATOS = _datos()
DIR, SALIDA = os.path.join(DATOS, "proyectos"), os.path.join(DATOS, "exportados")
candado = threading.RLock(); cola = queue.Queue(); vivo = {}      # vivo[id] = {fase, pct, error}
VIDEO = (".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".mts", ".ts"); SONIDO = (".m4a", ".mp3", ".wav", ".aac", ".ogg", ".flac", ".opus"); IMAGEN = (".png", ".webp", ".jpg", ".jpeg")


def config():
    c = dict(musica="", modelo="turbo", idioma="es", vocabulario="", sustituir={})
    try: c.update(json.load(open(os.path.join(DATOS, "config.json"), encoding="utf-8")))
    except FileNotFoundError: pass
    return c


def carpeta(i):
    if not re.fullmatch(r"[a-z0-9]{10}", i or ""): raise RuntimeError("Proyecto no válido")
    return os.path.join(DIR, i)


def cargar(i):
    with candado, open(os.path.join(carpeta(i), "proyecto.json"), encoding="utf-8") as f: return json.load(f)


def guardar(p):
    with candado:
        f = os.path.join(carpeta(p["id"]), "proyecto.json")
        with open(f + ".tmp", "w", encoding="utf-8") as h: json.dump(p, h, ensure_ascii=False)
        os.replace(f + ".tmp", f)


def cambiar(i, fn):
    with candado: p = cargar(i); fn(p); guardar(p); return p


def lista():
    r = []
    for i in os.listdir(DIR) if os.path.isdir(DIR) else []:
        try: p = cargar(i)
        except (OSError, ValueError, RuntimeError): continue
        r.append(dict(id=i, nombre=p["nombre"], creado=p["creado"], formato=p["formato"], modo=p["modo"], estado=p["estado"], error=p.get("error"), exportado=p.get("exportado"),
                      dur=corte.duracion(p["edicion"]["clips"]) if p.get("edicion") else 0, bruto=sum(m["dur"] for m in p["medios"]), mini=os.path.exists(os.path.join(DIR, i, "mini.jpg")), vivo=vivo.get(i)))
    return sorted(r, key=lambda p: -p["creado"])


def musica_al_azar():
    c = config()["musica"] or os.path.join(DATOS, "musica")
    f = [os.path.join(c, x) for x in os.listdir(c) if x.lower().endswith(SONIDO)] if os.path.isdir(c) else []
    return random.choice(f) if f else ""


def nuevo(nombre, archivos, fondos=(), formato="16:9", op=None):
    """Con `fondos` es modo voz en off: `archivos` son las voces y `fondos` los vídeos de los que salen los planos."""
    op = op or {}
    if not archivos: raise RuntimeError("Elige al menos un archivo.")
    if formato not in exportar.FORMATO: raise RuntimeError("Formato no válido")
    M = [medios.datos(a) for a in archivos]; F = [medios.datos(a) for a in fondos]
    for m in (F if fondos else M):
        if not m["video"]: raise RuntimeError(f"{m['nombre']} no tiene imagen. Si es una grabación de voz, usa el modo «Voz en off».")
    if fondos and not any(m["audio"] for m in M): raise RuntimeError("Las voces no tienen sonido.")
    i = uuid.uuid4().hex[:10]; os.makedirs(carpeta(i))
    p = dict(id=i, nombre=(nombre or "").strip()[:80] or os.path.splitext(M[0]["nombre"])[0], creado=time.time(), modo="voz" if fondos else "camara", formato=formato, medios=M, fondos=F,
             op=dict(cortar=True, ritmo="normal", tomas=True, subs=True, estilo="titan", zooms=True, fx=True, musica=False, marca=True) | op, palabras=[], edicion=None, estado="cola")
    guardar(p); encolar("preparar", i); return p


def num(x, a, b, d):
    try: x = float(x)
    except (TypeError, ValueError): return d
    return min(b, max(a, x)) if x == x else d


def revisar(p, e):
    """Deja la edición en valores válidos: nada raro llega a ffmpeg, ni por error ni a propósito."""
    D = [m["dur"] for m in p["medios"]]; v = p["edicion"]; de = lambda x, L, d: x if x in L else d; C = []
    for c in e.get("clips", []):
        m = int(num(c.get("m"), 0, len(D) - 1, 0)); s, f = num(c.get("s"), 0, D[m], 0), num(c.get("e"), 0, D[m], 0)
        if f - s > .03: C.append(dict(m=m, s=round(s, 3), e=round(f, 3), z=de(c.get("z"), ("no", "cerca", "lento"), "no")))
    s, m, w = (e.get(k) or v[k] for k in ("subs", "musica", "marca"))
    r = dict(clips=C, fps=60 if num(e.get("fps"), 0, 99, 30) == 60 else 30, relleno=de(e.get("relleno"), ("llenar", "borroso"), "llenar"), **{k: bool(e.get(k, True)) for k in ("zooms", "fx", "mejorar")},
             subs=dict(si=bool(s.get("si")), estilo=de(s.get("estilo"), ("titan", "una", "limpio"), "titan"), fuente=de(s.get("fuente"), ("titan", "impact", "arial"), "titan"), tam=num(s.get("tam"), .02, .2, .061), y=num(s.get("y"), .05, .95, .9), mayus=bool(s.get("mayus")), color=de(s.get("color"), rotulos.COLORES, "amarillo")),
             musica=dict(si=bool(m.get("si")), ruta=str(m.get("ruta") or ""), vol=num(m.get("vol"), 0, 1, .12)), marca=dict(si=bool(w.get("si")), ruta=str(w.get("ruta") or ""), pos=de(w.get("pos"), ("ai", "ad", "bi", "bd"), "ad"), tam=num(w.get("tam"), .03, .8, .2), op=num(w.get("op"), .05, 1, .75)))
    for q, ext in ((r["musica"], SONIDO), (r["marca"], IMAGEN)):
        if q["ruta"] and not (q["ruta"].lower().endswith(ext) and os.path.isfile(q["ruta"])): raise RuntimeError(f"No puedo usar este archivo: {os.path.basename(q['ruta'])}")
    mios = {x["archivo"]: x for x in v["rotulos"]}
    r["rotulos"] = [dict(mios[x["archivo"]], t=round(num(x.get("t"), 0, 1e5, 0), 3)) for x in e.get("rotulos", []) if x.get("archivo") in mios]
    if p["modo"] == "voz":
        r["planos"] = []
        for x in e.get("planos") or v["planos"]:
            f = int(num(x.get("f"), 0, len(p["fondos"]) - 1, 0)); a, d = num(x.get("s"), 0, p["fondos"][f]["dur"], 0), num(x.get("d"), .1, 3600, 4)
            r["planos"].append(dict(f=f, s=round(a, 3), d=round(d, 3), z=de(x.get("z"), ("no", "cerca", "lento"), "lento"), archivo=archivo_plano(p["id"], f, a, d, x.get("archivo"))))
    return r


def revisar_palabras(p, W):
    """Solo se pueden cambiar el texto y el color; los tiempos son los que se oyeron."""
    if len(W) != len(p["palabras"]): raise RuntimeError("El texto no corresponde a este proyecto.")
    r = []
    for a, b in zip(p["palabras"], W):
        q = {k: x for k, x in a.items() if k != "k"} | dict(w=str(b.get("w") or a["w"])[:60])
        if b.get("k") in rotulos.COLORES: q["k"] = b["k"]
        r.append(q)
    return r


def nombre_plano(f, s, d): return f"plano_{f}_{int(round(s * 100))}_{int(round(d * 100))}.mp4"


def archivo_plano(i, f, s, d, antes=None):
    """Nombre del vídeo ligero de un plano. Se respeta el que ya tenía: al volver a redondear la duración podía salir otro y el plano se quedaba en negro."""
    c = carpeta(i); n = nombre_plano(f, s, d); a, b = (int(round(x * 100)) for x in (s, d))
    if not re.fullmatch(rf"plano_{f}_\d+_\d+\.mp4", str(antes or "")): antes = None
    return next((x for x in (antes, n, *(f"plano_{f}_{a + u}_{b + v}.mp4" for u in (0, -1, 1) for v in (0, -1, 1))) if x and os.path.isfile(os.path.join(c, x))), n)


def encolar(que, i, **k): vivo[i] = dict(fase="En cola", pct=0, que=que); cola.put((que, i, k))


def version(i, formato, desde=0, largo=0):
    """El mismo montaje en otro formato, entero o solo un trozo. No repite la transcripción."""
    if formato not in exportar.FORMATO: raise RuntimeError("Formato no válido")
    p = cargar(i); E = p.get("edicion")
    if not E: raise RuntimeError("Aún se está preparando.")
    fin = desde + largo if largo else 1e9; C = []
    def corta(L, dur, hacer):
        t = 0
        for x in L:
            d = dur(x); a, b = max(t, desde), min(t + d, fin)
            if b - a > .05: hacer(x, a - t, b - t)
            t += d
    corta(E["clips"], lambda c: c["e"] - c["s"], lambda c, a, b: C.append(dict(c, s=round(c["s"] + a, 3), e=round(c["s"] + b, 3))))
    if not C: raise RuntimeError("Desde ese punto no queda vídeo.")
    n = uuid.uuid4().hex[:10]; o, d = carpeta(i), carpeta(n); os.makedirs(d)
    for f in os.listdir(o):
        if f.startswith(("audio_", "onda_", "ligera_", "plano_", "tira_", "mini")) and ".tmp" not in f:
            try: os.link(os.path.join(o, f), os.path.join(d, f))      # mismo archivo, sin gastar disco
            except OSError: shutil.copyfile(os.path.join(o, f), os.path.join(d, f))
    vert = formato != "16:9"; R = [r for r in E["rotulos"] if desde <= r["t"] < fin]; E["clips"] = C; E["rotulos"] = []
    if vert != (p["formato"] != "16:9"): E["subs"].update(tam=.075 if vert else .061, y=.72 if vert else .9)
    p.update(id=n, nombre=(p["nombre"][:66] + (" · short" if vert else " · " + formato)), creado=time.time(), formato=formato, exportado=None)
    if p["modo"] == "voz":
        Q = []; corta(E["planos"], lambda s: s["d"], lambda s, a, b: Q.append(dict(s, s=round(s["s"] + a, 3), d=round(b - a, 3)))); E["planos"] = [ligera_plano(n, p, s) for s in Q or E["planos"][-1:]]
    guardar(p)
    for r in R: encolar("rotulo", n, t=round(r["t"] - desde, 3), k=rotulos.ficha(r.get("escena", "rotulo"), r.get("campos") or [r["texto"]], r["color"], r.get("fondo", True)))      # se rehacen a su medida
    return p


turno_tiras = threading.Semaphore(2)


def tira(i, f):
    """Miniaturas de un vídeo ligero para la línea de tiempo: una imagen con 20 por fila, una cada max(1, dur/200) segundos (la misma cuenta que en app.js)."""
    a = re.fullmatch(r"ligera_(\d+)\.mp4", f or ""); b = re.fullmatch(r"plano_\d+_\d+_(\d+)\.mp4", f or "")
    if not a and not b: raise RuntimeError("Vídeo no válido")
    d = carpeta(i); o, r = os.path.join(d, f), os.path.join(d, "tira_" + f[:-4] + ".jpg")
    with turno_tiras:
        if not os.path.exists(r):
            if not os.path.isfile(o): raise RuntimeError("No existe")
            dur = cargar(i)["medios"][int(a[1])]["dur"] if a else int(b[1]) / 100
            paso = max(1, math.ceil(dur / 200)); n = int(dur / paso) + 1; tmp = r[:-4] + uuid.uuid4().hex[:6] + ".tmp.jpg"
            medios.correr(["-skip_frame", "nokey", "-i", o, "-an", "-vf", f"fps=1/{paso}:round=near,scale=-2:60,tile=20x{math.ceil(n / 20)}", "-frames:v", "1", "-q:v", "5", tmp]); os.replace(tmp, r)
    return r


def planos_nuevos(p, clips, extra=1.12, progreso=lambda x: None):
    total = corte.duracion(clips) * extra + 3
    return analisis.planos(p["fondos"], corte.tiempos_plano(clips, total, len(clips)), progreso)


def ligera_plano(i, p, s):
    """Copia ligera de un plano de fondo para la vista previa."""
    n = nombre_plano(s["f"], s["s"], s["d"]); f = os.path.join(carpeta(i), n)
    if not os.path.exists(f):
        m = p["fondos"][s["f"]]; tmp = f[:-4] + ".tmp.mp4"
        medios.correr(["-ss", str(s["s"]), "-t", str(s["d"] + .3), *medios.ent(m["ruta"]), "-map_metadata", "-1", "-an", "-vf", (medios.HDR if m["hdr"] else "") + "fps=30,scale=w='if(gt(iw,ih),-2,540)':h='if(gt(iw,ih),540,-2)',format=yuv420p",
                       "-c:v", "libx264", "-preset", "ultrafast", "-crf", "27", "-g", "10", "-movflags", "+faststart", tmp]); os.replace(tmp, f)
    s["archivo"] = n; return s


def auto(p, E=None):
    """Clips automáticos a partir de lo ya transcrito (instantáneo, no vuelve a escuchar)."""
    E = E or [medios.energia(medios.leer(os.path.join(carpeta(p["id"]), f"audio_{m}.wav"))) for m in range(len(p["medios"]))]
    D = [m["dur"] for m in p["medios"]]; o = p["op"]
    c = corte.cortar(p["palabras"], E, D, o["ritmo"], o["tomas"]) if o["cortar"] else [dict(m=i, s=0, e=round(d, 3)) for i, d in enumerate(D)]
    if o["zooms"] and p["modo"] == "camara": c = corte.respirar(c, p["palabras"])
    return corte.zooms(c, p["palabras"])


def preparar(i, av):
    p = cargar(i); d = carpeta(i); c = config(); n = len(p["medios"]); E = []; P = []
    for m, med in enumerate(p["medios"]):
        w = f"{d}/audio_{m}.wav"; b = m / n; av("Sacando el audio", b * .8)
        if not os.path.exists(w): medios.audio(med, w[:-4] + ".tmp.wav"); os.replace(w[:-4] + ".tmp.wav", w)
        en = medios.energia(medios.leer(w)); E.append(en)
        v = en[:len(en) // 2 * 2].reshape(-1, 2).max(1); (np.clip((v + 55) / 50, 0, 1) * 255).astype(np.uint8).tofile(f"{d}/onda_{m}.bin")      # 50 puntos/s
        if p["modo"] == "camara" and not os.path.exists(f"{d}/ligera_{m}.mp4"):
            medios.ligera(med, f"{d}/ligera_{m}.tmp.mp4", lambda x: av("Preparando la vista previa", (b + x * .3 / n) * .8)); os.replace(f"{d}/ligera_{m}.tmp.mp4", f"{d}/ligera_{m}.mp4")
        av("Escuchando y transcribiendo", (b + .3 / n) * .8)
        P += analisis.transcribir(w, m, c["modelo"], c["idioma"], c["vocabulario"], lambda x: av("Escuchando y transcribiendo", (b + (.3 + x * .7) / n) * .8))
    P = corte.sustituir(P, c["sustituir"])
    for q in P:
        k = corte.color(q["w"])
        if k: q["k"] = k
    p["palabras"] = P; av("Cortando silencios y tomas repetidas", .82); clips = auto(p, E); o = p["op"]; vert = p["formato"] != "16:9"
    if not clips: raise RuntimeError("No he encontrado nada aprovechable en el audio.")
    ed = dict(clips=clips, fps=30, zooms=o["zooms"], fx=o["fx"], mejorar=True, relleno="llenar", rotulos=[], subs=dict(si=o["subs"], estilo=o["estilo"], fuente="titan", tam=.075 if vert else .061, y=.72 if vert else .9, mayus=o["estilo"] == "titan", color="amarillo"),
              musica=dict(si=bool(o["musica"]), ruta=musica_al_azar() if o["musica"] else "", vol=.12), marca=dict(si=o["marca"], ruta="", pos="ad", tam=.2, op=.75))
    if ed["musica"]["si"] and not ed["musica"]["ruta"]: ed["musica"]["si"] = False
    if p["modo"] == "voz":
        s = planos_nuevos(p, clips, progreso=lambda x: av("Buscando los mejores planos", .83 + x * .1))
        with ThreadPoolExecutor(3) as ex: ed["planos"] = list(ex.map(lambda q: ligera_plano(i, p, q), s))
    ori = (f"{d}/ligera_{clips[0]['m']}.mp4", clips[0]["s"] + .5) if p["modo"] == "camara" else (f"{d}/{ed['planos'][0]['archivo']}", .5)
    medios.correr(["-ss", str(ori[1]), "-i", ori[0], "-frames:v", "1", "-vf", "scale=480:-2", f"{d}/mini.jpg"])
    cambiar(i, lambda q: q.update(palabras=P, edicion=ed, estado="listo", error=None))


def salida(p):
    os.makedirs(SALIDA, exist_ok=True); b = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", p["nombre"]).strip(" .") or "video"; f = os.path.join(SALIDA, b + ".mp4"); k = 2
    while os.path.exists(f): f = os.path.join(SALIDA, f"{b} ({k}).mp4"); k += 1
    return f


def hacer(que, i, k):
    ult = [0]
    def av(fase, x):
        vivo[i] = dict(fase=fase, pct=round(x, 3), que=que)
    if que == "preparar": cambiar(i, lambda p: p.update(estado="preparando")); preparar(i, av)
    elif que == "exportar":
        p = cargar(i); f = salida(p); exportar.exportar(p, carpeta(i), f, k.get("maxima"), av); cambiar(i, lambda q: q.update(exportado=f))
    elif que == "rotulo":
        p = cargar(i); W, H = exportar.FORMATO[p["formato"]]; n = "rotulo_" + uuid.uuid4().hex[:6]; q = k["k"]; s = f"Blender está haciendo «{rotulos.ESCENAS[q['escena']][0]}»"; av(s, 0)
        rotulos.fabricar(q, carpeta(i), n, W, H, 30, lambda x: av(s, x)); r = dict(q, t=k["t"], archivo=n + ".mov"); cambiar(i, lambda q: q["edicion"]["rotulos"].append(r))


def uno():
    """Siguiente trabajo de la cola. Un fallo se apunta en su proyecto y no para a los demás."""
    que, i, k = cola.get()
    try:
        hacer(que, i, k); quedan = [q[0] for q in list(cola.queue) if q[1] == i]
        if quedan: vivo[i] = dict(fase=f"En cola: {len(quedan)} más", pct=0, que=quedan[0])
        else: vivo.pop(i, None)
    except Exception as e:
        traceback.print_exc(); vivo[i] = dict(error=str(e), que=que)
        if que == "preparar":
            try: cambiar(i, lambda p: p.update(estado="error", error=str(e)))
            except Exception: pass


def arrancar():
    os.makedirs(DIR, exist_ok=True); os.makedirs(os.path.join(DATOS, "musica"), exist_ok=True)
    for p in reversed(lista()):
        if p["estado"] in ("cola", "preparando"): encolar("preparar", p["id"])      # se cerró a medias: continúa
    def bucle():
        while True: uno()
    threading.Thread(target=bucle, daemon=True).start()


def papelera(i):
    if vivo.get(i, {}).get("fase"): raise RuntimeError("Está trabajando; espera a que termine.")
    b = os.path.join(DATOS, "papelera"); os.makedirs(b, exist_ok=True); shutil.move(carpeta(i), os.path.join(b, f"{i}_{int(time.time())}")); vivo.pop(i, None)


# ---------- para usarlo con Claude (o a mano) gastando muy poco texto ----------
def guion(p):
    """Frases numeradas: es lo único que Claude necesita leer."""
    C = p["edicion"]["clips"]; r = []; dentro = lambda q: any(c["m"] == q["m"] and c["s"] <= (q["s"] + q["e"]) / 2 < c["e"] for c in C)
    for n, f in enumerate(corte.frases(p["palabras"])):
        k = [p["palabras"][i] for i in f]; r.append(f"{n}{'' if any(map(dentro, k)) else 'x'} {' '.join(q['w'] for q in k)}")
    return "\n".join(r)


def aplicar(p, plan):
    """plan = {quitar:[n], poner:[n], destacar:{palabra:color}, lento:[n], corregir:{mal:bien}}"""
    P, E = p["palabras"], p["edicion"]; F = corte.frases(P); C = E["clips"]
    def trozo(n):
        if not isinstance(n, int) or not 0 <= n < len(F): raise RuntimeError(f"No existe la frase {n}")
        a, b = P[F[n][0]], P[F[n][-1]]; return a["m"], a["s"], b["e"]
    for n in plan.get("quitar", []):
        m, s, e = trozo(n); s -= .04; e += .04; N = []
        for c in C:
            if c["m"] != m or c["e"] <= s or c["s"] >= e: N.append(c); continue
            if s - c["s"] > .12: N.append(dict(c, e=round(s, 3)))
            if c["e"] - e > .12: N.append(dict(c, s=round(e, 3)))
        C = N
    for n in plan.get("poner", []):
        m, s, e = trozo(n); s = max(0, s - .06); e = min(p["medios"][m]["dur"], e + .08); toca = [c for c in C if c["m"] == m and c["e"] >= s and c["s"] <= e]
        if toca: s, e = min([s] + [c["s"] for c in toca]), max([e] + [c["e"] for c in toca])
        k = next((j for j, c in enumerate(C) if c in toca or (c["m"], c["s"]) > (m, s)), len(C)); C = [c for c in C[:k] if c not in toca] + [dict(m=m, s=round(s, 3), e=round(e, 3), z="no")] + [c for c in C[k:] if c not in toca]
    if not C: raise RuntimeError("Ese plan borra el vídeo entero.")
    for n in plan.get("lento", []):
        m, s, e = trozo(n)
        for c in C:
            if c["m"] == m and c["s"] <= (s + e) / 2 < c["e"]: c["z"] = "lento"
    D = {corte.limpia(a): b for a, b in plan.get("destacar", {}).items()}; X = {corte.limpia(a): b for a, b in plan.get("corregir", {}).items()}
    for q in P:
        n = corte.limpia(q["w"])
        if n in D: q["k"] = D[n] if D[n] in rotulos.COLORES else "amarillo"
        if n in X: q["w"] = X[n] + (q["w"][-1] if q["w"][-1] in ",.?!" and X[n][-1:] not in ",.?!" else "")
    E["clips"] = C; return p


def animaciones(p, plan):
    """plan["animaciones"] = [{"frase": 3, "escena": "chat", "campos": [...], "color": "verde"}] -> [(segundo del montaje, ficha)]"""
    P, r = p["palabras"], []; F = corte.frases(P)
    for a in plan.get("animaciones") or []:
        if not isinstance(a, dict) or not isinstance(a.get("frase"), int) or not 0 <= a["frase"] < len(F): raise RuntimeError(f"Animación sin una frase válida: {a}")
        k = rotulos.ficha(a.get("escena"), a.get("campos") or [], a.get("color"), a.get("fondo", True)); q = P[F[a["frase"]][0]]; t = 0
        for c in p["edicion"]["clips"]:
            if c["m"] == q["m"] and c["s"] <= (q["s"] + q["e"]) / 2 < c["e"]: r.append((round(max(0, t + q["s"] - c["s"] - .1), 3), k)); break
            t += c["e"] - c["s"]
    r.sort(key=lambda x: x[0]); return [x for i, x in enumerate(r) if not i or x[0] >= r[i - 1][0] + r[i - 1][1]["d"] - .3][:40]      # sin pisarse
