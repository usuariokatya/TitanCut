"""Escenas 3D animadas con fondo transparente. Lo ejecuta Blender: blender -b --factory-startup --python escenas3d.py -- encargo.json
Mundo: plano XY visto desde +Z. En horizontal se ven 16 x 9 unidades; en vertical, 9 x 16."""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector
with open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8") as f: J = json.load(f)
NAME, CA, OUT, W, H, N, FPS = (J[k] for k in ("escena", "campos", "carpeta", "w", "h", "n", "fps")); DUR = N / FPS; V = H > W; random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
YEL, VIO, RED, GRN, WHT, INK = (1, .60, .02), (.36, .13, 1), (1, .012, .022), (.02, .75, .28), (1, 1, 1), (.012, .009, .02)
C = dict(rojo=RED, verde=GRN, amarillo=YEL, morado=VIO, blanco=WHT)[J["color"]]; C2 = VIO if C != VIO else YEL
MAXW = 7.9 if V else 13.6

# ---------- curvas ----------
cl = lambda v: max(0., min(1., v))
def out(t, a, d=.5): return 1 - (1 - cl((t - a) / d)) ** 4
def inn(t, a, d=.3): return cl((t - a) / d) ** 3
def io(t, a, d=.6):
    p = cl((t - a) / d); return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def back(t, a, d=.55, k=1.7):
    p = cl((t - a) / d) - 1; return 1 + (k + 1) * p ** 3 + k * p ** 2 if t > a else 0.
def shake(t, a, amp=.25):
    u = t - a; return amp * math.exp(-u * 9) * math.sin(u * 55) if u > 0 else 0.

# ---------- materiales y objetos ----------
_m = {}
def mat(col, rough=.28, emit=0., metal=0., coat=.6):
    if col == WHT and .5 < emit <= .81: emit *= .3
    k = (col, rough, emit, metal, coat)
    if k in _m: return _m[k]
    m = bpy.data.materials.new("m"); m.use_nodes = True; I = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    for q, v in (("Base Color", (*col, 1)), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Coat Roughness", .08), ("Emission Color", (*col, 1)), ("Emission Strength", emit)):
        if q in I: I[q].default_value = v
    _m[k] = m; return m
def link(o, par=None):
    sc.collection.objects.link(o); o.parent = par; return o
def empty(par=None, loc=(0, 0, 0)): e = link(bpy.data.objects.new("e", None), par); e.location = loc; return e
FW, FX = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts") + "/", "/System/Library/Fonts/Supplemental/"
def fuente(*L):
    p = next((p for p in L if os.path.exists(p)), None); return bpy.data.fonts.load(p) if p else bpy.data.fonts.load("<builtin>")
FB = fuente(FW + "seguibl.ttf", FW + "ariblk.ttf", FX + "Arial Black.ttf", FX + "Impact.ttf"); FM = fuente(FW + "consolab.ttf", FX + "Courier New Bold.ttf", FW + "courbd.ttf")
def T(s, size=1., m=None, par=None, ext=.10, font=None, align="CENTER", bev=.012, loc=(0, 0, 0)):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.font = font or FB; c.size = size; c.align_x = align; c.align_y = "CENTER"
    c.extrude = ext * size; c.bevel_depth = bev * size; c.offset = -bev * size * .9; c.bevel_resolution = 2; c.resolution_u = 6
    c.materials.append(m or mat(WHT, .35, .55)); o = link(bpy.data.objects.new("t", c), par); o.location = loc; return o
_w = {}
def width(s, size=1., font=None):
    """avance real del texto, midiendo entre dos barras"""
    font = font or FB; k = (s, font.name)
    if k not in _w:
        d = []
        for x in ("||", "|" + s + "|"):
            o = T(x, 1, font=font, ext=0, bev=0); bpy.context.view_layer.update(); d.append(o.dimensions.x); bpy.data.objects.remove(o)
        _w[k] = max(.01, d[1] - d[0])
    return _w[k] * size
def cabe(s, size, ancho, font=None): return min(size, ancho / max(.01, width(s, 1, font)))
def L(s, size, m, par=None, font=None, ext=.10, gap=0., align="CENTER"):
    """texto por letras: lista de (hueco, letra, número)"""
    x = -(width(s, size, font) + gap * (len(s) - 1)) / 2 if align == "CENTER" else 0; r = []
    for i, ch in enumerate(s):
        w = width(ch, size, font)
        if ch != " ": e = empty(par, (x + w / 2, 0, 0)); r.append((e, T(ch, size, m(i) if callable(m) else m, e, ext, font), i))
        x += w + gap
    return r
def rbox(w, h, r, d, m, par=None, bevel=.05, loc=(0, 0, 0)):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(13): a = math.radians(a0 + i * 7.5); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    n = len(pts); b = min(bevel, d / 2.2); k = lambda q: ((1 - 2 * b / w) * q[0], (1 - 2 * b / h) * q[1])
    v = [(*k(p), -d / 2) for p in pts] + [(*p, -d / 2 + b) for p in pts] + [(*p, d / 2 - b) for p in pts] + [(*k(p), d / 2) for p in pts]
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(3) for i in range(n)] + [list(range(n))[::-1], [3 * n + i for i in range(n)]]
    me = bpy.data.meshes.new("b"); me.from_pydata(v, [], f); me.materials.append(m)
    for p in me.polygons[:3 * n]: p.use_smooth = True
    o = link(bpy.data.objects.new("b", me), par); o.location = loc; return o
