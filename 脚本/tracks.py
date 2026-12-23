"""穿楼地铁。坐标以米计，轨面在 16 米，站线从影院横贯至右侧住宅。"""
from math import pi


def build(g):
    group = '04 穿楼地铁'
    axis = 6.5
    cement, face, shade = '#999589', '#BBB5A5', '#726F66'
    iron, dark, rust = '#454842', '#252C2E', '#85543F'
    teal, ivory = '#3E918B', '#EDDBB4'

    def part(name):
        g.group(group, name)

    def box(x, y, z, w, d, h, mat):
        g.box((x, axis+y, z), (w,d,h), mat)

    def profile(x, length, outline, mat):
        g.extrude([(x,axis+y,z) for y,z in outline], (length,0,0), mat)

    # 隧道中仅保留薄承台与钢轨；露天高架从影院洞口接至住宅。
    part('轨道 · 穿楼段与露天段')
    box(-12.75,0,15.595,76.5,4.46,.15,shade)
    for i in range(116):
        box(-50.67+.66*i,0,15.739,.21,2.46,.139,cement)
    for s in (-1,1):
        y = s*.7175
        box(-12.75,y,15.893,76.5,.061,.17,iron)
        box(-12.75,y,15.973,76.5,.109,.054,'#999E98')
        box(-12.75,1.94*s,15.735,76.5,.25,.135,cement)

    part('桥墩与预应力箱梁')
    profile(-2,16,[(-2.34,15.56),(-2.34,15.10),(-1.63,14.82),
                   (-1.29,14.16),(1.29,14.16),(1.63,14.82),
                   (2.34,15.10),(2.34,15.56)],cement)
    box(4.5,0,6.18,1.69,1.86,12.36,cement)
    box(4.5,0,.33,1.98,2.13,.66,shade)
    profile(3.59,1.82,[(-.93,12.32),(-1.90,13.56),(-1.90,13.97),
                       (1.90,13.97),(1.90,13.56),(.93,12.32)],face)
    for s in (-1,1):
        box(4.5,.94*s,14.065,1.40,.65,.208,iron)
        box(6,2.26*s,15.62,16,.20,.88,face)
        box(6,2.26*s,16.08,16,.23,.09,shade)
        box(6,2.27*s,16.68,16,.077,.079,rust)
        box(6,2.27*s,16.33,16,.049,.046,iron)
        for i in range(17):
            box(-1.92+.99*i,2.27*s,16.405,.055,.055,.59,rust)
        for i in range(1,8):
            box(-2+2*i,2.365*s,15.616,.024,.018,.873,shade)
    for x in (-1.14,2.83,6.82,10.82,13.5):
        box(x,0,14.68,.11,3.19,1.02,shade)
        box(x,0,14.08,1.49,.096,.095,'#C4F4F4*2')

    def car(cx, direction, index):
        # 两节车厢镜像，司机室分别设于编组两端。
        part(('首车' if direction==1 else '尾车')+' · 车体与车顶')
        def along(u):
            return cx+direction*u

        # 箱形车底、弧顶只封上下两面，窗下腰板和车门均按净洞口拼接。
        profile(cx-7.25,14.5,
                [(-1.29,16.90),(-1.47,17.13),(-1.47,17.17),
                 (1.47,17.17),(1.47,17.13),(1.29,16.90)],teal)
        profile(cx-7.25,14.5,
                [(-1.47,19.50),(-1.395,19.75),(-1.23,19.93),
                 (-.98,20.00),(.98,20.00),(1.23,19.93),
                 (1.395,19.75),(1.47,19.50)],ivory)
        profile(cx-7.20,14.4,
                [(-1.37,19.83),(-1.15,20.03),(-.68,20.105),
                 (.68,20.105),(1.15,20.03),(1.37,19.83)],'#60645F')
        for u in (-4.88,-.9,3.26):
            box(along(u),0,20.225,2.52,1.60,.26,'#77796F')
            box(along(u),0,20.369,2.18,1.43,.038,iron)
            for j in range(9):
                box(along(u-.93+.23*j),0,20.40,.057,1.39,.04,'#8C8D83')
        box(cx,0,16.875,14.35,2.65,.18,dark)
        for u in (-2.25,.15,2.1):
            box(along(u),0,16.51,1.69,1.87,.50,iron)
        for u in (-5.12,5.12):
            box(along(u),0,16.57,2.77,1.93,.39,dark)
            for q in (-.91,.91):
                wx = along(u+q)
                for s in (-1,1):
                    g.beam((wx,axis+.61*s,16.375),(wx,axis+.83*s,16.375),
                           .375,iron,n=16)
                    g.beam((wx,axis+.84*s,16.375),(wx,axis+.93*s,16.375),
                           .15,'#676B67',n=12)
                    box(wx,s*.99,16.5,.39,.19,.31,'#484D4A')

        import train_rooms
        train_rooms.car(g,cx,axis,direction,index)
        # 司机室的雨刮、头灯及终点路牌。
        part(('首车' if direction==1 else '尾车')+' · 车灯与路牌')
        for s in (-1,1):
            g.beam((along(7.341),axis+.61*s,18.348),
                   (along(7.341),axis+1.13*s,18.70),.016,iron)
            lamp = '#FFE1A4*6' if direction==1 else '#FF301E*6'
            g.beam((along(7.25),axis+s*1.06,17.78),
                   (along(7.328),axis+s*1.06,17.78),.17,iron,n=16)
            g.beam((along(7.326),axis+s*1.06,17.78),
                   (along(7.35),axis+s*1.06,17.78),.125,lamp,n=16)
        box(along(7.355),0,19.658,.027,1.26,.28,dark)
        g.text('新村',(along(7.381),axis,19.663),.186,
               '#FFD682*1.8',angle=direction*pi/2)
        box(along(7.19),0,16.684,.45,.46,.26,iron)

    car(2.75,1,0)
    car(-12.05,-1,1)
    part('编组 · 风挡连接')
    # 风挡连通两节客室，能从编组一端望至另一端。
    box(-4.65,0,17.08,.30,2.42,.22,dark)
    box(-4.65,0,19.37,.30,2.42,.20,dark)
    for s in (-1,1):
        box(-4.65,s*.94,18.23,.30,.54,2.08,dark)
        for x in (-4.75,-4.65,-4.55):
            box(x,s*1.22,18.23,.045,.13,2.31,iron)


def east_station(g):
    from train_rooms import station
    station(g)
