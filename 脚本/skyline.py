"""高处的公共空间。餐厅按静止时的一帧分开固定筒体、环形餐台和窗框。"""
from math import cos, sin, pi, tau


def restaurant(g, x, y):
    ivory='#E1D6BB'; stone='#B7AD9A'; bronze='#AC7541'; brass='#D6AB62'
    jade='#477E7B'; iron='#394246'; glass='#374D52'; red='#9D493C'
    wood='#825440'; linen='#E7DDC1'; tile='#B1BBA7'
    n=32
    pitch=tau/n

    def group(name):
        g.group('31 北岭 · 星海大厦与天文馆','旋转餐厅 · '+name)

    def p(a,r,z,t=0):
        return x+r*sin(a)+t*cos(a), y-r*cos(a)+t*sin(a), z

    def panel(a,r,z,w,d,h,c,t=0):
        g.extrude([p(a,r+q*d/2,z,t+s*w/2)
                   for q,s in [(-1,-1),(1,-1),(1,1),(-1,1)]],(0,0,h),c)

    def drum(z,r,h,c):
        g.cyl((x,y,z+h/2),r,h,c,n)

    def slope(z,r,h,r2,c):
        for k in range(n):
            a=k*pitch
            g.poly([p(a,r,z),p(a+pitch,r,z),p(a+pitch,r2,z+h),p(a,r2,z+h)],c)

    def ring(z,inner,outer,c):
        slope(z,outer,0,inner,c)

    # 从观景厅上方的圆座收腰，斜撑在下层观景窗下汇入连续圈梁。
    group('外挑肋梁与下层观景廊')
    drum(368.34,10.45,10.66,glass)
    drum(368.34,11.55,.58,stone)
    for k in range(16):
        a=k*pitch*2
        panel(a,10.52,368.34,1.38,1.66,10.36,ivory)
        g.extrude([p(a,r,z,-.68) for r,z in
                   [(10.65,374.6),(20.8,384.45),(22.24,384.45),(10.65,377.6)]],
                  (1.36*cos(a),1.36*sin(a),0),stone)
    slope(378.15,10.45,6.2,21.78,ivory)
    drum(377.72,11.65,.73,jade)
    drum(384.35,22.74,.85,jade)
    drum(385.20,21.85,3.72,glass)
    for k in range(n):
        a=k*pitch
        panel(a,21.86,385.2,.36,.52,3.72,ivory)
        panel(a+pitch/2,21.78,385.2,.12,.21,3.72,bronze)
    drum(385.2,22.09,.41,brass)
    drum(388.92,23.75,.64,stone)
    drum(389.56,24.14,.98,ivory)
    drum(390.54,23.82,.34,jade)

    # 固定的金属斜窗与上悬气窗，留出透明视口。转盘内外各设一圈铜质分界。
    group('斜窗、压顶与回转地坪')
    drum(390.88,23.78,.10,tile)
    ring(391,14.65,22.78,'#A97758')
    for r in [14.65,16.3,22.75]:
        ring(391.012,r-.052,r+.052,brass)
    slope(390.91,23.78,.82,24.2,ivory)
    slope(390.91,23.54,.82,23.94,stone)
    ring(391.73,23.90,24.23,bronze)
    slope(394.95,25.95,.91,26.43,glass)
    for k in range(n):
        a=k*pitch
        g.glaze([p(a,24.1,391.76),p(a+pitch,24.1,391.76),
                 p(a+pitch,25.95,394.95),p(a,25.95,394.95)])
        g.beam(p(a,24.02,391.6),p(a,26.54,396.03),.22,ivory,6)
        for z,r,size in [(391.76,24.1,.12),(394.95,25.95,.12)]:
            g.beam(p(a,r,z),p(a+pitch,r,z),size,bronze,6)
        g.beam(p(a+pitch/2,23.98,391.73),p(a+pitch/2,26.32,395.86),.069,iron,5)
        # 餐厅向内退一圈承重柱，为窗边桌椅保留连续视野。
        if not k%2:
            panel(a,13.7,390.97,.64,.78,4.9,ivory)
            panel(a,13.7,390.97,.70,.84,.94,wood)
            g.beam(p(a,14,393.85),p(a,17.9,395.82),.25,stone,6)

    group('电梯厅、木围板和备餐台')
    drum(390.98,9.35,4.9,wood)
    drum(390.98,9.44,.28,iron)
    drum(394.23,9.54,1.63,ivory)
    for k in range(8):
        a=k*4*pitch
        panel(a,9.46,390.98,2.43,.26,2.96,bronze)
        if not k%2:
            for t in [-.49,.49]:
                panel(a,9.62,390.98,.94,.10,2.74,'#929E99',t)
            panel(a,9.65,393.98,.65,.14,.25,iron)
            panel(a,9.68,392.03,.18,.16,.35,brass,1.5)
        else:
            panel(a,9.62,392.04,2.18,.13,1.64,glass)
            panel(a,10.02,390.98,3.28,.91,1,jade)
            panel(a,10.02,391.98,3.55,1.09,.12,linen)
            for t in [-.9,-.31,.74]:
                g.cyl(p(a,10.15,392.31,t),.16,.42,bronze,8)

    group('餐桌、转盘与皮面卡座')
    for k in range(n):
        a=(k+.5)*pitch
        r=20.94
        # 桌脚、桌布、转盘、茶壶与瓷碗。卡座相对，外侧留给观景和通行。
        for z,radius,h,c in [(391.01,.43,.075,iron),(391.08,.105,.64,bronze),
                             (391.72,.88,.15,linen),(391.87,.46,.04,jade),
                             (391.91,.127,.23,ivory),(392.14,.11,.04,red)]:
            g.cyl(p(a,r,z+h/2),radius,h,c,12)
        for s in [-1,1]:
            t=s*1.095
            col=red if k%3 else jade
            panel(a,r,391.01,.62,1.68,.34,wood,t)
            panel(a,r,391.35,.70,1.71,.14,col,t)
            panel(a,r,391.45,.15,1.73,.69,col,t+s*.29)
            panel(a,r,392.14,.17,1.75,.043,brass,t+s*.29)
            for off in [-.38,.38]:
                g.cyl(p(a,r+off,391.913,s*.543),.115,.085,ivory,8)
        g.beam(p(a,r,394.12),p(a,r,395.88),.027,bronze,5)
        g.cyl(p(a,r,394.08),.37,.19,brass,12)
        g.sphere(p(a,r,393.96),(.30,.30,.13),'#FFE4AD*1.55',10,5)
        g.lamp(p(a,r,393.78),(x-25,y-25,390.96),(x+25,y+25,395.86),93,True,.29)

    group('挑檐、设备层与招牌')
    drum(395.86,27.48,.48,ivory)
    drum(396.34,27.66,.54,bronze)
    drum(396.88,27.36,.66,ivory)
    slope(397.54,27.21,3.93,13.2,jade)
    for k in range(n):
        a=k*pitch
        g.beam(p(a,27.16,397.54),p(a,13.18,401.49),.094,'#7DA097',5)
    drum(401.47,13.31,.62,stone)
    drum(402.09,11.12,2.60,iron)
    for k in range(16):
        panel(k*2*pitch,11.06,402.09,.55,.58,2.6,ivory)
    drum(404.69,11.78,.67,ivory)
    drum(405.36,7.63,1.33,jade)
    for k in range(7):
        t=(k-3)*3.75
        a=0
        g.beam(p(a,18.82,399.1,t),p(a,18.82,404.65,t),.114,iron,5)
        g.beam(p(a,18.82,404.47,t),p(a,14.17,400.03,t),.102,iron,5)
    for z in [400.72,403.89]:
        panel(0,18.85,z,22.97,.26,.18,iron)
    g.text('星海旋转餐厅',p(0,19.12,402.34),3.26,red)
    # 顶部短波通信桅杆和检修围栏。最高避雷针与原来的标高一致。
    group('屋顶通信杆与检修平台')
    drum(406.69,4.08,1.62,stone)
    drum(408.31,4.52,.36,iron)
    for k in range(16):
        a=k*2*pitch
        g.beam(p(a,4.24,408.65),p(a,4.24,409.87),.07,iron,5)
        g.beam(p(a,4.24,409.87),p(a+2*pitch,4.24,409.87),.08,iron,5)
    for k in range(6):
        z=408.67+2.33*k
        g.cyl((x,y,z+1.165),1.13-.133*k,2.33,red if k%2==0 else ivory,12)
    for k in range(3):
        a=k*tau/3
        g.beam(p(a,.85,415.9),p(a,3.46,408.65),.106,iron,6)
    g.cyl((x,y,422.86),.91,.42,red,12)
    g.cyl((x,y,(423.07+428)/2),.145,428-423.07,iron,6)


