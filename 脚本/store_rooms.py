"""沿街和天台的旧式营业厅。以橱窗正中为原点，横向向右、进深向里、竖向从地面起算。"""
from math import cos, sin, pi, tau
from random import Random

# 室内材料带少量漫反射补色，只有灯管、灯泡和显像管明显发光。
ivory='#DFD5BD*0.22'; milk='#F4E4C5*0.27'; paper='#E6CF9E*0.25'
jade='#82AFA1*0.23'; pine='#386A61*0.16'; ink='#28373B*0.12'
timber='#7C4F37*0.19'; honey='#BD8250*0.27'; cork='#BCA187*0.16'
iron='#49524F*0.16'; steel='#B7BCB1*0.19'; rose='#B96859*0.28'
red='#963D32*0.27'; blue='#385478*0.22'; yellow='#D9A240*0.31'
glass='#84B2B4*0.40'; bulb='#FFD395*1.35'; neon='#E1EEED*0.8'
goods=(rose,red,blue,jade,milk,ivory,pine,yellow,honey,cork)


# 外墙、内衬和嵌框共享净开口。依次为世界朝向（西、东）、距门面的两边、室内窗台和窗顶。
SHOP_FLOOR=.092
CORNER_WINDOWS={
    '新华书店':(-1,.46,2.70,.88,2.31),
    '南華戲院':(-1,.38,2.79,.69,2.33),
    '丹凤小食':(1,.42,2.83,.66,2.27),
    '配镜':(-1,.49,2.86,.91,2.29),
    '公园书店':(1,.39,2.75,.85,2.31),
}


def wall_strips(window,depth,base,top):
    """按店内相对高度切出两侧墙垛、窗下墙和过梁，墙裙与压条沿用同一算法。"""
    if window is None:
        yield 0,depth,base,top
        return
    _,a,b,sill,head=window
    yield 0,a,base,top
    yield b,depth,base,top
    if base<sill:yield a,b,base,min(top,sill)
    if top>head:yield a,b,max(base,head),top


