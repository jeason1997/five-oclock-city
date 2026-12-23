"""多层公建的窗后空间。以真实开间选取重点房间，封闭区与窗框共用分格。"""
from random import Random
from civil import Hall,CREAM,IVORY,GLASS,JADE,TEAL,BLUE,WOOD,DARK,INK,BRICK,GOLD,IRON,LIT


def shade(band,u,lo,hi,w,opened,key):
    rng=Random(key)
    roll=rng.random()
    cloth=rng.choice(('#A79A7F','#697971','#917262','#7A8887','#BBAD90'))
    band(u,lo-.07,w+.16,.081,CREAM,.054,.34)
    if not opened:
        band(u,lo,w,hi-lo,rng.choice(('#324348','#48585A','#515754','#423E39','#374B4C')),.191,.062)
        if roll<.31:
            drop=(hi-lo)*rng.uniform(.32,.92)
            band(u,hi-drop,w-.024,drop,cloth,.135,.024)
            band(u,hi-drop,w,.039,IRON,.111,.03)
        elif roll<.54:
            for s in (-1,1):
                width=w*rng.uniform(.15,.47)
                band(u+s*(w-width)/2,lo,width,hi-lo,cloth,.135,.034)
                band(u+s*(w/2-width),lo,.059,hi-lo,IRON,.108,.031)
    elif roll<.48:
        # 两侧棉帘收拢到窗框旁，转角各扇共用同一个房间。
        for s in (-1,1):
            edge=u+s*w/2
            for k in range(3):
                band(edge-s*(k+.5)*.086,lo-.05,.094,hi-lo+.13,cloth,.22+.039*(k%2),.085)


def backdrop(a,x,y,side):
    """背墙双色油漆、踢脚和通往后廊的带气窗木门。"""
    b=a.b
    cap=a.h-.12
    b(0,y,0,a.w,.126,cap,a.wall)
    b(0,y-.076,0,a.w,.028,1.09,JADE)
    b(0,y-.101,1.07,a.w,.034,.043,TEAL)
    b(0,y-.1,0,a.w,.045,.117,DARK)
    if side:
        b(x,0,0,.122,a.d,cap,a.wall)
        b(x-side*.069,0,0,.023,a.d,1.09,JADE)
    door=(a.u-.84)*(side or 1)
    b(door,y-.12,0,1.19,.092,2.35,DARK)
    b(door,y-.178,0,1.04,.044,2.02,WOOD)
    b(door,y-.173,2.075,1.036,.06,.215,GLASS)
    b(door,y-.206,1.15,.673,.035,.609,INK)
    b(door,y-.232,1.21,.576,.022,.49,GLASS)
    b(door+.36,y-.242,.969,.106,.09,.064,GOLD)


def exchange(a,side):
    """旧电话交换架、分机接线台、纸质值班簿。"""
    b=a.b
    for k in range(3 if a.w>7 else 2):
        x=-1.02+k*1.02
        y=a.v-.53
        b(x,y,0,.98,.56,2.19,TEAL if k==1 else BLUE)
        for j in range(6):
            b(x,y-.31,.21+j*.311,.89,.08,.245,IRON)
            b(x-.145,y-.36,.264+j*.311,.456,.034,.127,INK)
            for i in range(3):
                b(x+.115*i+.117,y-.365,.34+j*.311,.07,.04,.058,LIT if (i+j+k)%5==1 else BRICK)
        b(x,y,2.19,.24,.216,a.h-2.31,IRON)
    x=.09*a.w
    y=.12*a.d
    a.desk(x,y,2.24)
    a.chair(x-.42,y-.86,WOOD,-1)
    b(x+.42,y,.81,.83,.307,.373,TEAL)
    for j in range(2):
        for i in range(6):
            b(x+.118*i+.112,y-.178,.874+j*.154,.08,.061,.077,CREAM if i%3 else BRICK)
    b(x-.14,y-.124,.807,.157,.219,.1,INK)
    b(x-.14,y-.124,.91,.306,.079,.063,DARK)
    if a.w>8:
        # 把器材柜放在远离后廊门的一侧。
        a.stock(side*(a.u-.99),a.v-.53,1.45)
        a.desk(a.u-1.78,-.8,1.89,True)
        a.chair(a.u-1.78,-1.51,TEAL,-1)


