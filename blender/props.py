"""Biblioteca de props 3D low-poly com contorno. criar(ctx, tipo, pos, cor, esc, rot, a, b) -> empty pai com _s/_l/_r."""
import math, random
from mathutils import Vector
PAL = dict(grass=(0.25, 0.62, 0.16), grass2=(0.33, 0.7, 0.2), soil=(0.6, 0.38, 0.2), soil2=(0.42, 0.24, 0.12), rock=(0.5, 0.5, 0.55), sand=(0.9, 0.78, 0.4),
    cream=(0.95, 0.85, 0.65), teal=(0.4, 0.75, 0.7), pink=(0.9, 0.45, 0.55), blue=(0.25, 0.4, 0.8), red=(0.85, 0.2, 0.15), brown=(0.45, 0.25, 0.14), orange=(0.95, 0.5, 0.1),
    trunk=(0.35, 0.2, 0.1), leaf=(0.15, 0.55, 0.15), pine=(0.1, 0.4, 0.2), water=(0.2, 0.55, 0.95), road=(0.12, 0.12, 0.14), line=(0.95, 0.95, 0.9), concrete=(0.7, 0.7, 0.72),
    brick=(0.7, 0.35, 0.28), metal=(0.55, 0.58, 0.65), white=(0.97, 0.97, 0.97), black=(0.04, 0.04, 0.05), yellow=(0.95, 0.8, 0.12), green=(0.15, 0.8, 0.3), glass=(0.6, 0.85, 1.0),
    skin=(0.55, 0.33, 0.18), skin2=(0.45, 0.26, 0.14), vest=(0.95, 0.78, 0.1), hat=(1.0, 0.42, 0.05), hat2=(1.0, 0.62, 0.2), pants=(0.1, 0.5, 0.55), shoe=(0.15, 0.1, 0.08),
    mouth=(0.3, 0.02, 0.03), hill=(0.3, 0.7, 0.25), cloud=(1, 1, 1), door=(0.4, 0.22, 0.1), bag=(0.05, 0.05, 0.07), lilac=(0.6, 0.45, 0.8), skinB=(0.95, 0.75, 0.6), skinC=(0.35, 0.2, 0.12), skinD=(0.85, 0.62, 0.42), hair=(0.12, 0.07, 0.04), hairB=(0.85, 0.65, 0.2), hairC=(0.6, 0.15, 0.1), shirtR=(0.85, 0.15, 0.2), shirtB=(0.2, 0.4, 0.85), shirtG=(0.2, 0.7, 0.35), shirtP=(0.7, 0.35, 0.8), shirtW=(0.95, 0.95, 0.95), shirtK=(0.15, 0.15, 0.18), pantsJ=(0.2, 0.28, 0.5), pantsK=(0.2, 0.2, 0.22), pantsT=(0.7, 0.6, 0.45))
TEXTURAS = dict(grass=(40.0, 0.35, 0.5), grass2=(40.0, 0.35, 0.5), soil=(18.0, 0.3, 0.6), soil2=(18.0, 0.3, 0.6), concrete=(14.0, 0.15, 0.35), white=(10.0, 0.08, 0.2), brick=(6.0, 0.25, 0.7), trunk=(9.0, 0.25, 0.6), leaf=(25.0, 0.3, 0.4), sand=(30.0, 0.2, 0.5))
def _textura(bpy, m, b, v, par):
    """ruido procedural: variacao de cor + relevo (grama, terra, tijolo...) pra sair do visual chapado"""
    esc, var, bump = par; nt = m.node_tree; N = nt.nodes
    tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = esc; no.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["Factor"].default_value = var
    mx.inputs[6].default_value = (*v, 1); mx.inputs[7].default_value = (v[0] * 0.55, v[1] * 0.6, v[2] * 0.55, 1)
    nt.links.new(no.outputs["Fac"], mx.inputs["Factor"]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(no.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
def materiais(bpy):
    out = {}
    for k, v in PAL.items():
        m = bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*v, 1); b.inputs["Roughness"].default_value = 0.85
        if k in TEXTURAS: _textura(bpy, m, b, v, TEXTURAS[k])
        out[k] = m
    return out
def contorno(bpy):
    m = bpy.data.materials.new("contorno"); m.use_nodes = True; m.use_backface_culling = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.02, 0.02, 1); return m
class Ctx:
    def __init__(s, bpy, M, pret): s.bpy, s.M, s.pret = bpy, M, pret; s.pai = None
    def _fin(s, o, m, hull):
        b = s.bpy; b.ops.object.select_all(action="DESELECT"); o.select_set(True); b.context.view_layer.objects.active = o
        b.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(s.M[m])
        if hull:
            o.data.materials.append(s.pret); md = o.modifiers.new("hull", "SOLIDIFY"); md.thickness = hull; md.offset = 1; md.use_flip_normals = True; md.material_offset = 1
        if s.pai: o.parent = s.pai
        return o
    def cube(s, loc, sz, m, hull=0.03, rot=(0, 0, 0)): s.bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = s.bpy.context.object; o.scale = sz; return s._fin(o, m, hull)
    def cyl(s, loc, r, h, m, v=12, hull=0.03, rot=(0, 0, 0)): s.bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot); return s._fin(s.bpy.context.object, m, hull)
    def cone(s, loc, r1, r2, h, m, v=4, hull=0.03, rot=(0, 0, 0)): s.bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot); return s._fin(s.bpy.context.object, m, hull)
    def ball(s, loc, r, m, sub=2, sz=(1, 1, 1), hull=0.03, smooth=False):
        s.bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = s.bpy.context.object; o.scale = sz; s._fin(o, m, hull)
        if smooth: s.bpy.ops.object.shade_smooth()
        return o
    def vazio(s, nome="p"):
        e = s.bpy.data.objects.new(nome, None); s.bpy.context.collection.objects.link(e); return e

