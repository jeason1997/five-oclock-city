"""米制街区占位。正面朝南。住宅只保留开窗节奏，店面以色块和灯箱表示。"""
from math import sin,cos,pi,tau
from random import Random
import cinema,swan,buddha,elephant,tracks,palace
ivory='#C9C1AA';dark='#394548';steel='#525154';aqua='#8AB6AE';pink='#C29589';red='#A64A3E';gray='#9A9994';cream='#E2D9B9'
glass=['#394548','#455658','#526466','#37454D','#5B6764','#343A41']
def build(g):
    rnd=Random(92)
    b=g.box; t=g.text; line=g.beam
    def block(x,y,z,w,d,h,c): b((x,y,z+h/2),(w,d,h),c)
    def group(label,name):g.group(label,name)
    def building(name,x,y,w,d,floors,c,style=0,front=False,start=0,cat='08 家属院'):
        group(cat,name)
        h=floors*2.85
        block(x,y,start,w,d,h,c)
        block(x,y,start+h,w+.34,d+.34,.37,ivory if c!=ivory else gray)
        if floors>4:
            block(x-.12*w,y+.12*d,start+h+.33,.35*w,.45*d,rnd.uniform(2,3.4),gray)
        for side in range(4 if front else 3):
            a=(-pi/2,0,pi,pi/2)[side]
            width,depth=(w,d) if side in [0,3] else (d,w)
            def facade(u,v,z,l,q,r,col):
                pos=(x+cos(a)*(depth/2+v)-sin(a)*u,y+sin(a)*(depth/2+v)+cos(a)*u,z+start)
                b(pos,(l,q,r) if side in [0,3] else (q,l,r),col)
            bays=max(2,int(width/3.15));pitch=width/bays
            if style==2 and not side:
                facade(0,.04,h/2,pitch*.89,.33,h,'#6D766F')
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
                    facade(u,.012,z,win,.105,1.57,col)
                    if not front or side==3:continue
                    facade(u,.075,z,.066,.08,1.6,'#867569')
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
        block(x,y,z,width,depth,h,col)
        yy=y-depth/2
        for j in range(max(1,int(h/3.3))):
            q=z+1.55+3.3*j
            b((x,yy-.07,q),(width-.4,.16,2.35),'#314349')
            for i in range(int(width/2)+1):
                b((x-width/2+.25+(width-.5)*i/int(width/2),yy-.18,q),(.11,.15,2.5),ivory)
            b((x,yy-.18,q+.81),(width-.4,.09,.097),'#FAC17C*1.4')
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
        for v in (-.36,.36):line((x,y,z+h*v),(x,y+2.6,z+h*v),.085,steel)
    # 远景连续的工人宿舍。各栋可单独平移，背面简化。
    for row in range(2):
        x=-88
        for k in range(8):
            w=rnd.choice([18,20,22])
            building('远景 %d－%d'%(row+1,k+1),x+w/2,51+18*row+rnd.uniform(-1,1),w,14,rnd.randint(17,24)+row*4,rnd.choice([ivory,gray,'#BBB5AD','#A4AEA7']),k%4,cat='11 后排天际线')
            x+=w+2
    for i,(x,y,w,d,n,c,st) in enumerate([
        (-73,30,19,18,17,pink,3),(-51,33,19,16,15,ivory,1),(-32,32,15,16,21,'#ACA89F',0),(-11,33,22,16,19,'#B9B6AC',3),
        (11,32,17,17,22,'#B2ACA4',2),(32,33,20,16,15,gray,0),(53,31,15,18,23,'#9DA7A2',1),(73,31,17,16,18,ivory,2),
        (-76,4,13,24,14,ivory,0),(63,5,16,23,19,ivory,3),(80,3,15,20,16,pink,0),
        (-72,-19,14,15,9,gray,2),(63,-17,16,16,13,gray,0),(79,-22,11,18,12,ivory,1)]):
        building('街坊 %02d'%(i+1),x,y,w,d,n,c,st,False)
    cinema.build(g);swan.build(g);palace.build(g);tracks.build(g)
    g.offset=(0,-14,0);buddha.build(g);g.offset=(0,0,0)
    elephant.build(g)
    # 站内留空。出口与西侧电影院贯通，车站外侧为家属楼。
    building('东站上盖',22,11.5,16,19,11,ivory,2,True,21.42)
    building('站下街坊',22,11.5,16,19,5,'#B78679',1,True)
    group('08 家属院','轨道东洞口')
    block(22,11.5,14.25,16,19,1.42,gray)
    block(22,11.5,21.06,16,19,.38,gray)
    block(22,15,15.66,16,12,5.4,gray)
    block(22,3,15.66,16,2,5.4,ivory)
    block(15.5,6.5,15.67,.3,5,5.39,'#21232A')
    building('人民医院 · 病房',43,11,21,18,16,'#BCB9A8',1,True)
    building('人民医院 · 门诊',47,-7,11,13,8,'#C2A99A',0,True)
    group('08 家属院','门诊横牌')
    b((47,-13.91,21.7),(11.2,.58,1.9),cream);t('人民医院',(47,-14.24,21.7),1.35,red)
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
    shop('配镜',47,-17,0,10.5,6,7.8,'#4C7278',cream)
    blade('美都冰室',-10.8,-15.55,10,'#46332F','#FF6340*3')
    blade('金城快餐',8,-20,15,'#F6DA9C*0.52','#8D251E')
    blade('百樂門',15.75,-19.5,22,'#294140','#FA5836*3')
    blade('彩扩',-28,-18,14,red,ivory);blade('五金',-53,-12,19,'#376064',ivory)
    blade('配镜',42,-15,15,cream,'#254756')
    bridge('东侧天桥',29,33,9,32,2,True)
    bridge('影院后廊',-3,2,14,26,2,True)
    bridge('上层走廊',9,15,14,34,2,True)
    bridge('厂区连接廊',-39,-35,-9,11,2.2,True)
    bridge('铁路维护天桥',-4,15,10.8,11.1)
    bridge('二层商街',-2,9,-10,6.4)
    bridge('医院连桥',50,56,-3,16,2.2,True)
    bridge('医院连桥上层',51,56,-2,21)
    for j in [17,25,37]:
        bridge('医院后巷'+str(j),29,33,15,j,1.9,True)
    # 沿医院前方上升的弧形通道与灯柱
    group('10 连廊与管线','弧形坡道')
    def curve(i,v=0,dz=0):
        u=i/26
        return (12+35*u,-22.3-3.1*sin(pi*u)+v,7.1+5.8*u+dz)
    for i in range(26):
        g.extrude([curve(i,-1.5),curve(i+1,-1.5),curve(i+1,1.5),curve(i,1.5)],(0,0,-.62),ivory)
        for v in (-1.39,1.39):
            line(curve(i,v),curve(i,v,1.1),.06,steel)
            for r in (.5,1.1):line(curve(i,v,r),curve(i+1,v,r),.065,'#428587')
        if i%5==1:
            x,y,z=curve(i)
            g.cyl((x,y,(z-.6)/2),.59,z-.6,gray)
            line(curve(i,-1.34),curve(i,-1.34,2.3),.08,steel)
            g.sphere(curve(i,-1.34,2.45),(.27,.27,.27),'#FFF3BB*1.5',10,6)
    block(47,-21.5,0,4,3.9,12.9,gray)
    # 竹棚架、大线缆与信号塔，暂用杆件标记尺度
    group('10 连廊与管线','棚架')
    for i in range(7):
        x=9+i*1.48
        line((x,-18.64,11.5),(x,-18.64,30.5),.068,'#B28E61')
        if i%2==0 and i<6:
            for j in range(3):line((x,-18.7,11.7+j*6),(x+2.96,-18.7,17.7+j*6),.056,'#B28E61')
    for j in range(10):line((8.6,-18.65,12+2*j),(18.4,-18.65,12+2*j),.067,'#BF995F')
    group('10 连廊与管线','外线')
    for x0,y0,z0,x1,y1,z1 in [(-29,-16,14,10,-16,12),(-2,2,33,10,-15,25),(15,-3,32,44,3,37),(-55,-10,22,-36,-12,18)]:
        for j in range(4):
            def at(q):return (x0+(x1-x0)*q,y0+(y1-y0)*q-.23*j,z0+(z1-z0)*q-.22*j-(2.6+j*.2)*4*q*(1-q))
            for i in range(14):line(at(i/14),at((i+1)/14),.04,'#262533',5)
    for x,y,z in [(-32,28,60.2),(3,18,37.4),(52,10,46)]:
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
    group('12 地台','街区底板')
    block(0,10,-1.1,184,128,1.1,'#766F67')
    for x,y,w,d in [(-8,10,120,24),(-25,-10,86,12),(50,8,19,36),(0,34,165,18)]:
        block(x,y,.005,w,d,.11,'#A7A297')
    b((0,-30,.025),(175,6,.06),'#494F52')
    for x in range(-84,86,6):b((x,-30,.07),(3,.12,.02),cream)
    # 主街南侧，几个天井保留可供观察的空隙。
    for i,(x,w,h,cl) in enumerate([(-76,15,11,ivory),(-60,12,5,gray),(-27,14,7,'#AA9587'),(14,11,5,aqua),(53,14,6,pink),(68,15,10,ivory)]):
        building('南街街角'+str(i+1),x,-41,w,13,h,cl,(i+1)%4,True)
    for x,w in [(-43,13),(-7,18),(33,15)]:
        building('沿街裙楼'+str(x),x,-48,w,9,2,'#A99786',1,False)
    group('12 地台','南街路缘')
    for y in [-26.65,-33.35]:block(0,y,0,175,.5,.20,ivory)

