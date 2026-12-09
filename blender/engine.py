"""Motor 3D (estilo diorama explicativo). Uso: blender -b -P engine.py -- plan.json story.json OUT_DIR [so_frames=a,b,c]
plan.json: {"fps":24,"beats":[[t0,t1],...]}   story.json: {"base":"campo"|"corte","beats":[{cam,emo,gesto,boneco,props:[...],foco:[x,y],...}]}"""
import bpy, math, random, sys, time, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import zeca, props as P
args = sys.argv[sys.argv.index("--") + 1:]
plan = json.load(open(args[0])); story = json.load(open(args[1])); OUT = args[2]
SO = [int(x) for x in args[3].split("=")[1].split(",")] if len(args) > 3 and args[3].startswith("so_frames=") else None
FPS = plan["fps"]; BEATS = plan["beats"]; N = int(math.ceil(BEATS[-1][1] * FPS)) + 1; SB = story["beats"]
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
sc.eevee.taa_render_samples = 10; sc.eevee.use_gtao = True; sc.eevee.gtao_distance = 1.2; sc.eevee.use_soft_shadows = True
sc.view_settings.view_transform = "Standard"
M = P.materiais(bpy); pret = P.contorno(bpy)
ctx = P.Ctx(bpy, M, pret)
P.base(ctx, story.get("base", "campo"))
ELENCO = story.get("elenco") or {"zeca": {}}
ZS = {k: zeca.Zeca(bpy, M, pret, 1.0, v.get("look")) for k, v in ELENCO.items()}
z = ZS[next(iter(ZS))]
# luz e mundo
bpy.ops.object.light_add(type="SUN"); s1 = bpy.context.object; s1.data.energy = 1.7; s1.data.angle = math.radians(10); s1.rotation_euler = (math.radians(50), math.radians(8), math.radians(-30))
bpy.ops.object.light_add(type="SUN"); s2 = bpy.context.object; s2.data.energy = 0.35; s2.rotation_euler = (math.radians(70), 0, math.radians(35))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.78, 1.0, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
# props por beat
objs = []  # (obj, beat_idx, anim, t_off)
for bi, b in enumerate(SB):
    for k, pr in enumerate(b.get("props", [])):
        o = P.criar(ctx, pr["tipo"], pr.get("pos", [0, 0]), pr.get("cor"), pr.get("esc", 1.0), pr.get("rot", 0), pr.get("a"), pr.get("b"))
        objs.append((o, bi, pr.get("anim", "surgir"), 0.12 * k, pr))
# camera
alvo = bpy.data.objects.new("alvo", None); bpy.context.collection.objects.link(alvo)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 32
tc = cam.constraints.new("TRACK_TO"); tc.target = alvo; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
SHOTS = {  # offset camera (dx,dy,dz) inicial -> final, relativo ao foco
    "alto": ((0, -7.5, 7.5), (0, -5.5, 6.0)), "topo": ((0, -2.5, 10), (0, -1.5, 8.5)), "frontal": ((0, -7, 2.0), (0, -5.5, 1.8)),
    "detalhe": ((1.5, -4.5, 3.0), (-0.5, -3.2, 2.2)), "heroi": ((3, -5.5, 0.9), (1.5, -5.5, 1.3)), "lado": ((-6, -4, 4), (-4.5, -5, 3.5)),
    "longe": ((0, -14, 9), (0, -11, 8)), "zoomout": ((0, -4, 3), (0, -12, 9)),
}
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def beat_de(t):
    for i, (a, b) in enumerate(BEATS):
        if t < b or i == len(BEATS) - 1: return i, max(0.0, min(1.0, (t - a) / max(0.01, b - a))), a
def overshoot(u): # 0->1 com passada
    u = max(0.0, min(1.0, u)); return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2 if u > 0 else 0.0