def prim(kind, m, par=None, loc=(0, 0, 0), **k):
    getattr(bpy.ops.mesh, "primitive_%s_add" % kind)(**k); o = bpy.context.object; o.data.materials.append(m); o.parent = par; o.location = loc
    for p in o.data.polygons: p.use_smooth = kind != "cube"
    return o
def anim(o, fn):
    """fn(t) -> x,y,z,rx,ry,rz(grados),escala   (lo que falte = 0,...,1)"""
    vals = []
    for i in range(N + 1): v = list(fn(i / FPS)); vals.append(tuple(round(q, 5) for q in v + [0, 0, 0, 0, 0, 0, 1][len(v):]))
    for i, v in enumerate(vals):
        if 0 < i < N and v == vals[i - 1] == vals[i + 1]: continue
        o.location = v[:3]; o.rotation_euler = [math.radians(q) for q in v[3:6]]; o.scale = [max(1e-4, v[6])] * 3
        for p in ("location", "rotation_euler", "scale"): o.keyframe_insert(p, frame=i + 1)
    return o
def flick(o, a, b=99):
    last = None
    for i in range(N + 1):
        h = not a <= i / FPS < b
        if h != last: o.hide_render = h; o.keyframe_insert("hide_render", frame=i + 1)
        last = h
    return o

# ---------- luz, cámara y decorado ----------
def light(loc, col, e, size=8):
    d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.color = col; d.size = size; o = link(bpy.data.objects.new("l", d)); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def decorado():
    cols = [C, C2, WHT]
    for i in range(26):
        x, y, z, r, vx, vy = random.uniform(-13, 13), random.uniform(-9, 9), random.uniform(-9, 7), random.uniform(.012, .04), random.uniform(-.3, .3), random.uniform(.1, .6)
        anim(prim("ico_sphere", mat(random.choice(cols), .4, 5.), radius=r, subdivisions=2), lambda t, x=x, y=y, z=z, vx=vx, vy=vy: (x + vx * t, y + vy * t, z))
    for i in range(10):
        sg = -1 if i % 2 else 1; x, y, z = sg * (random.uniform(3.6, 6.5) if V else random.uniform(7.2, 12)), random.uniform(-9, 9) if V else random.uniform(-6, 6), random.uniform(-9, -4); c = random.choice([C, C2, C2, WHT]); k = .7 if V else 1
        o = T(random.choice("/?!*+"), random.uniform(1.1, 2.1) * k, mat(c, .25, .25), ext=.16) if i % 3 else prim("torus", mat(c, .25, .25), major_radius=.7 * k, minor_radius=.22 * k)
        v, a, b = random.uniform(.5, 1.3), random.uniform(-90, 90), random.uniform(-90, 90); anim(o, lambda t, x=x, y=y, z=z, v=v, a=a, b=b: (x, y - 3 + v * t, z, a * t, b * t + 30, a * .5 * t))
