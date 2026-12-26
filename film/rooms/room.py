"""Bedrooms for the plan block. python room.py <room> <outdir> <size> <spp> [only names,comma] ; 'all' = whole room in one picture."""
import os, sys, math, json
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/hero',H+'/src'];os.environ.setdefault('DD_TEX',H+'/tex')
import bpy, bmesh
from mathutils import Matrix, Vector, Euler
import geo, studio, materials, tvmodel as T, house
from house import House, bx, cyl, pillow, cloth, curtain, mat, PAL
MM=.001
S=materials.simple
PAL.update(wall=((.60,.545,.47),.85),wall2=((.60,.50,.45),.85),wall3=((.42,.47,.45),.85),wall4=((.30,.345,.29),.85),wall5=((.63,.55,.40),.85),bear=((.40,.25,.13),1.),wire=((.02,.02,.02),.6),snow=((.74,.72,.68),.8),sage=((.20,.27,.22),.95),rose=((.50,.27,.22),.95),
 lacq=((.70,.66,.60),.35),navy=((.035,.06,.10),.9),oat=((.50,.43,.34),.95),denim=((.09,.15,.23),.95),sand=((.52,.45,.36),.95),paper=((.78,.75,.69),.9),mustard=((.55,.30,.05),.9),skin=((.30,.16,.09),.5))
