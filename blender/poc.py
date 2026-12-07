"""Prova de conceito 3D (07/12): cena low-poly (casas, arvores, boneco com capacete) + camera em movimento, render EEVEE no servidor.
Uso: xvfb-run -a blender -b -P blender/poc.py -- <saida_dir> [frames]"""
import bpy, math, random, sys, time, os
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; N = int(argv[1]) if len(argv) > 1 else 72
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, N
sc.eevee.taa_render_samples = 12
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"

def mat(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m
M = {k: mat(k, v) for k, v in dict(grass=(0.25, 0.65, 0.2), wall1=(0.95, 0.85, 0.55), wall2=(0.45, 0.8, 0.75), roof=(0.85, 0.3, 0.15),
     trunk=(0.35, 0.2, 0.1), leaf=(0.15, 0.55, 0.15), skin=(0.55, 0.33, 0.2), vest=(0.95, 0.8, 0.1), hat=(1.0, 0.45, 0.05),
     road=(0.25, 0.25, 0.28), door=(0.4, 0.22, 0.1), glass=(0.6, 0.85, 1.0), pants=(0.1, 0.55, 0.5)).items()}

def put(obj, m):
    obj.data.materials.append(M[m]); return obj
def cube(loc, sc_, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = sc_; return put(o, m)
def cyl(loc, r, h, m, v=8, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); return put(bpy.context.object, m)
def ball(loc, r, m, sub=2, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.scale = scale; return put(o, m)

# chao e rua
cube((0, 0, -0.25), (40, 40, 0.25), "grass")
cube((0, -3.2, -0.02), (40, 1.6, 0.03), "road")
# casas
def casa(x, y, wall):
    cube((x, y, 1.0), (1.6, 1.4, 1.0), wall)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.5, radius2=0.1, depth=1.3, location=(x, y, 2.6), rotation=(0, 0, math.radians(45))); put(bpy.context.object, "roof")
    cube((x, y - 1.41, 0.7), (0.35, 0.03, 0.7), "door"); cube((x + 0.9, y - 1.41, 1.2), (0.3, 0.03, 0.3), "glass")
for i, x in enumerate([-7, -2.5, 3, 8, 13]):
    casa(x, 3.5, "wall1" if i % 2 else "wall2")
# arvores
for k in range(22):
    x, y = random.uniform(-12, 16), random.choice([random.uniform(-9, -5.5), random.uniform(7, 13)])
    cyl((x, y, 0.5), 0.15, 1.0, "trunk", 6); ball((x, y, 1.7), random.uniform(0.7, 1.0), "leaf", 1)

# boneco
g = bpy.data.objects.new("boneco", None); bpy.context.collection.objects.link(g)
def filho(o, loc=None):
    o.parent = g
    if loc: o.location = loc
    return o
filho(cyl((0, 0, 0.9), 0.22, 0.6, "vest", 10)); filho(ball((0, 0, 1.45), 0.26, "skin", 2))
chap = ball((0, 0, 1.58), 0.28, "hat", 2, (1, 1, 0.6)); filho(chap)
for sx in (-0.12, 0.12):
    filho(cyl((sx, 0, 0.3), 0.09, 0.6, "pants", 8))
braco = cyl((0.33, 0, 0.95), 0.07, 0.5, "skin", 8); filho(braco)
braco2 = cyl((-0.33, 0, 0.95), 0.07, 0.5, "skin", 8); filho(braco2)
for f in range(1, N + 1):
    t = (f - 1) / (N - 1)
    g.location = (-3 + 6 * t, -1.2, 0.05 * abs(math.sin(f * 0.6))); g.rotation_euler = (0, 0, math.radians(-90 + 25 * math.sin(f * 0.1)))
    g.keyframe_insert("location", frame=f); g.keyframe_insert("rotation_euler", frame=f)
    braco.rotation_euler = (0, math.radians(30 * math.sin(f * 0.6)), 0); braco.keyframe_insert("rotation_euler", frame=f)
    braco2.rotation_euler = (0, math.radians(-30 * math.sin(f * 0.6)), 0); braco2.keyframe_insert("rotation_euler", frame=f)
# camera
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 28
for f in (1, N):
    t = (f - 1) / (N - 1)
    cam.location = (-5 + 5 * t, -8 + 2 * t, 3.2 - 0.8 * t)
    cam.rotation_euler = (math.radians(72 + 8 * t), 0, math.radians(-30 + 22 * t))
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
# luz e ceu
bpy.ops.object.light_add(type="SUN", location=(5, -5, 10)); s = bpy.context.object; s.data.energy = 4; s.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.45, 0.7, 1.0, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.2

os.makedirs(OUT, exist_ok=True)
sc.render.filepath = os.path.join(OUT, "f_")
t0 = time.time()
for f in range(1, N + 1):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"f_{f:04d}.png"); bpy.ops.render.render(write_still=True)
    if f in (1, 2, 10): print(f"frame {f}: {time.time() - t0:.1f}s acumulado", flush=True)
print(f"TOTAL {N} frames em {time.time() - t0:.1f}s = {(time.time() - t0) / N:.2f}s/frame", flush=True)
