# Video "vaca mastiga 2x" = 6 cenas. Uso (na sessao live): exec(open('cenas/vaca_video.py').read()); cena(1)  -> monta a cena n (sem renderizar)
import math as m
DUR = [4.4, 6.5, 6.8, 6.2, 6.6, 6.6]   # segundos por cena (audio + folga)
def limpar():
    for o in list(bpy.data.objects):
        if o.type not in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o, do_unlink=True)
    if C.animation_data: C.animation_data_clear()
    for l in [o for o in bpy.data.objects if o.type == "LIGHT" and o.animation_data]: l.animation_data_clear()
def linear(o):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
def andar(o, pts, f0, f1):
    d = [m.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1)]; T = sum(d) or 1; acc = 0
    for i, p in enumerate(pts):
        q = pts[min(i+1, len(pts)-1)]; r = pts[max(i-1, 0)]; dx, dy = (q[0]-p[0], q[1]-p[1]) if i < len(pts)-1 else (p[0]-r[0], p[1]-r[1])
        mover(o, (p[0], p[1], 0), round(f0+(f1-f0)*acc/T), rot=m.degrees(m.atan2(dx, -dy)))
        if i < len(pts)-1: acc += d[i]
    linear(o)
def zk(z, f0, f1, p0, p1, rot=170, emo="neutro", gesto="nenhum", fala=False, u=1.0):
    for f in range(f0, f1+1):
        k = (f-f0)/max(1, f1-f0); p = tuple(p0[i]+(p1[i]-p0[i])*k for i in range(3)); z.pose(f, f/24, p, rot, fala=fala, emo=emo, gesto=gesto, u=u, key=True)
def camk(ks):
    C.animation_data_clear()
    for f, (p, t, l) in ks.items(): cam(p, t, l, f)
def bola(pos, cor, r=0.3):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=pos, segments=24, ring_count=12); o = bpy.context.object; bpy.ops.object.shade_smooth()
    mt = bpy.data.materials.new("b"); mt.use_nodes = True; mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*cor, 1); o.data.materials.append(mt); return o
def pop(o, f, fim=1.0):
    o.scale = (0.001,)*3; o.keyframe_insert("scale", frame=max(1, f-1)); o.scale = (fim*1.25,)*3; o.keyframe_insert("scale", frame=f+5); o.scale = (fim,)*3; o.keyframe_insert("scale", frame=f+9)
def sol(a0, a1, n):
    for s in [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]:
        r = list(s.rotation_euler); s.rotation_euler = (r[0], r[1], r[2]); s.keyframe_insert("rotation_euler", frame=1); s.rotation_euler = (r[0]+a1, r[1], r[2]+a0); s.keyframe_insert("rotation_euler", frame=n)
        s.data.energy *= 1; 
def fazenda(extra=True):
    limpar(); chao('fazenda'); sc.eevee.taa_render_samples = 4; look(False, None, "tarde")
    add('celeiro', (7, 12, 0), esc=1.9, rot=-12)
    for x in (-8, -5, -2, 1, 4, 7): add('cerca', (x, -4.2, 0), esc=1.0)
    glb('hay_bales', (-5.5, 8, 0), 0.6, 15); glb('chicken_coop', (-10, 7, 0), 0.7, 40); glb('tractor_with_planter', (11, 8, 0), 0.55, -60); glb('farm_windmill', (-14, 15, 0), 0.9, 0)
    add('arvore', (-9, 5, 0), esc=1.6); add('arvore', (9, 4, 0), esc=1.4)
def cena(n):
    N = round(DUR[n-1]*24); sc.frame_start = 1; sc.frame_end = N; fazenda(); vaca = add('vaca3d', (0, 3, 0), esc=1.9, rot=0, a='Idle'); z = zeca((-1.5, 0.8, 0), 1.15)
    if n == 1:
        zk(z, 1, N, (-1.5, 0.8, 0), (-1.3, 0.8, 0), 150, "surpreso", "choque", fala=True)
        camk({1: ((0.4, -2.6, 1.3), (0, 3, 1.3), 26), N: ((1.2, -1.2, 1.4), (0, 3, 1.3), 30)})
    if n == 2:
        andar(vaca, [(3, 3.2), (1.2, 3.0), (-0.4, 3.3)], 1, N); zk(z, 1, N, (-2.6, 0.8, 0), (-1.6, 0.8, 0), 120, "feliz", "apontar", fala=True)
        camk({1: ((-1.5, -4.5, 1.6), (0, 3, 1.1), 28), N: ((3.5, -5.5, 2.0), (0, 3, 1.1), 32)})
    if n == 3:
        sol(0, 0.9, N); zk(z, 1, N, (-1.5, 0.8, 0), (-1.5, 0.8, 0), 165, "surpreso", "choque", fala=True)
        camk({1: ((0.8, -0.3, 1.5), (0, 3, 1.4), 30), N: ((-0.9, 0.6, 1.5), (0, 3, 1.4), 34)})
    if n == 4:
        zk(z, 1, N, (-1.5, 0.8, 0), (-1.5, 0.8, 0), 160, "feliz", "apontar", fala=True)
        cores = [(0.9, 0.2, 0.2), (0.95, 0.65, 0.1), (0.2, 0.7, 0.3), (0.2, 0.4, 0.95)]
        for i, c in enumerate(cores): pop(bola((-1.2+i*0.8, 3, 3.4), c), 20+i*30)
        camk({1: ((0.5, -4.8, 2.4), (0, 3, 2.0), 28), N: ((0.8, -4.0, 2.7), (0, 3, 2.2), 32)})
    if n == 5:
        zk(z, 1, N, (-1.5, 0.8, 0), (-1.5, 0.8, 0), 165, "pensando", "pensar", fala=True)
        import random; random.seed(2); bs = []
        for i in range(22):
            b = bola((0, 3, 1.1), (0.35, 0.85, 0.35), 0.1); a0 = random.random()*6.28; rr = 0.5+random.random()*0.6
            for f in range(1, N+1, 4): b.location = (m.cos(a0+f*0.12)*rr, 3+m.sin(a0+f*0.12)*rr*0.5, 1.1+0.3*m.sin(f*0.2+i)); b.keyframe_insert("location", frame=f)
        camk({1: ((0.2, -2.8, 1.4), (0, 3, 1.2), 26), N: ((-1.2, -1.6, 1.3), (0, 3, 1.2), 30)})
    if n == 6:
        add('porco', (2.4, 1.6, 0), esc=1.6, rot=160, a='Idle'); add('ovelha', (-2.6, 1.8, 0), esc=1.6, rot=190, a='Idle'); add('cavalo', (4.4, 4.2, 0), esc=1.5, rot=170, a='Idle')
        zk(z, 1, N, (-1, -0.8, 0), (-1, -0.8, 0), 175, "feliz", "acenar", fala=True)
        camk({1: ((-2.5, -5.5, 1.6), (0.5, 2.5, 1.3), 26), N: ((2.5, -7.5, 2.4), (0.5, 2.5, 1.3), 30)})
    look(False, None, "tarde"); sc.eevee.use_ssr = False; sc.eevee.use_bloom = False; sc.eevee.use_gtao = False; sc.eevee.use_soft_shadows = False; sc.eevee.taa_render_samples = 3; sc.eevee.shadow_cube_size = "1024"; sc.eevee.shadow_cascade_size = "1024"; return N
