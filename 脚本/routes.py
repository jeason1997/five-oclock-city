"""沿节点缝合桥面。标高均为成品地面，路径只在接建筑的位置收口。"""
from math import hypot,cos,sin,pi,ceil
stone='#C5BAA1';iron='#524F48';green='#387571';rust='#975746';dark='#303B40';light='#F5D390*1.4'
def rail(g,a,b,h=1.08,col=green):
    n=max(1,ceil(hypot(b[0]-a[0],b[1]-a[1])/2.1))
    def pt(u,z):return tuple(x+(y-x)*u+v for x,y,v in zip(a,b,(0,0,z)))
    for i in range(n+1):g.beam(pt(i/n,0),pt(i/n,h),.057,iron,5)
    for z in (h*.43,h):g.beam(pt(0,z),pt(1,z),.067,col,6)

def walk(g,name,path,width=3,kind='open',lamps=0):
    g.group('10 连廊与管线',name)
    # 共用每个转折处横断面，保证内外侧不断开。
    normals=[]
    for a,b in zip(path,path[1:]):
        x,y=b[0]-a[0],b[1]-a[1]; d=hypot(x,y)
        normals.append((-y/d,x/d))
    def p(i,s=0,dz=0):
        a,b=normals[max(i-1,0)],normals[min(i,len(normals)-1)]
        q=s/(1+a[0]*b[0]+a[1]*b[1]);x,y,z=path[i]
        return (x+q*(a[0]+b[0]),y+q*(a[1]+b[1]),z+dz)
    w=width/2
    for i in range(len(path)-1):
        def band(l,r,z,h,c):
            g.extrude([p(i,l,z),p(i,r,z),p(i+1,r,z),p(i+1,l,z)],(0,0,-h),c)
        band(-w,w,0,1.24 if kind=='road' else .52,stone)
        if kind=='road':
            band(-w+.19,w-.19,.03,.05,'#505455')
            if i%2==0:band(-.09,.09,.05,.04,stone)
        for side in [-1,1]:
            s=side*(w-.10)
            if kind=='glass':
                band(s-.06,s+.06,2.88,2.89,'#476266')
                g.beam(p(i,s,1),p(i+1,s,1),.12,stone)
            if kind in ['glass','truss']:
                d=hypot(path[i][0]-path[i+1][0],path[i][1]-path[i+1][1])
                n=ceil(d/2.4)
                def q(u,z):
                    a,b=p(i,s+.10*side,z),p(i+1,s+.10*side,z)
                    return tuple(x+(y-x)*u for x,y in zip(a,b))
                for k in range(n+1):
                    g.beam(q(k/n,0),q(k/n,2.86),.085,iron,5)
                    if k<n:g.beam(q(k/n,2.82*(k%2)),q((k+1)/n,2.82*(1-k%2)),.098,iron,5)
                if kind=='truss':rail(g,p(i,s),p(i+1,s))
            elif kind=='road':
                band(s-.12,s+.12,.94,1.25,'#B7AC96')
                g.beam(p(i,s,1.03),p(i+1,s,1.03),.11,iron)
            else:
                rail(g,p(i,s),p(i+1,s))
                band(s-.14,s+.14,.2,.49,rust if (i//2)%2 else '#DFD2B9')
        if kind in ['glass','truss']:
            band(-w-.24,w+.24,3.12,.33,'#697D7B')
            g.beam(p(i,0,-.63),p(i+1,0,-.63),.065,'#ADE8E4*2')
    if lamps:
        for i in range(1,len(path)-1,lamps):
            g.beam(p(i,-w+.16),p(i,-w+.16,2.08),.08,iron)
            g.sphere(p(i,-w+.16,2.25),.32,light,10,6)

def stairs(g,name,a,b,w=2.7):
    g.group('10 连廊与管线',name)
    x,y,z=a;u,v,t=b;dx,dy=u-x,v-y;d=hypot(dx,dy);nx=-dy/d;ny=dx/d
    n=ceil(abs(t-z)/.19)
    def p(f,s=0,h=0):return(x+dx*f+nx*s,y+dy*f+ny*s,z+(t-z)*f+h)
    g.extrude([p(0,-w/2),p(1,-w/2),p(1,w/2),p(0,w/2)],(0,0,-.41),stone)
    for i in range(n):
        top=max(p(i/n)[2],p((i+1)/n)[2])
        g.extrude([(*p(k/n,s)[:2],top) for k,s in [(i,-w/2),(i+1,-w/2),(i+1,w/2),(i,w/2)]],(0,0,-.23),'#B2A695')
    for s in (-w*.48,w*.48):rail(g,p(0,s),p(1,s))
def pier(g,p,r=.56):
    x,y,z=p
    g.cyl((x,y,(z-.45)/2),r,z-.45,'#A29A87',10)
    g.cyl((x,y,z-.8),r*1.6,.72,'#B6AA97',10)
def portal(g,p,w=3,side=0,overhang=0):
    x,y,z=p
    g.box((x,y,z+1.42),(.37,w,2.85) if side else (w,.37,2.85),dark)
    g.box((x,y,z+1.42),(.41,.1,2.85) if side else (.1,.41,2.85),stone)
    g.box((x+.8*overhang,y,z+2.92),(2,w+.5,.25) if side else (w+.5,2,.25),green)
    g.box((x,y,z+2.54),(.44,w*.8,.12) if side else (w*.8,.44,.12),'#FFE696*2')
def front(g):
    # 戏院出口、医院南门和百货露台共用同一座人行桥。两边各有落地梯。
    g.group('10 连廊与管线','戏院门厅和医院南门')
    for x,y,z in [(11,-23.5,7.2),(47,-23.5,9)]:
        g.box((x,y,z-.26),(3.2,3.2,.52),stone)
        pier(g,(x,y,z))
    portal(g,(11,-22.06,7.2));portal(g,(47,-13.59,9))
    rail(g,(9.4,-25.05,7.2),(12.6,-25.05,7.2))
    rail(g,(48.55,-25.1,9),(48.55,-21.9,9))
    pts=[(12.6+32.8*i/24,-23.5-1.51*sin(pi*i/24)**2,7.2+1.8*i/24) for i in range(25)]
    walk(g,'佛前桥 · 南华戏院至门诊',pts,3.2,lamps=4)
    for i in [6,12,18]:pier(g,pts[i])
    stairs(g,'西梯 · 戏院上街',(-3,-23.5,.12),(9.4,-23.5,7.2),3.2)
    walk(g,'医院南门支廊',[(47,-21.9,9),(47,-13.42,9)],3.2)
    walk(g,'佛前桥 · 过峡谷到百货商店',[(47,-25.1-i*3.39,9) for i in range(11)],3.2,lamps=2)
    for y in [-27,-53.9]:pier(g,(47,y,9))
    for x in [45.69,48.31]:
        for i in range(9):
            y=-26.75-i*3
            g.beam((x,y,8.62),(x,y-3,7.3),.1,iron,5)
            g.beam((x,y,7.3),(x,y-3,8.62),.1,iron,5)
        g.beam((x,-26.75,7.3),(x,-53.75,7.3),.18,rust,5)
    g.box((47,-60.6,8.74),(3.2,3.2,.52),stone)
    pier(g,(47,-60.6,9))
    rail(g,(45.45,-59,9),(45.45,-62.2,9))
    stairs(g,'南梯 · 百货门前下街',(48.6,-60.6,9),(64,-60.6,.1),3.2)
    walk(g,'医院至游乐宫',[(52.45,-5,19.8),(57.1,-5,19.8)],3.2)
    portal(g,(52.6,-5,19.8),3.2,1)
    walk(g,'病房至门诊',[(44,-.6,14.25),(44,2.06,14.25)],2.6,'glass')
    walk(g,'子弟校跨街接廊',[(-64,-55.05,15.75),(-64,-41,15.75)],3,'truss')
    stairs(g,'放学下行梯',(-64,-41,15.75),(-64,-26.5,7.6),3)
    walk(g,'少年宫入口平台',[(-64,-26.5,7.6),(-64,-16.95,7.6)],3)
    pier(g,(-64,-24,7.6))
    walk(g,'五金店顶通往少年宫',[(-64,-16.96,7.6),(-64,-9.3,7.6)],3)
    portal(g,(-64,-9.4,7.6))
