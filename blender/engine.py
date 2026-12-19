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
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('RESX', 540)), int(os.environ.get('RESY', 960)); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
sc.eevee.taa_render_samples = 10; sc.eevee.use_gtao = True; sc.eevee.gtao_distance = 1.2; sc.eevee.use_soft_shadows = True; sc.eevee.use_bloom = True; sc.eevee.bloom_intensity = 0.04; sc.eevee.gtao_factor = 1.4
sc.view_settings.view_transform = "Standard"
M = P.materiais(bpy); pret = P.contorno(bpy)
ctx = P.Ctx(bpy, M, pret)
P.base(ctx, story.get("base", "campo"))
ELENCO = story.get("elenco") or {"zeca": {}}
ZS = {k: zeca.Zeca(bpy, M, pret, 1.0, v.get("look")) for k, v in ELENCO.items()}
z = ZS[next(iter(ZS))]
# luz e mundo
bpy.ops.object.light_add(type="SUN"); s1 = bpy.context.object; s1.data.energy = 1.5; s1.data.angle = math.radians(10); s1.rotation_euler = (math.radians(50), math.radians(8), math.radians(-30))
bpy.ops.object.light_add(type="SUN"); s2 = bpy.context.object; s2.data.energy = 0.35; s2.rotation_euler = (math.radians(70), 0, math.radians(35))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.6, 0.78, 1.0, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
# props por beat
objs = []  # (obj, beat_idx, anim, t_off)
RAIO = dict(casa=1.4, predio=1.1, arvore=0.8, pinheiro=0.8, moita=0.5, caixa_dagua=1.0, caminhao=1.2, fabrica=1.6, vaca=0.7, poste=0.3, ponte=3.2, ponte_viga=0.1, ponte_arco=0.1, ponte_suspensa=0.1, trelica=0.1, torre_eletrica=0.8, painel_solar=0.9, paineis_telhado=0.05, barragem=3.2, subestacao=1.4, carro=1.0, hidrante=0.3, barril=0.4, vela=0.2, porao=2.8, estaca=0.3, banco=0.7, flor=0.2, lixo=0.6, muro=1.9, cerca=1.6, tijolo=0.8, escada=0.7, buraco=0.05, piscina=0.05, bomba=0.4, betoneira=0.5, quadro=0.3, lampada=0.2, inversor=0.3, bateria=0.3, saco=0.3, pilha_tijolo=0.3, carrinho=0.4, andaime=0.4, chuveiro=0.2, gerador=0.5, vaca3d=0.8, cavalo=0.9, porco=0.6, ovelha=0.6, cachorro=0.4, lhama=0.7, zebra=0.8)
LIVRES = {"vale", "faixas", "ponte_viga", "ponte_arco", "ponte_suspensa", "trelica", "cano", "seta", "rio", "estrada", "lote", "terra", "bueiro", "canoL", "piscina", "buraco"}
placed = []; ids = {}; PORAO = None
def resolve(tipo, x, y, esc, a):
    r = RAIO.get(tipo, 0.5) * esc
    if tipo in ("bloco",): r = max((a or [1, 1, 1])[0:2] if isinstance(a, (list, tuple)) else [1]) / 2 * esc
    if tipo in ("cilindro", "esfera"): r = (a if isinstance(a, (int, float)) else 0.5) * esc
    for it in range(40):
        for (px, py, pr) in placed:
            d = math.hypot(x - px, y - py)
            if d < r + pr - 0.05:
                ang = math.atan2(y - py, x - px) if d > 0.01 else 0.8 + it
                x, y = px + math.cos(ang) * (r + pr + 0.05), py + math.sin(ang) * (r + pr + 0.05); break
        else: break
    placed.append((x, y, r)); return x, y
