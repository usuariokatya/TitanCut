"""El «cerebro» sin IA de pago: decide qué se queda, dónde hay zoom y qué palabras destacan.

Una edición es una lista de clips {m, s, e, z}: medio, inicio y fin en el original, y zoom.
Una palabra sale en el vídeo si su centro cae dentro de algún clip; no hay más estado que ese.
"""
import difflib, random, re, unicodedata

RITMO = dict(tranquilo=(.75, .16), normal=(.42, .09), apurado=(.22, .045))   # silencio máximo, aire que se deja
MULETILLAS = {"eh", "ehh", "em", "emm", "mmm", "mm", "hmm", "uh", "um", "ehm"}
MALAS = set("nunca error errores mal peor fatal muerte muerto roto prohibido jamas ban baneado fallo fallar problema cuidado perder odio imposible trampa".split())
BUENAS = set("bien mejor gratis facil perfecto ganar gane siempre correcto increible victoria funciona solucion exito consejo truco".split())
FUERTES = set("hoy importante atencion secreto brutal locura dinero nuevo nueva primero segundo tercero ultimo final suscribete comenta sigueme".split())


def limpia(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^\w/]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def sustituir(P, R):
    """R = {"barra mi": "/me"}: cambia lo que se oye por como se escribe, también si son varias palabras."""
    R = sorted(((k.split(), v) for k, v in R.items() if k.strip() and str(v).strip()), key=lambda x: -len(x[0])); r = []; i = 0
    while i < len(P):
        for k, v in R:
            g = P[i:i + len(k)]
            if len(g) == len(k) and all(limpia(p["w"]) == limpia(x) and p["m"] == g[0]["m"] for p, x in zip(g, k)):
                u = g[-1]["w"]; a = "¿" if g[0]["w"][0] == "¿" else ""; fin = u[len(u.rstrip(",.?!…:")):]
                r.append(dict(g[0], w=a + str(v) + fin, e=g[-1]["e"])); i += len(k); break
        else: r.append(P[i]); i += 1
    return r


def frases(P):
    """Índices de palabras agrupados por pausas o puntuación."""
    r, c = [], []
    for i, p in enumerate(P):
        if c and (p["m"] != P[i - 1]["m"] or p["s"] - P[i - 1]["e"] > .45 or p.get("n")): r.append(c); c = []
        c.append(i)
        if p["w"].rstrip()[-1:] in ".?!…": r.append(c); c = []
    if c: r.append(c)
    return r


def repetidas(P):
    """Tomas repetidas y arranques en falso: se queda siempre la última."""
    F = frases(P); T = [[limpia(P[i]["w"]) for i in f] for f in F]; fuera = set()
    for a in range(len(F)):
        x = T[a]
        if len(x) < 3: continue
        for b in range(a + 1, min(a + 4, len(F))):
            if P[F[b][0]]["m"] != P[F[a][0]]["m"] or P[F[b][0]]["s"] - P[F[a][-1]]["e"] > 25: break
            y = T[b]; igual = difflib.SequenceMatcher(None, x, y, False).ratio()
            arranque = len(y) >= len(x) and difflib.SequenceMatcher(None, x, y[:len(x)], False).ratio()
            if igual >= .8 or (arranque or 0) >= .85:
                fuera.update(i for f in F[a:b] for i in f); break
    return fuera


def borde(E, t, sentido, tope, umbral):
    """Desde t avanza 10 ms cada vez hasta que calla la voz (como mucho `tope` segundos)."""
    i = int(t * 100); fin = i + sentido * int(tope * 100)
    while i != fin and 0 <= i < len(E) and E[i] > umbral: i += sentido
    return i / 100