rotz=lambda d:Matrix.Rotation(math.radians(d),4,'Z')
at=lambda *p:Matrix.Translation(Vector(p)*MM)
class Room(House):
    XL,XR,D,HT=-2300.,2300.,4600.,2700.
    win=(-1900.,-700.,650.,2250.)       # left wall: y0 y1 z0 z1
    wall='wall'
    def __init__(s,sc):
        s.items={};s.cur=None;super().__init__(sc);s.build()
    def ob(s,*a,**k):
        o=super().ob(*a,**k)
        s.items.setdefault(s.cur,[]).append(o);return o
    def put(s,name,bms,mats,M,smooth=35.):
        o=s.ob(name,bms,mats,(0,0,0),smooth);o.matrix_world=M;return o
    def glow(s,at_,power,r=40,color=(1,.68,.4)):
        l=s.lamp(at_,power,r,color);l.data.energy=power;l.visible_glossy=l.visible_camera=False;s.items.setdefault(s.cur,[]).append(l);return l
    def shell(s):
        O=s.ob;X0,X1,D,HT=s.XL,s.XR,s.D,s.HT;y0,y1,z0,z1=s.win
        O('BACK',[(geo.box((X0-130,0,-20),(X1+130,130,HT)),0)],[s.wall])
        O('LEFT',[(geo.box(*q),0) for q in (((X0-130,-D,-20),(X0,y0,HT)),((X0-130,y1,-20),(X0,0,HT)),((X0-130,y0,-20),(X0,y1,z0)),((X0-130,y0,z1),(X0,y1,HT)))],[s.wall])
        O('RIGHT',[(geo.box((X1,-D,-20),(X1+130,0,HT)),0)],[s.wall])
        O('CEIL',[(geo.box((X0,-D,HT),(X1,0,HT+100)),0)],['snow'])
        O('FLOOR',[(geo.box((X0,-D,-20),(X1,0,0)),0)],['planks'])
        O('SKIRT',[(bx((X0,-16,0),(X1,0,110),3),0),(bx((X0,-D,0),(X0+16,-16,110),3),0),(bx((X1-16,-D,0),(X1,-16,110),3),0)],['snow'])
        f=55;b=[]
        for a in (((y0+f,z0),(y1-f,z0+f)),((y0+f,z1-f),(y1-f,z1)),((y0,z0),(y0+f,z1)),((y1-f,z0),(y1,z1)),(((y0+y1)/2-f/2,z0+f),((y0+y1)/2+f/2,z1-f))):
            b.append((bx((X0-90,a[0][0],a[0][1]),(X0-30,a[1][0],a[1][1]),3),0))
        b.append((bx((X0-30,y0-40,z0-40),(X0+70,y1+40,z0+3),4),0))
        O('WIN',b,['snow'])
        O('SKY',[(geo.box((X0-900,y0-2500,-600),(X0-890,y1+2500,4200)),0)],['daysky'])
    def lights(s):
        y0,y1,z0,z1=s.win
        s.area=studio.area('Win',((s.XL-150)*MM,(y0+y1)/2*MM,(z0+z1)/2*MM),(0,-1.4,.9),(y1-y0)*MM,95,(.92,.96,1.),size_y=(z1-z0)*MM,spread=170,collection=s.col)
        a=studio.area('Front',(.6,-5.2,2.5),(0,-.6,.9),3.4,62,(1.,.95,.88),size_y=2.2,spread=160,collection=s.col)
        for o in (s.area,a):o.visible_camera=o.visible_glossy=False
        sd=bpy.data.lights.new('Sun','SUN');sd.angle=math.radians(1.6);sd.energy=5.5;sd.color=(1,.83,.62)
        o=bpy.data.objects.new('Sun',sd);s.col.objects.link(o);o.rotation_euler=Vector(s.sun).to_track_quat('-Z','Y').to_euler()
        bpy.data.objects['SKY'].visible_shadow=False
        w=bpy.data.worlds.new('W');w.use_nodes=True;s.sc.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.95,.88,1);w.node_tree.nodes['Background'].inputs[1].default_value=.25
    sun=(1.,.62,-.62)
    # ---- things
    def curtains(s,m='snow'):
        y0,y1,_,z1=s.win;x=s.XL+90;c=(y0+y1)/2;L=(y1-y0)+760
        rod=geo.cylinder(13,c-L/2,c+L/2,24);geo.transform(rod,Matrix.Rotation(math.radians(-90),4,'X'))
        fin=[(T._moved(geo.lathe([(0,-26),(18,-18),(26,0),(18,18),(0,26)],24),(0,y,0)),0) for y in(c-L/2,c+L/2)]
        br=[(bx((-90,y-8,-8),(8,y+8,8),2),0) for y in(c-L/2+80,c+L/2-80)]
        s.ob('ROD',[(rod,0),*fin,*br],['brassy'],(x,0,2430))
        for i,y in enumerate((c-L/2+230,c+L/2-230)):
            o=s.put(f'CURT{i}',[(curtain(430,2405,8,44),0)],[m],at(x,y,2420)@rotz(90),80);o.modifiers.new('t','SOLIDIFY').thickness=.004
    def art(s,name,M,w,h,m='art',fr='oak'):
        d,f=30,22;r=[(bx(a,b,3),0) for a,b in(((-w/2,-d,h/2-f),(w/2,0,h/2)),((-w/2,-d,-h/2),(w/2,0,-h/2+f)),((-w/2,-d,-h/2+f),(-w/2+f,0,h/2-f)),((w/2-f,-d,-h/2+f),(w/2,0,h/2-f)))]
        r+=[(geo.box((-w/2+4,-18,-h/2+4),(w/2-4,-4,h/2-4)),2),(geo.box((-w/2+w*.14,-19,-h/2+h*.12),(w/2-w*.14,-17,h/2-h*.12)),1)]
        s.put(name,r,[fr,m,'paper'],M)
    def lampset(s,x,y,z,k=1.,body='clay'):
        s.ob(f'NB{x}',[(geo.lathe([(0,0),(62*k,0),(80*k,40*k),(84*k,90*k),(62*k,150*k),(24*k,190*k),(14*k,240*k),(0,240*k)],48),0)],[body],(x,y,z))
        o=s.ob(f'NSH{x}',[(geo.lathe([(150*k,0),(112*k,190*k),(109*k,190*k),(147*k,0)],56,True),0)],['shade'],(x,y,z+200*k));o['on']=.55
        s.glow((x,y,z+290*k),4.5,45)
    def legs(s,n,pts,z0,z1,r1,r2,m,M=Matrix()):
        for i,(x,y) in enumerate(pts):s.put(f'{n}{i}',[(geo.cylinder(r1,z0,z1,24,r2),0)],[m],M@at(x,y,0),50)
    def bed(s,cx,w,L,head,throw,pil,wood='walnut'):
        z=0
        s.ob('HEAD',[(bx((-w/2-60,-90,60),(w/2+60,0,1130),34,5),0)]+[(bx((-w/2-50+i*(w+100)/6,-122,420),(-w/2-50+(i+1)*(w+100)/6-8,-60,1115),26,4),0) for i in range(6)],[head],(cx,-18,z))
        for k in(-1,1):s.ob(f'RAIL{k}',[(bx((-15,-L,150),(15,0,330),5),0)],[wood+'_y'],(cx+k*(w/2-15),-110,z))
        s.ob('FOOT',[(bx((-w/2,-30,150),(w/2,0,330),5),0)],[wood+'_x'],(cx,-110-L,z))
        s.legs('BL',[(cx+a*(w/2-60),-110-L/2+b*(L/2-60)) for a in(-1,1) for b in(-1,1)],0,160,20,28,wood+'_z')
        s.ob('MATT',[(bx((-w/2+20,-L+20,300),(w/2-20,-8,540),60,5),0)],['white'],(cx,-110,z))
        o=s.ob('DUVET',[(cloth(w-10,L-560,300,3,64,56),0)],['snow'],(cx,-620,z+560),smooth=80);m=o.modifiers.new('t','SOLIDIFY');m.thickness,m.offset=.030,1;o.modifiers.new('s','SUBSURF').render_levels=1
        o=s.ob('THROW',[(cloth(w+60,460,300,8,60,24),0)],[throw],(cx,-1590,z+606),smooth=80);o.modifiers.new('t','SOLIDIFY').thickness=.018;o.modifiers.new('s','SUBSURF').render_levels=1
        k=w/1640
        for i,(x,y,mm,tl,zz,sz) in enumerate(((-400,-215,'white',58,760,700),(400,-215,'white',58,760,700),(-360,-345,pil[0],56,730,560),(360,-345,pil[0],56,730,560),(0,-450,pil[1],56,700,430))):
            s.put(f'PIL{i}',[(pillow(sz*k,430 if i<4 else 300,170,i+9,26),0)],[mm],at(cx+x*k,y,z+zz)@Euler((math.radians(tl),0,0)).to_matrix().to_4x4(),80)
    def nightstand(s,x,y,m='walnut_x',lamp=True):
        s.ob(f'NS{x}',[(bx((-230,-400,150),(230,0,520),10,3),0),(bx((-216,-412,164),(216,-398,330),3),0),(bx((-216,-412,338),(216,-398,506),3),0),(cyl(0,-418,245,255,12),1),(cyl(0,-418,420,430,12),1)],[m,'brassy'],(x,y,0))
        s.legs(f'NL{x}',[(x+a*190,y-200+b*160) for a in(-1,1) for b in(-1,1)],0,152,9,13,'brassy')
        if lamp:s.lampset(x,y-190,520)
    def dresser(s,M,m='walnut_x',w=1240,d=470,h=800):
        b=[(bx((-w/2,-d,140),(w/2,0,h),8,3),0)]
        for i in(0,1):
            for j in(0,1):
                x0=-w/2+18+i*(w/2-12);z0=160+j*(h-170)/2
                b.append((bx((x0,-d-14,z0),(x0+w/2-24,-d+4,z0+(h-170)/2-14),4),0));b.append((bx((x0+w/4-82,-d-34,z0+(h-170)/4-4),(x0+w/4+58,-d-22,z0+(h-170)/4+6),3),1))
                b+=[(bx((x0+w/4-12+k*58,-d-30,z0+(h-170)/4-3),(x0+w/4-4+k*58,-d-10,z0+(h-170)/4+5),1),1) for k in(-1,1)]
        s.put('DR',b,[m,'brassy'],M)
        s.legs('DL',[(a*(w/2-60),-d/2+c*(d/2-60)) for a in(-1,1) for c in(-1,1)],0,142,12,17,'brassy',M)
        s.put('DV',[(geo.lathe([(0,0),(52,0),(74,50),(78,110),(52,190),(34,226),(40,250),(34,250),(28,226),(0,200)],56),0)],['clay'],M@at(w/2-230,-d/2,h),50)
        s.put('DB',[(bx((-150,-105,0),(150,105,32),3),0),(bx((-130,-95,32),(125,90,58),3),1)],['navy','paper'],M@at(-w/2+260,-d/2,h)@rotz(12))
    def plant(s,n,x,y,k=1.,seed=5):
        import random
        from scene_plant import plant
        plant(s,n,(x,y,0),k,seed,(s.XL,s.XR,0))
    def armchair(s,M,m='teal'):
        s.put('RC_S',[(bx((-290,-390,300),(290,240,455),70,6),0),(bx((-380,-360,170),(380,390,315),45,5),0)],[m],M,60)
        bk=bx((-370,-90,0),(370,90,520),85,6);geo.transform(bk,Matrix.Rotation(math.radians(-10),4,'X'))
        s.put('RC_B',[(T._moved(bk,(0,300,330)),0)]+[(bx((k*345-65,-350,250),(k*345+65,380,600),62,6),0) for k in(-1,1)],[m],M,60)
        s.put('RC_P',[(pillow(430,300,150,4,24),0)],['oat'],M@at(20,120,600)@Euler((math.radians(66),0,math.radians(5))).to_matrix().to_4x4(),80)
        s.legs('RL',[(a*300,b*300) for a in(-1,1) for b in(-1,1)],0,182,12,18,'walnut_z',M)
    def sidetable(s,x,y,r=215,h=520):
        s.ob('ST',[(geo.lathe([(0,0),(150,0),(150,10),(14,16),(14,h-24),(r,h-22),(r+4,h-10),(r,h),(0,h)],64),0)],['brassy'],(x,y,0),50)
        s.ob('STT',[(geo.lathe([(0,h),(r-10,h),(r-10,h+6),(0,h+6)],64),0)],['walnut_x'],(x,y,0),50)
        s.ob('STC',[(geo.lathe([(0,0),(34,0),(42,60),(42,82),(37,82),(36,60),(0,10)],40),0)],['paper'],(x+60,y-40,h+6),50)
        s.put('STB',[(bx((-95,-65,0),(95,65,24),3),0)],['coral'],at(x-70,y+40,h+6)@rotz(24))
    def vanity(s,x,y):
        w,d,h=1180.,440.,760.
        b=[(bx((-w/2,-d,h-26),(w/2,0,h),9,3),0)]
        for k in(-1,1):
            c=k*(w/2-165);b.append((bx((c-155,-d+12,h-430),(c+155,-10,h-28),6),0))
            for j in range(3):
                z=h-424+j*132;b+=[(bx((c-147,-d-2,z),(c+147,-d+16,z+124),4),0),(cyl(c,-d-14,z+57,z+67,11),1)]
        b.append((bx((-w/2+325,-d+30,h-120),(w/2-325,-d+44,h-28),4),0))
        s.ob('VAN',b,['lacq','brassy'],(x,y,0))
        s.legs('VL',[(x+a*(w/2-40),y-d/2+c*(d/2-45)) for a in(-1,1) for c in(-1,1)]+[(x+a*(w/2-290),y-d/2+c*(d/2-45)) for a in(-1,1) for c in(-1,1)],0,h-425,10,15,'brassy')
        mw,mh=900.,760.;z=h+30
        s.ob('VM',[(bx((-mw/2,-60,z),(mw/2,-20,z+mh),26,4),0),(bx((-mw/2+86,-63,z+86),(mw/2-86,-58,z+mh-86),2),1),(bx((-230,-150,h),(230,-20,h+14),6),0),(bx((-60,-50,h),(60,-30,z+40),4),0)],['lacq','mirror'],(x,y,0))
        pts=[(k*(mw/2-43),z+60+i*(mh-120)/5) for k in(-1,1) for i in range(6)]+[(-(mw/2-43)+j*(mw-86)/6,z+mh-43) for j in range(1,6)]
        for i,(bxx,bz) in enumerate(pts):
            q=bmesh.new();bmesh.ops.create_icosphere(q,subdivisions=3,radius=25)
            s.ob(f'BULB{i}',[(q,0)],['bulb'],(x+bxx,y-84,bz),80)
        for k in(-1,1):s.glow((x+k*330,y-190,z+mh*.55),5.,120,(1,.78,.55))
        # on the top: bottles, brushes, a dish
        for i,(px,r,hh,mm) in enumerate(((-470,24,95,'glassy'),(-410,18,130,'brassy'),(-352,28,60,'rose'),(420,30,70,'clay'),(480,17,120,'glassy'))):
            s.ob(f'BT{i}',[(geo.lathe([(0,0),(r,0),(r,hh*.7),(r*.45,hh*.78),(r*.45,hh),(0,hh)],32),0)],[mm],(x+px,y-230,h),50)
        for i in range(5):
            m=geo.cylinder(3.2,0,150,10);geo.transform(m,Euler((math.radians(6*(i-2)),math.radians(7*((i*2)%5-2)),0)).to_matrix().to_4x4());s.ob(f'BR{i}',[(m,0)],['walnut_z'],(x+420,y-230,h+40),50)
    def stool(s,x,y):
        s.ob('PF',[(geo.lathe([(0,150),(200,150),(222,175),(228,260),(226,390),(205,430),(120,446),(0,448)],72),0)],['rose'],(x,y,0),80)
        s.ob('PFB',[(geo.lathe([(0,0),(198,0),(204,20),(204,150),(0,150)],72),0)],['brassy'],(x,y,0),50)
    def tallmirror(s,x,z0,w,h):
        r=w/2
        def arch(rr,y0,y1,zc,zb):
            p=[(rr*math.cos(t),zc+rr*math.sin(t)) for t in[math.pi*i/48 for i in range(49)]]+[(-rr,zb),(rr,zb)]
            bm=geo.extrude_z(p,y0,y1);geo.transform(bm,Matrix.Rotation(math.radians(90),4,'X'));return bm
        s.ob('TM',[(arch(r,4,40,z0+h-r,z0),0),(arch(r-20,36,44,z0+h-r,z0+20),1)],['brassy','mirror'],(x,0,0),50)
    def rug(s,x,y,w,d,m='rugc'):
        s.ob('RUG',[(bx((-w/2,-d/2,0),(w/2,d/2,14),6),0)],[m],(x,y,1))