for bi, b in enumerate(SB):
    for k, pr in enumerate(b.get("props", [])):
        t = pr["tipo"]; pos = list(pr.get("pos", [0, 0])); a, bb = pr.get("a"), pr.get("b")
        if t in ("confete", "chuva"): continue
        if t not in LIVRES and len(pos) < 3 or (t not in LIVRES and pos[2] == 0):
            pos[0], pos[1] = resolve(t, pos[0], pos[1], pr.get("esc", 1.0), a); pr["pos"] = pos
        if pr.get("id"): ids[pr["id"]] = (pos[0], pos[1], t)
        if t == "porao": PORAO = (pos[0], pos[1])
        if t == "canoL" and pr.get("de") and pr.get("para") and pr["de"] in ids and pr["para"] in ids:
            (x1, y1, t1), (x2, y2, t2) = ids[pr["de"]], ids[pr["para"]]
            # sai pela frente (-y) de cada prop, na altura do cano
            a = [x1, y1 - RAIO.get(t1, 1) - 0.1, 0.25]; bb = [x2, y2 - RAIO.get(t2, 1) - 0.1, 0.25]; pr["a"], pr["b"] = a, bb; pos = [0, 0]
        o = P.criar(ctx, t, pos, pr.get("cor"), pr.get("esc", 1.0), pr.get("rot", 0), a, bb)
        objs.append((o, bi, pr.get("anim", "surgir"), 0.12 * k, pr))
def particulas():
    """confete (festa) e chuva: cubos/cilindros pequenos com keyframe por frame, so durante o beat."""
    rnd = random.Random(5)
    for bi, b in enumerate(SB):
        for pr in b.get("props", []):
            if pr.get("tipo") not in ("confete", "chuva"): continue
            kind = pr["tipo"]; n = 70 if kind == "confete" else 90; cx, cy = (pr.get("pos") or [0, 4])[:2]
            f0, f1 = int(BEATS[bi][0] * FPS) + 1, int(BEATS[bi][1] * FPS) + 1
            cores = ["red", "yellow", "green", "blue", "orange", "pink"] if kind == "confete" else ["water"]
            for q in range(n):
                x, y = cx + rnd.uniform(-4.5, 4.5), cy + rnd.uniform(-3.5, 3.5); z0 = rnd.uniform(5, 11); vel = rnd.uniform(3.5, 6) if kind == "confete" else rnd.uniform(11, 15); ph = rnd.uniform(0, 4); m = rnd.choice(cores)
                if kind == "confete": o = ctx.cube((x, y, z0), (0.07, 0.04, 0.12), m, 0)
                else: o = ctx.cyl((x, y, z0), 0.012, 0.5, m, 6, 0)
                for f in range(max(1, f0 - 1), min(N, f1 + 1) + 1):
                    tt = (f - f0) / FPS
                    if f < f0 or f > f1: o.location = (0, 0, -60)
                    else:
                        z = z0 - ((tt + ph) * vel) % 12.0
                        o.location = (x + (0.6 * math.sin(tt * 3 + ph) if kind == "confete" else 0), y, z)
                        if kind == "confete": o.rotation_euler = (tt * 5 + ph, tt * 3, tt * 4)
                    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
particulas()
for b in SB:   # cenas dentro do porao: camera e personagens ficam dentro da sala
    if b.get("cam") == "porao" and PORAO:
        b.setdefault("foco", [PORAO[0], PORAO[1] + 0.9]); b["foco"] = [PORAO[0], PORAO[1] + 0.9]; b["fz"] = 1.0; b["bz"] = 0.1; b.setdefault("bdist", 0.0); b.setdefault("bsc", 0.85); b.setdefault("zoom", 1.25)
# auto-enquadramento: foco = centro dos props novos do beat; zoom pelo tamanho do grupo
_last = [0, 3]
for b in SB:
    if b.get("cam") == "porao" or b.get("foco_fixo"): _last = b.get("foco", _last); continue
    pts = []
    for pr in b.get("props", []):
        t = pr["tipo"]; r = RAIO.get(t, 0.6) * pr.get("esc", 1.0)
        if t in ("cano", "seta", "canoL") and pr.get("a") and pr.get("b"): pts += [(pr["a"][0], pr["a"][1], 0.3), (pr["b"][0], pr["b"][1], 0.3)]
        elif t in ("rio", "estrada"): continue
        else: pts.append((pr.get("pos", [0, 0])[0], pr.get("pos", [0, 0])[1], r))
    if pts:
        cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts); R = max(math.hypot(p[0] - cx, p[1] - cy) + p[2] for p in pts)
        b["foco"] = [cx, cy]; b.setdefault("zoom", max(1.3, min(3.2, 0.9 + 0.32 * R)))
    else: b["foco"] = _last
    _last = b["foco"]