def bedchamber(a,ward,variant):
    """床尾面向窗边，病房带输液架，客房放矮柜、热水瓶和显像管电视。"""
    b=a.b
    count=2 if a.w>=6.8 and not variant%2 else 1
    for k in range(count):
        x=(k-.5*(count-1))*2.35
        y=a.v-1.58
        shade=IRON if ward else WOOD
        b(x,y+1.05,0,1.41,.113,1.2,shade)
        b(x,y,0,1.28,2.08,.45,shade)
        b(x,y,.45,1.29,2.11,.168,IVORY)
        b(x,y+.73,.619,.86,.42,.099,CREAM)
        b(x,y-.32,.62,1.31,1.48,.082,GLASS if ward else a.accent)
        b(x,y-.89,.703,1.314,.099,.018,IVORY)
        b(x,a.v-.091,1.413,.53,.061,.23,TEAL if ward else GOLD)
        if ward:
            b(x,y-1.05,.445,1.34,.057,.51,IRON)
            b(x-.77,y+.43,0,.042,.042,2.18,IRON)
            b(x-.77,y+.43,2.14,.43,.034,.042,IRON)
            b(x-.629,y+.43,1.78,.136,.143,.37,GLASS)
        else:
            b(x,a.v-.14,1.92,.88,.123,.087,LIT)
            b(x,a.v-.125,1.998,1.016,.147,.091,WOOD)
    x=0 if count==2 else .99
    b(x,a.v-.72,0,.61,.537,.69,JADE if ward else WOOD)
    b(x,a.v-.72,.69,.661,.58,.071,IVORY)
    a.g.cyl(a.p(x,a.v-.72,.962),.096,.402,BRICK,10)
    a.g.cyl(a.p(x,a.v-.72,1.19),.072,.067,IVORY,10)
    if not ward:
        b(.2,-a.v+.77,0,1.92,.543,.587,WOOD)
        b(.2,-a.v+.77,.587,.918,.489,.618,DARK)
        b(.134,-a.v+1.024,.65,.654,.052,.46,INK)
        b(.134,-a.v+1.066,.68,.589,.045,.389,IRON)
    if a.w>=7:
        a.chair(-a.u+.91,-.72,a.accent)


def records(a,kind,variant):
    """小型业务室按实际用途组合，不把整层排成工位阵列。"""
    b=a.b
    front=a.v-.52
    wall=a.v-.103
    if kind in ('教室','俱乐部'):
        # 教具室或活动室，黑板、挂图、木工长台与两三件未完成的作业。
        b(0,wall,1,3.01,.112,1.22,WOOD)
        b(0,wall-.065,1.06,2.89,.044,1.11,'#25483F')
        for i in range(4):
            a.book(-.63,wall-.092,1.82-i*.14,.84-i*.117,.024,IVORY)
        a.desk(0,0,2.38)
        for x in (-.75,.52):
            a.chair(x,-.78,WOOD,-1)
        a.g.cyl(a.p(.63,0,1.02),.141,.42,CREAM,9)
        b(.17,0,.91,.26,.26,.206,BRICK)
    elif kind in ('批发','百货','药房','典当','浴室'):
        a.stock(-.72,front,1.5,kind=='药房')
        a.stock(.84,front,1.5,kind=='药房')
        a.counter(0,-.28,min(a.w*.54,4.2),kind)
        for i in range(3):
            b(-1.12+i*.281,-.3,1.052,.229,.23,.19+i*.068,(TEAL,GOLD,BRICK)[i])
    elif kind=='门诊':
        a.stock(-.72,front,1.52,True)
        a.desk(.22,-.07,1.51)
        a.chair(.44,.663,TEAL)
        a.chair(.037,-.823,WOOD,-1)
        b(-a.u+.94,.12,0,1.1,2,.75,TEAL)
        b(-a.u+.94,.12,.75,1.1,2,.086,IVORY)
        b(.843,wall+.022,1.31,.59,.045,.132,BRICK)
        b(.843,wall+.022,1.09,.139,.045,.59,BRICK)
    else:
        # 调度值班、教研组、街道办共享老式档案柜，桌椅靠墙留出走道。
        a.stock(-.71,front,1.52)
        b(.84,wall,1.06,1.38,.093,1.046,WOOD)
        b(.84,wall-.078,1.11,1.26,.065,.938,IVORY)
        for k in range(5):
            a.book(.84,wall-.116,1.23+k*.144,1-.115*(k%3),.035,BRICK if k==4 else BLUE)
        if variant%2:
            a.waiting(-.35,-.72,3,a.accent)
            a.desk(.21,.42,1.98)
            b(.89,.43,.812,.33,.297,.122,IRON)
            b(.89,.43,.948,.414,.118,.08,INK)
        else:
            a.desk(-.5,0,1.8,True)
            a.chair(-.38,-.814,TEAL,-1)
            b(1.11,.29,0,.86,.58,1.17,IRON)
            for i in range(3):
                b(1.11,-.021,.068+i*.359,.746,.068,.329,JADE)
                b(1.11,-.081,.266+i*.359,.193,.066,.068,INK)


