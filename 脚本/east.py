"""东山三台地。民航调度总楼、跳水馆和环翠邨的基础标高分别是 118、144、108。"""
from math import sin, cos, tau, pi
from random import Random
from routes import rail


def build(g):
    import high_rooms as hr
    rnd=Random(7508)
    shell='#D8CEB0'; stone='#BBAF99'; sand='#D1BFA3'; red='#A04234'
    rust='#70463B'; teal='#40746F'; mint='#89B1A4'; rose='#B5776D'
    iron='#4C4B48'; dark='#30414A'; panel='#576B69'; gold='#EDC377'
    light='#FFBC66*1.7'; cold='#BAF0EB*1.12'; jade='#65897E'

    def name(s):g.group('32 东山三台地',s)
    def b(x,y,z,w,d,h,c):g.box((x,y,z+h*.5),(w,d,h),c)
    def slab(x,y,z,w,d,h,c,r=0):
        if not r:return b(x,y,z,w,d,h,c)
        l=x-w*.5;m=x+w*.5;a=y-d*.5;k=y+d*.5
        g.extrude([(X,Y,z) for X,Y in [(l+r,a),(m-r,a),(m,a+r),(m,k-r),(m-r,k),(l+r,k),(l,k-r),(l,a+r)]],(0,0,h),c)
    def line(a,b,r,c):g.beam(a,b,r,c,5)
    def yz(x,w,pts,c):g.extrude([(x,y,z) for y,z in pts],(w,0,0),c)
    def xz(y,d,pts,c):g.extrude([(x,y,z) for x,z in pts],(0,d,0),c)
    def sign(text,x,y,z,w,h,col,west=False,ink=shell):
        b(x,y,z-h/2,.52 if west else w,w if west else .52,h,col)
        g.text(text,(x-.31*west,y-.31*(not west),z),min(w,h)*.76 if max(w,h)/len(text)>min(w,h) else max(w,h)/len(text)*.82,ink,h>w,-pi/2 if west else 0)
    def house(x,y,z,w,d,levels,c,mode=0,pitch=3.16,use=None):
        h=levels*pitch
        if use:
            for k in range(levels):
                kind='泳校' if use=='游泳学校' and k%2==0 else ('机房' if k%4==0 else '办公')
                hr.workshop(g,use,x,y,z+k*pitch,w,d,pitch-(.56 if k==levels-1 else 0),c,kind,k)
        else:
            b(x,y,z,w,d,h,c)
        b(x,y,z+h-.56,w+.81,d+.81,.57,sand)
        for face,(u,v,l,dp) in enumerate(((1,0,w,d),(0,1,d,w),(-1,0,w,d),(0,-1,d,w))):
            def p(a,j,t):return (x+u*a+v*(dp*.5+j),y+v*a-u*(dp*.5+j),t)
            def stripe(a,j,t,L,H,col):
                aa=a-L*.5;bb=a+L*.5
                g.poly([p(aa,j,t),p(bb,j,t),p(bb,j,t+H),p(aa,j,t+H)],col)
            n=max(2,round((l-.7)/(4.3 if mode==2 else 3.35)));dx=(l-1)/n
            for k in range(levels):
                if use:continue
                zz=z+pitch*k
                if mode==2:
                    stripe(0,.04,zz+.65,l-.88,pitch*.61,panel if k%3 else dark)
                for j in range(n):
                    a=(j+.5-n/2)*dx
                    if mode==2:
                        stripe(a-dx*.5,.085,zz+.65,.18,pitch*.61,shell)
                        if rnd.random()<.047:stripe(a,.075,zz+.65,dx*.81,pitch*.5,light)
                    else:
                        stripe(a,.06,zz+.68,dx*(.69 if mode==0 else .86),pitch*.55,rnd.choice([panel,dark,'#435355']) if rnd.random()>.045 else light)
                        if face in [0,3] and k%3!=2:stripe(a,.115,zz+.65,.091,pitch*.59,stone)
                if mode==1 and face in [0,3] and k%2:
                    px,py,_=p(0,.22,zz)
                    b(px,py,zz+.12,l if u else .68,l if v else .68,.34,rit[k%3])
                if mode==0 and face in [0,3] and k%3==1:
                    px,py,_=p(-l*.22,.36,zz)
                    b(px,py,zz+.41,.94,.87,.64,shell)
            if mode==2:
                for i in range(0,n+1,2):
                    px,py,_=p((i-n/2)*dx,.17,z);b(px,py,z,.51,.51,h+.2,shell)
        return z+h
    rit=[teal,shell,stone]
    def band(x,y,z,a,r,h,A,R,c,n=28):
        def ring(A,R,Z):return [(x+A*cos(i*tau/n),y+R*sin(i*tau/n),Z) for i in range(n)]
        vs=ring(a,r,z)+ring(A,R,z+h)
        g.face3(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c)
    def discs(x,y,z,arr,n=28):
        a,_=arr[0]
        g.poly([(x+a*cos(i*tau/n),y+a*sin(i*tau/n),z) for i in range(n)][::-1],stone)
        for h,t,c in arr[1:]:
            band(x,y,z,a,a,h,t,t,c,n)
            a=t;z+=h
        g.poly([(x+a*cos(i*tau/n),y+a*sin(i*tau/n),z) for i in range(n)],stone)
    def pavilion(x,y,z,l,sgn,clr):
        # 临街商铺是分离的薄壳，留出柜台后方的进深。
        name(sgn+' · 门面')
        b(x,y+2.7,z,l,.27,4.22,stone)
        for i in [-1,1]:b(x+i*(l*.5-.14),y,z,.28,5.5,4.22,sand)
        b(x,y,z+4.1,l+.29,6.12,.36,stone)
        b(x,y-3.1,z+2.59,l,1.63,.24,clr)
        b(x,y-3.3,z+2.48,l*.76,.25,.13,light)
        sign(sgn,x,y-2.92,z+3.56,l,1.55,clr)
        name(sgn+' · 可替换橱窗')
        b(x,y-2.37,z+.15,l-.47,.1,2.53,dark)
        for k in [-1,0,1]:b(x+l*k*.26,y-2.48,z,.12,.23,2.63,sand)

    # 民航。双侧宿舍胸墙和顶部调度室承托两端出挑的倒梯形观察舱。
    name('空港里 · 旧街屋面')
    slab(136,55,118,60,85,3.8,stone,8)
    slab(136,55,121.7,62,86,1.3,shell,8)
    house(141,59,123,34,65,10,stone,2,3.6)
    house(121,36,123,18,26,15,rose,1)
    house(119,78,123,17,24,8,mint,0)
    house(158,48,123,14,52,12,jade,1)
    for x,s,c in [(113,'机票代售',red),(125,'东山饭店',teal),(137,'民航班车',rust),(149,'行李寄存',teal)]:
        pavilion(116.4 if x==113 else x,19,123,6.1 if x==113 else 10.9,s,c)
    name('民航 · 飞行员宿舍与食堂')
    slab(139,58,158.93,38,70,2,teal,2)
    house(138,31,160.93,27,17,29,mint,0,3.24)
    house(140,80,160.93,31,23,30,sand,2,3.16)
    house(138,54,160.93,29,29,8,rose,1,3.38)
    slab(137,55,187.95,34,45,1.73,shell,3)
    # 折角贯通天井，四边由实体梁和两个塔身围成。
    name('民航 · 风洞')
    for flip in [-1,1]:
        def wing(ps,c):
            yz(123,30,[(54+flip*y,z) for y,z in ps],c)
        wing([(14,230),(14,247),(0,247),(0,243)],stone)
        wing([(14,187),(14,201),(4,189),(4,187)],shell)
        for u in [121.1,153]:
            yz(u,2,[(54+flip*y,z) for y,z in [(16,199),(16,231),(0,247),(0,243),(13,229),(13,201),(3,189),(8,189)]],sand)
    slab(139,57,245,38,73,6.5,stone,3.5)
    for x in (123,152):
        for y in (24,36.8,71,88.7):b(x,y,159,2.93,2.3,96.2,shell)
    sign('东山民航',121.25,30.7,218,11,35,teal,True)
    sign('航空运输',138,21.24,225,19,5.8,red)
    for j in range(6):
        x=128+j*4.7
        b(x,21.73,171,.88,1.83,47.51,stone)
    name('民航 · 大翼指挥厅')
    for x in [120,128,145,155]:
        yz(x,2.1,[(22,229),(24,254),(14,256),(6,255)],shell)
        yz(x,2.1,[(91,236),(90,254),(97,255),(103,255)],shell)
    # 机翼成折线，反斜玻璃后退一格。
    def cabin(z,w,d,t,u,h,color):
        def ring(a,b,k):
            return [(138+i*a,55+j*b,k) for i,j in [(-1,-.78),(-.69,-1),(.69,-1),(1,-.78),(1,.78),(.69,1),(-.69,1),(-1,.78)]]
        p=ring(w,d,z);q=ring(t,u,z+h)
        if z==257.5:
            room=hr.Hall(g,'东山民航 · 大翼调度席',138,55,z,h)
            hr.shell(g,[s[:2] for s in p],z,h,mint,.77,.52,3.7,[s[:2] for s in q])
            room.control(24,22)
            for k in (-1,1):
                for j in range(4):
                    room.console(13*k,-34+20*j)
                room.console(8*k,37)
                room.b(0,k*21,0,16,6,room.h,teal)
                for j in (-1,1):
                    room.b(0,k*21+j*3,.06,2.2,.18,2.71,iron)
                    room.b(0,k*21+j*3,2.85,3.1,.26,.38,light)
                    for i in (-1,1):room.rack(5.41*i,k*21+3.26*j,3.485,False,-j)
            room.finish()
            return
        g.poly(p[::-1],stone);g.poly(q,color)
        for j in range(8):
            g.poly([p[j-1],p[j],q[j],q[j-1]],color)
            if color==dark:
                N=round(sum((p[j-1][m]-p[j][m])**2 for m in range(2))**.5/3.7)
                for k in range(N):
                    def interp(R):return tuple(a+(b-a)*k/N for a,b in zip(R[j-1],R[j]))
                    line(interp(p),interp(q),.16,sand)
    cabin(251.5,18,34,24,48,6,shell)
    cabin(257.5,23,47,26,50,9,dark)
    cabin(266.5,27,51,27,51,1.3,red)
    cabin(267.8,27,51,24,46,3.5,shell)
    cabin(271.3,22,43,20,41,2,dark)
    cabin(273.3,22,43,23,45,1.8,stone)
    # 沿塔身连续的拱肋衔接挑檐。
    for y in [24,37,71,88]:
        xz(y-.72,1.44,[(123,229),(124,256),(114,267),(110,268),(113,257)],stone)
    name('东山雷达站')
    house(137,58,275.1,21,34,4,mint,2,3.6)
    for i in range(6):
        y=43+6*i
        b(125.7,y,275,2.4,1.44,17,stone)
    discs(137,66,289.5,[(8,0),(7,9,stone),(3,17,sand),(.7,17,teal),(3.5,17,dark),(1,18,shell),(1,17,teal)],24)
    g.sphere((137,66,304.1),13.5,shell,24,12)
    for j in range(12):
        a=j*pi/6
        def arc(t):return (137+13.56*cos(a)*cos(t),66+13.56*sin(a)*cos(t),304.1+13.55*sin(t))
        for k in range(6):line(arc(k*pi/12),arc((k+1)*pi/12),.096,stone)
    for i in range(6):g.cyl((137,66,317.6+2.35*i),.47-i*.052,2.39,red if i%2 else shell,9)
    g.sphere((137,66,331.18),.62,'#FF2200*2.5',9,6)
    # 民航的蓝白燕翼标刻在正面四层机房。
    for s in [-1,1]:
        xz(40.49,.67,[(137,278),(137+s*10,287),(137+s*4.6,285),(137,281.4)],red)
    sign('民航',136.6,40.4,278,8,3,teal)

    # 山腰体育中心。原造船厂屋顶凿出泳池，斜撑与反折莲瓣围住露天看台。
    name('东山体育场 · 厂房底座')
    slab(135,-27.5,144,61,80,2.63,stone,6)
    slab(135,-27.5,146.6,62,80,1.4,mint,6.8)
    house(128,-35,148,32,42,6,red,2,3.5)
    house(146,-32,148,16,37,7,sand,0,3)
    house(161.5,-15,148,9,29,7,stone,0)
    house(131,3,148,33,13,8,teal,1,use='游泳学校')
    sign('游泳学校',113.72,3,161,10,3.55,teal,True)
    for s in [-1,1]:
        for i in range(5):
            x=117+6.4*i
            line((x,-35+s*17,153),(x,-35+s*23,168),1.35,stone)
    for j,txt in enumerate(['体育用品','大众冰室','国营理发','水上乐园']):
        pavilion(148.7 if j==3 else 113+j*12,-60.5,148,9.25 if j==3 else 11.36,txt,[teal,red,rust,jade][j])
    name('东山跳水馆 · 里圈看台')
    x,y=130,-34
    def pt(t,a,b,z):return (x+a*cos(t),y+b*sin(t),z)
    def deck(a,b,z,c):
        g.poly([pt(i*tau/64,a,b,z) for i in range(64)],c)
    for z,a,d,h,e,f,c in [(166,17,19,5,23,26,stone),(171,23,26,1,24,27,teal),
            (172,23,26,4,24,27,dark),(176,24,27,2,25,28,shell),(178,25,28,3,26,29,teal)]:
        if z==172:
            hr.sports(g)
        else:
            band(x,y,z,a,d,h,e,f,c,64)
    for i in range(64):
        angle=tau*i/64
        line(pt(angle,22.84,25.84,171.8),pt(angle,24.1,27.1,176.1),.14,stone)
        if not i%4:line(pt(angle,16,18,159),pt(angle,24,26,173),.72,shell)
    deck(26,29,181,stone)
    b(x,y,181.02,18,27,.05,'#357C87')
    for j in range(-3,4):
        b(x+j*2.38,y,181.08,.15,26,.035,'#AFD9C8')
        b(x+j*2.38,y-13.66,181,.46,.56,.512,teal)
        b(x+j*2.38,y-13.66,181.51,.71,.84,.157,shell)
    for k in (-1,1):
        for j in (-12,-6,0,6,12):
            b(x+k*10.51,y+j,181,1.043,2.82,.85,shell)
            b(x+k*10.51,y+j,181.85,1.08,2.89,.087,mint)
            b(x+k*11.53,y+j,181,.76,.73,.55,red)
    for j in range(7):
        a=17+j*1.05;d=20+j*1.1;z=181+.53*j
        for i in range(32):
            if i%8 in [3,4]:continue
            p=tau*i/32;q=tau*(i+1)/32
            g.extrude([pt(p,a,d,z+.53),pt(p,a+1.01,d+1.08,z+.53),pt(q,a+1.01,d+1.08,z+.53),pt(q,a,d,z+.53)],
                      (0,0,-.53*(j+1)),[rose,stone,sand,red][j%4])
    name('东山跳水馆 · 悬挑花冠')
    for i in range(16):
        a=tau*i/16
        def rib(t):
            A=a+t*pi/8
            e=sin(t*pi); rise=4.5*(1+cos(A-.53))
            return [pt(A,24.79,27.82,177.8),pt(A,29+e,32+e,187.5+e+rise*.4),
                    pt(A,26,29,190+e*2+rise),pt(A,16-e,19-e,191+e*3+rise)]
        for k in range(6):
            L,R=rib(k/6),rib((k+1)/6)
            for j,c in enumerate([dark,shell,mint if i%2 else jade]):
                g.poly([L[j],R[j],R[j+1],L[j+1]],c)
            line(L[-1],R[-1],.35,shell)
            line(L[1],R[1],.26,red)
        Q=rib(0)
        for j in range(3):line(Q[j],Q[j+1],.57,shell)
    sign('东山体育馆',100.95,-34,186.6,23.4,4.49,red,True)
    for y0 in [-42,-26]:
        line((101.3,y0,185.7),(106,y0,182),.31,iron)
    name('东山跳水馆 · 弧面跳台')
    yz(128.8,2.4,[(-19.6,181),(-16.7,181),(-16.7,198.4),(-21.75,198.4),
                    (-21.75,197.4),(-19.65,195)],sand)
    for h in [5.2,9.1,13,17.4]:
        z=181+h
        b(130,-20,z,4.2,6.4,.55,shell)
        b(130,-24,z+.35,1.9,4,.25,teal)
        rail(g,(127.98,-17,z+.55),(127.98,-23,z+.55))
        rail(g,(132.02,-17,z+.55),(132.02,-23,z+.55))
    # 圆筒形的记分台与相连的长体校办公翼。
    name('体工大队 · 训练塔')
    house(154,5.5,148,19,11,18,rose,1)
    b(153.5,3,204.7,11,11,20,sand)
    for j in range(6):
        z=206+j*3
        g.beam((148.2,2,z),(147.8,2,z),1.06,teal,12)
    for k in range(4):
        a=k*pi/2+.5
        line((153.5+4*cos(a),3+4*sin(a),217),(153.5+9*cos(a),3+9*sin(a),226),.8,stone)
    discs(153.5,3,224,[(5,0),(5,11,stone),(1,11.5,shell)])
    room=hr.Hall(g,'体工大队 · 竞赛记分室',153.5,3,230,4)
    hr.shell(g,hr.oval(153.5,3,11.5,11.5,28),230,4,shell,.79,.34,top=hr.oval(153.5,3,12.3,12.3,28))
    room.control(14,14)
    room.finish()
    discs(153.5,3,234,[(12.3,0),(1,12.5,shell),(2,8.4,red)])
    for i in range(24):
        a=i*pi/12
        line((153.5+11.5*cos(a),3+11.5*sin(a),230),(153.5+12.5*cos(a),3+12.5*sin(a),234),.14,shell)
    sign('体工大队',153.5,-2.86,215,6.4,16,teal)
    # 训练塔顶举起的火炬，八片氧化铜反射板。
    g.cyl((153.5,3,239.2),1.9,5,red,12)
    discs(153.5,3,241,[(2,0),(3,6.2,rust),(1,6.26,gold)],16)
    for j in range(8):
        a=j*pi/4
        tip=(153.5+2*cos(a+1.2),3+2*sin(a+1.2),250+j%3*2.2)
        g.poly([(153.5+5.7*cos(a),3+5.7*sin(a),245),(153.5+5.7*cos(a+.8),3+5.7*sin(a+.8),245),tip],gold if j%2 else '#BD582D')

    # 环翠邨。西南圆角连街铺，房子背后的开天井由退进的宿舍和围廊相咬。
    name('环翠邨 · 梯田')
    slab(134,-102,108,61,68,4,stone,7.1)
    slab(134,-102,111.97,62,68,1,teal,8)
    house(134,-114,113,45,22,7,sand,2,3.6)
    house(147,-87,113,29,32,8,jade,1,3.15)
    house(117,-87,113,21,30,13,mint,0,3.19)
    slab(139,-101,138.15,47,56,1.35,shell,6)
    # 后排住宅从前街上方再退三层，天井开口朝向旧商业街。
    house(148,-83,139.5,26,15,17,stone,1)
    house(153,-101,139.5,16,21,22,rose,0)
    house(153,-114,139.5,17,6,13,sand,1)
    house(125,-119,139.5,24,14,10,mint,2)
    house(135,-76,139.5,12,11,11,shell,0)
    house(112,-93,154.4,10,17,7,rose,0)
    # 高区长街承托另一组看得见底面的半圆形外廊。
    name('环翠邨 · 圆角露台')
    def drum(x,y,z,r,n,h,c):
        for i in range(n):
            t=z+i*h
            g.cyl((x,y,t+h*.5),r-.5,h,dark,20)
            g.cyl((x,y,t+.54),r,1.08,c,20)
            g.cyl((x,y,t+1.08),r+.07,.21,stone,20)
            for k in range(10):
                a=k*pi/5
                g.cyl((x+(r-.54)*cos(a),y+(r-.54)*sin(a),t+h*.5),.12,h,shell,5)
        g.cyl((x,y,z+n*h),r+.18,.4,stone,20)
    drum(113,-120,113,6.4,18,3.22,rose)
    drum(144,-106,139.5,4.3,14,3.2,mint)
    drum(133,-82,139.5,3.1,13,3.2,rose)
    sign('环翠邨',124,-126.5,156.8,7.66,20,teal,ink=gold)
    # 伸出商店门厅的港式竖挂牌。
    for x,label,c in [(115,'祥记茶餐厅',red),(128,'瑞丰百货',teal),(141,'海燕冰室',red),(154,'影碟出租',rust)]:
        pavilion(x,-131,113,12.6,label,c)
    # 铺前再挑出人行面。小卖部的门楣距栏杆接近四米。
    name('环翠邨 · 店前街')
    b(134.5,-135.82,112.42,53,4.65,.58,stone)
    rail(g,(108,-138,113),(161,-138,113))
    for x in [109,119,129,139,149,159]:
        line((x,-131,108.39),(x,-137.41,112.65),.34,iron)
        g.cyl((x,-137.91,114.71),.118,3.42,iron,7)
        g.sphere((x,-137.91,116.47),.39,light,8,5)
    for x in [108,161]:
        rail(g,(x,-138,113),(x,-132,113))
    name('环翠邨 · 临街竖招')
    for x,k,t in [(131,136,'百貨'),(142,131,'髮廊'),(152,127,'茶市')]:
        for hh in [-3.7,3.7]:line((x,-124,k+hh),(x,-132,k+hh),.13,iron)
        sign(t,x,-132.13,k,4.9,10.6,red if x==131 else teal,True,light)
        g.text(t,(x+.31,-132.13,k),3.64,gold,True,pi/2)
    name('环翠邨 · 空中里巷')
    for y in [-92,-110]:
        b(136.51,y,139.5,.66,.66,28.44,stone)
    for z in [142.66,148.98,155.3,161.62,167.94]:
        for y in [-92,-110]:
            b(141,y,z-.42,10,2.7,.42,stone)
            rail(g,(136,y+1.25,z),(146,y+1.25,z))
        b(144.1,-100.5,z-.34,2.7,18,.34,sand)
        rail(g,(142.82,-93,z),(142.82,-109,z))
    for x,y,c in [(130,-88,red),(133,-98,teal),(122,-107,jade)]:
        pavilion(131.1 if x==130 else x,y,139.5,6.2 if x==130 else 7.4,'旧书' if x==130 else '甜品' if x==133 else '棋牌',c)
    name('环翠邨 · 通花塔')
    # 巨幅老式花格砖镂空屏风给塔顶双层机房遮阳。
    b(154,-101,209,12,14,7.72,stone)
    for x in [146.6,161]:
        for i in range(5):
            for j in range(3):
                yy=-107+i*3;zz=210.4+j*3
                yz(x,.44,[(yy-1.5,zz-1.5),(yy-1.5,zz+1.5),(yy,zz)],rose)
                yz(x,.44,[(yy+1.5,zz+1.5),(yy+1.5,zz-1.5),(yy,zz)],rose)
    b(154,-101,217.9,16,16,.57,sand)
    for x,y in [(150,-105),(156,-103),(154,-96)]:
        g.cyl((x,y,220.39),2.42,3.94,teal,13)
        g.cyl((x,y,222.4),2.76,.36,stone,13)
    # 老楼上的新楼直接坐在共同梁板上，楼下的立柱之间可看见旧水箱。
    name('环翠邨 · 天台水务所')
    for x in [141,157]:
        for y in [-88,-79]:b(x,y,193,1.74,1.64,5.4,shell)
    slab(149,-83,198.27,22,16,1.33,shell,2)
    house(149,-83,199.6,20,14,11,teal,2,use='环翠邨水务所')
    house(145,-82,234.36,10,12,4,sand,1)
    sign('水务所',149,-90.43,219,8.29,18.5,red)
    for y in [-85,-80]:
        g.cyl((145,y,249.56),1.95,5.3,jade,16)
        g.cyl((145,y,252.32),2.36,.51,sand,16)
    # 运动队的宿舍楼在卖场外侧。
    name('体校北宿舍 · 回水井')
    house(159,-55,148,11,18,9,shell,2)
    sign('水上运动队',156,-64.92,164,7.8,24,red)


    # 升降机把体育场屋面和行李街串起来，楼梯口临着公交站。
    name('东山 · 公共升降机')
    b(110,15.1,118,6,6.5,4.9,sand)
    b(110,15.1,127,6,6.5,21,sand)
    b(110,15.1,152.9,7,7.8,.8,teal)
    for z,k in [(122.9,1),(148,-1)]:
        room=hr.Hall(g,'公共升降机 · '+('上站' if k<0 else '下站'),110,15.1,z,4.1 if k>0 else 4.9)
        hr.shell(g,hr.rect(110,15.1,6,6.5),z,4.1 if k>0 else 4.9,sand,.46,.97,2.1,doors=(2 if k>0 else 0,))
        for u in [-1.32,1.32]:
            room.b(u,0,0,2.56,.24,3.34,teal)
            for t in [-1,1]:room.b(u+t*.449,.156*k,0,.884,.14,2.49,stone)
            room.b(u,.173*k,2.68,.937,.115,.392,iron)
            room.b(u,.241*k,2.72,.16,.041,.22,light)
        room.lamp(0,k*1.48)
        room.finish()
    for j in range(6):
        b(106.9,15.1,124+j*4,.35,3,1.85,dark)
    for x in (108,112):
        yz(x,.58,[(12,141),(12,147.6),(6,147.6)],stone)
    b(110,10.8,147.6,6,3,.4,shell)
    sign('升降机',106.78,15.1,138,3.8,12,red,True)