def camera(fn=lambda t: (0, 0, 1, 2, 5 * math.sin(t * .8 - .8), 0), hit=()):
    """fn(t)-> x,y,distancia(1=normal),inclinación rx, giro ry, rz ; cada golpe de `hit` da un empujón"""
    rig = empty(); cam = link(bpy.data.objects.new("cam", bpy.data.cameras.new("cam")), rig); sc.camera = cam; ancho = 9 if V else 16; cam.data.sensor_fit = "HORIZONTAL"; cam.data.lens = 50
    D0 = ancho * 50 / 36 * (1.25 if V else 1); cam.data.lens *= 1.25 if V else 1; cam.data.dof.use_dof = True; cam.data.dof.focus_object = empty(rig); cam.data.dof.aperture_fstop = .16; g1 = .5 if V else 1
    def g(t):
        x, y, d, rx, ry, rz = fn(t); e = inn(t, DUR - .26, .26); i = 1 - out(t, 0, .5)
        h = sum(math.exp(-(t - q) * 6) * (t >= q) for q in hit); ro = sum((-1) ** j * math.exp(-(t - q) * 5) * (t >= q) for j, q in enumerate(hit))
        x += .10 * math.sin(t * 2.3) * g1; y += .07 * math.sin(t * 3.1) - (1.5 if V else 0); d *= (1 - .07 * h) * (1.09 if V else 1); rz += 2.4 * ro * g1; ry = ry * g1 + (3.5 * ro + 2 * math.sin(t * 1.1)) * g1
        return x, y, d * (1 + .45 * i) * (1 - .6 * e), rx + 10 * i, ry - 16 * i, rz + 8 * e
    anim(rig, lambda t: (*g(t)[:2], 0, *g(t)[3:])); anim(cam, lambda t: (0, 0, D0 * g(t)[2]))

# ---------- piezas ----------
def cascade(ls, t0, t1=99, step=.03, dy=-1.2, spin=70, k=1.6):
    step = min(step, .6 / max(1, len(ls)))
    for e, o, i in ls:
        a = t0 + i * step
        anim(o, lambda t, a=a, i=i: (0, dy * (1 - out(t, a, .45)) + 2.2 * inn(t, t1 + i * .012, .22), 0, -spin * (1 - out(t, a, .5)), 0, 0, back(t, a, .5, k) * (1 - inn(t, t1 + i * .012, .2)) if t > a else 0))
def linea(s, y, size, m, t0, t1=99, ext=.14, gap=.05, spin=70, x=0, z=.4, step=.03, ancho=None):
    s = s.strip()
    if not s: return size
    q = cabe(s, size, (ancho or MAXW) - gap * size * (len(s) - 1)); cascade(L(s, q, m, empty(None, (x, y, z)), ext=ext, gap=gap * q), t0, t1, step, spin=spin); return q
blanco, color = lambda: mat(WHT, .3, .9), lambda c=None: mat(c or C, .22, .4)
def keycap(s, col, k=1):
    e = empty(); q = empty(e); q.scale = (k,) * 3; rbox(4.7, 3.5, .55, .9, mat(INK, .22), q, .18, (0, 0, -.55)); c = empty(q); rbox(4.2, 3.0, .5, .9, mat(col, .3, .12), c, .22); T(s, cabe(s, 1.65, 3.5), blanco(), c, .05, loc=(0, 0, .47)); return e, c
def bar(s, col, t0, dur, par, size=.62, ancho=None):
    """barra negra brillante donde se escribe el texto; si empieza por / la orden va en color"""
    ancho = ancho or MAXW + .6; size = cabe(s, size, ancho - 1.4, FM); tw = width(s, size, FM); w = max(tw + 1.4, 4); n = max(1, len(s)); oc = len(s.split(" ")[0]) if s[:1] == "/" else 0
    rbox(w + .12, 1.62, .8, .5, mat(col, .3, 1.6), par, .08, (0, 0, -.1)); rbox(w, 1.5, .75, .6, mat(INK, .12, 0, .3, 1), par, .1); e = empty(par, (-tw / 2, -.02, .36)); ts = lambda i: t0 + dur * i / n
    for q, o, i in L(s, size, lambda i: mat(col, .3, 1.5) if i < oc else blanco(), e, FM, .03, align="LEFT"): anim(o, lambda t, a=ts(i): (0, 0, .5 * (1 - out(t, a, .2)), 0, 0, 0, back(t, a, .22) if t > a else 0))
    anim(rbox(.07, .8, .03, .06, mat(col, .3, 4), e, .01), lambda t: (tw * cl((t - t0) / dur) + .1, 0, 0, 0, 0, 0, 1 if t < t0 + dur or int(t * 3) % 2 else 0)); return w, lambda t: -tw / 2 + tw * cl((t - t0) / dur)
