"""公共建筑内装。沿街门面、楼内分区和四面窗共用同一套轴网，尺寸以米计。"""
from math import ceil
from random import Random

CREAM,IVORY,GLASS = '#DBCFB0','#EBE2C9','#91AFAB'
JADE,TEAL,BLUE = '#77A9A0','#396C67','#365067'
WOOD,DARK,INK = '#935D3D','#573C32','#2B3436'
BRICK,GOLD,IRON = '#9D4A38','#D19D52','#687471'
LIT = '#FFF0C9*1.85'

# 只将办公、服务、交通、文教和商业楼交给公共层模块。住宅由分户模块生成。
USES = {
    '工人新村 · 三角地':'批发',
    '人民医院 · 病房':'病房','人民医院 · 门诊':'门诊','工人俱乐部':'俱乐部',
    '综合批发部':'批发','公园东口 · 街道办':'办事','药材公司':'药房','百货后楼':'百货',
    '南街典当行':'典当','新村招待所':'宾馆','职工浴室':'浴室','邮电局裙楼':'邮局',
    '电讯主楼':'电讯','医科夜校':'教室','北线公交枢纽':'候车','上盖招待所':'宾馆',
    '运输公司':'办事','东方宾馆主楼':'宾馆','宾馆 · 东翼':'宾馆','工人疗养院':'疗养',
    '工人疗养院 · 南楼':'疗养','体育会宾馆':'宾馆','泳场更衣室':'浴室'
}


def use(name):
    return USES.get(name) or USES.get(name.split(' ')[0])


