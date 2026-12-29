"""The utility knife, tip of the blade at zero, body along +X, lying on its side (thin axis Z up). Writes out/knife.glb"""
import bpy,math
import os; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); D=bpy.data; sc=bpy.context.scene
def lin(h): return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in[int(h[i:i+2],16)/255 for i in(1,3,5)])+(1,)
def mat(n,c,r,m):
    x=D.materials.new(n); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; return x
coral=mat('coral','#c8553d',.42,0); steel=mat('steel','#c9cdd0',.24,1); rail=mat('rail','#9aa0a4',.38,1); ink=mat('ink','#1b2324',.55,0); edge=mat('edge','#f2f5f6',.12,1); line=mat('line','#5b6166',.6,.6)
def ex(n,pts,z0,z1,m,bev=0,seg=4):
    k=len(pts); v=[(x,y,z0) for x,y in pts]+[(x,y,z1) for x,y in pts]
    me=D.meshes.new(n); me.from_pydata(v,[],[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]); o=D.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=.4; b.harden_normals=True
    else:
        for p in me.polygons: p.use_smooth=False
    return o
s=1.18
def q(p): return[(x*s,y*s) for x,y in p]
# snap blade: slanted front, tip at 0,0; edge along y=0 side
ex('blade',q([(0,0),(.034,0),(.034,.009),(.0052,.009)]),.0040,.0045,steel)
ex('bedge',q([(0.0001,0),(.034,0),(.034,.0016),(.0009,.0016)]),.00395,.00455,edge)
for i in range(1,4): ex('snap',q([(i*.0085+0,.0002),(i*.0085+.0004,.0002),(i*.0085+.0056,.009),(i*.0085+.0052,.009)]),.0039,.0046,line)
# metal nose
ex('nose',q([(.029,-.0018),(.054,-.0032),(.054,.0125),(.036,.0118),(.031,.0105)]),.0022,.0063,rail,.0009)
# body: waist and belly for the hand
body=[]; N=40
for i in range(N+1):
    t=i/N; body.append((.050+.118*t, -.0052-.0022*math.sin(math.pi*min(1,t*1.5))+.0014*math.sin(t*9)*t))
for i in range(N+1):
    t=1-i/N; body.append((.050+.118*t, .0145+.0016*math.sin(math.pi*t)))
ex('body',q(body),-.0002+.0002,.0088,coral,.0030,6)
ex('channel',q([(.056,.0022),(.150,.0022),(.150,.0078),(.056,.0078)]),.0080,.00895,rail,.0003,2)
ex('slot',q([(.058,.0040),(.148,.0040),(.148,.0060),(.058,.0060)]),.0082,.00902,ink)
ex('slider',q([(.082,.0005),(.104,.0005),(.104,.0095),(.082,.0095)]),.0086,.0122,ink,.0011,4)
for i in range(6): ex('rib',q([(.0845+i*.0031,.0012),(.0857+i*.0031,.0012),(.0857+i*.0031,.0088),(.0845+i*.0031,.0088)]),.012,.0131,ink,.0004,2)
for i in range(7): ex('grip',q([(.112+i*.0062,-.0068),(.1146+i*.0062,-.0068),(.1146+i*.0062,.0002),(.112+i*.0062,.0002)]),.0084,.0094,ink,.0005,2)
ex('cap',q([(.165,-.0055),(.1735,-.0040),(.1735,.0125),(.165,.0142)]),.0006,.0082,ink,.0018,4)
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=D.objects['body']; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); D.objects['body'].name='knife'
bpy.ops.export_scene.gltf(filepath=HERE+'/out/knife.glb',export_format='GLB',export_yup=True)
