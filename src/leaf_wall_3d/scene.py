"""The corner of the room with the table: builds it, bakes its light, writes the model. python3 scene.py [scale] [look]"""
import bpy, bmesh, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
K=float(sys.argv[1]) if len(sys.argv)>1 else 1; LOOK=len(sys.argv)>2
U,HH=1.45,2.45; D=bpy.data
import os; HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.view_settings.view_transform='Standard'
def P(x,y,z): return Vector((x,-z,y))                       # page axes -> Blender
q=math.sqrt(.5)
def onwall(u,y,out=0):                                      # a point on the unrolled walls
    return P(u*q-out*q,y,u*q+out*q) if u>=0 else P(u*q+out*q,y,-u*q+out*q)
def srgb(h): 
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)+(1,)
def mat(n,c,rough=.6,img=None,build=None):
    m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=srgb(c); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=0
    N,L=m.node_tree.nodes,m.node_tree.links
    if img:
        t=N.new('ShaderNodeTexImage'); t.image=D.images.load(img); L.new(t.outputs[0],b.inputs['Base Color'])
    if build: build(N,L,b)
    return m
def obj(n,verts,faces,m,bevel=0,seg=3,uv=None):
    me=D.meshes.new(n); me.from_pydata(verts,[],faces); me.update(); o=D.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(m)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if len(faces)>1 else None; bm.to_mesh(me); bm.free()
    if uv:
        l=me.uv_layers.new(name='tex')
        for p in me.polygons:
            for i in p.loop_indices: l.data[i].uv=uv[me.loops[i].vertex_index]
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=True
        for p in me.polygons: p.use_smooth=True
    return o
F6=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(n,a,b,m,f=lambda x,y,z:P(x,y,z),bevel=.002,seg=3):
    x0,y0,z0=a;x1,y1,z1=b
    return obj(n,[f(*v) for v in[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]],F6,m,bevel,seg)
