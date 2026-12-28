"""Dibujo 3D de la pantalla de inicio (claqueta y tijeras). blender -b --factory-startup --python marca/generar_inicio.py -- marca/inicio.png"""
import bpy, math, sys
from mathutils import Vector
SAL = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection


def mat(n, c, rug=.35, metal=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rug; b.inputs["Metallic"].default_value = metal; return m


NEGRO, BLANCO, ROJO, ACERO, GRIS = mat("n", (.022, .022, .03)), mat("b", (.85, .85, .88)), mat("r", (.72, .008, .025), .28), mat("a", (.62, .64, .7), .22, 1), mat("g", (.06, .06, .075))


def placa(pts, grosor, m, padre, y=0, bisel=.03):
    """Polígono en el plano XZ con grosor y cantos redondeados."""
    me = bpy.data.meshes.new("p"); n = len(pts); g = grosor / 2
    me.from_pydata([(x, -g, z) for x, z in pts] + [(x, g, z) for x, z in pts], [], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[i, i + n, (i + 1) % n + n, (i + 1) % n] for i in range(n)])
    me.update(); o = bpy.data.objects.new("p", me); C.objects.link(o); o.data.materials.append(m); o.location.y = y; o.parent = padre
    if bisel: b = o.modifiers.new("b", "BEVEL"); b.width = bisel; b.segments = 4; b.limit_method = "ANGLE"
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o


def vacio(loc, rot, padre=None): o = bpy.data.objects.new("v", None); C.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.parent = padre; return o


def redondo(w, h, r, k=8):
    return [(sx * (w / 2 - r) + r * math.cos(a), sz * (h / 2 - r) + r * math.sin(a)) for sx, sz, ini in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (math.radians(ini + 90 * i / k) for i in range(k + 1))]


cl = vacio((-1.15, 0, -.1), (0, 6, -20))
placa(redondo(3.3, 2.15, .16), .3, NEGRO, cl)
placa([(-.32, -.42), (.48, 0), (-.32, .42)], .16, ROJO, cl, -.2, .06)


def barra(padre, x0, z0, signo):
    placa([(x0, z0), (x0 + 3.3, z0), (x0 + 3.3, z0 + .46), (x0, z0 + .46)], .34, GRIS, padre, 0, .05)
    for i in range(5):
        a = x0 + .12 + i * .66; d = .24 * signo; b = [(a + max(0, -d), z0 + .03), (a + .3 + max(0, -d), z0 + .03), (a + .3 + max(0, d), z0 + .43), (a + max(0, d), z0 + .43)]
        placa(b, .37, BLANCO, padre, 0, .012)


barra(cl, -1.65, 1.13, 1); br = vacio((-1.65, 0, 1.68), (0, -17, 0), cl); barra(br, 0, 0, -1)
for x, z in ((-1.5, 1.36), (-1.5, 1.86)):
    bpy.ops.mesh.primitive_cylinder_add(radius=.09, depth=.5, rotation=(math.pi / 2, 0, 0), location=(x, 0, z)); o = bpy.context.object; o.data.materials.append(ACERO); o.parent = cl

tj = vacio((2.0, -.9, .1), (0, 9, 14))
for lado in (1, -1):
    h = vacio((0, lado * .06, 0), (0, lado * 19, 0), tj)
    placa([(-.15 * lado, -.25), (.17 * lado, -.25), (.19 * lado, .5), (.02 * lado, 2.25), (-.1 * lado, 1.9)], .09, ACERO, h, 0, .02)
    placa([(-.13, -.75), (.13, -.75), (.16, -.12), (-.16, -.12)], .2, ROJO, h, 0, .05)
    bpy.ops.mesh.primitive_torus_add(major_radius=.47, minor_radius=.135, major_segments=72, minor_segments=24, rotation=(math.pi / 2, 0, 0), location=(-lado * .1, 0, -1.18)); o = bpy.context.object; o.scale = (.86, 1.12, 1); o.data.materials.append(ROJO); o.parent = h; bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.13, depth=.36, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(ACERO); o.parent = tj


def luz(loc, e, tam, col=(1, 1, 1)):
    d = bpy.data.lights.new("l", "AREA"); d.energy = e; d.size = tam; d.color = col; o = bpy.data.objects.new("l", d); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()


luz((-4, -6, 6), 900, 4); luz((5, -5, 2), 350, 3, (1, .82, .84)); luz((3, 5, 4), 900, 3, (1, .25, .3)); luz((-5, 4, 1), 500, 3, (.6, .5, 1))
S.world = bpy.data.worlds.new("w"); S.world.use_nodes = True; S.world.node_tree.nodes["Background"].inputs[0].default_value = (.25, .25, .32, 1); S.world.node_tree.nodes["Background"].inputs[1].default_value = .5
c = bpy.data.cameras.new("c"); c.lens = 70; k = bpy.data.objects.new("c", c); C.objects.link(k); k.location = (0, -15.5, 1.2); k.rotation_euler = (Vector((.1, 0, .32)) - k.location).to_track_quat("-Z", "Y").to_euler(); S.camera = k
S.render.engine = "BLENDER_EEVEE"; S.render.film_transparent = True; S.render.resolution_x, S.render.resolution_y = 1040, 680; S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; import os; S.render.filepath = os.path.abspath(SAL); bpy.ops.render.render(write_still=True)
