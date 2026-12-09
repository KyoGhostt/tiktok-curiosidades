"""Aula 3D v1 (08/12): 'Como uma casa fica de pe em terra mole?' Cena fixa + camera/boneco/estacas sincronizados com a narracao.
Uso: xvfb-run -a blender -b -P blender/aula.py -- <plan.json> <saida_dir>   (plan.json: {"fps":24,"beats":[[t0,t1],...]})"""
import bpy, math, random, sys, time, os, json
plan_path, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
plan = json.load(open(plan_path)); FPS = plan["fps"]; BEATS = plan["beats"]; N = int(math.ceil(BEATS[-1][1] * FPS)) + 1
random.seed(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
sc.eevee.taa_render_samples = 10
sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0.0

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.9
    return m
C = dict(grass=(0.22, 0.6, 0.15), soil1=(0.55, 0.36, 0.18), soil2=(0.4, 0.24, 0.11), rock=(0.5, 0.5, 0.56), wall=(0.4, 0.75, 0.7), roof=(0.8, 0.28, 0.12),
         trunk=(0.35, 0.2, 0.1), leaf=(0.12, 0.5, 0.12), skin=(0.62, 0.4, 0.24), vest=(0.95, 0.78, 0.1), hat=(1.0, 0.42, 0.05), pants=(0.1, 0.5, 0.55),
         shoe=(0.15, 0.1, 0.08), door=(0.4, 0.22, 0.1), glass=(0.6, 0.85, 1.0), white=(1, 1, 1), black=(0.02, 0.02, 0.02), mouth=(0.3, 0.02, 0.03),
         pile=(0.72, 0.72, 0.75), cloud=(1, 1, 1), hill=(0.3, 0.7, 0.25))
M = {k: mat(k, v) for k, v in C.items()}
pret = bpy.data.materials.new("contorno"); pret.use_nodes = True; pret.use_backface_culling = True
pret.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.02, 0.02, 1)

def fin(o, m, hull=0.03):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(M[m])
    if hull:
        o.data.materials.append(pret)
        md = o.modifiers.new("hull", "SOLIDIFY"); md.thickness = hull; md.offset = 1; md.use_flip_normals = True; md.material_offset = 1
    return o
def cube(loc, s, m, hull=0.03): bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = s; return fin(o, m, hull)
def cyl(loc, r, h, m, v=10, hull=0.03): bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc); return fin(bpy.context.object, m, hull)
def ball(loc, r, m, sub=2, s=(1, 1, 1), hull=0.03): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.object; o.scale = s; return fin(o, m, hull)
def smooth(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth(); return o
def empty(nome, loc=(0, 0, 0), pai=None):
    e = bpy.data.objects.new(nome, None); bpy.context.collection.objects.link(e); e.location = loc
    if pai: e.parent = pai
    return e

# cenario
cube((0, 0, -0.1), (9, 3, 0.1), "grass"); cube((0, 0, -0.7), (9, 3, 0.5), "soil1"); cube((0, 0, -2.1), (9, 3, 0.9), "soil2"); cube((0, 0, -3.4), (9, 3, 0.4), "rock")
for k in range(26): ball((random.uniform(-8, 8), -3.0, random.uniform(-3.6, -0.5)), random.uniform(0.15, 0.4), "rock", 1, (1, 0.35, 0.8))
cube((0, 16, -0.25), (50, 13, 0.1), "grass", 0); cube((0, 0, -4.1), (60, 40, 0.3), "rock", 0)
for x in (-25, -8, 12, 28): ball((x, 30, -3), 12, "hill", 3, (1.6, 1, 0.7), 0)
for x, y, z in [(-6, 15, 9), (2, 20, 11), (10, 14, 8), (-14, 22, 10)]: ball((x, y, z), 2, "cloud", 2, (2.2, 1, 0.8), 0)
casa = empty("casa")
for o in (cube((4, 0.5, 1.0), (1.7, 1.4, 1.0), "wall"),):
    o.parent = casa
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.6, radius2=0.1, depth=1.4, location=(4, 0.5, 2.7), rotation=(0, 0, math.radians(45)))
r = fin(bpy.context.object, "roof"); r.parent = casa
for o in (cube((4, -0.92, 0.7), (0.35, 0.04, 0.7), "door"), cube((5, -0.92, 1.3), (0.3, 0.04, 0.3), "glass")): o.parent = casa
for x, y in [(-6.5, 0.8), (-4.8, 1.8), (7.5, 1.5), (-8.5, -0.3)]:
    cyl((x, y, 0.55), 0.14, 1.1, "trunk", 7); smooth(ball((x, y, 1.8), 0.8, "leaf", 2))
PX = [2.7, 3.7, 4.7, 5.3]
piles = []
for x in PX:
    p = cyl((x, -3.0, 0.2), 0.2, 1.0, "pile", 10); piles.append(p)

# boneco
root = empty("boneco")
def pivo(loc): return empty("p", loc, root)
def ch(o): o.parent = root; return o
ch(cyl((0, 0, 0.95), 0.24, 0.55, "vest", 12)); ch(smooth(ball((0, 0, 1.55), 0.3, "skin", 3)))
for sx in (-1, 1):
    ch(ball((sx * 0.11, 0.24, 1.6), 0.09, "white", 2, hull=0)); ch(ball((sx * 0.11, 0.32, 1.6), 0.048, "black", 1, hull=0))
    ch(cube((sx * 0.11, 0.27, 1.7), (0.08, 0.02, 0.018), "black", 0))
