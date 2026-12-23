"""山脊地标的公共内景。薄壳与室内共用楼层标高，不在原实心楼体内套房间。"""
from math import hypot, tau, sin, cos, pi

ivory='#DED1B5'
iron='#41464A'
red='#943C31'
jade='#548C83'
amber='#E9B350'
teal='#2E666A'
wood='#80533B'
oak='#B5814C'
blue='#365572'
sky='#9BDBD4*0.81'
cream='#FFDD96*1.8'
tube='#F9F2DC*1.58'
rust='#BB6950'
floor='#AB9B85'


def rect(x,y,w,d):
    return [(x+i*w*.5,y+j*d*.5) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]


def oval(x,y,a,b,n=24):
    return [(x+a*cos(tau*i/n),y+b*sin(tau*i/n)) for i in range(n)]


def shell(g,pts,z,h,c,sill=.74,head=.38,step=2.56,top=None,doors=(),skip=()):
    """按平面周界砌窗下墙和门楣。上下轮廓可不同，保留挑台的反斜玻璃。"""
    top=top or pts
    g.extrude([(*p,z) for p in pts],(0,0,.12),floor)
    g.extrude([(*p,z+h) for p in top],(0,0,-.15),ivory)
    for i,a in enumerate(pts):
        if i in skip:continue
        j=(i+1)%len(pts)
        b=pts[j]
        distance=hypot(b[0]-a[0],b[1]-a[1])
        n=max(1,round(distance/step))
        access=i in doors
        if access and n%2==0:n+=1
        def edge(t,k):
            return tuple((u+(v-u)*t)*(1-k/h)+(p+(q-p)*t)*k/h
                         for u,v,p,q in zip(a,b,top[i],top[j]))+(z+k,)
        def quad(l,r,v,w):
            return [edge(l,v),edge(r,v),edge(r,w),edge(l,w)]
        g.poly(quad(0,1,h-head,h),c)
        for k in range(n):
            l,r=k/n,(k+1)/n
            door=access and k==n//2
            # 窗框按实体钢梃建模，竖梃承接上下楼板，压条沿倾斜玻璃的实际轮廓布置。
            g.beam(edge(l,.08),edge(l,h-.06),.073,iron,5)
            if door:
                g.poly(quad(l,r,2.35,h-head),teal)
                g.beam(edge(l,2.35),edge(r,2.35),.066,amber,5)
            else:
                g.poly(quad(l,r,0,sill),c)
                g.glaze(quad(l,r,sill,h-head))
                for elev in (sill,h-head-.54):
                    g.beam(edge(l,elev),edge(r,elev),.045,iron,5)


