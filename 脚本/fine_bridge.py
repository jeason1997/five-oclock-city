"""医院南门到戏院，连续缓坡桥的分块预制、铸铁栏杆与街巷电网。"""
from finekit import *
from math import pi,tau,sin,cos,ceil,hypot
from mathutils import Vector
import random
cement='#BEB9AF+s'; edge='#DED7C9+s'; dust='#989183+s'; oxide='#974A41+s'
metal='#467774+m'; green='#346562+s'; iron='#554E47+m'; lead='#272731';brass='#937557+m'
def tubez(x,y,z,l,r,c,n=16):
    beam((x,y,z),(x,y,z+l),r,c,n)
def pier(x,y,z):
    tubez(x,y,-.22,z-.88,.525,cement,40)
    for t,r,k,mat in [(-.32,.75,.52,dust),(.2,.655,.126,cement),(.326,.592,.077,dust),(z-1.42,.553,.092,dust),(z-1.33,.665,.48,cement),(z-.85,.74,.16,edge)]:
        tubez(x,y,t,k,r,mat,36)
    for i in range(1,int(z/1.4)):
        tubez(x,y,i*1.34,.018,.529,dust,36)
    box((x,y,z-.615),(2.04,2.8,.27),cement,.058)
    for dx in (-.57,.57):
        for dy in (-1.08,1.08):
            box((x+dx,y+dy,z-.48),(.38,.4,.08),iron)
def light(p):
    x,y,z=p
    for a,b,r,c in [(0,.16,.12,iron),(.14,.24,.091,metal),(.25,1.31,.061,green),(1.29,1.34,.093,brass),(1.34,1.47,.114,iron),(1.46,1.49,.16,brass)]:
        tubez(x,y,z+a,b-a,r,c,20)
    lamp_fitting(x,y,z)
    ball((x,y,z+1.735),.312,'#FFD795*2.12',32,20)
def railing(a,b,n=None,lamps=(),rise=0,end=True):
    a,b=Vector(a),Vector(b)
    n=n or max(1,round((a-b).length/1.38))
    for h,r,k in [(.28,.027,metal),(.644,.033,metal),(1.064,.051,green)]:
        off=Vector((0,0,h+rise))
        beam(a+off,b+off,r,k,24)
    for i in range(n+int(end)):
        p=a.lerp(b,i/n)
        if i in lamps:
            light(p);continue
        x,y,z=p
        tubez(x,y,z,1.076+rise,.049,green,20)
        for h,r,d,c in [(0,.087,.076,iron),(.076,.063,.046,metal),(.598+rise,.057,.09,metal),(1.006+rise,.063,.116,metal)]:
            tubez(x,y,z+h,d,r,c)
        ball((x,y,z+1.115+rise),(.064,.064,.022),brass,12,6)
        # 法兰座的四枚地脚螺栓、压紧垫片和侧面的紧定螺钉
        tubez(x,y,z-.006,.032,.103,iron,36)
        for j in range(4):
            ang=(2*j+1)*pi/4
            X=x+cos(ang)*.074;Y=y+sin(ang)*.074
            tubez(X,Y,z+.075,.003,.014,metal,16)
            tubez(X,Y,z+.078,.013,.011,brass,6)
            tubez(X,Y,z+.091,.004,.006,iron,12)
        for h in (.097,1.047+rise):
            beam((x,y-.056,z+h),(x,y-.072,z+h),.014,iron,16)
            beam((x,y-.071,z+h),(x,y-.079,z+h),.01,brass,6)