def base(c, tipo):
    random.seed(3)
    c.pai = None
    c.cube((0, 0, -0.3), (40, 40, 0.3), "grass", 0)
    for x, y in [(-30, 38), (-10, 42), (14, 40), (34, 36)]: c.ball((x, y, -4), 14, "hill", 3, (1.6, 1, 0.7), 0, True)
    for _ in range(40):
        x, y = random.uniform(-18, 18), random.uniform(-14, 22)
        if random.random() < 0.5: c.ball((x, y, 0.05), random.uniform(0.25, 0.6), "grass2", 1, (1, 1, 0.55), 0)
    for _ in range(14):
        x, y = random.uniform(-26, 26), random.uniform(16, 34); c.cyl((x, y, 0.6), 0.14, 1.2, "trunk", 6, 0); c.ball((x, y, 1.9), 0.9, "leaf", 2, hull=0)

    _ok = lambda x, y: not (-7 < x < 7 and 0.5 < y < 9)   # zona de acao livre (bichos/props do beat)
    random.seed(21)   # chao rico: remendos de terra, pedras, flores, arbustos, cerca (nao deixa o gramado vazio)
    for _ in range(9):
        x, y = random.uniform(-14, 14), random.uniform(-9, 15)
        if not _ok(x, y): continue
        c.ball((x, y, 0.03), random.uniform(0.9, 2.2), "soil", 1, (1, random.uniform(.5, .9), 0.04), 0, True)
    for _ in range(38):
        x, y = random.uniform(-15, 15), random.uniform(-10, 16)
        if not _ok(x, y): continue
        c.ball((x, y, 0.12), random.uniform(0.12, 0.38), "rock", 1, (1, random.uniform(.7, 1.1), random.uniform(.5, .9)), 0.02)
    for _ in range(90):
        x, y = random.uniform(-16, 16), random.uniform(-11, 17)
        if not _ok(x, y): continue
        fl = random.choice(["yellow", "white", "pink", "orange", "red"])
        c.cyl((x, y, 0.1), 0.012, 0.2, "leaf", 4, 0); c.ball((x, y, 0.22), 0.07, fl, 1, hull=0)
    for _ in range(16):
        x, y = random.uniform(-15, 15), random.uniform(-8, 16)
        if not _ok(x, y): continue
        r = random.uniform(.3, .6); c.ball((x, y, r * .5), r, "leaf", 2, (1, 1, .8), 0.03, True)
    for gx in range(-6, 7):
        x = gx * 1.1; c.cyl((x, -9.5, 0.28), 0.04, 0.56, "trunk", 5, 0)
        if gx < 6: c.cube((x + .55, -9.5, 0.4), (0.56, 0.025, 0.05), "trunk", 0); c.cube((x + .55, -9.5, 0.22), (0.56, 0.025, 0.05), "trunk", 0)
    # --- fundo leve: uma fileira de casas ao longe e arvores nas laterais (sem ruas/predios que poluam o quadro)
    random.seed(11)
    cores = ["cream", "red", "blue", "sand", "yellow"]
    for gx in (range(-6, 7) if tipo != "fazenda" else []):
        x = gx * 3.0 + random.uniform(-.3, .3); y = 17 + random.uniform(-.6, .6); w = random.choice(cores); sc = random.uniform(0.9, 1.2)
        c.cube((x, y, 0.4 * sc), (0.75 * sc, 0.7 * sc, 0.4 * sc), w, 0); c.cone((x, y, 1.05 * sc), 1.0 * sc, 0.05, 0.7 * sc, "red" if w != "red" else "brown", 4, hull=0, rot=(0, 0, 0.785))
    for _ in range(40):
        x, y = random.choice((-1, 1)) * random.uniform(6.0, 13), random.uniform(-4, 15)
        c.cyl((x, y, 0.4), 0.08, 0.8, "trunk", 5, 0); c.ball((x, y, 1.1), 0.5, "leaf", 1, hull=0, smooth=True)
    if tipo == "fazenda":   # fundo de fazenda: mata fechada + silo ao longe (sem casinhas de vila)
        for _ in range(46):
            x, y = random.uniform(-30, 30), random.uniform(15, 24); h = random.uniform(1.6, 2.8)
            c.cyl((x, y, h / 2), 0.16, h, "trunk", 5, 0); c.ball((x, y, h + 0.5), random.uniform(1.0, 1.7), "leaf", 2, hull=0, smooth=True)
        c.cyl((-12, 14, 2.2), 1.0, 4.4, "metal", 14, 0.02); c.cone((-12, 14, 5.1), 1.1, 0.05, 1.4, "red", 14, hull=0)
    for _ in range(7):
        x, y, z = random.uniform(-16, 16), random.uniform(10, 30), random.uniform(7, 10)
        for k in range(3): c.ball((x + k * 1.1, y, z + (0.3 if k == 1 else 0)), random.uniform(0.9, 1.3), "cloud", 2, (1.5, 1, 0.7), 0, True)
    if tipo == "corte":
        c.cube((0, 0, -0.9), (14, 6, 0.3), "grass", 0); c.cube((0, 0, -1.6), (14, 6, 0.4), "soil", 0); c.cube((0, 0, -2.8), (14, 6, 0.8), "soil2", 0); c.cube((0, 0, -4.0), (14, 6, 0.4), "rock", 0)
