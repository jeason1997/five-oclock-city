"""街区架空供电、附墙配电箱和瓷瓶。先进行实景几何避障，再给实际用到的支点建模。"""
from math import pi, sin, cos, hypot, ceil
from random import Random
from mathutils import Vector
from mathutils.bvhtree import BVHTree

UP=Vector((0,0,1))
X=Vector((1,0,0))
Y=Vector((0,1,0))
METAL='#5D4A40'
IRON='#414649'
WIRE='#292731'
CERAMIC='#D6C8A2'

def obstacles(g):
    # 所有旧几何均已变换到世界坐标，尚未分批写入 Blender。
    vv=[];ff=[]
    for (cat,_),(vertices,faces,*_) in g.parts.items():
        # 不把室内隔墙、柜台和落地橱窗当作输电支承面。
        if cat in ('33 住宅内景','38 铺面内装','30 可拆店面'):continue
        base=len(vv)
        vv.extend(vertices)
        ff.extend(tuple(base+i for i in f) for f in faces)
    # 字牌在 emit 才会转为网格，提前为其保留轮廓，不将文字当承重立面。
    mesh_faces=len(ff)
    # 玻璃不是接线盒的安装基面，也不能让导线穿过玻璃进入室内。
    for pane in g.panes:
        base=len(vv)
        vv.extend(pane)
        ff.append(tuple(range(base,base+len(pane))))
    for _,label,pos,h,_,vertical,angle in g.signs:
        dx=Vector((cos(angle),sin(angle),0))*(.59*h*(1 if vertical else len(label))+.32)
        dz=UP*(.59*h*(len(label) if vertical else 1)+.24)
        center=pos+Vector((sin(angle),-cos(angle),0))*.10
        base=len(vv)
        vv.extend([center-dx-dz,center+dx-dz,center+dx+dz,center-dx+dz])
        ff.append(tuple(range(base,base+4)))
    return BVHTree.FromPolygons(vv,ff),mesh_faces

def tube(points,radius):
    # 每条线路共用拐点截面，比逐段生成封闭圆柱更省顶点。
    tangent=(points[-1]-points[0]).normalized()
    u=tangent.cross(UP).normalized()
    vertices=[];faces=[]
    for j,p in enumerate(points):
        v=u.cross(points[min(len(points)-1,j+1)]-points[max(0,j-1)]).normalized()
        for k in range(5):
            a=2*pi*k/5
            vertices.append(p+radius*(u*cos(a)+v*sin(a)))
            if j:
                i=5*j+k;q=5*j+(k+1)%5
                faces.append((i-5,i,q,q-5))
    return vertices,faces

class Anchor:
    def __init__(self,p,n,base=None):
        # p 为最高一根线的瓷瓶中心，n 为朝向街道的水平向量。
        self.p=p;self.n=n;self.base=base
        self.stem=p-n*.80
        self.bottom=p.z-2.04 if base is None else base
        self.links=0
        self.paths=[]
    def draw(self,g):
        x,y,z=self.stem
        n=self.n
        def loc(d,h):return self.stem+n*d+UP*h
        def box(d,h,w,dp,height,c):
            g.box(loc(d,h),(dp,w,height) if n.x else (w,dp,height),c)
        if self.base is not None:
            g.cyl((x,y,(z+.32+self.base)/2),.147,z+.32-self.base,'#A89C81',7)
            g.cyl((x,y,self.base+.25),.299,.52,'#827A68',8)
            box(.18,-2.16,.64,.47,.96,'#526A67')
            box(.42,-2.1,.55,.04,.75,'#82877E')
            box(.45,-2.12,.31,.04,.13,'#D09E50')
            g.beam(loc(.18,-1.66),loc(.18,-.02),.039,IRON,5)
            box(0,-.14,1.18,.25,.11,METAL)
            g.beam(loc(0,-1.88),loc(.58,-1.08),.053,METAL,5)
        else:
            box(-.08,-1.53,.36,.44,.93,IRON)
            box(.17,-1.58,.83,.41,.93,'#4D625F')
            box(.37,-1.56,.73,.065,.81,'#849791')
            box(.21,-1.07,.94,.55,.105,IRON)
            box(.42,-1.54,.33,.055,.14,'#DBB367')
            box(.09,-.59,.17,.21,1.48,METAL)
            g.beam(loc(.36,-1.07),loc(.36,-.05),.05,IRON,5)
            g.beam(loc(.07,-.96),loc(.58,-.02),.044,METAL,5)
        for k in range(4):
            h=-k*.35
            box(.36,h,.111,.67,.097,IRON)
            g.beam(loc(.61,h),loc(.84,h),.093,CERAMIC,6)
            g.beam(loc(.72,h),loc(.778,h),.14,'#73998E',6)