# camera
alvo = bpy.data.objects.new("alvo", None); bpy.context.collection.objects.link(alvo)
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 32
tc = cam.constraints.new("TRACK_TO"); tc.target = alvo; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
SHOTS = {  # offset camera (dx,dy,dz) inicial -> final, relativo ao foco
    "alto": ((0, -7.5, 7.5), (0, -5.5, 6.0)), "topo": ((0, -2.5, 10), (0, -1.5, 8.5)), "frontal": ((0, -7, 2.0), (0, -5.5, 1.8)),
    "detalhe": ((1.5, -4.5, 3.0), (-0.5, -3.2, 2.2)), "heroi": ((3, -5.5, 0.9), (1.5, -5.5, 1.3)), "lado": ((-6, -4, 4), (-4.5, -5, 3.5)),
    "longe": ((0, -14, 9), (0, -11, 8)), "zoomout": ((0, -4, 3), (0, -12, 9)), "porao": ((0, -5, 0.5), (0, -4.3, 0.4)),
}
def lerp(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def beat_de(t):
    for i, (a, b) in enumerate(BEATS):
        if t < b or i == len(BEATS) - 1: return i, max(0.0, min(1.0, (t - a) / max(0.01, b - a))), a
def overshoot(u): # 0->1 com passada
    u = max(0.0, min(1.0, u)); return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2 if u > 0 else 0.0
# etiquetas ancoradas (pilulas presas ao objeto, sempre viradas pra camera) - estilo Sr Big: story beat {"etiquetas":[{"txt":"PAREDAO DE TERRA","pos":[x,y,z],"tipo":"mau|bom|peca|info","t":0.3}]}
def _emit(nome, cor):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*cor, 1); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m
ETQ = []; TIPOC = {"mau": (0.9, 0.1, 0.1), "bom": (0.1, 0.7, 0.25), "peca": (0.98, 0.78, 0.05), "info": (0.15, 0.4, 0.9)}
M_W, M_K = _emit("etw", (1, 1, 1)), _emit("etk", (0.02, 0.02, 0.03))
for bi, b in enumerate(SB):
    ets = list(b.get("etiquetas", []))
    if os.environ.get("ANCORAR", "1") == "1" and not ets:   # selos do beat viram etiquetas presas ao objeto principal
        ps = [p for p in b.get("props", []) if p["tipo"] not in LIVRES and p["tipo"] not in ("confete", "chuva") and len(p.get("pos", [])) >= 2]
        if ps:
            an = max(ps, key=lambda p: p.get("esc", 1.0)); zz0 = 0.7 + RAIO.get(an["tipo"], 0.8) * an.get("esc", 1.0) * 1.4
            for k, sl in enumerate(b.get("selos", [])[:2]): ets.append({"txt": sl[0], "pos": [an["pos"][0], an["pos"][1], zz0 + 0.62 * k], "tipo": sl[1], "t": 0.4 + 0.9 * k})
    for e in ets:
        pv = bpy.data.objects.new("etq", None); bpy.context.collection.objects.link(pv)
        cc = pv.constraints.new("COPY_ROTATION"); cc.target = cam
        w = len(e["txt"]) * 0.165 + 0.75; h = 0.44
        bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.scale = (w, h, 1); pl.data.materials.append(M_W); pl.parent = pv
        bpy.ops.mesh.primitive_plane_add(size=1); mk = bpy.context.object; mk.scale = (0.3, h, 1); mk.location = (-w / 2 + 0.15, 0, 0.004); mk.data.materials.append(_emit("etc", TIPOC.get(e.get("tipo", "info"), TIPOC["info"]))); mk.parent = pv
        bpy.ops.object.text_add(); tx = bpy.context.object; tx.data.body = e["txt"]; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = 0.27; tx.location = (0.14, 0, 0.01); tx.data.materials.append(M_K); tx.parent = pv
        ETQ.append((pv, bi, e))