def stamp(s, size, col):
    size = cabe(s, size, MAXW * .7); w = width(s, size) + size; e = empty(); rbox(w + .25, size * 1.55 + .25, .25, .35, mat(col, .3, .9), e, loc=(0, 0, -.08)); rbox(w, size * 1.55, .2, .42, mat(INK, .3), e); T(s, size, mat(col, .3, 1.1), e, .05, loc=(0, 0, .25)); return e
def slam(o, a, x, y, z, rz): return anim(o, lambda t: (x, y, z + 14 * (1 - out(t, a, .2)), 0, 0, rz + 25 * (1 - out(t, a, .22)), 1 if t > a - .02 else 0))
def check(col, par=None, r=.9, bad=False):
    e = empty(par); prim("cylinder", mat(col, .25, .35), e, radius=r, depth=.3, vertices=64); k = r / .9
    for x, y, l, a in ([(-.27, -.13, .55, -45), (.15, .03, .98, 52)] if not bad else [(0, 0, 1.05, 45), (0, 0, 1.05, -45)]): rbox(l * k, .2 * k, .08, .16, mat(WHT, .3, .9), e, .03, (x * k, y * k, .2)).rotation_euler.z = math.radians(a)
    return e
def quien(s):
    a, _, b = s.partition(":"); return (a.strip(), b.strip()) if b.strip() else ("", s.strip())
tecleo = lambda s: max(.8, min(2.4, len(s) * .06))
def mochila():
    e = empty(); m, d = mat((.42, .12, .95), .5, .05), mat((.16, .04, .42), .5); g = mat(YEL, .25, .4)
    rbox(2.5, 3.0, .75, 1.3, m, e, .35); rbox(1.9, 1.25, .35, .6, d, e, .2, (0, -.65, .75)); rbox(2.3, 1.15, .5, .5, d, e, .2, (0, .9, .62)); rbox(.5, .32, .08, .14, g, e, loc=(0, .42, .95)); rbox(1.3, .09, .04, .08, g, e, .03, (0, -.3, 1.07)); prim("torus", d, e, (0, 1.6, 0), major_radius=.42, minor_radius=.1); return e
def movil():
    p = empty(); rbox(1.7, 3.3, .3, .26, mat((.03, .03, .05), .15), p); rbox(1.52, 3.08, .22, .03, mat(C2, .3, .9), p, .005, (0, 0, .13)); T("22:30", .45, mat(WHT, .3, 1), p, .01, loc=(0, .85, .18)); return p
def llaves():
    k = empty(); g = mat((1, .62, .12), .2, .1, .9); z = empty(k); z.scale = (1.7,) * 3; prim("torus", g, z, (0, .5, 0), major_radius=.4, minor_radius=.11); rbox(.18, 1.2, .05, .16, g, z, loc=(0, -.48, 0))
    for y in (-.75, -1.0): rbox(.34, .13, .03, .16, g, z, loc=(.2, y, 0))
    return k
def carnet(tit, datos, par):
    """tarjeta de 6.4 x 4 hecha con piezas; devuelve sus objetos"""
    osc = mat((.03, .015, .07), .5); fl = mat(C, .4, .2); r = [rbox(6.4, 4, .3, .16, mat((.86, .84, .92), .4, .15), par), rbox(6.4, .95, .28, .1, fl, par, .02, (0, 1.53, .06)), T(tit, cabe(tit, .42, 5.6), blanco(), par, .02, align="LEFT", loc=(-2.85, 1.52, .13))]
    r += [rbox(1.75, 2.25, .16, .05, mat((.52, .47, .66), .5), par, .01, (-2.05, -.55, .09)), prim("cylinder", fl, par, (-2.05, -.1, .13), radius=.4, depth=.06, vertices=48), rbox(1.3, .85, .4, .06, fl, par, .02, (-2.05, -1.14, .13))]
    for i, (a, b) in enumerate(datos): r += [T(a, .2, mat((.28, .22, .42), .5), par, .02, align="LEFT", loc=(-.8, .62 - i * .82, .1)), T(b, cabe(b, .4, 3.7), osc, par, .03, align="LEFT", loc=(-.8, .28 - i * .82, .1))]
    return r

