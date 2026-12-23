"""北岭的星海大厦和市天文馆。统一基准面为原有屋顶，主楼顶标高 428 米。"""
from math import sin, cos, pi, tau
from random import Random
from skyline import restaurant, lookout


def build(g):
    import high_rooms as hr
    wall = '#C5AE93'
    stone = '#DCCBA8'
    shade = '#958575'
    chalk = '#F2DEBA'
    glaze = '#417876'
    dark = '#283C43'
    ochre = '#BA823E'
    gild = '#F4BC62'
    oxide = '#973C2C'
    iron = '#484249'
    warm = '#F7BB6A*1.26'
    lit = '#99DBD2*1.5'
    glass = ['#465657', '#364347', '#42515A', '#354149', '#59615F']
    rng = Random(7302)

    def part(name):
        g.group('31 北岭 · 星海大厦与天文馆', name)

    def box(x, y, z, w, d, h, c):
        g.box((x, y, z+h/2), (w, d, h), c)

    def cyl(x, y, z, r, h, c, n=24):
        g.cyl((x, y, z+h/2), r, h, c, n)

    def disk(x, y, z, r, h, c, n=48):
        g.beam((x, y, z), (x, y-h, z), r, c, n)

    def sign(label, x, y, z, w, h, c=oxide, fg=chalk, vert=False):
        box(x,y,z,w,.63,h,c)
        for v in [z+.12,z+h-.19]:
            box(x,y-.35,v,w,.1,.08,fg)
        size = min(.82*w,.9*h/len(label)) if vert else min(.83*h,.90*w/len(label))
        g.text(label,(x,y-.39,z+h/2),size,fg,vert)

    def frustum(x,y,z,r,z2,r2,col,n=12,skip=0):
        # 折面截锥，也作为圆顶下方的悬挑牛腿。
        def ring(radius,h):
            return [(x+radius*cos((i+.5)*tau/n),y+radius*sin((i+.5)*tau/n),h) for i in range(n)]
        a,b=ring(r,z),ring(r2,z2)
        for i in range(n):
            if skip and i%skip==0:
                c=stone
            else:
                c=col
            g.poly([a[i-1],a[i],b[i],b[i-1]],c)
        g.poly(b,col)
        g.poly(a[::-1],col)

    def roof(x,y,z,w,d,h,c):
        g.extrude([(x-w/2,y-d/2,z),(x-w/2,y,z+h),(x-w/2,y+d/2,z)],(w,0,0),c)
        box(x,y,z-.42,w+.4,d+.42,.48,stone)
        box(x,y,z+h-.1,w+.12,.48,.42,shade)

    def house(x,y,z,w,d,levels,c,style=0,pitch=3.55):
        # 梁柱节奏延续至侧墙和背街。远处保留成片钢窗，不为每扇窗生成六面体。
        h=pitch*levels
        box(x,y,z,w,d,h,c)
        for side in range(4):
            u,v=[(1,0),(0,1),(-1,0),(0,-1)][side]
            width,dep=(d,w) if side%2 else (w,d)
            def a(s,b,ext=.055):
                return x+u*s+v*(dep/2+ext), y+v*s-u*(dep/2+ext), z+b
            def pane(p,q,b,t,colour,ext=.055):
                g.poly([a(p,b,ext),a(q,b,ext),a(q,t,ext),a(p,t,ext)],colour)
            bays=max(2,round((width-1.6)/(4.1 if style!=2 else 3.22)))
            dx=(width-1.6)/bays
            for k in range(levels):
                b=k*pitch
                if style==1 or (side==2 and style!=3):
                    pane(-width*.5+.65,width*.5-.65,b+.77,b+pitch-.57,rng.choice(glass))
                    for j in range(1,bays):
                        s=(j-bays*.5)*dx
                        pane(s-.13,s+.13,b+.73,b+pitch-.53,shade,.1)
                    if k%3==1:
                        s=rng.randrange(bays)*dx-width/2+.95
                        pane(s,s+.64*dx,b+.94,b+pitch-.91,lit if k%4 else warm,.14)
                else:
                    for j in range(bays):
                        s=(j+.5-bays*.5)*dx
                        r=dx*(.36 if style!=2 else .30)
                        col=rng.choice(glass) if rng.random()>.028 else warm
                        pane(s-r,s+r,b+.78,b+pitch-.65,col)
                        if side==0:
                            pane(s-.05,s+.05,b+.78,b+pitch-.65,shade,.13)
                            pane(s-r,s+r,b+pitch-1.23,b+pitch-1.13,shade,.14)
            if style==2 or style==3:
                for j in range(0,bays+1,1 if style==3 else 2):
                    xx,yy,zz=a((j-bays*.5)*dx,.06,.23)
                    box(xx,yy,zz,.43 if u else .64,.64 if u else .43,h,stone)
        for k in range(4 if style==2 else 5,levels,5):
            box(x,y,z+k*pitch-.38,w+.54,d+.55,.4,shade if style==1 else stone)
        box(x,y,z+h-.67,w+.62,d+.62,.4,shade)
        box(x,y,z+h-.28,w+1.04,d+1.04,.28,stone)
        return z+h

    def gallery(x,y,z,w,h,n,opening=None):
        # 一排带退口的拱窗，外层浅色石材拱圈，内层旧钢框。
        p=w/n
        for i in range(n):
            u=x+(i+.5-n/2)*p
            r=p*.43
            shoulder=z+h-r-.18
            a=[(u+r*cos(k*pi/14),y,shoulder+r*sin(k*pi/14)) for k in range(15)]
            tint=rng.choice(glass)
            arch=[(u-r,y,z),(u+r,y,z)]+a
            if opening:
                low,high,full,c=opening
                g.glaze(arch)
                box(u,y+.09,low,p,.22,z-low,c)
                for s in (-1,1):
                    box(u+s*(r+p*.5)/2,y+.09,z,p*.5-r,.22,high-z,c)
                    if i==0 and full>w:
                        box(x+s*(w+full)*.25,y+.09,low,(full-w)/2,.22,high-low,c)
                for v1,v2 in zip(a,a[1:]):
                    g.poly([v1,v2,(v2[0],y,high),(v1[0],y,high)],c)
            else:
                g.poly(arch,tint)
            for k in range(14):
                t=k*pi/14
                def f(theta):
                    return (u+(r+.3)*cos(theta),y-.34,shoulder+(r+.3)*sin(theta))
                g.poly([a[k],f(t),f(t+pi/14),a[k+1]],stone)
            box(u,y-.17,shoulder,2*r,.23,.32,ochre)
            for j in [-1,0,1]:
                box(u+j*r*.55,y-.15,z,.17,.31,h-.58-abs(j)*r*.24,shade)
            for s in [-1,1]:
                cyl(u+s*.477*p,y,z,.25,shoulder-z,stone,8)
            box(u,y-.35,z,2*r,.6,.33,gild)

    # 星海大厦与展馆共用三层退台，西侧退进一条放映巷，东侧向空中广场敞开。
    part('展览街 · 台基和北坡')
    box(-52,124,126,164,49,2,shade)
    box(-51,124,128,166,50,1.2,stone)
    hr.exhibits(g)
    gallery(-48,107.5,130.4,84,10.6,12,(129.2,142.8,89,wall))
    box(-48,125,142.75,91,40,1.25,stone)
    for i in range(12):
        box(-48,101.3+i*.51,129.2,32,.57,.22*(i+1),chalk)
    for x in [-70,-26]:
        box(x,104,129.2,7,6.5,4,shade)
        cyl(x,104,133.2,2.5,3.6,ochre,12)
        g.sphere((x,104,137.8),2.42,warm,16,8)
    # 牌框向外挑至檐口前，避免上半行嵌入二层楼板。
    for i in [-1,0,1]:
        box(-48+12*i,106.24,141.85,.72,2.96,.53,iron)
    sign('北 岭 展 览 馆',-49,104.55,139.4,34,4.31)
    part('展览街 · 旧戏台与曲艺社')
    z=house(-115,129,129.2,27,25,14,'#A96C54',2)
    roof(-115,129,z,28.6,27,5.5,glaze)
    sign('曲艺社',-124,115.65,154,5.82,17,glaze,stone,True)
    box(-124,116.23,154.6,4.6,.79,15.8,shade)
    z=146.95
    house(-113,109,129.2,33,11,2,'#D2BA93',1)
    room=hr.Hall(g,'大众剧场 · 旧曲艺社',-113,109,136.3,10.65)
    hr.shell(g,hr.rect(-113,109,33,11),136.3,10.65,wall,1,1,skip=(0,))
    room.stage(27,10.64,5.5)
    room.finish()
    gallery(-113,103.5,z-9,30,8,5,(136.3,z,33,wall))
    box(-113,109,z,35,13,.73,glaze)
    sign('大 众 剧 场',-113,102.36,z-14.6,24,4.38)
    box(-88,140,129.2,26,16,16,wall)
    part('档案库 · 装订车间与印刷楼')
    for k in range(3):
        hr.workshop(g,'印刷厂',7,131,129.2+k*3.35,25,28,3.35,'#95A398','印刷',k)
    z=house(7,131,139.25,25,28,14,'#95A398',1,3.35)
    sign('印刷厂',12,116.46,160,5.2,18,oxide,stone,True)
    for j in range(3):
        roof(6,121.8+9*j,z,25.8,8.8,3.74,glaze)
    for j in range(5):
        x=-.38+j*5.8
        hr.kiosk(g,'展览街 · '+['文具','图书','电器','洗印','照相'][j],x,110,129.2,5.7,8,5.7,wall,
                 '照相' if j>=3 else ('电器' if j==2 else '图书'))
        box(x,105.12,133.1,5.75,2.55,.43,[glaze,oxide][j%2])
    sign('文具   图书   洗印   照相',11,105.66,133.62,28.3,1.81,glaze)
    # 两翼不对称，北侧的档案楼直接托住跨院的整座放映厅。
    part('西翼 · 职工公寓及电影院')
    z=house(-86,128,144,26,31,20,'#BF9380',0)
    for j in range(3):
        box(-86,128,z+3*j,25-4*j,27-2*j,3,shade if j==1 else wall)
    house(-86,127,z+9,16,19,7,stone,3)
    for k in range(19):
        for u in [-94,-78]:
            box(u,111.7,147.45+k*3.55,5.65,1.93,.91,stone)
            box(u,111.8,148.36+k*3.55,5.56,1.74,2.3,glass[(k+1)%5])
    box(-94,135,171.9,24,12,1.3,shade)
    gallery(-96,128.91,174,15,7.4,3)
    box(-96,133,173.2,15,8,9,wall)
    part('东翼 · 阅览室与图书塔')
    house(-16,127,144,23,32,15,'#AC9380',2,4)
    house(-15,127,204,16,22,7,wall,3)
    for i in range(8):
        x=-23+i*2.52
        # 原先整片实心三角肋会穿过阅览桌；内缘贴住斜窗，只向街面出挑。
        g.extrude([(x,111,157),(x,105.44,162),(x,101.94,184.75),(x,111,191),
                   (x,111,184.75),(x,103.05,184.75),(x,106.55,162),(x,111,162)],(.78,0,0),stone)
    # 七跨斜窗随混凝土肋向外挑出。二层西侧开阅览室，四层东侧开缩微文献室。
    g.extrude([(-22.9,110,159),(-22.9,106.4,162),(-22.9,111,162)],(18.1,0,0),dark)
    g.extrude([(-22.9,111,184.75),(-22.9,102.9,184.75),(-22.9,111,190)],(18.1,0,0),dark)
    split=-22.61+3*2.52
    for j in range(5):
        y=106.4-.7*j
        u=162+4.55*j
        def skin(a,b,h,k,c,recess=0):
            pts=[(x,y-.7*r/4.55+recess,u+r) for x,r in ((a,h),(b,h),(b,k),(a,k))]
            if c is None:g.glaze(pts)
            else:g.poly(pts,c)
        if j in (1,3):
            a,b=(-22.9,split) if j==1 else (split,-4.8)
            x=(a+b)/2
            rear=110.54
            room=hr.Hall(g,'图书馆 · '+('报刊阅览室' if j==1 else '缩微文献室'),x,y,u,4.55)
            # 封住连接主塔的后墙，侧窗和斜窗共用一间房。
            def bay(v):return [(a,v),(b,v),(b,110.87),(a,110.87)]
            hr.shell(g,bay(y),u,4.55,ochre,.81,.41,2.52,bay(y-.7),
                     skip=(0,2,1 if j==1 else 3))
            box(x,rear+.08,u+.12,b-a,.16,room.h,chalk)
            box(x,rear-.035,u+.12,b-a,.08,1.24,glaze)
            box(split,(rear+y)/2,u+.12,.26,rear-y+.15,room.h,wall)
            door=split+(-1 if j==1 else 1)*1.24
            box(door,rear-.105,u+.12,1.37,.12,2.72,iron)
            box(door,rear-.18,u+.12,1.22,.063,2.3,hr.wood)
            box(door,rear-.228,u+1.28,.86,.05,.91,glaze)
            if j==1:
                room.rack(-2.21,4.39,2.41)
                room.rack(.27,4.39,2.35)
                room.desk(-.48,1.90,4.23,1.12,hr.oak)
                room.bench(-.54,2.84,3,glaze,-1)
                for dx in (-1.83,-.46,.69):
                    room.b(dx,1.76,.813,.67,.46,.035,chalk)
                room.b(.98,1.74,.85,.64,.42,.15,oxide)
                room.lamp(-1.54,1.89,True)
                room.lamp(1.18,1.89,True)
                closed=(split,-4.8)
            else:
                # 老式缩微阅读机，显影屏下方为走片台和两只卷盘。
                room.desk(-1.38,2.23,3.08,1.23)
                room.b(-1.38,2.24,.812,1.67,.93,1.62,glaze)
                room.b(-1.38,1.755,1.35,1.49,.10,.97,iron)
                room.b(-1.38,1.688,1.43,1.32,.05,.81,lit)
                room.b(-1.38,1.52,.93,1.76,.62,.089,hr.oak)
                for r in (-1,1):
                    for z0,R,col in [(1.019,.243,iron),(1.14,.195,wall),(1.155,.07,dark)]:
                        g.cyl(room.p(-1.38+.48*r,1.49,z0+.061),R,.122,col,16)
                room.bench(-1.24,.81,1,oxide)
                # 另一侧是地图桌，长卷两端压着木轴，背后有分层底片柜。
                room.desk(2.37,2.82,2.55,1.57,hr.wood)
                room.b(2.37,2.82,.813,2.19,1.38,.02,chalk)
                for r in (-1,1):
                    g.beam(room.p(2.37+1.03*r,2,.918),room.p(2.37+1.03*r,3.63,.918),.098,wall,12)
                    room.b(2.37+.28*r,2.82,.835,.085,1.31,.009,glaze)
                room.b(1.17,5.54,0,5.81,.92,2.31,iron)
                for col in range(4):
                    for row in range(5):
                        a0=-.95+col*1.41
                        room.b(a0,5.02,.11+.429*row,1.36,.16,.39,hr.jade)
                        room.b(a0,4.914,.26+.429*row,.41,.08,.097,chalk)
                room.lamp(-1.37,2.27)
                room.lamp(2.37,2.8,True)
                closed=(-22.9,split)
            room.finish()
        else:
            closed=(-22.9,-4.8)
        lo,hi=closed
        g.extrude([(lo,y+.09,u),(lo,110.86,u),(lo,110.86,u+4.55),(lo,y-.61,u+4.55)],
                  (hi-lo,0,0),wall)
        skin(-22.9,-4.8,0,.81,ochre)
        skin(-22.9,-4.8,4.14,4.55,ochre)
        for k in range(7):
            q=-22.61+2.52*k
            active=(j==1 and k<3) or (j==3 and k>=3)
            skin(q,q+2.52,.81,4.14,None if active else glass[(k+2*j)%5])
            skin(q+1.22,q+1.30,.81,4.14,iron,-.043)
            skin(q,q+2.52,3.37,3.46,iron,-.052)
            if not active and (j+k)%3==1:
                for strip in range(7):
                    top=3.36-.186*strip
                    skin(q,q+2.52,top-.14,top,shade,-.021)
    for j in range(5):
        box(-13.8,106.5-j*.70,162.7+j*4.55,18.6,.88,.48,ochre)
    sign('图书馆',-13.8,110.3,191,17,5.2,glaze)
    box(-13.8,110.84,191.5,15.6,.64,4.5,shade)
    part('星海大厦 · 中央报告厅')
    house(-48,128,189,48,34,8,wall,3,4.5)
    box(-48,134.75,144,48,20.5,45,wall)
    for s in (-1,1):box(-48+s*21.75,117.75,144,4.5,13.5,45,wall)
    box(-48,109,189,39,9,3,oxide)
    for i in range(3):
        z=144+i*15
        room=hr.Hall(g,['星海 · 中央报告厅','星海 · 文献阅览室','星海 · 放映厅'][i],-48,114.4,z,15)
        hr.shell(g,hr.rect(-48,114.4,39,20.2),z,15,oxide,1,1,3.43,skip=(0,))
        if i==1:
            room.cafe(31,17,True)
        else:
            room.stage(26,18.9,9.5)
        room.finish()
    gallery(-48,104.3,148.5,35,38,5,(144,189,39,oxide))
    for i in range(6):
        x=-66+7.2*i
        for r,z,h,c in [(1.69,144,2,stone),(1.42,146,2.2,ochre),(1.19,148.2,36.8,stone),
                        (1.51,185,1.78,gild),(1.8,186.78,2.23,stone)]:
            cyl(x,102.7,z,r,h,c,12)
    box(-48,107,189,42,13,4.6,shade)
    box(-48,107,193.6,43,14,1.3,stone)
    g.extrude([(-70,100.4,194.9),(-26,100.4,194.9),(-48,100.4,205)],(0,12,0),stone)
    g.extrude([(-67,100.26,195.67),(-29,100.26,195.67),(-48,100.26,204)],(0,.16,0),oxide)
    # 三角山花内嵌海上日出浮雕，对应星海大厦的老招牌。
    disk(-48,100.23,199.3,1.85,.26,gild,24)
    for i in range(3):
        box(-48,100,196.2+i*.51,22-3.3*i,.36,.34,stone)
    sign('星 海 大 厦',-48,100,189.13,33,4.02,oxide,gild)
    # 第二层地平面。四排撑肋组成开放架空街，厅体与周边小楼在高处交错。
    part('天街 · 托拱与廊市')
    box(-48,128,224.9,66,38,1.83,shade)
    for x,foot,y0 in [(-77,-83,113.7),(-68,-69.4,114),(-28,-27,114),(-19,-13,118)]:
        for y in [111,141]:
            g.beam((foot,y0 if y==111 else 136.2,204),(x,y,225.5),1.62,stone,6)
    box(-48,126,226.7,71,44,1.3,stone)
    for i in range(10):
        x=-76+i*6.37
        hr.kiosk(g,'天街 · 书市与照相馆 %02d'%(i+1),x,107,228,5.96,4.8,4.7,[oxide,glaze,shade][i%3],
                 '图书' if i<4 else ('电器' if i<7 else '照相'))
        box(x,104.47,231.02,5.2,.25,.2,warm)
        box(x,103.6,231.6,6.29,2.68,.38,stone)
    sign('新华书店',-71.5,104,231.78,14,2.41,glaze)
    sign('东风照相馆',-23,104,231.78,15.2,2.41)
    part('星海大厦 · 退台式办公塔')
    house(-48,129,228,45,35,13,wall,3,4.22)
    for s in [-1,1]:
        x=-48+s*25.6
        house(x,126,228,10.4,28,8,stone,2,4.02)
        box(x,126,260,11.78,29,1.1,ochre)
        roof(x,126,261.1,11.46,28.88,4.3,glaze)
        for j in range(4):
            box(-48+s*(17.9-j*.42),109+j*.08,234,3.65-j*.29,3.18,48.6+j*2.34,stone if j%2 else shade)
    box(-48,129,282.8,46.23,37.6,1.8,stone)
    house(-48,129,284.6,37,32,8,'#BE9979',2,4.1)
    for s in [-1,1]:
        x=-48+s*19
        box(x,123,283.07,4.71,25,25.86,stone)
        for j in range(4):
            box(x,123,308.93+1.41*j,5.7-j,26-4*j,1.41,shade if j==1 else wall)
        frustum(x,113,313,2.47,322,.46,glaze,8)
        g.sphere((x,113,322.5),.79,gild,8,6)
    for i in range(4):
        box(-48,129,317.3+1.4*i,40.3-i*2.7,35-i,1.4,[stone,ochre,shade,stone][i])
    lookout(g,-48,129)
    restaurant(g,-48,129)

    # 煤气厂宿舍的屋顶上建起天文馆，展厅上方悬着一颗带有黄铜轨道的老式行星仪。
    part('市天文馆 · 丘顶街与电梯厅')
    box(64,124,126,91,42,2.2,shade)
    box(65,124,128.2,92,44,1,stone)
    house(55,124,129.2,52,29,6,'#87A59A',2,4.31)
    for i in range(6):
        x=33+i*6.34
        hr.kiosk(g,'科学书店 · 门市部 %02d'%(i+1),x,107.75,129.2,5.9,3.5,4.44,shade,'图书')
        box(x,105.2,132.82,6.36,2.61,.39,[glaze,oxide][i%2])
    box(54,124,155.05,57,37,1,stone)
    gallery(49,109.29,139,32,14.4,7)
    sign('科学书店',48,105.62,133.41,17,3.76,glaze)
    part('市天文馆 · 穹幕影院')
    cyl(49,124,156,16.6,9.63,shade,24)
    frustum(49,124,164,16.6,170,21,stone,24)
    cyl(49,124,170,21.26,.94,ochre)
    hr.planet(g)
    for j in range(24):
        a=(j+.5)*tau/24
        cyl(49+20.34*cos(a),124+20.34*sin(a),170.9,.36,5,stone,6)
    cyl(49,124,175.8,21.4,1.69,glaze)
    sign('市 天 文 馆',49,104.31,162.45,21,4.6,oxide)
    for u in [-7,7]:
        box(49+u,107.5,162.91,.47,6.2,3.45,iron)
    cyl(49,124,177.49,10.5,2.6,ochre)
    # 铜穹顶只建屋顶以上的球冠，避免整颗球穿入下面的星象厅。
    for i in range(-7,12):
        a=i*pi/24
        t=(i+1)*pi/24
        r=15.7*cos(a)
        if i==11:
            ring=hr.oval(49,124,r,r,36)
            for k in range(36):
                g.poly([(*ring[k-1],190+15.7*sin(a)),(*ring[k],190+15.7*sin(a)),
                        (49,124,205.7)],'#BC7946')
        else:
            frustum(49,124,190+15.7*sin(a),r,190+15.7*sin(t),15.7*cos(t),'#BC7946',36)
    for j in range(9):
        h=180+j*2.42
        r=(15.7**2-(h-190)**2)**.5
        rr=(15.7**2-(h+.97-190)**2)**.5
        frustum(49,124,h,r+.1,h+.97,rr+.1,gild if j in [3,6] else stone,36)
    def orbit(a,r):
        return 49+r*cos(a)*.928,124+r*sin(a)*.96,190+r*cos(a)*.372-r*sin(a)*.17
    for j in range(64):
        a,b=tau*j/64,tau*(j+1)/64
        for r,s,c in [(17.6,21.85,stone),(21.85,22.7,ochre),(23.4,24.28,gild)]:
            g.extrude([orbit(a,r),orbit(a,s),orbit(b,s),orbit(b,r)],(0,0,-.48),c)
        if j%8==0:
            g.beam(orbit(a,14),orbit(a,24.1),.18,iron,6)
    part('市天文馆 · 山顶测候所')
    house(90,128,129.2,25,30,23,'#AD9889',1)
    house(75,130,156,11,21,11,wall,0)
    sign('气象台',85,112.17,185,5.8,20,glaze,stone,True)
    box(85,112.83,185.4,4.8,1.12,19,shade)
    for k in range(11):
        z=158+4.7*k
        cyl(98,114,z,5.66,.62,stone,12)
        cyl(98,114,z+.62,5.29,1,wall,12)
        cyl(98,114,z+1.62,5.17,3.08,glass[k%5],12)
    cyl(90,128,210.83,13.4,1.2,shade,12)
    cyl(90,128,212,10,30,wall,12)
    for k in range(12):
        a=tau*k/12
        cyl(90+10*cos(a),128+10*sin(a),212,.66,31,stone,6)
    frustum(90,128,240,10.3,249,20.8,wall,12,3)
    cyl(90,128,249,20.6,1,glaze,12)
    room=hr.Hall(g,'气象台 · 观测室',90,128,250,6.1)
    hr.shell(g,hr.oval(90,128,19.5,19.5),250,6.1,glaze)
    room.control(22,22)
    for k in (-1,1):room.console(8*k,10)
    room.finish()
    for k in range(24):
        a=tau*k/24
        cyl(90+19.3*cos(a),128+19.3*sin(a),250,.34,6.42,stone,6)
    cyl(90,128,256.1,20.3,1.3,stone,12)
    cyl(90,128,257.4,15,2.37,glaze,16)
    g.sphere((90,128,259.3),(13.05,13.05,12.42),chalk,24,16)
    g.beam((90,128,262),(78.21,113,273.65),2.82,shade,14)
    g.beam((78.21,113,273.65),(77.66,112.3,274.2),3.21,iron,14)
    g.beam((77.66,112.3,274.2),(77.47,112.1,274.4),2.47,glaze,14)