def criar(c, tipo, pos, cor=None, esc=1.0, rot=0, a=None, b=None):
    pai = c.vazio(tipo); c.pai = pai; x, y = pos[0], pos[1]; z0 = pos[2] if len(pos) > 2 else 0.0
    f = globals()["_" + tipo]; f(c, cor, a, b); c.pai = None
    pai["_s"] = (esc, esc, esc); pai["_l"] = (x, y, z0); pai["_r"] = (0, 0, math.radians(rot))
    pai.scale = (0.0001,) * 3; pai.location = (x, y, z0); return pai

ANIMAIS = dict(vaca=("Cow", 0.95), cavalo=("Horse", 1.3), porco=("Pig", 0.6), ovelha=("Sheep", 0.7), cachorro=("Pug", 0.4), lhama=("Llama", 1.1), zebra=("Zebra", 1.25))
def _bicho(c, nome, anim):
    """Importa bicho riggado CC0 (Quaternius) de assets/animais/*.blend, ajusta tamanho e deixa a animacao em loop."""
    import os
    arq, alt = ANIMAIS[nome]; bpy = c.bpy
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "animais", arq + ".blend")
    with bpy.data.libraries.load(f) as (src, dst): dst.objects = list(src.objects); dst.actions = list(src.actions)
    objs = [o for o in dst.objects if o is not None]
    for o in objs: bpy.context.collection.objects.link(o)
    malha = [o for o in objs if o.type == "MESH"]; arm = [o for o in objs if o.type == "ARMATURE"]
    h = max([m.dimensions.z for m in malha] or [1.0]); k = alt / h
    raiz = [o for o in objs if o.parent is None]
    for r in raiz: r.parent = c.pai; r.scale = (k, k, k); r.rotation_euler = (0, 0, 0)
    nomeanim = anim if isinstance(anim, str) else "Idle"
    ac = [a for a in dst.actions if a and a.name.split(".")[0] == nomeanim] or [a for a in dst.actions if a and a.name.split(".")[0] == "Idle"]
    for r in arm:
        if ac:
            r.animation_data_create(); r.animation_data.action = ac[0]
            for fc in ac[0].fcurves:
                if not any(m.type == "CYCLES" for m in fc.modifiers): fc.modifiers.new("CYCLES")
    for m in malha:
        for sl in m.material_slots:
            if sl.material: sl.material.use_backface_culling = False

def _casa(c, cor, a, b):
    w = cor or "cream"; c.cube((0, 0, 0.55), (0.9, 0.8, 0.55), w); c.cone((0, 0, 1.55), 1.3, 0.05, 0.9, "red" if cor != "red" else "brown", 4, rot=(0, 0, math.radians(45)))
    c.cube((0, -0.81, 0.35), (0.22, 0.03, 0.35), "door", 0.02); c.cube((0.5, -0.81, 0.7), (0.2, 0.03, 0.2), "glass", 0.02); c.cube((-0.5, -0.81, 0.7), (0.2, 0.03, 0.2), "glass", 0.02)
def _predio(c, cor, a, b):
    c.cube((0, 0, 1.6), (0.8, 0.8, 1.6), cor or "concrete")
    for k in range(4):
        for sx in (-0.4, 0.4): c.cube((sx, -0.81, 0.6 + k * 0.7), (0.18, 0.02, 0.2), "glass", 0.015)
def _arvore(c, cor, a, b): c.cyl((0, 0, 0.5), 0.13, 1.0, "trunk", 7); c.ball((0, 0, 1.5), 0.75, cor or "leaf", 2, hull=0.03, smooth=True)
def _pinheiro(c, cor, a, b):
    c.cyl((0, 0, 0.3), 0.12, 0.6, "trunk", 6)
    for k, r in enumerate((0.8, 0.6, 0.4)): c.cone((0, 0, 0.9 + k * 0.5), r, 0.05, 0.8, "pine", 7)
def _moita(c, cor, a, b): c.ball((0, 0, 0.3), 0.45, cor or "grass2", 2, (1, 1, 0.7), smooth=True)
def _caixa_dagua(c, cor, a, b):
    for sx in (-0.5, 0.5):
        for sy in (-0.5, 0.5): c.cyl((sx, sy, 0.8), 0.07, 1.6, "brick", 6)
    c.cyl((0, 0, 2.1), 0.85, 1.2, "concrete", 18); c.cyl((0, 0, 2.55), 0.88, 0.1, "blue", 18); c.cone((0, 0, 2.85), 0.88, 0.1, 0.5, "metal", 18)
