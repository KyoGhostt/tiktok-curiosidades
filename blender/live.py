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
def glb(nome, pos=(0, 0, 0), esc=1.0, rot=0):
    """Importa um modelo CC0 de assets/modelos/<nome>.glb (origem no chao, frente +Z->-Y do Blender). Retorna o vazio pai."""
    a0 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{os.path.dirname(os.path.abspath(__file__))}/../assets/modelos/{nome}.glb")
    novos = [o for o in bpy.data.objects if o not in a0]; pai = bpy.data.objects.new("glb_" + nome, None); bpy.context.scene.collection.objects.link(pai)
    for o in novos:
        if o.parent is None: o.parent = pai
    pai.scale = (esc,) * 3; pai.location = pos; pai.rotation_euler[2] = math.radians(rot); return pai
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
def tira(nome="c", n=8, cols=4):
    """Folha de contato dos frames do ultimo clipe(nome): ve o movimento de uma vez (1 imagem). Saida: out/<nome>_tira.png"""
    import glob; fs = sorted(glob.glob(f"{D}/out/{nome}_fr/*.png")); k = max(1, len(fs) // n); sel = fs[::k][:n]
    subprocess.run(["ffmpeg","-y","-loglevel","error"] + sum([["-i", f] for f in sel], []) + ["-filter_complex", "".join(f"[{i}:v]scale=180:-1[v{i}];" for i in range(len(sel))) + "".join(f"[v{i}]" for i in range(len(sel))) + f"xstack=inputs={len(sel)}:layout=" + "|".join(f"{(i%cols)*180}_{(i//cols)*320}" for i in range(len(sel))), f"{D}/out/{nome}_tira.png"]); print("TIRA", f"{D}/out/{nome}_tira.png")
def conferir(f0=None, f1=None, passo=6):
    """Checa sozinho o movimento: para cada objeto animado, compara pra onde ele ANDA com pra onde ele OLHA (bicho de costas/lado) e mede deslize (andou parado?)."""
    f0 = f0 or sc.frame_start; f1 = f1 or sc.frame_end; bad = 0
    for o in bpy.data.objects:
        if o.parent is not None or not o.animation_data or not o.animation_data.action or o.type == "CAMERA": continue
        pts = []
        for f_ in range(f0, f1 + 1, passo):
            sc.frame_set(f_); pts.append((o.matrix_world.translation.x, o.matrix_world.translation.y, o.rotation_euler[2]))
        dist = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(pts, pts[1:]))
        if dist < 0.3: continue
        dx, dy = pts[-1][0]-pts[0][0], pts[-1][1]-pts[0][1]; certo = math.degrees(math.atan2(dx, -dy)); atual = math.degrees(pts[len(pts)//2][2])
        dif = abs((atual - certo + 180) % 360 - 180); vel = dist / ((f1-f0)/24)
        ok = dif < 35; bad += (not ok); print(("OK  " if ok else "ERRO"), o.name, f"anda {dist:.1f}m vel {vel:.2f}m/s", f"olha {atual:.0f} deveria {certo:.0f} (dif {dif:.0f})")
    print("CONFERIR: tudo ok" if not bad else f"CONFERIR: {bad} bicho(s) olhando errado")
def clipe(nome="c", f0=1, f1=48, passo=1, x=270, y=480):
    """Preview em mp4 (render em modo animacao = rapido, ~1s/quadro)."""
    sc.render.resolution_x, sc.render.resolution_y = x, y; sd = f"{D}/out/{nome}_fr"; import shutil; shutil.rmtree(sd, ignore_errors=True); os.makedirs(sd)
    sc.frame_start, sc.frame_end, sc.frame_step = f0, f1, passo; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = sd + "/"
    bpy.ops.render.render(animation=True); sc.frame_step = 1
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(24 // passo), "-pattern_type", "glob", "-i", f"{sd}/*.png", "-pix_fmt", "yuv420p", "-crf", "20", f"{D}/out/{nome}.mp4"]); print("CLIPE", f"{D}/out/{nome}.mp4")

def look(dof=True, foco=None, hora="tarde"):
    sc.eevee.use_gtao=True; sc.eevee.gtao_distance=1.5; sc.eevee.gtao_factor=1.3
    sc.eevee.use_soft_shadows=True; sc.eevee.shadow_cube_size="2048"; sc.eevee.shadow_cascade_size="2048"; sc.eevee.use_shadow_high_bitdepth=True
    sc.eevee.use_bloom=True; sc.eevee.bloom_threshold=0.9; sc.eevee.bloom_intensity=0.08; sc.eevee.bloom_radius=6
    sc.eevee.use_ssr=True; sc.eevee.taa_render_samples=16
    sc.view_settings.view_transform="Filmic" if False else "Standard"; sc.view_settings.look="None"
    suns=[o for o in bpy.data.objects if o.type=="LIGHT"]
    cores={"tarde":((1.0,0.86,0.62),2.6,(0.55,0.75,1.0)),"manha":((1.0,0.93,0.8),2.2,(0.6,0.8,1.0)),"noite":((0.45,0.55,1.0),0.9,(0.05,0.07,0.18))}[hora]
    suns[0].data.color=cores[0]; suns[0].data.energy=cores[1]; suns[0].data.angle=math.radians(4); suns[0].rotation_euler=(math.radians(48),math.radians(10),math.radians(-35))
    suns[1].data.color=(0.6,0.7,1.0); suns[1].data.energy=0.5
    # ceu em gradiente
    nt=sc.world.node_tree; nt.nodes.clear(); o=nt.nodes.new("ShaderNodeOutputWorld"); b=nt.nodes.new("ShaderNodeBackground"); g=nt.nodes.new("ShaderNodeTexGradient"); m=nt.nodes.new("ShaderNodeMapping"); t=nt.nodes.new("ShaderNodeTexCoord"); r=nt.nodes.new("ShaderNodeValToRGB")
    m.inputs["Rotation"].default_value=(math.radians(-90),0,0); g.gradient_type="LINEAR"
    r.color_ramp.elements[0].color=(1.0,0.85,0.7,1) if hora=="tarde" else (0.8,0.9,1,1); r.color_ramp.elements[0].position=0.45; r.color_ramp.elements[1].color=cores[2]+(1,); r.color_ramp.elements[1].position=0.62
    nt.links.new(t.outputs["Generated"],m.inputs["Vector"]); nt.links.new(m.outputs["Vector"],g.inputs["Vector"]); nt.links.new(g.outputs["Fac"],r.inputs["Fac"]); nt.links.new(r.outputs["Color"],b.inputs["Color"]); nt.links.new(b.outputs["Background"],o.inputs["Surface"]); b.inputs["Strength"].default_value=1.0
    if dof:
        C.data.dof.use_dof=True; C.data.dof.aperture_fstop=2.8
        if foco is not None: C.data.dof.focus_object=foco
def lista(): return [(o.name) for o in bpy.data.objects if o.parent is None]
NS = globals(); print("LIVE PRONTO", flush=True)
open(D + "/pronto", "w").write("1")
while True:
    _fs = sorted(_x for _x in os.listdir(D + "/in") if _x.endswith(".py"))
    if not _fs: time.sleep(0.15); continue
    _n = _fs[0]; _p = D + "/in/" + _n; _src = open(_p).read(); os.remove(_p); _buf = io.StringIO()
    with contextlib.redirect_stdout(_buf):
        try: exec(compile(_src, _n, "exec"), NS)
        except Exception: traceback.print_exc(file=_buf)
    open(D + "/out/" + _n[:-3] + ".log", "w").write(_buf.getvalue()); open(D + "/out/" + _n[:-3] + ".done", "w").write("1")