class Hall:
    """以成品地面和家具组中心为原点。每个厅单独成组，方便后续替换。"""

    def __init__(self,g,title,x,y,z,h):
        self.x,self.y,self.z,self.h=x,y,z+.12,h-.27
        self.g=g
        self.saved=g.cur
        g.group('46 山城公共内景',title)

    def finish(self):
        self.g.group(*self.saved)

    def p(self,u,v,t):
        return self.x+u,self.y+v,self.z+t

    def b(self,u,v,t,w,d,h,c):
        self.g.box(self.p(u,v,t+h*.5),(w,d,h),c)

    def lamp(self,u,v,warm=False,r=3.9,level=3.27):
        h=min(level,self.h-.12)
        if self.h-h>.13:
            self.g.beam(self.p(u,v,h),self.p(u,v,self.h),.022,iron,4)
        if warm:
            self.g.cyl(self.p(u,v,h-.04),.425,.143,oak,10)
            self.g.cyl(self.p(u,v,h-.119),.386,.038,cream,10)
        else:
            self.b(u,v,h-.08,1.82,.31,.074,iron)
            for dy in (-.072,.072):
                self.b(u,v+dy,h-.12,1.68,.058,.053,tube)
        self.g.lamp(self.p(u,v,h-.165),self.p(u-r,v-r,-.025),
                    self.p(u+r,v+r,h),86,warm,.34)

    def mat(self,u,v,w,d,c):
        self.g.poly([self.p(x,y,.014) for x,y in rect(u,v,w,d)],c)

    def bench(self,u,v,n=3,c=teal,s=1,t=0):
        # 共用金属椅架，逐座保留褪色的模压胶木坐面。
        b=self.b
        for k in [-1,1]:
            b(u+k*(n*.32-.22),v,t,.082,.437,.375,iron)
        b(u,v,t+.312,n*.65,.148,.091,iron)
        for k in range(n):
            x=u+(k-(n-1)*.5)*.65
            b(x,v,t+.4,.608,.49,.095,c)
            b(x,v-.235*s,t+.491,.582,.073,.421,c)

    def desk(self,u,v,w=1.7,d=.8,c=oak,t=0):
        for k in (-1,1):self.b(u+k*(w*.5-.113),v,t,.089,d-.11,.742,wood)
        self.b(u,v,t+.742,w,d,.07,c)

    def console(self,u,v,m=3):
        # 老式控制台、显像管和一排仿电木琴键。
        b=self.b
        w=1.39*m
        b(u,v,0,w,1.04,.81,teal)
        b(u,v,.81,w+.08,1.22,.104,iron)
        for i in range(m):
            x=u+(i-(m-1)/2)*1.39
            b(x,v+.203,.914,.842,.565,.681,ivory)
            b(x,v-.09,.959,.746,.042,.562,iron)
            b(x,v-.116,1.015,.659,.032,.433,sky if i%3 else '#75C995*0.85')
            for j in range(3):
                b(x-.133,v-.135,1.321-j*.077,.28+.05*j,.008,.021,teal)
            b(x,v-.362,.915,.648,.212,.053,ivory)
            for j in range(3):b(x+.554,v-.15+.158*j,.919,.108,.107,.053,[red,amber,jade][j])
            self.bench(x,v-1.219,1,blue)
        self.lamp(u,v)

    def rack(self,u,v,w=2.35,book=True,s=1):
        b=self.b
        b(u,v+.183*s,0,w,.082,2.22,wood)
        for k in (-1,1):b(u+k*(w/2-.035),v,0,.07,.45,2.22,oak)
        for j in range(5):
            t=.115+.415*j
            b(u,v,t,w,.46,.06,oak)
            if book:
                for k in range(8):
                    b(u+(k-3.5)*(w-.17)/8,v-.03*s,t+.06,(w-.17)/8-.014,.294,
                      .21+(.045*((k+j)%4)),[red,blue,ivory,jade,amber][(3*k+j)%5])
            else:
                b(u,v-.06*s,t+.06,w-.19,.34,.344,iron)
                b(u-.21,v-.236*s,t+.122,w-.849,.03,.18,teal)
                for k in range(3):b(u+w*.5-.225-.131*k,v-.24*s,t+.21,.071,.052,.051,
                                    [amber,sky,cream][(j+k)%3])
        b(u,v,2.19,w,.46,.06,oak)

    def table(self,u,v,c=teal):
        self.desk(u,v,1.67,.95,ivory)
        for k in (-1,1):
            self.bench(u,v+.92*k,2,c,-k)
            self.g.cyl(self.p(u-.38*k,v+.24*k,.835),.16,.046,ivory,8)
            self.g.cyl(self.p(u+.17*k,v+.25*k,.926),.064,.229,[red,blue][int(k>0)],7)

    def cafe(self,w,d,lib=False):
        b=self.b
        for i in range(max(1,int((w-1)/2.52))):
            x=-w/2+2+2.48*i
            if lib or i%2==0:self.rack(x,d*.5-.67,2.34,True)
        b(0,d/2-2.48,0,w-4,.741,.91,jade if lib else rust)
        b(0,d/2-2.48,.91,w-3.87,.939,.109,ivory)
        b(-1,d/2-2.44,1.02,.72,.48,.328,iron)
        b(-1,d/2-2.66,1.18,.46,.06,.112,sky)
        self.lamp(0,d/2-2.34)
        nx=max(1,int((w-1)/3.32))
        ny=max(1,int((d-4.62)/3.16))
        for i in range(nx):
            x=(i-(nx-1)/2)*(w-1)/nx
            for j in range(ny):
                y=(j-(ny-1)/2)*(d-4.62)/ny-1.96
                if lib:
                    self.desk(x,y,2.37,.967,oak)
                    self.bench(x,y-.974,3,teal)
                    self.b(x,y,.817,.68,.33,.054,ivory)
                    self.b(x+.72,y,.817,.44,.359,.178,red)
                else:self.table(x,y,[teal,red][(i+j)%2])
                if (i+j)%2==0:self.lamp(x,y,not lib)

    def stage(self,width,depth,tall,dance=False):
        b=self.b
        # 幕前压一条黄铜脚灯，乐台边上放一架立式钢琴。
        z=tall
        t=depth/2-1.28
        b(0,t-.87,0,width-.9,3.77,.593,wood)
        b(0,t-2.75,.481,width-1,.108,.073,cream)
        b(0,t+.56,.594,width-.95,.172,z-.81,red)
        b(0,t+.412,z*.425,width*.58,.21,z*.473,ivory)
        b(0,t+.29,z*.458,width*.53,.074,z*.406,'#8C9A93')
        if dance:
            self.g.text('红 棉 歌 舞 厅',self.p(0,t+.229,z*.652),1.788,cream)
            for k in (-1,1):
                for j in range(5):
                    b(k*(6.42+.65*j),t+.188,z*.532,.341,.074,.52+j*.295,amber if j%2 else red)
        for k in (-1,1):
            for j in range(7):b(k*(width*.484-j*width*.023),t+.31*(j%2),.59,width*.025,.42,z-.84,
                                red if j%2 else '#793029')
            b(k*width*.335,t-1.69,.592,.73,.724,1.45,iron)
            for ht in (.98,1.68):
                self.g.beam(self.p(k*width*.335,t-2.1,ht),
                            self.p(k*width*.335,t-2.05,ht),.243,'#272B31',10)
        b(-2,t-.65,.59,2.05,.573,1.3,iron)
        b(-2,t-1.01,1.24,1.94,.3,.12,ivory)
        for j in range(16):b(-2.88+.118*j,t-.99,1.36,.052,.236,.06,iron)
        for u in (-4,0,4):self.lamp(u,t-1.38,True,level=z+.23)
        if dance:
            for i in range(12):
                for j in range(6):
                    self.mat((i-5.5)*1.61,(j-2.5)*1.58-1.85,1.594,1.565,
                             [ivory,amber,rust,teal][(i+j*3)%4])
            for s in (-1,1):
                for i in range(3):
                    for j in range(3):self.table(s*(12+3.58*i),-5.87+4.14*j,red)
                    self.lamp(12*s,-5.87+4.14*i,True)
            for x in [-6,0,6]:
                self.g.beam(self.p(x,-2,5.17),self.p(x,-2,self.h),.053,iron)
                self.g.sphere(self.p(x,-2,5.04),.821,'#96CCCF*1.41',14,8)
                self.lamp(x,-2,True,level=4.1)
        else:
            n=max(2,int((width-3)/1.36))
            for j in range(int((depth-5.69)/1.37)):
                y=-depth/2+1.56+j*1.37
                for s in (-1,1):
                    x=s*(n*.325+.84)
                    self.bench(x,y,n,[red,rust][j%2])
                    if j%3==0:self.lamp(x,y,True)

    def control(self,width,depth):
        # 测控台的机柜、壁面航图及值机席位。
        b=self.b
        w=width/2
        b(0,depth*.23,0,width,.34,self.h,jade)
        b(0,depth*.23-.2,2.11,width*.84,.08,1.68,ivory)
        for i in range(12):
            x=(i-5.5)*width*.066
            b(x,depth*.23-.26,2.21,width*.055,.074,1.47,blue)
            for j in range(4):
                b(x,depth*.23-.31,2.44+j*.273,width*.041,.044,.063,amber if (i+j)%3 else sky)
        # 三枚石英钟和横排时刻板。
        for i in (-1,0,1):
            x=i*2.05
            y=depth*.23-.25
            z=1.13
            self.g.beam(self.p(x,y,z),self.p(x,y-.124,z),.618,iron,20)
            self.g.beam(self.p(x,y-.125,z),self.p(x,y-.166,z),.55,ivory,20)
            for j in range(12):
                a=tau*j/12
                b(x+.46*sin(a),y-.176,z+.46*cos(a)-.025,.045,.023,.05,iron)
            for a,r in [(0,.426),((5+i)*tau/12,.315)]:
                self.g.beam(self.p(x,y-.194,z),self.p(x+r*sin(a),y-.194,z+r*cos(a)),.03,iron,5)
        for sign in (-1,1):
            self.rack(sign*(w-.32),depth*.23-.424,2.27,False)
            self.console(sign*w*.515,-depth*.114,max(2,int(w*.49)))
        self.console(0,-depth*.41,3)

    def offices(self,w,d):
        """广播站上层。中间的导播墙隔开录音间与磁带库，侧边留给来宾和监听席。"""
        b=self.b
        # 左右门洞各有一扇隔音门，控制窗只在主话筒上方留出。
        b(0,0,0,w,.32,.98,oak)
        b(0,0,2.24,w,.32,self.h-2.24,ivory)
        for s in (-1,1):
            b(s*(w/4+1.68),0,.98,w/2-3.36,.32,1.26,teal)
            b(s*(w/2-1.64),-.19,0,1.38,.097,2.36,wood)
            b(s*(w/2-1.64),-.266,1.04,.73,.07,.934,iron)
            b(s*(w/2-1.64),-.32,1.09,.62,.054,.812,'#789798')
            b(s*(w/2-.18),-.252*d,0,.36,d*.5,self.h,teal)
            b(s*(w/2-.18),.25*d,0,.36,d*.5,self.h,teal)
            self.rack(s*5.72,-.45,3.03,False)
            self.bench(6.13,-4.64+s*1.56,4,red,-s)
            self.lamp(s*5.73,-4.65,True)
        self.g.glaze([self.p(u,0,z) for u,z in ((-3.36,.98),(3.36,.98),(3.36,2.24),(-3.36,2.24))])
        for j in (-1,0,1):b(j*3.34,0,.98,.091,.253,1.26,wood)
        self.console(0,2.33,3)
        self.rack(-5.6,4.17,4.66)
        self.rack(5.6,4.17,4.66)
        self.desk(.21,-4.84,6.13,2.04,oak)
        for s in (-1,1):
            self.bench(.21+s*1.61,-3.29,1,teal,-1)
            self.bench(.21+s*1.61,-6.29,1,blue)
            self.lamp(.21+s*1.61,-4.84)
            for j in (-1,1):
                x=.21+s*1.49
                self.g.cyl(self.p(x,-4.84,.854),.21,.083,iron,12)
                self.g.beam(self.p(x,-4.84,.89),self.p(x,-4.84+.433*j,1.4),.032,iron,5)
                self.g.beam(self.p(x,-4.84+.425*j,1.391),self.p(x,-4.84+.628*j,1.429),.084,ivory,8)
                b(x+.43,-4.84+j*.74,.814,.56,.37,.044,ivory)
        b(0,-.227,2.31,1.26,.12,.29,'#D44233*1.17')
        self.rack(-6.13,-4.38,3.41,False)
        self.desk(6.13,-4.64,2.26,.91)

