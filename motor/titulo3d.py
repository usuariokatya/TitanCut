"""Rótulo 3D animado con fondo transparente. Lo ejecuta Blender:
blender -b --factory-startup --python titulo3d.py -- "TEXTO" color carpeta ancho alto fotogramas fps"""
import bpy, math, os, random, sys
TXT, COL, OUT, W, H, N, FPS = sys.argv[sys.argv.index("--") + 1:]
W, H, N, FPS = int(W), int(H), int(N), int(FPS); random.seed(len(TXT) * 7)
C = dict(rojo=(1, .012, .022), verde=(.02, .75, .28), amarillo=(1, .6, .02), morado=(.36, .13, 1), blanco=(1, 1, 1))[COL]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
cl = lambda v: max(0., min(1., v))
def mat(c, emi=.35):
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); I = b.inputs
    I["Base Color"].default_value = (*c, 1); I["Roughness"].default_value = .28; I["Emission Color"].default_value = (*c, 1); I["Emission Strength"].default_value = emi
    if "Coat Weight" in I: I["Coat Weight"].default_value = .6
    return m
font = None
FW, FM = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts"), "/System/Library/Fonts/Supplemental"
for p in (FW + "/seguibl.ttf", FW + "/ariblk.ttf", FW + "/impact.ttf", FM + "/Arial Black.ttf", FM + "/Impact.ttf"):
    if os.path.exists(p): font = bpy.data.fonts.load(p); break
def letra(s, m, size=1.):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .11 * size; c.bevel_depth = .014 * size; c.offset = -.012 * size
    if font: c.font = font
    c.materials.append(m); o = bpy.data.objects.new("t", c); sc.collection.objects.link(o); return o
def ancho(s):
    o = letra(s, None); bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
AW = 16 * min(1, W / H * 9 / 16) if W >= H else 9 * W / H      # unidades visibles a lo ancho
if H > W and "|" not in TXT and len(TXT) > 9: TXT = TXT.replace(" ", "|")
L = [l.strip() for l in TXT.upper().split("|") if l.strip()]; M = [mat((1, 1, 1), .3), mat(C)]
esc = min(2.3 if W >= H else 1.7, AW * .84 / max(ancho(l) for l in L)); piezas = []
barra = ancho("||")
for k, l in enumerate(L):
    m = M[1] if k == len(L) - 1 else M[0]; an = [ancho("|" + ch + "|") - barra for ch in l]; x = -sum(an) / 2; y = ((len(L) - 1) / 2 - k) * 1.08 * esc
    for ch, a in zip(l, an):
        if ch != " ": piezas.append((letra(ch, m, esc), (x + a / 2) * esc, y, len(piezas)))
        x += a
deco = []
for i in range(14):
    x = random.uniform(-.5, .5) * AW; y = random.uniform(-.5, .5) * AW * H / W
    if abs(y) < esc * len(L) * .7 + .5 and abs(x) < AW * .47: continue
    (bpy.ops.mesh.primitive_torus_add if i % 2 else bpy.ops.mesh.primitive_cube_add)(**(dict(major_radius=.28, minor_radius=.1) if i % 2 else dict(size=.34)))
    o = bpy.context.object; o.data.materials.append(M[i % 3 == 0] if i % 3 else mat((.36, .13, 1))); deco.append((o, x, y, random.uniform(-1, 1), random.uniform(40, 120)))
def back(u, d=.5):
    p = cl(u / d) - 1; return 1 + 2.7 * p ** 3 + 1.7 * p ** 2 if u > 0 else 0
D = N / FPS
for f in range(N + 1):
    t = f / FPS; sal = cl((t - D + .3) / .3) ** 3
    for o, x, y, i in piezas:
        u = t - .05 - i * min(.045, .5 / len(piezas)); e = back(u) * (1 - sal)
        o.location = (x, y, -3 * (1 - cl(u / .4)) ** 3 + .06 * math.sin(t * 2.4 + i * .5)); o.scale = (max(.001, e),) * 3; o.rotation_euler = (math.radians(-70 * (1 - cl(u / .5)) ** 3), math.radians(7 * math.sin(t * 1.5) + 60 * (1 - cl(u / .6)) ** 3), 0)
        for q in ("location", "scale", "rotation_euler"): o.keyframe_insert(q, frame=f)
    for o, x, y, z, v in deco:
        e = back(t - .1 - abs(z) * .3) * (1 - sal); o.location = (x, y + .15 * math.sin(t * 1.3 + v), z); o.scale = (max(.001, e),) * 3; o.rotation_euler = (math.radians(v * t + v), math.radians(v * .7 * t), 0)
        for q in ("location", "scale", "rotation_euler"): o.keyframe_insert(q, frame=f)
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); co.location = (0, 0, 20); cam.sensor_fit = "HORIZONTAL"; cam.angle = 2 * math.atan(AW / 2 / 20); sc.camera = co
for p, e, tam in (((-6, 7, 9), 900, 5), ((7, -3, 8), 350, 6), ((0, 8, -4), 500, 6)):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = tam; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = p
    from mathutils import Vector
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = e; break
    except TypeError: pass
try: sc.eevee.taa_render_samples = 16
except AttributeError: pass
sc.view_settings.view_transform = "Standard"; r = sc.render; r.film_transparent = True; r.resolution_x = W; r.resolution_y = H; r.fps = FPS; r.use_motion_blur = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 5; sc.frame_start = 0; sc.frame_end = N - 1; r.filepath = os.path.join(OUT, "f_"); bpy.ops.render.render(animation=True)
