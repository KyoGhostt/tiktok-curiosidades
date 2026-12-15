"""Importa modelos baixados (glb/gltf/fbx/obj) numa fileira e renderiza 1 imagem + lista animacoes. Uso: blender -b -P teste_assets.py -- DIR OUT.png"""
import bpy, sys, os, glob, math
d, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
fs = sorted(glob.glob(d + "/**/*.glb", recursive=True) + glob.glob(d + "/**/*.gltf", recursive=True) + glob.glob(d + "/**/*.fbx", recursive=True) + glob.glob(d + "/**/*.obj", recursive=True) + glob.glob(d + "/**/Blends/*.blend", recursive=True))
print("ARQUIVOS", len(fs)); [print(" ", os.path.relpath(f, d)) for f in fs[:60]]
seen, x, n = set(), 0.0, 0
for f in sorted(fs, key=lambda q: 0 if q.endswith(".blend") else 1):
    nome = os.path.splitext(os.path.basename(f))[0]
    if nome in seen or n >= 12: continue
    seen.add(nome); antes = set(bpy.data.objects)
    try:
        if f.endswith(".blend"):
            with bpy.data.libraries.load(f) as (src, dst): dst.objects = list(src.objects)
            for o in dst.objects:
                if o is not None: bpy.context.scene.collection.objects.link(o)
        elif f.endswith((".glb", ".gltf")): bpy.ops.import_scene.gltf(filepath=f)
        elif f.endswith(".fbx"): continue
        else: bpy.ops.wm.obj_import(filepath=f)
    except Exception as e: print("ERRO", nome, e); continue
    novos = [o for o in bpy.data.objects if o not in antes]
    raiz = [o for o in novos if o.parent is None]
    acts = sorted({a.name for a in bpy.data.actions})
    for o in raiz: o.location.x = x
    x += 3.0; n += 1
    print("OK", nome, "objs", len(novos), "acoes", len(acts), acts[:8])
bpy.ops.object.light_add(type="SUN"); bpy.context.object.data.energy = 3; bpy.context.object.rotation_euler = (0.9, 0.2, 0.5)
w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.7, 0.85, 1, 1)
bpy.ops.object.camera_add(location=(x / 2 - 1.5, -max(8, x * 0.7), 3)); c = bpy.context.object; c.rotation_euler = (math.radians(75), 0, 0); c.data.lens = 35
bpy.context.scene.camera = c; sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1600, 500
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("RENDER OK")