def floor(hall,name,c,style,kind,j,count):
    """首层保留通用大厅，其余只在选定的临窗开间做房间。"""
    w,d=hall.w,hall.d
    nx=max(1,round(w/3.34))
    ny=max(1,round((d-.32)/3.34))
    key=sum(map(ord,name))+j*31
    slots=[(),(),(),()]
    if j==0 or kind=='机修' or (name=='子弟学校' and j==2):
        # 保留已有机位的入口与黑板。侧墙错开采光，北面留作柜台、挂图和屏风背景。
        split=max(1,ny//2)
        slots=[range(nx),range(split),(),range(split,ny)]
        hall.skin(c,style,not j or kind=='教室',slots,key)
        hall.furnish(kind,j)
        hall.b(0,hall.v-.204,0,w-.32,.083,hall.h-.12,hall.wall)
        return

    frames={
        ('东方宾馆主楼',4):(-1,3,2),
        ('人民医院 · 病房',4):(-1,3,3),
        ('电讯主楼',1):(1,3,3)
    }
    featured=frames.get((name,j))
    side=-1 if key%2 else 1
    cx,cy=min(2,nx),min(2,ny)
    # 选层只依赖楼名，楼层内的物件配色另用独立种子。
    special={'子弟学校':2,'东方宾馆主楼':4,'人民医院 · 病房':4,'电讯主楼':1}.get(
        name,min(count-1,2+sum(map(ord,name))%3))
    if featured:
        side,cx,cy=featured
    elif (j!=special and j!=special+7) or min(w,d)<5 or w<7.6:
        hall.skin(c,style,False,slots,key)
        hall.b(0,0,0,w-.46,d-.46,hall.h-.12,hall.wall)
        return
    if kind=='电讯':
        cx=min(3,nx)
    slots[0]=range(cx) if side<0 else range(nx-cx,nx)
    slots[1 if side<0 else 3]=range(cy)
    hall.skin(c,style,False,slots,key)

    # 沿窗间墙内侧切出角间，室内两个朝向看到同一组家具。
    width=w*cx/nx
    depth=(d-.32)*cy/ny+.16
    left=w-width
    back=d-.23-depth
    cap=hall.h-.12
    if back>.04:
        hall.b(0,hall.v-.23-back/2,0,w-.46,back,cap,hall.wall)
    if left>.23:
        hall.b(-side*(width-.23)/2,-hall.v+(depth+.23)/2,0,left-.23,depth-.23,cap,hall.wall)
    a=Hall(hall.g,hall.x+side*left/2,hall.y-hall.v+depth/2,hall.z,width-.39,depth-.39,hall.h,key)
    backdrop(a,-side*a.u,a.v,-side)
    if kind in ('宾馆','病房','疗养'):
        bedchamber(a,kind!='宾馆',0 if featured else key)
    elif kind=='电讯':
        exchange(a,side)
    else:
        records(a,kind,key)
    a.light(kind in ('宾馆','疗养','俱乐部'))