def run(path,name,red=True,lamps=(),step=False):
    group('03A · 佛前桥',name)
    w=1.60
    rnd=random.Random(128)
    tiles=['#C1BFB7+s','#B5B2AA+s','#B9B8B0+s','#AFAEA4+s','#C7C4BB+s']
    for i,(a,b) in enumerate(zip(path,path[1:])):
        x,y,z=a; dx,dy,dz=Vector(b)-Vector(a)
        le=hypot(dx,dy)
        nx=-dy/le;ny=dx/le
        # 弧桥横向切缝平行，边梁与栏杆可在同一断面收头。
        if len(path)>4 and dx>0:nx=0;ny=1
        def at(t,s,v=0):return (x+dx*t+nx*s,y+dy*t+ny*s,z+dz*t+v)
        def plate(u,v,l,h,top,d,c):
            extrude([at(t,s,top) for t,s in ((u,l),(v,l),(v,h),(u,h))],(0,0,-d),c)
        plate(0,1,-w,w,-.039,.393,cement)
        plate(0,1,-.83,.83,-.425,.118,dust)
        for s in (-1,1):
            k=s*1.13
            plate(0,1,k-.104,k+.104,-.421,.208,cement)
            k=s*1.51
            plate(0,1,k-.103,k+.103,.065,.536,oxide if red and (i//2)%2 else edge)
            plate(0,1,k-.11,k+.11,.078,.041,cement)
            beam(at(0,s*1.382,-.556),at(1,s*1.382,-.556),.043,iron,10)
            for j in range(ceil(le/2)):
                t=(j+.5)/ceil(le/2)
                bar(at(t,s*1.45,-.43),at(t,s*1.45,-.626),.07,.042,iron)
                bar(at(t,s*1.45,-.61),at(t,s*1.31,-.61),.065,.039,iron)
            if not step:
                p=at(0,s*1.501,.079);q=at(1,s*1.501,.079)
                railing(p,q,1 if le<1.9 else None,[0] if i in lamps and s==-1 else [],end=i==len(path)-2)
        if step:
            n=ceil(abs(dz)/.172)
            for j in range(n):
                t=max(j/n,(j+1)/n) if dz>0 else j/n
                pts=[(*at(m,k)[:2],z+dz*t) for m,k in [(j/n,-1.4),((j+1)/n,-1.4),((j+1)/n,1.4),(j/n,1.4)]]
                extrude(pts,(0,0,-.23),rnd.choice(tiles))
                for v in (.085,.146):
                    u=(j+(v if dz>0 else 1-v))/n
                    bar((*at(u,-1.36)[:2],z+dz*t),(*at(u,1.36)[:2],z+dz*t),.015,.009,iron)
            for s in (-1,1):railing(at(0,1.5*s,.08),at(1,1.5*s,.08),rise=.095)
        else:
            m=round(le/.675)
            for j in range(m):
                for k in range(4):
                    plate(j/m+.003/le,(j+1)/m-.003/le,-1.40+k*.7+.003,-.7+k*.7-.003,0,.041,rnd.choice(tiles))
    # 桥面两侧热胀缝盖板。
    for a,b in zip(path[::6],path[1::6]):
        if step:continue
        x,y,z=a
        n=(0,1) if abs(a[0]-b[0])>0 else (1,0)
        for v in (-.024,.024):
            bar((x-n[0]*1.405+v*n[1],y-n[1]*1.405+v*n[0],z+.003),(x+n[0]*1.405+v*n[1],y+n[1]*1.405+v*n[0],z+.003),.025,.009,iron)
def pad(x,y,z):
    box((x,y,z-.273),(3.2,3.2,.465),cement,.024)
    for u in range(5):
        for v in range(5):
            box((x+(u-2)*.64,y+(v-2)*.64,z-.02),(.635,.635,.042),'#B5B1A8+s',.004)
    pier(x,y,z)
from fine_poles import poles
def build():
    group('03A · 佛前桥','引桥及柱帽')
    path=[(12.6+32.8*i/24,-23.5-1.51*sin(pi*i/24)**2,7.2+1.8*i/24) for i in range(25)]
    for i in (6,12,18):pier(*path[i])
    for p in [(11,-23.5,7.2),(47,-23.5,9),(47,-60.6,9)]:pad(*p)
    for y in (-27,-53.9):pier(47,y,9)
    railing((9.4,-25.02,7.2),(12.6,-25.02,7.2),2,[1])
    railing((48.52,-25.1,9),(48.52,-21.9,9))
    railing((45.5,-62.2,9),(45.5,-59,9))
    railing((45.5,-62.12,9),(48.6,-62.12,9))
    bridge_notes(path)
    run(path,'南華戲院至门诊坡桥',True,[2,6,10,14,18,22])
    run([(47,-21.9,9),(47,-13.5,9)],'门诊平廊',False)
    run([(47,-25.1-i*3.39,9) for i in range(11)],'通往百货的桁架桥',False,range(0,11,2))
    for x in (45.69,48.31):
        for i in range(9):
            y=-26.75-i*3
            for s in (-1,1):bar((x,y,7.9+s*.595),(x,y-3,7.9-s*.595),.105,.12,iron)
            bar((x,y,8.5),(x,y,7.28),.138,.126,iron)
        bar((x,-26.75,7.3),(x,-53.75,7.3),.19,.22,oxide)
    run([(-3,-23.5,.12),(9.4,-23.5,7.2)],'戏院西梯',False,step=True)
    run([(48.6,-60.6,9),(64,-60.6,.1)],'南梯',False,step=True)
    group('03B · 瓷瓶与电缆','急诊配电')
    poles((41.25,-21.46,0),(52.9,-22.96,0),13.61,14.173,1.1)
    group('06B · 瓷瓶与电缆','三角地高线')
    poles((-16.975,-15.33,19.845),(6.91,-12.34,0),25.381,25.94,1.566)
    poles((-14.96,-16.83,0),(6.905,-16.88,0),16.74,16.91,1.32)
    # 街角电视天线
    for x,y,z in [(-18.2,-14.3,22.70),(10.5,-13,31.39),(50.7,-9.7,23.17)]:
        tubez(x,y,z,4.362,.029,iron)
        for h in (2.85,4.2):
            beam((x-.75,y-.42,z+h),(x+.75,y+.42,z+h),.021,iron)
            for j in range(-3,4):
                p=x+j*.22;q=y+j*.123;w=.36+j*.052
                beam((p+w*.56,q-w,z+h),(p-w*.56,q+w,z+h),.013,iron)

def lamp_fitting(x,y,z):
    # 铸铁阶座、莲瓣托、压圈和圆玻璃接缝。
    prof=[(.127,0),(.137,.024),(.132,.047),(.114,.068),(.11,.186),(.092,.223),(.084,.267),(.069,.291),(.065,.349),(.066,.425)]
    prof+=[(.065,1.202),(.082,1.226),(.077,1.268),(.084,1.298),(.127,1.351),(.128,1.383),(.155,1.438),(.201,1.468),(.208,1.487),(.19,1.507)]
    vs=[];fs=[];n=48
    for i,(r,h) in enumerate(prof):
        for j in range(n):
            a=tau*j/n
            d=r*(1+(.035 if h in (1.351,1.383,1.438) else 0)*sin(12*a))
            vs.append((x+d*cos(a),y+d*sin(a),z+h))
            if i:fs.append(((i-1)*n+j,(i-1)*n+(j+1)%n,i*n+(j+1)%n,i*n+j))
    mesh(vs,fs,green,True)
    for h,r,t in ((1.291,.087,.008),(1.375,.127,.013),(1.451,.175,.007),(1.504,.192,.012),(.063,.119,.011),(.228,.095,.009),(.311,.07,.006)):
        tube([(x+r*cos(tau*i/32),y+r*sin(tau*i/32),z+h) for i in range(33)],t,brass,7)
    for j in range(8):
        a=tau*j/8
        beam((x+.114*cos(a),y+.114*sin(a),z+1.389),(x+.16*cos(a),y+.16*sin(a),z+1.445),.012,brass,8)
        ball((x+.189*cos(a),y+.189*sin(a),z+1.489),(.016,.016,.01),iron,8,5)
    box((x,y,z+.019),(.263,.263,.038),iron,.01)
    for u in (-.097,.097):
        for v in (-.097,.097):tubez(x+u,y+v,z+.034,.029,.021,brass,6)
def bridge_notes(path):
    group('03A · 佛前桥','侧模拼缝 · 嵌件、排水和旧漆')
    rnd=random.Random(12577)
    for i,(a,b) in enumerate(zip(path,path[1:])):
        x,y,z=a;dx,dy,dz=Vector(b)-Vector(a)
        def p(t,o,h):return (x+t*dx,y+t*dy+o,z+t*dz+h)
        for s in (-1,1):
            # 两道栏杆的拼管与上下半抱箍。
            for h,r in ((.359,.033),(.723,.039),(1.143,.057)):
                for t in (.047,.951):
                    beam(p(t-.012,s*1.501,h),p(t+.012,s*1.501,h),r,metal,16)
            for t in (.127,.859):
                beam(p(t,1.609*s,-.069),p(t,1.617*s,-.069),.024,dust,12)
                beam(p(t,1.617*s,-.069),p(t,1.622*s,-.069),.013,iron,6)
            bar(p(.001,s*1.614,-.462),p(.001,s*1.614,.059),.012,.013,dust)
            bar(p(.118,s*1.614,-.403),p(.899,s*1.614,-.403),.011,.009,dust)
            if s==1:continue
            for j in range(28):
                t=rnd.uniform(.036,.95);h=rnd.choice([-.432,-.089,.016,-.313])+rnd.uniform(-.032,.031)
                w=rnd.uniform(.002,.023)
                vs=[p(t+w*mathx,-1.615,h+w*mz) for mathx,mz in ((-1,.1),(-.76,.65),(-.29,.33),(.01,.86),(.8,.23),(1,-.08),(.165,-.34),(-.21,-.81),(-.41,-.41))]
                mesh(vs,[tuple(range(9))],rnd.choice([dust,'#CEC6B3','#8D795D','#B3A99B']))
            if i%3==1:
                # 落水斗、检修栅及墙面窄流痕
                for j in range(2):
                    u=.27+j*.015
                    vs=[p(u,-1.616,.021),p(u+.011,-1.616,.02),p(u+.012,-1.616,-.201),p(u+.004,-1.616,-.278)]
                    mesh(vs,[(0,1,2,3)],'#948777+s')
                box(p(.259,-1.271,.006),(.395,.224,.018),iron,.004)
                for j in range(14):box(p(.135+j*.0193,-1.271,.017),(.011,.218,.014),dust)
                tube([p(.266,w,h) for w,h in ((-1.272,-.34),(-1.272,-.577),(-1.299,-.64),(-1.354,-.676),(-1.502,-.704),(-1.544,-.739),(-1.549,-.888))],.054,metal,12)
        if i not in (2,6,10,14,18,22):
            x1,y1,z1=p(0,-1.501,.079)
            box((x1,y1,z1+.013),(.143,.136,.035),metal,.007)
            for u in (-1,1):
                tubez(x1+.052*u,y1+.047,z1+.031,.022,.012,brass,6)
                tubez(x1+.052*u,y1-.047,z1+.031,.022,.012,brass,6)
        for j in range(6):
            t=rnd.uniform(.04,.948)
            h=rnd.choice((.359,.723,1.143))
            r={.359:.027,.723:.033,1.143:.051}[h]
            aa=rnd.uniform(0,pi)
            vs=[p(t+k*.006,-1.501-(r+.001)*cos(aa+u),h+(r+.001)*sin(aa+u)) for k,u in ((-3,0),(-.5,.23),(1,.24),(3,.18),(4,0),(2,-.23),(.2,-.17))]
            mesh(vs,[tuple(range(7))],rnd.choice([iron,brass,'#837359']))
    group('03A · 佛前桥','支座 · 垫片、橡胶支承及梁端抱箍')
    for x,y,z in (path[6],path[12],path[18],(11,-23.5,7.2),(47,-23.5,9)):
        for s in (-1,1):
            box((x+s*.989,y,z-.764),(.104,2.523,.082),dust,.022)
            bar((x,y+s*.562,z-1.417),(x,y+s*1.364,z-.707),.443,.122,cement)
            for dx in (-.667,.667):
                box((x+dx,y+s*1.332,z-.641),(.42,.16,.256),metal,.012)
                for u in (-.122,.122):
                    for h in (-.585,-.706):
                        beam((x+dx+u,y+s*1.391,z+h),(x+dx+u,y+s*1.431,z+h),.027,iron,6)
        for j in range(8):
            a=j*tau/8
            beam((x+.527*cos(a),y+.527*sin(a),z-1.796),(x+.527*cos(a),y+.527*sin(a),z-1.505),.014,dust)
    # 下街公共照明及顺梁电气管
    for i in (3,9,15,21):
        x,y,z=path[i]
        box((x,y,z-.624),(1.53,.312,.138),iron,.028)
        for s in (-1,1):beam((x-.709,y+s*.074,z-.714),(x+.709,y+s*.074,z-.714),.027,'#FFDFA3*2.9',12)