def daysky():
    m,g,b=materials._new('daysky');x,y,z=g.sep(g.add('ShaderNodeTexCoord').outputs['Object'])
    g.set(b,'Base Color',(0,0,0,1));g.set(b,'Emission Color',g.mix(g.maprange(z,.2,2.6,0.,1.),(1.,.93,.80,1),(.72,.86,.98,1)));g.set(b,'Emission Strength',2.2);materials._made['daysky']=m
def backs(paint=(.60,.50,.45)):         # the wall behind the viewer wears the room's own paint
    for n,c in(('back1',(paint[0],paint[1]*.94,paint[2]*.911,1)),('back2',(.80,.74,.67,1)),('back3',(.72,.66,.59,1))):
        m,g,b=materials._new(n);x,y,z=g.sep(g.add('ShaderNodeTexCoord').outputs['Object'])
        g.set(b,'Base Color',(0,0,0,1));g.set(b,'Emission Color',g.mix(g.maprange(x,-2.2,2.2,0.,1.),c,tuple(k*.62 for k in c[:3])+(1,)));g.set(b,'Emission Strength',.75);materials._made[n]=m
def bulb():
    m,g,b=materials._new('bulb');g.set(b,'Base Color',(1,.95,.88,1));g.set(b,'Emission Color',(1.,.66,.34,1));g.set(b,'Emission Strength',5.);materials._made['bulb']=m