def _cano(c, cor, a, b):
    A = Vector(a or (0, 0, 0.2)); B = Vector(b or (3, 0, 0.2)); d = B - A; L = d.length; mid = (A + B) / 2
    q = d.to_track_quat("Z", "Y"); e = q.to_euler()
    c.cyl(tuple(mid - Vector(c.pai.location)) if False else tuple(mid), 0.12, L, cor or "blue", 10, rot=tuple(e))
def _seta(c, cor, a, b):
    A = Vector(a or (0, 0, 1)); B = Vector(b or (2, 0, 1)); d = B - A; L = d.length; e = d.to_track_quat("Z", "Y").to_euler(); m = cor or "green"
    c.cyl(tuple(A + d * 0.4), 0.06, L * 0.8, m, 8, 0.02, rot=tuple(e)); c.cone(tuple(A + d * 0.9), 0.17, 0.0, min(L * 0.2, 0.5), m, 8, 0.02, rot=tuple(e))
def _caminhao(c, cor, a, b):
    c.cube((0.4, 0, 0.6), (1.0, 0.5, 0.45), cor or "orange"); c.cube((-0.9, 0, 0.5), (0.4, 0.5, 0.35), "white")
    c.cube((-1.0, 0, 0.8), (0.2, 0.45, 0.18), "glass", 0.015)
    for x in (-0.9, 0.0, 0.9): 
        for s in (-0.52, 0.52): c.cyl((x, s, 0.2), 0.2, 0.15, "black", 10, 0.02, rot=(math.pi / 2, 0, 0))
def _fabrica(c, cor, a, b):
    c.cube((0, 0, 0.7), (1.4, 0.9, 0.7), "concrete"); c.cube((0, 0, 1.45), (1.4, 0.9, 0.08), "blue")
    for x in (-0.8, -0.3): c.cyl((x, 0.2, 1.9), 0.14, 1.6, "white", 10); c.cyl((x, 0.2, 2.35), 0.145, 0.2, "red", 10)
def _vaca(c, cor, a, b):
    c.cube((0, 0, 0.5), (0.45, 0.25, 0.22), "white"); c.cube((0.18, -0.26, 0.5), (0.14, 0.02, 0.1), "black", 0); c.cube((0.5, 0, 0.62), (0.16, 0.16, 0.16), "white")
    for sx in (-0.3, 0.3):
        for sy in (-0.15, 0.15): c.cyl((sx, sy, 0.15), 0.04, 0.3, "black", 6, 0.015)
def _muro(c, cor, a, b):
    c.cube((0, 0, 1.0), (2.0, 0.22, 1.0), cor or "brick")
    for k in range(6): c.cube((0, -0.23, 0.2 + k * 0.33), (2.0, 0.005, 0.01), "black", 0)
def _poste(c, cor, a, b): c.cyl((0, 0, 1.2), 0.05, 2.4, "brown", 6); c.cube((0, 0, 2.3), (0.5, 0.04, 0.04), "brown", 0.015); c.ball((0, 0, 2.55), 0.08, "yellow", 1, hull=0.015)
def _estaca(c, cor, a, b): c.cyl((0, 0, 0), 0.18, a or 3.0, cor or "concrete", 10)
def _rio(c, cor, a, b): c.cube((0, 0, 0.0), (a or 14, b or 1.2, 0.04), "water", 0.0)
def _estrada(c, cor, a, b):
    c.cube((0, 0, 0.0), (a or 14, 0.9, 0.04), "road", 0)
    for k in range(int((a or 14))): c.cube((-(a or 14) + 1 + k * 2, 0, 0.05), (0.5, 0.04, 0.01), "line", 0)
def _lixo(c, cor, a, b):
    for x, y, r in [(0, 0, 0.3), (0.35, 0.1, 0.25), (-0.3, 0.15, 0.27), (0.05, -0.3, 0.24)]: c.ball((x, y, r), r, "bag", 2, hull=0.02, smooth=True)
def _terra(c, cor, a, b): c.cube((0, 0, 0.1), (a or 1.5, b or 1.5, 0.1), cor or "soil", 0.02)
def _lote(c, cor, a, b): c.cube((0, 0, 0.04), (a or 1.2, b or 1.2, 0.04), cor or "sand", 0.015)
def _escada(c, cor, a, b):
    for k in range(5): c.cube((0, 0.0 + k * 0.3, 0.12 + k * 0.15), (0.6, 0.15, 0.12 + k * 0.15), cor or "concrete", 0.02)

def _carro(c, cor, a, b):
    c.cube((0, 0, 0.35), (0.9, 0.45, 0.25), cor or "red"); c.cube((-0.1, 0, 0.7), (0.5, 0.4, 0.2), "glass")
    for x in (-0.55, 0.55):
        for sy in (-0.47, 0.47): c.cyl((x, sy, 0.2), 0.18, 0.12, "black", 10, 0.02, rot=(math.pi / 2, 0, 0))
