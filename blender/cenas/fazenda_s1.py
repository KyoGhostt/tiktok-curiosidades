# Cena 1 (gancho, 5s): fazenda ao vivo. Rodar: python3 bl.py -f cenas/fazenda_s1.py
def limpar():
    for o in list(bpy.data.objects):
        if o.type not in ("LIGHT","CAMERA"): bpy.data.objects.remove(o, do_unlink=True)
limpar(); chao('campo'); look(True, None, "tarde")
sc.frame_start=1; sc.frame_end=120
cel=add('celeiro',(4.5,9,0),esc=1.9,rot=-12)
for x in (-6,-3.2,-0.5,2.3,5): add('cerca',(x,-3.6,0),esc=1.0)
add('feno',(-4.5,5,0),esc=1.2,rot=20); add('feno',(-3.2,6.4,0),esc=1.2,rot=-30)
add('bebedouro',(1.2,4.5,0),esc=1.3,rot=8)
vaca=add('vaca3d',(-2.2,3.2,0),esc=1.6,rot=-35,a='Walk'); porco=add('porco',(2.2,2.4,0),esc=1.6,rot=150,a='Walk'); ovelha=add('ovelha',(0.2,5.8,0),esc=1.6,rot=200,a='Idle'); cav=add('cavalo',(-5.2,7.5,0),esc=1.5,rot=-60,a='Walk')
add('arvore',(-8,6,0),esc=1.6); add('arvore',(8,3,0),esc=1.4)
z=zeca((0,0.2,0),1.15)
for f in range(1,121,2):   # Zeca: surpreso, depois feliz acenando
    z.pose(f, f/24, (0,0.2,0), 170, fala=(f>40), emo=("surpreso" if f<50 else "feliz"), gesto=("choque" if f<50 else "acenar"), u=1.0, key=True)
mover(vaca,(-2.2,3.2,0),1); mover(vaca,(-0.6,4.6,0),120)
mover(porco,(2.2,2.4,0),1); mover(porco,(0.9,3.6,0),120)
mover(cav,(-5.2,7.5,0),1); mover(cav,(-3.4,8.4,0),120)
cam((-3.5,-6.5,3.6),(0,3,1.2),30,1); cam((1.6,-5.0,2.2),(0.2,3,1.4),32,120)
look(True, z.root)
clipe('s1',1,120,2)