# ---------- escenas ----------
def titular(a, b):
    linea(a, 1.15, 2.4, blanco(), .05, step=.04, spin=95, ext=.16); linea(b, -1.35, 2.7, color(), .4, step=.045, spin=95, ext=.18); camera(lambda t: (0, 0, 1 - .06 * out(t, 0, 2.5), 2, -8 + 5 * t, 0), (.2, .55))
def capitulo(num, name, sub):
    n = T(num, 6.4 if V else 7.2, mat((.10, .06, .22), .3, .25), None, .05); anim(n, lambda t: (-.6 + .3 * t, .7, -4, 0, -14 + 9 * t, 0, out(t, 0, .3))); linea(name, 0, 3.2, color(), .1, step=.05, spin=95, ext=.16, gap=0); linea(sub, -2.5, .72, blanco(), .4, step=.02, gap=.2)
    camera(lambda t: (0, 0, 1.02 - .06 * out(t, 0, 2.5), 2, -8 + 5 * t, 0), (.15,))
def contador(num, pal):
    k = 1; c = empty(); anim(c, lambda t: (0, .85, 0, 0, -30 * (1 - out(t, .05, .7)) + 6 * math.sin(t * 2), 0, k * back(t, 0, .5, 1.1))); prim("torus", mat((.05, .03, .1), .2), c, major_radius=2.6, minor_radius=.2, major_segments=96)
    for i in range(60):
        a = math.radians(90 - i * 6); x, y = 2.6 * math.cos(a), 2.6 * math.sin(a); anim(rbox(.12, .42, .05, .16, mat(C, .3, 2.2), c, .02), lambda t, i=i, x=x, y=y, rz=math.degrees(a) - 90: (x, y, .25, 0, 0, rz, back(t, .2 + i * .025, .2)))
    d = "".join(q for q in num if q.isdigit()); tope = int(d) if d and len(d) < 9 else 0; m = 13
    pasos = [num] if not tope else [num.replace(d, str(round(tope * (i + 1) / m)), 1) for i in range(m)]; z = cabe(num, 2.3, 3.7); q = 1.55 / len(pasos)
    for i, s in enumerate(pasos): flick(T(s, z, mat(WHT, .3, .8), c, .12), .15 + i * q, .15 + (i + 1) * q if i < len(pasos) - 1 else 99)
    linea(pal, -2.55, .95, color(), .5, gap=.12); camera(lambda t: (0, 0, 1.04 - .07 * io(t, .2, 1.8), 2, 4 - 8 * io(t, 0, 1.8), 0), (.05, 1.7))
def teclas(tit, a, b):
    linea(tit, 4.1 if V else 3.1, 1.0, blanco(), .0)
    for sg, s, col, t0, tp, tr, bad in ((-1, a, C, .3, 1.2, 1.35, True), (1, b, C2, .45, 2.0, 2.15, False)):
        x, y = (0, .95 if sg < 0 else -2.6) if V else (sg * 3.1, .3); e, c = keycap(s, col, .82 if V else 1)
        anim(e, lambda t, sg=sg, t0=t0, x=x, y=y: (x - (.6 if V else 0), y + .1 * math.sin(t * 2 + sg) - 8 * (1 - back(t, t0, .65, 1.2)), 0, -34 + 14 * out(t, 1.4, .6), sg * (12 + 2 * math.sin(t * 1.5)) * (.4 if V else 1) + 180 * (1 - out(t, t0, .8)), 0, 1 if t > t0 else 0))
        anim(c, lambda t, tp=tp: (0, 0, .28 - .42 * math.exp(-((t - tp - .08) / .07) ** 2)))
        X, Y = (2.7, y - .3) if V else (x, -2.35); anim(check(RED if bad else GRN, None, .85, bad), lambda t, tr=tr, X=X, Y=Y: (X, Y, 1.6, 0, 360 * (1 - out(t, tr, .7)), 0, back(t, tr, .45, 2.4) if t > tr else 0))
    camera(lambda t: (0, 0, 1.03 - .08 * io(t, .8, 1.6), 3 * math.sin(t * .8), 7 * math.sin(t * .9 - .6), 0), (.4, 1.3, 2.1))