boca = ch(ball((0, 0.28, 1.46), 0.07, "mouth", 2, (1.3, 0.35, 0.6), 0))
ch(smooth(ball((0, 0, 1.72), 0.32, "hat", 3, (1, 1, 0.62)))); ch(cyl((0, 0.05, 1.68), 0.38, 0.04, "hat", 16))
perna, braco = {}, {}
for sx in (-1, 1):
    h = pivo((sx * 0.12, 0, 0.62)); a = cyl((0, 0, -0.28), 0.09, 0.56, "pants", 8); a.parent = h; b_ = cube((0, 0.05, -0.58), (0.1, 0.16, 0.06), "shoe"); b_.parent = h; perna[sx] = h
    s = pivo((sx * 0.31, 0, 1.12)); a = cyl((0, 0, -0.22), 0.07, 0.46, "skin", 8); a.parent = s; b_ = ball((0, 0, -0.47), 0.09, "skin", 1); b_.parent = s; braco[sx] = s

# luz
bpy.ops.object.light_add(type="SUN", location=(5, -8, 10)); s = bpy.context.object; s.data.energy = 2.2; s.data.angle = math.radians(8)
s.rotation_euler = (math.radians(55), math.radians(5), math.radians(25))
bpy.ops.object.light_add(type="SUN", location=(0, -10, 5)); f2 = bpy.context.object; f2.data.energy = 1.8; f2.rotation_euler = (math.radians(75), 0, math.radians(8))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.4, 0.7, 1.0, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.1
# camera
alvo = empty("alvo"); bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 30
tc = cam.constraints.new("TRACK_TO"); tc.target = alvo; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"

# beats: (cam A, alvo A, cam B, alvo B), boneco (x, rot, gesto)
S = [
    dict(c=((0.4, -5.6, 1.5), (-1.0, -1.6, 1.2), (0.0, -4.5, 1.55), (-1.0, -1.6, 1.25)), x=-1.2, rot=180, g="wave"),
    dict(c=((-2, -6.5, -0.6), (-2, -3, -0.9), (0, -6.2, -0.8), (0, -3, -0.9)), x=-3.6, rot=170, g="point"),
    dict(c=((2.2, -6.5, 1.3), (3.4, 0, 1.0), (3.8, -5.6, 1.1), (3.6, 0, 0.7)), x=0.4, rot=175, g="shock"),
    dict(c=((3, -7, -0.5), (4, -3, -1.2), (3.5, -7, -1.4), (4, -3, -1.8)), x=-3.6, rot=170, g="point"),
    dict(c=((4, -6.5, -2.2), (4, -3, -2.8), (2.5, -6.5, -2.8), (4, -3, -3.0)), x=-3.6, rot=170, g="none"),
    dict(c=((0.2, -6.4, 1.7), (-1.0, -1.6, 1.3), (-0.4, -5.0, 1.6), (-1.0, -1.6, 1.45)), x=-1.2, rot=180, g="jump"),
]
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def beat_de(t):
    for i, (a, b) in enumerate(BEATS):
        if t < b or i == len(BEATS) - 1: return i, max(0.0, min(1.0, (t - a) / max(0.01, b - a)))
LEN = 3.6
for f in range(1, N + 1):
    t = (f - 1) / FPS; i, u = beat_de(t); sp = S[min(i, len(S) - 1)]; u2 = ease(u)
    cam.location = lerp(sp["c"][0], sp["c"][2], u2); alvo.location = lerp(sp["c"][1], sp["c"][3], u2)
    cam.keyframe_insert("location", frame=f); alvo.keyframe_insert("location", frame=f)
    root.location = (sp["x"], -1.6, 0); root.rotation_euler = (0, 0, math.radians(sp["rot"])); root.scale = (1.5, 1.5, 1.5); g = sp["g"]
    fala = i != 4 and t < BEATS[-1][1] - 0.4
    ar = {1: 0.0, -1: 0.0}; pe = 0.0
    if g == "wave": ar[1] = math.radians(-150 + 25 * math.sin(f * 0.5)) if u > 0.15 else 0
    if g == "point": ar[1] = math.radians(-95)
    if g == "shock": ar[1] = ar[-1] = math.radians(-150 + 8 * math.sin(f * 1.2)); root.location = (sp["x"] + 0.03 * math.sin(f * 1.5), -1.6, 0)
    if g == "jump": root.location = (sp["x"], -1.6, 0.6 * abs(math.sin(f * 0.28))); ar[1] = ar[-1] = math.radians(-160)
    braco[1].rotation_euler = (ar[1], 0, 0); braco[-1].rotation_euler = (ar[-1], 0, 0)
    boca.scale = (1.3, 0.35, 0.6 + (0.9 * abs(math.sin(f * 0.9)) if fala else 0)); casa.location = (0, 0, 0); casa.rotation_euler = (0, 0, 0)
    if i == 2: casa.location = (0.03 * math.sin(f * 2.0) * u, 0, -0.7 * ease(u / 0.7)); casa.rotation_euler = (0, 0.06 * ease(u / 0.7), 0)
    for k, pl in enumerate(piles):
        sg = 0.001 if i < 3 else (ease((u - 0.1 - 0.06 * k) / 0.5) if i == 3 else 1.0)
        sg = max(0.001, sg); pl.scale = (1, 1, LEN * sg); pl.location = (PX[k], -3.0, 0.2 - LEN * sg / 2)
        pl.keyframe_insert("scale", frame=f); pl.keyframe_insert("location", frame=f)
    for o in (root, braco[1], braco[-1], boca, casa): 
        for p in ("location", "rotation_euler", "scale"): o.keyframe_insert(p, frame=f)

os.makedirs(OUT, exist_ok=True); t0 = time.time()
for f in range(1, N + 1):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"f_{f:04d}.png"); bpy.ops.render.render(write_still=True)
    if f % 100 == 1: print(f"frame {f}/{N}: {time.time() - t0:.0f}s", flush=True)
print(f"TOTAL {N} frames em {time.time() - t0:.0f}s", flush=True)