def _flor(c, cor, a, b):
    c.cyl((0, 0, 0.15), 0.02, 0.3, "green", 5, 0); c.ball((0, 0, 0.33), 0.09, cor or "pink", 1, hull=0.01)
def _banco(c, cor, a, b):
    c.cube((0, 0, 0.3), (0.6, 0.2, 0.05), "brown", 0.02); c.cube((0, 0.18, 0.55), (0.6, 0.04, 0.2), "brown", 0.02)
    for x in (-0.5, 0.5): c.cube((x, 0, 0.15), (0.05, 0.18, 0.15), "black", 0.015)
def _cerca(c, cor, a, b):
    for k in range(7): c.cube((-1.5 + k * 0.5, 0, 0.35), (0.05, 0.04, 0.35), "white", 0.015)
    c.cube((0, 0, 0.5), (1.7, 0.03, 0.04), "white", 0.015)
def _hidrante(c, cor, a, b): c.cyl((0, 0, 0.3), 0.14, 0.6, "red", 8); c.ball((0, 0, 0.62), 0.14, "red", 1)
def _bloco(c, cor, a, b): s = a if isinstance(a, (list, tuple)) else [a or 1, b or 1, 1]; c.cube((0, 0, s[2] / 2), (s[0] / 2, s[1] / 2, s[2] / 2), cor or "concrete")
def _cilindro(c, cor, a, b): c.cyl((0, 0, (b or 1.5) / 2), a or 0.5, b or 1.5, cor or "metal", 16)
def _esfera(c, cor, a, b): c.ball((0, 0, a or 0.5), a or 0.5, cor or "orange", 3, smooth=True)
def _ponte(c, cor, a, b):
    c.cube((0, 0, 0.9), (3.0, 0.7, 0.12), "concrete")
    for x in (-2.4, 0, 2.4): c.cube((x, 0, 0.45), (0.2, 0.5, 0.45), "concrete")
    for sx in (-1, 1): c.cube((0, sx * 0.7, 1.15), (3.0, 0.04, 0.2), "white", 0.015)
def _torre_eletrica(c, cor, a, b):
    c.cone((0, 0, 1.3), 0.7, 0.08, 2.6, "metal", 4, rot=(0, 0, math.radians(45)))
    for z in (1.8, 2.3): c.cube((0, 0, z), (0.9, 0.04, 0.04), "metal", 0.015)
def _painel_solar(c, cor, a, b):
    c.cube((0, 0, 0.55), (0.9, 0.55, 0.04), "blue", 0.02, rot=(math.radians(-30), 0, 0)); c.cyl((0, 0.15, 0.25), 0.05, 0.5, "metal", 6, 0.015)
def _barragem(c, cor, a, b):
    c.cube((0, 0, 0.9), (3.0, 0.5, 0.9), "concrete"); c.cube((0, 2.0, 0.3), (3.0, 2.0, 0.3), "water", 0)
def _subestacao(c, cor, a, b):
    c.cube((0, 0, 0.05), (1.3, 1.0, 0.05), "concrete", 0.015)
    for x in (-0.7, 0, 0.7): c.cyl((x, 0, 0.55), 0.25, 0.9, "metal", 10); c.cyl((x, 0, 1.1), 0.1, 0.2, "orange", 8, 0.015)
def _bueiro(c, cor, a, b): c.cyl((0, 0, 0.03), 0.3, 0.06, "metal", 14, 0.02)
def _tijolo(c, cor, a, b):
    for k in range(4):
        for j in range(3): c.cube((-0.6 + j * 0.6 + (0.3 if k % 2 else 0), 0, 0.15 + k * 0.3), (0.28, 0.2, 0.14), "brick", 0.015)

def _canoL(c, cor, a, b):
    """cano em L: a -> (b.x, a.y) -> b, com juncao esferica. a,b = [x,y,z]"""
    A = Vector(a); B = Vector(b); M = Vector((B.x, A.y, A.z)); m = cor or "blue"
    for P1, P2 in ((A, M), (M, B)):
        d = P2 - P1
        if d.length < 0.05: continue
        c.cyl(tuple((P1 + P2) / 2), 0.12, d.length, m, 10, rot=tuple(d.to_track_quat("Z", "Y").to_euler()))
    c.ball(tuple(M), 0.15, m, 2, hull=0.025, smooth=True)
def _barril(c, cor, a, b): c.cyl((0, 0, 0.35), 0.28, 0.7, cor or "brown", 12); c.cyl((0, 0, 0.45), 0.29, 0.05, "black", 12, 0.0); c.cyl((0, 0, 0.25), 0.29, 0.05, "black", 12, 0.0)
def _vela(c, cor, a, b): c.cyl((0, 0, 0.15), 0.05, 0.3, "white", 8, 0.015); c.ball((0, 0, 0.36), 0.05, "yellow", 1, (1, 1, 1.4), 0.0)
def _porao(c, cor, a, b):
    """sala em corte (frente aberta p/ camera em -y): piso, paredes de tijolo, teto. Interior em z 0..2"""
    W, D, H = 2.6, 1.8, 2.0
    c.cube((0, 0, 0.0), (W, D, 0.1), "soil2", 0.02)
    c.cube((0, D, H / 2 + 0.1), (W, 0.1, H / 2), "brick", 0.02)
    for sx in (-1, 1): c.cube((sx * W, 0, H / 2 + 0.1), (0.1, D, H / 2), "brick", 0.02)
    c.cube((0, D - 0.15, 0.9), (0.45, 0.05, 0.9), "door", 0.02)
    c.cube((-W + 0.12, 0, H - 0.3), (0.03, 0.3, 0.2), "glass", 0.015)