def chat(tit, msg):
    linea(tit, 2.0, 1.5, color(), .05, spin=95); d = tecleo(msg); b = empty(); w, cur = bar(msg, C, .75, d, b, .72); anim(b, lambda t: (0, -.75, .4 - 10 * (1 - out(t, .3, .6)), -30 * (1 - out(t, .3, .7)), 0, 0, 1 if t > .3 else 0))
    zo = lambda t: 0 if V else io(t, .4, .5) * (1 - io(t, .75 + d * .7, .6))      # primer plano siguiendo lo que se escribe
    camera(lambda t: ((cur(t) * .85 + .8) * zo(t), -.7 * zo(t), 1 - .42 * zo(t), 2 - 5 * zo(t), 4 * math.sin(t - .5) + 12 * zo(t), -3 * zo(t)), (.35,))
def dialogo(*F):
    F = [f for f in F if f.strip()] or ["..."]; col = [C, C2, GRN if GRN != C else YEL]; paso = 2.45 if len(F) > 2 else 2.7; a = .1; hit = []
    for i, f in enumerate(F):
        q, msg = quien(f); d = tecleo(msg) * .75; e = empty(); y = (len(F) - 1) / 2 * paso - i * paso; w, _ = bar(msg, col[i], a + .45, d, e, .58, 8.2 if V else 11); sg = 1 if i % 2 else -1
        if q: T(q.upper(), .36, mat(col[i], .3, 1.2), e, .04, align="LEFT", loc=(-w / 2 + .3, 1.12, .2))
        x = 0 if V else sg * max(0, min(2.4, 7.2 - w / 2)); anim(e, lambda t, x=x, y=y, sg=sg, a=a, i=i: (x + sg * 13 * (1 - out(t, a, .6)), y + .05 * math.sin(t * 2 + i), .3, 0, sg * -60 * (1 - out(t, a, .7)) - sg * 4 * (not V), 0, 1 if t > a else 0)); hit.append(a + .1); a += .55 + d
    camera(lambda t: (0, 0, 1.04 - .04 * io(t, .5, 2), 2 * math.sin(t), 6 * math.sin(t * .75 - .8), 0), hit)
def prohibido(a, b, msg, se):
    linea(a, 2.75, 1.5, blanco(), .05); linea(b, 1.15, 1.5, color(), .45); d = tecleo(msg); q = empty(); w, _ = bar(msg, C, 1.1, d, q); s = 1.25 + d
    anim(q, lambda t: (shake(t, s, .3), -1.0, .4 - 10 * (1 - out(t, .75, .55)) - 1.3 * out(t, s, .2) * (t > s), -30 * (1 - out(t, .75, .65)), 0, -3 * (t > s), 1 if t > .75 else 0))
    if se: slam(stamp(se, 1.15, C), s, 0 if V else 2.6, -2.5 if V else -1.4, 2.6, 7)
    camera(lambda t: (shake(t, s, .35), shake(t, s + .02, .25), 1.02 - .05 * io(t, 0, 3), 2 * math.sin(t * .8), 6 * math.sin(t * .7 - .6), shake(t, s, 1.5)), (.1, .5, s))
def bien(a, msg, fin):
    linea(a, 2.4, 2.0, color(), .05, spin=95); d = tecleo(msg); q = empty(); bar(msg, C, .65, d, q, .72); anim(q, lambda t: (0, .1, .4 - 10 * (1 - out(t, .3, .55)), -30 * (1 - out(t, .3, .65)), 0, 0, 1 if t > .3 else 0)); s = .8 + d
    if fin: z = cabe(fin, .95, MAXW - 2.2); an = width(fin, z); cascade(L(fin, z, blanco(), empty(None, (.9, -2.1, .3)), ext=.14), s, step=.022); anim(check(C, None, .72), lambda t: (-an / 2 - .35, -2.1, .8, 0, 400 * (1 - out(t, s, .8)), 0, back(t, s, .5, 2.2) if t > s else 0))
    camera(lambda t: (0, 0, 1.03 - .06 * io(t, .3, 3), 2 * math.sin(t * .8), 6 * math.sin(t * .7 - .6), 0), (.1, s))
