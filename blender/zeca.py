"""Zeca: mascote 3D procedural (capacete laranja, camiseta amarela, bermuda azul-petroleo, chinelo). Expressoes + gestos.
Uso: import zeca; z = zeca.Zeca(bpy, mats_fn); z.pose(f, ...)"""
import math

class Zeca:
    def __init__(self, bpy, M, pret, escala=1.0, look=None):
        L = dict(skin="skin", skin2="skin2", vest="vest", pants="pants", hat="hat", hat2="hat2", cabelo=None, shoe="shoe"); L.update(look or {}); self.L = L
        self.bpy = bpy; self.M = M; self.pret = pret
        self.root = self._e("zeca"); self.root.scale = (escala,) * 3
        self.corpo = self._e("corpo", (0, 0, 0), self.root)            # squash/stretch
        self.cab = self._e("cabeca", (0, 0, 0.92), self.corpo)         # pivo do pescoco
        # tronco
        self._ch(self._cyl((0, 0, 0.62), 0.27, 0.46, L["vest"], 14), self.corpo, smooth=True)
        self._ch(self._cyl((0, 0, 0.42), 0.285, 0.06, L["pants"], 14), self.corpo)
        # cabeca grande
        self._ch(self._ball((0, 0, 0.36), 0.40, L["skin"], 3, (1.0, 0.95, 0.95)), self.cab, smooth=True)
        for sx in (-1, 1):
            self._ch(self._ball((sx * 0.39, 0, 0.33), 0.08, L["skin"], 2, (0.5, 0.8, 1)), self.cab, smooth=True)  # orelhas
        # capacete
        if L["cabelo"]:
            self._ch(self._ball((0, -0.03, 0.5), 0.42, L["cabelo"], 3, (1, 1.0, 0.75)), self.cab, smooth=True)
        else:
            self._ch(self._ball((0, -0.01, 0.52), 0.43, L["hat"], 3, (1, 1.0, 0.72)), self.cab, smooth=True)
            self._ch(self._cyl((0, 0.16, 0.52), 0.46, 0.04, L["hat"], 20, hull=0.03), self.cab)
            self._ch(self._cube((0, -0.01, 0.66), (0.05, 0.45, 0.06), L["hat2"], 0), self.cab)
        # olhos: pivo para piscar/escala
        self.olho = {}; self.pup = {}; self.sobr = {}
        for sx in (-1, 1):
            pv = self._e("olho", (sx * 0.15, 0.36, 0.36), self.cab)
            self._ch(self._ball((0, 0, 0), 0.09, "white", 3, (1, 0.55, 1.15), hull=0), pv, smooth=True)
            p = self._e("pup", (0, 0.045, 0), pv); self._ch(self._ball((0, 0, 0), 0.05, "black", 2, (1, 0.5, 1), hull=0), p, smooth=True)
            self.olho[sx] = pv; self.pup[sx] = p
            sb = self._e("sob", (sx * 0.15, 0.37, 0.5), self.cab); self._ch(self._cube((0, 0, 0), (0.1, 0.02, 0.022), "black", 0), sb); self.sobr[sx] = sb
        self._ch(self._ball((0, 0.39, 0.3), 0.035, L["skin2"], 2, (1, 0.9, 0.9), hull=0), self.cab)  # nariz
        self.boca = self._e("boca", (0, 0.37, 0.18), self.cab)
        self._ch(self._ball((0, 0, 0), 0.075, "mouth", 2, (1.3, 0.3, 0.7), hull=0), self.boca)
        # bracos e pernas com pivos
        self.braco = {}; self.perna = {}
        for sx in (-1, 1):
            s = self._e("ombro", (sx * 0.32, 0, 0.8), self.corpo)
            self._ch(self._cyl((0, 0, -0.22), 0.075, 0.46, L["skin"], 8), s); self._ch(self._ball((0, 0, -0.46), 0.10, L["skin"], 2), s, smooth=True)
            self._ch(self._cyl((0, 0, 0.0), 0.095, 0.14, L["vest"], 8), s)
            self.braco[sx] = s
            h = self._e("quadril", (sx * 0.13, 0, 0.4), self.root)
            self._ch(self._cyl((0, 0, -0.07), 0.115, 0.2, L["pants"], 10), h)
            self._ch(self._cyl((0, 0, -0.2), 0.065, 0.2, L["skin"], 8), h)
            self._ch(self._cube((0, 0.05, -0.33), (0.1, 0.17, 0.035), "shoe"), h)
            self.perna[sx] = h

    # ---- construtores
    def _e(self, nome, loc=(0, 0, 0), pai=None):
        b = self.bpy; e = b.data.objects.new(nome, None); b.context.collection.objects.link(e); e.location = loc
        if pai: e.parent = pai
        return e
    def _ch(self, o, pai, smooth=False):
        o.parent = pai
        if smooth:
            self.bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); self.bpy.context.view_layer.objects.active = o; self.bpy.ops.object.shade_smooth()
        return o
    def _fin(self, o, m, hull):
        b = self.bpy; b.ops.object.select_all(action="DESELECT"); o.select_set(True); b.context.view_layer.objects.active = o
        b.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.data.materials.append(self.M[m])
        if hull:
            o.data.materials.append(self.pret)
            md = o.modifiers.new("hull", "SOLIDIFY"); md.thickness = hull; md.offset = 1; md.use_flip_normals = True; md.material_offset = 1
        return o
    def _cube(self, loc, s, m, hull=0.025): self.bpy.ops.mesh.primitive_cube_add(location=loc); o = self.bpy.context.object; o.scale = s; return self._fin(o, m, hull)
    def _cyl(self, loc, r, h, m, v=10, hull=0.025): self.bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc); return self._fin(self.bpy.context.object, m, hull)
    def _ball(self, loc, r, m, sub=2, s=(1, 1, 1), hull=0.025): self.bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = self.bpy.context.object; o.scale = s; return self._fin(o, m, hull)

    # ---- animacao
    def pose(self, f, t, loc, rot_z, fala=False, emo="neutro", gesto="nenhum", u=0.0, key=True):
        """emo: neutro, feliz, surpreso, bravo, triste, pensando. gesto: nenhum, acenar, apontar, choque, pular, coracao(maos na cintura), pensar, andar"""
        sin, rad = math.sin, math.radians
        pulo = 0.0; sq = 1.0; lat = {1: 0.0, -1: 0.0}; fw = {1: 0.0, -1: 0.0}; pern = {1: 0.0, -1: 0.0}; incl = 0.0; cabz = 0.0; cabx = 0.0
        resp = 0.012 * sin(t * 3.0)
        if gesto == "acenar": lat[1] = rad(150 + 25 * sin(f * 0.55)) if u > 0.1 else rad(8); lat[-1] = rad(8)
        elif gesto == "apontar": fw[1] = rad(-85); lat[1] = rad(-10); lat[-1] = rad(8); cabz = rad(-14)
        elif gesto == "choque": lat[1] = lat[-1] = rad(135 + 10 * sin(f * 1.4)); sq = 1.0 + 0.06 * sin(f * 1.4); cabx = rad(-8)
        elif gesto == "pular":
            c = abs(sin(f * 0.26)); pulo = 0.55 * c; sq = 1.0 + 0.12 * (c - 0.5); lat[1] = lat[-1] = rad(160 + 10 * sin(f * 0.5))
        elif gesto == "martelar":
            c = max(0.0, sin(f * 0.75)); fw[1] = rad(-40 - 85 * c); lat[1] = rad(-8); lat[-1] = rad(12); fw[-1] = rad(-25); incl = rad(5) * c; pulo = 0.03 * c; cabz = rad(-8)
        elif gesto == "carregar":
            fw[1] = fw[-1] = rad(-70); lat[1] = lat[-1] = rad(-6); incl = rad(3); pulo = 0.02 * abs(sin(f * 0.4))
        elif gesto == "cintura": lat[1] = lat[-1] = rad(35)
        elif gesto == "pensar": fw[1] = rad(-125); lat[1] = rad(-15); lat[-1] = rad(8); cabz = rad(10); cabx = rad(6)
        elif gesto == "andar":
            c = sin(f * 0.45); pern[1] = rad(35) * c; pern[-1] = -rad(35) * c; fw[1] = -rad(30) * c; fw[-1] = rad(30) * c; pulo = 0.05 * abs(c); incl = rad(4); lat[1] = lat[-1] = rad(8)
        else: lat[1] = lat[-1] = rad(8)
        if fala: cabz += rad(5) * sin(f * 0.37); cabx += rad(3) * sin(f * 0.53)
        self.root.location = (loc[0], loc[1], loc[2] + pulo); self.root.rotation_euler = (0, 0, rad(rot_z))
        self.corpo.scale = (1 / math.sqrt(sq + resp), 1 / math.sqrt(sq + resp), sq + resp); self.corpo.rotation_euler = (incl, 0, 0)
        self.cab.rotation_euler = (cabx + getattr(self, 'tilt', 0.0), 0, cabz)
        for sx in (-1, 1):
            self.braco[sx].rotation_euler = (fw[sx], -sx * lat[sx] * -1, 0)
            self.perna[sx].rotation_euler = (pern[sx], 0, 0)
        # olhos / sobrancelhas / boca por emocao
        piscar = 0.12 if (int(t * 24) % 90) in (0, 1, 2) else 1.0
        esc_o, sob_y, sob_rot, bw, bh = 1.0, 0.0, 0.0, 1.3, 0.25
        if emo == "feliz": esc_o = 1.0; sob_y = 0.015; bh = 0.7; bw = 1.7
        elif emo == "surpreso": esc_o = 1.35; sob_y = 0.05; bh = 1.0; bw = 0.9
        elif emo == "bravo": sob_rot = 22; sob_y = -0.02; esc_o = 0.85; bh = 0.35
        elif emo == "triste": sob_rot = -20; sob_y = 0.0; esc_o = 0.9; bh = 0.25; bw = 0.9
        elif emo == "pensando": sob_rot = 10; esc_o = 1.0; bh = 0.2; bw = 0.7
        mexe = (0.55 + 0.9 * abs(sin(f * 0.9))) if fala else 1.0
        for sx in (-1, 1):
            self.olho[sx].scale = (esc_o, 1, esc_o * piscar)
            self.pup[sx].location = (0.01 * sx * 0 + (0.03 if emo == "pensando" else 0), 0.045, 0.02 if emo == "pensando" else 0)
            self.sobr[sx].location = (sx * 0.15, 0.37, 0.5 + sob_y); self.sobr[sx].rotation_euler = (0, rad(sx * sob_rot * -1 if sob_rot else 0), 0)
        self.boca.scale = (bw / 1.3, 1, (bh if not fala else bh + 0.9 * abs(sin(f * 0.9)) * (0.6 if emo != "surpreso" else 1.0)) / 0.7)
        if key:
            for o in (self.root, self.corpo, self.cab, self.boca, *self.braco.values(), *self.perna.values(), *self.olho.values(), *self.pup.values(), *self.sobr.values()):
                for p in ("location", "rotation_euler", "scale"): o.keyframe_insert(p, frame=f)
