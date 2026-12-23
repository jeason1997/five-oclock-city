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

    # 从钟楼八角座收腰，斜撑在下层观景窗下汇入连续圈梁。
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

    group('悬臂看台和唱片室')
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
        # 南北分开的薄壳挑檐，朝中心收起。背面高檐托住场名。
        def roof(i,t):
            v=8.48+4.37*t
            return p(i*2.5,s*v,4.31+5.26*(i/10)**2+1.08*t+(s+1)*.54)
        for i in range(-10,10):
            g.extrude([roof(i,0),roof(i+1,0),roof(i+1,1),roof(i,1)],(0,0,.35),blue)
            for t in (0,1):
                g.beam(roof(i,t),roof(i+1,t),.37,ivory,6)
            if i%2==0:
                g.beam(roof(i,0),roof(i,1),.24,stone,5)
        for k in [-9,-6,-3,0,3,6,9]:
            bottom=p(k*2.5,s*10.88,0)
            shoulder=p(k*2.5,s*10.88,2.88)
            g.beam(bottom,shoulder,.28,stone,8)
            for i in (-1,1):
                g.beam(shoulder,roof(k+i,.57),.24,ivory,6)
        for k in [-3,-2,-1,0,1,2,3]:
            u=k*5.2
            b(u,s*9.65,.01,4.78,.61,.38,stone)
            b(u,s*9.65,.39,4.81,.63,.09,coral)
            b(u,s*9.94,.46,4.78,.11,.58,coral)
    # 牌面设在后檐上，支撑从背面接入，留出整块滑道的视线。
    group('老式立字与灯架')
    for k in range(7):
        u=(k-3)*3.45
        h=5.39+5.26*(u/25)**2
        g.beam(p(u,8.58,h),p(u,8.58,10.67),.1,iron,6)
        g.beam(p(u,8.58,10.55),p(u,12.58,h+1.02),.112,iron,6)
    for z in (7.53,10.29):
        b(0,8.55,z,21.53,.18,.17,iron)
    g.text('星光旱冰场',p(0,8.33,9.03),3.43,brick)
    for s in (-1,1):
        for k in (-1,1):
            base=p(s*21.75,k*10.48,9.45+.54*k)
            top=p(s*21.75,k*10.48,14.26)
            g.beam(base,top,.13,iron,6)
            b(s*21.75,k*10.48,13.86,2.59,.18,.17,iron)
            for j in [-1,0,1]:
                b(s*21.75+j*.91,k*10.48,13.96,.88,.66,.78,iron)
                b(s*21.75+j*.91,k*10.12,14.02,.71,.08,.59,ivory)