def dni(tit, nom, ciu, num, roto):
    k = .95 if V else 1.35; tr = 1.55; e = empty(); piezas = carnet(tit, [(a, b) for a, b in (("NOMBRE", nom), ("CIUDAD", ciu), ("NÚMERO", num)) if b], e); y0 = .75
    base = lambda t: (0, y0 + 7 * (1 - back(t, .05, .6, 1.1)), .6, 11, -12 + 340 * (1 - out(t, .05, .95)) + 6 * math.sin(t * 2), -4, k); anim(e, base)
    if roto:
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); no = Vector((1, .28, 0)); mit = {}
        for sg in (-1, 1): mit[sg] = empty(e); anim(mit[sg], lambda t, sg=sg: (sg * .5 * back(t, tr, .4, 2.5), -.18 * back(t, tr, .4) * (sg > 0), .3 * sg * out(t, tr, .4), 0, 0, -sg * 9 * back(t, tr, .45, 2.2)))
        for o in piezas:
            loc = o.location.copy()
            for sg in (-1, 1):
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bm = bmesh.new(); bm.from_mesh(me); g = bm.verts[:] + bm.edges[:] + bm.faces[:]; bmesh.ops.bisect_plane(bm, geom=g, plane_co=Vector((.1, 0, 0)) - loc, plane_no=no, clear_inner=sg > 0, clear_outer=sg < 0)
                n = len(bm.verts); bm.to_mesh(me); bm.free()
                if n: q = link(bpy.data.objects.new("m", me), mit[sg]); q.location = loc
            bpy.data.objects.remove(o)
        for i in range(26):
            an, v, r = random.uniform(0, 6.28), random.uniform(1.5, 5.5), random.uniform(.05, .16)
            anim(rbox(r * 2, r * 1.6, .02, .03, mat(WHT, .4, .3), None, .005), lambda t, an=an, v=v: (lambda u: (v * u * math.cos(an), y0 + v * u * math.sin(an) - 3 * u * u, 1.8 + 2 * u, 400 * u, 300 * u * v, 0, 1 - cl(u / 1.2) if u > 0 else 0))(t - tr))
    camera(lambda t: (shake(t, tr, .2) * roto, 0, 1.02 - .07 * io(t, .3, 2), 2, 5 * math.sin(t * .8 - .5), 0), (.1, tr) if roto else (.1,))
def objeto(tit, que, pie):
    linea(tit, 3.1, 1.3, color(), .0); q = que.lower(); o = movil() if "m" == q[:1] and "vil" in q else llaves() if "llave" in q else mochila()
    anim(o, lambda t: (0, .1 + .15 * math.sin(t * 2.2), 0, 8, -24 + 14 * math.sin(t * 1.3) + 360 * (1 - out(t, .2, .9)), 4 * math.sin(t * 2.5), 1.25 * back(t, .2, .55, 1.6))); linea(pie, -2.75, .75, blanco(), .7, step=.02); camera(hit=(.3,))
def lista(*F):
    F = [f for f in F if f.strip()] or ["..."]; col = [C, C2, GRN if GRN != C else YEL]; w = 8.3 if V else 12.4; dy = 2.3; P = [quien(f) for f in F]; az = min(cabe(a, .95, w * .27) for a, _ in P if a) if any(a for a, _ in P) else 0; hit = []
    aw = max([width(a, az) for a, _ in P if a] or [0]); x1 = -w / 2 + .45 + (aw + .45 if aw else 0); bz = min(cabe(b, .56, w / 2 - 1.55 - x1) for _, b in P)
    for i, (a, b) in enumerate(P):
        e = empty(); c = col[i]; rbox(w + .15, 1.92, .5, .4, mat(c, .3, 1.3), e, loc=(0, 0, -.06)); rbox(w, 1.77, .45, .46, mat(INK, .15, 0, .3, 1), e, .1); t0 = .05 + i * .6; y = (len(F) - 1) / 2 * dy - i * dy
        if a: T(a, az, mat(c, .25, .6), e, .08, align="LEFT", loc=(-w / 2 + .45, 0, .28))
        T(b, bz, blanco(), e, .03, align="LEFT", loc=(x1, 0, .26)); anim(check(c, e, .5), lambda t, t0=t0: (w / 2 - .8, 0, .4, 0, 360 * (1 - out(t, t0 + .3, .6)), 0, back(t, t0 + .3, .4, 2.4) if t > t0 + .3 else 0)); anim(e, lambda t, t0=t0, y=y: (0, y, 0, 95 * (1 - out(t, t0, .55)), 0, 0, 1 if t > t0 else 0)); hit.append(t0 + .1)
    camera(lambda t: (0, .1, 1.05 - .05 * out(t, 0, 3), 3, -6 + 3 * t, 0), hit)