def sports(g):
    room=Hall(g,'跳水馆 · 热身池和更衣区',130,-34,172,4)
    shell(g,oval(130,-34,23,26,64),172,4,jade,.61,.32,top=oval(130,-34,24,27,64))
    b=room.b
    room.mat(0,0,19.37,27.34,ivory)
    b(0,0,.023,18.43,26.4,.123,'#388B9A')
    for i in range(-3,4):
        x=i*2.53
        b(x,0,.148,.127,25.37,.016,blue)
        for s in (-1,1):
            b(x,s*12.6,.15,.86,.159,.04,blue)
            b(x,s*13.4,0,.52,.52,.424,jade)
            b(x,s*13.4,.424,.713,.7,.104,ivory)
    for i in range(-3,3):
        x=(i+.5)*2.53
        for j in range(18):b(x,-12.32+j*1.45,.151,.117,1.442,.129,ivory if j%3 else red)
    for k in (-1,1):
        for i in range(3):
            x=13.5*k
            y=-8+8*i
            b(x,y+1,0,4.5,.65,2.12,blue)
            for j in range(7):
                u=x+(.611*(j-3))
                b(u,y+.65,.154,.579,.06,1.87,jade if j%2 else teal)
                b(u,y+.606,1.73,.28,.039,.138,ivory)
            room.bench(x,y-.7,5,oak,-1)
            room.lamp(x,y)
    for x in (-6,0,6):
        for y in (-11,-4,4,11):
            room.lamp(x,y)
    room.finish()


