"""Furniture on a clear background for the request form. python cat.py <out> <spp> <names...>"""
import sys
sys.argv,ARGS=[sys.argv[0]],sys.argv[1:]
from room import *
class Piece(Room):
    win=(-1900.,-700.,650.,2250.)
    def __init__(s,sc,n):s.n=n;super().__init__(sc)
    def shell(s):pass
    def build(s):s.cur='it';PIECES[s.n][0](s)
    def chest(s,cols,rows,w,h,d=470,m='walnut_x'):
        b=[(bx((-w/2,-d,110),(w/2,0,h),8,3),0)];cw=(w-24)/cols;rh=(h-134)/rows
        for i in range(cols):
            for j in range(rows):
                x=-w/2+12+i*cw;z=124+j*rh;c=x+cw/2
                b.append((bx((x+4,-d-14,z),(x+cw-4,-d+4,z+rh-9),4),0));b.append((bx((c-70,-d-34,z+rh/2-9),(c+70,-d-22,z+rh/2+2),3),1))
                b+=[(bx((c+k*56-4,-d-26,z+rh/2-8),(c+k*56+4,-d-10,z+rh/2+1),1),1) for k in(-1,1)]
        s.ob('CH',b,[m,'brassy']);s.legs('CL',[(a*(w/2-60),-d/2+c*(d/2-60)) for a in(-1,1) for c in(-1,1)],0,112,12,17,'brassy')
    def wardrobe(s,n,sw=920.,h=2220.,d=600.):
        w=n*sw;b=[(bx((-w/2-16,-d-24,60),(-w/2,0,h),3),0),(bx((w/2,-d-24,60),(w/2+16,0,h),3),0),(bx((-w/2-16,-d-24,h-16),(w/2+16,0,h),3),0),(geo.box((-w/2,-d,60),(w/2,-4,h-18)),0),(geo.box((-w/2+20,-d+50,0),(w/2-20,-20,62)),2)]
        for i in range(n*2):
            x=-w/2+i*sw/2;b.append((bx((x+3,-d-22,72),(x+sw/2-3,-d-2,h-22),4),3))
            hx=x+(sw/2-42 if i%2==0 else 42);b.append((bx((hx-6,-d-52,980),(hx+6,-d-40,1340),4,3),1));b+=[(bx((hx-5,-d-46,z),(hx+5,-d-18,z+12),1),1) for z in(1000,1308)]
        # the middle section shows an open shelf bay: reads as a wardrobe, not as a wall
        s.ob('WD',b,['walnut_z','brassy','black','lacq'])
    def bunk(s,w=1000.,L=2020.,h=1680.):
        b=[]
        for a in(-1,1):
            for c in(-L,-70.):b.append((bx((a*(w/2-35)-35,c,0),(a*(w/2-35)+35,c+70,h),8,3),0))
            for z in(300,1160):b.append((bx((a*(w/2-35)-14,-L+40,z),(a*(w/2-35)+14,-40,z+130),5),0))
            for z in(1430,):b.append((bx((a*(w/2-35)-14,-L+(40 if a<0 else 700),z),(a*(w/2-35)+14,-40,z+90),5),0))
        for y in(-L+35,-35):
            for z in((300,1160,1430,1560,620) if y>-100 else (300,1160,1430)):b.append((bx((-w/2+50,y-14,z),(w/2-50,y+14,z+100),5),0))
        s.ob('BU',b,['oak'])
        for z,m in((390,'denim'),(1250,'teal')):
            s.ob(f'BM{z}',[(bx((-w/2+56,-L+60,z-40),(w/2-56,-60,z+90),40,5),0)],['white']);s.ob(f'BD{z}',[(bx((-w/2+50,-L+56,z+40),(w/2-50,-620,z+126),34,5),0)],[m])
            s.put(f'BP{z}',[(pillow(620,380,140,z,24),0)],['oat'],at(0,-330,z+130))
        for k in range(5):b2=s.ob(f'LA{k}',[(cyl(0,0,-0,1,1),0)],['oak']) if 0 else None
        lx=w/2+30;s.ob('LAD',[(bx((lx-14,-L+90+q,0),(lx+22,-L+130+q,1540),6,3),0) for q in(0,400)]+[(bx((lx-8,-L+120,z),(lx+16,-L+500,z+34),5),0) for z in range(300,1500,280)],['oak'])
P=lambda f:f
def bed(w,h):
    return lambda s:(s.bed(0,w,2060,'oat','teal',('oat','coral')),lift(s))
def lift(s):
    for o in s.items['it']:
        if o.name.startswith('THROW'):o.location.z+=.032;o.scale=(1.012,1.012,1.)
def storage(s):
    s.bed(0,1640,2060,'sage','mustard',('oat','rose'));lift(s);w=1640
    b=[(bx((-w/2+6,-2130,40),(w/2-6,-140,320),5,3),0)]
    for i in(0,1):b.append((bx((-w/2+14+i*(w/2-10),-2146,60),(-w/2+w/2-8+i*(w/2-10),-2128,312),4),0));b.append((bx((-w/4-70+i*w/2,-2168,190),(-w/4+70+i*w/2,-2156,202),3),1))
    for i,o in((0,360),(1,0)):
        y=-2110+i*990;x=-w/2-10-o
        b.append((bx((x,y,60),(x+20,y+970,312),4),0));b.append((bx((x-32,y+415,190),(x-20,y+555,202),3),1));b+=[(bx((x-26,y+q,191),(x+2,y+q+8,201),1),1) for q in(425,537)]
        if o:b+=[(bx((x+18,y+20,80),(x+o+10,y+34,280),2),2),(bx((x+18,y+936,80),(x+o+10,y+950,280),2),2),(geo.box((x+18,y+30,80),(x+o+10,y+940,92)),2),(bx((x+40,y+60,92),(x+o,y+480,262),40,5),3),(bx((x+40,y+500,92),(x+o,y+910,236),40,5),4)]
    s.ob('STO',b,['walnut_y','brassy','oak','snow','coral'])
def console(s):
    w,d,h=1900.,420.,520.;b=[(bx((-w/2,-d,120),(w/2,0,h),9,3),0)]
    for k in range(4):
        x0=-w/2+16+k*(w-32)/4;b.append((bx((x0+3,-d-16,136),(x0+(w-32)/4-3,-d+4,h-16),5),0));b+=[(bx((x0+20+i*((w-32)/4-44)/13,-d-23,146),(x0+20+i*((w-32)/4-44)/13+17,-d-12,h-26),4,2),0) for i in range(14)]
    s.ob('CN',b,['walnut_z']);s.legs('CNL',[(a*(w/2-90),-d/2+e*(d/2-60)) for a in(-1,1) for e in(-1,1)],0,122,13,18,'brassy')