class Room:
    def __init__(self,g,key,info,index,roof=False):
        name,x,y,z,w,d,h,c,side=info
        self.g=g
        self.name=name
        self.rng=Random(504+index)
        self.x,self.y,self.z=x,y+d*side/2,z+(.01 if roof else SHOP_FLOOR)
        self.s=-side
        self.window=None if roof else CORNER_WINDOWS.get(name)
        self.r=w*.5-(.29 if roof else .2)
        self.d=d-(.2 if roof else .21)
        if name=='南華戲院':self.d-=.47
        self.h=2.59 if roof else min(h-.22,2.78)-SHOP_FLOOR
        self.tone=[jade,pine,rose,blue,honey][index%5]
        self.label=f'{index:02} · {name}'
        # 清空成品橱窗中的不透明占位块，保留原有可拆组和店铺尺寸。
        g.group(*key)
        for array in g.parts[key]:
            array.clear()
        self.frame()
        g.group('38 铺面内装',self.label)
        self.lining(roof)

    def p(self,u,v,z):
        return self.x+self.s*u,self.y+self.s*v,self.z+z

    def b(self,u,v,z,w,d,h,c):
        self.g.box(self.p(u,v,z+h*.5),(w,d,h),c)

    def cyl(self,u,v,z,r,h,c,n=8):
        self.g.cyl(self.p(u,v,z+h*.5),r,h,c,n)

    def arm(self,a,b,r,c,n=5):
        self.g.beam(self.p(*a),self.p(*b),r,c,n)

    def label_at(self,txt,x,y,z,h,col=red,vertical=False):
        self.g.text(txt,self.p(x,y,z),h,col,vertical,0 if self.s==1 else pi)

    def face(self,x,y,z,w,h,c):
        self.g.poly([self.p(x+w*a,y,z+h*b) for a,b in [(-.5,0),(.5,0),(.5,1),(-.5,1)]],c)

    def frame(self):
        r,h,b=self.r,self.h,self.b
        trim=timber if self.name in ('美都冰室','茶室','照相馆','大富貴') else iron
        # 吊轨上亮、两旁低窗台和半开的推拉门，保留从街面看进去的视线。
        door=min(r*.41,.82 if r<5 else 1.04)
        for s in (-1,1):
            n=max(1,round((r-door)/1.94))
            for k in range(n+1):
                u=s*(door+(r-door-.038)*k/n)
                b(u,.107,.02,.072,.125,h-.02,trim)
            b(s*(door+r)*.5,.108,.02,r-door,.18,.26,self.tone)
            b(s*(door+r)*.5,.105,.28,r-door,.217,.06,steel)
            b(s*(door+r)*.5,.064,2.09,r-door,.07,.04,steel)
            b(s*door,.017,.94,.034,.055,.32,milk)
            self.g.glaze([self.p(s*u,.097,z) for u,z in
                          [(door,.31),(r-.055,.31),(r-.055,h-.05),(door,h-.05)]])
        self.g.glaze([self.p(u,.097,z) for u,z in
                      [(-door,2.22),(door,2.22),(door,h-.05),(-door,h-.05)]])
        b(0,.098,2.15,2*r,.12,.077,trim)
        b(0,.09,h-.10,2*r,.12,.10,trim)
        b(0,.079,.02,2*door,.148,.028,steel)

        if self.window:
            self.side_frame(trim)

    def side_frame(self,trim):
        orient,a,b,sill,head=self.window
        s=orient*self.s
        center=(a+b)/2
        span=b-a
        # 压边贯穿内外墙厚，窗台挑出外墙。中部留足够视线看进柜台和卡座。
        x=s*(self.r+.083)
        self.b(x,center,sill, .35,span+.12,.072,ivory)
        self.b(x,center,head-.068,.27,span,.068,trim)
        for side in (-1,1):
            self.b(x,center+side*(span/2-.036),sill+.072,.27,.072,head-sill-.14,trim)
        panel=s*(self.r+.098)
        self.b(panel,center,head-.38,.088,span-.144,.047,trim)
        for sign in (-1,1):
            self.b(panel,center+sign*span*.207,sill+.072,.086,.046,head-sill-.14,trim)
        self.g.glaze([self.p(panel,v,z) for v,z in
                      [(a+.067,sill+.067),(b-.067,sill+.067),(b-.067,head-.06),(a+.067,head-.06)]])

    def lining(self,roof):
        r,d,h,b=self.r,self.d,self.h,self.b
        # 薄壳店面的夹层收口，门外可清楚看到顶棚和各个转角。
        if roof:
            b(0,.04,h,2*r,.17,1.51,ivory)
        b(0,d/2,h-.073,2*r,d,.072,ivory)
        b(0,d/2,0,2*r,d,.021,cork)
        for s in (-1,1):
            window=self.window if self.window and s*self.s==self.window[0] else None
            for shift,width,base,top,col in ((.022,.044,.02,h-.10,ivory),
                                           (.057,.03,.021,1.066,self.tone),
                                           (.069,.054,1.067,1.118,iron)):
                for a,end,low,high in wall_strips(window,d,base,top):
                    b(s*(r-shift),(a+end)/2,low,width,end-a,high-low,col)
        b(0,d-.031,.025,2*r,.06,h-.10,ivory)
        if self.name=='人民理发店':b(-r+.122,2.371,.021,.178,1.23,h-.11,jade)
        b(0,d-.073,.02,2*r,.028,1.12,self.tone)
        b(0,d-.085,1.14,2*r,.04,.055,iron)
        # 每块交错的旧水磨石只需要一个面。
        nx,ny=max(3,round(r*3.6)),max(3,round(d*1.8))
        for i in range(nx):
            for j in range(i%2,ny,2):
                self.g.poly([self.p(r*(2*(i+a)/nx-1),d*(j+b_)/ny,.024)
                             for a,b_ in [(0,0),(1,0),(1,1),(0,1)]],ivory)
        nx,ny=max(1,round(2*r/3.6)),max(1,round(d/3.65))
        for i in range(nx):
            for j in range(ny):
                x,y=r*(2*(i+.5)/nx-1),d*(j+.45)/ny
                b(x,y,h-.135,1.33,.23,.063,steel)
                b(x,y,h-.16,1.24,.115,.028,neon if (i+j)%4 else bulb)

                self.g.lamp(self.p(x,y,h-.188),self.p(-r,0,0),self.p(r,d,h),
                            39,(i+j)%4==0,.47)

    def fan(self,x,y):
        # 吊扇的三个扇叶带单独的轮毂和吊杆。
        z=self.h-.41
        self.cyl(x,y,z,.023,.34,iron)
        self.cyl(x,y,z-.063,.12,.125,timber)
        for i in range(3):
            a=i*tau/3+.28
            self.g.extrude([self.p(x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z)
                            for u,v in [(.08,-.046),(.70,-.075),(.68,.075),(.08,.05)]],(0,0,.022),iron)

    def lamp(self,x,y):
        self.cyl(x,y,2.08,.014,self.h-2.147,iron,5)
        self.cyl(x,y,2.03,.11,.08,timber)
        self.cyl(x,y,1.985,.21,.061,red)
        self.cyl(x,y,1.927,.152,.056,bulb)
        self.g.lamp(self.p(x,y,1.904),self.p(-self.r,0,0),self.p(self.r,self.d,self.h),28,True,.14)

    def poster(self,x,y,z,w=.65,h=.85,style=0):
        # 老海报的色块用薄面画在框板上，配色随场所变化。
        self.b(x,y,z,w,.05,h,timber)
        a=[blue,red,pine,rose][style%4]
        self.face(x,y-.028,z+.025,w-.06,h-.05,paper)
        self.face(x,y-.033,z+h*.27,w*.8,h*.645,a)
        self.face(x,y-.036,z+h*.271,w*.8,h*.18,timber)
        for j in range(2):
            self.face(x,y-.038,z+h*(.101+j*.071),w*(.47+.2*j),h*.034,red if j else iron)
        self.arm((x+.12*w,y-.041,z+.66*h),(x+.12*w,y-.048,z+.66*h),w*.171,yellow,12)
        self.g.poly([self.p(x+dx*w,y-.051,z+h*dz) for dx,dz in
                    [(-.4,.29),(-.156,.66),(.09,.49),(.4,.61),(.4,.29)]],ivory)

    def clock(self,x,y,z):
        self.arm((x,y,z),(x,y-.055,z),.268,timber,16)
        self.arm((x,y-.058,z),(x,y-.074,z),.222,milk,16)
        self.arm((x,y-.079,z),(x,y-.079,z+.19),.013,ink)
        self.arm((x,y-.079,z),(x+.078,y-.079,z-.117),.019,ink)

    def counter(self,x,y,w,c=pine):
        b=self.b
        b(x,y,.025,w-.14,.6,.87,c)
        b(x,y,.89,w,.72,.073,ivory)
        b(x,y-.312,.073,w-.11,.041,.105,timber)
        for k in range(1,int(w)):
            b(x+(k/int(w)-.5)*(w-.19),y-.308,.17,.025,.025,.69,honey)
        u=x+w*.34
        b(u,y,.964,.39,.344,.114,steel)
        b(u,y+.075,1.079,.34,.144,.138,ivory)
        b(u,y-.003,1.114,.23,.015,.069,ink)

    def rack(self,x,y,w,n=4,covers=False):
        # 单排木货架。书脊、罐头和纸盒按用途分批陈列。
        b,rng=self.b,self.rng
        b(x,y+.147,.04,w,.046,.48*n,timber)
        for s in (-1,1):b(x+s*(w/2-.03),y,.021,.06,.37,.48*n,honey)
        for j in range(n+1):
            z=.055+.48*j
            b(x,y,z,w,.37,.06,honey)
            if j==n:continue
            count=max(2,int((w-.14)/(.153 if covers else .27)))
            m=(w-.14)/count
            for k in range(count):
                u=x+(k+.5-count*.5)*m
                if rng.random()<.065:continue
                h=rng.uniform(.22,.386)
                b(u,y-.018,z+.06,m*.94,.244,h,rng.choice(goods))
                self.face(u,y-.144,z+.08+h*.48,m*.76,h*.175,milk if j%2 else paper)

    def stool(self,x,y,c=red):
        self.cyl(x,y,.024,.171,.039,iron)
        self.cyl(x,y,.06,.042,.343,steel,6)
        self.cyl(x,y,.40,.201,.085,c)

    def tray(self,x,y,z):
        self.cyl(x,y,z,.128,.027,milk)
        self.cyl(x,y,z+.027,.082,.068,ivory)
        self.cyl(x+.17,y+.132,z,.046,.116,paper)

    def menu(self,x,y,z,width):
        n=5
        for i in range(n):
            u=x+(i-2)*width/n
            self.b(u,y,z,width/n*.79,.045,.66,[paper,rose,ivory][i%3])
            if self.name in ('美都冰室','海燕冰室'):
                self.label_at(('奶茶','咖啡','蛋挞','多士','柠茶')[i],u,y-.043,z+.407,.173,ink,True)
            else:
                for j in range(3):
                    self.face(u,y-.027,z+.177+.142*j,.095,.081,ink)
            self.face(u,y-.028,z+.061,width/n*.45,.042,red)

    def diner(self):
        b,r,d=self.b,self.r,self.d
        tea=self.name=='茶室'
        banquet=self.name in ('山城火锅','华兴饭店','东山饭店','大富貴')
        cafe=self.name in ('美都冰室','海燕冰室','大众冰室','祥记茶餐厅','冷饮','甜品')
        if tea:
            self.lamp(0,1.73)
            b(0,2.02,.025,1.14,.71,.71,timber)
            b(0,2.02,.73,1.24,.8,.06,honey)
            self.tray(0,2.02,.79)
            for s in (-1,1):self.stool(s*.89,2.02,pine)
            self.poster(.2,d-.11,1.23,.85,1,1)
            return
        # 左侧卡座，右侧供餐台，中间保留从街口到柜台的连续通路。
        self.fan(-.12,1.97)
        bar_w=min(r*1.05,3.56)
        bar_x=r-bar_w*.5-.23
        self.counter(bar_x,d-1.64,bar_w,pine if cafe else red)
        self.menu(bar_x,d-.104,1.48,min(2.06,bar_w-.14))
        self.clock(-r+.65,d-.103,1.95)
        b(bar_x,d-.39,.024,bar_w-.09,.5,.91,steel)
        for k in (-1,0,1):
            u=bar_x+k*bar_w*.31
            if cafe:
                self.cyl(u,d-.4,.935,.16,.451,steel)
                self.cyl(u,d-.4,1.38,.17,.042,red)
                b(u,d-.585,1.024,.041,.096,.036,ink)
            else:
                self.cyl(u,d-.4,.935,.217,.257,steel)
                self.cyl(u,d-.4,1.192,.226,.03,ivory)
                self.cyl(u,d-.4,1.222,.054,.04,iron)
        if not cafe:
            b(bar_x,d-.57,2.24,bar_w,.882,.201,steel)
            b(bar_x,d-.973,2.195,bar_w*.66,.067,.045,bulb)
        for k in (-.35,-.11,.13):
            ux=bar_x+k*bar_w
            b(ux,d-1.64,.965,bar_w*.204,.415,.073,steel)
            b(ux,d-1.64,1.039,bar_w*.178,.366,.028,goods[int(8+k*9)])
        x0=-r+1.18
        rows=max(1,int((d-.58)/2.22))
        for j in range(rows):
            y=1.59+j*2.22
            if banquet:
                self.cyl(x0,y,.025,.21,.67,timber)
                self.cyl(x0,y,.69,.72,.08,red,12)
                self.cyl(x0,y,.767,.405,.042,ivory,12)
                if self.name=='山城火锅':
                    self.cyl(x0,y,.81,.246,.165,honey)
                    self.cyl(x0,y,.967,.09,.24,cork)
                    self.cyl(x0,y,1.208,.068,.015,ink)
                for k in range(4):
                    a=k*pi/2
                    self.stool(x0+.91*cos(a),y+.91*sin(a),honey)
                    self.cyl(x0+.552*cos(a),y+.552*sin(a),.776,.105,.056,ivory)
            else:
                for s in (-1,1):
                    b(x0,y+s*.698,.022,1.65,.52,.357,timber)
                    b(x0,y+s*.698,.379,1.72,.54,.094,red if cafe else pine)
                    b(x0,y+s*.914,.472,1.72,.12,.586,red if cafe else pine)
                    b(x0,y+s*.914,1.052,1.73,.14,.067,honey)
                b(x0,y,.023,.145,.31,.697,iron)
                b(x0,y,.714,1.47,.715,.07,ivory)
                self.tray(x0+.12,y,.784)
                b(x0-.52,y,.784,.204,.144,.195,honey)
                b(x0-.52,y,.974,.161,.035,.071,milk)
            self.lamp(x0,y)
        # 临窗另排散座，避免小门面和后厨互相冲突。
        if r>=3:
            for j in range(max(1,int((d-2.35)/1.9))):
                x,y=r-1.02,1.39+j*1.92
                b(x,y,.023,.185,.185,.684,steel)
                b(x,y,.704,1.205,.668,.076,ivory)
                for s in (-1,1):self.stool(x,y+s*.628,self.tone)
                self.tray(x,y,.781)
        if self.name in ('美都冰室','金城快餐','祥记茶餐厅'):
            self.label_at('茶  餐' if cafe else '小  炒',-.30,d-.131,1.81,.23)
            self.poster(-r+1.66,d-.12,1.31,.55,.872,2)
        if self.name in ('美都冰室','海燕冰室'):
            # 靠墙供餐台前留一张拼桌，桌上的餐牌和保温瓶交代使用尺度。
            x,y=-1.06,3.21
            b(x,y,.024,.302,.234,.702,steel)
            b(x,y,.725,1.56,.721,.069,pine)
            b(x,y,.794,1.55,.713,.031,milk)
            for s in (-1,1):
                for k in (-1,1):self.stool(x+s*.43,y+k*.644,red)
            self.tray(x+.37,y-.065,.825)
            self.tray(x-.42,y-.024,.825)
            b(x+.047,y+.148,.825,.232,.115,.026,honey)
            b(x+.047,y+.148,.85,.216,.018,.257,red)
            for j in range(4):
                self.face(x+.043,y+.134,.894+j*.046,.119 if j%2 else .164,.011,paper)
            self.cyl(x-.65,y+.176,.825,.068,.233,jade)
            self.cyl(x-.65,y+.176,1.057,.069,.065,ivory)
            self.poster(-r+2.57,d-.121,1.26,.731,.998,0)
            if self.name=='海燕冰室':
                self.label_at('海 燕',-.15,d-.143,1.81,.276)

    def barber(self):
        b,d,r=self.b,self.d,self.r
        self.fan(.45,1.53)
        n=3 if r>4 else 2
        # 贴墙镜台、搪瓷洗头盆、液压转椅和候座。
        for i in range(n):
            x=(i-(n-1)/2)*1.915
            b(x,d-1.02,.024,1.46,.44,.834,self.tone)
            b(x,d-1.155,.87,1.55,.745,.069,milk)
            b(x,d-.854,.937,1.333,.089,1.326,timber)
            self.face(x,d-.904,1.017,1.201,1.145,glass)
            b(x,d-.967,2.13,1.16,.122,.075,neon)
            self.cyl(x,d-1.20,.94,.269,.089,milk)
            self.cyl(x,d-1.20,1.029,.216,.012,steel)
            for k in (-.395,.44,.581):
                self.cyl(x+k,d-1.1,.94,.048,.186,pine if k>0 else red)
                self.cyl(x+k,d-1.1,1.126,.032,.05,ivory)
            y=d-2.34
            self.cyl(x,y,.025,.311,.085,steel)
            self.cyl(x,y,.11,.121,.407,iron)
            b(x,y,.515,.622,.619,.111,red)
            b(x,y-.306,.59,.646,.145,.562,red)
            b(x,y-.306,1.144,.356,.106,.102,ivory)
            for s in (-1,1):
                b(x+s*.335,y,.541,.035,.233,.225,steel)
                b(x+s*.335,y,.767,.082,.451,.044,ink)
            # 扶手椅脚踏、搭巾、镜台抽屉和电吹风的下垂电线。
            b(x,y-.388,.82,.249,.025,.32,ivory)
            b(x,y-.318,1.121,.249,.157,.031,ivory)
            b(x,y+.39,.248,.07,.36,.063,steel)
            b(x,y+.551,.29,.387,.159,.042,ink)
            for s in (-1,1):
                b(x+s*.36,d-1.257,.534,.686,.045,.27,timber)
                b(x+s*.36,d-1.29,.677,.165,.036,.035,steel)
            u,v=x-.635,d-1.318
            self.arm((u-.099,v,1.104),(u+.083,v,1.104),.076,ink,8)
            self.arm((u+.083,v,1.104),(u+.158,v,1.104),.044,steel,8)
            self.arm((u,v,1.068),(u,v-.043,.95),.034,iron)
            wire=[(u,v-.043,.95),(u-.071,v-.233,.951),(u-.083,v-.246,.495),
                  (u-.17,v-.201,.389),(u-.074,v+.037,.583)]
            b(u-.067,v+.069,.544,.047,.062,.083,ivory)
            for a,c in zip(wire,wire[1:]):self.arm(a,c,.012,ink)
        # 四格发式样片，平头、波浪卷和齐耳短发剪影。
        a=-r+.069
        b(a,4.07,1.255,.052,2.038,.942,timber)
        for i in range(4):
            v=3.342+i*.485
            b(a+.033,v,1.31,.017,.451,.827,paper)
            b(a+.047,v,1.479,.013,.411,.607,(jade,rose,blue,honey)[i])
            b(a+.058,v,1.346,.014,.281,.049,red)
            b(a+.065,v,1.477,.017,.316,.119,milk)
            b(a+.08,v,1.596,.018,.087,.126,cork)
            for k,(z,rad,col) in enumerate([(1.88,.137+i*.012,ink),(1.782,.117,paper),(1.908,.104,ink)]):
                shift=.022*i if k==2 else 0
                self.arm((a+.079+.02*k,v+shift,z),(a+.098+.02*k,v+shift,z),rad,col,10)
        # 双层毛巾架、消毒柜、洗发水和热烫机。
        u,v=r-.303,d-1.491
        b(u,v,.026,.439,1.524,.843,steel)
        b(u-.232,v,.22,.028,1.347,.489,glass)
        b(u-.258,v,.56,.027,.421,.043,iron)
        for j in range(2):
            z=1.291+j*.447
            b(u,v,z,.522,1.572,.055,timber)
            for i in range(3):
                for k in range(3-i%2):
                    b(u,v+(i-1)*.463,z+.055+k*.088,.363,.404,.087,(milk,jade,paper)[(i+j+k)%3])
        for i in range(7):
            t=v+(i-3)*.181
            self.cyl(u,t,.87,.064,.23,(blue,ivory,jade,rose)[i%4])
            self.cyl(u,t,1.10,.039,.054,red)
        u,v=r-.543,1.932
        self.cyl(u,v,.025,.295,.067,iron)
        self.cyl(u,v,.092,.037,1.655,steel)
        self.arm((u,v,1.747),(u-.329,v,1.68),.039,steel)
        self.cyl(u-.341,v,1.55,.206,.165,rose,12)
        self.cyl(u-.341,v,1.293,.284,.258,ivory,12)
        self.cyl(u-.341,v,1.243,.299,.053,iron,12)
        b(-r+.49,1.564,.023,.486,1.84,.398,pine)
        b(-r+.285,1.564,.39,.122,1.84,.593,jade)
        self.clock(r-.637,d-.121,1.822)
        # 靠窗的老式理发灯柱，三色斜纹缠绕。
        u,v=r-.53,.475
        for j in range(2):self.cyl(u,v,.648+j*1.22,.17,.1,steel,12)
        for i in range(12):
            for j in range(7):
                verts=[]
                for du,dz in ((0,0),(1,0),(1,1),(0,1)):
                    a=(i+du)*tau/12+(j+dz)*.79
                    verts.append(self.p(u+.138*cos(a),v+.138*sin(a),.748+(j+dz)*.16))
                self.g.poly(verts,(red,ivory,blue,ivory)[i//3])

    def cinema(self):
        b,r,d=self.b,self.r,self.d
        # 售票格栅与票据台，门厅退后避开宿舍外墙。
        back=d-.065
        b(-2.67,back-.98,.023,4.04,.726,.915,timber)
        b(-2.67,back-.98,.936,4.19,.814,.078,milk)
        for x in (-3.67,-1.67):
            for k in range(11):
                col=x+(k-5)*.17
                z=1.01 if abs(k-5)>1 else 1.36
                b(col,back-.98,z,.028,.041,2.127-z,steel)
            b(x,back-.98,1.343,1.968,.052,.031,steel)
            b(x,back-.98,2.12,2,.09,.31,paper)
        self.label_at('售 票 处',-2.67,back-1.043,2.277,.24)
        for i in range(2):
            self.poster(-5.07+i*1.03,back-.133,.674,.88,1.41,i)
            self.poster(3.53+i*1.06,back-.133,.638,.902,1.466,3-i)
            # 窗口号、砖红小票与候场拦杆。
            x=-3.67+i*2
            b(x,back-1.011,1.764,.307,.045,.307,paper)
            self.label_at(str(3+i),x,back-1.051,1.918,.238,red)
            for j in range(3):b(x-.42+j*.015,back-1.224,1.014+j*.014,.199,.128,.014,rose if j==2 else ivory)
            self.cyl(x,.752,.025,.128,.036,timber)
            self.cyl(x,.752,.061,.024,.873,honey)
            self.cyl(x,.752,.934,.052,.061,yellow)
        self.arm((-3.67,.752,.895),(-2.67,.752,.697),.031,red)
        self.arm((-2.67,.752,.697),(-1.67,.752,.895),.031,red)
        b(1.413,back-.095,.025,2.365,.1,2.29,ink)
        for s in (-1,1):
            for j in range(5):
                b(1.413+s*(.55+.133*j),back-.263,.028,.136,.085+.14*(j%2),2.096,red if j%2 else rose)
        b(1.413,back-.26,2.116,2.52,.27,.312,red)
        self.label_at('入  场',1.413,back-.413,2.25,.212,ivory)
        for i in range(10):self.cyl(1.413+(i-4.5)*.234,back-.352,2.055,.046,.061,bulb)
        b(3.966,.79,.024,1.922,.448,.416,timber)
        b(3.966,1.032,.418,1.922,.076,.445,rose)

    def electronics(self):
        b,d,r=self.b,self.d,self.r
        video=self.name in ('音像店','影碟出租')
        count=min(7,int(r*1.6))
        for row in range(2):
            z=.155+row*.89
            b(0,d-.67,z-.11,count*1.15,.69,.117,timber)
            for i in range(count):
                x=1.15*(i+.5-count/2)
                b(x,d-.67,z,.994,.531,.695,ink if i%2 else cork)
                b(x-.064,d-.943,z+.071,.749,.055,.559,iron)
                self.face(x-.064,d-.975,z+.11,.677,.501,glass if (i+row)%3 else '#97C3CE*0.94')
                for k in range(2):b(x+.391,d-.956,z+.305+.122*k,.066,.084,.065,steel)
        if video:
            for s in (-1,1):self.rack(s*(r-.841),1.84,1.321,3,True)
            self.counter(0,d-2.154,2.326)
            self.label_at('影 碟' if self.name=='影碟出租' else '音 像',0,d-.16,2.16,.305)
        else:
            self.counter(r-1.55,1.315,2.23,honey)
            # 一台亮着检验色条的显像管电视和老式网罩台扇。
            cx=1.15*(count//2+.5-count/2)-.064
            for i,color in enumerate((milk,yellow,jade,pine,rose,red,blue)):
                self.face(cx+(i-3)*.095,d-.984,1.163,.095,.488,color)
            self.arm((cx,d-.68,1.714),(cx-.31,d-.68,2.246),.013,ink)
            self.arm((cx,d-.68,1.714),(cx+.42,d-.68,2.326),.013,ink)
            for k in range(2):
                u=r-2.233+.642*k
                self.cyl(u,1.339,.964,.222,.052,ivory)
                b(u,1.339,1.016,.071,.109,.391,steel)
                self.arm((u,1.201,1.488),(u,1.472,1.488),.119,pine)
                for j in range(12):
                    a=j*tau/12
                    p=(u+.279*cos(a),1.186,1.488+.279*sin(a))
                    self.arm((u,1.162,1.488),p,.009,iron)
                    self.arm(p,(u+.279*cos(a+pi/6),1.186,1.488+.279*sin(a+pi/6)),.017,steel)
                    if j%4==0:
                        self.arm((u,1.223,1.488),(u+.215*cos(a),1.223,1.488+.215*sin(a)),.052,jade,6)
            for x in (-r+.518,r-.518):
                b(x,d-.642,.024,.731,.677,1.779,timber)
                for j in range(2):
                    z=.512+.767*j
                    self.arm((x,d-.982,z),(x,d-1.04,z),.284,ink,12)
                    self.arm((x,d-1.038,z),(x,d-1.072,z),.133,iron,8)
            for k in range(3):
                x=-r+.88+.905*k
                b(x,1.384,.025,.784,.658,1.602,milk)
                b(x,1.043,.704,.754,.066,.64,[jade,rose,steel][k])
                b(x,1.014,1.144,.495,.093,.061,iron)

    def portrait(self):
        b,d,r=self.b,self.d,self.r
        self.counter(-r+1.921,1.495,3.411,timber)
        b(1.334,d-.61,.043,3.946,.056,2.416,blue)
        b(1.334,d-.63,2.415,4.077,.125,.115,steel)
        self.stool(1.333,d-1.155)
        for i in range(3):
            a=i*tau/3+.15
            self.arm((1.31+.52*cos(a),1.66+.52*sin(a),.025),(1.31,1.66,1.188),.034,iron)
        b(1.31,1.66,1.172,.401,.27,.302,ink)
        self.arm((1.31,1.78,1.33),(1.31,1.976,1.33),.124,iron,10)
        self.arm((1.31,1.972,1.33),(1.31,1.98,1.33),.086,glass,10)
        for x in (-.544,3.289):
            self.cyl(x,2.838,.022,.206,.036,iron)
            self.cyl(x,2.838,.056,.028,1.667,steel)
            b(x,2.838,1.528,.52,.264,.587,ink)
            b(x,2.973,1.568,.42,.022,.513,neon)
        for i in range(3):self.poster(-r+.82+i*1.23,d-.141,.861,.913,1.237,i)

    def workshop(self):
        b,r,d=self.b,self.r,self.d
        self.counter(.09,d-1.651,min(r*1.55,4.211),timber)
        for s in (-1,1):
            b(s*(r-.684),2.05,.022,.937,1.812,.852,pine)
            b(s*(r-.684),2.05,.853,1.001,1.912,.088,honey)
            for i in range(4):
                b(s*(r-.684),1.14,.124+.166*i,.856,.071,.147,cork)
                b(s*(r-.684),1.085,.171+.166*i,.164,.052,.047,ink)
        b(0,d-.144,.873,2*r-.214,.079,1.532,cork)
        for i in range(3):
            b(0,d-.19,1.273+.425*i,2*r-.283,.043,.052,ink)
            for k in range(int(r*2)):
                u=(k-(int(r*2)-1)/2)*.91
                self.arm((u,d-.249,1.023+.425*i),(u+.071,d-.249,1.295+.425*i),.033,timber)
                b(u,d-.264,1.301+.425*i,.24,.081,.065,steel)
        self.stool(-.514,d-2.59,timber)
        self.fan(-.196,1.936)
        if self.name=='五金':
            for s in (-1,1):self.rack(s*(r-1.13),d-1.09,1.462,4)
        else:
            b(.792,d-1.72,.965,.645,.344,.119,iron)
            b(.504,d-1.72,1.083,.16,.161,.328,pine)
            b(.748,d-1.72,1.396,.554,.182,.116,iron)
            self.arm((.952,d-1.72,1.402),(.952,d-1.72,1.125),.024,steel)

    def lounge(self):
        b,r,d=self.b,self.r,self.d
        # 浴池和寄存间沿后墙排出储物格，侧面给候座和服务窗口。
        count=int(2*r/1.33)
        lockers=self.name in ('蓮花浴室','行李寄存','水上乐园')
        for j in range(count):
            x=1.226*(j-(count-1)/2)
            if lockers:
                b(x,d-.366,.036,1.17,.428,2.105,iron)
                for k in range(3):
                    for s in (-1,1):
                        u=x+s*.286
                        self.face(u,d-.591,.055+k*.688,.542,.651,jade if (j+k)%2 else cork)
                        b(u+s*.19,d-.62,.336+k*.688,.034,.059,.12,ink)
                        self.face(u,d-.599,.55+k*.688,.179,.061,paper)
            else:
                if j%2:self.poster(x,d-.127,1.103,.855,1.122,j)
                else:
                    b(x,d-.281,.032,1.199,.284,2.20,pine)
                    self.face(x,d-.433,.98,1.07,1.08,glass)
                    for u in (-.405,.405):b(x+u,d-.452,.984,.046,.059,1.08,steel)
        self.counter(-r*.478,d-1.319,min(4.76,r*.83),pine)
        self.clock(.11,d-.67,2.04)
        for j in range(2 if d>4 else 1):
            for i in range(max(1,int(r*.97))):
                u=.932+i*.751
                y=1.18+j*1.293
                b(u,y,.026,.231,.29,.407,iron)
                b(u,y,.423,.69,.499,.077,self.tone)
                b(u,y+.225,.492,.69,.081,.461,self.tone)
        if self.name=='棋牌':
            for s in (-1,1):self.stool(-1.72+s*.839,1.52,honey)
            b(-1.72,1.52,.024,.47,.47,.671,timber)
            b(-1.72,1.52,.688,1.21,1.19,.112,pine)
            for i in range(9):
                for s in (-1,1):b(-1.72+s*.433,1.22+.071*i,.8,.074,.06,.062,ivory)

    def retail(self):
        b,r,d=self.b,self.r,self.d
        books=self.name in ('公园书店','新华书店','人民书店','旧书')
        toys=self.name in ('儿童商场','体育用品')
        # 后墙连排货柜、靠街低柜与中间留空的购物动线。
        n=max(1,int(2*r/2.33))
        pitch=min(2.516,(2*r-.355)/n)
        for k in range(n):
            x=(k-(n-1)/2)*pitch
            if n>3 and k==n//2:
                self.clock(x,d-.113,1.842)
                self.poster(x-.67,d-.121,.876,.555,.911,2)
            else:self.rack(x,d-.331,pitch-.084,4,books)
        if self.name=='配镜':
            self.counter(0,2.67,3.39,honey)
            b(.734,d-1.33,.027,.77,.192,2.166,milk)
            for j in range(5):
                for i in range(j+1):
                    self.face(.734+(i-.5*j)*.119,d-1.436,1.913-.184*j,.086-.01*j,.078,ink)
            for side in (-1,1):
                b(side*1.502,.824,.022,1.125,.53,1,timber)
                for i in range(3):
                    u=side*1.502+(i-1)*.313
                    for s in (-1,1):
                        self.arm((u+s*.064,.739,1.082),(u+s*.064,.773,1.082),.067,ink,8)
                        self.arm((u+s*.064,.73,1.082),(u+s*.064,.74,1.082),.048,glass,8)
            return
        self.counter(-r+min(2.1,r*.51),1.447,min(3.499,r*.83),red if toys else pine)
        if toys:
            for j in range(2):
                u=r-1.254-j*1.603
                b(u,1.458,.024,1.254,.77,.715,jade)
                b(u,1.458,.738,1.365,.844,.062,ivory)
                b(u,1.458,.94,.964,.397,.264,red if j else yellow)
                b(u+.221,1.458,1.202,.438,.394,.226,blue)
                for s in (-1,1):
                    self.arm((u+.306*s,1.21,.947),(u+.306*s,1.728,.947),.145,ink,10)
                    self.arm((u+.306*s,1.194,.947),(u+.306*s,1.215,.947),.076,steel,8)
                self.lamp(u,1.464)
        else:
            self.rack(r-min(r*.56,1.747),1.27,min(r*.734,2.57),2,books)
        if books:
            self.fan(.1,2.58)
            for k in range(2):
                for j in range(4):
                    b(-r+1.047+k*.466+.015*j,1.48,.962+j*.045,.364,.236,.045,goods[2*k+j])
            if self.name=='新华书店':
                b(0,d-.713,2.067,1.66,.103,.321,red)
                for s in (-1,1):b(s*.65,d-.72,2.38,.023,.022,.227,steel)
                self.label_at('新 书',0,d-.781,2.227,.215,ivory)
        if not toys and self.name!='友谊百货商店':
            for k in range(max(1,int((d-2.49)/1.83))):
                y=2.953+k*1.671
                if y>d-1.046:break
                for s in (-1,1):
                    self.rack(s*r*.552,y,min(r*.678,2.527),3,books)
        if self.name=='友谊百货商店':
            # 贯穿百货的双排方柱，分区而设的灯箱和中岛。
            for u,label in [(-13,'文具'),(-8,'服装'),(-3,'家电'),(3,'百货'),(8,'针织'),(13,'钟表')]:
                for y in (3.49,7.84,12.34):
                    b(u,y+.871,.024,.322,.365,self.h-.11,ivory)
                    b(u,y+.562,2.021,1.872,.244,.412,pine if u<0 else red)
                    if y<4:self.label_at(label,u,y+.426,2.226,.282,milk)
                    b(u,y,.026,2.83,1.264,.893,honey)
                    b(u,y,.911,2.985,1.34,.072,ivory)
                    self.department_counter(u,y,label)

    def department_counter(self,u,y,label):
        b=self.b
        # 所有展示架和签托都退到柜面之内，柜后留出灯箱和柱脚。
        b(u,y-.643,.122,2.801,.041,.655,timber)
        for i in range(3):
            x=u+(i-1)*.907
            self.face(x,y-.667,.156,.873,.57,cork)
            self.face(x,y-.671,.611,.223,.052,iron)
            b(x,y-.56,.983,.274,.091,.136,paper)
            self.face(x,y-.611,1.068,.199,.024,red)
            self.face(x,y-.611,1.021,.126,.016,ink)
        if label=='家电':
            # 木壳彩电、旋钮、拉杆天线和旁边的双喇叭收录机。
            for s in (-1,1):
                x=u+s*.898
                b(x,y,.983,.654,.424,.05,ink)
                b(x,y,1.033,.824,.522,.603,timber if s==1 else iron)
                self.face(x-.069,y-.265,1.082,.592,.497,ink)
                self.face(x-.069,y-.269,1.118,.53,.427,glass if s==1 else blue)
                for k in range(2):
                    self.arm((x+.306,y-.26,1.51-.136*k),(x+.306,y-.303,1.51-.136*k),.052,steel,8)
                    self.arm((x,y,1.636),(x+(2*k-1)*.284,y,1.929),.009,steel)
                for k in range(5):self.face(x+.301,y-.266,1.09+.026*k,.127,.013,ink)
            b(u,y-.163,.983,.788,.267,.338,iron)
            for s in (-1,1):
                self.arm((u+s*.236,y-.295,1.152),(u+s*.236,y-.324,1.152),.131,ink,10)
                b(u+s*.214,y-.16,1.32,.026,.039,.107,ink)
            b(u,y-.16,1.424,.452,.039,.028,ink)
            self.face(u,y-.3,1.103,.181,.094,steel)
        elif label=='服装':
            for s in (-1,1):b(u+s*1.31,y,.983,.037,.036,.961,steel)
            b(u,y,1.937,2.67,.034,.042,steel)
            for i,col in enumerate((blue,milk,red,jade)):
                x=u+(i-1.5)*.612
                b(x,y,1.778,.018,.023,.173,timber)
                b(x,y,1.155,.342,.173,.635,col)
                for s in (-1,1):
                    self.arm((x+s*.128,y,1.716),(x+s*.251,y,1.415),.069,col)
                    self.arm((x,y-.095,1.679),(x+s*.092,y-.095,1.794),.027,paper)
                self.face(x,y-.092,1.17,.018,.511,ivory)
        elif label=='钟表':
            for j in (-1,0,1):
                x=u+j*.863
                b(x,y,.983,.36,.289,.168,timber)
                b(x,y,1.148,.59,.182,.59,(jade,timber,red)[j])
                self.clock(x,y-.092,1.45)
        else:
            b(u,y+.263,1.334,2.73,.446,.055,ivory)
            for s in (-1,1):b(u+s*1.364,y+.263,.983,.041,.446,.842,timber)
            for j in range(2):
                for i in range(6):
                    x=u+(i-2.5)*.444
                    v=y-.206+j*.456
                    z=.983+j*.406
                    col=self.rng.choice(goods)
                    if label=='针织':
                        for k in range(3):
                            b(x,v,z+.089*k,.394,.344,.088,col if k!=1 else milk)
                    elif label=='文具':
                        for k in range(4):
                            b(x+(k-1.5)*.089,v,z,.082,.24,.25+.05*(k%2),goods[(i+j+k)%10])
                            self.face(x+(k-1.5)*.089,v-.123,z+.11,.041,.087,paper)
                    else:
                        b(x,v,z,.364,.319,.334,col)
                        self.face(x,v-.162,z+.078,.239,.144,milk)
                        self.face(x,v-.165,z+.136,.187,.04,red)

    def furnish(self):
        n=self.name
        if n in ('美都冰室','粥粉面','金城快餐','华兴饭店','冷饮','山城火锅','大富貴','丹凤小食','茶室',
                 '东山饭店','大众冰室','祥记茶餐厅','海燕冰室','甜品'):
            self.diner()
        elif n in ('人民理发店','理发厅','国营理发'):self.barber()
        elif n=='南華戲院':self.cinema()
        elif n in ('音像店','影碟出租','電器'):self.electronics()
        elif n in ('五金','修鞋配匙'):self.workshop()
        elif n=='照相馆':self.portrait()
        elif n in ('蓮花浴室','行李寄存','机票代售','民航班车','棋牌','水上乐园'):self.lounge()
        else:self.retail()


def build(g):
    # 通过薄壳原有的可拆橱窗取朝向和开口尺寸，避免另存一套台地坐标。
    shops=list(g.shop_info.items())
    for i,(key,info) in enumerate(shops,1):
        Room(g,key,info,i).furnish()
    roofs=[key for key in g.parts if key[0]=='32 东山三台地' and key[1].endswith(' · 可替换橱窗')]
    for i,key in enumerate(roofs,len(shops)+1):
        vs=g.parts[key][0]
        lo=[min(q) for q in zip(*vs)]
        hi=[max(q) for q in zip(*vs)]
        # east.pavilion 中薄玻璃离门面轴线 2.37 米，离地 15 厘米。
        x=(lo[0]+hi[0])*.5
        info=(key[1].split(' · ')[0],x,hi[1]+2.32,lo[2],hi[0]-lo[0]+.47,5.5,4.1,ivory,-1)
        Room(g,key,info,i,True).furnish()
