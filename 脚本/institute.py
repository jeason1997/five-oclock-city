"""机电设计院的重墙楼翼。每翼只在一个临窗开间组掏出独立房间。"""
from math import cos, sin, pi
from random import Random

CREAM, BEIGE, TEAL, JADE = '#DFD3B7','#B8A894','#396166','#88A69C'
IRON, WOOD, RUST, INK = '#48514D','#996440','#924339','#303F44'
IVORY, GOLD, BLUE = '#EFE6CD','#DFAB58','#567894'
LIGHT = '#FFE6B1*1.5'
NAMES = ('广播联调间','装配钳工间','学员寝室','光学试验室','晒图设计室','排演厅','报务实习室','少年阅览室','第二食堂')


def wing(g, index, x, y, z, w, d, n, wall, level=3.55):
    """沿楼翼长边统一坐标。飘窗朝向南或东，转角房间两面共用同一套陈设。"""
    old=g.cur
    length,depth=max(w,d),min(w,d)
    bays=round(length/7)
    pitch=(length-.82)/bays
    floor=(2,2,4,3,2,3,2,3,1)[index]
    # 研究所两端都穿过交通核，改取两核之间的东窗。
    first={3:6,8:0}.get(index,bays-2)
    left=.41+pitch*first
    right=left+2*pitch if index in (3,8) else length
    deep=depth*.405 if index!=8 else depth*.494
    mid=(left+right)/2
    rnd=Random(219+index)

    def pos(u,v,h):
        return ((x-w/2+u,y-d/2+v,z+h) if w>d else (x+w/2-v,y-d/2+u,z+h))

    def b(u,v,h,a,t,r,col):
        g.box(pos(u,v,h+r/2),(a,t,r) if w>d else (t,a,r),col)

    def slab(a,e,v,k,h,high,col):
        b((a+e)/2,(v+k)/2,h,e-a,k-v,high,col)

    def windows(s,q,span,h,opened):
        # 每跨钢窗退在两侧混凝土窗垛里。不开内景的部分保留墙体和遮光玻璃。
        def point(a,t,r):
            u,v=((a,t),(length-t,a),(a,depth-t),(t,a))[s]
            return u,v,h+r
        def edge(a,t,r,A,T,H,col):
            b(*point(a,t,r),*((A,T) if s%2==0 else (T,A)),H,col)
        reveal=.20
        low,top=.82,min(2.94,level-.57)
        width=span-(1.48 if index in (2,4,7) else 1.93)
        for sign in (-1,1):
            edge(q+sign*(span+width)/4,-.105,low,(span-width)/2,.23,top-low,wall)
        if opened:
            # 正面两跨与转角端窗都打穿。侧墙不向隔壁开口。
            for sign in (-1,1):
                edge(q+sign*(span+width)/4,reveal,low,(span-width)/2,.4,top-low,wall)
            edge(q,reveal,.20,span,.4,low-.20,wall)
            edge(q,reveal,top,span,.4,level-top-.19,wall)
            g.glaze([pos(*point(q+side*width/2,.046,r)) for side,r in
                    [(-1,low),(1,low),(1,top),(-1,top)]])
        else:
            tone=rnd.choice(('#3D5254','#465858','#5D6862','#414F52','#516062','#596462'))
            edge(q,-.035,low,width,.08,top-low,tone)
            # 旧百叶、关了一半的布帘，零星亮起的房间以单个开间为单位。
            choice=rnd.randrange(12)
            if choice<4:
                if choice==0:
                    edge(q,-.085,low,width,.03,top-low,'#E4B373*0.68')
                elif choice==1:
                    for j in range(5):
                        edge(q,-.09,top-.155*(j+1),width,.035,.122,BEIGE)
                else:
                    k=rnd.choice((-1,1))
                    edge(q+width*.297*k,-.088,low,width*.406,.025,top-low,
                         JADE if choice==2 else '#A78B72')
        edge(q,-.194,low-.123,width+.41,.462,.123,CREAM)
        edge(q,-.122,top-.04,width+.12,.272,.104,IRON)
        for r in range(5):
            edge(q+width*(r/4-.5),-.094,low,.085,.276,top-low,IRON)
        edge(q,-.101,top-.59,width,.282,.072,IRON)

    for k in range(n):
        base=level*k
        opened=k==floor
        if opened:
            slab(0,length,0,depth,base,.20,'#B4AB94')
            slab(0,length,0,depth,base+level-.19,.19,CREAM)
            slab(0,left,0,deep,base+.2,level-.39,wall)
            slab(0,length,deep,depth,base+.2,level-.39,wall)
            if right<length:
                slab(right,length,0,deep,base+.2,level-.39,wall)
            else:
                # 端墙的外侧 41 厘米是转角实柱，正面窗皮止于此处。
                slab(length-.41,length,0,.42,base+.2,level-.39,wall)
        else:
            slab(0,length,0,depth,base,level,wall)
        for s in (0,2):
            for j in range(bays):
                windows(s,.41+(j+.5)*pitch,pitch,base,opened and not s and first<=j<first+2)
            b(length/2,depth+.10 if s else -.10,base+.06,length,.55,.42,
              '#567879' if k==0 else BEIGE)
        for s in (1,3):
            for a in (deep/2,depth-deep/2):
                windows(s,a,deep,base,opened and s==1 and right==length and a<deep)
            b(length+.10 if s==1 else -.10,depth/2,base+.06,.55,depth,.42,BEIGE)
            b(length+.08 if s==1 else -.08,depth/2,base+.48,.17,depth-2*deep,level-.48,wall)
    b(length/2,depth/2,n*level-.39,length+.75,depth+.76,.39,'#CCBCA0')
    # 保持上一版屋顶压条的轮廓，避免侵入最高层的室内净空。
    if floor==n-1:
        slab(left,right,0,deep,n*level-.43,.04,CREAM)
    g.group(old[0],'机电设计院 · '+NAMES[index] if index!=8 else '工会 · 第二食堂')
    origin=floor*level+.2

    def local(a,t,r):
        return pos(mid+a,t,origin+r)
    def box(a,t,r,A,T,H,col):
        b(mid+a,t,origin+r,A,T,H,col)
    furnish(g,local,box,index,pitch,deep,level-(.63 if floor==n-1 else .39))
    g.group(*old)


