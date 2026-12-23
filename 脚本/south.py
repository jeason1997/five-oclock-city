"""南岸老港区。三栋库房共托一座客运楼，面向中街的是北立面。"""
from math import sin, cos, pi, tau
from random import Random


def build(g):
    import high_rooms as hr
    shell = '#E0D2B7'
    sand = '#B6A68D'
    rose = '#B17B69'
    cream = '#F3DFBB'
    red = '#B03F30'
    brick = '#91382E'
    iron = '#4C4641'
    deep = '#293E44'
    marine = '#326662'
    jade = '#86A99C'
    brass = '#DFAC5D'
    warm = '#FFBF6A*1.4'
    lit = '#AEF2EB*1.4'
    glass = ['#475559', '#335056', '#505D5A', '#334143']
    rng = Random(1969)

    def part(name):
        g.group('35 南岸 · 江轮客运站',name)

    def box(x,y,z,w,d,h,c):
        g.box((x,y,z+h*.5),(w,d,h),c)

    def line(a,b,r,c):
        g.beam(a,b,r,c,6)

    def slab(pts,z,h,c):
        g.extrude([(x,y,z) for x,y in pts],(0,0,h),c)

    def letters(label,x,y,z,size,c,s=1,vertical=False):
        g.text(label,(x,y,z),size,c,vertical,pi if s==1 else 0)

    def ribbon(pts,z,h,step,margin=.4):
        for (x,y),(u,v) in zip(pts,pts[1:]+pts[:1]):
            length=((u-x)**2+(v-y)**2)**.5
            a,b=(u-x)/length,(v-y)/length
            n=max(1,round(length/step))
            for i in range(n):
                l=length*i/n+margin*.5
                r=length*(i+1)/n-margin*.5
                c=rng.choice(glass) if rng.random()>.032 else warm
                g.poly([(x+a*p+b*.047,y+b*p-a*.047,z+q) for p,q in [(l,0),(r,0),(r,h),(l,h)]],c)

    def house(x,y,z,w,d,n,c,step=3.2):
        a,b=w/2,d/2
        pts=[(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
        box(x,y,z,w,d,step*n-.36,c)
        for i in range(n):
            ribbon(pts,z+i*step+.77,step*.57,3.5,.96)
        box(x,y,z+step*n-.4,w+.86,d+.83,.4,shell)

    def round_end(x,r,end,y=-167):
        # 左端为弧廊，右端折入货运大楼。
        return [(x+r*cos(i*pi/10),y+r*sin(i*pi/10)) for i in range(5,16)]+[
            (end-4,y-r),(end,y-r+4),(end,y+r-4),(end-4,y+r)]

    part('码头 · 连体大支座与营业厅')
    base=[(74,-179),(85,-187),(122,-192),(158,-192),(161,-185),
          (161,-154),(152,-145),(121,-145),(79,-150),(74,-156)]
    slab(base,64,1.86,sand)
    slab(base,65.86,.45,brick)
    hall=round_end(91,16.5,148)
    hr.ship(g,hall,66.31,5.22,0)
    hr.ship(g,hall,71.53,8.47,1)
    for s in (-1,1):
        y=-167+s*17
        for x in range(92,145,4):
            box(x,y,66.31,.52,1,13.69,shell)
        box(110,y+s*1.23,71.34,36,4.39,.62,shell)
        box(110,y+s*1.23,71.96,36,4.39,.29,marine)
        for x,t,c in [(97,'售票处',red),(108,'行李房',marine),(120,'候船室',brick)]:
            box(x,y+s*3.27,69.48,9,.64,2.59,c)
            letters(t,x,y+s*3.63,70.77,1.95,cream,s)
    # 北岸立面预留柱廊，南侧宿舍占据向外伸出的库房梁板。
    for x in range(122,158,6):
        for side in (-1,1):
            y=-168+side*21
            line((x,y-side*9,66.31),(x,y,80.5),1.07,sand)
    for x in [80,85,90,96,102,108]:
        for s in [-1,1]:
            y=15 if x>85 else 12
            line((x,-167+s*y,66.32),(x-3,-167+s*(y+3),80.4),.8,sand)
    slab(base,80,1.4,shell)
    slab(base,81.4,.48,marine)

    part('船首 · 四层弧面包厢与观景阳台')
    for i in range(4):
        z=81.88+i*6.2
        x=88+4.6*i
        r=17-.77*i
        pts=round_end(x,r,138)
        hr.ship(g,pts,z,4.63,2+i)
        outer=round_end(x,r+2.36,139)
        slab(outer,z+4.61,1.13,shell)
        slab(outer,z+5.74,.46,red if i==3 else marine)
        rail=round_end(x,r+2.13,134)
        for a,b in zip(rail,rail[1:]+rail[:1]):
            line((*a,z+7.21),(*b,z+7.21),.107,iron)
            n=max(1,round(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5/3))
            for j in range(n):
                xx=a[0]+(b[0]-a[0])*j/n
                yy=a[1]+(b[1]-a[1])*j/n
                box(xx,yy,z+6.2,.13,.13,1.04,iron)
    # 凸出的顶檐兼作大字底座。字从市区和江面两侧都可看清。
    for s in (-1,1):
        y=-167+s*17.3
        for x in range(100,126,4):
            line((x,y,106.68),(x,y,113),.15,iron)
            line((x,y-4*s,106.68),(x,y,111),.13,iron)
        for z in (108,111.72):
            box(112,y,z,28,.24,.22,iron)
        letters('南岸客运站',112,y+s*.22,110.13,5.16,'#DE5232*0.62',s)

    part('船长室 · 玻璃领航台与双汽笛')
    for z,r,h,c in [(106.68,9,7,jade),(113.68,11.3,1,shell),(114.68,10,4.1,cream),(118.78,12,1,red)]:
        p=round_end(105,r,132)
        if h>2:
            hr.ship(g,p,z,h,6 if z<110 else 7)
        else:
            slab(p,z,h,c)
    for y in [-173,-161]:
        # 倾斜排风筒的收口、腰线和内衬。
        for a,b,r,c in [(0,9,4,marine),(9,11,4,shell),(11,16,4,red),
                        (16,17,4.36,iron),(17,17.33,3.56,deep)]:
            g.extrude([(115+a*.24+r*cos(i*tau/16),y+4*sin(i*tau/16),119.78+a)
                       for i in range(16)],(.24*(b-a),0,b-a),c)
    line((97,-167,119.78),(97,-167,142),.27,iron)
    line((97,-174,134),(97,-160,134),.21,iron)
    for side in (-1,1):
        line((97,-167,129),(97,-167+side*6,134),.16,iron)
    line((97,-167,140),(97,-167,142),.33,brass)
    for i in range(5):
        a=(97-2*i,-167+sin(i*1.52),141.47-i*.29)
        b=(95-2*i,-167+sin((i+1)*1.52),141.18-i*.29)
        g.extrude([a,b,(b[0],b[1],b[2]-5),(a[0],a[1],a[2]-5)],(0,.086,0),red)

    part('码头工人宿舍 · 库房街与轮机学校')
    house(145,-182.5,81.88,27,17,12,rose)
    house(127.5,-188,81.88,8,7,8,sand)
    house(149,-170,81.88,19,9,9,jade)
    for i in range(11):
        z=85.08+3.2*i
        box(145,-191.63,z-.27,27.4,1.7,.28,cream)
        box(145,-192.43,z+.02,27,.17,.85,jade if i%3 else marine)
    box(145,-192.81,109.3,23,.78,4.2,brick)
    letters('轮船公司宿舍',145,-193.25,111.4,3.08,cream,-1)
    for k in range(6):
        hr.workshop(g,'轮机学校',146,-180,120.28+k*3.2,23,13,3.2,jade,'机房' if k%2 else '办公',k)
    box(146,-180,139.48,23.86,13.83,.35,shell)
    house(154,-180,139.48,8,10,2,sand)
    for x in (138,142,146):
        g.cyl((x,-182,141.2),1.86,3.5,marine,14)
        g.cyl((x,-182,143.1),2.03,.34,cream,14)

    part('江轮大厦 · 尾楼的通风芯与候船廊')
    house(145,-158,81.88,22,20,24,sand,3.5)
    for i in range(16):
        z=106.38+3.5*i
        box(134,-158,z,3.68,19,.54,shell)
        box(132.25,-158,z+.54,.26,19,.94,marine if i%5==0 else shell)
        box(145,-147,z,22,2,.45,cream)
        box(145,-146,z+.45,22,.33,.92,jade)
    for x in [135,154]:
        box(x,-147,81.88,2.18,3.65,84,shell)
    box(155.64,-162,81.88,5.2,10,87,jade)
    for i in range(22):
        y=-162
        z=86+3.7*i
        g.beam((158.22,y,z),(158.58,y,z),1.35,shell,12)
        g.beam((158.57,y,z),(158.63,y,z),1.08,deep,12)
    box(142,-145.5,115,8,1.1,42,marine)
    letters('江轮大厦',142,-144.9,136,7,cream,1,True)
    box(132.2,-157,123,1.59,7,35,red)
    g.text('水运公司',(131.34,-157,140.5),5.5,cream,True,-pi/2)
    box(144,-158,165.88,27,23,1.82,shell)
    box(144,-158,167.7,27,23,.65,red)

    part('水运局 · 两面报时钟和铜锚徽记')
    box(144,-158,168.35,20,20,19,marine)
    for s in [-1,1]:
        y=-158+10*s
        for x in [134.5,153.5]:
            box(x,y,168.35,1.05,1.19,19,shell)
        for r,d,c in [(8.99,.52,sand),(8.44,.83,brass),(7.94,.92,cream)]:
            g.beam((144,y,177.85),(144,y+s*d,177.85),r,c,40)
        def hand(t,r,d):
            return (144-s*r*sin(t*tau/12),y+s*d,177.85+r*cos(t*tau/12))
        for i in range(12):
            line(hand(i,6.05,1),hand(i,7.54,1),.25,iron)
        line(hand(0,0,1.25),hand(0,5.74,1.25),.23,deep)
        line(hand(0,0,1.25),hand(5,4.75,1.25),.38,brick)
        g.sphere(hand(0,0,1.46),.56,brass,10,5)
        x=144+10.45*s
        line((x,-158,171),(x,-158,181.5),.78,cream)
        line((x,-162,180),(x,-154,180),.67,brass)
        for i in range(16):
            def eye(a):
                return (x,-158+1.56*cos(tau*a/16),183+1.56*sin(tau*a/16))
            line(eye(i),eye(i+1),.4,cream)
        for k in [-1,1]:
            line((x,-158,171),(x,-158+4*k,172.5),.76,cream)
            line((x,-158+4*k,172.5),(x,-158+6*k,175),.7,cream)
            g.extrude([(x-.34,-158+k*v,h) for v,h in [(4,175),(7,177),(7.5,173)]],(.68,0,0),brass)

    part('灯塔 · 红白信号灯室')
    box(144,-158,187.35,21,21,.93,shell)
    for z,r,h,c in [(188.28,9,.72,red),(189,6.87,4,shell),(193,6.88,3,red),
                    (196,6.88,2.85,cream),(198.85,8,.7,marine),(199.55,5.75,5.7,lit),
                    (205.25,7.44,.67,iron)]:
        g.cyl((144,-158,z+h/2),r,h,c,24)
    for i in range(12):
        a=tau*i/12
        box(144+5.8*cos(a),-158+5.8*sin(a),199.55,.41,.41,5.7,iron)
        g.poly([(144+7.55*cos(t),-158+7.55*sin(t),205.92) for t in (a,a+pi/6)]+[(144,-158,210)],red)
    g.cyl((144,-158,205.9),7.54,.06,red,12)
    line((144,-158,209),(144,-158,214),.285,brass)
    g.sphere((144,-158,214),.58,'#FF6552*1.5',10,6)
