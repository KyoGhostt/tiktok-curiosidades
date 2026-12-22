# Cena 1 (gancho, 5s @24fps = 120 quadros). Rodar: python3 bl.py -f cenas/fazenda_s1.py   (bichos olham para -Y com rot 0)
def limpar():
    for o in list(bpy.data.objects):
        if o.type not in ("LIGHT","CAMERA"): bpy.data.objects.remove(o, do_unlink=True)
def linear(o):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
def caminhar(o, pts, f0, f1):
    """Anda pelos pontos (x,y) em velocidade constante, SEMPRE de frente (rot = direcao do movimento)."""
    import math as m
    d = [m.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1)]; T = sum(d); acc = 0
    for i, p in enumerate(pts):
        f = f0 + (f1-f0)*acc/T
        if i < len(pts)-1: nxt = pts[i+1]
        else: nxt = p; p0 = pts[i-1]
        a = pts[i-1] if i == len(pts)-1 else p
        dx, dy = (pts[i+1][0]-p[0], pts[i+1][1]-p[1]) if i < len(pts)-1 else (p[0]-pts[i-1][0], p[1]-pts[i-1][1])
        mover(o, (p[0], p[1], 0), round(f), rot=m.degrees(m.atan2(dx, -dy)))
        if i < len(pts)-1: acc += d[i]
    linear(o)
limpar(); chao('fazenda'); sc.eevee.taa_render_samples = 5; look(True, None, "tarde")
sc.frame_start=1; sc.frame_end=120
cel=add('celeiro',(4.5,9,0),esc=1.9,rot=-12)
for x in (-6,-3.2,-0.5,2.3,5): add('cerca',(x,-3.6,0),esc=1.0)
glb('hay_bales',(-3.8,6.5,0),0.6,15); glb('chicken_coop',(-8.5,5.5,0),0.7,40); glb('tractor_with_planter',(9,7,0),0.55,-60); glb('farm_windmill',(-12,14,0),0.9,0)
add('bebedouro',(1.2,4.5,0),esc=1.3,rot=8)
vaca=add('vaca3d',(-5,3,0),esc=1.6,a='Walk'); porco=add('porco',(4.5,2.8,0),esc=1.6,a='Walk'); ovelha=add('ovelha',(0.2,5.8,0),esc=1.6,rot=200,a='Idle'); cav=add('cavalo',(-6,8,0),esc=1.5,a='Walk')
add('arvore',(-8,6,0),esc=1.6); add('arvore',(8,3,0),esc=1.4)
z=zeca((0,0.2,0),1.15)
for f in range(1,121):
    z.pose(f, f/24, (0,0.2,0), 170, fala=(f>40), emo=("surpreso" if f<50 else "feliz"), gesto=("choque" if f<50 else "acenar"), u=1.0, key=True)
caminhar(vaca,[(-5,3),(-3,3.8),(-1.2,3.6)],1,120)
caminhar(porco,[(4.5,2.8),(3,2.2),(1.8,2.4)],1,120)
caminhar(cav,[(-6,8),(-4.5,8.6),(-3,8.4)],1,120)
C.animation_data_clear()
for f,(p,t,l) in {1:((-6.5,-5.2,1.3),(-1,4,1.2),24), 45:((-3,-6.8,1.9),(-0.5,3.5,1.3),28), 85:((2.2,-6.2,2.0),(0.3,3,1.4),32), 120:((4.5,-4.6,2.6),(0.3,2.8,1.5),30)}.items(): cam(p,t,l,f)
look(True, z.root)
import sys; sys.stdout.flush()