def furnish(g,p,b,index,half,depth,ceiling):
    def rod(a,k,r,col):
        g.beam(p(*a),p(*k),r,col,8)
    def cyl(x,y,z,r,h,col):
        g.cyl(p(x,y,z+h/2),r,h,col,12)
    def panel(x,y,z,w,h,c):
        b(x,y,z,w,.09,h,c)
    def bench(x,y,w,d=.96,h=.79):
        b(x,y,h-.095,w,d,.095,WOOD)
        for s in (-1,1):
            for t in (-1,1):
                b(x+s*(w/2-.14),y+t*(d/2-.1),0,.094,.094,h-.095,IRON)
            b(x,y+s*(d/2-.1),h-.25,w-.24,.1,.16,TEAL)
    def stool(x,y,col=WOOD):
        cyl(x,y,0,.32,.085,IRON)
        cyl(x,y,.085,.055,.32,IRON)
        cyl(x,y,.405,.27,.085,col)
    def shelf(x,w,files=False):
        b(x,depth-.355,0,w,.55,2.29,WOOD)
        for k in range(5):
            z=.15+.42*k
            for j in range(6):
                c=(BEIGE,TEAL,BLUE,RUST,JADE,GOLD)[(j+2*k+index)%6]
                b(x+(j-2.5)*(w-.2)/6,depth-.686,z,(w-.25)/6,.162,.30+.035*((j+k)%3),c)
                if files:
                    panel(x+(j-2.5)*(w-.2)/6,depth-.778,z+.18,.14,.064,IVORY)

    # 旧式绿墙裙、木门、门楣与内窗。背墙封至楼板，走廊在门后。
    b(0,depth-.033,0,half*2,.065,ceiling,CREAM)
    panel(0,depth-.079,0,half*2,1.13,JADE)
    panel(0,depth-.11,1.13,half*2,.077,TEAL)
    b(-half+.067,depth/2,0,.13,depth,ceiling,CREAM)
    b(-half+.141,depth/2,0,.04,depth,1.13,JADE)
    door=-half+1.37
    panel(door,depth-.166,0,1.48,2.58,IRON)
    panel(door,depth-.224,0,1.29,2.17,WOOD)
    panel(door,depth-.261,1.08,.97,.85,'#66786D')
    panel(door,depth-.239,2.24,1.29,.25,INK)
    b(door+.422,depth-.344,.87,.21,.069,.076,GOLD)
    for t in (-3.42,1.41,4.43):
        y=3.14 if t<2 else 3.87
        b(t,y,ceiling-.153,1.83,.35,.153,IRON)
        b(t,y,ceiling-.196,1.66,.27,.045,LIGHT)
        g.lamp(p(t,y,ceiling-.22),p(-half+.2,.4,0),p(half-.28,depth-.2,ceiling),110,index in (2,5,7),.48)

    if index in (0,6):
        # 一端联调、一端收报，话筒杆、调谐盘和搁在架上的耳机不占通道。
        shelf(3.64,2.92,True)
        panel(-.6,depth-.204,1.04,4.9,1.56,TEAL)
        for j in range(5):
            for r in range(7):
                panel(-2.53+r*.64,depth-.27,1.27+j*.26,.12+.06*((j+r)%4),.064,IVORY)
        for x,y in ([(-2.58,2.54),(2.06,3.77)] if index==6 else [(-1.84,3.61)]):
            bench(x,y,3.87,1.22)
            stool(x+.27,y+1.07,TEAL)
            b(x-.75,y+.06,.79,1.36,.76,.75,JADE)
            panel(x-.75,y-.34,.86,1.24,.61,INK)
            panel(x-.75,y-.4,1.17,.77,.14,GOLD)
            for k in (-.41,0,.41):
                rod((x-.75+k,y-.43,1),(x-.75+k,y-.54,1),.083,BEIGE)
            b(x+.37,y-.06,.79,.61,.39,.091,INK)
            rod((x+.4,y-.02,.89),(x+.18,y-.22,1.045),.032,IRON)
            cyl(x+.18,y-.22,1.03,.083,.06,WOOD)
            b(x+.34,y+.365,.79,.73,.34,.027,IVORY)
            if index==6:
                rod((x+1.36,y,.79),(x+1.36,y,1.62),.035,WOOD)
                for k in range(8):
                    def arc(i):
                        return x+1.36+.28*cos(pi*i/8),y,1.36+.28*sin(pi*i/8)
                    rod(arc(k),arc(k+1),.037,INK)
                for k in (-1,1):
                    rod((x+1.36+.21*k,y,1.31),(x+1.36+.34*k,y,1.31),.136,INK)
            else:
                rod((x+1.48,y,.79),(x+1.12,y,1.64),.038,IRON)
                rod((x+1.12,y-.21,1.62),(x+1.12,y+.14,1.62),.115,IVORY)
        if not index:
            for x in (2.4,3.57):
                b(x,2.3,0,1.08,.83,2.16,TEAL)
                for k in range(5):
                    panel(x,1.84,.23+.36*k,.93,.29,BEIGE)
                    panel(x-.16,1.76,.33+.36*k,.38,.09,INK)
    elif index==1:
        shelf(-1.43,3.43)
        bench(1.95,2.78,4.22,1.41)
        for i in range(3):
            x=.66+i*.68
            cyl(x,2.95,.79,.255,.53,RUST)
            for h in (.79,1.32):cyl(x,2.95,h,.29,.044,BEIGE)
        b(3.15,2.39,.79,.92,.49,.39,TEAL)
        for i in (-1,1):b(3.15+i*.25,2.39,1.18,.12,.48,.19,IRON)
        rod((3.28,2.055,.975),(3.28,2.055,1.38),.038,IVORY)
        for i in range(3):
            b(-3.4+i*.91,2.07,0,.86,1.09,.69,WOOD)
            panel(-3.4+i*.91,1.497,.29,.31,.17,IVORY)
    elif index==2:
        for x in (-3.68,2.93):
            for u in (-1,1):
                for v in (-1,1):
                    b(x+u*.61,3.16+v*1.08,0,.08,.08,2.14,TEAL)
            for k in range(2):
                h=.38+1.37*k
                b(x,3.16,h,1.27,2.21,.13,IVORY)
                b(x,2.84,h+.13,1.22,1.56,.14,BLUE if (x>0)==bool(k) else JADE)
                b(x,3.93,h+.13,.89,.36,.17,CREAM)
            for k in range(4):
                rod((x-.61,2.03,.7+.27*k),(x-.09,2.03,.7+.27*k),.042,IRON)
        bench(0,depth-.82,2.4)
        stool(.32,depth-1.78)
        for dx in (-.8,-.22):cyl(dx,depth-.91,.79,.135,.48,RUST)
    elif index==3:
        panel(1,depth-.17,.64,4.24,2.09,IRON)
        panel(1,depth-.223,.72,4.08,1.91,IVORY)
        bench(.55,2.12,2.27)
        b(.57,2.12,.79,1.03,.65,.62,TEAL)
        for x in (.15,1.02):
            rod((x,2.09,1.71),(x,2.26,1.71),.427,IRON)
            rod((x,2.02,1.71),(x,2.10,1.71),.16,BEIGE)
        rod((.65,2.39,1.12),(.65,2.73,1.12),.21,INK)
        for x in (-2.23,3.31):stool(x,2.74)
    elif index==4:
        # 斜绘图板、横尺及图筒。
        shelf(.3,4.36,True)
        for x,y in [(-2.93,2.89),(1.62,3.6)]:
            for k in (-1,1):
                for t in (-1,1):
                    rod((x+k*.98,y+t*.61,0),(x+k*.98,y,1.19),.066,WOOD)
            for a,dt,h,c in [(1.44,0,0,WOOD),(1.25,.1,.055,IVORY),(.05,.19,.102,TEAL)]:
                g.extrude([p(x+k*a,y+r*.74+dt,1.23+r*.46+h+.622*dt)
                           for k,r in ((-1,-1),(1,-1),(1,1),(-1,1))],(0,0,.05),c)
            # 晒图纸上的两种线稿，随绘图板倾角布置。
            def trace(u,v,r,t):
                def on(a,s):return x+a,y+s,1.348+.622*s
                rod(on(u,v),on(r,t),.012,TEAL)
            for u,off in ((-.75,0),(.627,.12)):
                for a,t in ((-.361,-.28),(-.196,-.132)):
                    trace(u+a,t+off,u-a,t+off)
                    trace(u+a,-t+off,u-a,-t+off)
                    trace(u+a,t+off,u+a,-t+off)
                    if x<0:trace(u-a,t+off,u-a,-t+off)
            stool(x+.16,y+1.23)
        cyl(4.12,1.67,0,.419,.94,TEAL)
        for u,v,h in ((-.19,0,1.36),(.14,.13,1.77),(.11,-.13,1.44)):
            cyl(4.12+u,1.67+v,.94,.113,h-.94,IVORY)
    elif index==5:
        b(.46,depth-2.37,0,9.16,4.36,.35,WOOD)
        panel(.5,depth-.318,.35,7.65,2.39,RUST)
        for i in (-1,1):
            for k in range(4):
                cyl(.5+i*(3.97-.25*k),depth-.61,.35,.179,2.53,'#7D3533')
        b(1.33,depth-3.82,.35,1.19,.64,1.07,WOOD)
        b(1.33,depth-3.82,1.42,1.33,.81,.094,BEIGE)
        rod((1.4,depth-3.82,1.51),(1.5,depth-3.67,1.94),.044,INK)
        for x in (-2.1,-.9):stool(x,1.93,RUST)
    elif index==7:
        shelf(-1.78,3.14)
        shelf(2.31,4.85)
        bench(-2.02,2.12,3.11,1.34)
        for x,y,t in ((-3.14,3.32,BLUE),(-1.06,1.06,RUST),(-1.72,3.17,JADE)):
            stool(x,y,t)
            b(x,2.12,.79,.5,.62,.05,t)
        b(2.97,2.34,0,2.42,.88,.39,TEAL)
        b(2.97,2.34,.39,2.45,.91,.12,JADE)
        b(2.97,2.74,.5,2.45,.18,.61,JADE)
    else:
        # 食堂东窗下只留就餐区，售饭台和传菜窗将后厨分开。
        b(1.15,depth-1.44,0,6.94,.88,.93,TEAL)
        b(1.15,depth-1.44,.93,7.15,.96,.081,IVORY)
        for k in range(3):
            x=-.72+1.88*k
            panel(x,depth-.22,1.32,1.76,1.06,WOOD)
            panel(x,depth-.28,1.37,1.62,.91,INK)
            cyl(x,depth-1.43,1.01,.31,.22,IRON)
            cyl(x,depth-1.43,1.23,.34,.047,BEIGE)
        for x in (-4.16,.17,3.91):
            bench(x,1.72,2.15,.89)
            for y in (.93,2.49):b(x,y,0,1.92,.42,.46,WOOD)
            for u in (-.44,.61):cyl(x+u,1.88,.79,.133,.1,IVORY)
