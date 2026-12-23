"""角窗后的次卧和书房。坐标原点在临窗外墙和地坪相交处。"""
from random import Random


def furnish(g, center, inward, width, depth, seed, on):
    rng = Random(seed)
    x0, y0, z0 = center
    dx, dy = inward
    # 同一套家具可镜像，东西两侧和北侧都使用实际窗墙方向。
    flip = rng.choice((-1, 1))
    ux, uy = dy * flip, -dx * flip
    reach, back = width * .5 - .275, depth - .14
    walnut, dark, paper = '#654433', '#293435', '#E0D6B8'
    timber = rng.choice(('#9F6643', '#935C39', '#AD7953'))
    fabric = rng.choice(('#6E9894', '#B97867', '#58818A', '#909765'))
    covers = (paper, '#913E34', '#497E7C', '#B4894D', '#4A5F74')
    study = rng.random() < .43

    def p(u, v, z):
        return x0+ux*u+dx*v, y0+uy*u+dy*v, z0+z

    def box(u, v, z, w, d, h, c):
        g.box(p(u, v, z + h*.5), (w, d, h) if dy else (d, w, h), c)

    def panel(u, v, z, w, h, c, flat=False):
        # 柜门、书脊和收录机面板均有厚度，床品花纹跟随被面。
        if flat:
            box(u,v,z-.003,w,h,.004,c)
        else:
            box(u,v-.009,z,w,.021,h,c)

    # 门旁留足走道，高柜与行李箱仅靠近后墙。
    cw = min(.94, reach - .61)
    cx, cy = -reach+cw*.5, back-.52
    box(cx, cy+.26, 0, cw, .52, 1.91, walnut)
    if study:
        for row in range(3):
            level = .712+row*.386
            box(cx,cy-.023,level,cw-.067,.046,.337,dark)
            step = (cw-.09)/6
            for i in range(5):
                height=rng.uniform(.205,.32)
                bx=cx+step*(i-2.12)
                box(bx,cy-.062,level,step*.91,.081,height,rng.choice(covers))
                box(bx,cy-.104,level+.066,step*.9,.006,.015,paper)
            box(cx,cy-.043,level-.024,cw,.115,.024,timber)
        panel(cx, cy-.006, .07, cw-.07, .55, timber)
    else:
        for sign in (-1, 1):
            panel(cx+sign*cw*.234, cy-.006, .09, cw*.448, 1.74, timber)
            panel(cx+sign*.054, cy-.013, .86, .025, .16, paper)
        box(cx, cy+.26, 1.91, cw*.91, .423, .234, '#657967')
        for sign in (-1, 1):
            panel(cx+sign*cw*.30, cy+.043, 1.91, .038, .234, walnut)

    # 窗边写字台、双侧板与木靠背椅。朝内坐，留出门边通道。
    x, y = reach-.313, min(depth*.42, depth-1.45)
    box(x, y, .711, .621, 1.294, .062, timber)
    for sign in (-1, 1):
        box(x, y+sign*.574, 0, .56, .06, .711, walnut)
    box(x, y+.373, .49, .56, .335, .221, walnut)
    seat = x-.54
    box(seat, y-.046, .399, .414, .419, .067, fabric)
    for sign in (-1, 1):
        box(seat+sign*.17, y-.046, 0, .048, .365, .4, walnut)
    box(seat-.181, y-.046, .466, .047, .37, .405, timber)
    if study:
        # 九十年代米黄显像管显示器、卧式机箱和键盘，屏幕面向椅子。
        box(x+.058, y-.053, .773, .441, .47, .135, paper)
        box(x+.058, y-.053, .908, .396, .433, .365, '#C3B899')
        box(x-.148, y-.053, .956, .019, .369, .272, '#8DB4AF*0.36' if on else dark)
        box(x-.236, y-.053, .774, .133, .482, .034, paper)
        # 老式收录机放在侧窗下的矮柜上，旁边是磁带盒。
        left, front = -reach+.51, y-.28
        box(left, front+.30, 0, 1.012, .60, .673, timber)
        panel(left, front-.01, .07, .922, .52, walnut)
        box(left, front+.261, .673, .721, .223, .31, dark)
        for sign in (-1, 1):
            panel(left+sign*.231, front+.142, .708, .18, .201, '#485554')
        panel(left, front+.139, .746, .208, .111, '#978E78')
        panel(left, front+.142, .893, .224, .036, '#7C9D96')
    else:
        # 木床和折好的毛巾被。窄房间缩短床尾，不侵入门前净空。
        w = min(1.168, reach-.08)
        left = -reach+w*.5
        end = min(depth-.78, depth*.51+1.13)
        length = min(2.02, end-.417)
        mid = end-length*.5
        box(left, mid, 0, w, length, .31, walnut)
        box(left, mid-.038, .31, w-.018, length-.076, .135, paper)
        box(left, end-.038, .31, w, .076, .56, timber)
        box(left, end-.29, .445, .693, .346, .092, '#F2E4CA')
        box(left, mid-.248, .445, w-.01, length-.496, .117, fabric)
        box(left, end-length+.199, .562, w-.1, .325, .109, '#C9AE85')
        for i in range(4):
            for j in range(2):
                panel(left+(i-1.5)*.242, mid-.30+j*.209, .566, .129, .079, paper, True)
        for i in range(3):
            box(x, y+.368, .773+i*.061, .244, .329, .061, rng.choice(covers))
        panel(x, y-.24, .776, .305, .34, paper, True)
