"""东埠游乐宫。百货楼顶游园，西接门诊廊桥，北接旧城步廊。"""
from math import pi, tau, sin, cos, hypot, ceil


def build(g):
    stone, tile, ivory, pink = '#AA9986', '#7EA699', '#E0D4B7', '#C98E84'
    red, teal, metal, glass = '#A4413B', '#366C6A', '#544E48', '#334750'
    coral, gold, ice = '#FF6A56*1.7', '#FFCC6F*1.7', '#71E3DD*1.6'

    def part(label):
        g.group('15 东埠 · 空中乐园', label)

    def box(x,y,z,dx,dy,dz,c):
        g.box((x,y,z),(dx,dy,dz),c)

    def rail(x,y,u,v,z):
        n = ceil(hypot(u-x,v-y)/1.65)
        for h in (.55,1.02):
            g.beam((x,y,z+h),(u,v,z+h),.052,metal,5)
        for i in range(n+1):
            box(x+(u-x)*i/n,y+(v-y)*i/n,z+.51,.066,.066,1.03,metal)

    def flight(x,y,z,w,east=False):
        # 每个高差为 4.2 米，顶面齐平。
        for i in range(21):
            d = (i+.5)*.36
            a,b = (x+d,y) if east else (x,y+d)
            box(a,b,z+.1*(i+1),.36 if east else w,w if east else .36,.2*(i+1),ivory)
        for s in (-w/2,w/2):
            a,b = (x,y+s) if east else (x+s,y)
            u,v = (a+7.56,b) if east else (a,b+7.56)
            g.beam((a,b,z+1.1),(u,v,z+5.22),.074,red)
            for i in range(6):
                box(a+(u-a)*i/5,b+(v-b)*i/5,z+i*.84+.48,.1,.1,1.2,metal)

    def shops(x,y,z,label,w,bg,light):
        box(x,y,z+1.95,w,4,3.9,stone)
        box(x,y-2,z+1.4,w-.44,.13,2.78,glass)
        for xx in (x-w*.28,x,x+w*.28):
            box(xx,y-2.14,z+1.4,.095,.19,2.8,ivory)
        box(x,y-2.7,z+2.82,w,1.58,.18,bg)
        box(x,y-3.4,z+3.38,w,.22,1.14,bg)
        box(x,y-3.49,z+2.86,w,.12,.095,light)
        g.text(label,(x,y-3.55,z+3.41),min(.78,(w-.28)/len(label)),light)

    part('游乐宫 · 下沉入口与跨街平台')
    # 沿街二层、三层露台与顶层轮座分别相接，西面步道不封死。
    box(74.5,-4,4.12,35,25,8.24,pink)
    box(74.5,-4,8.24,35,25,.32,ivory)
    box(80,.05,10.45,24,18.3,4.1,teal)
    box(80,.05,12.44,24.28,18.6,.32,ivory)
    for j in range(7):
        box(69.75+3.4*j,-9.11,10.24,3.23,.16,2.98,glass)
        box(69.75+3.4*j,-9.21,11.54,3,.1,.09,ice)
    box(80,-9.55,12.26,24.9,1.4,.36,tile)
    box(80,-10.27,12.29,24.9,.1,.098,coral)
    flight(60.44,-5,8.4,3.4,True)
    rail(57.16,-3,57.16,4.9,8.4)
    rail(57.16,-7,57.16,-13,8.4)
    rail(68,-3.2,68,4.9,12.6)
    rail(68,-6.8,68,-9,12.6)
    rail(68,-9,91.6,-9,12.6)
    rail(68,-16.38,82,-16.38,8.4)
    # 宽阶上到售票层，二跑侧向抵达平台。
    box(75.5,-16.86,2.1,13,.75,4.2,tile)
    flight(75.5,-24.8,0,10.6)
    box(75.5,-16.62,5.81,13,.28,3.2,glass)
    for i in range(9):
        box(69.57+1.48*i,-16.86,5.73,.09,.18,3.05,ivory)
    box(75.5,-17.3,7.48,14.6,2.56,.36,red)
    box(75.5,-18.56,8.02,14.6,.24,1.31,red)
    g.text('大世界游乐宫',(75.5,-18.72,8.04),1.09,gold)
    for h in (7.43,8.63):
        box(75.5,-18.69,h,14.5,.09,.072,gold)
    box(85.7,-18.5,2.1,8.6,4,4.2,pink)
    flight(81.94,-18.5,4.2,3.6,True)
    box(90.65,-18.48,4.2,2.3,4,8.4,pink)
    shops(85.7,-20.88,0,'小  食  部',7.7,teal,gold)
    for j in range(2):
        shops(60.5+6.38*j,-20.1,0,('大眾冰廳','快速沖印')[j],6.2,(red,teal)[j],(gold,ice)[j])

    part('西翼 · 圆角舞厅与折板灯牌')
    # 曲线转角、横向带窗，屋顶由折角遮棚封口。
    cx, cy = 62.65,-14.8
    for j in range(4):
        z = 8.4+3.3*j
        g.cyl((cx,cy,z+1.66),4.78,3.32,teal,20)
        g.cyl((cx,cy,z+1.73),4.83,1.81,glass,20)
        g.cyl((cx,cy,z+.36),5.15,.65,tile,20)
        g.cyl((cx,cy,z+.19),5.2,.12,ice if j%2 else ivory,20)
        for k in range(20):
            a = k*tau/20
            g.cyl((cx+4.8*cos(a),cy+4.8*sin(a),z+1.73),.075,1.91,ivory,6)
    g.cyl((cx,cy,6.18),4.69,4.86,teal,20)
    g.cyl((cx,cy,21.6),5.15,.41,ivory,20)
    g.cyl((cx,cy,22.6),3.59,1.9,tile,20)
    for xx in (61,64.4):
        box(xx,-19.27,15.4,.16,2,.18,metal)
        box(xx,-19.27,9.9,.16,2,.18,metal)
    box(cx,-20.4,13,3.98,.43,13.8,red)
    for i in (-1,1):
        box(cx+1.76*i,-20.68,13,.09,.11,13.45,coral)
    g.text('麗都舞廳',(cx,-20.7,12.15),2.48,gold,True)
    g.beam((cx,-20.2,19.4),(cx,-20.68,19.4),1.98,red,18)
    g.extrude([(cx+(1.73 if i%2==0 else .76)*sin(i*pi/5),-20.75,
                19.4+(1.73 if i%2==0 else .76)*cos(i*pi/5)) for i in range(10)],(0,.14,0),gold)

    part('北面裙房 · 跨巷步廊与旅社')
    box(73,14.1,12.32,6,9.8,.56,stone)
    for x in (70.15,75.85):
        rail(x,9.2,x,18.9,12.6)
        for y in (11,17.8):
            box(x, y,5.99,.51,.69,12.0,stone)
    rail(76,9.14,83,9.14,12.6)
    # 两座塔楼退让出巷道与连廊。骑楼、圆孔与观景露台形成不同轮廓。
    for x,y,w,d,h,bottom,body,band in [
            (63.25,11.7,10.5,13.6,8,0,ivory,teal),
            (90.63,11.9,14.7,12.3,11,0,pink,ivory),
            (95.0,-9,6.2,21.3,6,0,tile,red)]:
        box(x,y,bottom+1.55*h,w,d,3.1*h,body)
        box(x,y,bottom+3.1*h,w+.48,d+.48,.33,stone)
        for j in range(h):
            z = bottom+3.1*j
            for s in (-1,1):
                box(x,y+s*d*.5,z+1.8,w-.86,.18,1.94,glass)
                for k in range(int(w/2.45)):
                    xx = x-w*.5+1+k*2.45
                    box(xx,y+s*(d*.5+.09),z+1.8,.19,.22,2.1,body)
                for k in range(int(d/3)):
                    box(x+s*w*.5,y-d*.5+1.9+k*3,z+1.7,.23,2.31,1.69,glass)
            box(x,y-d*.5-.26,z+.51,w+.19,.75,.59,band)
            if w>12:
                g.cyl((x+3.52,y-d*.5,z+.23),2.64,.39,ivory,14)
                g.cyl((x+3.52,y-d*.5,z+.73),2.49,.8,tile,14)
    box(95,-20.1,10.6,3.4,.7,14.9,teal)
    g.text('金龍遊戲機',(95,-20.56,10.6),2.4,ice,True)
    box(95,-21,3.02,6.44,3.08,.56,red)
    box(95,-22.55,3.01,6.45,.15,.18,gold)
    box(91,12,35.6,8,7,3,stone)
    for xx in (87.5,94.5):
        box(xx,6.48,35.76,.23,.23,3.2,metal)
    box(91,6.25,36.07,12.25,.31,2.85,red)
    g.text('東方旅社',(91,6.03,36.1),2.25,ivory)
    box(75.86,12.8,18.6,15.24,2.8,.45,stone)
    for y in (11.48,14.12):
        box(75.86,y,19.43,15.24,.14,1.42,tile)
        box(75.86,y,21.62,15.24,.2,.16,metal)
        for k in range(8):
            xx=68.51+1.84*k
            box(xx,y,20.2,.12,.19,3.03,metal)
            g.beam((xx,y,18.82),(xx+1.84,y,21.62),.08,metal)
    box(75.86,12.8,21.71,15.24,3.19,.29,ivory)

    part('屋顶轮座 · 钢支架及十六座吊篮')
    cx,cy,cz,r = 78,1,27,12.4
    def spoke(angle,radius,offset):
        return (cx+radius*cos(angle),cy+offset,cz+radius*sin(angle))
    for side in (-1,1):
        for foot in (-1,1):
            p=(cx+foot*6.2,cy+side*3.3,12.68)
            g.beam(p,(cx,cy+side*1.87,cz),.37,teal,8)
            box(p[0],p[1],12.89,1.42,1.23,.58,stone)
        box(cx,cy+side*2.86,16.9,9.23,.45,.31,teal)
    g.beam((cx,cy-2.36,cz),(cx,cy+2.36,cz),1.38,red,18)
    for side in (-1,1):
        g.beam((cx,cy+side*2.33,cz),(cx,cy+side*2.49,cz),.89,gold,18)
    for j in range(16):
        a,b=j*tau/16,(j+1)*tau/16
        for side in (-1,1):
            dy=side*1.08
            for radius,color in ((r,red),(r-1.34,ivory)):
                g.beam(spoke(a,radius,dy),spoke(b,radius,dy),.146,color,6)
            g.beam((cx,cy+dy,cz),spoke(a,r,dy),.099,ivory,6)
            g.beam(spoke(a,r,dy),spoke(b,r-1.34,dy),.084,teal,5)
        g.beam(spoke(a,r,-1.26),spoke(a,r,1.26),.13,metal)
        x,y,z=spoke(a,r,0)
        col=(red,'#CA913C',teal,'#D26553')[j%4]
        for p in (-.63,.63):
            g.beam((x,y,z),(x+p,y,z-.49),.062,metal)
        box(x,y,z-.55,1.95,1.68,.22,col)
        box(x,y,z-1.08,1.61,1.41,1.02,glass)
        box(x,y,z-1.76,1.86,1.6,.63,col)
        box(x,y-.77,z-1.38,1.73,.09,.13,ivory)
    # 售票亭和轮前候车棚，均在轮缘扫掠范围外。
    shops(87.2,-4.87,12.6,'售票处',5.4,red,ivory)
    for x in (72.9,77.8,82.3):
        for y in (-7.04,-4.42):
            box(x,y,13.9,.18,.18,2.6,metal)
    for j in range(12):
        box(72.54+.91*j,-5.74,15.33,.91,3.23,.23,ivory if j%2 else red)