def table(s):
    w,d,h=1700.,880.,750.;s.ob('TA',[(bx((-w/2,-d,h-36),(w/2,0,h),12,4),0)],['oak'])
    s.legs('TL',[(a*(w/2-110),-d/2+c*(d/2-110)) for a in(-1,1) for c in(-1,1)],0,h-34,22,34,'oak')
def shelfp(s):Teen.shelf(s,0)
def deskp(s):
    w,d,h=1360,620,745
    s.ob('DK',[(bx((-w/2,-d,h-30),(w/2,0,h),5,3),0)]+[(bx((w/2-370,-d+30,h-560+i*176),(w/2-22,-20,h-392+i*176),4),1) for i in range(3)],['oak','snow'])
    s.ob('DKH',[(cyl(w/2-196,-d+18,h-430+i*176,h-420+i*176,34),0) for i in range(3)],['brassy'])
    s.ob('DLG',[(bx((-w/2+30,y,0),(-w/2+62,y+32,h-30),3),0) for y in(-d+30,-62)]+[(bx((w/2-360,-d+40,0),(w/2-32,-30,h-560),3),0)],['black'])
    s.lampset(-w/2+190,-190,h,.8)
def boxes(s):
    for i,(x,y,z,a,b,c,r) in enumerate(((0,-300,0,900,560,420,6),(-60,-300,420,620,430,330,-9),(620,-520,0,420,420,360,18))):
        s.put(f'BX{i}',[(bx((-a/2,-b/2,0),(a/2,b/2,c),5,2),0),(bx((-32,-b/2-1.5,c*.62),(32,b/2+1.5,c+1.5),1,1),1),(bx((a/2-190,-b/2-1.5,40),(a/2-50,-b/2+2,140),1,1),2)],['card','tape','paper'],at(x,y,z)@rotz(r))

def slab(s,w,h,m='sage'):s.ob('WL',[(bx((-w/2,-90,0),(w/2,0,h),10,3),0),(bx((-w/2-1,-106,0),(w/2+1,-88,110),4,2),1)],[m,'snow'])
def tvw(s):
    slab(s,2000,1560);z=880
    s.ob('TV',[(bx((-727,-168,-416),(727,-128,416),7,3),0),(bx((-260,-130,-190),(260,-88,190),6,2),0)],['black'],(0,0,z));s.ob('TVS',[(geo.box((-715,-170,-402),(715,-168.4,402)),0)],['sea'],(0,0,z))
def pics(s):
    slab(s,2000,1560,'oat')
    for n,x,z,w,h,f in(('A1',-520,900,640,860,'walnut_x'),('A2',190,1130,560,420,'black'),('A3',190,650,560,380,'oak')):
        q=24;r=[(bx((-w/2,-30,k),(w/2,0,k+q),2),0) for k in(-h/2,h/2-q)]+[(bx((k,-30,-h/2+q),(k+q,0,h/2-q),2),0) for k in(-w/2,w/2-q)]
        s.put(n,r+[(geo.box((-w/2+q,-18,-h/2+q),(w/2-q,-4,h/2-q)),2),(geo.box((-w/2+w*.14,-19,-h/2+h*.12),(w/2-w*.14,-17,h/2-h*.12)),1)],[f,'art','paper'],at(x,-92,z))
    s.ob('SF',[(bx((520,-330,640),(960,-88,676),5,2),0)],['oak']);s.ob('SP',[(geo.lathe([(0,0),(62,0),(80,120),(74,120),(58,14),(0,14)],40),0)],['clay'],(740,-210,676),50)
    s.ob('SB',[(bx((560+i*34,-300,676),(588+i*34,-140,880-i*18),2,1),i) for i in range(3)],['coral','teal','navy'])
def sofa(s):
    w,d=2150.,900.
    s.ob('SO',[(bx((-w/2,-d,150),(w/2,0,330),45,5),0),(bx((-w/2+40,-270,300),(w/2-40,0,840),90,6),0)]+[(bx((k*(w/2-95)-95,-d+20,220),(k*(w/2-95)+95,-10,620),62,6),0) for k in(-1,1)]+[(bx((x0,-d-10,315),(x0+978,-240,480),60,6),0) for x0 in(-982,4)]+[(bx((x0,-330,455),(x0+970,-170,830),70,6),0) for x0 in(-978,8)],['teal'],smooth=60) if 0 else s.put('SO',[(bx((-w/2,-d,150),(w/2,0,330),45,5),0),(bx((-w/2+40,-270,300),(w/2-40,0,840),90,6),0)]+[(bx((k*(w/2-95)-95,-d+20,220),(k*(w/2-95)+95,-10,620),62,6),0) for k in(-1,1)]+[(bx((x0,-d-10,315),(x0+888,-240,480),60,6),0) for x0 in(-890,2)]+[(bx((x0,-350,455),(x0+880,-190,830),70,6),0) for x0 in(-886,6)],['teal'],Matrix(),60)
    s.put('SOP',[(pillow(460,400,150,4,24),0)],['coral'],at(-610,-430,640)@Euler((math.radians(66),0,math.radians(8))).to_matrix().to_4x4(),80)
    s.legs('SL',[(a*(w/2-140),-d/2+c*(d/2-110)) for a in(-1,1) for c in(-1,1)],0,160,14,20,'walnut_z')
def tools(s):
    # an open tool tote with a drill standing by it
    s.ob('TB',[(bx((-330,-300,0),(330,0,200),16,4),0),(bx((-300,-303,70),(300,-296,120),3,2),1),(bx((-306,-276,196),(306,-24,201.5),2,1),2)],['coral','snow','black'])
    s.ob('TH',[(bx((-330,-168,180),(-296,-132,430),6,2),0),(bx((296,-168,180),(330,-132,430),6,2),0)],['black']);r=geo.cylinder(17,-320,320,24);geo.transform(r,Matrix.Rotation(math.radians(90),4,'Y'));s.ob('TR',[(r,0)],['oak'],(0,-150,415),50)
    # what sticks out: a level, a hammer, screwdrivers
    s.put('LV',[(bx((-26,-14,-120),(26,14,330),5,2),0),(bx((-18,-16,190),(18,16,250),4,2),1)],['mustard','snow'],at(-190,-215,200)@Euler((0,math.radians(-9),0)).to_matrix().to_4x4())
    s.put('HM',[(cyl(0,0,-120,230,15),0),(bx((-85,-24,215),(70,24,268),10,3),1)],['oak','black'],at(20,-235,190)@Euler((0,math.radians(8),0)).to_matrix().to_4x4(),50)
    for i,(x,m) in enumerate(((150,'teal'),(225,'navy'))):s.put(f'SD{i}',[(geo.lathe([(0,0),(24,6),(27,70),(20,120),(26,150),(18,176),(0,178)],24),0)],[m],at(x,-90 if i else -225,235),50)