def wood(a,b,c,scale,axis,plank=None):
    def f(N,L,bs):
        g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeMapping'); s=[52,52,52]; s[axis]=1.6; mp.inputs['Scale'].default_value=[v*scale for v in s]
        if axis=='d': pass
        L.new(g.outputs['Position'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.62; n.inputs['Distortion'].default_value=.6; L.new(mp.outputs[0],n.inputs[0])
        r=N.new('ShaderNodeValToRGB'); e=r.color_ramp; e.elements[0].position=.18; e.elements[0].color=srgb(a); e.elements[1].position=.86; e.elements[1].color=srgb(c); k=e.elements.new(.5); k.color=srgb(b)
        L.new(n.outputs[0],r.inputs[0]); out=r.outputs[0]
        if plank:
            at=N.new('ShaderNodeNewGeometry'); mx=N.new('ShaderNodeHueSaturation'); mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.8; mr.inputs['To Max'].default_value=1.16
            L.new(at.outputs['Random Per Island'],mr.inputs[0]); L.new(mr.outputs[0],mx.inputs['Value']); L.new(out,mx.inputs['Color']); out=mx.outputs[0]
        L.new(out,bs.inputs['Base Color'])
    return f
white=mat('white','#efece5'); cut=mat('cut','#e9e2d4'); paper=mat('paper','#ffffff',img=HERE+'/out/wall.png')
oak=mat('oak','#8a5a34',build=wood('#6f4122','#84502c','#96603a',1,0,True)); wal=mat('wal','#6b4429',build=wood('#583620','#6b4529','#7d5435',.8,0)); walz=mat('walz','#6b4429',build=wood('#583620','#6b4529','#7d5435',.8,2))
dark=mat('dark','#23282a'); knob=mat('knob','#8d867a')
G={k:[] for k in('walls','room','floor','table')}
def add(g,o): G[g].append(o); return o
CX0,CX1,CT=.40,1.25,2.12
# walls
qs=[(-U,0,0,HH),(0,0,CX0+.03,HH),(CX1-.03,0,U,HH),(CX0+.03,CT-.03,CX1-.03,HH)]; vs=[];us=[]
for i,(a0,b0,a1,b1) in enumerate(qs):
    for uu,yy in((a0,b0),(a1,b0),(a1,b1),(a0,b1)): vs.append(onwall(uu,yy)); us.append(((uu+U)/2/U,yy/HH))
w=obj('WALL',vs,[tuple(range(i*4,i*4+4)) for i in range(4)],paper,uv=us); add('walls',w)
T=.09
def lw(x,y,z): return onwall(-x,y,z)
def rw(x,y,z): return onwall(x,y,z) if x>0 else onwall(1e-6,y,z)
for n,f in(('L',-1),('R',1)):                              # the cut thickness of the walls
    c=onwall(0,0); e=onwall(f*U,0); nrm=(onwall(f*U,0,1)-e)*-1
    back=c+Vector((0,T*2*q,0)); eb=e+nrm*T
    up=Vector((0,0,HH)); dn=Vector((0,0,-.1))
    add('room',obj('CUT'+n,[c+up,e+up,eb+up,back+up,e+dn,eb+dn,back+dn],[(0,1,2,3),(1,4,5,2),(2,5,6,3)],cut))
# skirting, casing, door on the right wall
CX0,CX1,CT=.40,1.25,2.12; C=.088
def rail(n,u0,u1,f):
    pr=[(0,0),(.016,0),(.016,.085),(.011,.1),(.011,.112),(.004,.125),(0,.125)]
    v=[f(u,y,o) for u in(u0,u1) for o,y in pr]; k=len(pr); add('room',obj(n,v,[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]+[tuple(range(k)),tuple(range(k,2*k))],white,.0015,2))
rail('SK1',.0,U,lw); rail('SK2',0,CX0,rw); rail('SK3',CX1,U,rw)
prof=[(0,0),(0,.02),(.006,.026),(.014,.026),(.02,.021),(.05,.017),(.058,.013),(.066,.012),(.078,.01),(C,.006),(C,-.05)]   # across, out
ring=[]
for a,b in prof: ring.append([(CX0+a,-.0,b),(CX0+a,CT-a,b),(CX1-a,CT-a,b),(CX1-a,-.0,b)])
v=[rw(*p) for r in ring for p in r]; fc=[]
for i in range(len(prof)-1):
    for j in range(3): fc.append((i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j))
add('room',obj('CASING',v,fc,white,.0012,2))
dx0,dx1,dy1=CX0+C,CX1-C,CT-C
stile=.075
for i,(a,b) in enumerate([(dx0+.003,(dx0+dx1)/2-.0015),((dx0+dx1)/2+.0015,dx1-.003)]):
    s=.05
    add('room',box(f'ST{i}a',(a,.012,-.045),(a+s,dy1-.004,-.012),white,rw,.0025)); add('room',box(f'ST{i}b',(b-s,.012,-.045),(b,dy1-.004,-.012),white,rw,.0025))
    for j,(y0,y1) in enumerate([(.012,.13),(1.0,1.08),(dy1-.09,dy1-.004)]): add('room',box(f'RL{i}{j}',(a+s,y0,-.045),(b-s,y1,-.013),white,rw,.0025))
    y=.13; n=0
    for y0,y1,k in((.13,1.0,8),(1.08,dy1-.09,8)):
        h=(y1-y0)/k
        for j in range(k): add('room',box(f'PL{i}{n}',(a+s,y0+h*j+.0022,-.045),(b-s,y0+h*(j+1)-.0022,-.021),white,rw,.003)); n+=1
    kx=(b-.025) if i==0 else (a+.025)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.017,location=rw(kx,1.04,.022)); o=bpy.context.object; o.data.materials.append(knob); bpy.ops.object.shade_smooth(); o.name=f'KNOB{i}'; add('room',o)
add('room',box('BACKDOOR',(dx0-.005,0,-.06),(dx1+.005,dy1+.01,-.05),dark,rw,0))
# floor planks along the page's x axis, trimmed to the room
def tri(x,z): return z>abs(x)
W=.105; z=0; i=0; Z1=2*U*q
import random; random.seed(4)
front=Z1+.0
while z<front:
    z1=min(z+W,front)
    half=lambda zz:min(zz,front-zz) if False else zz
    xs=[]; x=-Z1/1-random.random()*.9
    lim=lambda zz: max(0,zz)                                 # behind: the walls; in front the slab is straight
    X=lambda zz: min(zz, U*q)
    while x<X(z1):
        x1=x+random.uniform(.7,1.25); a,b=max(x,-X(z1)),min(x1,X(z1))
        if b-a>.01:
            g=.0009
            pts=[(max(a+g,-X(z+g)-.0),z+g),(min(b-g,X(z+g)),z+g),(min(b-g,X(z1-g)),z1-g),(max(a+g,-X(z1-g)),z1-g)]
            if pts[1][0]>pts[0][0]-.0 or pts[2][0]>pts[3][0]:
                if pts[1][0]<pts[0][0]: pts[0]=pts[1]=((pts[0][0]+pts[1][0])/2,z+g)
                o=obj(f'FL{i}',[P(px,-.012,pz) for px,pz in pts]+[P(px,0,pz) for px,pz in pts],F6,oak,.0011,1); add('floor',o); i+=1
        x=x1
    z=z1
E=U*q
add('floor',obj('SLAB',[P(0,-.006,-.0),P(E,-.006,E),P(E,-.006,front),P(-E,-.006,front),P(-E,-.006,E)]+[P(0,-.1,0),P(E,-.1,E),P(E,-.1,front),P(-E,-.1,front),P(-E,-.1,E)],[(0,1,2,3,4),(1,2,7,6),(2,3,8,7),(3,4,9,8)],cut))
# table: walnut top, turned legs, glass on it
TX,TZ0,TZ1,TY=.60,.80,1.44,.76
add('table',box('TOP',(-TX,TY-.03,TZ0),(TX,TY,TZ1),wal,bevel=.006,seg=4))
for sx in(-1,1):
    add('table',box(f'AP{sx}',(sx*(TX-.07)-.011,TY-.1,TZ0+.06),(sx*(TX-.07)+.011,TY-.03,TZ1-.06),walz))
    for zz in(TZ0+.06,TZ1-.06):
        a=(sx*(TX-.07),TY-.03,zz); b=(sx*(TX-.045),0,zz+(-.02 if zz<1.1 else .02)); n=24; vv=[]
        for (cx,cy,cz),r in((a,.024),(b,.013)): vv+=[P(cx+r*math.cos(t/n*2*math.pi),cy,cz+r*math.sin(t/n*2*math.pi)) for t in range(n)]
        o=obj('LEG',vv,[(t,(t+1)%n,(t+1)%n+n,t+n) for t in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],walz); add('table',o)
        for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
for zz in(TZ0+.06,TZ1-.06): add('table',box(f'APZ{zz}',(-TX+.07,TY-.1,zz-.011),(TX-.07,TY-.03,zz+.011),wal))
GX,GZ0,GZ1,GH=.57,.83,1.41,.006
glassrim=mat('rim','#7fa89c'); under=mat('under','#6b4429',build=wood('#5f402b','#705039','#806048',.8,0))
add('table',box('GLASS',(-GX,TY,GZ0),(GX,TY+GH,GZ1),glassrim,bevel=.0012,seg=2))
add('table',obj('GLTOP',[P(-GX+.0014,TY+GH+.0002,GZ1-.0014),P(GX-.0014,TY+GH+.0002,GZ1-.0014),P(GX-.0014,TY+GH+.0002,GZ0+.0014),P(-GX+.0014,TY+GH+.0002,GZ0+.0014)],[(0,1,2,3)],under))
SY=TY+GH                                                    # the sheet lies here; its roll at the left
RR=.036; SX0,SZ0,SZ1=-.53,.84,1.40
n=300; turns=4.0; vv=[]; uvs=[]
for t in range(n+1):
    a=t/n*turns*2*math.pi; r=RR-.0022*a/(2*math.pi); x=SX0-r*math.sin(a); y=SY+RR-r*math.cos(a)+.0004
    for k,zz in enumerate((SZ1,SZ0)): vv.append(P(x,y,zz)); uvs.append((.05+a*RR/2.9,.1+k*.56/2.45))
rp=mat('rollpaper','#ffffff',img=HERE+'/out/wall.png')
ro=obj('ROLL',vv,[(2*t,2*t+1,2*t+3,2*t+2) for t in range(n)],rp,uv=uvs); add('table',ro)
for p in ro.data.polygons: p.use_smooth=True
s=ro.modifiers.new('s','SOLIDIFY'); s.thickness=.0006; s.offset=-1
core=mat('core','#b79a72')
# helper: the sheet itself as a light catcher (its light goes to the page, its look is live)
sheet=obj('SHEET',[P(SX0,SY+.0006,SZ1),P(SX0+.9,SY+.0006,SZ1),P(SX0+.9,SY+.0006,SZ0),P(SX0,SY+.0006,SZ0)],[(0,1,2,3)],mat('sheetm','#e8e0d2'),uv=[(0,0),(1,0),(1,1),(0,1)])
ground=obj('GROUND',[P(-6,-.1,8),P(6,-.1,8),P(6,-.1,-4),P(-6,-.1,-4)],[(0,1,2,3)],mat('ground','#f6f2ea'),uv=[(0,0),(1,0),(1,1),(0,1)])
# light: a large soft window from the left front, a warm fill, the sky of the page
def area(loc,to,size,power,col):
    l=D.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col; o=D.objects.new('a',l); sc.collection.objects.link(o); o.location=P(*loc); o.rotation_euler=(P(*to)-P(*loc)).to_track_quat('-Z','Y').to_euler()
area((-1.9,3.5,3.7),(.1,1.1,.7),.75,98,(1,.93,.83)); area((2.6,2.4,4.2),(0,1.2,.5),2.2,26,(.86,.93,1))
wd=D.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(1,.975,.94,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.46
if LOOK:
    cam=D.cameras.new('c'); co=D.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=P(.25,2.15,4.1); co.rotation_euler=(P(0,1.12,.6)-P(.25,2.15,4.1)).to_track_quat('-Z','Y').to_euler(); cam.lens=40
    sc.render.resolution_x,sc.render.resolution_y=1200,1100; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.render.filepath=HERE+'/look.png'; bpy.ops.render.render(write_still=True); sys.exit()
import os
for g,obs in G.items():                                     # one mesh a group
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    for o in obs:
        if 'tex' not in o.data.uv_layers: o.data.uv_layers.new(name='tex')
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.convert(target='MESH')
    if len(obs)>1: bpy.ops.object.join()
    G[g]=[bpy.context.view_layer.objects.active]
RANGE=1.6
def bake(name,obs,size,spp,light,uvname):
    img=D.images.new(name,size[0],size[1],float_buffer=True,alpha=True)
    ms={s.material for o in obs for s in o.material_slots}
    for m in ms:
        N=m.node_tree.nodes; t=N.new('ShaderNodeTexImage'); t.image=img; N.active=t; t.name='BAKE'
    for o in obs: o.data.uv_layers.active=o.data.uv_layers[uvname]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    sc.cycles.samples=spp; sc.render.bake.margin=6; sc.render.bake.use_selected_to_active=False
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}|(set() if light else {'COLOR'}))
    a=np.array(img.pixels[:],dtype=np.float32).reshape(size[1],size[0],4); np.save(f'out/{name}.npy',a[::-1])
    for m in ms: m.node_tree.nodes.remove(m.node_tree.nodes['BAKE'])
    print('baked',name,a[...,:3].max(),np.percentile(a[...,:3],[50,95]),flush=True)
