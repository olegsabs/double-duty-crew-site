"""Faces of two parts in one plane render black on the GPU: python coplanar.py <room>. Pairs inside one turned part (vase, table foot) are false alarms."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rooms_film as F,bpy
from collections import defaultdict
n=sys.argv[1];q=F.Film(n,'wide');q.pose(203);bpy.context.view_layer.update()
g=defaultdict(list)
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render:continue
    m=o.matrix_world
    for p in o.data.polygons:
        if p.area<2e-5:continue
        v=[m@o.data.vertices[i].co for i in p.vertices];N=(m.to_3x3()@p.normal).normalized()
        for a in range(3):
            if abs(N[a])>.9999:
                b=[i for i in range(3) if i!=a];g[a,N[a]>0,round(v[0][a]*2000)].append((min(x[b[0]] for x in v),max(x[b[0]] for x in v),min(x[b[1]] for x in v),max(x[b[1]] for x in v),o.name,v[0]))
seen=set()
for k,l in g.items():
    l.sort(key=lambda t:t[0])
    for i,A in enumerate(l):
        for B in l[i+1:]:
            if B[0]>=A[1]-.001:break
            w=min(A[1],B[1])-max(A[0],B[0]);h=min(A[3],B[3])-max(A[2],B[2])
            if w>.0015 and h>.0015 and (A[4],B[4],k) not in seen:seen.add((A[4],B[4],k));print(n,'xyz'[k[0]],k[1],k[2]/2,A[4],B[4],'%.0fx%.0f'%(w*1e3,h*1e3))
