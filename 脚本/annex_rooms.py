"""坡地配楼里的小房间。按建筑用途挑选不同工序，避免一套家具平铺整楼。"""
from math import pi, sin, cos

wood='#935C41'
oak='#B98C5E'
dark='#523832'
iron='#374245'
cream='#E5D7B9'
ivory='#EBE4CF'
mint='#609086'
teal='#375F5C'
ink='#1F3438'
rust='#9F4536'
gold='#CF9C54'
blue='#455F73'
lamp='#FFDB97*1.54'


def program(name):
    for keys,items in (
        ('礼堂 录像 影院','检票 试映 放映 化妆'),
        ('无线 广播 电话','话务 磁带 检修 调度'),
        ('医院 病房 住院','分诊 病房 药柜'),
        ('旅社 招待所','登记 客房 茶座 洗衣'),
        ('制衣 夜校 体校 文化站','黑板 缝纫 读报'),
        ('洗衣 浴','更衣 洗衣 登记'),
        ('药房 五交 百货','柜台 药柜 仓单'),
        ('冷饮','冰室'),
        ('机修 钟表 机械','检修 车床 仓单 调度 磁带'),
        ('糖厂 鞋厂 烟楼','库房 缝纫 车床 仓单'),
        ('图书 书店 档案 打印','借阅 印刷 读报 目录 装订'),
        ('粮库 粮栈 茶仓 冷库 仓库','仓单 库房 称量 目录 车床'),
        ('测候','观测 调度 读报 磁带 检修'),
        ('调度 二轻','调度 目录 话务')):
        if any(k in name for k in keys.split()):return items.split()
    return ['仓单','检修','读报']


