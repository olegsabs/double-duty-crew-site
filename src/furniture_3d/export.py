"""python3 export.py <baked.blend> <out.glb>: joins the parts by baked picture and writes the model of the web viewer."""
import sys
import bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
D=bpy.data
for o in list(D.objects):
    if o.type!='MESH' or o.name in('TREE','HALL'): D.objects.remove(o)
def mat(n):
    return D.materials.get('w_'+n) or D.materials.new('w_'+n)
def one(o,n):
    o.data.materials.clear(); o.data.materials.append(mat(n))
    o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
groups={}
MET={'CUPS':'steel','PLATE':'steel','RAILS':'chrome','TRACK':'alu','MFRAM':'alu','MIRRO':'mirror','MBACK':'back'}
for o in list(D.objects):
    uv=[u.name for u in o.data.uv_layers]
    if o.name.startswith('SIDEDOOR'):
        for s in o.material_slots: s.material=mat({'board':'door','gloss':'face','chrome':'chrome'}[s.material.name])
        continue
    if uv:
        one(o,uv[0]); o.data.uv_layers[0].name='UV'; groups.setdefault(uv[0],[]).append(o)
    else:
        n=MET[o.name[:5]] if o.name[:5] in MET else MET[o.name[:4]]
        one(o,n)
        if o.name[:5] in('PLATE','RAILS','TRACK'): groups.setdefault(n,[]).append(o)
for g,obs in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    obs[0].name='G_'+g
bpy.ops.export_scene.gltf(filepath=sys.argv[2],export_format='GLB',export_apply=False,export_animations=False,export_yup=True,export_tangents=False,export_materials='EXPORT')