def planet(g):
    room=Hall(g,'市天文馆 · 星象展厅',49,124,170.94,4.86)
    shell(g,oval(49,124,20.5,20.5),170.94,4.86,teal,.74,.37)
    b=room.b
    g.cyl(room.p(0,0,.162),5.24,.317,blue,36)
    g.cyl(room.p(0,0,1.02),.328,1.633,amber,12)
    g.sphere(room.p(0,0,2.1),1.02,'#FFA138*1.7',24,12)
    for j,r in enumerate([1.6,2.46,3.36,4.4]):
        def pt(a):
            return room.p(r*cos(a),r*sin(a),2.1+.39*sin(2*a+j))
        for i in range(28):
            g.beam(pt(i*tau/28),pt((i+1)*tau/28),.044,amber,5)
        g.sphere(pt(1.17+j*2.31),.19+.06*j,[jade,red,sky,rust][j],12,7)
    for i in range(8):
        a=tau*i/8
        x,y=10*cos(a),10*sin(a)
        room.bench(x,y,5,teal,-1 if y>0 else 1)
        x,y=14.57*cos(a),14.57*sin(a)
        b(x,y,0,3.21,1.97,.856,oak)
        b(x,y,.863,3.36,2.07,.182,blue)
        g.sphere(room.p(x,y,1.735),.69,[blue,amber,red,jade][i%4],14,9)
        for k in range(16):
            def ring(t):return room.p(x+1.09*cos(t),y+.68*sin(t),1.735+.33*sin(t))
            g.beam(ring(k*tau/16),ring((k+1)*tau/16),.046,amber,5)
        room.lamp(x,y,True)
    for x in (-3,3):
        for y in (-3,3):room.lamp(x,y)
    room.finish()

def ship(g,pts,z,h,level):
    """不同楼层分别布置售票寄存、候船长凳、餐厅、包间和驾驶台。"""
    names=['售票寄存','候船室','茶座','观景廊','小餐厅','船长包间','调度台','驾驶台']
    x=(111 if level<6 else 115)
    q=Hall(g,'南岸客运 · '+names[level],x,-167,z,h)
    b=q.b
    shell(g,pts,z,h,[jade,jade,ivory,ivory,ivory,ivory,jade,ivory][level],
          .73,.445,2.53,doors=(10,len(pts)-1) if level==0 else ())
    if level<2:
        if level==0:
            for s in (-1,1):
                b(-8,s*2.31,0,21,.31,3.13,jade)
                for i in range(6):
                    a=-16.7+i*3.45
                    b(a,s*5.64,0,3.43,.853,1.02,teal if i<3 else wood)
                    b(a,s*5.64,1.02,3.45,1.06,.088,ivory)
                    b(a,s*5.64,2.61,3.45,.31,.67,red if i<3 else blue)
                    g.text(['售票 1','售票 2','售票 3','问讯','寄存','行李'][i],
                           q.p(a,s*5.836,2.934),.469,cream,False,pi if s==1 else 0)
                    for j in (-1,1):b(a+j*1.662,s*5.64,1.04,.112,.31,1.62,oak)
                    q.bench(a,s*3.67,1,red,s)
                    b(a-.83,s*5.66,1.114,.46,.38,.34,iron)
                    b(a-.83,s*5.87,1.182,.331,.073,.188,sky)
                    q.lamp(a,s*6.57,level=3.62)
                for xi in range(6):
                    u=-16.67+xi*3.45
                    for y in [7,11]:
                        g.cyl(q.p(u,s*y,.56),.058,1.12,iron,7)
                        g.sphere(q.p(u,s*y,1.12),.123,amber,8,5)
                    b(u,s*9,.9,.063,4,.087,red)
                for i in range(3):q.rack(-15+i*5.76,s*2.73,5.64,False,-s)
                for i in range(4):q.bench(8.13,s*(4.66+2.37*i),8,teal,s)
            for j in range(4):
                for i in range(3):
                    b(-25+i*2.42,-3+j*2.63,0,2.034,1.592,1.16,wood)
                    b(-25+i*2.42,-3+j*2.63,.19,2.14,1.69,.14,ivory)
        else:
            q.mat(-4,0,48,2.13,red)
            for i in range(5):
                for j in range(5):
                    for s in (-1,1):
                        q.bench(-23+8*i,s*(2.34+j*2.69),8,[teal,blue][i%2],-s)
                        if j%2==1:q.lamp(-23+8*i,s*(2.34+j*2.69))
            for s in (-1,1):
                b(-4,s*13,2.9,15,.24,1.72,iron)
                for i in range(3):
                    for j in range(5):b(-10+j*3,s*12.854,3.19+i*.502,2.21,.08,.16,amber)
                for i in (-1,1):b(-4+i*6,s*13,4.62,.056,.056,q.h-4.62,iron)
        b(18.5,0,0,4.32,22,q.h,jade)
        for i in [-7,0,7]:
            b(16.3,i,0,.16,2.48,2.8,iron)
            b(16.2,i,2.81,.18,2.56,.36,sky)
    elif level<6:
        for s in (-1,1):
            b(11.94,s*6.11,0,1.56,10.3,q.h,jade)
            q.rack(6.36,s*3.08,3.55,False,-s)
            for j in range(3):
                for i in range(5):
                    u=-11.92+4.27*i
                    v=s*(2.59+4.19*j)
                    if level in (2,4):
                        q.table(u,v,red if j%2 else teal)
                    elif level==3:
                        q.bench(u,v,4,blue,s)
                    else:
                        q.desk(u,v,1.89,.73,oak)
                        q.bench(u,v-.89,2,teal)
                q.lamp(-7.2,v,True)
                q.lamp(.52,v,True)
            if level==5:
                for i in range(4):
                    b(-9.64+4.28*i,s*6.93,0,.135,10.3,q.h,oak)
    else:
        q.control(16,15)
        for k in (-1,1):
            q.console(-11.42,k*2.65,3)
            q.rack(12.32,k*4.95,3.46,False,k)
    q.finish()