def picture(n,f,w,h,e):
    m,g,b=materials._new(n);x,y,z=g.sep(g.add('ShaderNodeTexCoord').outputs['Object'])
    t=g.add('ShaderNodeTexImage',{'image':bpy.data.images.load(H+'/tex/'+f)},Vector=g.comb(g.math('ADD',g.math('DIVIDE',x,w),.5),g.math('ADD',g.math('DIVIDE',z,h),.5),0.)).outputs['Color']
    g.set(b,'Base Color',(0,0,0,1));g.set(b,'Emission Color',t);g.set(b,'Emission Strength',e);g.set(b,'Roughness',.25);materials._made[n]=m
def game():
    picture('game','game.png',.94,.53,1.1);picture('sea','sea.png',1.43,.804,1.15)
class Two(Room):
    XL,XR=-2000.,2150.
    order=['curtain','art','night','night2','bed','dresser'];cam=((.22,-5.35,1.42),(.10,-.55,.93),33.)
    def build(s):
        s.cur='room';s.rug(-60,-1800,2500,1900)
        s.cur='curtain';s.curtains()
        s.cur='art';s.art('ART',at(-60,-2,1690),1100,700)
        for k,n in((-1,'night2'),(1,'night')):s.cur=n;s.nightstand(-60+k*1150,-20)
        s.cur='bed';s.bed(-60,1640,2060,'oat','teal',('oat','coral'))
        s.cur='dresser';s.dresser(at(s.XR-16,-1560,0)@rotz(-90))