frames = SO if SO else range(1, N + 1)
for f in range(1, N + 1):
    t = (f - 1) / FPS; i, u, t0 = beat_de(t); b = SB[min(i, len(SB) - 1)]; u2 = ease(u)
    fx, fy = (b.get("foco") or [0, 0]); fz = b.get("fz", 0.4)
    ca, cb = SHOTS[b.get("cam", "alto")]; off = lerp(ca, cb, u2); off = tuple(v * b.get("zoom", 1.7) for v in off)
    if b.get("orbita"): ang = math.radians(b["orbita"] * u2); off = (off[0] * math.cos(ang) - off[1] * math.sin(ang), off[0] * math.sin(ang) + off[1] * math.cos(ang), off[2])
    cam.location = (fx + off[0], fy + off[1], fz + off[2]); alvo.location = (fx, fy, fz)
    cam.keyframe_insert("location", frame=f); alvo.keyframe_insert("location", frame=f)
    # props
    for o, bi, anim, d, pr in objs:
        tt = t - BEATS[bi][0] - d if bi <= i else -1
        vis = bi <= i or False
        base_s = o["_s"]
        if bi > i or tt < 0: sv = 0.0001
        elif anim == "surgir": sv = max(0.0001, overshoot(tt / 0.45))
        elif anim == "crescer": sv = max(0.0001, ease(tt / 1.2))
        else: sv = 1.0
        if pr.get("dura") and i >= bi + pr["dura"]: sv = 0.0001
        if pr.get("some_em") is not None and bi >= pr["some_em"] and i >= pr["some_em"]: sv = 0.0001
        o.scale = (base_s[0] * sv, base_s[1] * sv, base_s[2] * sv if anim != "crescer" else base_s[2] * sv)
        o.location = o["_l"]; o.rotation_euler = o["_r"]
        if anim == "tremer" and bi <= i: o.location = (o["_l"][0] + 0.05 * math.sin(f * 2.2), o["_l"][1], o["_l"][2] - (0.5 * ease(tt / 1.5) if pr.get("afunda") else 0))
        if anim == "afundar" and bi <= i: o.location = (o["_l"][0], o["_l"][1], o["_l"][2] - pr.get("afunda", 0.6) * ease(tt / 1.5)); o.rotation_euler = (0, 0.07 * ease(tt / 1.5), o["_r"][2])
        if anim == "pulsar" and bi <= i: k = 1 + 0.06 * math.sin(f * 0.4); o.scale = (base_s[0] * k, base_s[1] * k, base_s[2] * k)
        for pth in ("location", "rotation_euler", "scale"): o.keyframe_insert(pth, frame=f)
    # personagens
    dx, dy = cam.location[0] - fx, cam.location[1] - fy; dh = math.hypot(dx, dy) or 1.0; dx, dy = dx / dh, dy / dh
    lx, ly = dy, -dx
    dm = dh * b.get("bdist", 0.55); rz0 = math.degrees(math.atan2(-dx, dy))
    quem = b.get("quem") or next(iter(ZS)); em_cena = b.get("em_cena") or ([quem] if len(ZS) == 1 or b.get("boneco", True) is not False else [])
    if b.get("boneco", True) is False: em_cena = []
    elif len(ZS) > 1 and not b.get("em_cena"): em_cena = list(ZS.keys())
    n = len(em_cena)
    for k, zz in ZS.items():
        if k not in em_cena: zz.root.location = (0, 0, -50); zz.root.keyframe_insert("location", frame=f); continue
        idx = em_cena.index(k); off = (idx - (n - 1) / 2) * 0.2 * dm * 1.15
        lat = b.get("blat", 0.2 if n == 1 else 0.0) * dm - off
        if "bpos" in b and n == 1: bx, by = b["bpos"]
        else: bx, by = fx + dx * dm + lx * lat, fy + dy * dm + ly * lat
        falando = (k == quem) and t < BEATS[-1][1] - 0.3
        zz.pose(f, t, (bx, by, 0), rz0 + b.get("bgiro", 10) + (12 * (1 if idx % 2 else -1) if n > 1 else 0), falando, b.get("emo", "neutro") if k == quem else b.get("emo_outros", "neutro"), b.get("gesto", "nenhum") if k == quem else "nenhum", u)
        zz.root.scale = (max(0.7, min(2.0, b.get("bsc", 0.2 * dm / (1 if n == 1 else 1.25)))),) * 3
        zz.root.keyframe_insert("scale", frame=f)
os.makedirs(OUT, exist_ok=True); t0 = time.time()
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"f_{f:04d}.png"); bpy.ops.render.render(write_still=True)
    if f % 100 == 1: print(f"frame {f}/{N}: {time.time() - t0:.0f}s", flush=True)
print(f"TOTAL {len(list(frames))} frames em {time.time() - t0:.0f}s", flush=True)