def rotx(d):return Matrix.Rotation(math.radians(d),4,'X')
def frame_hole(w,h,x0,x1,z0,z1,d=90):
    """a wall slab with an opening"""
    return [(geo.box((-w/2,-d,0),(x0,0,h)),0),(geo.box((x1,-d,0),(w/2,0,h)),0),(geo.box((x0,-d,z1),(x1,0,h)),0)]+([(geo.box((x0,-d,0),(x1,0,z0)),0)] if z0>0 else [])
def mirror(s):
    slab(s,2000,1560,'sage');c=(-120,-92,900);r=430
    s.ob('MF',[(geo.lathe([(r-26,0),(r+10,0),(r+10,44),(r-26,44)],96,True),0)],['brassy'],(0,0,0),50).matrix_world=at(*c)@rotx(90)
    s.ob('MG',[(geo.lathe([(0,0),(r-20,0),(r-20,16),(0,16)],96),0)],['glint'],(0,0,0),50).matrix_world=at(*c)@rotx(90)
    s.ob('HK',[(bx((560,-118,1010),(840,-90,1062),6,3),0)],['walnut_x']);s.ob('HK2',[(cyl(x,-165,1024,1048,13),0) for x in(620,700,780)],['brassy'])
    s.ob('TW',[(bx((642,-190,560),(758,-128,1030),24,5),0),(bx((640,-193,640),(760,-125,672),24,5),1)],['coral','snow'])
def wshelf(s):
    slab(s,2000,1560,'oat')
    for i,(x0,x1,z) in enumerate(((-720,420,1060),(-300,760,560))):s.ob(f'WS{i}',[(bx((x0,-350,z),(x1,-88,z+44),6,3),0)],['walnut_x'])
    s.ob('B1',[(bx((-640+i*44,-300,1104),(-602+i*44,-130,1330-(i*37)%70),3,2),i%4) for i in range(6)],['coral','teal','navy','mustard'])
    s.ob('V1',[(geo.lathe([(0,0),(62,0),(88,60),(92,130),(60,220),(42,262),(48,290),(40,290),(34,262),(0,230)],56),0)],['clay'],(180,-215,1104),50)
    s.ob('V2',[(geo.lathe([(0,0),(76,0),(90,120),(82,120),(68,14),(0,14)],48),0)],['snow'],(-140,-215,604),50)
    for i in range(9):
        a=i*40;s.put(f'LF{i}',[(pillow(70,210,16,i,10),0)],['leafy'],at(-140,-215,720)@rotz(a)@Matrix.Rotation(math.radians(24+(i%3)*14),4,'X')@at(0,0,110)@rotx(90),80)
    s.ob('BX',[(bx((250,-310,604),(620,-130,800),10,3),0),(bx((390,-314,690),(480,-306,716),3,2),1)],['denim','snow'])
def drape(s,m='coral'):
    w,h=2000,1700;x0,x1,z0,z1=-470,470,420,1400
    s.ob('WL',frame_hole(w,h,x0,x1,z0,z1)+[(bx((-w/2-1,-106,0),(w/2+1,-88,110),4,2),1)],['sage','snow'])
    s.ob('SK',[(geo.box((x0,-20,z0),(x1,-12,z1)),0)],['skyish'])
    f=46;s.ob('WF',[(bx(a,b,4,2),0) for a,b in(((x0,-104,z0),(x1,-40,z0+f)),((x0,-104,z1-f),(x1,-40,z1)),((x0,-104,z0),(x0+f,-40,z1)),((x1-f,-104,z0),(x1,-40,z1)),((-f/2,-100,z0),(f/2,-40,z1)))],['snow'])
    rod=geo.cylinder(17,-860,860,24);geo.transform(rod,Matrix.Rotation(math.radians(90),4,'Y'))
    s.ob('RD',[(rod,0)]+[(bx((k*860-24,-24,-24),(k*860+24,24,24),20,4),0) for k in(-1,1)]+[(bx((k*560-9,0,-9),(k*560+9,110,9),2,2),0) for k in(-1,1)],['brassy'],(0,-200,1560),50)
    for i,x in enumerate((-600,600)):
        o=s.put(f'CT{i}',[(curtain(440,1500,6,46),0)],[m],at(x,-200,1548),80);o.modifiers.new('t','SOLIDIFY').thickness=.006
def hole(s):
    import random;rr=random.Random(4);slab(s,2000,1560,'oat')
    N=26;c=(-380,900);pts=[(math.cos(2*math.pi*i/N)*(300+rr.uniform(-46,46)),math.sin(2*math.pi*i/N)*(270+rr.uniform(-42,42))) for i in range(N)]
    def ring(k,y0,y1,m,n):
        b=geo.extrude_z([(x*k,z*k) for x,z in pts],0,y1-y0);o=s.ob(n,[(b,0)],[m]);o.matrix_world=at(c[0],y1,c[1])@rotx(90);return o
    ring(1.17,-99,-90,'snow','HR');ring(.96,-101,-90,'black','HB')
    # the patch and the knife that will close it
    s.ob('PT',[(bx((190,-104,620),(760,-90,1190),4,2),0)],['snow']);s.ob('PT2',[(bx((230,-108,660),(720,-100,1150),3,2),0)],['paper'])
    M=at(520,-150,860)@Matrix.Rotation(math.radians(38),4,'Y')
    s.put('KN',[(bx((-120,-6,-60),(120,0,150),2,2),0),(bx((-34,-24,150),(34,18,420),14,4),1)],['steely','coral'],M)