class Beauty(Room):
    XL,XR=-2050.,1950.
    wall='wall2';order=['curtain','art','mirror','vanity','table','chair'];cam=((.45,-5.0,1.40),(.02,-.4,.93),34.)
    def build(s):
        s.cur='room';s.rug(-250,-1700,2700,1700,'oat')
        # what the mirrors see: the wall behind the viewer, with a door; nothing else sees it
        for n,b,m in(('BKW',[(geo.box((s.XL-900,-6900,-20),(s.XR+900,-6880,3400)),0)],'back1'),('BKD',[(bx((180,-6880,0),(1080,-6850,2080),6),0),(bx((290,-6850,1150),(970,-6840,1950),4),1),(bx((290,-6850,180),(970,-6840,1000),4),1)],'back2')):
            q=s.ob(n,b,[m] if len(b)==1 else ['back2','back3'])
            for a in('camera','diffuse','shadow','transmission','volume_scatter'):setattr(q,'visible_'+a,False)
        s.cur='curtain';s.curtains()
        s.cur='art';s.art('ART',at(1430,-2,1500),560,760)
        s.cur='mirror';s.tallmirror(-1130,480,700,1600)
        s.cur='vanity';s.vanity(330,-20);s.stool(330,-830)
        s.cur='table';s.sidetable(-560,-1420)
        s.cur='chair';s.armchair(at(-1130,-1620,14)@rotz(38),'sage')
class Teen(Room):
    XL,XR=-2150.,2050.
    wall='wall3';order=['curtain','hooks','tv','shelf','desk','bed'];cam=((-.02,-5.35,1.42),(-.06,-.5,.93),33.)
    def shelf(s,x,w=760,h=1880,d=300):
        n=5;b=[(bx((k*(w/2)-(22 if k>0 else 0),-d,0),(k*(w/2)+(0 if k>0 else 22),0,h),3),0) for k in(-1,1)]
        zs=[60+i*(h-82)/n for i in range(n+1)];b+=[(bx((-w/2+20,-d+4,z),(w/2-20,-4,z+22),2),0) for z in zs]+[(geo.box((-w/2+10,-6,40),(w/2-10,-1,h-10)),0)]
        s.ob('SH',b,['oak'],(x,-2,0))
        import random;R=random.Random(8);cols=['navy','coral','paper','teal','mustard','clay','oat'];by={}
        for i,(a,e) in enumerate(((-.94,.1),(-.1,.92),(-.94,-.2),(.0,.9))):
            z=zs[i+1]+22;q=-w/2+22+(a+1)/2*(w-44);lim=-w/2+22+(e+1)/2*(w-44)
            while q<lim:
                t=R.uniform(18,42);hh=R.uniform(180,262);by.setdefault(R.choice(cols),[]).append((bx((q,-d+40+R.uniform(0,30),z),(q+t-1.5,-40,z+hh),2),0));q+=t
        for c,l in by.items():s.ob('BK'+c,l,[c],(x,-2,0))
        for k,c in((-1,'navy'),(1,'mustard')):s.ob(f'BX{k}',[(bx((k*172-160,-d+12,84),(k*172+160,-30,330),14,3),0)],[c],(x,-2,0))
        s.ob('GLOBE',[(geo.lathe([(0,0),(58,0),(58,10),(8,18),(8,40),(0,40)],40),0)],['brassy'],(x+220,-150,zs[1]+22));q=bmesh.new();bmesh.ops.create_icosphere(q,subdivisions=4,radius=88);s.ob('GLOBE2',[(q,0)],['teal'],(x+220,-150,zs[1]+142),80)
        s.ob('POT',[(geo.lathe([(0,0),(52,0),(66,110),(58,110),(48,20),(0,20)],40),0)],['clay'],(x-180,-150,zs[4]+22))
        for i in range(16):
            l=geo.cylinder(5,0,R.uniform(90,170),8,1);geo.transform(l,Matrix.Rotation(R.uniform(0,6.3),4,'Z')@Matrix.Rotation(R.uniform(.1,.8),4,'X'));s.ob(f'LF{i}',[(l,0)],['leaf'],(x-180,-150,zs[4]+120))
    def desk(s,x,w=1360,d=620,h=745):
        s.ob('DK',[(bx((-w/2,-d,h-30),(w/2,0,h),5,3),0)]+[(bx((w/2-370,-d+30,h-560+i*176),(w/2-22,-20,h-392+i*176),4),1) for i in range(3)],['oak','snow'],(x,-16,0))
        s.ob('DKH',[(cyl(w/2-196,-d+18,h-430+i*176,h-420+i*176,34),0) for i in range(3)],['brassy'],(x,-16,0))
        s.ob('DLG',[(bx((-w/2+30+a,-d+30,0),(-w/2+62+a,-d+62,h-30),3),0) for a in(0,)]+[(bx((-w/2+30,-62,0),(-w/2+62,-30,h-30),3),0),(bx((w/2-360,-d+40,0),(w/2-32,-30,h-560),3),0)],['black'],(x,-16,0))
        s.ob('KB',[(bx((-210,-70,0),(210,70,18),6,3),0),(bx((300,-55,0),(362,50,30),18,4),0)],['black'],(x-120,-420,h));s.ob('MP',[(bx((-330,-160,0),(470,130,4),2),0)],['navy'],(x-120,-420,h))
        for k in(-1,1):s.ob(f'SPK{k}',[(bx((-55,-120,0),(55,0,210),8,3),0),(geo.transform(geo.cylinder(38,0,3,32),Matrix.Rotation(math.radians(90),4,'X')) or geo.box((-1,-121,60),(1,-120,62)),1)],['black','clay'],(x+k*560,-60,h))
        # desk chair, half turned
        M=at(x-140,-1010,0)@rotz(196)
        s.put('CH',[(bx((-240,-240,440),(240,230,520),40,5),0)],['coral'],M,60);q=bx((-215,-34,0),(215,34,480),60,6);geo.transform(q,Matrix.Rotation(math.radians(-9),4,'X'));s.put('CHB',[(T._moved(q,(0,235,590)),0)],['coral'],M,60)
        l=[(geo.cylinder(26,90,440,28),0),(bx((-26,225,430),(26,255,700),5),0),(bx((-26,0,425),(26,255,445),5),0)]
        for i in range(5):
            r=bx((0,-20,62),(285,20,92),8);geo.transform(r,Matrix.Rotation(i*2*math.pi/5+.3,4,'Z'));l.append((r,0));a=i*2*math.pi/5+.3;l.append((cyl(272*math.cos(a),272*math.sin(a),0,62,27),0))
        s.put('CHL',l,['black'],M,50)
    def tv(s,x,z):
        s.ob('TV',[(bx((-485,-46,-280),(485,-14,280),6,3),0)],['black'],(x,0,z));s.ob('TVS',[(geo.box((-470,-48,-265),(470,-46.4,265)),0)],['game'],(x,0,z))
    def hooks(s,y,z=1560):
        M=at(s.XR,y,z)@rotz(-90)
        s.put('HK',[(bx((-430,-24,-48),(430,0,48),6,3),0)],['oak'],M)
        for i in range(5):
            q=geo.cylinder(11,0,78,20,13);geo.transform(q,Matrix.Rotation(math.radians(72),4,'X'));s.put(f'HK{i}',[(T._moved(q,(-340+i*170,-20,-8)),0)],['brassy'],M,50)
        s.put('BAG',[(bx((-165,-235,-560),(165,-60,-110),80,6),0),(bx((-125,-290,-530),(125,-190,-320),42,5),1),(bx((-24,-110,-130),(24,-70,-10),12,3),1)],['mustard','navy'],M@at(-170,0,0),60)
        c=geo.lathe([(0,96),(52,86),(88,52),(100,0),(94,0),(82,48),(0,88)],48);geo.transform(c,Matrix.Rotation(math.radians(78),4,'X'));s.put('CAP',[(T._moved(c,(170,-52,-60)),0)],['teal'],M,60)
    def build(s):
        s.cur='room';s.rug(-150,-1750,2300,1500,'oat')
        s.cur='curtain';s.curtains()
        s.cur='hooks';s.hooks(-1150)
        s.cur='tv';s.tv(1130,1420)
        s.cur='shelf';s.shelf(-60)
        s.cur='desk';s.desk(1130)
        s.cur='bed';s.bed(-1220,1040,2000,'denim','mustard',('oat','navy'),'oakb')
