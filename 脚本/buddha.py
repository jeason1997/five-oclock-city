"""医院楼缝内的佛头。米制，原点坐标可在 build 的局部坐标变换处统一修改。"""
from math import sin, cos, exp, pi, sqrt, radians
from bisect import bisect_right


# 高度、左右半径、前后半径、截面中心进深。控制点之间用三次插值保证轮廓平滑。
_SECTIONS = [
    (4.0, 2.60, 3.60, -1.7), (4.65, 3.75, 5.05, -1.74),
    (5.65, 5.28, 6.05, -1.03), (7.55, 6.56, 6.93, -.34),
    (10.0, 7.47, 7.40, .15), (13.2, 8.06, 7.65, .42),
    (16.4, 8.27, 7.78, .51), (19.0, 8.28, 7.86, .47),
    (21.5, 8.12, 7.65, .44), (23.75, 7.12, 6.75, .50),
    (26.0, 5.30, 5.00, .50), (28.15, 2.10, 2.00, .50),
]
_LEVELS = [p[0] for p in _SECTIONS]


def _profile(z):
    i = max(0, min(bisect_right(_LEVELS, z) - 1, len(_LEVELS) - 2))
    a, b = _SECTIONS[i], _SECTIONS[i + 1]
    prev, nxt = _SECTIONS[max(0, i - 1)], _SECTIONS[min(i + 2, len(_LEVELS) - 1)]
    dz = b[0] - a[0]
    t = (z - a[0]) / dz
    return tuple(a[k] + (b[k] - a[k]) * t*t*(3 - 2*t)
                 + dz*t*(1-t)*((1-t)*(b[k]-prev[k])/(b[0]-prev[0])
                               - t*(nxt[k]-a[k])/(nxt[0]-a[0])) for k in (1, 2, 3))


def _bell(x):
    return exp(-x*x)


def _lash(x):
    t = (x - 1.11) / 4.94
    return 15.85 + .43*t - .76*sin(pi*t)


def _brow(x):
    t = (x - .77) / 5.46
    return 17.53 + .48*t + .64*sin(pi*t)


def _lip(x):
    return 8.45 + .15*_bell((x-.57)/.48) + .39*(x/2.26)**2


def _skin(x, z):
    """局部表面到轴线的进深。肩眉、鼻翼、颊、唇和颏与面胚连续。"""
    x = abs(x)
    cheek = .75*_bell((x-4.44)/2.65)*_bell((z-12.7)/2.35)
    orbit = _bell((x-3.52)/2.43)
    eye = -.40*orbit*_bell((z-15.83)/1.34)
    eye += orbit*(.43*_bell((z-_lash(x)-.47)/.57)
                  + .30*_bell((z-_lash(x)+.57)/.42)
                  + .53*_bell((z-_brow(x)+.12)/.65))
    nose = 1.42*_bell(x/.98)*_bell((z-14.48)/3.57)
    nose += 1.60*_bell(x/.97)*_bell((z-12.21)/.97)
    nose += 1.12*_bell((x-1.14)/.59)*_bell((z-11.90)/.68)
    nose += .35*_bell(x/.35)*_bell((z-11.54)/.57)
    nose -= .30*_bell((x-.83)/.30)*_bell((z-11.55)/.22)
    delta = z-_lip(x)
    mouth = .61*_bell(x/3.2)*_bell((z-9.5)/2.0)
    mouth += _bell((x/2.03)**2)*(.41*_bell((delta-.36)/.37)
                                  + .56*_bell((delta+.45)/.40)
                                  - .14*_bell(delta/.18))
    mouth += .73*_bell(x/2.0)*_bell((z-6.28)/1.13)
    return cheek + eye + nose + mouth


def _front_y(x, z, section=None):
    rx, ry, cy = section or _profile(z)
    u2 = min(1, (x / rx)**2)
    return cy - ry*sqrt(1-u2)*(1+.23*u2) - _skin(x,z)*min(1., (1-u2)*4)