def door(s):
    w,h=1560,2320;x0,x1,z1=-470,470,2040
    s.ob('WL',frame_hole(w,h,x0,x1,0,z1)+[(bx((-w/2-1,-106,0),(x0-70,-88,110),4,2),1),(bx((x1+70,-106,0),(w/2+1,-88,110),4,2),1)],['sage','snow'])
    s.ob('CS',[(bx((x0-80,-112,0),(x0+4,8,z1-3),5,2),0),(bx((x1-4,-112,0),(x1+80,8,z1-3),5,2),0),(bx((x0-86,-116,z1-2),(x1+86,12,z1+86),5,2),0)],['snow'])
    s.ob('DKB',[(geo.box((x0,-6,0),(x1,4,z1)),0)],['shadey'])
    L=x1-x0-14;b=[(bx((0,-44,8),(L,0,z1-8),4,2),0)]
    for z0_,z1_ in((180,900),(1010,1860)):
        b+=[(bx((120,-52,z0_),(L-120,-40,z0_+26),4,2),0),(bx((120,-52,z1_-26),(L-120,-40,z1_),4,2),0),(bx((120,-52,z0_),(146,-40,z1_),4,2),0),(bx((L-146,-52,z0_),(L-120,-40,z1_),4,2),0)]
    b+=[(bx((L-96,-54,930),(L-44,-42,1090),8,3),1),(bx((L-190,-104,1000),(L-56,-82,1026),8,3),1),(cyl(L-70,-74,1000,1026,12),1),(bx((L-80,-96,1002),(L-60,-46,1024),4,2),1)]
    s.put('DR',b,['coral','brassy'],at(x0+7,-100,0)@rotz(-24))
def cab(s):
    w,d,h=1500,560,860
    s.ob('CB',[(bx((-w/2,-d,90),(w/2,0,h),5,2),0),(geo.box((-w/2+20,-d+60,0),(w/2-20,-10,92)),1),(bx((-w/2-24,-d-34,h),(w/2+24,0,h+46),6,3),2)],['sage','black','stoney'])
    s.ob('CI',[(geo.box((-w/2+30,-d-3,120),(-6,-d+1,h-24)),0)],['shadey']);s.ob('CIS',[(bx((-w/2+34,-d-6,470),(-10,-d+1,492),2,2),0)],['oak'])
    s.ob('PL',[(geo.lathe([(0,0),(70,0),(110,34),(104,38),(66,10),(0,10)],48),0),(T._moved(geo.lathe([(0,0),(70,0),(110,34),(104,38),(66,10),(0,10)],48),(0,0,16)),0)],['snow'],(-420,-d-0,492),50) if 0 else None
    s.ob('D2',[(bx((6,-d-24,112),(w/2-10,-d-2,h-16),5,2),0),(bx((40,-d-60,h-290),(54,-d-46,h-80),4,2),1),(bx((42,-d-50,h-280),(52,-d-20,h-268),2,2),1),(bx((42,-d-50,h-102),(52,-d-20,h-90),2,2),1)],['sage','brassy'])
    L=w/2-18;s.put('D1',[(bx((0,-22,112),(L,0,h-16),5,2),0),(bx((L-56,-58,h-290),(L-42,-44,h-80),4,2),1),(bx((L-54,-50,h-280),(L-44,-18,h-268),2,2),1),(bx((L-54,-50,h-102),(L-44,-18,h-90),2,2),1)],['sage','brassy'],at(-w/2+8,-d-4,0)@rotz(-62)@Matrix.Rotation(math.radians(3.2),4,'Y'))
    s.ob('KT',[(geo.lathe([(0,0),(110,0),(128,40),(112,140),(60,178),(0,184)],56),0),(T._moved(geo.lathe([(0,0),(20,6),(22,24),(0,34)],24),(0,0,184)),1)],['coral','black'],(380,-300,h+46),60)
def paper(s):
    slab(s,2000,1560,'snow');import random;rr=random.Random(2)
    W=1240;s.ob('PP',[(bx((-1000,-97,110),(-1000+W,-90,1560),1,1),0)],['sage2'])
    def leaf(x,z,a,k,m,i):
        n=20;p=[(math.sin(math.pi*t/n)*46*k*(1-.25*t/n),(-120+240*t/n)*k) for t in range(n+1)];p=p+[(-u,v) for u,v in p[::-1][1:-1]]
        o=s.ob(f'L{i}',[(geo.extrude_z(p,0,4),0)],[m]);o.matrix_world=at(x,-97,z)@Matrix.Rotation(math.radians(a),4,'Y')@rotx(90)
    i=0
    for r in range(5):
        for c in range(4):
            x=-1000+165+c*305+(150 if r%2 else 0);z=255+r*290
            if x>-1000+W-120 or z>1450:continue
            for a,m in((38,'snow'),(-38,'leafy')):leaf(x+(48 if a>0 else -48),z,a,.92,m,i);i+=1
    # the roll that still hangs at the edge of the strip
    r=geo.cylinder(78,-300,300,40);geo.transform(r,Matrix.Rotation(math.radians(90),4,'Y'));q=geo.cylinder(40,-303,303,30);geo.transform(q,Matrix.Rotation(math.radians(90),4,'Y'))
    s.ob('RL',[(r,0),(q,1)],['sage2','card'],(600,-330,80),50)
    s.ob('BRS',[(bx((560,-150,760),(860,-98,830),10,3),0),(bx((575,-140,690),(845,-108,765),4,2),1),(bx((670,-170,826),(750,-104,900),18,4),0)],['coral','oat'])
def openc(s):
    w,h=2200,2200;slab(s,w,h,'oat');b=[]
    for x in(-900,-150,480,960):b.append((bx((x-10,-112,240),(x+10,-88,2060),2,2),1))
    for z in(1960,):b.append((bx((-1000,-420,z),(1000,-96,z+26),5,2),0))
    for z in(1560,1200,840):b.append((bx((-150,-420,z),(490,-96,z+26),5,2),0))
    s.ob('CS',b,['walnut_x','snow'])
    for i,(x0,x1,z) in enumerate(((-940,-190,1800),(530,990,1800))):
        rod=geo.cylinder(12,x0,x1,20);geo.transform(rod,Matrix.Rotation(math.radians(90),4,'Y'));s.ob(f'RD{i}',[(rod,0)],['brassy'],(0,-280,z),50)
    ms=['coral','snow','teal','denim','mustard','snow','sage','rose']
    for i in range(7):
        x=-880+i*105;L=(820,980,760,900)[i%4];s.put(f'SH{i}',[(bx((-34,-190,-L),(34,190,-40),26,5),0),(bx((-5,-120,-60),(5,120,10),3,2),1)],[ms[i%8],'brassy'],at(x,-280,1790)@rotz(6-(i*5)%11))
    for i in range(4):
        x=590+i*105;L=(1180,1080,1240,1000)[i];s.put(f'SK{i}',[(bx((-34,-190,-L),(34,190,-40),26,5),0),(bx((-5,-120,-60),(5,120,10),3,2),1)],[ms[(i*3+2)%8],'brassy'],at(x,-280,1790)@rotz(-4+(i*5)%9))
    k=0
    for z in(1586,1226,866):
        for x in(-30,170,370):
            for j in range(2+(k%2)):s.ob(f'FD{k}_{j}',[(bx((x-82,-360,z+j*52),(x+82,-130,z+j*52+48),18,4),0)],[ms[(k+j*3)%8]])
            k+=1
    s.ob('DW',[(bx((-150,-470,240),(490,-96,780),6,3),0)]+[(bx((-140,-486,252+i*176),(480,-468,418+i*176),4,2),0) for i in range(3)]+[(bx((100,-508,340+i*176),(240,-496,350+i*176),3,2),1) for i in range(3)],['walnut_x','brassy'])