class Living(Room):
    XL,XR=-2250.,2150.
    wall='wall4';order=['curtain','tv','cover','sound','console','shelves'];cam=((.02,-5.45,1.36),(0.,-.5,.95),33.)
    def build(s):
        c=-150
        s.cur='room';s.rug(c,-2000,2900,1700,'oat');s.armchair(at(1500,-1950,14)@rotz(-42),'boucle')
        # a coffee table keeps the rug from looking lost
        s.ob('CTT',[(geo.lathe([(0,372),(430,372),(438,382),(438,398),(430,408),(0,408)],96),0)],['walnut_x'],(c-250,-2150,0),50);s.ob('CTB',[(geo.lathe([(0,0),(230,0),(236,8),(150,40),(150,340),(236,366),(230,372),(0,372)],96),0)],['walnut_x'],(c-250,-2150,14),50)
        s.put('CTK',[(bx((-150,-105,0),(150,105,30),3),0),(bx((-125,-90,30),(120,88,54),3),1)],['coral','paper'],at(c-330,-2160,408)@rotz(18));s.ob('CTV',[(geo.lathe([(0,0),(52,0),(80,44),(78,84),(70,84),(68,50),(0,18)],56),0)],['clay'],(c-60,-2110,408),50)
        s.cur='curtain';s.curtains()
        s.cur='tv';s.ob('TV',[(bx((-727,-52,-416),(727,-16,416),7,3),0)],['black'],(c,0,1420));s.ob('TVS',[(geo.box((-715,-54,-402),(715,-52.4,402)),0)],['sea'],(c,0,1420))
        s.ob('CORD',[(bx((-5,-14,300),(5,-4,1010),4,3),0)],['wire'],(c+30,0,0));s.ob('OUTL',[(bx((-36,-8,250),(36,0,365),4,3),0)],['snow'],(c+30,0,0))
        s.cur='cover';s.ob('COV',[(bx((-24,-24,235),(24,0,1012),5,3),0)],['snow'],(c+30,0,0))
        s.cur='sound';s.ob('SB',[(bx((-480,-108,0),(480,-26,64),20,5),0)],['black'],(c,0,850))
        s.cur='console';w,d,h=2000.,420.,470.
        b=[(bx((-w/2,-d,120),(w/2,0,h),9,3),0)]
        for k in range(4):
            x0=-w/2+16+k*(w-32)/4;b.append((bx((x0+3,-d-16,136),(x0+(w-32)/4-3,-d+4,h-16),5),0));b+=[(bx((x0+20+i*((w-32)/4-44)/13,-d-23,146),(x0+20+i*((w-32)/4-44)/13+17,-d-12,h-26),4,2),0) for i in range(14)]
        s.ob('CN',b,['walnut_z'],(c,-6,0));s.legs('CNL',[(c+a*(w/2-90),-6-d/2+e*(d/2-60)) for a in(-1,1) for e in(-1,1)],0,122,13,18,'brassy')
        s.ob('CNV',[(geo.lathe([(0,0),(48,0),(86,60),(90,120),(50,200),(30,236),(38,262),(31,262),(24,236),(0,210)],56),0)],['clay'],(c+800,-210,h),50);s.put('CNB',[(bx((-140,-100,0),(140,100,30),3),0),(bx((-120,-92,30),(120,88,56),3),1),(bx((-100,-80,56),(104,78,78),3),2)],['teal','paper','coral'],at(c-790,-210,h)@rotz(-9))
        s.cur='shelves';sx=1500
        for i,z in enumerate((1230,1620)):
            s.ob(f'SHV{i}',[(bx((-390,-220,0),(390,0,36),5,3),0)],['oak'],(sx,0,z))
        import random;R=random.Random(5);q=-350;by={}
        while q<-60:
            t=R.uniform(20,42);hh=R.uniform(170,240);by.setdefault(R.choice(['coral','paper','teal','mustard','clay']),[]).append((bx((q,-180,1266),(q+t-1.5,-40,1266+hh),2),0));q+=t
        for k,l in by.items():s.ob('SBK'+k,l,[k],(sx,0,0))
        s.ob('SV1',[(geo.lathe([(0,0),(40,0),(62,50),(66,110),(34,170),(24,196),(30,214),(24,214),(18,196),(0,170)],48),0)],['paper'],(sx+190,-110,1266),50)
        s.put('SFR',[(bx((-90,-16,0),(90,0,240),4),0),(geo.box((-70,-18,22),(70,-15,218)),1)],['brassy','art'],at(sx-190,-50,1656)@Euler((math.radians(-7),0,0)).to_matrix().to_4x4())
        s.ob('SPT',[(geo.lathe([(0,0),(52,0),(66,104),(58,104),(48,20),(0,20)],40),0)],['clay'],(sx+170,-110,1656))
        for i in range(26):
            l=geo.cylinder(6,0,R.uniform(90,190),8,1);geo.transform(l,Matrix.Rotation(R.uniform(0,6.3),4,'Z')@Matrix.Rotation(R.uniform(.1,1.),4,'X'));s.ob(f'SLF{i}',[(l,0)],['leaf'],(sx+170,-110,1656+94))
