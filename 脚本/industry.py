"""西北机械厂。由煤斗向锅炉房斜送物料，厂前的调度楼接向街区步廊。"""
from math import pi, sin, cos, hypot


def build(g):
    import civil
    brick = '#AE644F'
    maroon = '#8C4637'
    oxide = '#A03731'
    ochre = '#C18A40'
    steel = '#41575D'
    rail = '#493E38'
    white = '#E8DABF'
    slab = '#AB9E89'
    green = '#8DAFA2'
    glass = '#33484E'
    warm = '#FFD695*1.4'
    cyan = '#A6EAEC*2'

    def part(title):
        g.group('13 西北机械厂与北里', title)

    def b(x,y,z,w,d,h,c):
        g.box((x,y,z),(w,d,h),c)

    def ring(x,y,z,r,n=20):
        return [(x+r*cos(i*2*pi/n), y+r*sin(i*2*pi/n),z) for i in range(n)]

    def cone(x,y,z,r,top,rr,c,n=20):
        g.face3(ring(x,y,z,r,n)+ring(x,y,top,rr,n),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c,True)
        g.poly(ring(x,y,top,rr,n),c)

    def glazing(x,y,z,w,h,n,side=0):
        def a(u,v,s,l,t,k,c):
            if side:
                b(x+s*side,y+u,z+v,t,l,k,c)
            else:
                b(x+u,y-s,z+v,l,t,k,c)
        # 玻璃由厂房内装与墙体共同生成，此处只保留老钢窗钢框。
        for i in range(1,n):
            a(-w/2+w*i/n,0,.12,.08,.1,h,rail)
        a(0,.21*h,.12,w,.09,.09,slab)
        a(0,-h/2,.15,w+.25,.32,.14,slab)

    # 斜跨厂街的三角桁架。层高相同可作人行桥，高差较大的为上煤廊。
    def truss(p,q,w,h):
        x,y,z=p
        X,Y,Z=q
        u,v=X-x,Y-y
        L=hypot(u,v)
        count=max(3,round(L/2.7))
        def point(t,lift,side):
            return (x+u*t-side*v/L*w/2,y+v*t+side*u/L*w/2,z+(Z-z)*t+lift)
        for dz,c in [(-.25,rail),(h,steel)]:
            g.extrude([point(t,dz,side) for t,side in [(0,-1),(1,-1),(1,1),(0,1)]],(0,0,.25),c)
        for s in (-1,1):
            for k in (0,h):
                g.beam(point(0,k,s),point(1,k,s),.13,maroon,6)
            for i in range(count):
                a,b0=i/count,(i+1)/count
                g.beam(point(a,0,s),point(a,h,s),.08,rail,5)
                g.beam(point(a,h*(i%2),s),point(b0,h*(1-i%2),s),.104,ochre,5)
            g.beam(point(1,0,s),point(1,h,s),.08,rail,5)
        g.beam(point(0,h-.35,0),point(1,h-.35,0),.086,cyan,5)

    part('一车间 · 机床装配')
    civil.levels(g,'第二机械厂 · 机床车间',-82.5,37.5,0,31,21,1,brick,'机修',0,15.6)
    for s in [-1,1]:
        b(-82.5+13*s,37.5,9.4,.59,20.7,.76,ochre)
    b(-82.5,39,10.2,26.9,1.31,.86,ochre)
    b(-82.5,39,10.18,4.15,2.31,1.47,steel)
    g.beam((-82.5,39,9.55),(-82.5,39,4.31),.094,rail,6)
    g.cyl((-82.5,39,4.56),.31,.6,oxide,8)
    for i in range(5):
        x=-98+6.2*i
        # 屋谷与立面同一跨，折板朝南侧斜挑。
        g.extrude([(x,27,15.57),(x+6.2,27,15.57),(x+6.2,27,19.6)],(0,21,0),brick)
        g.extrude([(x-.15,26.72,15.6),(x+6.29,26.72,19.73),(x+6.29,48.28,19.73),(x-.15,48.28,15.6)],(0,0,.22),'#648281')
        b(x+6.24,37.5,17.8,.13,20.5,3.24,glass)
        for j in range(5):
            b(x+6.32,29.4+j*4,17.8,.11,.1,3.42,slab)
        for z,w,h in [(5.1,4.94,7.52),(12.45,5.1,4.5)]:
            if i in (0,3) and z<6:
                b(x+3.1,26.92,3.5,5.3,.18,7,steel)
                b(x+3.1,26.6,7.5,5.62,.75,.31,rail)
                b(x+3.1,26.51,7.3,4.3,.12,.12,cyan)
            else:
                glazing(x+3.1,27,z,w,h,4)
        b(x+.15,26.91,7.87,.38,.4,15.74,slab)
        for s in (-1,1):
            glazing(-82.5+s*15.5,29.1+4.2*i,7.93,3.37,11,3,s)
    b(-82.5,26.85,9.66,31.45,.36,.36,white)
    b(-82.5,26.68,16.48,27,.27,3.43,white)
    g.text('第二机械制造厂',(-82.5,26.47,16.52),2.87,oxide)

    part('锅炉间 · 高低双烟囱')
    civil.levels(g,'动力车间',-89,57.5,0,19,15,1,maroon,'机修',1,12.8)
    b(-89,57.5,12.82,19.32,15.4,.42,slab)
    for i in range(4):
        glazing(-96+i*4.64,50,7.1,3.61,7,3)
        glazing(-98.5,52+i*3.76,6.5,3.13,8,3,-1)
    for x,y,H,r in [(-86.68,55.74,63,2.95),(-82.9,61.08,45,2.24)]:
        def rad(z):
            return r*(1-.48*(z-12)/(H-12))
        # 留黑色内口，红白航空标识仅在顶端。
        levels=[12.9,H-17,H-13,H-9,H-5,H-1,H]
        for i,(z,t) in enumerate(zip(levels,levels[1:])):
            cone(x,y,z,rad(z),t,rad(t),[brick,white,oxide,white,oxide,rail][i])
        g.cyl((x,y,H+.015),rad(H)*.86,.04,'#292725')
        for z in (H-18,H-3):
            R=rad(z)+.56
            g.cyl((x,y,z),R,.18,rail)
            loop=ring(x,y,z+1,R,12)
            for i,p in enumerate(loop):
                g.beam(p,loop[i-1],.048,rail,5)
                g.beam(p,(p[0],p[1],z),.048,rail,5)
            g.cyl((x,y-R,z+1.23),.19,.4,'#F54420*4')
        for dx in (-.25,.25):
            g.beam((x+dx,y-r-.2,13),(x+dx,y-rad(H)-.2,H),.078,rail)

    part('上煤斜廊及料斗')
    for x,y,h,r in [(-70,58,24,5),(-59.2,58.8,24,5),(-49.4,58.6,18,4.1)]:
        for s in (1,-1):
            for t in (1,-1):
                b(x+.61*s*r,y+.61*t*r,3.98,.71,.71,7.96,slab)
        cone(x,y,3.5,.96,8,r,slab)
        g.cyl((x,y,(h+8)/2),r,h-8,'#C9C2A8',24)
        for z in (8,h-1,h-2):
            g.cyl((x,y,z),r+.05,.37,steel,24)
        cone(x,y,h,r,h+1.84,.74,steel,24)
    b(-64.5,58.5,26,15,4,3.9,maroon)
    glazing(-64.5,56.5,26,14,1.97,8)
    b(-64.5,58.5,28.05,15.36,4.44,.36,steel)
    truss((-84,51,12.55),(-68,57.2,24.39),2.6,2.85)
    truss((-60.6,57.3,24.35),(-45.6,46.1,21),2.49,2.73)
    for y in (57.4,59):
        g.beam((-58,y,25),(-49.55,y,19.41),.51,maroon)

    part('调度总楼 · 东廊入口')
    civil.levels(g,'机械厂调度',-40.5,41,0,13,16,10,green,'电讯',1,3)
    b(-40.5,41,31.1,13,16,2.2,green)
    b(-33.94,41,16.49,.15,3.52,2.98,glass)
    b(-33.65,41,18.28,.7,4.26,.31,slab)
    b(-33.71,41,14.89,.58,3.97,.22,slab)
    b(-33.84,41,16.5,.12,.1,3,white)
    for i in range(3):
        # 多边悬挑监控室
        x=-46+i*4.88
        g.extrude([(x-1.88,33,29.4),(x-2.5,30,33),(x-2.5,36,33),(x-1.88,36,29.4)],(4.95,0,0),slab)
    civil.levels(g,'厂区监控室',-41.2,40.62,32.93,15.94,21.29,1,white,'办事',1,4.8)
    glazing(-41.2,29.975,35.35,15.54,3.17,9)
    for s in (1,-1):
        glazing(-41.2+s*7.97,40.62,35.34,20.72,3.16,9,s)
    b(-41.2,40.62,37.84,16.36,21.57,.4,steel)
    b(-45.89,32.49,20.45,3,.95,14,oxide)
    g.text('动力分厂',(-45.89,31.96,20.44),2.34,white,vertical=True)
    for x in (-45,-40,-35):
        g.cyl((x,43,38.7),1.88,1.5,slab)
        g.cyl((x,43,39.55),1.96,.22,rail)
        g.cyl((x,43,39.69),1.16,.18,steel)

    part('沿街泵站和过街热力管')
    civil.levels(g,'泵站',-58.2,35.5,0,13.2,16,1,slab,'机修',1,8.2)
    b(-58.2,35.5,8.22,13.57,16.53,.47,steel)
    glazing(-58.2,27.5,4.31,12,4.8,9)
    for x in (-61.5,-54.95):
        g.cyl((x,35.53,10),2.99,3.5,'#ABBCBB')
        g.cyl((x,35.53,11.77),3.12,.21,maroon)
        g.cyl((x,35.53,11.93),2.59,.11,rail)
        for i in range(4):
            t=i*pi/4
            dx,dy=2.62*cos(t),2.62*sin(t)
            g.beam((x+dx,35.53+dy,12),(x-dx,35.53-dy,12),.15,slab)
    truss((-68.1,40,12),(-46.5,43.5,12),2.31,2.7)
    for k,c in enumerate((ochre,steel,maroon)):
        x=-64+1.09*k
        chain=[(-73,33+k,12),(x,33+k,12),(x,30-k,12),(x,30-k,15),(-50,30-k,15),(-50,35+k,15),(-45,35+k,15)]
        for a,p in zip(chain,chain[1:]):
            g.beam(a,p,.4,c)
            g.sphere(p,.407,c,8,4)
    for x in (-59,-50):
        b(x,29,7.02,.6,.6,14.04,steel)
        b(x,29,14.32,.74,3.49,.6,rail)

    part('北里 · 连体家属宿舍')
    def dorm(x,y,w,d,floors,color):
        h=floors*2.86
        b(x,y,h/2,w,d,h,color)
        b(x,y,h+.14,w+.58,d+.48,.38,slab)
        m=round(w/3.48)
        for j in range(floors):
            z=1.52+2.86*j
            for s in (-1,1):
                for i in range(m):
                    X=x+w*((i+.5)/m-.5)
                    shade=warm if (7*i+j*17+s)%31==0 else glass
                    if s==-1 and i%3==1:
                        b(X,y-d/2-.46,z-.93,w/m,1.42,.86,white)
                        b(X,y-d/2-.48,z+.26,w/m-.18,1.19,1.55,shade)
                    else:
                        b(X,y+s*d/2,z,2.44,.17,1.59,shade)
                for i in (-1,1):
                    b(x+s*w/2,y+i*2.65,z,.19,2.8,1.62,steel)
            if j%3==2:
                b(x,y,z+1.19,w+.4,d+.47,.23,white)
        b(x-w*.31,y,h+1.36,3.55,5.74,2.7,slab)
        g.cyl((x+w*.22,y,h+1.46),1.78,2.81,steel)
        g.cyl((x+w*.22,y,h+2.92),1.99,.26,slab)
    dorm(-88,73.9,21,11.8,14,'#BBA987')
    dorm(-70.5,73.45,13.1,14.35,17,'#D6C6AE')
    dorm(-49,74.8,30,11.62,12,'#C99887')
    dorm(-39.05,60.17,10,16,9,'#C8C7AB')
    truss((-43,49,18.04),(-39,53,17.16),2.38,2.5)
    truss((-47,70,20),(-42,66.5,20),2.32,2.52)
    b(-56,67.08,31,14,.46,3.19,white)
    g.text('机床厂家属院',(-56,66.77,31.04),1.91,oxide)
