"""python3 vanity_export.py <baked.blend> <out.glb>: joins the parts by baked picture and writes the model of the web viewer."""
import sys
import bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
D=bpy.data
for o in list(D.objects):
    if o.type!='MESH' or o.name in('TREE','HALL'): D.objects.remove(o)
import bmesh
o=D.objects['SKIRT']; bm=bmesh.new(); bm.from_mesh(o.data)          # the thin bead at the floor is too small for the baked picture
bmesh.ops.delete(bm,geom=[f for f in bm.faces if all((o.matrix_world@v.co).z<0.0185 and -0.027<(o.matrix_world@v.co).y<-0.0095 for v in f.verts)],context='FACES')
bm.to_mesh(o.data); bm.free()
def mat(n):
    return D.materials.get('w_'+n) or D.materials.new('w_'+n)
def one(o,n):
    o.data.materials.clear(); o.data.materials.append(mat(n))
    o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
groups={}
MET={'NICHE':'gold','HANDL':'gold','SLIDE':'steel','MIRRO':'mirror','MBACK':'back','STRIP':'strip','BUTTO':'button'}
for o in list(D.objects):
    uv=[u.name for u in o.data.uv_layers]
    if o.name.startswith('MOVE_'): one(o,'move'); continue
    n=uv[0] if uv else MET[o.name[:5]]
    one(o,n)
    if uv: o.data.uv_layers[0].name='UV'
    if uv or o.name[:5]=='NICHE': groups.setdefault(n,[]).append(o)
for g,obs in groups.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1: bpy.ops.object.join()
    obs[0].name='G_'+g
bpy.ops.export_scene.gltf(filepath=sys.argv[2],export_format='GLB',export_apply=False,export_animations=False,export_yup=True,export_tangents=False,export_materials='EXPORT')
