"""Sessao Blender AO VIVO (peca por peca). Inicia: nohup blender -b -P live.py &   Envia codigo: python3 bl.py 'codigo'  ou  python3 bl.py -f arquivo.py
Fica aberta: a cena persiste entre comandos. Helpers: add(tipo,pos,...), cam(pos,alvo,lente), foto(nome,frame), clipe(nome,f0,f1), apagar(obj)."""
import bpy, math, sys, os, time, traceback, subprocess, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import zeca as Z, props as P
D = "/tmp/live"; os.makedirs(D + "/in", exist_ok=True); os.makedirs(D + "/out", exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.render.fps = 24
sc.eevee.taa_render_samples = 6; sc.eevee.use_gtao = True; sc.eevee.use_soft_shadows = True; sc.view_settings.view_transform = "Standard"
M = P.materiais(bpy); pret = P.contorno(bpy); ctx = P.Ctx(bpy, M, pret)
for e in (1.5, 0.35):
    bpy.ops.object.light_add(type="SUN"); l = bpy.context.object; l.data.energy = e; l.rotation_euler = (math.radians(50 if e > 1 else 70), math.radians(8), math.radians(-30 if e > 1 else 35))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.78, 1.0, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
bpy.ops.object.camera_add(); C = bpy.context.object; sc.camera = C
def cam(pos=(0, -9, 3), alvo=(0, 0, 1), lente=35, k=None):
    """Poe a camera (com keyframe em k, se dado)."""
    C.location = pos; C.data.lens = lente
    d = __import__("mathutils").Vector(alvo) - __import__("mathutils").Vector(pos); C.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if k is not None: C.keyframe_insert("location", frame=k); C.keyframe_insert("rotation_euler", frame=k); C.data.keyframe_insert("lens", frame=k)
def chao(tipo="campo"): P.base(ctx, tipo)
def add(tipo, pos=(0, 0, 0), cor=None, esc=1.0, rot=0, a=None, b=None):
    """Coloca UMA peca da biblioteca (casa, arvore, celeiro, vaca3d, porco, feno, cerca...). Retorna o objeto raiz."""
    pai = P.criar(ctx, tipo, pos, cor, esc, rot, a, b)
    pai.scale = pai["_s"]; pai.location = pai["_l"]; pai.rotation_euler = pai["_r"]   # o motor anima o pop-in; ao vivo ja aparece pronto
    return pai
def zeca(pos=(0, 0, 0), esc=1.0, look=None):
    z = Z.Zeca(bpy, M, pret, esc, look); z.root.location = pos; return z
def apagar(o):
    for c in list(o.children_recursive): bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.objects.remove(o, do_unlink=True)
def mover(o, pos, k, rot=None, esc=None):
    """Keyframe de posicao/rotacao(z em graus)/escala no frame k."""
    o.location = pos
    if rot is not None: o.rotation_euler[2] = math.radians(rot)
    if esc is not None: o.scale = (esc,) * 3
    o.keyframe_insert("location", frame=k); o.keyframe_insert("rotation_euler", frame=k); o.keyframe_insert("scale", frame=k)
def foto(nome="f", frame=1, x=540, y=960):
    sc.frame_set(frame); sc.render.resolution_x, sc.render.resolution_y = x, y
    sc.render.filepath = f"{D}/out/{nome}.png"; bpy.ops.render.render(write_still=True); print("FOTO", sc.render.filepath)
def clipe(nome="c", f0=1, f1=48, passo=1, x=270, y=480):
    """Preview rapido em mp4 pequeno."""
    sc.render.resolution_x, sc.render.resolution_y = x, y; sd = f"{D}/out/{nome}_fr"; os.makedirs(sd, exist_ok=True)
    for f in range(f0, f1 + 1, passo):
        sc.frame_set(f); sc.render.filepath = f"{sd}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(24 // passo), "-pattern_type", "glob", "-i", f"{sd}/*.png", "-pix_fmt", "yuv420p", f"{D}/out/{nome}.mp4"]); print("CLIPE", f"{D}/out/{nome}.mp4")
def lista(): return [(o.name) for o in bpy.data.objects if o.parent is None]
NS = globals(); print("LIVE PRONTO", flush=True)
open(D + "/pronto", "w").write("1")
while True:
    fs = sorted(f for f in os.listdir(D + "/in") if f.endswith(".py"))
    if not fs: time.sleep(0.15); continue
    f = fs[0]; p = D + "/in/" + f; src = open(p).read(); os.remove(p); buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try: exec(compile(src, f, "exec"), NS)
        except Exception: traceback.print_exc(file=buf)
    open(D + "/out/" + f[:-3] + ".log", "w").write(buf.getvalue()); open(D + "/out/" + f[:-3] + ".done", "w").write("1")
