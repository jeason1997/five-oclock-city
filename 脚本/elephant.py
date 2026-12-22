"""电影院侧楼顶的粉色水刷石象滑梯。轮廓挤出留空腹拱，象鼻内侧设置弧形滑道。"""
from math import cos, sin, pi


def _curve(start, *segments, steps=9):
    pts=[start]
    for p, q, end in segments:
        for i in range(1,steps+1):
            t=i/steps
            s=1-t
            pts.append(tuple(s**3*a+3*s*s*t*b+3*s*t*t*c+t**3*d
                             for a,b,c,d in zip(start,p,q,end)))
        start=end
    return pts


def build(g,base_x=-26,base_y=-5,base_z=4,scale=1):
    def point(x,y,z):
        return (base_x+x*scale, base_y+y*scale, base_z+z*scale)

    def slab(pts,y,depth,col):
        g.extrude([point(x,y,z) for x,z in pts],(0,depth*scale,0),col)

    def inset(pts,side,start,depth,col):
        slab(pts,start*side,depth*side,col)

    g.group('05 象滑梯' if scale==1 else '16 中山公园','水刷石象身与腹拱')
    # 两片完整侧墙之间设抛光水泥滑道。
    body=[(.18,0)]+_curve((.18,5.47),
        ((.22,7.00),(.80,7.66),(2.77,7.80)),
        ((3.64,10.15),(6.65,10.68),(7.67,7.57)),
        ((8.16,6.06),(9.78,3.75),(11.22,2.70)),
        ((12.32,1.86),(13.8,1.70),(13.92,.96)))
    body+=[(13.92,0),(12.41,0)]
    body+=_curve((12.41,.055),
        ((10.05,.67),(8.80,3.28),(7.52,4.41)),
        ((7.22,4.65),(6.99,4.62),(6.99,3.94)))
    body+=[(6.99,0),(5.54,0)]
    tunnel=_curve((5.54,2.39),((5.54,4.52),(2.27,3.76),(2.27,1.84)))+[(2.27,0)]
    body+=tunnel
    for side in [-1,1]:
        inset(body,side,1.32,.46,'#C77F82')
    # 腹拱贯穿整个厚度，拱下允许通行。
    arch=[(.19,0),(4.3,5.37),(6.98,5.37),(6.98,0),(5.54,0)]+tunnel
    slab(arch,-1.32,2.64,'#AD6668')
    g.group('05 象滑梯' if scale==1 else '16 中山公园','后梯及象鼻滑道')
    # 由后端嵌入式踏步登上滑道，前端收成平缓的圆弧。
    for i in range(24):
        g.box(point(.29+.21*i,0,.145+.277*i),(.21*scale,2.64*scale,.29*scale),'#CF9F95')
    g.box(point(5.78,0,6.48),(1.12*scale,2.64*scale,.33*scale),'#DCB5A4')
    chute=_curve((6.34,6.645),
        ((7.83,6.645),(8.33,4.45),(9.87,2.82)),
        ((11.29,1.32),(11.86,.34),(13.92,.34)),steps=18)
    under=[(x,z-.29) for x,z in chute[::-1]]
    slab(chute+under,-1.32,2.64,'#E6C1AF')
    for side in (-1,1):
        pts=[point(x,1.32*side,z) for x,z in chute]
        for a,b in zip(pts,pts[1:]):
            g.beam(a,b,.052,'#D4918B',n=6)

    g.group('05 象滑梯' if scale==1 else '16 中山公园','眼睛耳朵和象牙镶嵌')
    # 两侧都做浅浮雕，镜头从另一面看时仍可辨认轮廓。
    ear=_curve((4.26,8.43),
        ((4.13,9.49),(2.62,8.97),(2.35,7.84)),
        ((2.08,6.63),(2.87,6.73),(3.15,5.55)),
        ((3.44,4.43),(4.76,4.73),(4.48,6.27)),
        ((4.38,6.99),(4.12,7.42),(4.26,8.43)))[:-1]
    ear=[(x+.21,z-.16) for x,z in ear]
    eye=_curve((5.09,7.73),
        ((5.65,8.36),(6.43,8.39),(6.95,7.42)),
        ((6.20,7.30),(5.57,7.3),(5.09,7.73)))[:-1]
    iris=[(6.07+.215*cos(i*pi/14),7.746+.36*sin(i*pi/14)) for i in range(28)]
    tusk=_curve((5.72,6.55),
        ((6.00,5.66),(6.95,5.39),(8.02,5.78)),
        ((7.32,5.80),(6.43,6.20),(6.15,6.86)))
    for side in (-1,1):
        for polygon,ox,oz,col in [(ear,3.49,6.9,'#EDD7C3'),
                                  (eye,6.0,7.72,'#F9E9CC'),
                                  (tusk,6.72,6.09,'#F1DFC0')]:
            outline=[(ox+(x-ox)*1.051,oz+(z-oz)*1.071) for x,z in polygon]
            inset(outline,side,1.78,.032,'#8C5050')
            inset(polygon,side,1.812,.066,col)
        inset(iris,side,1.878,.015,'#583D42')