def kiosk(g,title,x,y,z,w,d,h,c,kind):
    """天街老铺，柜台后留一人宽通道。照相馆和冲印铺共用一套脚架相机。"""
    q=Hall(g,title,x,y,z,h)
    shell(g,rect(x,y,w,d),z,h,c,.415,h-3.14,2.1,doors=(0,))
    b=q.b
    b(0,d/2-.252,0,w-.23,.19,q.h,ivory)
    for s in (-1,1):b(s*(w/2-.135),0,0,.233,d,q.h,c)
    q.rack(-1.22,d/2-.59,2.143,kind!='电器')
    b(-.81,d/2-2.39,0,w*.542,.742,.953,teal if kind=='图书' else wood)
    b(-.81,d/2-2.39,.95,w*.566,.84,.094,ivory)
    for j in range(3):
        b(-1.72+.68*j,d/2-2.39,1.05,.438,.341,.104+j*.091,[red,blue,jade][j])
    if kind=='照相':
        b(1.28,d/2-.448,.115,2.3,.18,2.76,blue)
        for k in range(3):
            a=tau*k/3
            g.beam(q.p(1.47+.57*cos(a),-.73+.57*sin(a),0),q.p(1.47,-.73,1.17),.035,iron,6)
        b(1.47,-.73,1.158,.572,.427,.431,iron)
        g.beam(q.p(1.47,-.61,1.36),q.p(1.47,-.32,1.36),.172,oak,10)
        b(1.47,-.73,1.591,.32,.26,.189,cream)
    elif kind=='电器':
        q.rack(1.22,d/2-.59,2.145,False)
        q.bench(1.542,-.27,2,teal)
    else:
        q.rack(1.22,d/2-.59,2.145)
        q.bench(1.542,-.27,2,red)
    q.lamp(0,0,kind=='照相')
    q.finish()