S=lambda v:int(v*K)
sheet.hide_render=True
for g in('room','floor','table'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in G[g]:
        o.select_set(True); l=o.data.uv_layers.new(name='bk'); o.data.uv_layers.active=l; l.active_render=False
        if 'tex' in o.data.uv_layers: o.data.uv_layers['tex'].active_render=True
    bpy.context.view_layer.objects.active=G[g][0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0,scale_to_bounds=False,correct_aspect=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=.003,margin_method='FRACTION',rotate=True,rotate_method='CARDINAL',shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
sheet.hide_render=False
bake('walls',G['walls'],(S(1024),S(864)),S(700),True,'tex')
bake('sheetl',[sheet],(S(512),S(320)),S(700),True,'tex')
bake('ground',[ground],(S(512),S(512)),S(500),True,'tex')
for g in G.values():
    for o in g: o.hide_render=True
sheet.hide_render=True
bake('ground0',[ground],(S(512),S(512)),S(500),True,'tex')
for g in G.values():
    for o in g: o.hide_render=False
bake('floor',G['floor'],(S(2048),S(2048)),S(200),False,'bk'); bake('table',G['table'],(S(2048),S(2048)),S(220),False,'bk'); bake('room',G['room'],(S(2048),S(2048)),S(260),False,'bk')
# the model for the page
for g in('room','floor','table'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in G[g]:
        o.select_set(True)
        if 'tex' in o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers['tex'])
        o.data.materials.clear(); 
    bpy.context.view_layer.objects.active=G[g][0]; bpy.ops.object.join(); G[g][0].name=g
    m=D.materials.new(g); G[g][0].data.materials.append(m)
    for p in G[g][0].data.polygons: p.material_index=0
bpy.ops.object.select_all(action='DESELECT')
for g in('room','floor','table'): G[g][0].select_set(True)
bpy.ops.export_scene.gltf(filepath=HERE+'/out/room.glb',use_selection=True,export_format='GLB',export_yup=True,export_normals=False,export_materials='EXPORT',export_apply=True)