def case(s):
    def one(n,x,y,w,h,d,m,a,hd):
        b=[(bx((-w/2,-d/2,60),(w/2,d/2,h),44,6),0)]+[(bx((-w/2+50+i*(w-100)/5,-d/2-7,130),(-w/2+50+i*(w-100)/5+(w-100)/5-26,-d/2+10,h-70),6,3),0) for i in range(5)]
        b+=[(bx((k*(w/2-60)-28,-34,0),(k*(w/2-60)+28,34,66),12,3),1) for k in(-1,1)]+[(bx((k*90-9,-12,h-10),(k*90+9,12,h+hd),4,2),1) for k in(-1,1)]+[(bx((-112,-20,h+hd),(112,20,h+hd+36),12,3),1)]
        s.put(n,b,[m,'black'],at(x,y,0)@rotz(a),50)
    one('S1',-150,0,520,760,300,'teal',8,260);one('S2',380,-190,400,560,240,'coral',-10,60)
    s.put('TG',[(bx((-40,-4,-130),(40,4,0),10,3),0)],['snow'],at(-60,-190,730)@Matrix.Rotation(math.radians(10),4,'Y'))
def leave(s):
    """a tidy sofa under a sheet, the lamp off"""
    w=2000
    s.put('SO',[(bx((-w/2,-900,150),(w/2,0,330),45,5),0)],['teal'],Matrix(),60);s.legs('SL',[(a*(w/2-140),-450+c*340) for a in(-1,1) for c in(-1,1)],0,160,14,20,'walnut_z')
    s.put('SH',[(bx((-w/2-26,-930,215),(w/2+26,16,520),80,7),0),(bx((-w/2-12,-300,300),(w/2+12,8,880),110,7),0)]+[(bx((k*(w/2-90)-110,-922,240),(k*(w/2-90)+110,4,670),86,7),0) for k in(-1,1)],['snow'],Matrix(),80)
    for i in range(15):
        x=-w/2+60+i*(w-120)/14;s.put(f'F{i}',[(bx((-26,-946,200),(26,-900,430),20,4),0)],['snow'],at(x,0,0),80)
def storm(s):
    w,h=2000,1700;x0,x1,z0,z1=-640,640,330,1450
    s.ob('WL',frame_hole(w,h,x0,x1,z0,z1)+[(geo.box((x0,-20,z0),(x1,-10,z1)),1)],['oat','skyish'])
    f=52;s.ob('WF',[(bx(a,b,4,2),0) for a,b in(((x0-f,-112,z0-f),(x1+f,-60,z0)),((x0-f,-112,z1),(x1+f,-60,z1+f)),((x0-f,-112,z0),(x0,-60,z1)),((x1,-112,z0),(x1+f,-60,z1)))],['snow'])
    n=5;pw=(x1-x0+60)/n
    for i in range(n-1):
        X=x0-30+i*pw;b=[]
        for j in range(3):
            a=X+8+j*(pw-16)/3;q=(pw-16)/3;y=-130 if j%2 else -160
            b.append((bx((a,y-10,z0-60),(a+q+2,y,z1+60),2,2),0))
        s.ob(f'PN{i}',b,['steely']);s.ob(f'PB{i}',[(bx((X+pw/2-14,-176,z),(X+pw/2+14,-158,z+28),6,3),0) for z in(z0-44,z1+18)],['coral'])
def rod(x0,x1,r,n=24):
    g=geo.cylinder(r,x0,x1,n);geo.transform(g,Matrix.Rotation(math.radians(90),4,'Y'));return g
def tiles(s,w,h,z0=110,k=250):
    """tile joints on the face of a wall"""
    s.ob('TJ',[(geo.box((-w/2,-92,z),(w/2,-89,z+7)),0) for z in range(z0+k,h,k)]+[(geo.box((x,-92,z0),(x+7,-89,h)),0) for x in range(int(-w/2)+k,int(w/2)-20,k)],['snow'])
def tub(s):
    w=1800;slab(s,2000,1560,'sage');tiles(s,2000,1560)
    x0,x1,y0,y1,h=-w/2,w/2,-860,-100,560;q=80
    s.put('TU',[(bx((x0,y0,0),(x1,y0+q,h),26,5),0),(bx((x0,y1-q,0),(x1,y1,h),26,5),0),(bx((x0+3,y0+30,3),(x0+q,y1-30,h-3),20,5),0),(bx((x1-q,y0+30,3),(x1-3,y1-30,h-3),20,5),0),(geo.box((x0+20,y0+20,60),(x1-20,y1-20,300)),0)],['snow'],Matrix(),50)
    s.ob('BD',[(rod(x0+10,x1-10,17),0)],['coral'],(0,-104,h+4),60)
    s.put('GN',[(rod(-190,190,48,40),0),(rod(190,214,50,40),1),(rod(-214,-190,50,40),1),(rod(-420,-214,9),1),(geo.lathe([(0,0),(30,0),(9,170),(0,170)],24),2),(bx((-300,-14,-190),(-250,14,20),8,3),1),(bx((-214,-10,-150),(-180,10,-30),6,3),1)][:4]+[(bx((-300,-14,-190),(-250,14,20),8,3),1),(bx((-214,-10,-150),(-180,10,-30),6,3),1)],['coral','black','snow'],at(-60,y0-10,h+250)@Matrix.Rotation(math.radians(-14),4,'Y'),50)
    n=geo.lathe([(0,0),(30,0),(8,180),(0,180)],24);geo.transform(n,Matrix.Rotation(math.radians(90),4,'Y'));s.put('NZ',[(n,0)],['snow'],at(-60,y0-10,h+250)@Matrix.Rotation(math.radians(-14),4,'Y')@at(214,0,0),50)
