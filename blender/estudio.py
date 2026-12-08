"""Estudio 3D v1 (07/12): luz suave, contorno de desenho (Freestyle), boneco original com rosto e passos, terra em corte com casa.
Uso: xvfb-run -a blender -b -P blender/estudio.py -- <saida_dir> [frames]"""
import bpy, math, random, sys, time, os
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; N = int(argv[1]) if len(argv) > 1 else 240
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, N
sc.eevee.taa_render_samples = 10
sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = -0.4
sc.render.use_freestyle = False

def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m
C = dict(grass=(0.2, 0.55, 0.15), soil1=(0.5, 0.32, 0.16), soil2=(0.38, 0.22, 0.1), rock=(0.5, 0.5, 0.55), wall=(0.4, 0.75, 0.7), roof=(0.8, 0.28, 0.12),
         trunk=(0.35, 0.2, 0.1), leaf=(0.12, 0.45, 0.12), skin=(0.6, 0.38, 0.22), vest=(0.95, 0.78, 0.1), hat=(1.0, 0.42, 0.05), pants=(0.1, 0.5, 0.55),
         shoe=(0.15, 0.1, 0.08), door=(0.4, 0.22, 0.1), glass=(0.6, 0.85, 1.0), white=(1, 1, 1), black=(0.02, 0.02, 0.02), mouth=(0.25, 0.02, 0.03), sky=(0.5, 0.75, 1))
M = {k: mat(k, v) for k, v in C.items()}
def put(o, m): o.data.materials.append(M[m]); return o
def cube(loc, s, m): bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = s; return put(o, m)
def cyl(loc, r, h, m, v=10): bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc); return put(bpy.context.object, m)
def ball(loc, r, m, sub=2, s=(1, 1, 1)): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.scale = s; return put(o, m)
def smooth(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth(); return o

# --- terra em corte: topo em z=0, camada visivel pela frente (-Y)
cube((0, 0, -0.1), (9, 3, 0.1), "grass")                     # topo com grama
cube((0, 0, -0.7), (9, 3, 0.5), "soil1")                      # terra fofa
cube((0, 0, -2.1), (9, 3, 0.9), "soil2")                      # terra firme
cube((0, 0, -3.4), (9, 3, 0.4), "rock")                       # rocha
for k in range(26):
    ball((random.uniform(-8, 8), -2.9, random.uniform(-3.6, -0.5)), random.uniform(0.15, 0.4), "rock", 1, (1, 0.4, 0.8))
cube((0, 6, -0.25), (40, 14, 0.1), "grass")                   # chao atras
# casa em cima
cube((4, 0.5, 1.0), (1.7, 1.4, 1.0), "wall")
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.6, radius2=0.1, depth=1.4, location=(4, 0.5, 2.7), rotation=(0, 0, math.radians(45))); put(bpy.context.object, "roof")
cube((4, -0.92, 0.7), (0.35, 0.04, 0.7), "door"); cube((5, -0.92, 1.3), (0.3, 0.04, 0.3), "glass")
for x, y in [(-6.5, 0.8), (-4.8, 1.8), (7.5, 1.5), (-8.5, -0.3)]:
    cyl((x, y, 0.55), 0.14, 1.1, "trunk", 7); smooth(ball((x, y, 1.8), 0.8, "leaf", 2))

# --- boneco original: pivos nos quadris/ombros para andar e gesticular
root = bpy.data.objects.new("boneco", None); bpy.context.collection.objects.link(root)
def pivo(nome, loc):
    p = bpy.data.objects.new(nome, None); bpy.context.collection.objects.link(p); p.parent = root; p.location = loc; return p
def filho(o, pai): o.parent = pai; return o
cyl((0, 0, 0.95), 0.24, 0.55, "vest", 12).parent = root
head = smooth(ball((0, 0, 1.55), 0.3, "skin", 3)); head.parent = root
for sx in (-1, 1):
    olho = ball((sx * 0.11, 0.25, 1.6), 0.075, "white", 2); olho.parent = root
    pup = ball((sx * 0.11, 0.31, 1.6), 0.038, "black", 1); pup.parent = root
