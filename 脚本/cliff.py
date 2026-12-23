"""广播大楼与百步梯街。两岸屋顶相差二十四米，错层街市沿梯而下。"""
from math import pi,sin,cos
from routes import rail,portal


def build(g):
    import annex,high_rooms
    wall='#CDBFA9';slab='#A39784';jade='#80ACA3';red='#A13E35';pink='#BE8976'
    dark='#344248';railcol='#655249';teal='#326D68';white='#ECDBBC';gold='#E7AD4A'
    lit='#FFCC7C*1.3';cool='#9BE3F5*1.7'
    def part(name):g.group('23 百步梯与广播街',name)
    def b(x,y,z,w,d,h,c):g.box((x,y,z),(w,d,h),c)
    def block(x1,x2,y1,y2,t,c,base=-96,band=0):
        x=(x1+x2)/2;y=(y1+y2)/2; w=x2-x1; d=y2-y1
        b(x,y,(base+t)/2,w,d,t-base,c)
        b(x,y,t-.24,w+.4,d+.4,.52,wall)
        # 远窗用单面色片，外廊与腰线另做有深度的板。
        for j in range(int((t-base-.32)/3.14)):
            z=t-j*3.14-2
            for a,u,v,du,dv,l in [(0,x1,y1-.045,1,0,w),(1,x2,y2+.045,-1,0,w),
                                  (2,x2+.045,y1,0,1,d),(3,x1-.045,y2,0,-1,d)]:
                n=max(2,round(l/(4.6 if band else 3.54)))
                for i in range(n):
                    m=(i+.5)*l/n
                    r=l/n*(.457 if band else .355)
                    color=lit if (i*13+19*j+7*a)%53==6 else (dark if (i+j+a)%4 else '#496267')
                    g.poly([(u+du*(m+p),v+dv*(m+p),z+h) for p,h in [(-r,-.85),(r,-.85),(r,.94),(-r,.94)]],color)
            if j%4==0:
                b(x,y,z-1.23,w+.35,d+.35,.23,slab)
            if band and j%2==0:
                for side in (1,-1):
                    b(x,y+side*d/2,z-1.12,w-.31,1.54,.25,wall)
                    b(x,y+side*(d/2+.68),z-.77,w-.34,.15,.42,teal)
    def shop(x,y,z,w,d,name,c,front=-1):
        body=g.cur
        g.shop_shell(name,x,y,z,w,d,4,wall,front)
        f=y+front*d/2
        b(x,f,z+1.47,w-.32,.27,2.83,dark)
        for k in range(1,4):
            b(x+w*(k/4-.5),f,z+1.48,.09,.39,2.89,white)
        g.group(*body)
        b(x,y,z+4,w+.26,d+.26,.24,slab)
        b(x,f+front*.39,z+3.39,w+.26,.62,1.43,c)
        b(x,f+front*.65,z+2.68,w+.27,1.44,.15,c)
        b(x,f+front*.39,z+2.48,w*.69,.11,.1,lit)
        g.text(name,(x,f+front*.74,z+3.41),min(1.1,w*.81/len(name)),white,angle=0 if front<0 else pi)
    def foot(x,y,z,w,d):
        b(x,y,z-.24,w,d,.48,wall)
    def bal(a,b):rail(g,a,b,1.04,teal)
    def overpass(x1,x2,y,z,w=2.6):
        foot((x1+x2)/2,y,z,x2-x1,w)
        for sign in (-1,1):
            Y=y+sign*(w/2-.07)
            bal((x1,Y,z),(x2,Y,z))
            b((x1+x2)/2,Y,z-.51,x2-x1,.17,.28,red)
    def step(x,y,z,u,v,t,w=2.58):
        dx=u-x;dy=v-y;h=t-z
        length=(dx*dx+dy*dy)**.5
        n=round(abs(h)/.18)
        def p(a,s,k=0):return (x+a*dx-s*dy/length,y+a*dy+s*dx/length,z+a*h+k)
        g.extrude([p(0,-w/2),p(1,-w/2),p(1,w/2),p(0,w/2)],(0,0,-.45),slab)
        for j in range(n):
            top=max(z+j*h/n,z+(j+1)*h/n)
            g.extrude([(*p(k/n,s)[:2],top) for k,s in [(j,-w/2),(j+1,-w/2),(j+1,w/2),(j,w/2)]],(0,0,-.22),wall)
        for s in (-w*.46,w*.46):
            bal(p(0,s),p(1,s))
            g.beam(p(0,s,-.4),p(1,s,-.4),.2,railcol,6)

    part('邮电局 · 百米竖井')
    annex.tower(g,'邮电广播站',31,-98,-96,20,20,157,'#C2B299',style=1)
    for x in (21.56,25,37,40.44):
        for y in (-108.72,-87.28):
            b(x,y,-16.1,1.16,1.77,159.8,wall)
    for x in (20.85,41.15):
        b(x,-98,-17,1.95,5.4,158,slab)
        b(x,-98,-17,2.03,2,158,teal)
    for s in (-1,1):
        y=-98+s*10.88
        # 南面通勤廊桥接入大楼中间，竖匾靠西侧窗间墙安装。
        x=26.22 if s<0 else 31
        if s<0:
            y-=1.34
            for z in (36,46,56):b(x,y+1.28,z,.3,2.38,.37,railcol)
        b(x,y,46,6.22,1.07,27.52,jade)
        g.text('邮电广播站',(x,y+s*.63,46),4.29,red,True,angle=0 if s==-1 else pi)
    portal(g,(31,-87.94,20),4)
    foot(31,-87.65,20,5.25,1.85)
    # 空中播音室。向外斜开的两圈排窗，四角切削。
    part('外挑播音舱和屋顶喇叭')
    def pts(z,w,d):
        return [(31+x,-98+y,z) for x,y in [(-w+3,-d),(w-3,-d),(w,-d+3),(w,d-3),(w-3,d),(-w+3,d),(-w,d-3),(-w,-d+3)]]
    layers=[(58,10,9.9),(63,13.37,12.19),(64.5,13.48,12.28),(68,14,13.27),(69,14,13.27),(72,13.15,12.51),(73.15,13.59,12.6)]
    for a,d,c in zip(layers,layers[1:],(slab,wall,dark,wall,'#475D61',wall)):
        P=pts(*a);Q=pts(*d)
        for j in range(8):
            quad=[P[j-1],P[j],Q[j],Q[j-1]]
            if c in (dark,'#475D61'):
                g.glaze(quad)
            else:
                g.poly(quad,c)
            if c==dark or c=='#475D61':
                n=8 if j%2 else 2
                for k in range(n):
                    def m(L):return tuple(r+(s-r)*k/n for r,s in zip(L[j-1],L[j]))
                    g.beam(m(P),m(Q),.11,wall,5)
    for i,(level,ht) in enumerate(((64.5,3.5),(69,3))):
        g.extrude(pts(level,13.47,12.37),(0,0,.14),wall)
        g.extrude(pts(level+ht,13.08,12.41),(0,0,-.13),white)
        room=high_rooms.Hall(g,'邮电广播站 · 播音舱'+str(i+1),31,-98,level,ht)
        if i:room.offices(19,15)
        else:
            # 下舱是发射值班室，背后的厚墙封住电梯核。两扇实门分隔检修间和监控席。
            room.b(0,5.09,0,17.4,7.73,room.h,teal)
            room.b(0,1.16,0,17.68,.17,room.h,wall)
            room.b(0,1.032,0,17.68,.12,1.17,high_rooms.jade)
            for k in (-1,1):
                room.b(7.38*k,.982,0,1.61,.18,2.64,high_rooms.iron)
                room.b(7.38*k,.87,0,1.41,.12,2.33,high_rooms.wood)
                room.b(7.38*k,.762,1.17,1.048,.121,.83,'#8FABA5')
                room.b(8.66*k,-3,0,.31,8.27,room.h,high_rooms.jade)
                room.lamp(5.11*k,-4.3,True,3.5,2.83)
            room.rack(-4.53,.74,3.31,False)
            room.rack(4.67,.74,3.23)
            room.console(-2.09,-2.65,2)
            room.b(-.02,.871,.73,4.93,.31,2.02,high_rooms.wood)
            room.b(-.02,.683,.89,4.71,.116,1.748,high_rooms.iron)
            for k in range(3):
                for n in range(8):
                    room.b(-2.04+n*.565,.601,1.18+k*.491,.39,.129,.154,
                           high_rooms.cream if (n+3*k)%7==0 else high_rooms.jade)
            # 台面上的开盘录音机、切换推子、监听音箱和交班日志。
            room.desk(2.46,-3.05,3.76,1.23)
            room.bench(2.34,-4.24,1,high_rooms.red)
            room.b(2.16,-2.91,.812,1.84,.68,1.14,high_rooms.iron)
            for k in (-1,1):
                def reel(t,r,col):
                    g.beam(room.p(2.16+k*.43,t,1.49),room.p(2.16+k*.43,t-.066,1.49),r,col,20)
                reel(-3.225,.383,high_rooms.ivory)
                reel(-3.28,.106,high_rooms.wood)
                room.b(2.16+k*1.274,-2.88,.812,.49,.634,.814,high_rooms.wood)
                g.beam(room.p(2.16+k*1.274,-3.16,1.23),room.p(2.16+k*1.274,-3.247,1.23),.189,high_rooms.iron,12)
            for j in range(7):
                room.b(1.52+j*.221,-3.42,.812,.058,.403,.035,high_rooms.iron)
                room.b(1.52+j*.221,-3.45+.048*(j%3),.846,.112,.078,.061,high_rooms.red)
            room.b(3.854,-3.26,.812,.517,.687,.06,high_rooms.ivory)
            room.lamp(1.73,-2.46,False,4.3,2.9)
            room.bench(5.675,-6.67,4,high_rooms.red)
            room.bench(-5.675,-6.67,3,teal)
        room.finish()
    g.poly(pts(*layers[-1]),slab)
    for x in (21,27,35,41):
        for s in (-1,1):
            g.beam((x,-98+s*10,57.6),(x,-98+s*12.9,64),.43,wall,6)
    b(31,-98,74.73,10,8,3.18,teal)
    # 广播桅杆立在机房正中，四支号筒向外放射。
    g.cyl((31,-98,86.26),.32,20,white,10)
    for i in range(5):
        z=76.34+i*3.25
        r=2.94-i*.49
        for j in range(4):
            a=j*pi/2
            p=(31+r*cos(a),-98+r*sin(a),z)
            q=(31+(r-.49)*cos(a),-98+(r-.49)*sin(a),z+3.25)
            g.beam(p,q,.17,red if i%2==0 else white,6)
            g.beam(q,(31-r*sin(a),-98+r*cos(a),z),.11,railcol,5)
            g.beam(p,(31-r*sin(a),-98+r*cos(a),z),.11,red,5)
    g.sphere((31,-98,96.33),.36,'#FF361C*3',10,6)
    for sign in (1,-1):
        for x in (22.5,39.5):
            g.cyl((x,-98+sign*7,75.94),.26,5.61,railcol)
            def ring(y,r):
                return [(x+r*cos(i*pi/7),-98+sign*y,78.5+r*sin(i*pi/7)) for i in range(14)]
            A=ring(6.5,.46);B=ring(11.6,2.26);C=ring(11.62,1.93)
            for i in range(14):
                g.poly([A[i-1],B[i-1],B[i],A[i]][::sign],gold)
                g.poly([B[i-1],C[i-1],C[i],B[i]][::sign],white)
            g.poly(C[::-sign],dark)

    part('上街 · 总站接驳天台')
    annex.tower(g,'大众录像厅',55.875,-90.2,-96,18.75,10.6,113.1,pink,style=1)
    block(66,86,-95.44,-84.3,0,jade)
    annex.tower(g,'工人旅社',91.875,-90.3,-96,10.75,10.6,118.6,wall,style=1)
    foot(76,-90,.045,20.74,12)
    for x in (68.86,83):
        shop(x,-88.1,0,5.41,6.3,'音像店' if x<72 else '粥粉面',red if x>72 else teal)
    bal((65.73,-84.11,0),(72.41,-84.11,0))
    bal((75.6,-84.11,0),(86.23,-84.11,0))
    bal((65.75,-95.95,0),(72.73,-95.95,0))
    bal((75.27,-95.95,0),(86.23,-95.95,0))
    overpass(40.96,46.7,-93.26,9.8)
    portal(g,(41.05,-93.26,9.8),2.6,1)
    portal(g,(46.45,-93.26,9.8),2.6,1)
    b(57,-96.66,4.46,2.6,.37,15.88,teal)
    g.text('大众录像厅',(57,-96.93,4.47),1.92,white,True)
    b(55,-90,18.32,5.61,5.68,2.39,slab)
    g.cyl((89,-90,23.84),1.92,2.51,slab)
    b(93.03,-96.56,7.2,2.61,.46,12.58,red)
    g.text('工人旅社',(93.03,-96.86,7.2),2.16,white,True)
    for x,zs in [(57,(-2,4,11)),(93.03,(2,7,12.7))]:
        for z in zs:
            b(x,-95.95,z,1.88,1.36,.27,railcol)

    part('百步梯 · 四折下降二十四米')
    # 两头平台由下层楼外挑托臂支住，共用边沿留出通行口。
    for i in range(4):
        y=-97.38-3.22*i
        x,u=(72.65,62.15) if i%2==0 else (62.15,72.65)
        step(x,y,-6*i,u,y,-6*(i+1))
    foot(74,-97.38,0,2.7,2.78)
    bal((75.29,-96,0),(75.29,-98.66,0))
    bal((75.29,-98.66,0),(72.73,-98.66,0))
    for i in range(3):
        x=60.8 if i%2==0 else 74
        y=-98.99-3.22*i
        h=-6*(i+1)
        foot(x,y,h,2.7,5.82)
        s=-1 if i%2==0 else 1
        bal((x+s*1.27,y+2.85,h),(x+s*1.27,y-2.85,h))
        for j in (-1,1):bal((x-1.28,y+j*2.85,h),(x+1.29,y+j*2.85,h))
        g.beam((x,y,h-.4),(x,y,-54),.49,slab)
        g.beam((x,y,h-3.37),(x,y-2.52,h-.4),.28,railcol)
        g.beam((x,y,h-3.37),(x,y+2.52,h-.4),.28,railcol)
        g.beam((x+s*1.23,y,h),(x+s*1.23,y,h+2.6),.079,teal)
        g.sphere((x+s*1.23,y,h+2.75),.32,lit,10,6)
    foot(74,-109.9,-24,2.7,8.38)
    bal((75.27,-105.75,-24),(75.27,-114.06,-24))
    bal((72.74,-108.37,-24),(72.74,-114.06,-24))
    bal((72.74,-105.75,-24),(75.27,-105.75,-24))
    for y,z in [(-97.45,0),(-109.13,-24)]:
        g.beam((74,y,-54),(74,y,z-.18),.52,slab)

    part('下街 · 四层屋顶市场')
    block(54,81,-113.67,-96.32,-54,slab)
    block(18,40,-126.35,-112.41,4.25,jade,band=1)
    block(41.3,52,-126.6,-112.19,-11,pink)
    block(52.23,71.07,-126.3,-114.36,-30,jade,band=1)
    block(71.3,97.23,-126.7,-114.26,-24,wall)
    block(78,97.18,-111.86,-97.75,-11.73,pink,band=1)
    block(45.7,53.73,-111.6,-98.49,-38.72,wall)
    foot(81.6,-119.72,-23.95,20.83,11.53)
    foot(61.61,-119.74,-29.95,19.29,11.84)
    for j,(x,z,n) in enumerate(((56.3,-30,'百货'),(63.9,-30,'修鞋配匙'),(75.45,-24,'杂货铺'),(82.3,-24,'华兴饭店'),(89.2,-24,'冷饮'))):
        shop(x,-122.85 if z==-30 else -122.6,z,6.65,5.7 if z==-30 else 6.49,n,(teal,red,'#365376')[j%3],1)
    shop(81.51,-105.83,-11.73,6.13,7.62,'理发厅',red,1)
    shop(88.93,-105.83,-11.73,8.12,7.62,'山城火锅',teal,1)
    shop(30,-121,4.25,12.18,8.65,'人民书店',red,1)
    # 下街再沿铺面落六米，向西穿过小巷进入更低的楼顶。
    step(71.44,-116.2,-24,60.93,-116.2,-30)
    bal((71.43,-114.12,-24),(72.69,-114.12,-24))
    bal((75.31,-114.12,-24),(97.18,-114.12,-24))
    bal((56.55,-113.93,-30),(70.97,-113.93,-30))
    bal((78.2,-99.31,-11.73),(96.94,-99.31,-11.73))
    step(55.2,-113.87,-30,55.2,-99.76,-38.72)
    foot(54.47,-98.59,-38.72,4.23,2.5)
    bal((56.51,-97.44,-38.72),(56.51,-99.67,-38.72))
    bal((56.51,-97.44,-38.72),(52.38,-97.44,-38.72))
    # 跨窄巷晒台、退台水箱、檐下小灯和落地管线。
    for x,y,z in [(49,-120,-11),(95.09,-103,-11.73),(21.7,-118,4.25),(95.04,-121,-24)]:
        g.cyl((x,y,z+1.69),1.9,3.36,slab)
        g.cyl((x,y,z+3.43),2.07,.25,teal)
    for z in (-16,-22,-34):
        overpass(39.91,41.45,-119,z,2.41)
        for x in (40.04,41.26):
            portal(g,(x,-119,z),2.41,1)
    # 左边从住宅墙面伸出老式灯箱，行人下楼时能看见下街的铺号。
    for x,y,z,name,c in [(78.54,-101.1,-16.9,'大众浴池',red),(46.44,-106.43,-44,'机电维修',teal)]:
        for h in (-2.5,2.5): b(x-.57,y,z+h,4.17,.18,.23,railcol)
        b(x-2.18,y,z,1.96,.51,6.65,c)
        for s in (-1,1):
            g.text(name,(x-2.18,y+s*.34,z),1.26,white,True,angle=pi if s==1 else 0)
    for x in (47.3,48.42):
        g.beam((x,-96.49,13.74),(x,-96.49,-45.6),.31,red)
        g.beam((x,-96.49,-45.6),(x,-99.73,-45.6),.31,red)
        g.beam((x,-96.49,13.74),(x,-94.22,13.74),.31,red)
