"""Subtítulos palabra a palabra. web/app.js dibuja lo mismo en la vista previa: si cambias algo aquí, cámbialo allí."""
import functools, os
from PIL import Image, ImageDraw, ImageFont

COLOR = dict(rojo=(255, 66, 84), verde=(52, 211, 140), amarillo=(255, 210, 40), morado=(176, 132, 255), blanco=(255, 255, 255))
TINTA = (17, 15, 24)
FUENTES = {"titan": ["seguibl.ttf", "ariblk.ttf", "Arial Black.ttf"], "impact": ["impact.ttf", "Impact.ttf"], "arial": ["ariblk.ttf", "Arial Black.ttf", "arialbd.ttf"]}
CARPETAS = [os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts"), "/System/Library/Fonts/Supplemental", "/Library/Fonts", ""]


@functools.lru_cache(None)
def fuente(n, z):
    for f in FUENTES.get(n, FUENTES["titan"]) + ["arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"]:
        for p in (os.path.join(c, f) for c in CARPETAS):
            try: return ImageFont.truetype(p, z)
            except OSError: pass
    return ImageFont.load_default(z)


def tiempo(clips, P):
    """Palabras visibles con su tiempo ya en el montaje."""
    r = []; t = 0
    for j, c in enumerate(clips):
        for i, p in enumerate(P):
            if p["m"] == c["m"] and c["s"] <= (p["s"] + p["e"]) / 2 < c["e"]:
                r.append(dict(p, a=t + max(p["s"], c["s"]) - c["s"], b=t + min(p["e"], c["e"]) - c["s"], i=i, c=j))
        t += c["e"] - c["s"]
    return r


def grupos(W, estilo):
    n, ancho = (1, 99) if estilo == "una" else (4, 17); r, c = [], []
    for w in W:
        if c and (w["a"] - c[-1]["b"] > .6 or w.get("n")): r.append(c); c = []
        c.append(w)
        if len(c) >= n or sum(len(x["w"]) for x in c) >= ancho or w["w"][-1:] in ",.?!…:": r.append(c); c = []
    if c: r.append(c)
    return [dict(p=g, a=g[0]["a"] - .04, b=min(g[-1]["b"] + .3, r[k + 1][0]["a"] - .04 if k + 1 < len(r) else 1e9)) for k, g in enumerate(r)]


def texto(w, mayus): return (w.upper() if mayus else w).strip(",.")
def rebote(u, d=.22):
    p = min(1, u / d) - 1; return 1 + 2.7 * p ** 3 + 1.7 * p ** 2


class Pintor:
    """Devuelve tiras RGBA del ancho del vídeo; repite la anterior si nada ha cambiado."""
    def __init__(s, W, clips, P, op):
        H = W["h"]; s.w = W["w"]; s.z = max(12, round(min(s.w, H) * op["tam"])); s.h = int(s.z * 2.6) // 2 * 2
        s.op = op; s.f = fuente(op["fuente"], s.z); s.G = grupos(tiempo(clips, P), op["estilo"]); s.k = 0
        s.y = max(0, min(H - s.h, int(H * op["y"] - s.h / 2))) // 2 * 2; s.vacia = bytes(s.w * s.h * 4); s.cache = (None, None)

    @functools.lru_cache(400)
    def palabra(s, t, col, caja):
        z = s.z; an = int(s.f.getlength(t)); im = Image.new("RGBA", (an + z, int(z * 1.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (im.width / 2, im.height / 2)
        if caja:
            d.rounded_rectangle((z * .3, z * .17, im.width - z * .3, im.height - z * .17), z * .28, fill=COLOR[col] + (255,))
            d.text(c, t, font=s.f, anchor="mm", fill=TINTA + (255,))
        else: d.text(c, t, font=s.f, anchor="mm", fill=COLOR[col] + (255,), stroke_width=max(2, round(z * .09)), stroke_fill=TINTA + (255,))
        return im

    def tira(s, t):
        while s.k < len(s.G) and t >= s.G[s.k]["b"]: s.k += 1
        if s.k >= len(s.G) or t < s.G[s.k]["a"]: return s.vacia
        g = s.G[s.k]["p"]; est = s.op["estilo"]; T = [texto(p["w"], s.op["mayus"]) for p in g]; an = [s.f.getlength(x) for x in T]; esp = s.z * .42
        tot = sum(an) + esp * (len(g) - 1); red = min(1, s.w * .92 / max(1, tot)); x = s.w / 2 - tot * red / 2
        act = max([j for j, p in enumerate(g) if t >= p["a"] - .04], default=0); L = []
        for j, p in enumerate(g):
            cx = x + an[j] * red / 2; x += (an[j] + esp) * red; u = t - p["a"] + .04; k = p.get("k")
            if est == "limpio": L.append((T[j], k or (s.op["color"] if j == act else "blanco"), False, cx, 0, red, 0)); continue
            if u < 0: continue
            e = max(.05, rebote(u)) * (1 + (.08 if k else .03) * (j == act)); v = min(1, u / .2); dy = s.z * .5 * (1 - v) ** 4
            L.append((T[j], k or "blanco", bool(k and j == act), cx, round(dy), round(e * red, 3), round((3 if j % 2 == 0 else -3) * (1 - min(1, u / .35)) ** 4 - 1.5, 1) if k and j == act else 0))
        clave = tuple(L)
        if clave == s.cache[0]: return s.cache[1]
        im = Image.new("RGBA", (s.w, s.h), (0, 0, 0, 0))
        for tx, col, caja, cx, dy, e, rot in L:
            q = s.palabra(tx, col, caja)
            if e != 1: q = q.resize((max(1, round(q.width * e)), max(1, round(q.height * e))), Image.BILINEAR)
            if rot: q = q.rotate(rot, Image.BICUBIC, expand=True)
            px, py = round(cx - q.width / 2), round(s.h / 2 + dy - q.height / 2)
            im.alpha_composite(q, (max(0, px), max(0, py)), (max(0, -px), max(0, -py)))
        s.cache = (clave, im.tobytes()); return s.cache[1]