# ---------- pontes (vao centrado na origem, tabuleiro em z=1.0; a = vao total, default 8) ----------
def _barra(c, A, B, r, m, v=8, hull=0.02):
    A = Vector(A); B = Vector(B); d = B - A
    return c.cyl(tuple((A + B) / 2), r, d.length, m, v, hull, rot=tuple(d.to_track_quat("Z", "Y").to_euler()))
def _vale(c, cor, a, b):
    g = a or 8.0
    for sx in (-1, 1):
        c.cube((sx * (g / 2 + 3), 0, 0.45), (3, 6, 0.45), "soil", 0.0); c.cube((sx * (g / 2 + 3), 0, 0.95), (3, 6, 0.05), "grass", 0.0)
    c.cube((0, 0, 0.12), (g / 2, 6, 0.02), "water", 0.0)
def _ponte_viga(c, cor, a, b):
    g = a or 8.0; c.cube((0, 0, 1.0), (g / 2 + 0.6, 0.9, 0.08), "concrete")
    for sx in (-1, 1): c.cube((0, sx * 0.88, 1.2), (g / 2 + 0.6, 0.03, 0.12), "white", 0.012)
    for x in (-g / 6, g / 6): c.cyl((x, 0, 0.5), 0.28, 1.0, "concrete", 12)
def _ponte_arco(c, cor, a, b):
    g = a or 8.0; h = g * 0.32; c.cube((0, 0, 1.0), (g / 2 + 0.6, 0.9, 0.08), "concrete")
    pts = [(math.cos(math.pi * (1 - k / 14)) * g / 2, 1.05 + math.sin(math.pi * k / 14) * h) for k in range(15)]
    for sy in (-0.8, 0.8):
        for (x1, z1), (x2, z2) in zip(pts, pts[1:]): _barra(c, (x1, sy, z1), (x2, sy, z2), 0.1, cor or "red", 6)
        for x, z in pts[1:-1]: _barra(c, (x, sy, 1.05), (x, sy, z), 0.025, "white", 4, 0.0)
def _ponte_suspensa(c, cor, a, b):
    g = a or 8.0; c.cube((0, 0, 1.0), (g / 2 + 0.6, 0.9, 0.08), "concrete"); H = 3.6
    for sx in (-1, 1):
        for sy in (-0.85, 0.85): c.cube((sx * g / 3, sy, H / 2), (0.14, 0.14, H / 2), cor or "red")
        c.cube((sx * g / 3, 0, H - 0.1), (0.14, 0.95, 0.1), cor or "red")
    for sy in (-0.85, 0.85):
        pts = []
        for k in range(21):
            x = -g / 2 - 0.5 + k * (g + 1) / 20; u = x / (g / 3)
            z = 1.15 + (H - 1.15) * (u * u) if abs(u) <= 1 else H + (abs(u) - 1) * -1.5 * (1 if True else 0)
            pts.append((x, z))
        pts = [(x, max(1.1, z if abs(x) <= g / 3 else H - (abs(x) - g / 3) * (H - 1.1) / (g / 6 + 0.5))) for x, z in pts]
        for (x1, z1), (x2, z2) in zip(pts, pts[1:]): _barra(c, (x1, sy, z1), (x2, sy, z2), 0.04, "white", 5, 0.01)
        for x, z in pts[2:-2:2]: _barra(c, (x, sy, 1.05), (x, sy, z), 0.015, "white", 4, 0.0)
def _trelica(c, cor, a, b):
    g = a or 8.0; n = 8; w = g / n; hh = 1.3; m = cor or "yellow"
    c.cube((0, 0, 1.0), (g / 2 + 0.4, 0.9, 0.08), "concrete")
    for sy in (-0.85, 0.85):
        _barra(c, (-g / 2, sy, 1.05), (g / 2, sy, 1.05), 0.06, m, 6); _barra(c, (-g / 2, sy, 1.05 + hh), (g / 2, sy, 1.05 + hh), 0.06, m, 6)
        for k in range(n + 1): _barra(c, (-g / 2 + k * w, sy, 1.05), (-g / 2 + k * w, sy, 1.05 + hh), 0.04, m, 5, 0.012)
        for k in range(n):
            x0 = -g / 2 + k * w
            _barra(c, (x0, sy, 1.05), (x0 + w, sy, 1.05 + hh), 0.035, m, 5, 0.012) if k % 2 == 0 else _barra(c, (x0, sy, 1.05 + hh), (x0 + w, sy, 1.05), 0.035, m, 5, 0.012)
    for x in (-g / 6, g / 6): c.cyl((x, 0, 0.5), 0.28, 1.0, "concrete", 12)