def shade(s):
    w,h=2000,1700;x0,x1,z0,z1=-560,560,420,1400
    s.ob('WL',frame_hole(w,h,x0,x1,z0,z1)+[(bx((-w/2-1,-106,0),(w/2+1,-88,110),4,2),1)],['oat','snow']);s.ob('SK',[(geo.box((x0,-20,z0),(x1,-12,z1)),0)],['skyish'])
    f=46;s.ob('WF',[(bx(a,b,4,2),0) for a,b in(((x0,-104,z0),(x1,-40,z0+f)),((x0,-104,z1-f),(x1,-40,z1)),((x0+1,-103,z0+f-4),(x0+f,-41,z1-f+4)),((x1-f,-103,z0+f-4),(x1-1,-41,z1-f+4)),((-f/2,-100,z0),(f/2,-40,z1)))],['snow'])
    s.ob('HD',[(bx((-620,-190,1440),(620,-90,1520),8,3),0),(bx((-600,-172,600),(600,-112,636),8,3),0)],['walnut_x'])
    s.put('SL',[(bx((-596,-168,664+i*56),(596,-118,672+i*56),2,2),0) for i in range(14)],['coral'],Matrix(),50).rotation_euler=(0,0,0)
    s.ob('CO',[(cyl(x,-143,630,1445,5),0) for x in(-400,0,400)]+[(cyl(570,-196,820,1450,5),0),(cyl(570,-196,770,824,16),0)],['snow'],(0,0,0),50)
def strap(s,x,h):
    s.ob(f'AB{x}',[(bx((x-62,-112,h+250),(x+62,-88,h+350),8,3),0)],['black']);a=Vector((x,-114,h+290));b=Vector((x,-330,h+10));L=(b-a).length
    s.put(f'AS{x}',[(bx((-30,-5,0),(30,5,L),2,2),0)],['coral'],at(*a)@Matrix.Rotation(math.pi-math.atan2(216,280),4,'X'))
    s.ob(f'AC{x}',[(bx((x-56,-380,h),(x+56,-300,h+24),6,3),0)],['black'])
def anchor(s):
    slab(s,2000,1560,'sage');s.chest(2,3,1360,820);s.items['it']
    for o in list(s.items['it']):
        if o.name.startswith(('CH','CL')):o.location.y-=.1
    for x in(-420,420):strap(s,x,820)
def gate(s):
    w,h=1700,1560;x0,x1=-520,520
    s.ob('WL',[(bx((-w/2,-90,0),(x0,0,h),6,3),0),(bx((x1,-90,0),(w/2,0,h),6,3),0),(bx((-w/2-1,-106,0),(x0+1,16,110),4,2),1),(bx((x1-1,-106,0),(w/2+1,16,110),4,2),1)],['sage','snow'])
    b=[(bx((x0+14,-70,z),(x1-14,-36,z+44),8,3),0) for z in(90,800)]+[(cyl(x0+60+i*(x1-x0-120)/11,-53,100,810,13),0) for i in range(12)]
    s.ob('GT',b+[(bx((x0,-84,z),(x0+26,-22,z+90),5,3),1) for z in(100,770)]+[(bx((x1-26,-84,z),(x1,-22,z+90),5,3),1) for z in(100,770)]+[(bx((x1-190,-86,836),(x1-60,-22,890),12,3),2)],['oak','black','coral'],(0,0,0),50)
    s.put('BL',[(bx((-75,-75,0),(75,75,150),10,3),0)],['coral'],at(-300,-420,0)@rotz(20));s.put('BM',[(bx((-75,-75,0),(75,75,150),10,3),0)],['mustard'],at(-110,-400,0)@rotz(-12));s.put('BN',[(bx((-75,-75,0),(75,75,150),10,3),0)],['teal'],at(-205,-410,150)@rotz(6))
def childlock(s):
    w,d,h=1500,560,860
    s.ob('CB',[(bx((-w/2,-d,90),(w/2,0,h),5,2),0),(geo.box((-w/2+20,-d+60,0),(w/2-20,-10,92)),1),(bx((-w/2-24,-d-34,h),(w/2+24,0,h+46),6,3),2)],['sage','black','stoney'])
    for k in(-1,1):
        a,b=(-w/2+10,-6) if k<0 else (6,w/2-10);x=k*120
        s.ob(f'D{k}',[(bx((a,-d-24,112),(b,-d-2,h-16),5,2),0),(bx((x-9,-d-74,360),(x+9,-d-56,h-120),5,3),1)]+[(bx((x-7,-d-64,z),(x+7,-d-20,z+14),2,2),1) for z in(380,h-154)],['sage','brassy'])
    y=-d-65
    s.ob('LK',[(bx((-165,y-44,540),(165,y-14,600),12,4),0),(bx((-165,y+14,540),(165,y+40,600),10,4),0),(bx((-190,y-44,540),(-146,y+40,600),12,4),0),(bx((146,y-44,540),(190,y+40,600),12,4),0),(bx((-60,y-62,520),(60,y-36,620),14,4),1)],['coral','snow'])
def bath(s):
    slab(s,2000,1560,'sage');tiles(s,2000,1560)
    s.ob('BR',[(rod(-760,240,17),0)]+[(bx((x-34,-6,-34),(x+34,130,34),8,3),0) for x in(-760,240)],['brassy'],(0,-222,1120),50)
    s.put('TW',[(bx((-620,-262,560),(-60,-236,1148),12,4),0),(bx((-620,-208,700),(-60,-182,1148),12,4),0),(bx((-620,-262,1126),(-60,-182,1152),12,4),0),(bx((-622,-266,640),(-58,-234,690),6,3),1)],['coral','snow'],Matrix(),50)
    s.ob('HK',[(bx((480,-112,1090),(860,-90,1150),6,3),0)]+[(rodz,0) for rodz in[cyl(x,-170,1096,1124,14) for x in(550,670,790)]]+[(bx((x-9,-170,1100),(x+9,-100,1118),3,2),0) for x in(550,670,790)],['brassy'],(0,0,0),50)
    s.put('RB',[(bx((590,-250,480),(750,-120,1100),44,6),0)],['snow'],Matrix(),50)
    r=geo.cylinder(74,-70,70,40);geo.transform(r,Matrix.Rotation(math.radians(90),4,'Y'));s.ob('PR',[(r,0)],['snow'],(-560,-190,380),50);s.ob('PH',[(rod(-660,-460,13),0),(bx((-672,-12,-24),(-640,104,24),5,3),0)],['brassy'],(0,-190,380),50)