class Nursery(Room):
    XL,XR=-2100.,2050.
    wall='wall5';order=['curtain','art','crib','shelf','dresser','anchor'];cam=((.02,-5.3,1.36),(0.,-.5,.94),33.)
    def crib(s,x,w=1420,d=760,h=940):
        b=[]
        for k in(-1,1):
            b.append((bx((k*(w/2-22)-22,-d,0),(k*(w/2-22)+22,-d+44,h),8,3),0));b.append((bx((k*(w/2-22)-22,-44,0),(k*(w/2-22)+22,0,h),8,3),0))
            for z in(h-46,250):b.append((bx((k*(w/2-22)-16,-d+20,z),(k*(w/2-22)+16,-20,z+40),6,3),0))
            b+=[(cyl(k*(w/2-22),-d+22+(i+1)*(d-44)/9,270,h-30,9),0) for i in range(8)]
        for y in(-d+22,-22):
            for z in(h-46,250):b.append((bx((-w/2+30,y-16,z),(w/2-30,y+16,z+40),6,3),0))
            b+=[(cyl(-w/2+44+(i+1)*(w-88)/18,y,270,h-30,9),0) for i in range(17)]
        s.ob('CR',b,['oak'],(x,-25,0),40)
        s.ob('CRM',[(bx((-w/2+50,-d+48,300),(w/2-50,-48,430),30,4),0)],['white'],(x,-25,0))
    def bear(s,x,y,z,k=1.):
        def ball(n,p,r,m='bear',sc=(1,1,1)):
            q=bmesh.new();bmesh.ops.create_icosphere(q,subdivisions=4,radius=r*k);geo.transform(q,Matrix.Diagonal((*sc,1)));s.ob(n,[(q,0)],[m],(x+p[0]*k,y+p[1]*k,z+p[2]*k),80)
        ball('B0',(0,0,105),95,sc=(1,.85,1.1));ball('B1',(0,-12,255),76)
        for a in(-1,1):ball(f'BE{a}',(a*58,-4,318),27);ball(f'BA{a}',(a*98,-30,130),36,sc=(.8,.9,1.6));ball(f'BL{a}',(a*62,-90,34),42,sc=(.85,1.6,.85));ball(f'BY{a}',(a*26,-80,272),7,'black')
        ball('BM',(0,-74,238),30,'oat');ball('BN',(0,-103,246),9,'black')
    def build(s):
        s.cur='room';s.ob('RUGR',[(geo.lathe([(0,0),(1080,0),(1086,6),(1080,14),(0,14)],128),0)],['white'],(-150,-1950,1),50)
        s.bear(330,-1500,14,1.15)
        for i,(r,m) in enumerate(((95,'teal'),(82,'mustard'),(69,'coral'),(56,'oat'))):s.ob(f'RG{i}',[(geo.lathe([(18,0),(r-14,0),(r,16),(r,30),(r-14,46),(18,46)],48),0)],[m],(-420,-1900,15+i*46),50)
        s.ob('BSK',[(geo.lathe([(0,0),(190,0),(225,60),(232,300),(220,306),(210,290),(205,70),(0,20)],72),0)],['oat'],(1720,-1500,0),50)
        q=bmesh.new();bmesh.ops.create_icosphere(q,subdivisions=4,radius=110);s.ob('BLL',[(q,0)],['coral'],(1690,-1530,300),80);q=bmesh.new();bmesh.ops.create_icosphere(q,subdivisions=4,radius=85);s.ob('BLL2',[(q,0)],['teal'],(1800,-1440,290),80)
        s.cur='curtain';s.curtains()
        s.cur='art';s.art('ART',at(1230,-2,1560),900,620)
        s.cur='crib';s.crib(-980);s.put('BLK',[(bx((-150,-24,-300),(150,22,12),10,4),0)],['sage'],at(-560,-25-760+22,955))
        s.cur='shelf';w,h,d=760.,820.,300.;x=290
        b=[(bx((k*(w/2)-(22 if k>0 else 0),-d,0),(k*(w/2)+(0 if k>0 else 22),0,h),3),0) for k in(-1,1)]+[(bx((-w/2+20,-d+4,z),(w/2-20,-4,z+22),2),0) for z in(40,410,h-22)]+[(bx((-11,-d+8,60),(11,-6,h-20),2),0),(geo.box((-w/2+10,-6,40),(w/2-10,-1,h-10)),0)]
        s.ob('KX',b,['oak'],(x,-2,0))
        for n,(k,m) in enumerate(((-1,'coral'),(1,'sage'))):s.ob(f'KB{n}',[(bx((k*183-160,-d+14,64),(k*183+160,-30,330),16,3),0)],[m],(x,-2,0))
        import random;R=random.Random(12);q=-w/2+30;by={}
        while q<-30:
            t=R.uniform(10,26);hh=R.uniform(190,290);by.setdefault(R.choice(['coral','paper','teal','mustard','navy']),[]).append((bx((q,-d+50,434),(q+t-1.5,-40,434+hh),2),0));q+=t
        for k,l in by.items():s.ob('NB'+k,l,[k],(x,-2,0))
        for i,(px,pz,m) in enumerate(((90,434,'mustard'),(190,434,'teal'),(138,524,'coral'))):s.put(f'CB{i}',[(bx((-44,-44,0),(44,44,88),7,3),0)],[m],at(x+px+20,-170,pz)@rotz(8*i-6))
        s.cur='dresser';s.dresser(at(1300,-4,0),'lacq',1100,480,820)
        s.cur='anchor'
        for k in(-1,1):s.ob(f'AN{k}',[(bx((-26,-9,905),(26,0,985),4,3),0),(bx((-13,-13,812),(13,-5,930),3),1),(cyl(0,-10,960,970,7),1)],['brassy','brassy'],(1300+k*120,0,0))