def furnish(g,p,b,use,r,d,h,rng,edge):
    """原点在窗墙中点，正方向指向室内，后门通内部走廊。"""
    warm=use in ('放映','试映','化妆','茶座','客房','冰室','读报','借阅','登记','检票')
    wall=rng.choice(('#E0D6B9','#D6D1BC','#D8DACA'))
    dado=rng.choice(('#749187','#8B9C87','#799395','#73978E')) if not warm else rng.choice(('#86614F','#94644C','#85745D'))
    # 三面墙沿洞口收边。转角处让出侧窗，后门、木压条与乳胶漆墙裙同一标高。
    b(0,d-.062,0,r*2,.124,h,wall)
    b(0,d-.14,0,r*2,.04,1.02,dado)
    b(0,d-.161,1.01,r*2,.057,.062,wood)
    for s in (-1,1):
        if s==edge:continue
        b(s*(r-.06),d/2+.16,0,.12,d-.32,h,wall)
        b(s*(r-.13),d/2+.16,0,.032,d-.32,1.016,dado)
        b(s*(r-.16),d/2+.16,1.01,.04,d-.32,.062,wood)
    b(r-1,d-.19,0,1.22,.164,2.33,dark)
    b(r-1,d-.29,0,1.056,.064,2.21,wood)
    b(r-1,d-.332,1.19,.74,.036,.8,'#98AAA0')
    b(r-1,d-.364,1.58,.75,.032,.049,wood)
    b(r-1.37,d-.381,.941,.131,.079,.072,gold)
    # 同一房间只有一个主灯，放映室用暗红工作灯。
    t=min(h-.22,2.73)
    lx,ly=-.28,d*.52
    if use=='放映':
        b(-.12,d-.184,2.17,.74,.146,.19,'#E44525*1.5')
        center=p(-.12,d-.46,2.16)
    else:
        for i in (-.57,.57):
            b(lx+i,ly,t,.034,.034,h-t,iron)
        b(lx,ly,t-.052,1.63,.31,.09,teal if not warm else dark)
        b(lx,ly,t-.107,1.55,.237,.058,lamp if warm else '#E7F3EF*1.27')
        center=p(lx,ly,t-.16)
    bounds=[p(i,j,k) for i in (-r,r) for j in (.19,d) for k in (0,h)]
    g.lamp(center,tuple(map(min,zip(*bounds))),tuple(map(max,zip(*bounds))),
           42 if use=='放映' else 111,warm,.48)
    def desk(x,y,width=1.83,depth=.82,col=oak):
        b(x,y,.736,width,depth,.088,col)
        for k in (-1,1):
            b(x+k*(width*.5-.132),y,0,.091,depth-.09,.737,wood)
        b(x,y-.24,.4,width-.24,.094,.34,wood)
    def chair(x,y,color=teal,scale=.6):
        for s in (-1,1):
            b(x+scale*s*.37,y,0,.072,.44,.408,dark)
        b(x,y,.408,scale,.53,.106,color)
        b(x,y+.238,.51,scale,.107,.47,color)
    def cabinet(x,y,w,style):
        b(x,y,0,w,.548,2.087,dark)
        for j in range(5):
            z=.09+.391*j
            if style=='卷宗':
                a0=x-w*.5+.056
                while a0<x+w/2-.255:
                    thick=rng.uniform(.089,.205)
                    b(a0+thick/2,y-.288,z,thick-.01,.13,rng.uniform(.25,.352),
                      rng.choice((oak,rust,cream,blue,mint,wood)))
                    if rng.random()<.64:b(a0+thick/2,y-.36,z+.148,thick*.71,.024,.06,ivory)
                    a0+=thick
            elif style=='机器':
                b(x,y-.308,z,w-.132,.11,.349,iron)
                b(x-w*.16,y-.37,z+.11,w*.34,.061,.137,'#90CFBE*.76')
                for k in range(3):b(x+w*.1+.113*k,y-.389,z+.155,.056,.059,.057,rust if k==1 else gold)
            else:
                for k in (-1,1):
                    u=x+k*w*.24
                    b(u,y-.31,z,w*.46,.135,.362,wood if j%2 else oak)
                    b(u,y-.386,z+.17,.188,.038,.099,cream)
    def chart(x,y,z,w,l,col=teal):
        b(x,y,z,w,.103,l,dark)
        b(x,y-.065,z+.067,w-.128,.046,l-.133,col)
        for k in range(4):
            u=w*rng.uniform(.21,.56)
            b(x-w/2+.21+u/2,y-.099,z+l*(.23+.181*k),u,.026,.022,ivory)
    def papers(x,y,z):
        for k in range(3):
            b(x+.031*k,y-.017*k,z+.027*k,.421,.308,.027,(cream,rust,ivory)[k])
    def reel(x,y,z,radius):
        def disk(x0,y0,z0,r,c):
            g.beam(p(x0,y0-.033,z0),p(x0,y0+.034,z0),r,c,20 if r>.18 else 8)
        disk(x,y,z,radius,'#AAA99A')
        for i in range(5):
            a=2*pi*i/5
            disk(x+.61*radius*cos(a),y-.054,z+.61*radius*sin(a),radius*.219,ink)
        disk(x,y-.071,z,radius*.169,gold)
    x=-r*.38
    y=d*.486
    if use=='放映':
        # 双盘电影机、片罐架、独立接片台。机身沿着窗摆放，镜头朝内墙。
        cabinet(-r+1.19,d-.52,1.86,'机器')
        b(.19,y,0,1.37,.84,.2,iron)
        b(.19,y,.2,.79,.69,.668,teal)
        b(.19,y,.86,1.72,.84,.79,iron)
        for i in (-1,1):
            b(.19+i*.536,y,1.562,.12,.296,.569,iron)
            reel(.19+i*.536,y-.17,2.057,.455)
        b(.19,y-.427,.949,.79,.094,.522,teal)
        g.beam(p(1,y,1.37),p(1.68,y,1.37),.213,iron,12)
        g.beam(p(1.62,y,1.37),p(1.74,y,1.37),.15,gold,12)
        # 侧墙通向影厅，遮光罩对准镜头，旁边留一扇观察孔。
        for port_t,port_z in ((y,1.37),(y+1.28,1.58)):
            b(r-.23,port_t,port_z-.412,.31,.898,.824,dark)
            b(r-.392,port_t,port_z-.323,.033,.714,.647,ink)
        for i in range(5):b(-.161+.063*i,y-.489,1.129,.031,.055,.26,iron)
        for j in range(3):
            g.beam(p(.717,y-.452,1.047+j*.151),p(.717,y-.529,1.047+j*.151),.048,cream if j else rust,10)
        b(-.11,y-.506,1.426,.54,.051,.064,gold)
        for i in (-1,1):
            g.beam(p(.19+i*.54,y-.113,2.045),p(.19+i*.17,y-.373,1.566),.021,dark,6)
        # 墙边接片台、片目卡、检查灯。
        b(-r+.224,y+.368,.02,.186,2.742,2.39,wood)
        for k in range(3):
            b(-r+.337,y-.371+.767*k,1.01,.048,.652,1.012,ivory)
            b(-r+.374,y-.371+.767*k,1.281,.045,.54,.46,(blue,rust,teal)[k])
        desk(-r+1.19,1.36,1.79)
        b(-r+1.816,1.54,.824,.377,.265,.062,iron)
        g.beam(p(-r+1.816,1.54,.87),p(-r+1.816,1.54,1.615),.031,iron,6)
        g.beam(p(-r+1.816,1.54,1.611),p(-r+1.48,1.54,1.711),.034,iron,6)
        g.cyl(p(-r+1.463,1.54,1.682),.17,.142,teal,10)
        g.cyl(p(-r+1.463,1.54,1.603),.153,.036,lamp,10)
        for j in range(4):
            g.cyl(p(-r+1,1.33,.89+.12*j),.33,.108,('#718481',iron,wood,cream)[j],16)
        chair(-r+1.35,2.18)
        chart(.18,d-.197,1.12,1.43,.913)
    elif use=='试映':
        b(-.51,d-.281,.62,3.56,.22,1.86,dark)
        b(-.51,d-.404,.766,3.26,.03,1.547,'#D9D6C1')
        for i in (-1,1):
            b(-.51+1.87*i,d-.55,.24,.314,.331,h-.26,rust)
        for i in range(4):
            u=-1.79+i*.86
            b(u,y-.32,0,.66,.6,.4,dark)
            b(u,y-.32,.4,.79,.69,.147,rust)
            b(u,y-.633,.48,.79,.16,.621,rust)
        b(-.51,y-.42,.29,3.58,.155,.13,iron)
    elif use=='化妆':
        for i in range(2):
            u=-r+1.22+2.15*i
            desk(u,d-1,1.867)
            b(u,d-.255,.9,1.46,.15,1.356,wood)
            b(u,d-.35,.99,1.246,.09,1.17,'#9CADAA')
            for s in (-1,1):
                for j in range(4):g.sphere(p(u+.674*s,d-.428,1.061+j*.329),.061,lamp,8,4)
            chair(u,d-1.83,rust)
            for j in range(3):g.cyl(p(u+.48-.177*j,d-1,.94),.068,.224,(mint,gold,cream)[j],7)
        # 戏服与化妆台分区，墙边衣架避开后门。
        for u in (-1.21,1.21):
            b(u,1.68,.04,.08,.762,.091,iron)
            b(u,1.68,.1,.072,.072,1.95,iron)
        b(0,1.68,1.99,2.51,.079,.074,iron)
        for i,u in enumerate((-.84,-.53,-.22,.49,.73)):
            g.beam(p(u,1.68,1.838),p(u,1.68,2.045),.028,iron,6)
            for k in (-1,1):
                g.beam(p(u,1.68,1.874),p(u,1.68+k*.341,1.696),.029,oak,6)
            length=(1.138,1.321,.891,1.256,1.149)[i]
            b(u,1.68,1.715-length,.159,.617,length,(rust,blue,cream,teal,gold)[i])
            b(u,1.68,1.715-length+.163,.169,.624,.059,ivory)
    elif use in ('调度','话务','磁带','检修','观测'):
        cabinet(-r+1.03,d-.535,1.55,'机器' if use!='观测' else '卷宗')
        chart(.125,d-.206,1.1,2.07,1.212,blue)
        desk(x,y,2.735,1.01,teal)
        chair(x-.35,y+.92,wood)
        papers(x-.888,y-.15,.824)
        if use=='磁带':
            b(x+.42,y,.824,1.34,.64,.947,iron)
            for s in (-1,1):reel(x+.42+s*.33,y-.35,1.431,.262)
        elif use=='观测':
            # 三脚架上的观测镜靠近窗边。
            for i in (-1,0,1):
                g.beam(p(1.28,.99,1.28),p(1.28+.62*i,.68 if i else 1.69,0),.049,dark,6)
            g.beam(p(1.28,1.518,1.204),p(1.28,.404,1.628),.116,cream)
        else:
            b(x+.336,y,.824,1.177,.614,.61,'#988D75' if use!='话务' else ink)
            b(x+.19,y-.325,1,.62,.05,.315,'#90C2AF*.86')
            for i in range(3):
                for j in range(2):
                    g.beam(p(x+.58+i*.127,y-.363,1.111+.158*j),p(x+.58+i*.127,y-.29,1.111+.158*j),.044,gold if j else ink,8)
            if use=='话务':
                b(x-.83,y+.156,.824,.528,.265,.109,dark)
                b(x-.83,y+.156,.93,.65,.102,.081,ink)
            elif use=='调度':
                b(1.7,1.19,0,.22,.22,1.81,wood)
                b(1.7,1.19,1.13,1.42,.24,.853,teal)
                for i in range(6):b(1.7,1.054,1.21+i*.114,1.29,.05,.021,cream)
            else:
                b(1.63,1.44,0,1.34,.87,.78,wood)
                b(1.63,1.44,.78,1.23,.715,.87,dark)
                b(1.63,1.051,.924,.856,.089,.573,'#638180')
    elif use in ('库房','称量','印刷','装订','车床','缝纫','洗衣','更衣'):
        if use=='更衣':
            for i in range(4):
                u=-r+.768+i*.801
                b(u,d-.61,0,.783,.711,2.22,teal)
                b(u,d-.98,.086,.681,.07,2.065,mint)
                for j in range(3):b(u,d-1.02,1.8+j*.063,.465,.028,.035,iron)
            for s in (-1,1):b(x+s*.89,y,0,.104,.55,.45,iron)
            b(x,y,.445,2.84,.58,.078,oak)
        elif use=='洗衣':
            for k in (-1,1):
                u=x+.68*k
                b(u,y,0,1.31,1.218,1.516,cream)
                b(u,y-.621,1.211,1.21,.11,.226,teal)
                g.beam(p(u,y-.642,.69),p(u,y-.74,.69),.469,iron,16)
                g.beam(p(u,y-.743,.69),p(u,y-.77,.69),.401,'#476774',16)
            cabinet(0,d-.53,2.1,'抽屉')
        elif use in ('称量','库房'):
            for i in range(3):
                for k in range(2+(i==1)):
                    u=-r+.89+i*1.034
                    b(u,d-1.067,.598*k,.977,1.01,.58,oak if k%2 else wood)
                    b(u,d-1.585,.598*k+.18,.487,.04,.188,cream)
            if use=='称量':
                b(.61,1.717,0,1.53,.926,.242,mint)
                b(.61,2.168,.24,.124,.124,1.054,iron)
                g.beam(p(.61,2.23,1.567),p(.61,2.04,1.567),.441,teal,16)
                g.beam(p(.61,2.05,1.567),p(.61,2.01,1.567),.366,cream,16)
                g.beam(p(.61,1.974,1.567),p(.813,1.974,1.758),.024,rust,5)
            else:
                b(.51,1.51,0,1.659,.91,.29,iron)
                b(1.27,1.51,.29,.069,.069,.95,iron)
                b(.31,1.51,.29,.978,.83,.78,oak)
        else:
            cabinet(-r+1.27,d-.55,1.954,'卷宗' if use=='装订' else '抽屉')
            desk(x+.32,y,3.08,1.179,wood)
            if use=='缝纫':
                b(x+.44,y,.824,1.204,.643,.104,iron)
                b(x+.93,y,.928,.241,.324,.487,ink)
                b(x+.47,y,1.411,1.17,.32,.195,ink)
                b(x,y,1,.051,.096,.42,iron)
                chair(x+.26,y+.887,rust)
                for k in range(3):g.cyl(p(x-.78+.175*k,y,.974),.072,.30,(teal,cream,rust)[k],10)
            else:
                b(x+.361,y,.824,2.21,.93,.187,teal)
                for i in (-.6,1.26):b(x+i,y,1.011,.336,.94,.711,mint)
                for j in (1.212,1.512):
                    g.beam(p(x-.603,y,j),p(x+1.301,y,j),.139,iron if j>1.4 else oak,10)
                if use=='车床':reel(x+1.235,y-.48,1.373,.218)
                else:
                    for j in range(6):b(1.383,1.36,.18*j,1.262,.921,.178,ivory if j%2 else cream)
    elif use in ('客房','病房'):
        b(x,d-.57,0,1.54,.132,1.17,teal if use=='病房' else wood)
        b(x,d-1.84,0,1.49,2.41,.42,dark)
        b(x,d-1.84,.42,1.503,2.398,.197,ivory)
        b(x,d-2.23,.613,1.528,1.57,.108,mint if use=='病房' else rust)
        b(x,d-1.153,.614,.866,.394,.129,cream)
        b(x+1.306,d-.839,0,.772,.654,.782,wood)
        g.cyl(p(x+1.29,d-.843,.981),.119,.396,blue,10)
        chart(x,d-.212,1.404,1.67,.82,mint)
        chair(1.39,1.398,teal)
    elif use in ('冰室','茶座','读报','黑板'):
        if use=='读报':cabinet(-r+1.69,d-.541,2.713,'卷宗')
        else:chart(-.644,d-.256,1.126,3.231,1.153,teal if use=='黑板' else rust)
        if use=='黑板':
            desk(-.53,d-1.036,1.702)
            papers(-.29,d-1,.824)
        for k in (-1,1):
            u=k*r*.48
            desk(u,y,1.98,.794,wood if use=='黑板' else cream)
            chair(u,y-.851,teal if k<0 else rust,1.13)
            if use in ('读报','黑板'):papers(u+.18*k,y,.824)
            else:
                chair(u,y+.851,rust,1.13)
                g.cyl(p(u+.251,y,1.06),.103,.472,teal,10)
                for i in (-1,1):g.cyl(p(u+.42*i,y-.161,.937),.091,.226,ivory,8)
    else:
        # 挂号、借阅、检票和药柜临街对外，保留一条不穿过柜台的后门通道。
        if use in ('登记','分诊','检票'):
            chart(x,d-.22,1.13,2.79,1.19,rust if use=='检票' else teal)
            for j in range(3):
                b(x-.79+j*.794,d-.348,1.29,.633,.064,.886,(cream,oak,ivory)[j])
                b(x-.79+j*.794,d-.392,1.58,.521,.05,.48,(blue,teal,rust)[j])
        else:
            cabinet(x,d-.54,2.796,'卷宗' if use in ('借阅','柜台') else '抽屉')
        chair(x,y+.985)
        b(x,y,0,3.08,.81,.921,teal if use!='检票' else rust)
        b(x,y,.92,3.24,.913,.102,cream)
        for i in range(9):b(x+1.31-i*.327,y-.423,.111,.054,.052,.722,oak)
        papers(x+.311,y,1.022)
        b(x-.831,y,1.022,.624,.456,.261,iron)
        b(x-.831,y-.124,1.28,.61,.16,.134,mint)
        if use=='检票':
            for j in (-1,1):
                g.cyl(p(1.538,y+.799*j,.61),.058,1.22,iron,8)
                g.sphere(p(1.538,y+.799*j,1.223),.129,gold,8,4)
            g.beam(p(1.538,y-.799,1.09),p(1.538,y+.799,1.09),.047,rust,6)