def lock(s):
    # a piece of a door, close
    w,h=760,900;s.ob('DR',[(bx((-w/2,-90,0),(w/2,0,h),8,3),0),(bx((-w/2+60,-98,60),(w/2-250,-88,h-60),5,3),0)],['coral'])
    x=250;s.ob('KP',[(bx((x-62,-140,500),(x+62,-88,790),26,6),0)],['black'],(0,0,0),50);s.ob('KB',[(cyl(0,0,0,7,15),0)]and[(bx((x-40+i*32,-146,560+j*48),(x-24+i*32,-138,576+j*48),6,3),0) for i in range(3) for j in range(4)],['snow'],(0,0,0),50)
    ros=geo.cylinder(56,0,30,48);geo.transform(ros,rotx(90));s.ob('RS',[(ros,0)],['brassy'],(x,-88,300),50);s.ob('LV',[(bx((x-230,-172,280),(x+24,-140,318),14,5),0),(bx((x-18,-160,282),(x+18,-100,318),10,4),0)],['brassy'],(0,0,0),50)
def slider(s):
    w,h=2300,1900;x0,x1,z1=-960,960,1700
    s.ob('WL',frame_hole(w,h,x0,x1,0,z1)+[(geo.box((x0,-90,-2),(x1,0,18)),1)],['sage','stoney'])
    f=60;s.ob('SK',[(geo.box((x0,-12,18),(x1,-6,z1)),0)],['skyish']);s.ob('OF',[(bx(a,b,4,2),0) for a,b in(((x0,-108,z1-f),(x1,6,z1)),((x0+1,-107,30),(x0+f,5,z1-f+4)),((x1-f,-107,30),(x1-1,5,z1-f+4)),((x0,-130,0),(x1,6,34)))],['snow'])
    def leaf(n,a,b,y,m):
        q=74;s.ob(n,[(bx((a,y-34,36),(b,y,36+q),4,2),0),(bx((a,y-34,z1-f-q),(b,y,z1-f),4,2),0),(bx((a+1,y-33,36+q-4),(a+q,y-1,z1-f-q+4),4,2),0),(bx((b-q,y-33,36+q-4),(b-1,y-1,z1-f-q+4),4,2),0)],[m]);s.ob(n+'G',[(geo.box((a+q-4,y-20,36+q-4),(b-q+4,y-14,z1-f-q+4)),0)],['glint'])
    leaf('L1',-30,x1-f,-20,'snow');leaf('L2',-640,340,-70,'coral');s.ob('HN',[(bx((-616,-140,800),(-590,-100,1100),8,3),0)],['black'])
def grill(s):
    w,d=900,560
    s.ob('GB',[(bx((-w/2,-d,560),(w/2,0,800),14,4),0),(bx((-w/2+20,-d+20,120),(w/2-20,-20,560),6,3),1)],['black','steely'])
    L=geo.cylinder(d/2-12,-w/2+8,w/2-8,64);geo.transform(L,Matrix.Rotation(math.radians(90),4,'Y'));s.ob('LD',[(L,0)],['coral'],(0,-d/2,836),50)
    s.ob('LH',[(rod(-300,300,16),0)]+[(bx((x-12,-4,-14),(x+12,60,14),4,3),0) for x in(-260,260)],['steely'],(0,-d/2-296,930),50)
    s.ob('SH',[(bx((k*(w/2+190)-190,-d+30,770),(k*(w/2+190)+190,-30,806),10,4),0) for k in(-1,1)],['oak']);s.ob('DS',[(bx((x0,-d+4,150),(x0+405,-d+24,540),5,3),0) for x0 in(-412,7)]+[(bx((k*40-8,-d-30,260),(k*40+8,-d-14,440),4,3),1) for k in(-1,1)],['snow','black'])
    for i in range(4):
        k=geo.lathe([(0,0),(36,0),(32,34),(0,34)],32);geo.transform(k,rotx(90));s.ob(f'KN{i}',[(k,0)],['steely'],(-300+i*200,-d,680),50)
    for k in(-1,1):
        c=geo.cylinder(66,-22,22,40);geo.transform(c,Matrix.Rotation(math.radians(90),4,'Y'));s.ob(f'WH{k}',[(c,0)],['black'],(k*(w/2-60),-d+70,66),50);c=geo.cylinder(66,-22,22,40);geo.transform(c,Matrix.Rotation(math.radians(90),4,'Y'));s.ob(f'WI{k}',[(c,0)],['black'],(k*(w/2-60),-70,66),50)
def treadmill(s):
    # it runs along x, the screen at the right end
    L,d=1750,800
    s.ob('DK',[(bx((-L/2,-d,60),(L/2,0,190),22,5),0),(bx((-L/2+30,-d+120,186),(L/2-260,-120,200),4,2),1),(bx((L/2-330,-d+20,150),(L/2,-20,310),40,6),2)]+[(bx((-L/2+30,y,188),(L/2-330,y+70,204),6,3),3) for y in(-d+34,-104)],['black','shadey','coral','snow'],(0,0,0),50)
    M=Matrix.Rotation(math.radians(-9),4,'Y')
    for y in(-d+20,-80):s.put(f'UP{y}',[(bx((-38,0,0),(38,60,1130),14,4),0)],['black'],at(L/2-240,y,220)@Matrix.Rotation(math.radians(-8),4,'Y'),50)
    s.put('HB',[(bx((-420,y,0),(20,y+50,46),16,4),0) for y in(-d+24,-74)],['snow'],at(L/2-380,0,1090),50)
    s.put('CN',[(bx((-30,-d-10,0),(30,10,420),22,5),0),(geo.box((-33,-d+110,90),(-30,-110,350)),1)],['black','sea'],at(L/2-390,0,1240)@Matrix.Rotation(math.radians(16),4,'Y'),50)
    s.ob('FT',[(bx((x,y,0),(x+90,y+60,64),8,3),0) for x in(-L/2+60,L/2-160) for y in(-d+20,-80)],['black'])
