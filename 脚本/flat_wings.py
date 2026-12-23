"""同一户的前后窗和转角窗。窗框、透光面及隔墙按房间的实际轴线定位。"""
from random import Random
from side_furniture import furnish

STEP, SLAB, HEAD = 2.85, .10, 2.66
SILL, TOP, WALL = .685, 2.255, .16
FRAME = '#806E5D'
TRIM = '#B6AA91'
SHADE = ('#B69D85','#809B90','#988B92','#B8B194')
HOME = '33 住宅内景'


class Wall:
    """起点在外墙地坪线。沿墙、朝内、离地三个方向均以米计。"""

    def __init__(self,g,origin,inward):
        self.g,self.origin = g,origin
        self.inward = inward
        self.axis = (abs(inward[1]),abs(inward[0]))

    def p(self,u,v,z):
        x,y,h = self.origin
        return (x+self.axis[0]*u+self.inward[0]*v,
                y+self.axis[1]*u+self.inward[1]*v,h+z)

    def box(self,u,v,z,w,d,h,color):
        size = (w,d,h) if self.axis[0] else (d,w,h)
        self.g.box(self.p(u,v,z+h/2),size,color)

    def window(self,left,right,salt,trim=True):
        # 立梃外侧是跨窗的腰线，玻璃退入墙内。窗台长度服从该段窗洞。
        mid,w = (left+right)*.5,right-left
        height = TOP-SILL
        for u in (left+.028,right-.028):
            self.box(u,.059,SILL,.056,.15,height,FRAME)
        self.box(mid,.049,SILL,w,.17,.059,TRIM)
        self.box(mid,.049,TOP-.055,w,.17,.055,FRAME)
        self.box(mid,.023,TOP-.412,w,.092,.054,FRAME)
        if w>1.28:
            self.box(mid,.019,SILL+.05,.058,.104,height-.1,FRAME)
        self.box(mid,-.063,SILL-.067,w+.15,.282,.069,'#C2B59C')
        self.g.glaze([self.p(u,.062,h) for u,h in
                      ((left+.04,SILL+.032),(right-.04,SILL+.032),
                       (right-.04,TOP-.034),(left+.04,TOP-.034))])
        if trim and salt%3==1:
            # 只收小半扇布帘，端户仍可从正面、侧面看到同一组桌椅。
            span = min(.39,.156*w)
            for sign in (-1,1):
                verts=[]
                for k in range(7):
                    u = mid+sign*(w*.5-span*k/6)
                    for h in (SILL+.018,TOP+.048):
                        verts.append(self.p(u,.171+.024*(k%2),h))
                self.g.face3(verts,[(k,k+2,k+3,k+1) for k in range(0,12,2)],SHADE[salt%4])

    def exterior(self,start,end,spans,color):
        # 先砌窗台和过梁，再逐一砌窗间墙，绝不在整块实墙上额外贴玻璃。
        mid = (start+end)*.5
        self.box(mid,WALL/2,-SLAB,end-start,WALL,SILL+SLAB,color)
        self.box(mid,WALL/2,TOP,end-start,WALL,STEP-TOP-SLAB,color)
        edge=start
        for a,b,salt,trim in spans:
            assert edge<=a<b<=end
            if a>edge:
                self.box((a+edge)/2,WALL/2,SILL,a-edge,WALL,TOP-SILL,color)
            self.window(a,b,salt,trim)
            edge=b
        if edge<end:
            self.box((edge+end)/2,WALL/2,SILL,end-edge,WALL,TOP-SILL,color)

    def partition(self,start,end,v,paint,plaster,door=False):
        # 双面分色墙。房门置中，前方留出可通行的内廊。
        mid = (start+end)/2
        pieces = [(start,mid-.44),(mid+.44,end)] if door else [(start,end)]
        for a,b in pieces:
            self.box((a+b)/2,v,0,b-a,.105,1.04,paint)
            self.box((a+b)/2,v,1.04,b-a,.105,HEAD-1.04,plaster)
        if door:
            self.box(mid,v,2.04,.88,.105,HEAD-2.04,plaster)
            self.box(mid,v,2.014,.94,.134,.071,FRAME)
            for u in (-.434,.434):
                self.box(mid+u,v,0,.061,.136,2.021,FRAME)

    def room(self,start,end,depth,salt):
        mid = (start+end)/2
        on = salt%5 in (1,3)
        # 以窗面为家具摆放基准，避免把山墙上的窗误当成前窗。
        furnish(self.g,self.p(mid,0,0),self.inward,end-start,depth,salt,on)
        pos=self.p(mid,depth*.5,2.59)
        self.g.cyl(pos,.235,.136,('#FFE4AF*1.46' if on else '#DBD3BD'),10)
        if on:
            self.g.lamp(self.p(mid,depth*.5,2.486),
                        self.p(start+.015,0,-.005),self.p(end-.015,depth,HEAD),
                        45,True,.21)