def _faixas(c, cor, a, b):  # marcacao da pista sobre o tabuleiro
    g = a or 8.0
    for k in range(int(g)): c.cube((-g / 2 + 0.5 + k, 0, 1.085), (0.25, 0.04, 0.005), "line", 0)

def _telhado(c, cor, a, b): c.cone((0, 0, 0), (a or 1.9), 0.05, (b or 1.0), cor or "red", 4, rot=(0, 0, math.radians(45)))
def _corte_solo(c, cor, a, b):
    """fatia de solo em camadas (grama / terra / rocha) pra mostrar a fundacao por dentro"""
    c.cube((0, 0, 1.2), (0.9, 0.35, 0.08), "grass", 0.02); c.cube((0, 0, 0.8), (0.9, 0.35, 0.35), "soil", 0.02); c.cube((0, 0, 0.2), (0.9, 0.35, 0.25), "rock", 0.02)

# ---------- biblioteca de modelos prontos (construcao / casa / energia) ----------
def _buraco(c, cor, a, b):
    w, d = (a or 2.4) / 2, (b or 2.4) / 2
    c.cube((0, 0, 0.03), (w + 0.25, d + 0.25, 0.03), "soil", 0.0); c.cube((0, 0, 0.06), (w, d, 0.03), "soil2", 0.0)
    for sx in (-1, 1): c.cube((sx * (w + 0.3), 0, 0.1), (0.1, d + 0.3, 0.1), "soil2", 0.0)
def _piscina(c, cor, a, b):   # borda de concreto + agua azul (a=largura, b=profundidade em y)
    w, d = (a or 2.4) / 2, (b or 1.6) / 2
    c.cube((0, 0, 0.12), (w + 0.25, d + 0.25, 0.12), "white", 0.02)
    c.cube((0, 0, 0.26), (w, d, 0.02), "water", 0.0)
    for k in range(3): c.cube((-w + 0.1, d * (k - 1) * 0.6, 0.34), (0.03, 0.03, 0.16), "metal", 0.0)   # escada
def _bomba(c, cor, a, b):
    c.cube((0, 0, 0.25), (0.35, 0.25, 0.25), cor or "blue"); c.cyl((0.45, 0, 0.3), 0.18, 0.5, "metal", 12, rot=(0, math.pi / 2, 0)); c.cube((0, 0, 0.55), (0.12, 0.12, 0.05), "black", 0.0)
    c.cyl((-0.1, 0, 0.8), 0.07, 0.6, "blue", 8)
def _betoneira(c, cor, a, b):
    c.cone((0, 0, 0.75), 0.45, 0.2, 0.8, "orange", 12, rot=(0.5, 0, 0)); 
    for sx in (-1, 1): c.cube((sx * 0.35, 0, 0.25), (0.04, 0.3, 0.25), "metal", 0.0)
    c.cyl((0, 0, 0.1), 0.35, 0.1, "black", 12, 0.0)
def _quadro(c, cor, a, b):   # quadro de luz com disjuntores
    c.cube((0, 0, 0.7), (0.4, 0.1, 0.55), "metal"); c.cube((0, -0.11, 0.7), (0.32, 0.02, 0.47), "white", 0.0)
    for k in range(4): c.cube((-0.21 + k * 0.14, -0.13, 0.75), (0.04, 0.02, 0.1), "green" if k % 2 else "red", 0.0)
    c.cyl((0, 0, 0.1), 0.05, 0.2, "black", 6, 0.0)
def _lampada(c, cor, a, b):
    c.cyl((0, 0, 1.0), 0.015, 0.5, "black", 5, 0.0); c.ball((0, 0, 0.7), 0.14, "yellow", 2, smooth=True, hull=0.0); c.cyl((0, 0, 0.84), 0.06, 0.06, "metal", 8, 0.0)
def _inversor(c, cor, a, b):
    c.cube((0, 0, 0.45), (0.4, 0.15, 0.3), "white"); c.cube((0, -0.16, 0.5), (0.25, 0.02, 0.12), "glass", 0.0)
    for k in range(3): c.ball((-0.15 + k * 0.15, -0.17, 0.3), 0.025, "green" if k else "yellow", 1, hull=0.0)
def _bateria(c, cor, a, b):
    c.cube((0, 0, 0.3), (0.35, 0.2, 0.3), "green"); c.cube((0, -0.21, 0.35), (0.2, 0.01, 0.05), "black", 0.0)
    for sx in (-1, 1): c.cyl((sx * 0.2, 0, 0.64), 0.04, 0.08, "metal", 6, 0.0)
def _saco(c, cor, a, b):   # pilha de sacos de cimento
    for k, (x, z) in enumerate(((-0.25, 0.1), (0.25, 0.1), (0, 0.3))): c.cube((x, 0, z), (0.22, 0.14, 0.1), "sand" if k != 1 else "cream")
def _pilha_tijolo(c, cor, a, b):
    for r in range(4):
        for k in range(3 - (r % 2)): c.cube((-0.3 + k * 0.3 + (0.15 if r % 2 else 0), 0, 0.07 + r * 0.14), (0.13, 0.09, 0.065), "brick", 0.01)