def suscribete(a, m, b):
    linea(a, 3.2, 1.05, blanco(), -.05); z = cabe(m, 3.0, MAXW) if m else 1
    if m: anim(T(m, z, color(), ext=.18), lambda t: (0, 1.25, .6, 0, 360 * (1 - out(t, .35, .9)) + 9 * math.sin(t * 2), 0, back(t, .35, .5, 2) if t > .35 else 0))
    linea(b, -.7, 1.05, blanco(), .7); k = 2.1
    for s, col, a0, a1 in (("SUSCRÍBETE", RED, 1.2, k + .02), ("SUSCRITO", (.07, .05, .13), k + .02, 99)):
        c = empty(); rbox(6.2, 1.5, .7, .6, mat(col, .22, .3), c, .16); T(s, .74, blanco(), c, .04, loc=(0, 0, .32)); anim(c, lambda t, a0=a0, a1=a1: (0, -2.4, .9 - .45 * math.exp(-((t - k) / .07) ** 2), -90 * (1 - out(t, 1.2, .4)), 0, 0, 1 if a0 < t < a1 else 0))
    me = bpy.data.curves.new("c", "CURVE"); me.dimensions = "2D"; me.fill_mode = "BOTH"; me.extrude = .12; me.bevel_depth = .03; sp = me.splines.new("POLY"); P = [(0, 0), (0, -1.24), (.3, -.96), (.52, -1.44), (.74, -1.34), (.54, -.88), (.94, -.88)]; sp.points.add(len(P) - 1); sp.use_cyclic_u = True
    for q, p in zip(sp.points, P): q.co = (*p, 0, 1)
    me.materials.append(mat(WHT, .3, .7)); anim(link(bpy.data.objects.new("c", me)), lambda t: (2.0 + 6 * (1 - out(t, 1.4, .5)), -2.4 - 3 * (1 - out(t, 1.4, .5)), 1.9 - .35 * math.exp(-((t - k) / .06) ** 2), 0, -15, 8, 1 if t > 1.4 else 0))
    camera(lambda t: (0, 0, 1.02 - .05 * out(t, 0, 3), 2, -7 + 3 * t, 0), (.4, k))
def cierre(a, b):
    n = len(a.rstrip("0123456789")); linea(a, .75, 2.0, (lambda i: mat(C if i >= n else WHT, .22, .5)) if n < len(a) else color(), .05, step=.035, spin=95, ext=.17); linea(b, -1.25, .75, mat(C2, .3, 1.6), .6, gap=.16, step=.02); camera(lambda t: (0, 0, 1.04 - .08 * io(t, 0, 2.5), 2, 4 - 6 * io(t, 0, 2.5), 0), (.1,))

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bgn = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bgn.inputs[0].default_value = (.35, .28, .6, 1); bgn.inputs[1].default_value = .35
light((-8, 9, 13), (1, .95, .9), 2600); light((11, 2, 9), (.55, .35, 1), 2200, 6); light((0, -10, 8), (.9, .5, .8), 700); light((0, 9, -5), (1, 1, 1), 1500, 10)
dict(titular=titular, capitulo=capitulo, contador=contador, teclas=teclas, chat=chat, dialogo=dialogo, prohibido=prohibido, bien=bien, dni=lambda *a: dni(*a, False), dni_roto=lambda *a: dni(*a, True), objeto=objeto, lista=lista, suscribete=suscribete, cierre=cierre)[NAME](*CA); decorado()

for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = e; break
    except TypeError: pass
for k, v in (("taa_render_samples", 16), ("motion_blur_steps", 1)):
    try: setattr(sc.eevee, k, v)
    except AttributeError: pass
r = sc.render; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.film_transparent = True; r.resolution_x = W; r.resolution_y = H; r.fps = FPS; sc.view_settings.view_transform = "Standard"
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 5; sc.frame_start = 1; sc.frame_end = N; r.filepath = os.path.join(OUT, "f_")
if J.get("solo"):
    for t in J["solo"]: sc.frame_set(int(t * FPS) + 1); r.filepath = os.path.join(OUT, f"{NAME}_{t:.1f}"); bpy.ops.render.render(write_still=True)
else: bpy.ops.render.render(animation=True)