# 廊桥和疏散梯的落点占用墙面。这些墙段留给出入口，不在桥梁端头装一扇窗。
# 记录临墙的层号、从南端量起的距离及半宽。西岸两座宿舍之间为贴合的共用墙。
LANDINGS = {
    ('东站上盖',1): [(4,5,7,1.17),(6,7,13,1.15)],
    ('东站上盖',-1): [(5,6,12,1.17)],
    ('站下街坊',-1): [(4,5,8.8,1.14)],
    ('车间宿舍',-1): [(4,6,7.5,1.25)],
    ('园东里家属楼',-1): [(4,5,10,1.54)],
    ('西岸宿舍南翼',1): [(4,6,8,1.53)],
    ('西岸宿舍南翼',-1): [(6,7,1.76,1.5)],
    ('西岸宿舍',1): [(12,14,23,1.56)],
    ('园东里家属楼',1): [(4,5,7,1.19)],
    ('护士家属院',-1): [(5,6,2.5,1.47)],
    ('护士家属院',1): [(5,5,16.78,.86),(8,8,5.78,.86),(9,9,16.78,.86),(10,10,5.78,.86)],
    ('邮工宿舍',-1): [(4,6,3,1.4),(13,15,11,1.4)],
    ('西岸宿舍',-1): [(14,14,26.69,1.8)],
    ('邮工宿舍',1): [(8,10,8,1.5),(15,16,6,2.6)],
}


def build(g,name,floor,x,y0,z,w,d,c,style,bays,rear,seed,plaster,paint):
    rng=Random(seed+8912)
    left,pitch=x-w/2,w/bays
    hub=rear+1.56
    # 短楼在横廊后直接排北屋。深进深楼从中间引一条走道到北端，两侧各排一列房间。
    rows=max(0,round((d-hub-4.1)/3.76))
    step=(d-hub)/(rows+1)
    north=d-step
    depth=w/2-.69
    back=Wall(g,(left,y0+d,z),(0,-1))
    title=f'{name} · {floor:02}层'
    original=g.cur
    try:
        windows=[]
        for i in range(bays):
            a,b=i*pitch,(i+1)*pitch
            salt=rng.randrange(65536)
            half=pitch*(.391 if style==1 else .352)
            if name!='西岸宿舍南翼':
                windows.append(((a+b)/2-half,(a+b)/2+half,salt,True))
            back.partition(a,b,step,paint,plaster,True)
            if i:
                across=Wall(g,(left+a,y0+north,z),(1,0))
                across.partition(.051,step-WALL,0,paint,plaster)
            g.group(HOME,f'{title}北屋{i+1:02}')
            back.room(a,b,step,salt)
            g.group(*original)
        g.group(HOME,title+'外窗')
        back.exterior(0,w,windows,c)
        g.group(*original)
        for side in (-1,1):
            wing=Wall(g,(x+side*w/2,y0,z),(-side,0))
            spans=[]
            blocked=[(u-r,u+r) for low,high,u,r in LANDINGS.get((name,side),()) if low<=floor<=high]
            def opening(start,end,trim):
                pieces=[(start,end)]
                for lo,hi in blocked:
                    pieces=[(a,b) for i,j in pieces for a,b in ((i,min(j,lo)),(max(i,hi),j)) if b-a>.98]
                for a,b in pieces:
                    mid=(a+b)/2
                    half=min(1.54,(b-a)*(.39 if style==1 else .346))
                    spans.append((mid-half,mid+half,rng.randrange(65536),trim))
            opening(WALL,rear,False)
            opening(rear+.09,hub-.045,False)
            for i in range(rows):
                a,b=hub+step*i,hub+step*(i+1)
                opening(a,b,True)
                wing.partition(a,b,depth,paint,plaster,True)
                cross=Wall(g,(x+side*w/2,y0+a,z),(0,1))
                s=-1 if side>0 else 1
                cross.partition(min(s*WALL,s*depth),max(s*WALL,s*depth),0,paint,plaster)
                g.group(HOME,f"{title}{'东' if side>0 else '西'}厢{i+1:02}")
                wing.room(a,b,depth,rng.randrange(65536))
                g.group(*original)
            opening(north,d-WALL,True)
            g.group(HOME,title+'外窗')
            wing.exterior(WALL,d-WALL,spans,c)
            g.group(*original)
    finally:
        g.group(*original)
