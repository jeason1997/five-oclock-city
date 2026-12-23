"""米制街区占位。正面朝南。住宅按楼层划分实墙与可见内景，营业厅按门面方向布置。"""
from math import sin,cos,pi,tau
from random import Random
import flats,store_rooms
import routes,cinema,swan,buddha,elephant,tracks,palace
ivory='#C9C1AA';dark='#394548';steel='#525154';aqua='#8AB6AE';pink='#C29589';red='#A64A3E';gray='#9A9994';cream='#E2D9B9'
glass=['#394548','#455658','#526466','#37454D','#5B6764','#343A41']
def build(g):
    rnd=Random(92)
    b=g.box; t=g.text; line=g.beam
    def block(x,y,z,w,d,h,c): b((x,y,z+h/2),(w,d,h),c)
    def group(label,name):g.group(label,name)
    # 从低街、剧场夹巷到北岭宿舍，按可见面安排真实内景。此处用楼层号而非数组下标。
    furnished={
        '夹角宿舍':range(5,12), '车间宿舍':range(2,8),
        '园东里家属楼':range(3,9), '西岸宿舍南翼':range(2,9),
        '邮工宿舍':(3,4,5,9,10,11,14,15,16), '护士家属院':(3,4,5,8,9,10),
        '东站上盖':(2,3,4,6,7,8), '老剧场后街':(8,9,10,11),
        '西岸宿舍':(11,12,13,14), '站下街坊':(2,3,4)
    }
    def building(name,x,y,w,d,floors,c,style=0,front=False,start=0,cat='08 家属院'):
        group(cat,name)
        h=floors*2.85
        opened=furnished.get(name,())
        if not opened:
            block(x,y,start,w,d,h,c)
        else:
            bays=max(2,int(w/3.15))
            for j in range(floors):
                level=start+2.85*j
                if j+1 in opened:
                    flats.open_floor(g,name,x,y,w,d,j,level,c,style,bays,w/bays,cat)
                else:
                    block(x,y,level,w,d,2.85,c)
        block(x,y,start+h,w+.34,d+.34,.37,ivory if c!=ivory else gray)
        if floors>4 and cat=='08 家属院':
            block(x-.12*w,y+.12*d,start+h+.33,.35*w,.45*d,rnd.uniform(2,3.4),gray)
        for side in range(4 if front else 3):
            a=(-pi/2,0,pi,pi/2)[side]
            width,depth=(w,d) if side in [0,3] else (d,w)
            def facade(u,v,z,l,q,r,col):
                pos=(x+cos(a)*(depth/2+v)-sin(a)*u,y+sin(a)*(depth/2+v)+cos(a)*u,z+start)
                b(pos,(l,q,r) if side in [0,3] else (q,l,r),col)
            bays=max(2,int(width/3.15));pitch=width/bays
            if style==2 and not side:
                facade(0,.04,h/2,pitch*(.89 if bays%2 else .18),.33,h,'#6D766F')
            for j in range(floors):
                z=1.57+j*2.85
                if style==1 or (style==3 and j%4==2):
                    facade(0,.08,z-1.15,width+.15,.23,.37,aqua if style==1 else red)
                for i in range(bays):
                    u=(i+.5)*pitch-width/2
                    if style==2 and not side and i==bays//2 and bays%2:
                        if j%2:
                            line((x,y-d/2-.1,z),(x,y-d/2-.26,z),1,cream,16)
                            line((x,y-d/2-.25,z),(x,y-d/2-.30,z),.79,dark,16)
                            facade(0,.33,z,1.68,.08,.08,ivory)
                        continue
                    col=rnd.choice(glass) if rnd.random()>.055 else rnd.choice(['#F8BD7F*0.75','#FFDA99*0.65','#AFDCDD*0.52'])
                    win=pitch*(.71 if style!=1 else .91)
                    if side or j+1 not in opened:
                        facade(u,.012,z,win,.105,1.57,col)
                    if not front or side==3:continue
                    facade(u,.088,z,.095,.085,1.6,'#998879')
                    facade(u,.094,z+.39,win,.086,.098,'#918379')
                    if not side and style==1 and j>1 and i%3==2:
                        facade(u,.36,z-.78,win+.18,.91,.21,ivory)
                        facade(u,.77,z-.49,win+.17,.076,.58,c)
                    if style!=1 and not side:
                        facade(u,.13,z-.84,win+.28,.32,.12,cream)
                    if style in (0,3) and i%3==0 and j>0:
                        facade(u,.4,z-1,win+.25,1,.22,c)
                        facade(u,.84,z-.51,win+.25,.13,.88,c if style==0 else aqua)
                        if j%3==0:facade(u,.65,z+1.03,win+.52,1.36,.1,'#47677B')
                    elif (j*2+i)%5==0:
                        facade(u+win*.26,.24,z-.64,.79,.46,.51,cream)
        if front and floors>6:
            xx=x+.29*w
            g.cyl((xx,y,start+h+1.28),1.14,2.02,'#969B99')
            for zz in (.4,2.2):g.cyl((xx,y,start+h+zz),1.2,.12,steel)
    def shop(name,x,y,z,width,depth,h,signed,col):
        group('09 沿街商业',name)
        body=g.cur
        g.shop_shell(name,x,y,z,width,depth,h,col)
        yy=y-depth/2
        for j in range(max(1,int(h/3.3))):
            if j: g.group(*body)
            q=z+1.55+3.3*j
            b((x,yy-.07,q),(width-.4,.16,2.35),'#314349')
            for i in range(int(width/2)+1):
                b((x-width/2+.25+(width-.5)*i/int(width/2),yy-.18,q),(.11,.15,2.5),ivory)
            b((x,yy-.18,q+.81),(width-.4,.09,.097),'#FAC17C*1.4')
        g.group(*body)
        # 大门头由街道模块统一生成，避免与原有门楣叠字。
        if name in ('南華戲院','友谊百货商店'):return
        b((x,yy-.33,z+h-.48),(width+.16,.48,1.07),signed)
        b((x,yy-.52,z+h-1.08),(width+.35,1.12,.13),signed)
        t(name,(x,yy-.60,z+h-.49),min(.76,(width-1)/len(name)),cream)
    def bridge(name,x1,x2,y,z,d=2.1,closed=False):
        group('10 连廊与管线',name)
        x=(x1+x2)*.5;w=x2-x1
        b((x,y,z),(w,d,.45),gray)
        for side in [-1,1]:
            yy=y+side*d*.46
            if closed:
                b((x,yy,z+1.4),(w,.14,2.4),'#486268')
                b((x,yy,z+2.71),(w,.23,.23),aqua)
            else:
                b((x,yy,z+1.26),(w,.105,.105),steel)
                b((x,yy,z+.78),(w,.08,.08),steel)
            n=round(w/1.6)
            for i in range(n+1):
                xx=x1+i*w/n
                b((xx,yy,z+(1.33 if closed else .72)),(.11,.12,2.64 if closed else 1.13),steel)
                if closed and i<n:line((xx,yy+.1*side,z+.15),(xx+w/n,yy+.1*side,z+2.64),.09,steel,5)
        if closed:b((x,y,z+2.8),(w,d+.2,.18),gray)
    def blade(name,x,y,z,bg,fg):
        group('09 沿街商业','灯箱 · '+name)
        h=1.26*len(name)+.6
        b((x,y,z),(1.69,.45,h),bg)
        for dx in (-.75,.75):b((x+dx,y-.24,z),(.042,.07,h-.2),fg)
        t(name,(x,y-.255,z),1.04,fg,True)
        reach=1.56 if name=='彩扩' else 2.6
        for v in (-.36,.36):line((x,y,z+h*v),(x,y+reach,z+h*v),.085,steel)
    cinema.build(g);swan.build(g);palace.build(g);tracks.build(g)
    g.offset=(0,-14,0);buddha.build(g);g.offset=(0,0,0)
    elephant.build(g)
    # 站内留空。出口与西侧电影院贯通，车站外侧为家属楼。
    building('东站上盖',22,11.5,16,19,11,ivory,2,True,21.42)
    building('站下街坊',22,11.5,16,19,5,'#B78679',1,True)
    group('08 家属院','轨道东洞口')
    block(22,11.5,14.25,16,19,1.42,gray)
    block(22,11.5,21.06,16,19,.40,gray)
    block(22,15,15.66,16,12,5.4,gray)
    block(22,11.5,21.42,16,19,.11,gray)
    block(22,3,15.66,16,2,5.4,ivory)
    block(25.5,6.5,15.67,.3,5,5.39,'#21232A')
    building('人民医院 · 病房',43,11,21,18,16,'#BCB9A8',1,True)
    building('人民医院 · 门诊',47,-7,11,13,8,'#C2A99A',0,True)
    group('08 家属院','门诊横牌')
    b((47,-14.67,21.7),(11.2,.58,1.9),cream);t('人民医院',(47,-15,21.7),1.35,red)
    building('夹角宿舍',13.6,-10,10.8,16,11,'#BD9288',0,True)
    building('车间宿舍',-31.8,-10,9,13,7,ivory,3,True)
    building('工人俱乐部',-45,-10.7,14,12,4,'#CB9086',0,True)
    building('老剧场后街',4.5,16.6,10,9,13,'#A1B6AC',3,True)
    # 低区沿街商业
    shop('儿童商场',-19,-5,0,15,5.1,4,'#527D75',ivory)
    shop('美都冰室',-6.5,-10,0,10,8,7.9,'#935D53',aqua)
    shop('金城快餐',2.5,-8,0,7.5,7,8,'#557875',ivory)
    shop('南華戲院',12.6,-20,0,12,4,11.5,'#9E5545',ivory)
    shop('五金',-61,-14,0,11,6,7.6,red,ivory)
    shop('照相馆',-40,-20,0,12,6,8,'#355974',pink)
    shop('電器',-29,-20,0,9,6,8.2,'#30776C',aqua)
    shop('配镜',54,-18.5,0,5,8,4.6,'#4C7278',cream)
    blade('美都冰室',-10.8,-15.55,11.85,'#46332F','#FF6340*3')
    blade('金城快餐',8,-21,15,'#F6DA9C*0.52','#8D251E')
    blade('百樂門',14.5,-21.45,22,'#294140','#FA5836*3')
    blade('彩扩',-28,-18,16.79,red,ivory);blade('五金',-53,-12,19,'#376064',ivory)
    blade('配镜',42,-15,15,cream,'#254756')
    bridge('东侧天桥',29,33,9,32,2,True)
    bridge('影院后廊',-3,-.43,14,26,2,True)
    bridge('上层走廊',9,15,14,34,2,True)
    bridge('厂区连接廊',-39,-35,-9,11,2.2,True)
    bridge('铁路维护天桥',-4,15,10.8,11.1)
    for j in [17,37]:
        bridge('医院后巷'+str(j),29,33,15,j,1.9,True)
    routes.front(g)
    # 竹棚架与信号塔，暂用杆件标记尺度
    group('10 连廊与管线','棚架')
    for i in range(7):
        x=9+i*1.48
        line((x,-18.64,11.5),(x,-18.64,30.5),.068,'#B28E61')
        if i%2==0 and i<6:
            for j in range(3):line((x,-18.7,11.7+j*6),(x+2.96,-18.7,17.7+j*6),.056,'#B28E61')
    for j in range(10):line((8.6,-18.65,12+2*j),(18.4,-18.65,12+2*j),.067,'#BF995F')
    for x,y,z in [(4.8,17,79),(52,10,46)]:
        group('10 连廊与管线','信号塔 '+str(x))
        def node(j,k):
            a=tau*j/3;return (x+(1.51-.16*k)*cos(a),y+(1.51-.16*k)*sin(a),z+k*2.35)
        for j in range(3):
            for k in range(8):
                col=red if k%2 else ivory
                line(node(j,k),node(j,k+1),.095,col)
                line(node(j,k),node(j+1,k+1),.058,steel)
                line(node(j,k),node(j+1,k),.075,col)
            g.sphere(node(j,8),(.16,.16,.24),'#FF2410*5',8,5)
    import industry,school,fun,depot,streets,heights,cliff
    for area,off in ((industry,(0,12,17.1)),(school,(0,-20,8.55)),(fun,(0,0,11.4)),(depot,(0,-20,0)),(cliff,(0,-19,0))):
        g.offset=off
        area.build(g)
    g.offset=(0,0,0)
    streets.build(g,building,shop,blade)
    heights.build(g)

    import west,east,north,south,terraces,lanes,utilities
    for area in [west,north,east,south,terraces,lanes]:
        g.offset=(0,0,0)
        area.build(g)
    g.offset=(0,0,0)
    store_rooms.build(g)
    utilities.build(g)