class Hall:
    """厅内原点是楼面中央，向南为前。可用于已有建筑的空腔或自带门窗的独立楼层。"""

    def __init__(self,g,x,y,z,w,d,h,seed=1):
        self.g,self.x,self.y,self.z = g,x,y,z
        self.w,self.d,self.h = w,d,h
        self.u,self.v = w/2,d/2
        self.rng=Random(seed)
        self.accent=self.rng.choice((JADE,TEAL,BLUE,BRICK))
        self.wall=self.rng.choice(('#DFD2B7','#C5C8AE','#B5C5BC','#C2AE93'))
        self.tile=self.rng.choice(('#867969','#9D9B8D','#928B7F','#989789'))

    def p(self,x,y,z):
        return (self.x+x,self.y+y,self.z+z)

    def b(self,x,y,z,w,d,h,c):
        self.g.box(self.p(x,y,z+h*.5),(w,d,h),c)

    def plate(self,x,y,z,w,d,c):
        self.g.poly([self.p(x+a*w,y+b*d,z) for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],c)

    def book(self,x,y,z,w,h,c):
        self.g.poly([self.p(x+a*w,y,z+b*h) for a,b in ((-.5,0),(.5,0),(.5,1),(-.5,1))],c)

    def skin(self,c,style=0,entry=True,openings=None,key=0):
        # 窗间墙、门楣与楼板围出真实连续的内部空间。门厅一层留门洞。
        b,h=self.b,self.h
        b(0,0,-.13,self.w,self.d,.13,self.tile)
        b(0,0,h-.12,self.w,self.d,.12,IVORY)
        for face in range(4):
            along=face in (0,2)
            width,depth=(self.w,self.d) if along else (self.d-.32,self.w)
            s=-1 if face<2 else 1
            def pos(a,v):
                t=s*(depth*.5-v)
                return (a,t) if along else (t,a)
            def band(a,z,w,t,col,v=.08,th=.16):
                b(*pos(a,v),z,w if along else th,th if along else w,t,col)
            n=max(1,round(width/3.34))
            pitch=width/n
            sill=.64 if style!=3 else .79
            top=min(h-.25,2.32 if h<3.1 else h*.83)
            band(0,top,width,h-top-.12,c)
            if not (entry and face==0):
                band(0,0,width,sill,c)
            for j in range(n):
                u=(j+.5)*pitch-width/2
                door=entry and not face and j==(n-1)//2
                span=min(pitch-.22,2.22 if door else pitch*(.89 if style==1 else .69))
                low=0 if door else sill
                if entry and face==0 and not door:
                    band(u,0,pitch,sill,c)
                if j==0:
                    band(-width/2+(pitch-span)*.25,low,(pitch-span)/2,top-low,c)
                if j<n-1:
                    right_door=entry and not face and j+1==(n-1)//2
                    other=min(pitch-.22,2.22 if right_door else pitch*(.89 if style==1 else .69))
                    band(u+pitch/2+(span-other)*.25,sill,pitch-(span+other)/2,top-sill,c)
                else:
                    band(width/2-(pitch-span)*.25,sill,(pitch-span)/2,top-sill,c)
                if door:
                    for sign in (-1,1):
                        if not j and sign<0:continue
                        band(u+sign*(pitch+span)*.25,0,(pitch-span)/2,sill,c)
                        band(u+sign*(span*.5-.033),0,.066,top,TEAL,.035,.204)
                    band(u,top-.14,span,.14,self.accent)
                    band(u,top-.18,span,.04,LIT)
                    continue
                if openings is not None:
                    # 窗扇内退，未开放开间由玻璃后的暗衬、布帘或卷帘遮住。
                    from civil_wings import shade
                    shade(band,u,sill,top,span,j in openings[face],key+face*41+j*17)
                self.g.glaze([self.p(*pos(u+a*span,.063),z)
                              for a,z in [(-.5,sill),(.5,sill),(.5,top),(-.5,top)]])
                band(u,sill,span,.062,DARK,.035,.184)
                band(u,sill,.056,top-sill,DARK,.022,.11)
                if face==0 or h>3.15:
                    band(u,top-.41,span,.045,IRON,.018,.108)

    def light(self,slow=False):
        # 顶管下的局部光，四边限制在本层内部，避免串到相邻房间。
        xcount=max(1,round(self.w/5.8))
        ycount=max(1,round(self.d/5.6))
        for i in range(xcount):
            for j in range(ycount):
                x=self.w*((i+.5)/xcount-.5)
                y=self.d*((j+.5)/ycount-.5)
                glow=LIT if not slow or (i+j)%2==0 else IVORY
                level=self.h-.244
                self.b(x,y,level+.064,1.38,.213,.053,IRON)
                for s in (-1,1):
                    self.b(x+s*.654,y,level-.015,.054,.207,.1,CREAM)
                    self.g.beam(self.p(x-.643,y+s*.051,level+.019),
                                self.p(x+.643,y+s*.051,level+.019),.031,glow,12)
        self.g.lamp(self.p(0,0,min(3.28,self.h-.26)),self.p(-self.u,-self.v,-.02),
                    self.p(self.u,self.v,self.h-.1),min(220,self.w*self.d*1.37),slow,.62)

    def chair(self,x,y,col,side=1):
        self.b(x,y,.05,.37,.37,.38,IRON)
        self.b(x,y,.43,.47,.463,.071,col)
        self.b(x,y+side*.193,.5,.45,.07,.38,col)

    def desk(self,x,y,w=1.48,computer=False):
        b=self.b
        b(x,y,.73,w,.72,.074,WOOD)
        for s in (-1,1):b(x+s*(w*.5-.09),y,0,.082,.64,.73,DARK)
        if computer:
            b(x+.18,y,.805,.44,.33,.41,CREAM)
            self.book(x+.18,y-.17,.874,.34,.241,INK)
            b(x+.18,y-.253,.805,.45,.14,.04,IVORY)
        self.plate(x-.32,y-.05,.806,.26,.33,IVORY)

    def stock(self,x,y,w=1.78,drug=False):
        b=self.b
        b(x,y,0,w,.44,1.94,DARK)
        colors=(IVORY,JADE,TEAL,CREAM) if drug else (GOLD,BLUE,BRICK,JADE,CREAM)
        for j in range(4):
            for k in range(5):
                self.book(x+w*(k-2)/5,y-.223,.27+.41*j,w*.177,self.rng.uniform(.21,.37),self.rng.choice(colors))
            b(x,y-.221,.206+.41*j,w,.104,.058,WOOD)

    def waiting(self,x,y,n,col=TEAL):
        self.b(x,y,.302,n*.64,.27,.1,IRON)
        for s in (-1,1):self.b(x+s*(n*.32-.21),y,0,.1,.41,.326,IRON)
        for k in range(n):
            u=x+.64*(k-(n-1)/2)
            self.b(u,y,.402,.584,.485,.086,col)
            self.b(u,y+.212,.477,.583,.085,.389,col)

    def counter(self,x,y,w,kind):
        b=self.b
        b(x,y,0,w,.71,.96,self.accent)
        b(x,y,.96,w+.1,.79,.092,IVORY)
        b(x,y-.362,.18,w,.026,.062,GOLD)
        n=max(1,int(w/1.94))
        for j in range(n):
            q=x+w*((j+.5)/n-.5)
            b(q+.18,y,1.052,.423,.35,.24,CREAM)
            self.book(q+.18,y-.18,1.19,.31,.074,INK)
            self.plate(q-.31,y,1.054,.29,.31,IVORY)
            if kind in ('门诊','邮局','候车','典当'):
                for s in (-1,1):
                    b(q+s*.484,y,1.052,.046,.056,1.15,IRON)
                b(q,y,2.1,1.11,.108,.24,TEAL)
                self.book(q,y-.057,2.152,.544,.068,IVORY)
                self.g.glaze([self.p(q+u,y+.018,v) for u,v in
                              ((-.46,1.347),(.46,1.347),(.46,2.1),(-.46,2.1))])

    def service(self,kind):
        b,u,v=self.b,self.u,self.v
        gy=.14*self.d
        width=min(self.w*.74,13)
        self.counter(0,gy,width,kind)
        y=gy+(v-gy)*.63
        for i in range(max(1,int(width/2.4))):
            x=(i+.5)*width/max(1,int(width/2.4))-width/2
            self.chair(x,gy+.82,WOOD)
            if kind in ('邮局','典当','药房','批发','百货','办事'):
                self.stock(x,y+.22,1.73,kind=='药房')
        # 挂号、车次和邮资表装在柜台背墙上。
        if kind not in ('邮局','典当','药房','批发','百货','办事'):
            b(0,y,0,width,.16,2.45,self.wall)
            b(0,y-.11,1.012,width*.82,.083,1.196,BLUE)
            for row in range(5):
                for j in range(4):
                    self.book((j-1.5)*width*.196,y-.158,1.174+row*.191,width*.15,.047,GOLD if row==4 else CREAM)
        for i in range(max(1,int(v/1.96))):
            for s in (-1,1):
                self.waiting(s*.5*u,-v+1.24+1.72*i,max(2,int((u-1.62)/.64)),TEAL if kind!='候车' else BRICK)
        if kind=='门诊':
            for s in (-1,1):
                b(s*(u-.62),gy,0,.75,.59,2.12,IVORY)
                self.book(s*(u-.62),gy-.3,1.59,.43,.105,BRICK)
                self.book(s*(u-.62),gy-.3,1.43,.105,.43,BRICK)

    def classroom(self):
        b,u,v=self.b,self.u,self.v
        y=v-1.0
        # 磨旧的木课桌与双人凳，中间留出过道。
        b(0,y,0,self.w-.38,.18,self.h-.13,self.wall)
        b(0,y-.102,0,self.w-.4,.05,.96,JADE)
        w=min(self.w-.76,6.85)
        b(0,y-.173,1,w,.1,1.44,WOOD)
        self.book(0,y-.226,1.056,w-.12,1.33,'#1F4640')
        for j in range(4):
            self.book(-w*.29,y-.231,1.33+j*.213,.79+.27*j,.025,IVORY)
            self.book(w*.29,y-.231,1.46+j*.14,.48+.18*j,.022,CREAM)
        b(0,y-.303,1,w,.24,.063,WOOD)
        b(.83,y-.32,1.065,.19,.097,.051,DARK)
        b(0,y-1.15,0,w,1.78,.119,WOOD)
        b(0,y-1.32,.119,1.24,.66,.883,WOOD)
        b(0,y-1.32,1,1.44,.72,.091,DARK)
        self.plate(.26,y-1.34,1.094,.3,.24,IVORY)
        n=max(1,int((self.w-1.12)/1.83))
        for i in range(n):
            x=(i-(n-1)/2)*1.82
            for j in range(max(1,int((self.d-3.36)/1.26))):
                yy=y-2.92-j*1.26
                b(x,yy,.675,1.29,.495,.087,WOOD)
                for s in (-1,1):b(x+s*.54,yy,0,.067,.382,.681,DARK)
                b(x,yy-.49,.348,1.16,.268,.08,WOOD)
                for s in (-1,1):b(x+s*.479,yy-.49,0,.06,.2,.35,DARK)
                if self.rng.random()<.62:self.plate(x-.279,yy,.764,.199,.27,IVORY)

    def lodging(self,ward):
        b,u,v=self.b,self.u,self.v
        # 两侧客房共用纵廊。病房使用金属床架和床头牌，旅店为木床、盖毯和床头柜。
        n=max(1,int((self.d-.4)/3.32))
        dy=(self.d-.48)/n
        for s in (-1,1):
            head=s*(u-.65)
            if ward and u>6:
                # 每个病区靠窗放病床，靠走道设护士站和陪护凳。
                for k in range(n):
                    py=(k-(n-1)*.5)*dy
                    self.waiting(s*3.31,py+.76,3,JADE)
                    b(s*4.38,py-.56,0,.691,.62,1.17,IVORY)
                    b(s*4.38,py-.561,1.17,.615,.61,.049,TEAL)
            for j in range(n):
                y=(j-(n-1)*.5)*dy
                if j:
                    length=min(3.38,u-1.04) if ward else u-1.04
                    b(s*(u-.18-length/2),y-dy*.5,0,length,.094,self.h-.12,self.wall)
                if not ward and u>4.1:
                    b(s*.84,y+.58,0,.11,dy-1.18,self.h-.12,self.wall)
                    b(s*.84,y-dy/2+.58,2.12,.11,1.16,self.h-2.24,self.wall)
                b(head,y,0,.11,1.11,1.106,IRON if ward else WOOD)
                x=head-s*1.016
                for dx in (-.83,.83):b(x+dx,y,0,.075,.95,.412,IRON)
                b(x,y,.37,2,1.063,.123,IRON if ward else DARK)
                b(x,y,.493,1.98,1.036,.154,IVORY)
                b(x-s*.31,y,.647,1.35,1.026,.06,GLASS if ward else self.accent)
                b(x+s*.694,y,.647,.38,.737,.11,CREAM)
                b(head-s*.2,y+.943,0,.481,.54,.68,JADE if ward else WOOD)
                b(head-s*.22,y+.943,.68,.16,.16,.299,IVORY)
                if ward:
                    b(x-s*.984,y,.49,.038,1.075,.36,IRON)
                    b(x-s*1.01,y,.62,.024,.271,.159,CREAM)
                    b(head-s*.54,y-.74,0,.043,.043,2.17,IRON)
                    b(head-s*.54,y-.74,1.67,.14,.117,.323,GLASS)

    def market(self,kind):
        # 临街窗内两排摊位，入口直通中间的横街，菜筐、吊秤、价签沿走道布置。
        b,u,v=self.b,self.u,self.v
        veg=kind=='菜场'
        n=max(1,int((self.w-.46)/3.35))
        m=max(1,int((self.d-.31)/4.21))
        width=(self.w-.46)/n
        for i in range(n):
            if n>4 and (i+1)%5==0:continue
            x=(i-(n-1)/2)*width
            w=width-.38
            for j in range(m):
                y=(j-(m-1)/2)*(self.d-.31)/m
                shade=(TEAL,BRICK,BLUE,WOOD)[(i+3*j)%4]
                b(x,y,0,w,.87,.822,shade)
                b(x,y,.82,w+.08,.94,.081,CREAM)
                b(x,y-.45,.66,w,.04,.045,GOLD)
                if veg:
                    for k in range(4):
                        q=x+w*(k-1.5)*.25
                        b(q,y,.9,w*.237,.644,.129,WOOD)
                        color=('#68934B','#BD4C36','#94A167','#DC9C39','#C67654','#9AAB65')[(i+j+k)%6]
                        for col in (-1,0,1):
                            for row in (-1,1):
                                self.g.sphere(self.p(q+col*w*.071,y+.138*row,1.094),(.105,.134,.11+self.rng.random()*.07),color,12,8)
                        self.book(q,y-.324,.94,.196,.13,IVORY)
                    for s in (-1,1):b(x+s*(w/2-.12),y+.34,.91,.07,.071,1.675,IRON)
                    b(x,y+.34,2.49,w,.13,.175,shade)
                    b(x,y+.34,2.416,w*.56,.14,.057,LIT)
                    b(x+.42,y+.29,1.99,.022,.022,.485,DARK)
                    self.g.beam(self.p(x+.42,y+.26,1.886),self.p(x+.42,y+.17,1.886),.213,BRICK,12)
                    self.g.beam(self.p(x+.42,y+.17,1.886),self.p(x+.42,y+.159,1.886),.165,IVORY,12)
                    b(x+.42,y+.147,1.839,.028,.017,.164,INK)
                    if not j and i%3==0:
                        self.g.text(('鲜菜','水果','肉食','干货')[i//3%4],self.p(x-.41,y+.18,2.279),.294,BRICK)
                else:
                    # 玻璃陈列柜内是分色的搪瓷杯、旧收音机与包装盒。
                    for k in range(5):
                        q=x+(k-2)*w*.18
                        color=(IVORY,GOLD,JADE,BRICK,BLUE)[(i+j+k)%5]
                        if (i+j)%2:
                            b(q,y,.901,.382,.239,.271,color)
                            self.book(q-.056,y-.122,.944,.171,.176,DARK)
                            self.book(q+.095,y-.122,1.089,.103,.034,CREAM)
                        else:
                            self.g.cyl(self.p(q,y,1.047),.119,.282,color,8)
                            self.g.cyl(self.p(q,y,1.188),.126,.028,IVORY,8)
                    for s in (-1,1):b(x+s*(w/2-.032),y-.39,.9,.055,.067,.484,IRON)
                    b(x,y-.39,1.368,w,.06,.056,IRON)
                    self.g.glaze([self.p(x+q*w,y-.393,h) for q,h in
                                  [(-.5,.9),(.5,.9),(.5,1.38),(-.5,1.38)]])
                    self.stock(x,y+1.364,min(w,2.74),kind=='药房')

    def workshop(self):
        b=self.b
        n=max(1,int(self.w/5.33))
        m=max(1,int(self.d/5.1))
        for i in range(n):
            x=self.w*((i+.5)/n-.5)
            for j in range(m):
                y=self.d*((j+.5)/m-.5)
                for s in (-1,1):b(x+s*.94,y,0,.74,1.31,.869,TEAL)
                b(x,y,.851,2.98,1.36,.206,IRON)
                b(x-.98,y,1.04,.78,1.23,.986,JADE)
                b(x+1.16,y,1.04,.57,.91,.74,TEAL)
                self.g.beam(self.p(x-.7,y,1.5),self.p(x+1.15,y,1.5),.158,IRON,8)
                self.g.beam(self.p(x-.65,y,1.5),self.p(x-.42,y,1.5),.332,DARK,10)
                self.g.beam(self.p(x+.16,y-.69,1.17),self.p(x+.16,y-.804,1.17),.223,BRICK,10)
                b(x+.37,y-.312,1.032,.58,.49,.495,JADE)
                b(x-.935,y-.63,1.62,.362,.09,.126,BRICK)
                b(x,y+.96,0,3.19,.14,1.672,TEAL)
                if self.h>4.45:
                    b(x+1.79,y,0,.224,.24,self.h-.12,IRON)
                    b(x,y,self.h-.72,3.72,.17,.32,GOLD)

    def office(self,kind):
        b,u,v=self.b,self.u,self.v
        n=max(1,int((self.w-.38)/3.06))
        m=max(1,int((self.d-.44)/3.42))
        for i in range(n):
            x=self.w*((i+.5)/n-.5)
            for j in range(m):
                y=self.d*((j+.5)/m-.5)
                if kind in ('食堂','俱乐部'):
                    self.desk(x,y,1.42)
                    for sign in (-1,1):
                        self.chair(x,y+sign*.702,self.accent,sign)
                    b(x+.29,y+.08,.81,.133,.138,.21,BRICK)
                    if kind=='俱乐部':
                        self.plate(x,y,.814,.54,.46,JADE)
                elif kind=='浴室':
                    for k in [-1,0,1]:
                        b(x+k*.512,y+.66,0,.495,.511,1.96,JADE if k else TEAL)
                        for a in (.67,1.63):
                            self.book(x+k*.512,y+.4,a,.165,.08,IVORY)
                    b(x,y-.451,.41,1.56,.442,.079,WOOD)
                    for s in (-1,1):b(x+.59*s,y-.451,0,.082,.34,.41,IRON)
                elif kind in ('批发','药房','百货','电讯'):
                    self.stock(x,y+.47,min(2.31,self.w/n-.72),kind=='药房')
                    if kind=='电讯':
                        b(x,y+.19,0,1.92,.25,1.889,BLUE)
                        for k in range(4):
                            self.book(x,y+.059,.22+.41*k,1.72,.312,IRON)
                            self.book(x+.48,y+.056,.271+.41*k,.32,.065,LIT)
                    else:
                        for k in range(3):
                            b(x-.56+k*.56,y-.34,0,.53,.57,.36+.14*k,GOLD if k==1 else CREAM)
                else:
                    self.desk(x,y,1.54,True)
                    self.chair(x,y-.761,TEAL,-1)
                    b(x,y+.52,0,2.18,.076,1.11,self.accent)
        if kind=='俱乐部' and v>3:
            b(0,v-.45,0,self.w-.73,.12,self.h-.14,BRICK)
            b(0,v-.53,1.04,4.38,.08,1.401,IVORY)

    def furnish(self,kind,j=0):
        if kind in ('百货','菜场','批发','药房'):
            self.market(kind)
        elif kind in ('病房','疗养') or (kind=='宾馆' and j):
            self.lodging(kind!='宾馆')
        elif kind=='教室':
            self.classroom()
        elif kind=='机修':
            self.workshop()
        elif kind in ('候车','门诊') or (not j and kind in ('浴室','宾馆','典当','办事','邮局')):
            self.service(kind)
        else:
            self.office(kind)
        self.light(kind in ('俱乐部','宾馆','疗养','食堂','典当'))


def levels(g,name,x,y,z,w,d,n,c,kind,style=0,step=2.85):
    old=g.cur
    for j in range(n):
        g.group('43 公建与营业楼层',f'{name} · {j+1:02}层{kind}')
        hall=Hall(g,x,y,z+step*j+.13,w,d,step-.13,17*j+sum(map(ord,name)))
        if n==1:
            hall.skin(c,style,True)
            hall.furnish(kind,j)
        else:
            from civil_wings import floor
            floor(hall,name,c,style,kind,j,n)
        if not j and kind in ('门诊','候车','邮局','典当'):
            w1=min(w*.74,13)
            count=max(1,int(w1/1.94))
            names={'门诊':['挂号','收费','取药','咨询'],'候车':['售票','问讯','行包'],
                   '邮局':['信件','包裹','汇款','电报','储蓄'],'典当':['收当','赎当']}
            for k in range(count):
                xx=w1*((k+.5)/count-.5)
                hall.b(xx,d*.14-.096,2.058,1.12,.128,.35,TEAL)
                g.text(names[kind][k%len(names[kind])],hall.p(xx,d*.14-.167,2.231),.257,IVORY)
    g.group(*old)


def booth(g,x,y,z,w,d,h,c,side=-1,key=0):
    """档口包括带门洞的真实隔间、临街柜台、收款机、货架与灯具。"""
    old=g.cur
    g.group('44 楼上街铺',old[1]+' · 内档')
    s=-side
    def p(u,v,t):return x+u,y+s*v,z+t
    def b(u,v,t,a,b,k,col):g.box(p(u,v,t+k/2),(a,b,k),col)
    b(0,0,0,w,d,.098,'#9E9280')
    b(0,0,h-.16,w,d,.16,c)
    for a in (-1,1):
        b(a*(w/2-.064),0,.098,.128,d,h-.258,c)
    b(0,d/2-.07,.098,w-.256,.14,h-.258,c)
    b(0,-d/2+.145,h-.51,w-.18,.263,.362,c)
    width=w-.46
    shade=(TEAL,BRICK,BLUE,WOOD)[key%4]
    b(.34,-d/2+.58,.098,width-.65,.67,.88,shade)
    b(.34,-d/2+.58,.978,width-.566,.7,.075,CREAM)
    b(.73,-d/2+.58,1.06,.34,.24,.21,IVORY)
    b(0,d/2-.38,.098,width,.44,1.964,DARK)
    for j in range(3):
        b(0,d/2-.59,.624+.419*j,width,.14,.059,WOOD)
        for k in range(6):
            b((k-2.5)*width/6,d/2-.615,.69+.419*j,width*.142,.163,.19+.047*((j+k)%4),
              (GOLD,JADE,BRICK,IVORY,TEAL)[(j+k+key)%5])
    b(0,-.46,h-.23,1.15,.19,.064,LIT)
    g.glaze([p(u,-d/2+.137,t) for u,t in [(-w/2+.128,h-.92),(w/2-.128,h-.92),
             (w/2-.128,h-.51),(-w/2+.128,h-.51)]])
    g.lamp(p(0,-.46,h-.28),p(-w/2,-d/2,.098),p(w/2,d/2,h-.165),42,key%3!=1)
    g.group(*old)