def build(g,debug=False):
    rng=Random(767)
    tree,mesh_faces=obstacles(g)
    nodes=[];spans=[];wires=[];count=0
    def blocked(a,b):
        v=b-a
        return tree.ray_cast(a,v,v.length)[0] is not None
    def pole(x,y,z,n):
        # 向下探测真实屋顶或街面，四角校核支脚，避开栏杆、棚顶边缘和广告牌。
        h=Vector((x,y,z))
        hit,normal,_,d=tree.ray_cast(h,-UP,14.75)
        if hit is None or d<4.25 or normal.z<.96:return
        for q in (X*.31,-X*.31,Y*.31,-Y*.31,n*.77):
            a=tree.ray_cast(h+q,-UP,d+.1)[0]
            if a is None or abs(a.z-hit.z)>.08:return
        if blocked(h-2.32*UP,h+.40*UP):return
        for dz in [.12,-.52,-1.22]:
            if blocked(h+dz*UP,h+dz*UP+n*1.25):return
        return Anchor(h+n*.8,n,hit.z-.04)
    def wall(p,direction,reach=53):
        # 第一个立面必须正对探测方向，底座和箱体覆盖范围也要有墙体支承。
        hit,n,face,dist=tree.ray_cast(p,direction,reach)
        if hit is None or face>=mesh_faces or dist<3 or n.dot(direction)>-.99:return
        # 配电箱及其瓷瓶不得挡住立体招牌，从正面保留可视净空。
        for _,label,pos,h,_,vertical,angle in g.signs:
            rel=hit-pos
            if abs(rel.z-.94)>.62*h*(len(label) if vertical else 1)+1.48:
                continue
            if abs(rel.x*cos(angle)+rel.y*sin(angle))>.62*h*(1 if vertical else len(label))+.76:
                continue
            if -.9 < rel.x*sin(angle)-rel.y*cos(angle) < 2.41:return
        tangent=direction.cross(UP)
        for h,t in [(-.09,.18),(-.11,-.18),(-1.25,.40),(-1.84,-.40),(-2.04,0)]:
            q,_,face,_=tree.ray_cast(p+UP*h+t*tangent,direction,dist+.30)
            if q is None or face>=mesh_faces or (q-(hit+UP*h+t*tangent)).length>.29:return
        if blocked(hit-direction*.42+UP*.23,hit-direction*.42-UP*2.12):return
        return Anchor(hit-direction*.80,-direction)
    def too_close(a):
        return any((a.p-q.p).length<3.5 for q in nodes if q is not a)
    def links(a,b,label):
        nonlocal count
        if not a or not b or a.links>=3 or b.links>=3 or too_close(a) or too_close(b):return False
        v=b.p-a.p;d=hypot(v.x,v.y)
        if d<5 or d>57 or abs(v.z)>d*.68:return False
        if min(a.p.x,b.p.x)<21 and max(a.p.x,b.p.x)>39 and min(a.p.y,b.p.y)<-15 and max(a.p.y,b.p.y)>-27 and min(a.p.z,b.p.z)<30:return False
        # 公园入口的雨棚上方留出净空，主管线改走巷侧，避开象滑梯。
        if min(a.p.y,b.p.y)<-78 and max(a.p.y,b.p.y)>-106 and min(a.p.z,b.p.z)<23:
            if min(a.p.x,b.p.x)<-4 and max(a.p.x,b.p.x)>-18:return False
        # 分支不可沿原有送电方向重叠，也不给桥头灯具设置过长的横跨。
        t=Vector((v.x/d,v.y/d,0))
        if any(t.dot(q)>.89 for q in a.paths) or any((-t).dot(q)>.89 for q in b.paths):return False
        tangent=v.cross(UP).normalized()
        if (a.n.dot(v)<-.35*d or b.n.dot(v)>.35*d):return False
        def path(k,sag,steps):
            def at(t):
                return a.p+v*t-UP*(.35*k+sag*(1+k*.16)*4*t*(1-t))
            return [at(i/steps) for i in range(steps+1)]
        def safe(points):
            # 检查线芯及线皮边界，整组都通过才在街道两端架线。
            for q in (Vector(),tangent*.08,tangent*-.08,UP*.08,-UP*.08):
                if any(blocked(p+q,r+q) for p,r in zip(points,points[1:])):return False
            return True
        def post_hit(a,b,n):
            u=b-a;u.z=0
            t=min(1,max(0,(n.stem-a).dot(u)/max(.001,u.length_squared)))
            p=a+(b-a)*t
            return n.bottom-.12<p.z<n.p.z+.46 and hypot(p.x-n.stem.x,p.y-n.stem.y)<.58
        if any(post_hit(p,q,n) for n in (a,b) if not n.links for p,q in spans):return False
        m=4 if not a.links and not b.links else 3
        sag=max(.49,d*rng.uniform(.066,.112))
        steps=max(6,ceil(d/2.85))
        for scale in (1,.5,.24):
            paths=[path(k,sag*scale,steps) for k in range(m)]
            if not all(safe(points) for points in paths):continue
            if any(post_hit(p,q,n) for n in nodes if n!=a and n!=b
                   and min(a.p.x,b.p.x)-1<n.stem.x<max(a.p.x,b.p.x)+1
                   and min(a.p.y,b.p.y)-1<n.stem.y<max(a.p.y,b.p.y)+1
                   for seq in (paths[0],paths[-1]) for p,q in zip(seq,seq[1:])):return False
            # 完整线皮与场景网格、此前独立架设的各档电缆再做一次精确相交校核。
            mesh=[tube(pts,(.046,.051,.045,.075)[k]) for k,pts in enumerate(paths)]
            vv=[];ff=[]
            for vs,fs in mesh:
                offset=len(vv)
                vv.extend(vs)
                ff.extend(tuple(i+offset for i in f) for f in fs)
            skin=BVHTree.FromPolygons(vv,ff)
            if tree.overlap(skin) or any(skin.overlap(other) for end1,end2,other in wires
                                      if a not in (end1,end2) and b not in (end1,end2)):continue
            wires.append((a,b,skin))
            a.paths.append(t);b.paths.append(-t)
            g.group('26 街区配电',label)
            for node in (a,b):
                if node.links==0:
                    node.draw(g);nodes.append(node)
                node.links+=1
            for k,points in enumerate(paths):
                g.face3(*mesh[k],WIRE if k!=3 else '#242327')
                if k in (0,m-1):spans.extend(zip(points,points[1:]))
            count+=1
            if debug:print('SPAN',label,tuple(round(t,1) for t in a.p),tuple(round(t,1) for t in b.p))
            return True
        return False

    def run(label,route,n):
        previous=None
        for x,y,z in route:
            for dx,dy,dz in [(0,0,0),(-.9,.72,.6),(1.2,.42,-.3),(.4,-1.35,.4),(-1,-.64,.7)]:
                node=pole(x+dx,y+dy,z+dz,n)
                if node and not too_close(node):
                    if not previous or links(previous,node,label):
                        previous=node
                        break
    # 分区干线按本地街面、站台、晒台和屋顶的实际标高规划，始终留出主路的视线。
    run('影院前路 · 快餐店', [(-27,-21,17),(-7,-13,15),(2,-10,17),(13,-21,18)],-Y)
    run('中街 · 影院门前', [(-94,-24,11),(-72,-25,11),(-44,-24,13),(-19,-25,14),(-5,-26,12),(13,-26.5,16)],-Y)
    run('中街 · 屋顶商铺', [(-60,-14,16),(-40,-21,17),(-27,-21,17),(-8,-12,14),(4,-10,16),(15,-21,21)],-Y)
    run('东街 · 医院', [(41,-19,12.5),(44,-17,9.8),(53,-19.5,14),(67,-25,20),(89,-24,23)],-Y)
    run('南街 · 纸品市场', [(-27,-84,25),(-17,-79,23),(-2,-81,14),(14,-87,12),(28,-88,13),(50,-87,14),(68,-90,10),(88,-92,11)],Y)
    run('南街 · 公园后坡', [(-85,-55,18),(-67,-55,20),(-45,-57,28),(-24,-60,41),(-4,-60,29),(14,-60,24),(33,-60,12),(51,-59,13),(73,-55,12),(93,-58,12)],Y)
    run('南岸 · 旧站', [(19,-132,15),(36,-136,14),(47,-138,-2),(58,-137,-19),(72,-135,-14),(88,-137,-16)],Y)
    run('南岸 · 百步梯',[(52,-116,2),(64,-115,11),(73,-113,11),(86,-112,10),(92,-118,-3)],-Y)
    run('北街 · 电报局',[(-93,21,11),(-70,21,10),(-50,20,10),(-32,20,13),(-18,21,14),(13,20,11),(29,20,10),(52,20,12)],Y)
    run('北街 · 厂前坡',[(-94,38,30),(-74,38,28),(-49,38,30),(-31,38,28),(-14,38,29),(4,38,29),(20,38,26),(43,38,28),(58,38,30),(79,37,29)],-Y)
    run('南外环 · 货运码头', [(-129,-201,-23),(-96,-199,-24),(-75,-201,-20),(-45,-199,-25),(-16,-199,-29),(15,-200,-23),(37,-199,-21)],-Y)
    # 从水泥杆分线到可见外墙的瓷瓶及配电箱。支线可朝侧街出挑，不能倒穿杆身。
    def spur(node):
        t=node.n.cross(UP)
        for direction in (node.n,t,-t):
            for dz in [0,-1.8,2.5,-3.1,.83]:
                target=wall(node.p+UP*dz,direction,38)
                if target and links(node,target,'分户进线'):return
    for a in list(nodes):
        if a.links<3:spur(a)
    # 在窄天井内搜索两侧实墙，各端分别立架，从屋檐间跨巷。
    def across(label,x,y,z,direction,spread=3.8,tries=13):
        normal=direction.cross(UP)
        for j in range(tries):
            p=Vector((x,y,z))
            if j:
                p+=normal*rng.uniform(-spread,spread)+UP*rng.uniform(-3.4,3.4)
            a=wall(p,direction)
            if a:
                b=wall(p+normal*rng.uniform(-4.4,4.4)+UP*rng.uniform(-3,3),-direction)
                if links(a,b,label):return
    for y,z0,lab in [(-40,20,'峡谷 · 江岸路'),(-40,-10,'江岸路 · 沿江铺面'),(29,29,'北街 · 邮电巷'),(29,58,'北街 · 工厂天井'),(-99,17,'南街 · 教工宿舍')]:
        for x in range(-94,103,22):across(lab,x,y,z0+rng.uniform(-7,7),Y,9,23)
    for z in [14,26,35]:
        for x,y in [(-17,-11),(-12,-77),(1,-20),(32,-21),(73,-16),(-65,-23),(67,-121)]:
            across('巷口接户箱',x,y,z,X)
    for x in [-103,102,-136,137]:
        for y in range(-136,120,42):across('山墙 · 边街',x,y,rng.uniform(27,84),X,12)
    for y in (-152,98,130):
        for x in range(-132,137,41):across('山墙 · 站前',x,y,rng.uniform(18,94),Y,16)
    for x in (-136,-66,30,126):
        for y in (-130,42,121):
            for z in (109,167,217):
                across('高区 · 公共配电',x,y,z,X,20)
                across('高区 · 公共配电',x,y,z,Y,20)
    print('GRID spans',count,'poles',sum(v.base is not None for v in nodes),'boxes',sum(v.base is None for v in nodes),'branches',sum(v.links>1 for v in nodes),flush=True)
