"""中街海拔记为零，谷底在下方九十六米。每组平台下面都有自己的街廊和楼体。"""
from math import sin, cos, tau, pi
from random import Random
from routes import walk, stairs, portal, rail
FLOOR=-96
limestone='#CABEA6'; plaster='#B1A691'; blue='#507779'; gray='#94948A'
jade='#86A297'; pink='#B9867A'; brick='#904435'; oxide='#783E32'; iron='#464443'
gold='#F0BD81*1.15'; sun='#FFDB9A*1.7'; cold='#ABDEDA*1.05'
walls=[limestone, '#BFB7AA', '#A7ABA3','#C8B193','#A9A69F','#B99B89','#88A198','#A69588']
panes=['#3A494E','#445658','#374449','#526064','#5A6661','#3E4849','#62594C']

def build(g):
    import civil,annex
    rng=Random(303)
    line=g.beam
    def part(n,name):
        g.group(n,name)
    def mass(x,y,z,w,d,h,c):
        g.box((x,y,z+h/2),(w,d,h),c)
    def panel(x,y,z,w,h,c,side=0):
        u=(1,0,-1,0)[side];v=(0,1,0,-1)[side]
        g.poly([(x+u*i,y+v*i,z+k) for i,k in [(-w*.5,0),(w*.5,0),(w*.5,h),(-w*.5,h)]],c)
    def sign(text,x,y,z,w,h,bg,fg=limestone,vertical=False,side=0):
        g.box((x,y,z),(w,.52,h) if not side%2 else (.52,w,h),bg)
        n=(0,1,0,-1)[side];m=(-1,0,1,0)[side]
        g.text(text,(x+n*.29,y+m*.29,z),min(.79*h,.87*w/len(text)) if not vertical else min(.82*w,.87*h/len(text)),fg,vertical,side*pi/2)
        for k in [-1,1]:
            g.box((x+n*.27,y+m*.27,z+k*(h*.5-.12)),(w,.11,.14) if not side%2 else (.11,w,.14),fg)
    def face(x,y,z,w,d,h,col,style,side=0,quality=1):
        # 立面以带窗、外廊、预制墙竖肋和封阳台分段，楼板按约三米一个标高。
        u=(1,0,-1,0)[side];v=(0,1,0,-1)[side]
        span,depth=(w,d) if not side%2 else (d,w)
        def at(a,b,height):
            return (x+u*a+v*(depth/2+b),y+v*a-u*(depth/2+b),z+height)
        def box(a,b,height,width,thick,high,clr):
            px,py,pz=at(a,b,height)
            mass(px,py,pz,width if not side%2 else thick,thick if not side%2 else width,high,clr)
        def band(a,b,height,width,high,clr):
            px,py,pz=at(a,b,height)
            panel(px,py,pz,width,high,clr,side)
        f=max(1,round(h/3.04));step=h/f
        n=max(2,int((span-1)/3.54));pitch=(span-.87)/n
        rhythm=rng.randrange(4)
        trim=rng.choice([limestone,gray,blue,'#8D735F','#70564A'])
        if quality and style in [1,3,4]:
            for i in range(0,n+1,2 if style!=4 else 1):
                box((i-n*.5)*pitch,.17,0,.27,.4,h,limestone if style!=1 else col)
        for k in range(f):
            level=k*step
            if style in (0,2) or quality==0 and k%3:
                band(0,.045,level+.68,span-.96,step*.59,panes[(rhythm+k)%len(panes)])
                if quality:
                    for i in range(1,n):
                        band((i-n*.5)*pitch,.092,level+.6,.21 if style==2 else .47,step*.68,col)
                    if k%5==rhythm:
                        band((rng.randrange(n)+.5-n*.5)*pitch,.122,level+1.27,pitch*.65,.85,rng.choice([gold,cold]))
                if (quality or k%4==0) and style==2:
                    box(0,.29,level,span+.13,.71,.59,trim if k%5==0 else col)
            else:
                for i in range(n):
                    a=(i+.5-n/2)*pitch
                    c=rng.choice(panes) if rng.random()>.033 else rng.choice([gold,cold])
                    band(a,.061,level+.72,pitch*.72,step*.57,c)
                    if quality==2 or (quality and (k+rhythm)%3==1):
                        band(a,.093,level+.71,.09,step*.60,trim)
                    if quality==2 and i%3==0:
                        band(a,.1,level+1.92,pitch*.73,.088,trim)
            if quality and (k+rhythm)%7==2:
                box(0,.2,level-.04,span+.5,.43,.32,trim)
            if quality and style in (1,3) and level>=2:
                a=(((rhythm%n)+.5)-n/2)*pitch
                box(a,.53,level,pitch,1.11,.85,trim if k%4==0 else col)
                box(a,.46,level+.84,pitch-.18,1.04,step-.88,rng.choice(panes))
                if k%5==2:
                    box(a,.91,level+step-.18,pitch+.32,1.69,.14,blue)
                if quality==2:
                    for s in [-1,0,1]:
                        band(a+s*pitch*.26,1,level+.84,.09,step-.88,limestone)
            if quality==2 and k%3==1:
                box(pitch*(n*.5-.54),.36,level+.51,1.18,.68,.85,limestone)
                band(pitch*(n*.5-.54),.72,level+.58,.65,.63,'#65615A')
        if style==4 and quality:
            box(.27*span,.35,0,2.85,.97,h,trim)
            for k in range(1,f,2):
                line(at(.27*span,.87,step*(k+.55)),at(.27*span,.98,step*(k+.55)),1.04,limestone,12)
                line(at(.27*span,.98,step*(k+.55)),at(.27*span,1.04,step*(k+.55)),.84,iron,12)

    def shaft(x,y,z,w,d,end,c,s=0,q=1,front=0):
        mass(x,y,z,w,d,end-z,c)
        for k in range(4):
            quality=q if k==front else (q-1 if k==(front+2)%4 else min(q,1))
            face(x,y,z,w,d,end-z,c,(s+(k%2))%5,k,max(0,quality))
        mass(x,y,end-.27,w+.52,d+.52,.35,limestone)
    def cap(x,y,top,w,d,j):
        # 屋面三种不同的剪影，结构材料维持旧厂区的尺度。
        if j%4==0:
            r=min(w,d)*.28
            for i in range(5):
                a=i*tau/5
                g.cyl((x+r*.77*cos(a),y+r*.77*sin(a),top+3.25),.38,6.8,plaster,7)
            for dz,rr,h,c in [(6,r+.34,.76,limestone),(6.7,r,4.4,gray),(11.1,r+.14,.27,limestone)]:
                g.cyl((x,y,top+dz+h*.5),rr,h,c,16)
        elif j%4==1:
            mass(x,y,top,w*.62,d*.72,4,plaster)
            mass(x,y,top+4,w*.73,d*.79,1,iron)
            mass(x,y,top+5,w*.49,d*.55,2.61,limestone)
            for k in [-1,1]:
                line((x+w*.28*k,y,top+5),(x+w*.28*k,y,top+14),.14,oxide,5)
                line((x+w*.28*k-1.6,y,top+12),(x+w*.28*k+1.6,y,top+12),.12,oxide,5)
        elif j%4==2:
            for k in [-1,1]:
                g.extrude([(x-w*.55,y+k*d*.55,top+.3),(x+w*.55,y+k*d*.55,top+.3),(x+w*.55,y,top+4.4),(x-w*.55,y,top+4.4)],(0,0,.32),blue if j%3 else oxide)
            g.extrude([(x-w*.5,y-d*.5,top),(x-w*.5,y,top+4.4),(x-w*.5,y+d*.5,top)],(w,0,0),plaster)
        else:
            for i in [-1,1]:
                mass(x+i*w*.27,y,top,.38*w,d*.65,3.66,gray)
                mass(x+i*w*.27,y,top+3.66,.4*w,d*.73,.42,brick)
    def tower(name,x,y,w,d,z,top,j,front=0,q=1,terrace=False):
        part('21 山城高层',name)
        h=top-z
        # 住宅、商铺和厂楼以横向大平台做转换，顶部重新分成窄楼。
        c=walls[j%8]
        mid=z+h*(.45+.088*(j%3))
        shaft(x,y,z,w,d,mid,c,j%5,max(0,q-1) if z<0 else q,front)
        mass(x,y,mid,w+2.2,d+2.2,1.06,limestone)
        for s in (-1,1):
            mass(x+s*w*.44,y,mid+.8,1.67,d-.9,4.23,plaster)
        mass(x,y,mid+1,w*.75,d*.83,3.68,iron)
        mass(x,y,mid+4.46,w+1,d+1,.87,teal if j%2 else plaster)
        if j%3==1 and w>=19:
            for i,s in enumerate([-1,1]):
                xx=x+w*.24*s
                hh=top-(.55 if terrace else (j%4+1)*3*i)
                shaft(xx,y+.6*s,mid+5.3,w*.46,d-.9,hh,walls[(j+i+2)%8],(j+i+2)%5,q,front)
                if not terrace:cap(xx,y,hh,w*.45,d-.95,j+i)
        else:
            wid=w*(.93 if j%2 else .84)
            xx=x+(w-wid)*(.41 if j%2 else -.42)
            shaft(xx,y,mid+5.3,wid,d*.92,top-(.6 if terrace else 0),walls[(j+3)%8],(j+3)%5,q,front)
            if not terrace:cap(xx,y,top,wid,d*.92,j)
        if terrace:
            mass(x,y,top-.85,w+.58,d+.61,.85,limestone)
            # 转换层两侧的电梯井，露出接上的上层街区。
            if j%4!=2:
                sx=-1 if x>70 else 1
                side=1 if sx>0 else 3
                cx=x+sx*(w*.5-.53)
                cy=y+d*(.23 if j%2 else -.25)
                col=[blue,brick,gray,pink][j%4]
                mass(cx,cy,mid+1.01,3.55,5.6,top-mid-1.04,col)
                for k in range(int((top-mid-4)/4.75)):
                    panel(cx+sx*1.81,cy,mid+3+k*4.75,3.67,2.55,panes[k%6],side)
                for s in (-1,1):
                    mass(cx+sx*1.8,cy+s*2.46,mid+1.1,.52,.68,top-mid-1.14,plaster)
        return mid+1.06
    teal='#49756D'
    # 楼板下露出几何窗井、下层住宅、沿街阳台和错开的柱跨，不铺连续底板。
    def ledge(label,a,b,c,d,z,step=23):
        part('20 下城支承街坊',label)
        x=(a+b)/2;y=(c+d)/2;w=b-a;h=d-c
        mass(x,y,z-1.28,w,h,1.28,plaster)
        mass(x,y,z-1.9,w-.6,h-.6,.69,iron)
        count=max(1,round(w/step))
        depth=max(1,round(h/26))
        for i in range(count):
            left=a+i*w/count;right=a+(i+1)*w/count
            width=right-left-rng.uniform(2.9,5.2)
            cx=(left+right)*.5
            for j in range(depth):
                cy=c+h/depth*(j+.5)
                dep=h/depth-rng.uniform(2.7,5.3)
                col=rng.choice(walls)
                cut=-56+rng.randrange(-2,4)*3
                mass(cx,cy,FLOOR,width,dep,z-1.75-FLOOR,col)
                for s in range(4):
                    if (s==0 and j==0) or (s==1 and i==count-1) or (s==2 and j==depth-1) or (s==3 and i==0):
                        face(cx,cy,FLOOR,width,dep,z-1.94-FLOOR,col,(i+2*j+s+1)%5,s,1 if s%2==0 else 0)
                for deck in [cut,z-15.34]:
                    mass(cx,cy,deck-.7,width+2.64,dep+2.1,.74,limestone)
                for side in [-1,1]:
                    for k in [-1,1]:
                        p=(cx+k*width*.38,cy+side*dep*.5,z-8.4)
                        line(p,(p[0],p[1]+side*2.2,z-1.85),.63,gray,5)
            # 在部分楼面下布置挑廊与端头楼梯间。
            if i%2==1 or count==1:
                mass(cx,c-.32,z-31,5.7,4,27.8,gray)
                for k in range(8):panel(cx,c-2.35,z-29+3.2*k,4.8,1.61,panes[k%6])
                mass(cx,c-.33,z-3.25,6,4.67,.43,limestone)
    part('20 下城支承街坊','江岸底街')
    mass(1,-17,FLOOR-3,338,337,3,'#67635B')
    ledge('工人文化宫和影院',-101,-1,-27.2,22,0)
    ledge('医院与站厅',-1,55,-27.2,22,0)
    ledge('游乐宫的老百货楼',56,100,-26.9,20,11.4)
    ledge('子弟校与教工宿舍',-100,-34,-94,-54,8.55)
    ledge('南街小商品市场',-32,11.77,-94,-53.3,0)
    ledge('百货大厦和车站',11.77,100,-94,-53.3,0)
    ledge('动力厂附属仓库',-100,-32,37,94,17.1)
    ledge('邮电局与车站台基',-31,100,36.15,94,17.1)
    def balcony(x,y,z,width,d):
        mass(x,y,z-.63,width,d,.67,limestone)
        for a in [-1,1]:
            rail(g,(x-width*.49,y+a*(d/2-.13),z),(x+width*.49,y+a*(d/2-.13),z))
    def arcade(x,y,z,w,facing=0):
        part('22 架空生活街','摊档 '+str((x,y,z)))
        s=-1 if facing==0 else 1
        mass(x,y,z-.57,w+1.7,5,.64,plaster)
        paint=rng.choice([jade,plaster,pink])
        n=round(w/3.77)
        for k in range(n):
            xx=x+w*((k+.5)/n-.5);h=rng.choice([teal,oxide,blue])
            rng.choice(panes)
            civil.booth(g,xx,y-s*.75,z,w/n,3.4,3.22,paint,s,k)
            panel(xx,y+s*1.02,z+2.04,w/n-.3,.15,gold,facing)
            mass(xx,y+s*1.86,z+2.53,w/n,2.16,.34,h)
            mass(xx,y+s*2.89,z+2.1,w/n-.13,.58,.56,h)
            for j in [-1,1]:line((xx+j*w/n*.47,y+s*1.87,z-.53),(xx+j*w/n*.47,y-s*2.31,z-4),.24,iron,5)
    for x,w,z in [(-85,24,-14),(-51,17,-15),(-15,21,-14),(14,23,-12),(48,13,-16),(88,18,-11)]:
        arcade(x,-27.1,z,w)
    for x,w,z in [(-76,28,-16),(-28,19,-21),(22,29,-18),(66,19,-12)]:
        arcade(x,-53.1,z,w,2)
    for x in [-83,-34,0,51,82]:
        walk(g,'下城横巷 '+str(x),[(x-4,-58,-48),(x,-40,-48),(x+2,-22,-48)],3.6,'truss')
    for x in [-89,-53,-20,10,33,68,91]:
        walk(g,'机电管廊 '+str(x),[(x,16,-32),(x+3,42,-32)],2.8,'truss')
    part('20 下城支承街坊','公交总站与山坡街')
    walk(g,'南站通往广播台市场',[(74,-93.8,0),(74,-103.25,0)],4.2,'open',1)
    # 沿临崖一侧分段收住露台，保留天桥与梯道豁口。
    for a,b,y,z in [(-100,55,-27,0),(56,99,-26.65,11.4),(-100,-34,-54.2,8.55),(-32,99,-53.53,0),(-99,54,21.83,0),(-100,99,37.16,17.1),(-32,70,-93.8,0),(77,99,-93.8,0)]:
        for k in range(int((b-a)/6)):
            x=a+3+k*6
            if y==-27 and abs(x+38)<4.2: continue
            mass(x,y,z,5.89,.28,.53,plaster)
            line((x-2.93,y,z+1.06),(x+2.93,y,z+1.06),.062,iron,5)
            for dx in [-2.7,0,2.7]:mass(x+dx,y,z,.09,.12,1.06,iron)
    # 街心楼梯直通桥下一层，再转往街市。两端以平台分开。
    stairs(g,'旧码头石阶一',(-38,-27,0),(-38,-46,-10),3.6)
    walk(g,'观景台转折',[(-38,-46,-10),(-38,-49,-10),(-34,-49,-10)],3.61)
    stairs(g,'旧码头石阶二',(-34,-49,-10),(-12,-49,-21),3.58)
    walk(g,'茶摊露台',[(-12,-49,-21),(-12,-53.73,-21),(-19.2,-53.73,-21)],3.58)
    for x,y,z in [(-38,-48,-10),(-12,-49,-21)]:
        mass(x,y,FLOOR,1.28,1.28,z-FLOOR-.42,gray)
    # 两端借用原有楼群落脚。内侧天井上方保留看得见天空的豁口。
    part('22 架空生活街','深巷与高架的桥座')
    for x,y,z in [(-64,-48,15.75),(-64,-32,10.7),(80,-46,9),(85.6,-35,15.6)]:
        mass(x,y,FLOOR,1.06,1.06,z-FLOOR-.39,plaster)
        for dx in [-1.35,1.35]:
            line((x,y,z-3.6),(x+dx,y,z-.41),.2,oxide,6)
    # 南街两边都有向下延展的街面，近处可见沿崖的廊铺、高架下的便道和架管。
    for i,(a,b,y,z,facing,label) in enumerate([
            (-90,-67,-28,-14,0,'南岸粮店'),(-60,-42,-28,-15,0,'五金交电'),
            (-24,-5,-28,-14,0,'老码头'),(1,27,-28,-12,0,'山城茶社'),
            (41,55,-28,-16,0,'中西药房'),(77,98,-28,-11,0,'渡口旅社'),
            (-90,-62,-52,-16,2,'副食品'),(-38,-14,-52,-21,2,'新华茶馆'),
            (6,38,-52,-18,2,'第四食堂'),(54,77,-52,-12,2,'理发')]):
        part('22 架空生活街','下街 '+label)
        m=(a+b)*.5; s=-1 if facing==0 else 1
        mass(m,y+s*1.32,z-.57,b-a+1,5.4,.58,plaster)
        rail(g,(a,y+s*3.91,z),(b,y+s*3.91,z))
        for x in (a+1,b-1):
            line((x,y+s*3.6,z-.54),(x,y-s*4.7,z-6.8),.26,iron,5)
        # 横匾固定在雨篷上缘，避开过巷桁架。
        mx=m+(-5.3 if i==0 else 4.1 if i==6 else 0)
        for k in (-1,1):mass(mx+k*1.35,y+s*1.55,z+2.8,.13,.18,1.16,iron)
        sign(label,mx,y+s*1.71,z+3.78,min(len(label)*1.54,b-a-2),1.59,[brick,teal,blue][i%3],gold,False,facing)
        if i in [0,3,6,8]:
            # 垂直老灯箱突出于街沿，沿峡谷双向可见。
            for h in [z+7.57,z+14.5]:line((a+3,y-s*3,h),(a+3,y+s*5.13,h),.13,oxide,6)
            name=['旅社','供销社','照相','录像厅'][[0,3,6,8].index(i)]
            sign(name,a+3,y+s*3.75,z+11,3,8.12,[teal,brick,blue][i%3],sun,True,1)
            g.text(name,(a+2.71,y+s*3.75,z+11),2.29,gold,True,-pi/2)
    for x0,x1,y,z in [(-79,-59,-31,-14),(-42,-23,-30.7,-15),(26,42,-30.7,-12),(54,80,-30.7,-16)]:
        walk(g,'廊铺前街'+str(x0),[(x0,y,z),(x1,y,z-1 if x0==-79 else z+1 if x0<0 else z-4 if x0==26 else z+5)],2.32,'open')
    for x,y,z,x2,y2,z2 in [(-79,-29,-14,-75,-52,-16),(-11,-29,-14,-14.6,-51,-21),(32,-52,-18,39,-30,-16),(79,-30,-11,73,-52,-12)]:
        walk(g,'下街过巷 '+str(x),[(x,y,z),(x2,y2,z2)],2.43,'truss')
    part('22 架空生活街','架空暖水管')
    for y,z,c in [(-33,-20,oxide),(-32,-20,plaster),(-49,-25,iron)]:
        for x in range(-110,110,11):
            line((x,y,z),(x+11,y,z),.35,c,8)
            line((x,y,z-.44),(x,y+(9 if y>-40 else -9),z-.44),.19,iron,6)
    # 角楼和边沿高层。背坡从更高的二次屋顶长出，南面错落留出日照缝。
    for i,(x,y,w,d,h) in enumerate([
        (-150,-99,27,26,53),(-121,-116,21,41,83),(-127,-70,25,30,41),
        (-152,-49,21,37,92),(-117,-36,23,31,62),(-125,-3,28,24,115),
        (-151,16,18,45,77),(-117,29,20,29,92),(-137,61,38,24,131),
        (-117,88,24,21,106),(-152,99,20,42,78),
        (121,-122,33,35,93),(151,-106,20,31,67),(115,-85,23,28,137),
        (142,-62,23,42,84),(117,-40,24,35,123),(153,-18,23,30,151),
        (119,-4,28,25,76),(135,25,29,22,146),(116,55,21,29,97),
        (151,57,23,37,112),(126,91,34,28,143),
        (-116,122,35,29,124),(-82,118,26,24,104),(-47,115,31,22,147),
        (-15,113,24,20,89),(14,115,26,32,134),(43,113,20,23,116),
        (72,111,28,23,150),(99,121,18,27,86),
        (-63,141,29,14,129),(-28,140,34,15,113),(46,139,37,17,152),
        (-88,-115,29,26,78),(-58,-114,19,21,43),(-31,-124,24,20,62),
        (-78,-139,37,15,38),(-5,-125,21,37,49),
        (4,-168,32,26,67),(32,-166,20,24,56),(58,-169,26,30,31),
        (85,-167,21,27,62),(113,-165,31,28,38),(145,-153,20,45,77),
        (-150,-147,29,43,33),(-115,-159,27,26,55),(-62,-166,66,27,12),
        (-22,-164,14,24,29)]):
        # 33 座旧楼合并为七处台地，南面另外三座托起客运楼。
        deck=next((height for start,end,height in [
            (0,3,96),(3,8,119),(8,11,130),(11,14,108),(14,18,144),(18,22,118),
            (22,33,126),(41,44,64)] if start<=i<end),None)
        if deck is not None:h=deck
        tower('上城 · %02d'%(i+1),x,y,w,d,FLOOR,h,i+13,2 if y<-150 else 1 if x<-100 else 3 if x>100 else 0,
              2 if i in [4,5,7,13,15,17,24,26,33,34] else 1,deck is not None)
    # 南站和工厂背面沿地块切口收边，上层仍可透过建筑看见不同标高的街景。
    for i,(x,y,w,d,h) in enumerate([(-3,-102,18,8,-9),(-22,-103,16,9,-30),
            (-52,-137,16,15,8),(9,-112,6,20,17),(101,-113,4,24,16),
            (55,-150,82,5,-27),(-126,-145,26,12,15),(-105,4,6,25,49),
            (111,19,14,17,54),(102.5,64,4.6,26,8),(-89,101,18,10,51),
            (72,-165,5.5,17,18),(43.5,-166,2.9,15,22),(98.2,-164,6.1,18,30),
            (125,-145,23,6,12),(-133.3,-167,6.5,21,19),(-98,-157,6,10,7),
            (147,32,13,12,53),(144,6,11,15,35),(-153,-13,13,27,35),
            (-150,44,17,8,82),(-132,43,12,8,66),(125,42,11,9,72),
            (-165,64,5,64,33),(165,-26,6,72,78)]):
        part('20 下城支承街坊','外沿配楼 '+str(i))
        shaft(x,y,FLOOR,w,d,h,walls[i%8],i%5,1)
    # 中街上空的另一座城。先在原屋面架斜撑和转换层，再长出偏心塔身。
    def air(name,x,y,z,w,d,h,i):
        part('24 空中街坊',name+' · 转换层')
        for sx in [-1,1]:
            for sy in [-1,1]:
                xx=x+w*.31*sx;yy=y+d*.32*sy
                mass(xx,yy,z-.21,1.37,1.54,6.6,plaster)
                line((xx,yy,z+.56),(xx+sx*w*.15,yy+sy*d*.15,z+5.47),.77,limestone,5)
        mass(x,y,z,4.72,5.1,6,gray)
        mass(x,y,z+5.27,w+1,d+1,1.03,iron)
        mass(x,y,z+6.27,w+2,d+2,.77,limestone)
        if name in ('山城招待所北馆','岭头职工夜校','青年工人文化站','百货上盖仓库','住院部上层街坊','影院后座飞楼'):
            mid=(z+7+h)*.5
            annex.tower(g,name,x,y,z+7,w,d,mid-z-7,walls[i%8],style=i%3)
            mass(x,y,mid,w+1.7,d+1.5,1,limestone)
            annex.tower(g,name+'上层',x+.03*w,y,mid+1,w*.89,d*.91,h-mid-1,walls[(i+3)%8],style=(i+1)%3)
            cap(x+.03*w,y,h,w*.89,d*.91,i)
        else:
            tower(name,x,y,w,d,z+7,h,i,0,2)
    air('一号宿舍上街',-92.4,5,43.12,15,23,91,9)
    air('山城招待所北馆',-76,11,51.67,16,19,112,15)
    air('纺织厂女子公寓',-49,86.8,51.75,26,13,111,8)
    air('岭头职工夜校',-14,83,74.47,27,16,128,5)
    air('疗养新村',62,84,74.47,22,16,115,6)
    air('总机房工人村',6.5,47,77.32,13,17,133,11)
    air('医工新村',39,50,68.77,15,20,111,9)
    air('东站上盖第二街',22,11.5,53.14,17,20,107,16)
    air('住院部上层街坊',42,11,45.97,18,17,93,12)
    air('正街东楼',-31.8,-10,20.32,10.8,12,64,18)
    air('影院后座飞楼',4.7,16.5,37.42,10.8,9.1,79,10)
    air('游艺新村',90.6,11.9,45.87,14,12,109,6)
    air('青年工人文化站',-23.5,-60.75,30.32,12,7.2,65,6)
    air('旧水产公司职工楼',6,-75,28.87,12,16,80,13)
    air('百货上盖仓库',29,-68,26.47,19,12.5,76,7)
    # 从屋顶间的钢连廊拐入高空平台。
    for i,(x,y,z,x2,y2,z2) in enumerate([
        (-112,30,64,-77,18,64),(-87,9,72,-82,10,72),(-98.87,17.69,38,-116,22,38),
        (-75,20,83,-76,108,83),(-38,86,91,-27,85,91),(-46,92,72,-45,106,72),
        (-12,91,106,5,104,106),(6,54,93,-9,77,93),(12,46,86,33,45,86),
        (22,21,73,10,39,73),(29,10,66,35,10,66),(29,16,81,35,16,81),
        (10,15,58,15,15,58),(41,19,79,40,41,79),
        (51,10,56,85,10,56),(92,16,71,123,26,71),(42,56,72,56,78,72),
        (73,86,93,113,92,93),(84,83,48,111,87,48),(118,-26,65,119,-13,65),
        (106,-34,45,94,-15,23),(-122,-99,33,-124,-85,33),
        (-24,-57.6,45,-30,-15.6,45),(11,-74,38,21,-71,38),(9,-68,54,16.73,5.1,54),
        (28,-74,20,31,-107.4,20),(110,-90,26,120,-108,26),
        (-60,-108,23,-77,-113,23),(-51,-116,27,-41,-120,27),(-92,-103,26,-90,-91,26),
        (-115,-112,38,-99,-114,38),(-113,-31,16,-99.32,-19.41,16),
        (81,-160,16,66,-162,16),(35,-161,38,32,-127,38),
        (55,-158,-16,44,-138,-16),(90,-161,29,117,-134,29),
        (-30,-126,33,-10,-117,33)]):
        if i in [14,20,22,29]:continue
        count=max(1,int(((x2-x)**2+(y2-y)**2)**.5/7))
        pts=[(x+(x2-x)*j/count,y+(y2-y)*j/count,z+(z2-z)*j/count) for j in range(count+1)]
        # 斜桥在最后一跨转正，横断面完整贴合宿舍山墙。
        if i==2:
            pts[:1]=[(-98.9,17.69,38),(-101.2,17.69,38)]
        if i==31:
            pts[-1:]=[(-101.2,-19.24,16),(-98.5,-19.24,16)]
        walk(g,'上城廊桥 %02d'%(i+1),pts,3.48 if i%3==0 else 2.83,'glass' if i%3==1 else 'truss')
        if count>=5:
            for s in [-1,1]:
                dx=x2-x;dy=y2-y;D=(dx*dx+dy*dy)**.5
                a1=x+s*dy/D*1.41;b1=y-s*dx/D*1.41
                for k in range(count):
                    a=a1+dx*k/count;b=b1+dy*k/count
                    line((a,b,z-.45),(a+dx/count,b+dy/count,z-3.25),.18,iron,5)
                    line((a,b,z-3.25),(a+dx/count,b+dy/count,z-.45),.18,iron,5)
                line((a1,b1,z-3.25),(a1+dx,b1+dy,z-3.25),.25,iron,5)
    # 架在高层之间的车站大平台，顶上再造一条有铺面的小街。
    for x0,x1,y,z in [(-80,-39,87,71),(9,38,47,82),(47,92,10,56),(-131,-75,10,61),(110,147,-27,64)]:
        part('24 空中街坊','空中集市 '+str((x0,y)))
        if x0==-80:
            for dy in [-3,3]:mass(-80,y+dy,57,1.5,1.5,14,gray)
        w=x1-x0;mid=(x1+x0)/2
        mass(mid,y,z-1.23,w,9.6,1.28,limestone)
        for s in [-1,1]:
            yy=y+s*4.21
            mass(mid,yy,z-3.9,w,.45,.54,iron)
            for k in range(0,w-3,4):
                a=x0+k
                line((a,yy,z-3.61),(a+4,yy,z-.78),.17,oxide,5)
                line((a,yy,z-.78),(a+4,yy,z-3.61),.17,iron,5)
            rail(g,(x0,yy,z),(x1,yy,z))
        arcade(mid,y+.44,z+.55,w*.58)
        part('24 空中街坊','旧放映厅 '+str(x0))
        role={-80:'食堂',9:'教室',47:'门诊',-131:'浴室',110:'办事'}[x0]
        civil.levels(g,'架空集市'+str(x0),mid,y+1.28,z+3.77,w*.53,4.6,2,plaster,role,1,3.415)
        # 连体楼覆盖旧放映厅一角，横匾安在外露的开间内。
        label,cx,width={
            -80:('大众食堂',-67.19,6.85),9:('工人夜校',mid,11),
            47:('第二门诊部',mid,11),-131:('新村理发室',-107.85,9.89),
            110:('钟表修理',134.83,8.1)
        }[x0]
        sign(label,cx,y-1.56,z+9.1,width,2.75,brick)
    part('24 空中街坊','高层路牌')
    for text,x,y,z,bg in [('电讯器材',1.55,36.25,104,teal),('第二招待所',-76,-1.66,88,brick),('钟表修理',-32.88,-29.82,44,blue),('纺织厂',-54,78.8,94,brick),('工人夜大',-18,74,107,teal),('少年艺术团',-23,-66.51,53,brick),('天台浴室',37,.02,72,teal),('东风照相',92,3.76,75,blue)]:
        sign(text,x,y,z,3.4,3.54*len(text),bg,limestone,True)
        for dz in [-4,4]:mass(x,y+1.7,z+dz,.22,3.4,.24,iron)
    # 面向南坡的外沿也有街道。两座货站之间架盘山公路，桥下分三级跌落到谷底。
    part('25 南外环','坡脚')
    mass(1,-202,FLOOR-3,338,33,3,'#67635B')
    for j,(x,w,y,d,z,c) in enumerate([
            (-151,26,-188,33,-14,pink),(-122,24,-188,23,-27,gray),
            (-97,21,-191,15,-36,plaster),(-74,24,-187,17,-19,brick),
            (-49,20,-188,14,-4,jade),(-18,36,-191,22,-39,limestone),
            (8,12,-193,19,-9,gray),(35,28,-190,18,-29,pink),
            (63,21,-193,15,-36,plaster),(82,14,-189,13,-14,jade),
            (114,34,-189,17,-24,blue),(151,28,-188,36,3,limestone)]):
        part('25 南外环','山脚里 '+str(j+1))
        shaft(x,y,FLOOR,w,d,z,c,(j+2)%5,1)
        if j%2==1:
            shaft(x-2,y+1,z,w*.62,d*.69,z+9.6,plaster,1,1)
        else:
            arcade(x,y-1,z,w*.79)
        if j in [0,3,4,7,11]:
            cap(x+3,y+2,z+(9.6 if j%2 else 0),w*.8,d*.65,(j+1)%4)
    # 列车货站下的架空通道跨过街尾。保留叠街之间的天井。
    for x,y,z,u,v,h in [(-151,-189,-5,-150,-157,-5),(-125,-187,-22,-119,-166,-22),
            (-93,-193,-37,-78,-189,-37),(-51,-188,-9,-47,-169,-9),(-73,-185,-14,-73,-165,-14),
            (7,-192,-16,8,-172,-16),(33,-190,-27,32,-168,-27),(62,-193,-43,57,-170,-43),
            (85,-187,-15,85,-171,-15),(118,-184,-21,117,-166,-21),(148,-182,-2,145,-161,-2)]:
        walk(g,'边街 '+str(x),[(x,y,z),(u,v,h)],3.8,'truss')
    part('25 南外环','客车调度房')
    civil.levels(g,'南岸车站',-149,-196,-14,19,16,6,gray,'候车',0,3.666)
    sign('南 岸 车 站',-149,-204.6,4,19,4.1,blue)
    sign('汽车修配厂',150,-207.59,-3,20,4.18,brick)
    sign('纺织品批发市场',-73,-196,-22,23,3.57,teal)
    sign('货运',-49,-196.56,-8.5,16,5.36,brick)
    for x,y,z,w in [(150,-207.59,-3,20),(-49,-196.56,-8.5,16)]:
        for side in (-1,1):mass(x+side*w*.36,y+.86,z,.23,1.81,.26,iron)
    for x,y,w,h in [(-115,-209,38,-39),(-83,-209,21,-57),(-51,-210,33,-32),(-15,-210,36,-67),
                     (20,-211,22,-46),(52,-209,29,-62),(87,-206,35,-43),(123,-208,20,-32)]:
        part('25 南外环','坡底货仓 '+str(x))
        shaft(x,y,FLOOR,w,12,h,plaster,2 if x>0 else 1,1)
        for k in range(3):
            cap(x+w*(k-1)/3,y,h,w/3,11.9,2)
    # 楼体立面旁的明梯让高处的街道和昼夜食堂接在一起。
    for x,y,z,w in [(-32,-16.9,32,6.1),(44,1.53,61.6,7.4),(6,37.35,85.1,6.7),
                     (-52,79.6,71.5,6.9),(-75,.24,66,6.42),(31,-75,43,7.7),(119,-58.7,71,8)]:
        for k in range(5):
            a=x-w/2; b=x+w/2
            if k%2:a,b=b,a
            base=z+3.2*k
            stairs(g,'上街梯 '+str(x),(a,y,base),(b,y,base+3.2),1.64)
            part('24 空中街坊','架空外廊 '+str(x))
            for t in [a,b]:
                mass(t,y+.23,base-.28,1.83,2.52,.27,plaster)
                line((t,y-.78,base-.24),(t,y+1.7,base-2.24),.138,oxide,5)
            rail(g,(a,y-.87,base),(a+(-.81 if a<b else .81),y-.87,base),1.04,oxide)
        mass(x,y+.3,z+15.76,w+1.9,2.7,.27,plaster)
        rail(g,(x-w/2-.88,y-1,z+16),(x+w/2+.88,y-1,z+16))