ROOMS=dict(two=Two,beauty=Beauty,teen=Teen,living=Living,nursery=Nursery)
_m=house.mat
def mat2(k):
    return _m('oak') if k.startswith('oakb') else _m(k)
house.mat=mat2
def main(room,out,size,spp,only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc['mood']='stage';daysky();bulb();backs();game();S('glassy',(.55,.42,.32),.12)
    R=ROOMS[room](sc);R.lights()
    cd=bpy.data.cameras.new('C');c=bpy.data.objects.new('C',cd);R.col.objects.link(c);sc.camera=c
    p,t,l=R.cam;c.location=p;c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();cd.lens=l;cd.sensor_width=36;cd.sensor_fit='HORIZONTAL';cd.clip_start=.05
    # verticals stay vertical
    c.rotation_euler.x=math.radians(90);cd.shift_y=(t[2]-p[2])/(Vector(t[:2])-Vector(p[:2])).length*l/36
    studio.render_setup(sc,res=(size,round(size*.9)),samples=spp,gpu=False,transparent=False);sc.cycles.diffuse_bounces=4;sc.cycles.use_denoising=True;sc.cycles.adaptive_threshold=.02
    sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG';os.makedirs(out,exist_ok=True)
    print(sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.cycles.samples)
    def shot(n,on,alone=None):
        for k,obs in R.items.items():
            for o in obs:
                o.hide_render=(k!=alone) if alone else not(k in(None,'room') or k in on)
        sc.render.film_transparent=bool(alone);sc.cycles.samples=24 if alone else spp;sc.render.image_settings.color_mode='RGBA' if alone else 'RGB'
        sc.render.filepath=f'{out}/{room}-{n}.png';bpy.ops.render.render(write_still=True)
    names=only or ['all','empty']+R.order
    for n in names:
        if n=='all':shot('all',R.order)
        elif n=='empty':shot('empty',[])
        else:shot(n,[n]);shot(n+'-mask',[],alone=n)
if __name__=='__main__':
    a=sys.argv[1:];main(a[0],a[1],int(a[2]),int(a[3]),a[4].split(',') if len(a)>4 else None)