def patio(s):
    s.ob('TT',[(cyl(0,-900,700,738,520),0)],['oak'],(0,0,0),50);s.ob('TS',[(cyl(0,-900,30,700,32),0),(cyl(0,-900,0,34,260),0)],['black'],(0,0,0),50)
    s.ob('UP',[(cyl(0,-900,738,2230,22),0)],['oak'],(0,0,0),50)
    u=geo.lathe([(0,430),(60,425),(1150,0),(1150,-90),(1138,-90),(1130,-10),(60,400),(0,405)],8,True) if 0 else geo.lathe([(0,430),(60,425),(1150,0),(1150,-90),(1135,-90),(1130,-12),(0,405)],8);s.ob('UM',[(u,0)],['coral'],(0,-900,1850),20)
    for i,a in enumerate((20,110,200,290)):
        M=at(0,-900,0)@rotz(a)@at(0,-760,0);b=[(bx((-230,-230,420),(230,230,462),14,4),0),(bx((-230,-250,470),(230,-214,860),14,4),0)]+[(bx((x-17,y-17,0),(x+17,y+17,424),4,3),1) for x in(-205,205) for y in(-205,205)]
        s.put(f'CH{i}',b,['teal','black'],M,50)
def screen(s):
    slab(s,2400,1700,'sage')
    s.ob('HS',[(bx((-960,-210,1440),(960,-90,1540),16,4),0),(bx((-900,-168,360),(900,-140,396),8,3),0)],['snow'],(0,0,0),50)
    s.ob('SC',[(geo.box((-890,-158,390),(890,-152,1450)),0)],['black']);s.ob('SG',[(geo.box((-830,-160,460),(830,-157.5,1390)),0)],['sea'] if 0 else ['paper'])
    s.ob('PJ',[(bx((-170,-1010,300),(170,-760,430),26,5),0)],['coral'],(0,0,0),50)
    l=geo.cylinder(46,0,16,40);geo.transform(l,rotx(-90));s.ob('PJL',[(l,0)],['black'],(80,-764,365),50)
    s.ob('ST',[(cyl(0,-885,262,300,300),0),(cyl(0,-885,0,264,26),0),(cyl(0,-885,0,24,200),0)],['oak'],(0,0,0),50)
PIECES=dict(tub=(tub,0),shade=(shade,0),anchor=(anchor,0),gate=(gate,0),childlock=(childlock,0),bath=(bath,0),lock=(lock,0),slider=(slider,0),grill=(grill,0),treadmill=(treadmill,0),patio=(patio,0),screen=(screen,0),
 mirror=(mirror,0),wshelf=(wshelf,0),drape=(drape,0),hole=(hole,0),door=(door,0),cab=(cab,0),paper=(paper,0),openc=(openc,0),case=(case,0),leave=(leave,0),storm=(storm,0),
 tvw=(tvw,2300),pics=(pics,2300),sofa=(sofa,2400),tools=(tools,900),
 bed=(bed(1560,0),3000),bedk=(bed(1980,0),3300),beds=(storage,3000),bunk=(lambda s:s.bunk(),2700),
 dr4=(lambda s:s.chest(1,4,820,1060),1500),dr6=(lambda s:s.chest(2,3,1360,820),1900),dr8=(lambda s:s.chest(2,4,1560,1060),2150),
 wa1=(lambda s:s.wardrobe(1),2500),wa2=(lambda s:s.wardrobe(2),2800),wa3=(lambda s:s.wardrobe(3),3500),
 desk=(deskp,1900),shelf=(shelfp,2150),night=(lambda s:s.nightstand(0,0),1050),crib=(lambda s:Nursery.crib(s,0),1950),
 chair=(lambda s:s.armchair(at(0,-400,0),'sage'),1300),console=(console,2300),table=(table,2200),boxes=(boxes,1800))
def go(out,spp,names):
    for n in names:
        bpy.ops.wm.read_factory_settings(use_empty=True);materials._made.clear();sc=bpy.context.scene;sc['mood']='stage';daysky();bulb();backs();game()
        S('glassy',(.55,.42,.32),.12);S('leafy',(.055,.20,.13),.8);S('skyish',(.42,.66,.80),.6);S('steely',(.55,.58,.60),.4,.35);S('stoney',(.72,.69,.64),.3);S('shadey',(.05,.055,.055),.95);S('sage2',(.33,.45,.38),.9);S('glint',(.62,.72,.74),.12,.55);R=Piece(sc,n);W=PIECES[n][1]
        pts=[o.matrix_world@Vector(c) for o in R.col.all_objects if o.type=='MESH' for c in o.bound_box]
        fl=bpy.data.meshes.new('F');fl.from_pydata([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[],[(0,1,2,3)]);fo=bpy.data.objects.new('F',fl);R.col.objects.link(fo);fo.is_shadow_catcher=True
        yaw,pit=math.radians(-28),math.radians(13)
        d=Vector((math.sin(yaw)*math.cos(pit),-math.cos(yaw)*math.cos(pit),math.sin(pit)));q=(-d).to_track_quat('-Z','Y');inv=q.inverted()
        l=[inv@p for p in pts];x0,x1=min(p.x for p in l),max(p.x for p in l);y0,y1=min(p.y for p in l),max(p.y for p in l)
        W=max(x1-x0,y1-y0)*1.13;c=q@Vector(((x0+x1)/2,(y0+y1)/2,0))
        cd=bpy.data.cameras.new('C');o=bpy.data.objects.new('C',cd);R.col.objects.link(o);sc.camera=o;cd.type='ORTHO';cd.ortho_scale=W;o.location=c+d*12;o.rotation_euler=q.to_euler();cd.clip_end=60
        ctr=sum(pts,Vector())/len(pts)
        for nm,p,sz,pw,cl in(('K',(-3.4,-3.6,4.2),2.6,330,(1,.95,.87)),('Fi',(4.2,-3.4,2.2),3.,120,(.92,.96,1)),('T',(0,-.4,5.2),3.4,150,(1,.98,.95))):
            a=studio.area(nm,p,(ctr.x,ctr.y,ctr.z),sz,pw,cl,collection=R.col);a.visible_camera=False
        w=bpy.data.worlds.new('W');w.use_nodes=True;sc.world=w;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.96,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
        studio.render_setup(sc,res=(PX,PX),samples=spp,gpu=False,transparent=True);sc.cycles.use_denoising=True;sc.cycles.adaptive_threshold=.03
        sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';os.makedirs(out,exist_ok=True);sc.render.filepath=f'{out}/{n}.png'
        bpy.ops.render.render(write_still=True);print('MM',n,round(W*1000/720,3),round((x1-x0)*1000),round((y1-y0)*1000),flush=True)
PX=int(os.environ.get("PX","720"))
go(ARGS[0],int(ARGS[1]),ARGS[2:] or list(PIECES))