def exhibits(g):
    q=Hall(g,'北岭展览馆 · 城市模型与展柜',-48,126,129.2,13.6)
    shell(g,rect(-48,126,89,37),129.2,13.6,ivory,1.16,1.86,3.56,skip=(0,))
    for i in range(-3,4):
        x=10.94*i
        for j in (-1,1):
            y=8.19*j
            q.b(x,y,0,6.15,4.08,.83,wood)
            q.b(x,y,.83,6.35,4.25,.18,ivory)
            for k in range(14):
                u=x+(k%7-3)*.8
                q.b(u,y+1.035*(k//7-.5),1.01,.632,.81,.421+.296*((k+i*j)%6),
                    [jade,blue,rust,amber][(i+k)%4])
            q.bench(x,y-3.52,6,teal,-1)
            q.lamp(x,y)
        q.b(x,0,0,7.45,.39,3.82,jade)
        for n in (-1,0,1):
            q.b(x+2.28*n,0,.544,1.971,.511,2.856,ivory)
            q.b(x+2.28*n,0,1.132,1.623,.561,2.125,[red,blue,amber][n])
        q.lamp(x,-2.1,True)
        g.cyl(q.p(x+4.61,0,q.h/2),.563,q.h,ivory,10)
    q.finish()

# 只在能从街巷或上层步道看见的角部开房间。东山西侧留给泳校标牌，水务所低层让开南墙竖匾。
# (层序，从零计) → (东西角、南北角、占用横向开间数、用途)
_WINDOW_ROOMS = {
    '游泳学校':{1:(-1,1,2,'更衣与器材'),5:(-1,-1,3,'竞训计时')},
    '环翠邨水务所':{2:(1,-1,2,'水表登记'),7:(-1,1,2,'供水监控')},
    '轮机学校':{1:(-1,-1,3,'驾驶实习'),4:(1,1,2,'柴油机教具')},
    '印刷厂':{0:(1,-1,3,'滚筒印刷'),2:(1,1,3,'校色拼版')},
}


def workshop(g,title,x,y,z,w,d,h,c,kind,k):
    """沿厂校外墙划开间。只有选中的转角留两面透光玻璃，余下体量在窗框后退进。"""
    active=_WINDOW_ROOMS[title].get(k)
    name=title+' · %02d层'%(k+1)
    shell_part=Hall(g,name,x,y,z,h)
    count_x,count_y=round(w/3.24),round(d/3.24)
    px,py=(w-.72)/count_x,(d-.72)/count_y
    g.box((x,y,z+.06),(w,d,.12),floor)
    g.box((x,y,z+h-.075),(w,d,.15),ivory)
    # 砌实进深，给外窗和抹灰内墙各让出厚度。屋内的横、纵墙分别封住另外两面。
    if active:
        sx,sy,bays,program=active
        width,depth=px*bays+.36,py*2+.36
        cx,cy=x+sx*(w-width)/2,y+sy*(d-depth)/2
        shell_part.b(-sx*(width-.27)/2,0,0,w-width-.27,d-.54,shell_part.h,c)
        shell_part.b(cx-x-sx*.135,-sy*(depth-.27)/2,0,width-.27,d-depth-.27,shell_part.h,c)
    else:
        shell_part.b(0,0,0,w-.54,d-.54,shell_part.h,c)
    for lateral in (False,True):
        n,pitch,L,D=(count_y,py,d,w) if lateral else (count_x,px,w,d)
        for sign in (-1,1):
            def at(u,v,t):
                face=sign*(D/2-v)
                return (x+face,y+u,z+t) if lateral else (x+u,y+face,z+t)
            def trim(u,v,t,a,b,r,col):
                g.box(at(u,v,t+r*.5),(b,a,r) if lateral else (a,b,r),col)
            if not lateral:
                for end in (-1,1):trim(end*(L/2-.18),.18,.12,.36,.36,h-.27,c)
            sill,head=.76,h-.51
            # 窗下墙和过梁在同一轴线上。首层入口与其余窗户共用开间模数。
            for i in range(n):
                u=(i-(n-1)/2)*pitch
                visible=False
                if active:
                    s,corner,num=(sx,sy,2) if lateral else (sy,sx,bays)
                    visible=sign==s and (i if corner<0 else n-1-i)<num
                entrance=not k and not lateral and sign<0 and i==(n-1)//2 and not visible
                # 标牌后是封闭的楼梯间，保留可供固定支架的墙面。
                blind=(title=='环翠邨水务所' and not lateral and sign<0 and abs(u)<4 and 3<=k<=8
                       or title=='游泳学校' and lateral and sign<0 and abs(u)<4 and k in (3,4))
                if blind:
                    trim(u,.15,.12,pitch,.30,h-.27,c)
                    continue
                span=pitch*(.74 if title in ('印刷厂','游泳学校') else .69)
                if entrance:span=1.91
                for s in (-1,1):
                    trim(u+s*(pitch+span)*.25,.15,.12,(pitch-span)*.5,.30,h-.27,c)
                trim(u,.15,head,span,.30,h-.15-head,c)
                if entrance:
                    for s in (-1,1):
                        trim(u+s*.479,.125,.12,.946,.123,head-.12,teal)
                        trim(u+s*.479,.052,.95,.771,.048,head-1.11,iron)
                        trim(u+s*.112,.01,.73,.056,.082,.43,amber)
                    continue
                trim(u,.15,.12,span,.30,sill-.12,c)
                trim(u,.08,sill-.07,span+.19,.38,.085,ivory)
                frame=wood if title=='印刷厂' else iron
                for s in (-1,1):trim(u+s*(span-.06)/2,.143,sill,.063,.13,head-sill,frame)
                trim(u,.141,head-.42,span,.122,.068,frame)
                trim(u+.124*span,.141,sill,.069,.122,head-sill,frame)
                if visible:
                    pts=[at(u+j*span,.161,t) for j,t in ((-.5,sill),(.5,sill),(.5,head),(-.5,head))]
                    g.glaze(pts if (sign>0)==lateral else pts[::-1])
                    # 两边各留一截收起的褶帘，中央仍能看见同一间屋子的纵深。
                    if title!='印刷厂':
                        for j in range(3):
                            trim(u-span*.5+.079+j*.109,.318+.071*(j%2),sill+.02,
                                 .123,.091,head-sill-.016,('#AD9473','#CAAE8B')[j%2])
                else:
                    state=(i*13+k*37+int(lateral)*19+sign*7+int(w))%23
                    tint=('#384A4A','#556768','#434D4E','#4E5753','#46595F','#514E47')[state%6]
                    trim(u,.235,sill,span,.08,head-sill,tint)
                    if state in (0,4,9,10,17,20):
                        length=span*(.46 if state in (0,4) else .89)
                        trim(u-(span-length)/2,.185,head-.51*(head-sill),length,.028,
                             .51*(head-sill),'#8E927F' if state%2 else '#998E78')
                    elif state==3:
                        trim(u+.318*span,.185,sill+.03,.322*span,.023,head-sill-.53,'#CE9E63*0.54')
    shell_part.finish()
    if active:
        room=_Corner(g,name+' · '+program,cx,cy,z,h,sx,sy)
        room.finish_room(width,depth,program)
        room.finish()


class _Corner(Hall):
    """室内以相邻两面窗为前、左，按转角镜像。家具和灯光始终落在窗后的房间内。"""
    def __init__(self,g,title,x,y,z,h,sx,sy):
        super().__init__(g,title,x,y,z,h)
        self.sx,self.sy=sx,sy

    def p(self,u,v,t):
        return self.x-self.sx*u,self.y-self.sy*v,self.z+t

    def finish_room(self,width,depth,program):
        b=self.b
        x,y=width/2,depth/2
        # 油漆半墙、踢脚、木门。背墙有留白，避免每层横贯一排柜子。
        paint={'竞训计时':jade,'驾驶实习':blue,'校色拼版':wood,'柴油机教具':iron}.get(program,teal)
        for z,h,c in ((0,.13,iron),(.13,1.05,paint),(1.18,.05,oak),(1.23,self.h-1.23,ivory)):
            b(0,y-.055,z,width-.07,.11,h,c)
            b(x-.055,-.04,z,.11,depth-.15,h,c)
        b(x-.99,y-.16,0,1.25,.09,2.36,wood)
        b(x-.99,y-.23,0,1.09,.061,2.26,oak)
        b(x-.99,y-.28,1.33,.72,.05,.68,iron)
        b(x-.99,y-.31,1.38,.63,.027,.58,'#768E85')
        b(x-1.39,y-.317,.95,.094,.105,.128,amber)
        self.lamp(-x*.43,-.49,False,2.66)
        self.lamp(x*.39,.65,program in ('校色拼版','驾驶实习','水表登记'),2.71)
        if program=='竞训计时':
            self.training(x,y)
        elif program=='更衣与器材':
            for i in range(5):
                a=-x+1.05+i*.81
                b(a,y-.53,0,.8,.75,2.32,iron)
                b(a,y-.92,.11,.737,.067,2.08,teal if i in (1,4) else jade)
                b(a,y-.961,1.61,.185,.023,.147,ivory)
                for j in range(3):b(a,y-.961,1.87+j*.076,.364,.026,.021,iron)
            self.bench(-.45,y-2.31,5,oak,-1)
            for j in range(5):b(-1.56,y-2.31,.496+.078*j,.75,.486,.078,(ivory,blue)[j%2])
            b(x-.63,-1,0,.89,1.77,.62,amber)
            for i in range(3):self.g.sphere(self.p(x-.62,-1.54+i*.527,.86),.26,(rust,blue,ivory)[i],12,8)
        elif program=='供水监控':
            self.water(x,y)
        elif program=='水表登记':
            self.rack(-x+1.84,y-.5,2.84)
            self.desk(-.51,.22,4.32,.96,jade)
            b(-.51,.22,0,4.07,.81,.74,teal)
            for i in range(3):
                b(-1.86+i*1.48,.21,.813,.59,.48,.17-i*.054,ivory)
                b(-1.86+i*1.48,.21,.983-i*.054,.6,.488,.035,(blue,rust,wood)[i])
            for i in range(2):
                b(-.88+i*1.44,-.25,.82,.055,.05,1.13,iron)
                b(-1.58+i*1.44,-.25,1.76,1.39,.14,.42,red if i else blue)
            self.bench(-.41,-1.75,3,teal)
        elif program=='滚筒印刷':
            self.press(x,y)
        elif program=='校色拼版':
            self.rack(-x+1.98,y-.51,2.97)
            self.desk(.62,-.27,4.11,1.78,iron)
            b(.63,-.27,.818,3.87,1.56,.04,'#F8E8CD*0.92')
            for i,col in enumerate((teal,rust,amber,iron)):
                b(-.76+.91*i,-.56,.869,.736,.56,.018,col)
                b(-.76+.91*i,-.11,.87,.74,.192,.023,wood)
            b(.56,y-.22,1.23,3.11,.09,1.16,oak)
            for i,col in enumerate((red,blue,teal)):
                b(-.44+i,y-.29,1.29,.78,.05,1.04,ivory)
                b(-.44+i,y-.33,1.69,.65,.03,.49,col)
                b(-.44+i,y-.33,1.5,.49,.03,.076,iron)
            self.bench(.39,-1.76,2,wood)
        elif program=='驾驶实习':
            self.navigation(x,y)
        elif program=='柴油机教具':
            b(-.12,y-.18,.91,4.2,.111,1.48,teal)
            b(-.38,.11,0,3.66,1.37,.72,iron)
            b(-.44,.11,.72,3.42,1.21,.42,jade)
            for i in range(4):
                u=-1.62+i*.793
                self.g.cyl(self.p(u,.11,1.41),.318,.53,teal,12)
                self.g.cyl(self.p(u,.11,1.728),.342,.102,ivory,12)
                self.g.cyl(self.p(u,.11,1.9),.083,.25,red,8)
                self.line((u,-.463,1.38),(u,-.524,.75),.063,amber)
            self.line((-1.633,.11,2.02),(1.57,.11,2.02),.083,iron)
            self.line((1.57,.11,2.02),(1.57,.11,.76),.083,iron)
            self.bench(-.33,-1.94,4,oak)

    def line(self,a,b,r,c,n=8):
        self.g.beam(self.p(*a),self.p(*b),r,c,n)

    def dial(self,x,y,z,r,angle):
        self.line((x,y,z),(x,y-.12,z),r,iron,20)
        self.line((x,y-.12,z),(x,y-.15,z),r*.87,ivory,20)
        for i in range(12):
            a=i*tau/12
            self.line((x+.687*r*cos(a),y-.162,z+.687*r*sin(a)),
                      (x+.798*r*cos(a),y-.162,z+.798*r*sin(a)),.011,iron,5)
        self.line((x,y-.16,z),(x+.68*r*cos(angle),y-.16,z+.68*r*sin(angle)),.023,red,5)
        self.line((x,y-.168,z),(x,y-.189,z),.044,iron)

    def circle(self,x,y,z,r,thick,palette):
        for i in range(24):
            def point(j):
                a=j*tau/24
                return x+r*cos(a),y,z+r*sin(a)
            self.line(point(i),point(i+1),thick,palette[(i//3)%len(palette)])

    def training(self,x,y):
        # 六道计时板、秒表、救生圈。池畔发令台与计时员工作席错开。
        b=self.b
        b(-.56,y-.21,.92,4.27,.15,1.53,wood)
        b(-.56,y-.31,.986,4.1,.07,1.4,teal)
        for j in range(6):
            height=1.066+j*.213
            b(-2.26,y-.357,height,.302,.023,.133,amber if j==3 else ivory)
            b(-.85,y-.357,height,1.9-.123*(j%4),.025,.071,ivory)
            for i in range(4):b(.48+i*.213,y-.357,height,.121,.038,.121,cream if i!=1 else amber)
        self.dial(2.31,y-.13,1.96,.534,1.02)
        self.circle(-3.62,y-.38,1.69,.632,.14,[red,ivory])
        self.desk(-1.43,.43,3.32,.91,oak)
        self.bench(-1.51,1.31,2,jade,-1)
        b(-1.92,.42,.813,.81,.52,.39,teal)
        b(-1.92,.143,.95,.605,.042,.174,iron)
        # 四位数码管和独立分秒点，面板的字形由七段灯条组成。
        for i,bits in enumerate(('0110000','1011011','1111001','0110011')):
            u=-2.132+.13*i+(.033 if i>=2 else 0)
            for flag,(du,dz,vertical) in zip(bits,((0,.06,0),(.035,.03,1),(.035,-.03,1),
                         (0,-.06,0),(-.035,-.03,1),(-.035,.03,1),(0,0,0))):
                if flag=='1':b(u+du,.106,1.033+dz,.015 if vertical else .064,.043,.05 if vertical else .014,cream)
        for z in (1.015,1.067):b(-1.919,.106,z,.022,.043,.021,cream)
        for i in range(3):b(-2.18+i*.242,.28,1.203,.126,.118,.038,(red,ivory,amber)[i])
        # 靠山墙挂发令旗，器材架下层放两叠训练浮板。
        b(x-.26,.21,2.13,.155,3.78,.161,wood)
        for k,v in enumerate((-1.34,-.96,-.58,.41,.79,1.17,1.55)):
            self.line((x-.31,v,2.15),(x-.5,v,2.04),.032,iron)
            b(x-.47,v,1.313+.05*(k%3),.09,.261,.733-.05*(k%3),(ivory,jade,red,oak,ivory,blue,red)[k])
        b(x-.66,.52,0,.79,2.97,.123,wood)
        b(x-.66,.52,.811,.79,2.97,.124,oak)
        for v in (-.89,.51,1.94):b(x-.66,v,.123,.76,.123,.688,wood)
        for k in range(4):
            for v in (-.224,1.26):b(x-.68,v,.125+.139*k,.59,1.02,.132,(ivory,jade,blue,ivory)[k])
        b(-.849,.324,.819,.56,.392,.069,ivory)
        self.bench(-1.74,-1.64,5,wood)
        for i in range(3):
            b(1.77+i*.59,-1.02,.894,.54,.46,.084,(red,blue,ivory)[i])
        b(2.36,-1.02,0,1.98,.81,.894,blue)
        for i in range(5):self.g.sphere(self.p(2.36,-.94+i*.36,1.69),.162,(rust,ivory)[i%2],10,6)
        self.line((2.36,-1.02,.97),(2.36,-1.02,1.69),.043,iron)
        self.line((2.36,-1.02,1.69),(2.36,.62,1.69),.041,iron)
        self.line((2.36,.62,1.69),(2.36,.62,0),.043,iron)

    def water(self,x,y):
        # 立式水压表和油漆管线图，墙边设备柜、手轮和掀盖式记录台分开。
        b=self.b
        b(-.63,y-.21,.72,4.51,.141,1.89,iron)
        b(-.63,y-.295,.81,4.33,.054,1.714,'#537C73')
        for i in range(3):
            u=-2.01+1.301*i
            self.dial(u,y-.331,1.955,.353,(1.74,.46,2.61)[i])
            self.line((u,y-.36,1.56),(u,y-.36,1.12),.052,amber)
        self.line((-2.43,y-.36,1.12),(1.1,y-.36,1.12),.05,amber)
        # 单台压力记录仪旁保留走纸台与红蓝双笔曲线。
        self.console(-1.51,.41,1)
        b(-.14,.41,0,1.335,1.04,.81,teal)
        b(-.14,.41,.81,1.367,1.22,.104,iron)
        b(-.121,.63,.914,1.21,.61,.76,oak)
        b(-.121,.312,1.019,1.051,.041,.567,ivory)
        for i in range(10):
            u=-.608+i*.097
            b(u,.281,1.036,.008,.021,.527,jade)
            for j in range(2):
                def sample(k):return 1.206+j*.202+.054*sin(k*1.35+j)+(.048 if k==5 else 0)
                self.line((u,.258,sample(i)),(u+.097,.258,sample(i+1)),.014,(red,blue)[j],5)
        for j in range(5):b(-.509+j*.196,.044,.914,.122,.123,.051,(red,ivory,amber,jade,red)[j])
        for i,col in enumerate((red,blue)):
            u=1.41+i*.82
            self.line((u,-1.22,0),(u,-1.22,1.73),.171,teal)
            self.line((u,-1.22,1.73),(u,.85,1.73),.163,teal)
            self.line((u,.85,1.73),(u,.85,0),.158,teal)
            self.line((u,-1.22,1.23),(u,-1.65,1.23),.119,iron)
            for v in (-1.22,.85):
                for z,rad,c in ((.12,.276,iron),(.27,.203,col),(1.53,.216,iron)):
                    self.g.cyl(self.p(u,v,z),rad,.106,c,12)
            self.line((u,-.71,1.73),(u,-.71,2.132),.049,iron)
            self.dial(u,-.65,2.19,.187,1.45+i)
            self.circle(u,-1.66,1.23,.337,.053,[col])
            for j in range(3):
                a=j*tau/3
                self.line((u,-1.66,1.23),(u+.316*cos(a),-1.66,1.23+.316*sin(a)),.033,col)

    def press(self,x,y):
        b=self.b
        b(-.69,.18,0,4.37,2.06,.68,iron)
        for side in (-1,1):b(-.69+1.91*side,.18,.68,.39,2.08,1.23,jade)
        for s in (-1,1):
            self.line((-2.49,.18+s*.447,1.21),(1.14,.18+s*.447,1.21),.423,ivory if s<0 else red,14)
        b(-.67,-1.11,.72,2.84,.79,.14,ivory)
        b(-.67,-1.67,0,2.85,.49,.741,wood)
        for j in range(4):b(-.67,-1.67,.75+j*.073,2.7,.411,.061,ivory)
        for u,v in ((-3.84,1.13),(-3.9,-.05),(-3.81,-1.33)):
            self.g.cyl(self.p(u,v,.71),.545,1.42,ivory,18)
            self.g.cyl(self.p(u,v,1.428),.152,.019,wood,12)
        self.rack(1.86,y-.53,2.49,False)
        b(2.48,-.86,0,.8,.76,1.41,teal)
        for j in range(3):b(2.23+j*.231,-.86,1.413,.126,.126,.098,(red,amber,jade)[j])

    def navigation(self,x,y):
        b=self.b
        b(-.45,y-.22,.82,4.9,.18,1.71,wood)
        b(-.45,y-.343,.9,4.74,.081,1.553,'#95C6BD')
        for j in range(8):
            self.line((-2.43+.52*j,y-.41,1.6+.42*sin(j)),
                      (-2.43+.52*(j+1),y-.41,1.6+.42*sin(j+1)),.041,red)
        self.circle(-3.81,y-.36,1.59,.556,.111,[ivory,rust])
        self.console(1.51,.55,2)
        b(-1.35,-.61,0,.87,.76,1.27,teal)
        self.line((-1.35,-.61,1.25),(-1.35,-1.27,1.25),.138,amber)
        self.circle(-1.35,-1.28,1.25,.766,.078,[wood])
        for i in range(8):
            a=tau*i/8
            self.line((-1.35,-1.28,1.25),(-1.35+.95*cos(a),-1.28,1.25+.95*sin(a)),.052,oak)
        self.dial(-1.35,-.65,1.66,.291,2.25)