def _carrinho(c, cor, a, b):
    c.cube((0, 0, 0.3), (0.3, 0.2, 0.12), "metal"); c.cyl((0.3, 0, 0.15), 0.12, 0.08, "black", 10, 0.0, rot=(math.pi / 2, 0, 0))
    for sy in (-1, 1): c.cube((-0.4, sy * 0.15, 0.35), (0.2, 0.02, 0.02), "brown", 0.0)
def _andaime(c, cor, a, b):
    for sx in (-0.5, 0.5):
        for sy in (-0.2, 0.2): c.cyl((sx, sy, 0.8), 0.03, 1.6, "metal", 6, 0.0)
    for z in (0.5, 1.1): c.cube((0, 0, z), (0.55, 0.25, 0.02), "wood" if False else "brown", 0.0)
def _chuveiro(c, cor, a, b): c.cyl((0, 0, 0.9), 0.025, 1.8, "metal", 6, 0.0); c.cone((0, 0, 1.75), 0.18, 0.05, 0.1, "metal", 10, 0.0)
def _gerador(c, cor, a, b):
    c.cube((0, 0, 0.35), (0.5, 0.3, 0.3), "orange"); c.cyl((0.65, 0, 0.35), 0.22, 0.5, "metal", 12, rot=(0, math.pi / 2, 0)); c.cyl((-0.3, 0, 0.8), 0.04, 0.4, "black", 6, 0.0)

def _paineis_telhado(c, cor, a, b):
    """3 paineis deitados na agua da frente do telhado da 'casa' esc 1.5 em (0,4): coords locais ao pos [0,4,0.01]"""
    th = math.radians(44.4)
    for x, y, z, hx in ((-0.45, -1.04, 2.06, 0.4), (0.45, -1.04, 2.06, 0.4), (0.0, -0.55, 2.53, 0.25)):
        c.cube((x, y + 0.0, z), (hx, 0.3, 0.02), "blue", 0.01, rot=(th, 0, 0))

def _vaca3d(c, cor, a, b): _bicho(c, "vaca", a)
def _cavalo(c, cor, a, b): _bicho(c, "cavalo", a)
def _porco(c, cor, a, b): _bicho(c, "porco", a)
def _ovelha(c, cor, a, b): _bicho(c, "ovelha", a)
def _cachorro(c, cor, a, b): _bicho(c, "cachorro", a)
def _lhama(c, cor, a, b): _bicho(c, "lhama", a)
def _zebra(c, cor, a, b): _bicho(c, "zebra", a)

def _celeiro(c, cor, a, b):
    """Celeiro de verdade: corpo vermelho largo, telhado de duas aguas, porta grande com X branco, janela do palheiro, vigas brancas."""
    c.cube((0, 0, 0.9), (1.5, 1.1, 0.9), "red")
    # telhado duas aguas (prisma): duas placas inclinadas
    for sy in (-1, 1): c.cube((0, sy * 0.62, 2.0), (1.65, 0.78, 0.07), "brown", 0.03, rot=(sy * math.radians(-38), 0, 0))
    c.cube((0, 0, 2.38), (1.68, 0.07, 0.07), "brown", 0.02)
    # frente (y negativo): porta dupla com X
    fy = -1.12
    c.cube((0, fy, 0.7), (0.62, 0.03, 0.7), "white", 0.02); c.cube((0, fy - 0.01, 0.7), (0.54, 0.03, 0.62), "red", 0.0)
    for s in (-1, 1): c.cube((0, fy - 0.03, 0.7), (0.75, 0.025, 0.035), "white", 0.0, rot=(0, math.radians(s * 48), 0)) if False else c.cube((0, fy - 0.03, 0.7), (0.035, 0.025, 0.85), "white", 0.0, rot=(0, math.radians(s * 40), 0))
    c.cube((0, fy - 0.03, 0.7), (0.025, 0.025, 0.66), "white", 0.0)
    c.cube((0, fy, 1.72), (0.3, 0.03, 0.3), "white", 0.02); c.cube((0, fy - 0.01, 1.72), (0.24, 0.03, 0.24), "door", 0.0)   # janela do palheiro
    for sx in (-1.5, 1.5): c.cube((sx, fy, 0.9), (0.06, 0.04, 0.9), "white", 0.01)
    c.cube((0, fy, 0.03), (1.5, 0.04, 0.03), "white", 0.01)
def _feno(c, cor, a, b):
    c.cyl((0, 0, 0.45), 0.5, 0.8, "yellow", 14, 0.03, rot=(math.radians(90), 0, 0)); c.cyl((0, 0, 0.45), 0.505, 0.02, "sand", 14, 0.0, rot=(math.radians(90), 0, 0))
    c.cyl((0, -0.4, 0.45), 0.2, 0.02, "sand", 12, 0.0, rot=(math.radians(90), 0, 0))
def _bebedouro(c, cor, a, b):
    c.cube((0, 0, 0.3), (0.9, 0.3, 0.3), "brown", 0.03); c.cube((0, 0, 0.58), (0.8, 0.22, 0.03), "water", 0.0)
    for sx in (-0.8, 0.8): c.cube((sx, 0, 0.12), (0.06, 0.25, 0.12), "trunk", 0.01)