def cortar(P, E, durs, ritmo="normal", tomas=True):
    """P: palabras {m,s,e,w}; E: energía por medio; durs: duración por medio."""
    hueco, aire = RITMO[ritmo]; clips = []
    fuera = repetidas(P) if tomas else set()
    fuera |= {i for i, p in enumerate(P) if limpia(p["w"]) in MULETILLAS}
    for m, dur in enumerate(durs):
        idx = [i for i, p in enumerate(P) if p["m"] == m]
        if not idx: clips.append(dict(m=m, s=0, e=round(dur, 3))); continue   # sin voz: se respeta entero
        dentro = sorted(E[m][int(P[i]["s"] * 100):int(P[i]["e"] * 100) + 1].max(initial=-60) for i in idx)
        umbral = max(-50, dentro[len(dentro) // 2] - 26)
        tr = []; ant = None
        for i in idx:
            if i in fuera: ant = None; continue
            p = P[i]
            if ant == i - 1 and p["s"] - P[ant]["e"] <= hueco: tr[-1][1] = i
            else: tr.append([i, i])
            ant = i
        for a, b in tr:
            # límites: nunca pisar una palabra vecina que se ha quitado
            izq = P[a - 1]["e"] if a and P[a - 1]["m"] == m else 0
            der = P[b + 1]["s"] if b + 1 < len(P) and P[b + 1]["m"] == m else dur
            s = max(izq, borde(E[m], P[a]["s"], -1, .18, umbral) - aire, 0)
            e = min(der, borde(E[m], P[b]["e"], 1, .28, umbral) + aire, dur)
            s, e = min(s, P[a]["s"]), max(e, P[b]["e"])
            if clips and clips[-1]["m"] == m and s - clips[-1]["e"] < .04: clips[-1]["e"] = round(e, 3)
            else: clips.append(dict(m=m, s=round(s, 3), e=round(e, 3)))
    return clips


def color(w):
    """Palabra clave → color, como en los vídeos de TitanKatya19: rojo malo, verde bueno, amarillo ojo."""
    n = limpia(w)
    if n in MALAS: return "rojo"
    if n in BUENAS: return "verde"
    if n in FUERTES or n.startswith("/") or re.fullmatch(r"\d[\d.,]*", n): return "amarillo"
    return None


def respirar(clips, P, cada=4.5):
    """Parte los clips largos al empezar una frase, para poder cambiar el encuadre. El audio sigue entero."""
    ini = [P[f[0]] for f in frases(P)]; r = []
    for c in clips:
        s = c["s"]
        for p in ini:
            if p["m"] == c["m"] and p["s"] - s >= cada and c["e"] - p["s"] >= 1.5 and p["s"] > c["s"]: t = round(p["s"] - .03, 3); r.append(dict(c, s=s, e=t)); s = t
        r.append(dict(c, s=s))
    return r


def zooms(clips, P):
    """Cada salto alterna encuadre para que el corte no cante; preguntas y frases fuertes llevan acercamiento lento."""
    cerca = False; ultimo = -99; t = 0
    for i, c in enumerate(clips):
        txt = [p for p in P if p["m"] == c["m"] and c["s"] <= (p["s"] + p["e"]) / 2 < c["e"]]; d = c["e"] - c["s"]
        fuerte = any(p["w"].rstrip()[-1:] in "?!" or p.get("k") for p in txt)
        cerca = not cerca if i and clips[i - 1]["m"] == c["m"] else False
        if (i == 0 or fuerte) and d > 1.4 and t - ultimo > 9: c["z"] = "lento"; ultimo = t; cerca = False
        else: c["z"] = "cerca" if cerca else "no"
        t += d
    return clips


def duracion(clips): return sum(c["e"] - c["s"] for c in clips)


def tiempos_plano(clips, total, semilla=0):
    """Cambios de plano para voz en off: entre 3 y 6 s, buscando coincidir con un corte de la voz."""
    rnd = random.Random(semilla); marcas = []; t = 0
    for c in clips: t += c["e"] - c["s"]; marcas.append(t)
    r = []; t = 0
    while t < total:
        cand = [x for x in marcas if t + 2.6 <= x <= t + 6]
        f = cand[0] if cand else t + rnd.uniform(3.4, 5.2)
        r.append(round(f - t, 3)); t = f
    return r