def build(g):
    a = radians(15)
    c, s = cos(a), sin(a)

    def p(x, y, z):
        return 30+c*x-s*y, 5+s*x+c*y, z

    def grid(rows, color, wrap=True, reverse=False, ends=False):
        n = len(rows[0])
        verts = [v for row in rows for v in row]
        faces = []
        for j in range(len(rows)-1):
            for i in range(n if wrap else n-1):
                k, m = j*n+i, j*n+(i+1)%n
                faces.append((k,m,m+n,k+n))
        if ends:
            faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
        if reverse:
            faces = [face[::-1] for face in faces]
        g.face3(verts, faces, color, smooth=True)

    g.group('02 佛像','石台及颈座')
    for z, r, h, col in [(0.46,6.35,.92,'#63635F'), (1.16,5.95,.48,'#9B8A77'),
                         (1.98,5.47,1.16,'#746E66'), (2.81,5.75,.5,'#A89178'),
                         (4.58,5.15,3.04,'#A98772')]:
        g.cyl(p(0,-.35,z),r,h,col,n=32)

    g.group('02 佛像','砂岩面胚')
    # 眼鼻处略加密，后脑只保留轮廓线。
    angles = [-pi/2 + pi*i/124 for i in range(124)] + [pi/2 + pi*i/32 for i in range(32)]
    rows = []
    for j in range(154):
        z = 4.0+j*.125 if j < 144 else 22+(j-144)*.6
        section = _profile(z)
        rx,ry,cy = section
        rows.append([p(rx*sin(u),_front_y(rx*sin(u),z,section) if cos(u)>0 else cy-ry*cos(u),z)
                     for u in angles])
    grid(rows, '#AC9984', ends=True)

    # 各层嵌在面部曲面上，目光以窄条分段蓝光模拟旧点阵屏。
    def inlay(side, x0, x1, curve, width, color, depth, steps=42, height_shift=0):
        def point(i,r):
            t = i/steps
            x = x0+(x1-x0)*t
            z = curve(x)+height_shift+width(t)*r*.5
            return p(side*x, _front_y(x,z)-depth, z)
        grid([[point(i,r) for i in range(steps+1)] for r in (-1,0,1)],
             color, False, side<0)

    g.group('02 佛像','眉眼和唇线')
    for side in (-1,1):
        inlay(side,.77,6.23,_brow,lambda t:.04+.46*sin(t*pi)**.74*(1.24-.50*t),
              '#504440',.052)
        inlay(side,.99,6.24,_lash,lambda t:.04+.83*sin(t*pi)**.47,'#423637',.048)
        inlay(side,1.08,6.11,_lash,lambda t:.012+.15*sin(t*pi),
              '#837565',.042,height_shift=.50)
        inlay(side,.32,1.35,lambda x:11.50+.16*sin(pi*(x-.32)/1.03),
              lambda t:.014+.18*sin(t*pi),'#704D42',.071,steps=18)
        inlay(side,0,2.18,_lip,lambda t:.012+.087*(1-t*t),'#704439',.08)
        inlay(side,0,2.10,_lip,lambda t:.018+.20*(1-t*t),'#926F5B',.06,height_shift=.22)
        inlay(side,0,1.72,_lip,lambda t:.02+.20*(1-t*t),'#916F58',.07,height_shift=-.29)
    g.group('02 佛像','蓝光眼睑')
    palette = ['#0C39FF*2.3','#1046FF*2.4','#096BFF*2.4','#15B6FF*2.5','#05D9FF*2.9']
    for side in (-1,1):
        n = 24
        for i in range(n):
            x0,x1 = 1.28+4.46*i/n,1.28+4.46*(i+.985)/n
            index = min(4,int(1.6+1.28*cos(1.8*pi*(i/n-.29))+.9*sin(i*4.1)+.5*cos(i*2.1)))
            inlay(side,x0,x1,_lash,lambda t:.16+.47*sin(pi*(i+t)/n)**.54,
                  palette[max(index,0)],.095,steps=3)

    g.group('02 佛像','耳轮与长耳垂')
    for side in (-1,1):
        rows=[]
        # 闭合截面由背面走向外耳轮，再内收形成耳窝。
        for r,d in [(.07,-.28),(.67,-.45),(.93,-.23),(1.,.14),(.99,.40),(.91,.71),
                    (.82,.78),(.75,.63),(.68,.30),(.57,.12),(.46,.32),(.33,.38),(.07,.20)]:
            row = []
            for i in range(44):
                t = 2*pi*i/44
                h = r*sin(t)
                wid = 1.98*(1+.18*h-.33*_bell((h+.34)/.32))
                X = r*cos(t)*wid + .53*h
                Y = d + .55*_bell((h+.72)/.28)
                row.append(p(side*(8.00+.74*X+.67*Y), -.76+.67*X-.74*Y,14.02+6.52*h))
            rows.append(row)
        grid(rows,'#A18B77',True,side<0,True)

    # 每个螺发凸起用同心环调制出一条螺旋棱。环数随头顶纬度递减。
    g.group('02 佛像','青黑发冠')
    def cap(u,v):
        cu,su = cos(u),sin(u)
        fall = max(0., min(1., (.62-cu)/.49))
        # 鬓角下降时随之平移纬线的起点，避免耳后被颅面穿出。
        angle = v - (1-2*v/pi)*.54*fall*fall*(3-2*fall)
        cv = cos(max(0,angle))
        z = 21.48 + 7.93*sin(angle) - cv*cv*.26*cos(4*u)
        return 8.43*su*cv, .43-8.02*cu*cv*(1+.225*su*su*cv),z

    grid([[p(*cap(2*pi*i/72,1.557*j/21)) for i in range(72)] for j in range(22)],
         '#313337',ends=True)
    g.group('02 佛像','螺发')
    for j in range(13):
        v = .027+j*.126
        cv,sv = cos(v),sin(v)
        count=max(3,round(48*cv))
        for k in range(count):
            u = 2*pi*(k+.27*(j%2))/count
            cu,su=cos(u),sin(u)
            x,y,z = cap(u,v)
            rows=[]
            tall = .56+.14*max(0.,min(1.,(.62-cu)/.49))
            for ri in range(8):
                r=1-ri/7.2
                row=[]
                for i in range(11):
                    t=2*pi*i/11
                    out=.49*sqrt(1-r*r)-.065+.087*sin(12*r-t)*sin(pi*r)**.55
                    horizontal=.587*r*cos(t)
                    up=tall*r*sin(t)
                    radial=out*cv-up*sv
                    row.append(p(x+cu*horizontal+su*radial,
                                 y+su*horizontal-cu*radial,z+sv*out+cv*up))
                rows.append(row)
            grid(rows, ['#414247','#434345','#404146','#444548'][(j+k*3)%4],ends=True)