frames = SO if SO else range(1, N + 1)
_sh = os.environ.get('SHARD')   # 'k/n': renderiza so o pedaco k de n (fan-out no Actions)
if _sh and not SO:
    _k, _n = map(int, _sh.split('/')); _L = list(frames); _sz = -(-len(_L) // _n); frames = _L[_k * _sz:(_k + 1) * _sz]
for f in range(1, N + 1):
    t = (f - 1) / FPS; i, u, t0 = beat_de(t); b = SB[min(i, len(SB) - 1)]; u2 = ease(u)
    fx, fy = (b.get("foco") or [0, 0])[:2]; fz = b.get("fz", 0.4)
    cams = b.get("cams"); cn = b.get("cam", "alto"); zm = b.get("zoom", 1.7); u_c = u2
    if cams:   # varios planos no mesmo beat: corte seco a cada fatia (camera muda de angulo/foco/zoom)
        j = min(len(cams) - 1, int(u * len(cams))); cn = cams[j]; u_c = ease(u * len(cams) - j)
        if b.get("focos"): fx, fy = b["focos"][min(j, len(b["focos"]) - 1)][:2]
        if b.get("zooms"): zm = b["zooms"][min(j, len(b["zooms"]) - 1)]
    ca, cb = SHOTS[cn]
    if b.get("voo"): ca, cb = tuple(b["voo"][0]), tuple(b["voo"][1]); u_c = u   # voo continuo (linear, sem ease), estilo Sr Big
    if b.get("foco2"): fx, fy = fx + (b["foco2"][0] - fx) * u_c, fy + (b["foco2"][1] - fy) * u_c
    off = lerp(ca, cb, u_c); off = tuple(v * zm for v in off)
    _a = 0.05 * zm; off = (off[0] + _a * math.sin(f * 0.07), off[1] + _a * math.sin(f * 0.05 + 1.0), off[2] + 0.7 * _a * math.sin(f * 0.09))   # nunca parada: leve deriva
    if b.get("shake"): _k = b["shake"] * max(0.0, 1 - (t - t0) / 1.2); off = (off[0] + _k * math.sin(f * 2.9), off[1] + _k * math.sin(f * 3.7 + 2), off[2] + _k * math.sin(f * 4.3 + 1))
    if b.get("orbita"): ang = math.radians(b["orbita"] * u2); off = (off[0] * math.cos(ang) - off[1] * math.sin(ang), off[0] * math.sin(ang) + off[1] * math.cos(ang), off[2])
    cam.location = (fx + off[0], fy + off[1], fz + off[2]); alvo.location = (fx, fy, fz)
    cam.keyframe_insert("location", frame=f); alvo.keyframe_insert("location", frame=f)
    for pv, bi_, e in ETQ:
        tt = t - BEATS[bi_][0] - e.get("t", 0.3); pos = e["pos"]
        dist = math.sqrt(sum((cam.location[q] - pos[q]) ** 2 for q in range(3)))
        k = 0.0001 if (bi_ != i or tt < 0) else max(0.0001, overshoot(tt / 0.3))
        pv.location = (pos[0], pos[1], pos[2] + 0.06 * math.sin(f * 0.15)); sv = dist * 0.1 * k; pv.scale = (sv, sv, sv)
        pv.keyframe_insert("location", frame=f); pv.keyframe_insert("scale", frame=f)
    # props
    for o, bi, anim, d, pr in objs:
        tt = t - BEATS[bi][0] - d if bi <= i else -1
        vis = bi <= i or False
        base_s = o["_s"]
        if bi > i or tt < 0: sv = 0.0001
        elif anim == "surgir": sv = max(0.0001, overshoot(tt / 0.45))
        elif anim in ("mover", "passar"): sv = 1.0
        elif anim == "crescer": sv = max(0.0001, ease(tt / 1.2))
        elif anim in ("subir", "cair", "afundar"): sv = 1.0
        else: sv = 1.0
        if pr.get("dura") and i >= bi + pr["dura"]: sv = 0.0001
        if pr.get("some_em") is not None and i >= pr["some_em"]: sv = 0.0001
        o.scale = (base_s[0] * sv, base_s[1] * sv, base_s[2] * sv if anim != "crescer" else base_s[2] * sv)
        o.location = o["_l"]; o.rotation_euler = o["_r"]
        if anim == "mover" and bi <= i:
            ini, fim = pr["ini"], pr["fim"]; dd = max(0.5, BEATS[bi][1] - BEATS[bi][0]); k = ease(min(1.0, max(0.0, (t - BEATS[bi][0]) / dd))) if bi == i else 1.0
            o.location = tuple(ini[j] + (fim[j] - ini[j]) * k for j in range(3))
        if anim == "tremer" and bi <= i: o.location = (o["_l"][0] + 0.05 * math.sin(f * 2.2), o["_l"][1], o["_l"][2] - (0.5 * ease(tt / 1.5) if pr.get("afunda") else 0))
        if anim == "afundar" and bi <= i:
            dd = pr.get("dur", 2.5); k = ease((tt - pr.get("espera", 0.8)) / dd); tr = 0.05 * math.sin(f * 2.6) * (1 - k) * (1 if tt > pr.get("espera", 0.8) else 0)
            o.location = (o["_l"][0] + tr, o["_l"][1], o["_l"][2] - pr.get("afunda", 1.3) * k); o.rotation_euler = (0.18 * k, 0.28 * k, o["_r"][2])
        if anim == "subir" and bi <= i:   # cresce so em Z a partir da base (parede/pilar subindo)
            k = max(0.0001, ease(tt / pr.get("dur", 1.4))) if tt >= 0 else 0.0001; vv = 1 if (tt >= 0 and sv > 0.01) else 0.0001; o.scale = (base_s[0] * vv, base_s[1] * vv, base_s[2] * (k if vv > 0.01 else 0.0001))
        if anim == "cair" and bi <= i:    # cai do alto e assenta com quique
            q = max(0.0, min(1.0, tt / pr.get("dur", 0.7))); h = pr.get("de_z", 4.0) * (1 - q) ** 2 + (0.12 * abs(math.sin(q * 9)) * (1 - q) if q > 0.99 or tt > pr.get("dur", 0.7) else 0)
            o.location = (o["_l"][0], o["_l"][1], o["_l"][2] + (h if tt >= 0 else 9))
            if tt > pr.get("dur", 0.7) and tt < pr.get("dur", 0.7) + 0.35: o.location = (o["_l"][0], o["_l"][1], o["_l"][2] + 0.10 * math.sin((tt - pr.get("dur", 0.7)) / 0.35 * math.pi))
        if anim == "pulsar" and bi <= i: k = (1 + 0.06 * math.sin(f * 0.4)) * (1 if sv > 0.01 else 0.0001); o.scale = (base_s[0] * k, base_s[1] * k, base_s[2] * k)
        for pth in ("location", "rotation_euler", "scale"): o.keyframe_insert(pth, frame=f)
    # personagens
    c0 = tuple(v * b.get("zoom", 1.7) for v in SHOTS[b.get("cam", "alto")][0]); dx, dy = c0[0], c0[1]; dh = math.hypot(dx, dy) or 1.0; dx, dy = dx / dh, dy / dh
    lx, ly = dy, -dx
    dm = dh * b.get("bdist", 0.5); rz0 = math.degrees(math.atan2(-dx, dy))
    quem = b.get("quem") or next(iter(ZS)); em_cena = b.get("em_cena") or ([quem] if len(ZS) == 1 or b.get("boneco", True) is not False else [])
    if b.get("boneco", True) is False: em_cena = []
    elif len(ZS) > 1 and not b.get("em_cena"): em_cena = list(ZS.keys())
    n = len(em_cena)
    for k, zz in ZS.items():
        if k not in em_cena: zz.root.location = (0, 0, -50); zz.root.keyframe_insert("location", frame=f); continue
        idx = em_cena.index(k); off = (idx - (n - 1) / 2) * max(0.2 * dm * 1.15, 1.1 if b.get('cam') == 'porao' else 0.0)
        lat = b.get("blat", 0.05 if n == 1 else 0.0) * dm - off
        if "bpos" in b and n == 1:
            bx, by = b["bpos"]
            if "bpos2" in b: kk = ease(u); bx, by = bx + (b["bpos2"][0] - bx) * kk, by + (b["bpos2"][1] - by) * kk
        else: bx, by = fx + dx * dm + lx * lat, fy + dy * dm + ly * lat
        falando = (k == quem) and t < BEATS[-1][1] - 0.3
        zz.tilt = min(0.75, 0.9 * math.atan2(c0[2], math.hypot(c0[0], c0[1])))
        zz.pose(f, t, (bx, by, b.get("bz", 0.0)), rz0 + b.get("bgiro", 10) + (12 * (1 if idx % 2 else -1) if n > 1 else 0), falando, b.get("emo", "neutro") if k == quem else b.get("emo_outros", "neutro"), b.get("gesto", "nenhum") if k == quem else "nenhum", u)
        zz.root.scale = (max(0.7, min(1.5, b.get("bsc", 0.115 * dm / (1 if n == 1 else 1.2)))),) * 3
        zz.root.keyframe_insert("scale", frame=f)
os.makedirs(OUT, exist_ok=True); t0 = time.time()
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"f_{f:04d}.png"); bpy.ops.render.render(write_still=True)
    if f % 100 == 1: print(f"frame {f}/{N}: {time.time() - t0:.0f}s", flush=True)
print(f"TOTAL {len(list(frames))} frames em {time.time() - t0:.0f}s", flush=True)
