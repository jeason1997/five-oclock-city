"""天鹅无线电厂。双层试制车间夹住通行层，东端与工人影院串联。"""
from math import pi, sin, cos, hypot


def build(g):
    brick = '#AB624B'
    russet = '#874A38'
    oxide = '#A03F2E'
    cream = '#E4D9BC'
    swan = '#F0E2C8'
    stone = '#BEAD92'
    grey = '#938F81'
    blue = '#597779'
    iron = '#453E39'
    shade = '#2F393A'
    mint = '#89AA98'
    green = '#557960'
    lamp = '#ACF3F6*2.8'

    def part(label):
        g.group('03 天鹅无线电厂', label)

    def box(x, y, z, a, b, c, mat):
        g.box((x, y, z), (a, b, c), mat)

    def loft(rings, mat, smooth=True, caps=True):
        # 环的正向沿放样路径。封底单列，以免平滑法线污染封口。
        n = len(rings[0])
        faces = []
        for j in range(len(rings) - 1):
            for i in range(n):
                a, b = j*n + i, j*n + (i+1) % n
                faces.append((a, b, b+n, a+n))
        g.face3([v for ring in rings for v in ring], faces, mat, smooth=smooth)
        if caps:
            g.poly(rings[0][::-1], mat)
            g.poly(rings[-1], mat)

    def oval(x, y, z, rx, ry, n=28):
        return [(x + rx*cos(i*2*pi/n), y + ry*sin(i*2*pi/n), z) for i in range(n)]

    def steelwindow(x, y, z, w, h, cols, rows, side=0, lit=False):
        # side=-1 为西面，+1 为东面，0 为正立面。
        def pane(u, v, d, a, b, c, mat):
            if side:
                box(x+side*d, y+u, z+v, c, a, b, mat)
            else:
                box(x+u, y-d, z+v, a, c, b, mat)
        pane(0, 0, 0.04, w, h, .10, shade if lit else '#425457')
        for i in range(cols+1):
            pane(w*(i/cols-.5), 0, .115, .067, h+.05, .08, iron)
        for i in range(rows+1):
            pane(0, h*(i/rows-.5), .106, w+.05, .066, .09, iron)
        pane(0, -.5*h-.07, .14, w+.19, .135, .28, stone)
        if lit:
            for i in range(cols//2):
                pane(w*((2*i+1)/cols-.5), .31*h, .098, w*1.42/cols, .079, .01, lamp)

    # 地铁贯通标高 15.70 至 21.10。两端完全放空，内墙仅设检修灯。
    part('预制梁柱与红砖车间')
    box(-39, 7.07, 7.68, 21.16, 14.36, 15.36, brick)
    for z in (.28, 3.88, 7.65, 11.44, 15.41):
        box(-39, 7.07, z, 21.46, 14.62, .34, grey)
    for f in range(4):
        z = 2.04 + 3.78*f
        for j in range(4):
            x = -46.95 + 5.30*j
            steelwindow(x, -.11, z, 4.41, 2.48, 5, 2, lit=(f+j) % 3 == 0)
        for j in range(3):
            for side in (-1,1):
                steelwindow(-39 + 10.58*side, 2.36+j*4.66, z, 3.74, 2.48, 4, 2, side, f == 2)
            box(-46+j*7, 14.29, z, 5.91, .13, 2.43, shade)
            for k in range(5):
                box(-48.55+j*7+k*1.28, 14.37, z, .08, .12, 2.45, iron)
    for i in range(5):
        box(-49.56+i*5.28, -.21, 7.73, .36, .34, 15.46, stone)
    box(-39, 11.84, 18.395, 21.2, 5.38, 5.79, grey)
    box(-39, 6.5, 21.375, 21.32, 6.17, .35, grey)
    box(-39, 3.62, 18.38, 21.22, .48, 5.84, iron)
    for j in range(5):
        x = -47.52+4.26*j
        box(x, 9.12, 18.37, .42, .24, 5.63, iron)
        box(x, 9.12, 20.25, 2.53, .09, .11, lamp)
        box(x, 14.56, 18.23, 3.86, .14, 3.73, blue)
        for k in range(3):
            box(x-1.05+1.05*k, 14.66, 18.23, .07, .10, 3.8, iron)
    for x in (-49.63,-28.37):
        for y in (3.67,9.32):
            box(x, y, 18.39, .51, .54, 5.84, stone)

    part('锯齿天窗与试制车间')
    box(-41.91, 1.14, 16.95, 15.24, 4.51, 3.0, brick)
    box(-41.91, 1.14, 18.47, 15.56, 4.78, .16, stone)
    for i in range(4):
        x = -49.53+i*3.81
        steelwindow(x+1.90, -1.115, 16.94, 3.22, 2.07, 4, 2, lit=i!=1)
        g.extrude([(x,-1.10,18.49),(x+3.80,-1.10,18.49),(x+3.80,-1.10,20.99)],
                  (0,4.58,0), blue)
        g.extrude([(x-.08,-1.3,18.51),(x+3.83,-1.3,21.06),
                   (x+3.83,-1.3,21.20),(x-.08,-1.3,18.65)], (0,4.89,0), '#728589')
        for j in range(1,5):
            ht = 2.46*j/4
            box(x+3.75*j/4,-1.17,18.49+ht/2, .08,.14,ht, iron)
        g.beam((x,-1.19,18.51), (x+3.83,-1.19,21.02), .074, iron)
    box(-31.35, 1.42, 18.425, 5.99, 4.04, 5.95, '#BCC9B4')
    box(-31.35, 1.42, 21.39, 6.14,4.36,.22, green)
    steelwindow(-31.35,-.6,16.74,4.95,1.62,5,2,lit=True)
    g.text('无线电厂',(-31.35,-.66,20.14),1.09,oxide)
    g.text('试制车间',(-31.35,-.66,18.87),.87,oxide)

    # 大体块沿横截面逐层收放，保留游船的扁圆船底和乳白船背。
    part('天鹅船体与翼板')
    rings = [oval(x, 6.93, z, rx, ry, 36) for z,x,rx,ry in
             [(21.36,-39.75,8.05,4.69), (21.87,-39.72,8.86,5.31),
              (22.93,-39.58,9.41,5.91), (24.15,-39.58,9.58,6.13),
              (25.30,-39.83,9.18,5.75), (26.23,-40.14,8.49,5.06),
              (27.16,-40.40,6.74,3.94), (27.8,-40.64,4.26,2.34),
              (28.05,-40.74,1.54,.72), (28.1,-40.74,.23,.16)]]
    loft(rings,swan)
    for s in (-1,1):
        # 褪色的红色涂带随曲面转折，两侧均处理。
        stripe = []
        for i in range(20):
            a = 1.72+1.38*i/19
            stripe.extend([(-39.58+9.63*cos(a),6.93+s*6.18*sin(a),24.15),
                           (-39.83+9.23*cos(a),6.93+s*5.80*sin(a),25.30)])
        faces = [(i, i+1, i+3, i+2) for i in range(0,38,2)]
        g.face3(stripe, faces if s==-1 else [f[::-1] for f in faces], '#AD5146', smooth=True)

    # 沿颈部中心线做旋转截面，前端收为头部。半径变化控制S形曲线。
    part('天鹅颈与喙')
    spine = [(-36.8,24.45,2.28),(-35.17,25.57,2.02),(-34.55,26.72,1.72),
             (-34.55,27.7,1.51),(-34.99,29.08,1.36),(-35.43,30.36,1.32),
             (-35.43,31.47,1.38),(-35.15,32.40,1.44),(-34.42,33.15,1.48),
             (-33.52,33.57,1.52),(-32.6,33.62,1.31),(-31.88,33.34,1.03),
             (-31.53,33.00,.66)]
    # 少量样条插值可避免颈侧出现僵硬的折角。
    samples = []
    for i in range(len(spine)-1):
        a,b,c,d = [spine[max(0,min(k,len(spine)-1))] for k in (i-1,i,i+1,i+2)]
        for j in range(3):
            t = j/3
            samples.append([.5*(2*m+(n-l)*t+(2*l-5*m+4*n-o)*t*t+(-l+3*m-3*n+o)*t*t*t)
                            for l,m,n,o in zip(a,b,c,d)])
    samples.append(spine[-1])
    y0 = 6.52
    curve = []
    for i,(x,z,r) in enumerate(samples):
        prev = samples[max(i-1,0)]
        nxt = samples[min(i+1,len(samples)-1)]
        dx,dz = nxt[0]-prev[0],nxt[1]-prev[1]
        norm = hypot(dx,dz)
        curve.append([(x-r*dz/norm*sin(a*pi/12),y0+1.06*r*cos(a*pi/12),
                       z+r*dx/norm*sin(a*pi/12)) for a in range(24)])
    loft(curve,swan)
    def bill(x,z,depth,height):
        return [(x,y0+depth*cos(a*pi/10),z+height*sin(a*pi/10)) for a in range(20)]
    loft([bill(-32.84,33.22,.91,.66),bill(-31.89,33.06,1.03,.78),
          bill(-31.46,32.79,.86,.61),bill(-30.59,32.34,.72,.44),
          bill(-29.23,31.73,.57,.28),bill(-28.47,31.41,.39,.19),
          bill(-28.27,31.40,.12,.095)], '#D86D2A')
    for s in (-1,1):
        g.sphere((-32.94,y0+s*1.485,33.62),(.354,.145,.366), '#232222', n=16,m=10)
        for i in range(3):
            g.beam((-33.16+.1*i,y0+s*1.52,33.76+.055*i),
                   (-33.57+.18*i,y0+s*1.51,34.0+.1*i),.038,iron)
        g.beam((-32.79,y0+s*1.45,33.57),(-31.92,y0+s*.91,33.12),.075,iron)
        g.beam((-31.51,y0+s*.81,32.53),(-28.60,y0+s*.34,31.36),.036,russet)

    # 从船体伸到外面的带窗调度室，挑板下端收进壳体。
    part('试制车间 · 挑窗')
    g.extrude([(-43.2,-1.18,23.46), (-43.2,3.0,21.58), (-43.2,3.0,23.5)],
              (7.9,0,0),stone)
    box(-39.25,.95,24.47,7.95,4.27,2.11,stone)
    steelwindow(-39.25,-1.185,24.54,7.59,1.56,8,2)
    for s in (-1,1):
        steelwindow(-39.25+s*3.975,.76,24.54,3.52,1.56,4,2,s)
    box(-39.25,.89,25.74,8.32,4.71,.44,green)
    box(-39.25,.89,25.96,8.47,4.84,.10,mint)
    for i in range(1,8):
        box(-43.20+.99*i,-1.31,24.51,.095,.22,1.99,stone)

    part('锅炉与红白烟囱')
    cx,cy = -47.14,16.53
    box(cx,cy,3.88,5.22,4.77,7.76,russet)
    def rchim(z):
        return 1.98 - (z-7.66)*.026
    heights = (7.66,27.4,30.45,33.5,36.55,39.6,42.65,44.31,44.72)
    for j,(a,b) in enumerate(zip(heights,heights[1:])):
        mat = iron if j==7 else cream if j%2 else '#AB4F3D'
        loft([oval(cx,cy,a,rchim(a),rchim(a)),oval(cx,cy,b,rchim(b),rchim(b))],
             mat,caps=False)
    g.cyl((cx,cy,44.52),rchim(44.52)*.992,.10,'#241F1D',n=28)
    # 两道爬梯护栏与一道检修平台。
    for h in (27.16,40.72):
        rad = rchim(h)+.6
        g.cyl((cx,cy,h),rad,.15,iron,n=24)
        rr = oval(cx,cy,h+.86,rad,rad,16)
        for i,p in enumerate(rr):
            g.beam(p,rr[i-1],.031,iron)
            g.beam(p,(p[0],p[1],h),.029,iron)
        g.cyl((cx+rad,cy,h+1.04),.13,.3,'#FD3021*4',n=10)
    for off in (-.28,.28):
        g.beam((cx+off,cy-rchim(7.7)-.16,7.7),(cx+off,cy-rchim(44.6)-.16,44.6),.04,iron)
    for i in range(72):
        z = 7.9+.51*i
        box(cx,cy-rchim(z)-.16,z,.57,.057,.056,iron)
    for j in range(2):
        x = -29.06-.60*j
        top = 14.7-.6*j
        g.beam((x,-.8,.18),(x,-.8,top),.185,blue)
        g.beam((x,-.8,top),(-37.88,-.8,top),.185,blue)
        g.beam((-37.88,-.8,top),(-37.88,.38,top),.185,blue)
        for z in (3.92,7.68,11.49):
            box(x,-.44,z,.48,.84,.18,iron)
            g.cyl((x,-.8,z),.248,.18,russet,n=12)
