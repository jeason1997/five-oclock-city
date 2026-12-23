"""南站的两层换乘厅、波形客运月台与上盖宿舍。"""
from math import sin,cos,pi
import train_rooms


def build(g):
    green = '#287567'
    jade = '#7DA093'
    red = '#AE4437'
    cream = '#E9DABF'
    sand = '#BEB29B'
    glass = '#34494E'
    slate = '#536569'
    iron = '#393B39'
    light = '#F8CF7F*1.7'

    def part(name):
        g.group('19 南站客运场',name)

    def b(x,y,z,w,d,h,c):
        g.box((x,y,z),(w,d,h),c)

    def strip(x,y,z,w,h,n,back=False,c=glass):
        sg=1 if back else -1
        b(x,y+.045*sg,z,w,.12,h,c)
        for i in range(1,n):
            b(x-w*.5+w*i/n,y+.12*sg,z,.11,.13,h,cream)

    train_rooms.bus_hall(g)
    b(93,-52.05,.29,10,2.1,.32,sand)
    b(72,-53.31,9.46,27.67,.48,3.01,red)
    g.text('城南公共汽车总站',(72,-53.62,9.5),2.42,cream)
    b(92.69,-51.28,4.47,10.37,.42,2.29,green)
    g.text('长途售票',(92.69,-51.54,4.52),1.64,cream)
    b(69,-36,5.47,5.29,.42,4.05,red)
    g.text('巴士',(69,-35.69,5.45),1.92,cream,angle=pi)
    for x in [58.6,63.5,68.4,73.3,78.2,83.1,87.65,92.5,97.48]:
        y=-52.97 if x<88 else -51.15
        b(x,y,4,.32,.61,8,cream)

    part('转角调度舱与绿底灯牌')
    # 比主楼低一截的飞檐调度舱。
    X,Y=91.8,-48.7
    for z,r,h,c in ((12.47,4.2,.45,green),(14.49,3.1,3.7,sand),
                     (16.54,5.56,.55,cream),
                     (19.56,5.81,.7,green),(20.01,5.39,.21,cream)):
        # 西侧与宿舍紧邻，挑檐到达墙边即收口。
        if r>4.8:
            g.extrude([(X+max(-4.804,r*cos(i*pi/8)),Y+r*sin(i*pi/8),z-h*.5) for i in range(16)],
                      (0,0,h),c)
        else:
            g.cyl((X,Y,z),r,h,c,16)
    for i in range(16):
        u,v=cos(i*pi/8),sin(i*pi/8)
        g.beam((X+u*2.83,Y+v*2.83,13.79),(X+max(-4.548,u*5.26),Y+v*5.26,16.46),.26,sand)
        b(X+u*4.68,Y+v*4.68,17.99,.21,.21,2.56,cream)
    train_rooms.dispatch(g,X,Y)
    for x in (90.4,94.1):
        b(x,-48.5,21.44,.21,.3,3.15,iron)
    b(92.25,-48.52,22.96,8.21,.42,3.62,green)
    g.text('南方可乐',(92.25,-48.86,22.97),1.6,cream)
    g.text('南方可乐',(92.25,-48.18,22.97),1.6,cream,angle=pi)

    part('上盖家属楼与半圆梯间')
    for x,y,w,d,n,c in [(73,-43,12.8,12.78,6,'#D5BE9F'),(83,-42.26,7.81,11.68,4,'#BF836B')]:
        H=12.2+2.83*n
        b(x,y,12.2+1.415*n,w,d,2.83*n,c)
        for i in range(n):
            z=13.62+2.83*i
            strip(x,y-d/2,z,w-.94,1.98,round(w/1.62))
            strip(x,y+d/2,z,w-1.3,1.75,round(w/1.8),True)
            for j in (-1,1):
                for side in (-1,1):
                    b(x+w*.5*side,y+j*2.9,z,.13,3.92,1.8,slate)
            b(x,y-d/2-.54,z-.96,w+.13,1.56,.86,cream)
            b(x,y-d/2-.54,z-.49,w+.13,1.6,.14,green)
            b(x,y-d/2-.32,z+1.16,w+.26,1.31,.19,sand)
            for j in range(round(w/3)+1):
                b(x-w/2+w*j/round(w/3),y-d/2-.94,z,.17,.56,2.68,c)
        b(x,y,H,w+.5,d+.5,.37,cream)
        b(x-1.39,y+.5,H+1.44,4.6,5,2.62,jade)
        for dy in (-1.7,1.7):
            g.cyl((x+w*.31,y+dy,H+1.2),1.17,2.26,slate)
    g.cyl((79.1,-48.61,21.83),2.38,19.29,cream,16)
    for i in range(6):
        z=13.53+2.83*i
        g.cyl((79.1,-48.61,z+.41),2.44,1.24,glass,16)
        g.cyl((79.1,-48.61,z-.52),2.51,.47,sand,16)
    g.cyl((79.1,-48.61,31.66),2.86,.46,green)
    b(66.63,-50.36,22.64,3.15,.59,12,green)
    g.text('公交宿舍',(66.63,-50.74,22.61),2.22,cream,True)

    part('八线波浪雨篷及站台')
    b(78,-62.02,.069,41.55,21.88,.15,'#626360')
    b(78,-55.45,.29,41.35,5.09,.32,sand)
    for i in range(8):
        x=58+5*i
        b(x,-60.21,.32,.83,8.92,.39,cream)
        b(x,-56.96,2.94,.31,.32,5.38,green)
        for s in (1,-1):
            g.beam((x,-56.96,3.47),(x,-56.96+s*3.48,5.48),.13,green)
        def roof(j):
            return x+5*j/8,5.43+1.54*sin(pi*j/8)
        for j in range(8):
            a,h=roof(j)
            u,k=roof(j+1)
            g.extrude([(a,-60.7,h),(u,-60.7,k),(u,-52.92,k),(a,-52.92,h)],(0,0,.23),cream if i%2==0 else jade)
            g.beam((a,-60.72,h),(u,-60.72,k),.136,green,6)
        b(x+2.5,-60.48,6.31,1.48,.24,1.16,red)
        g.text(str(i+1),(x+2.5,-60.66,6.32),.92,cream)
        b(x+2.5,-59.32,6.17,2.85,.21,.14,light)
        b(x,-68.23,.155,.14,6.77,.04,cream)
    b(98,-56.96,2.94,.32,.32,5.38,green)
    b(98,-60.21,.32,.83,8.92,.39,cream)

    def bus(i,y,c,code):
        part(code+' 路 · 南站始发')
        x=60.5+5*i
        train_rooms.bus(g,x,y,.144,c,code)
    for j,y,c,number in [(0,-63.68,red,'12'),(2,-65.28,green,'65'),(3,-63.37,'#BF8139','9'),(6,-65.63,red,'103'),(7,-64.45,green,'23')]:
        bus(j,y,c,number)