def rink(g, x, y):
    """机电院屋顶的露天旱冰场，西边接旧楼电梯，东边是放唱片的广播间。"""
    from routes import rail
    ivory='#E3D6B9'; blue='#477D81'; iron='#414D4D'; brick='#A7493E'
    stone='#B5AC9D'; glass='#354951'; coral='#C68066'; gold='#E4B057'
    floor=275.8

    def group(label):
        g.group('33 西山 · 筒楼与无线电台','星光旱冰场 · '+label)

    def p(u,v,z):
        return x+u,y+v,floor+z

    def b(u,v,z,w,d,h,c):
        g.box(p(u,v,z+h/2),(w,d,h),c)

    group('架空地台和门厅')
    b(0,0,-.96,49.2,23.4,.74,stone)
    b(0,0,-.22,49.5,23.9,.22,ivory)
    for k in range(9):
        u=(k-4)*5.8
        for s in [-1,1]:
            g.beam(p(u,s*7.1,-3.46),p(u,s*10.89,-1.18),.48,stone,5)
            b(u,s*7.72,-3.6,.88,1.34,2.66,ivory)
        b(u,0,-1.48,1.06,22,.53,blue)
    for s in [-1,1]:
        b(0,s*11.69,0,49.38,.37,.65,blue)
        rail(g,p(-24.55,s*11.69,.65),p(24.55,s*11.69,.65),.93,brick)
    for a,d in [(-11.69,-1.35),(1.35,11.69)]:
        b(-24.45,(a+d)/2,0,.39,d-a,.65,blue)
        rail(g,p(-24.45,a,.65),p(-24.45,d,.65),.93,brick)
    b(24.45,0,0,.39,23.38,.65,blue)
    rail(g,p(24.45,-11.69,.65),p(24.45,11.69,.65),.93,brick)
    # 电梯门避开原楼的窗台高度，入场短桥宽于两扇门。
    b(-25.56,0,-.41,2.22,3.04,.41,stone)
    b(-25.42,0,0,.16,2.84,2.5,iron)
    for s in [-1,1]:
        b(-25.31,s*.64,0,.09,1.19,2.37,blue)
        b(-25.23,s*.21,.96,.1,.06,.66,ivory)
        rail(g,p(-25.47,s*1.47,0),p(-24.39,s*1.47,0),1.25,brick)
    b(-25.05,0,2.52,1.82,3.6,.18,ivory)

    group('弧形木地板、滑道、出入口')
    def path(r,h):
        return [p(s*10+r*cos(a),r*sin(a),h)
                for s in (1,-1) for a in [j*pi/20-s*pi/2 for j in range(21)]]

    for i,(radius,c) in enumerate([(7.84,blue),(7.53,ivory),(7.37,coral),
                                  (4.52,ivory),(4.35,'#C8986C'),(3.96,'#8DA99A')]):
        g.poly(path(radius,.02+i*.008),c)
    for u in (-8,0,8):
        g.cyl(p(u,0,.070),2.45,.015,ivory,24)
        g.cyl(p(u,0,.082),2.25,.013,[brick,blue,gold][u//8+1],24)
        for s in [-1,1]:
            g.extrude([p(u+du,dv*s,.09) for du,dv in
                       [(-1.54,0),(-.57,1.11),(1.44,0)]],(0,0,.01),ivory)
    for s in [-1,1]:
        rail(g,p(-10,s*7.83,.02),p(10,s*7.83,.02),.96,brick)
    arc=path(7.83,.02)
    for k in range(2):
        for j in range(20):
            if j in (9,10):continue
            u=arc[k*21+j];v=arc[k*21+j+1]
            g.beam(u,(*u[:2],floor+.98),.06,iron,5)
            if j in (8,19):
                g.beam(v,(*v[:2],floor+.98),.06,iron,5)
            for h in [.45,.98]:
                g.beam((*u[:2],floor+h),(*v[:2],floor+h),.08,brick,6)

    group('租鞋处和唱片室')
    for s in (-1,1):
        u=21.75*s
        b(u,3.75,0,4.75,5.85,1.06,blue)
        b(u,3.75,1.06,4.89,6,.17,ivory)
        b(u+s*2.15,3.75,1.23,.32,5.84,2.23,stone)
        b(u,6.48,1.23,4.52,.21,2.23,glass)
        for k in range(3):
            b(u+s*1.65,3.99,1.42+.57*k,.72,4.9,.12,iron)
            for j in range(6):
                b(u+s*1.65,2+j*.77,1.54+.57*k,.52,.56,.35,
                  [coral,blue,ivory,gold][(k+j)%4])
        for a in (-1,1):
            b(u+a*2.17,.96,1.23,.19,.19,2.23,iron)
        b(u,3.75,3.46,5.21,6.32,.21,ivory)
        b(u,.64,2.67,4.66,.18,.81,brick)
        g.text('租鞋处' if s<0 else '广播室',p(u,.51,3.07),.58,ivory)
        for j in range(3):
            b(u,-3.12+j*.47,j*.39,4.42,.48,.39,stone)
            b(u,-3.12+j*.47,(j+1)*.39,4.49,.52,.08,coral)
    # 南边完全敞开，避免屋顶场地从街面看起来像高低起伏的滑道。
    group('场边长凳和北侧预制看台')
    for k in range(-3,4):
        u=k*5.2
        for v in [-9.66,9.07,10.25]:
            lift=.46 if v>10 else 0
            if lift:
                b(u,10.65,0,5.14,1.82,lift,stone)
            for j in [-1,1]:
                b(u+1.73*j,v,lift,.26,.55,.38,stone)
            b(u,v,.38+lift,4.81,.6,.1,coral)
            b(u,v+(.31 if v>0 else -.31),.44+lift,4.81,.103,.51,coral)
    # 后排只有三跨悬挑平顶。中央段抬高，独立立字固定在屋檐背架。
    group('北看台 · 错层平挑檐')
    for u,w,h,depth in [(-14.33,9.17,4.18,4.14),(0,22.92,5.61,5.12),(14.33,9.17,4.18,4.14)]:
        v=11.94-depth/2
        b(u,v,h,w,depth,.35,ivory)
        b(u,v,h+.35,w-.14,depth-.16,.12,blue)
        b(u,11.94-depth-.01,h+.01,w,.10,.21,blue)
        count=5 if u==0 else 2
        for i in range(count):
            a=u+(i-(count-1)/2)*(w-2)/max(count-1,1)
            b(a,11.29,0,.42,.48,h,stone)
            g.extrude([p(a-.19,vv,zz) for vv,zz in
                       [(11.45,h),(11.45,h-1.78),(8.13 if u else 7.21,h-.15),(8.13 if u else 7.21,h)]],
                       (.38,0,0),ivory)
        for i in range(count-1):
            b(u+(i-(count-2)/2)*(w-2)/(count-1),v-.88,h-.15,2.47,.18,.16,iron)
            b(u+(i-(count-2)/2)*(w-2)/(count-1),v-.88,h-.18,2.35,.16,.04,'#FCE7AB*1.12')

    group('立字钢架与四角排灯')
    for i in range(6):
        u=(i-2.5)*3.82
        g.beam(p(u,7.4,6),p(u,7.4,9.75),.093,iron,6)
        g.beam(p(u,7.4,9.61),p(u,10.32,6),.095,iron,6)
    for z in [6.69,9.31]:
        b(0,7.36,z,20.37,.18,.16,iron)
    g.text('星光旱冰场',p(0,7.18,8),3.39,brick)
    for s in (-1,1):
        for k in (-1,1):
            u,v=s*22.45,k*9.92
            b(u,v,0,.75,.75,.56,stone)
            b(u,v,.56,.42,.42,.23,iron)
            g.cyl(p(u,v,5.84),.13,10.24,iron,8)
            b(u,v,10.79,3.19,.44,1.42,iron)
            for i in [-1,0,1]:
                for a in [10.83,11.52]:
                    b(u+i*.99,v-k*.30,a,.91,.25,.57,'#263D42')
                    b(u+i*.99,v-k*.44,a+.06,.78,.045,.435,'#F1DEB7')
            g.beam(p(u,v,10.01),p(u+1.27*s,v,10.88),.086,iron)
            g.beam(p(u,v,10.01),p(u-1.27*s,v,10.88),.086,iron)


def lookout(g, x, y):
    """退台以上的架空回廊与折角观景厅，顶面衔接已有旋转餐厅。"""
    from routes import rail
    ivory='#E1D6BB'; stone='#BBAF98'; shade='#91887C'
    jade='#547F7C'; iron='#414D4D'; bronze='#966742'
    glass='#314B51'; plaster='#879F99'; wood='#985D49'

    def group(name):
        g.group('31 北岭 · 星海大厦与天文馆','星海大厦 · '+name)

    def pt(u,v,z):
        return x+u,y+v,z

    def b(u,v,z,w,d,h,c):
        g.box(pt(u,v,z+h/2),(w,d,h),c)

    # 同一折角平面向外放大，连接四个斜面和转角窗。
    def rim(r,z):
        t=r*.69
        return [pt(a,d,z) for a,d in
                [(-t,-r),(t,-r),(r,-t),(r,t),(t,r),(-t,r),(-r,t),(-r,-t)]]

    def slab(r,z,h,c):
        g.extrude(rim(r,z),(0,0,h),c)

    def taper(r,z,r1,z1,c):
        v=rim(r,z)+rim(r1,z1)
        g.face3(v,[(k,(k+1)%8,(k+1)%8+8,k+8) for k in range(8)]+
                [tuple(reversed(range(8))),tuple(range(8,16))],c)

    def fence(r,z):
        path=rim(r,z)
        for a,d in zip(path,path[1:]+path[:1]):
            rail(g,a,d,1.21,iron)

    def lerp(a,d,t):
        return tuple(u+(v-u)*t for u,v in zip(a,d))

    group('通天回廊与电梯井')
    slab(15.76,322.9,.61,ivory)
    fence(15.57,323.51)
    # 中心筒只占下半段的一小部分，柱间保留能看穿天空的空隙。
    slab(5.21,323.51,15.4,jade)
    for i in range(4):
        a=i*pi/2
        def rot(u,v,z):
            return pt(u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z)
        def block(u,v,z,w,d,h,c):
            g.extrude([rot(u+du*w/2,v+dv*d/2,z) for du,dv in
                      [(-1,-1),(1,-1),(1,1),(-1,1)]],(0,0,h),c)
        for j in range(-3,4):
            block(j*1.03,-5.24,327.28,.32,.28,11.24,stone)
        block(0,-5.26,323.51,3.1,.23,3.41,iron)
        for s in [-1,1]:
            block(.678*s,-5.42,323.51,1.3,.09,2.96,plaster)
            block(.678*s,-5.49,325.07,.45,.06,.82,glass)
        block(0,-5.77,326.92,4.54,1.48,.28,ivory)
        block(0,-6.12,326.81,2.27,.21,.11,'#FFDD96*1.1')
        # 每个转角由两块开叉的预制肋墙承托，保留一条窄阴缝。
        for side in range(2):
            def pier(u,v,z):
                return rot(u,v,z) if not side else rot(v,u,z)
            v=[pier(u,v,z) for z,lo,hi,v0,v1 in
               [(323.51,6.95,9.36,7.44,9.65),(338.94,8.47,11.05,12.7,15.16)]
               for u,v in [(lo,v0),(hi,v0),(hi,v1),(lo,v1)]]
            faces=[(3,2,1,0),(4,5,6,7)]+[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)]
            g.face3(v,[f[::-1] for f in faces] if side else faces,ivory)
        for s in [-1,1]:
            block(5.9*s,-12.45,323.51,3.66,.92,.54,stone)
            block(5.9*s,-12.45,324.05,3.78,.96,.13,wood)
        block(0,-12.96,323.51,1.12,1.12,.24,stone)
        g.beam(rot(0,-12.96,323.73),rot(0,-12.96,324.91),.18,iron)
        g.beam(rot(0,-12.48,324.95),rot(0,-13.48,325.15),.25,bronze)
    group('悬挑观景厅 · 折面连窗')
    taper(6.31,335.59,12.86,338.87,stone)
    slab(16.15,338.86,.89,shade)
    slab(16.37,339.75,.6,ivory)
    taper(15.64,340.35,15.91,341.37,jade)
    slab(15.91,341.37,.05,'#B0A792')
    lo,hi=rim(15.91,341.42),rim(17.54,348.33)
    for k in range(8):
        j=(k+1)%8
        a,d=lo[k],lo[j]
        c,e=hi[k],hi[j]
        n=10 if k%2==0 else 3
        g.glaze([a,d,e,c])
        g.beam(a,d,.15,bronze,6)
        g.beam(c,e,.16,iron,6)
        g.beam(lerp(a,c,.77),lerp(d,e,.77),.118,bronze,6)
        for m in range(n):
            t=m/n
            g.beam(lerp(a,d,t),lerp(c,e,t),.12 if m else .36,bronze if m else ivory,6)
    # 四面外露混凝土窗肋，在挑檐下形成有进深的竖影。
    for k in range(4):
        a=k*pi/2
        def edge(u,r,z):
            return pt(u*cos(a)+r*sin(a),u*sin(a)-r*cos(a),z)
        for f in [-.6,0,.6]:
            g.extrude([edge(u*f-.48,r,z) for u,r,z in
                      [(10.96,15.56,339.91),(10.96,16.66,339.91),
                       (12.1,18.7,348.72),(12.1,17.31,348.72)]],
                       (.96*cos(a),.96*sin(a),0),ivory)
        for t in [-7.3,-2.5,2.5,7.3]:
            g.beam(edge(t,11.4,346.92),edge(t,11.4,348.44),.052,iron)
            g.cyl(edge(t,11.4,346.84),.57,.21,'#FFE3AB*1.24',14)
            g.lamp(edge(t,11.4,346.64),pt(-16,-16,341.42),pt(16,16,348.32),110,True,.48)
            for r,z,d,h,col in [(11.85,341.42,.92,.45,stone),(11.85,341.87,1.06,.16,wood),
                                 (11.39,342,.12,.85,wood)]:
                g.extrude([edge(t+u,r+v*d/2,z) for u,v in
                           [(-1.82,1),(1.82,1),(1.82,-1),(-1.82,-1)]],(0,0,h),col)
    slab(5.98,341.42,6.98,plaster)
    for s in [-1,1]:
        b(0,6.01*s,341.42,3.26,.23,3.58,iron)
        for sign in [-1,1]:
            b(.72*sign,6.15*s,341.42,1.37,.09,3.26,stone)
    slab(18.77,348.33,.55,ivory)
    slab(18.88,348.88,.27,jade)
    slab(18.54,349.15,.66,stone)
    fence(18.14,349.81)
    group('回转餐厅下座与检修廊')
    # 换成与检修廊同心的圆筒，避免折角吞掉中段的竖肋和两道腰线。
    g.cyl(pt(0,0,356.72),9.62,13.82,glass,32)
    b(0,-9.61,349.81,2.61,.31,3.48,iron)
    for s in (-1,1):
        b(.59*s,-9.79,349.81,1.13,.1,3.24,plaster)
        b(.59*s,-9.87,351.26,.45,.07,.84,glass)
    b(0,-9.98,353.29,2.77,1.26,.21,ivory)
    for k in range(16):
        a=(k+.5)*tau/16
        def rib(r,z,t):
            return pt(r*cos(a)-t*sin(a),r*sin(a)+t*cos(a),z)
        g.extrude([rib(r,z,-.51) for r,z in
                   [(8.97,349.81),(10.74,349.81),(10.74,358.01),(13.49,363.31),(8.97,363.31)]],
                   (-1.02*sin(a),1.02*cos(a),0),ivory)
    g.cyl(pt(0,0,355.1),10.07,.33,bronze,32)
    g.cyl(pt(0,0,359.41),10.07,.3,stone,32)
    g.cyl(pt(0,0,363.61),13.55,.74,stone,32)
    g.cyl(pt(0,0,364.37),12.86,.78,jade,32)
    g.cyl(pt(0,0,366.55),10.39,3.58,shade,32)
    for k in range(16):
        a=k*tau/16
        g.cyl(pt(10.44*cos(a),10.44*sin(a),366.55),.42,3.58,stone,8)