boca = ball((0, 0.28, 1.46), 0.07, "mouth", 2, (1.3, 0.35, 0.6)); boca.parent = root
smooth(ball((0, 0, 1.72), 0.32, "hat", 3, (1, 1, 0.62))).parent = root
brim = cyl((0, 0.05, 1.68), 0.38, 0.04, "hat", 16); brim.parent = root
perna = {}; braco = {}
for sx in (-1, 1):
    h = pivo(f"hip{sx}", (sx * 0.12, 0, 0.62)); cyl((0, 0, -0.28), 0.09, 0.56, "pants", 8).parent = h; cube((0, 0.05, -0.58), (0.1, 0.16, 0.06), "shoe").parent = h; perna[sx] = h
    s = pivo(f"sho{sx}", (sx * 0.31, 0, 1.12)); cyl((0, 0, -0.22), 0.07, 0.46, "skin", 8).parent = s; ball((0, 0, -0.47), 0.09, "skin", 1).parent = s; braco[sx] = s

def andar(f, ativo, fala, aponta):
    w = math.sin(f * 0.45) * 0.7 if ativo else 0
    perna[1].rotation_euler = (w, 0, 0); perna[-1].rotation_euler = (-w, 0, 0)
    braco[1].rotation_euler = (-w * 0.8 if not aponta else math.radians(-100), 0, 0); braco[-1].rotation_euler = (w * 0.8, 0, 0)
    boca.scale = (1.3, 0.35, 0.6 + (0.9 * abs(math.sin(f * 0.9)) if fala else 0))
    for o in (perna[1], perna[-1], braco[1], braco[-1]): o.keyframe_insert("rotation_euler", frame=f)
    boca.keyframe_insert("scale", frame=f)

# trajetoria: anda da esquerda ate perto da casa, para e aponta pra baixo (terra) falando
for f in range(1, N + 1):
    t = (f - 1) / (N - 1)
    andando = t < 0.45
    x = -5 + 7 * min(1, t / 0.45)
    root.location = (x, -1.6, 0.04 * abs(math.sin(f * 0.45)) if andando else 0)
    root.rotation_euler = (0, 0, math.radians(-90 if andando else -20))
    root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_euler", frame=f)
    andar(f, andando, not andando or f % 40 < 25, not andando and t > 0.6)

# camera com alvo (sempre enquadra o boneco / depois desce pra camada de terra)
alvo = bpy.data.objects.new("alvo", None); bpy.context.collection.objects.link(alvo)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 32
tc = cam.constraints.new("TRACK_TO"); tc.target = alvo; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
pts = [(0.0, (-8, -7.5, 2.6), (-3, -1.6, 1.0)), (0.45, (-1, -6.5, 1.8), (2, -1.6, 1.0)), (0.7, (3, -5.5, 0.4), (2.5, -1.6, -1.0)), (1.0, (5.5, -6.5, -1.0), (1, -2.9, -1.8))]
for t, c, a in pts:
    f = 1 + round(t * (N - 1)); cam.location = c; alvo.location = a
    cam.keyframe_insert("location", frame=f); alvo.keyframe_insert("location", frame=f)

# luz suave + ceu
bpy.ops.object.light_add(type="SUN", location=(5, -8, 10)); s = bpy.context.object; s.data.energy = 2.4; s.data.angle = math.radians(8)
s.rotation_euler = (math.radians(55), math.radians(5), math.radians(25))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.78, 1.0, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7

# contorno de desenho: casco invertido preto (solidify) em todos os objetos
pret = bpy.data.materials.new("contorno"); pret.use_nodes = True; pret.use_backface_culling = True
pret.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.02, 0.02, 1)
pret.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
for o in list(bpy.data.objects):
    if o.type != "MESH": continue
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(pret)
    m = o.modifiers.new("hull", "SOLIDIFY"); m.thickness = 0.03 if o.dimensions.x < 30 else 0.0; m.offset = 1; m.use_flip_normals = True; m.material_offset = len(o.data.materials) - 1
os.makedirs(OUT, exist_ok=True); t0 = time.time()
for f in range(1, N + 1):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"f_{f:04d}.png"); bpy.ops.render.render(write_still=True)
    if f in (1, 2, 10, 50, 100): print(f"frame {f}: {time.time() - t0:.1f}s", flush=True)
print(f"TOTAL {N} frames em {time.time() - t0:.1f}s = {(time.time() - t0) / N:.2f}s/frame", flush=True)
