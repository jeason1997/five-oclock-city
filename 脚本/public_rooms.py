"""真实窗墙、梁柱与室内陈设。各场所与原建筑使用相同坐标、层高和街区偏移。"""
from math import sin, cos, tau

WOOD='#8C5536'
DARK='#423431'
PAPER='#E3D8BB'
IRON='#3B4846'
OAK='#BF8E55'
PAINT='#7EAAA2'
GREEN='#325F55'
RED='#9E3029'
GOLD='#E9B666'
TUBE='#FFF5CB*2.1'
BLUE='#456676'
INK='#242B2E'
REDLIGHT='#FF6740*1.55'
COLORS=(PAINT,RED,OAK,PAPER,BLUE,GREEN)


class Hall:
    """墙的水平轴默认沿东西，侧墙时交换 XY。门洞从地板起算。"""

    def __init__(self,g,label):
        self.g=g
        g.group('41 公共内景',label)

    def b(self,x,y,z,w,d,h,c):
        self.g.box((x,y,z+h/2),(w,d,h),c)

    def wall(self,y,x0,x1,z0,z1,mat,windows=(),side=False,frame=IRON):
        def piece(a,b,low,high,thick,col):
            if b-a<.001 or high-low<.001:
                return
            u=(a+b)*.5
            if side:
                self.b(y,u,low,thick,b-a,high-low,col)
            else:
                self.b(u,y,low,b-a,thick,high-low,col)
        edge=x0
        for mid,w,sill,top,n in windows:
            a,b=mid-w*.5,mid+w*.5
            assert a>=edge-.01 and b<=x1+.01 and z0<=sill<top<=z1+.01
            piece(edge,a,z0,z1,.206,mat)
            piece(a,b,z0,sill,.206,mat)
            piece(a,b,top,z1,.206,mat)
            if n:
                self.g.glaze([(y,u,h) if side else (u,y,h) for u,h in
                              ((a,sill),(b,sill),(b,top),(a,top))])
                for k in range(n+1):
                    u=a+w*k/n
                    piece(u-.033,u+.033,sill,top,.106,frame)
                for h in (sill,top-.048,top-.48):
                    piece(a,b,h,h+.048,.114,frame)
            edge=b
        piece(edge,x1,z0,z1,.206,mat)

    def lamp(self,x,y,z,w=1.5,warm=False,rad=3.45,power=140):
        self.b(x,y,z-.08,w+.15,.23,.08,IRON)
        self.b(x,y,z-.133,w,.17,.054,TUBE if warm else '#E2FBFF*2')
        self.g.lamp((x,y,z-.175),(x-rad,y-rad,z-4.15),(x+rad,y+rad,z),power,warm,.41)

    def table(self,x,y,z,w,d,h=.77):
        self.b(x,y,z+h-.08,w,d,.08,OAK)
        for s in (-1,1):
            self.b(x+s*(w/2-.13),y,z,.096,d-.086,h-.08,WOOD)

    def seat(self,x,y,z,col=GREEN,look=1):
        self.b(x,y,z,.36,.32,.4,DARK)
        self.b(x,y,z+.4,.48,.46,.083,col)
        self.b(x,y-look*.202,z+.474,.48,.057,.42,col)

    def till(self,x,y,z):
        self.b(x,y,z,.43,.39,.12,PAPER)
        self.b(x,y+.13,z+.12,.39,.13,.19,PAPER)
        self.b(x,y+.058,z+.168,.31,.018,.103,INK)
        self.b(x,y-.067,z+.12,.33,.16,.024,IRON)
        self.b(x,y+.046,z+.203,.14,.018,.036,'#8AEAAE*1.3')

    def shelf(self,x,y,z,n=5):
        self.b(x,y,z,2.24,.38,1.94,DARK)
        for j in range(n):
            h=z+.115+j*1.74/n
            self.b(x,y-.029,h,2.23,.45,.065,OAK)
            for k in range(6):
                self.b(x-.87+.35*k,y-.092,h+.065,.31,.29,(1.12+.19*((k+j)%3))/n,
                       COLORS[(j*5+k*7)%6])

    def bench(self,x,y,z,w,face=-1,col=RED):
        self.b(x,y,z,w,.62,.35,WOOD)
        self.b(x,y,z+.35,w,.67,.118,col)
        self.b(x,y-face*.29,z+.46,w,.13,.53,col)

    def posters(self,x,y,z,count):
        for i in range(count):
            xx=x+1.22*i
            self.b(xx,y,z,1.06,.046,1.37,DARK)
            self.b(xx,y-.028,z+.05,.964,.02,1.27,PAPER)
            self.b(xx,y-.051,z+.3,.89,.028,.98,COLORS[i%6])
            self.g.beam((xx+.10,y-.07,z+.96),(xx+.10,y-.11,z+.96),.205,GOLD,12)
            self.g.poly([(xx+u,y-.112,z+v) for u,v in
                         ((-.44,.31),(.44,.31),(.17,.73),(.05,.58),(-.21,.815))],BLUE)
            self.b(xx,y-.063,z+.138,.53,.02,.053,RED)


def cinema_base(g):
    b=g.box
    for f,(z,top) in enumerate(((.14,3.58),(4,7.42),(7.72,11.12),(11.42,14.96))):
        hall=Hall(g,'工人电影院 · '+('售票大厅','电影资料室','观众茶座','职工餐厅')[f])
        if not f:
            hall.b(-14.7,12.44,0,24.6,19.12,.14,'#A9957B')
            hall.wall(2.93,-27,-2.4,z,top,PAPER,[
                (-22.46,7.96,z,top,0),(-13.8,5.8,.54,3.34,5),
                (-9.72,2.14,z,3.34,0),(-5.76,5.5,.54,3.34,5)])
            hall.wall(2.44,-26.44,-18.46,z,top,PAINT,
                      [(-25+2.44*k,1.65,1.06,2.35,2) for k in range(3)])
            hall.b(-22.46,2.66,z,7.95,.57,.92,WOOD)
            hall.b(-22.46,2.63,1.056,8.06,.89,.065,OAK)
            hall.b(-22.46,6.18,z,8.02,.16,top-z,PAINT)
            hall.b(-18.52,4.51,z,.16,3.32,top-z,GREEN)
            for k in range(3):
                x=-25+2.44*k
                hall.till(x+.38,2.99,1.13)
                hall.seat(x,3.77,z,RED,-1)
                for i in range(4):
                    hall.b(x-.57+i*.38,2.36,1.34,.036,.08,1,IRON)
            hall.lamp(-22.23,4.16,top,3.5,True)
            hall.posters(-16.41,8.94,.96,4)
            hall.b(-14.54,9.11,z,5.35,.22,top-z,GREEN)
            for s in (-1,1):
                hall.b(-9.72+s*1.07,6.6,z,.13,1.44,.91,RED)
                hall.b(-9.72+s*1.07,6.6,z+.91,.17,1.46,.06,GOLD)
            for i in range(4):
                hall.b(-14.54+i*1.03,5.21,z,.09,.09,.94,OAK)
                if i:
                    g.beam((-15.57+i*1.03,5.21,z+.78),(-14.54+i*1.03,5.21,z+.78),.055,RED)
            for x in (-6.5,-13.25):
                hall.lamp(x,5,top,2.5,True,4)
        else:
            hall.wall(2.98,-27,-2.4,z,top,PAINT,[
                (-22.3+i*7.65,6.55,z+.53,z+2.88,6) for i in range(3)])
        for x in (-26.91,-2.49):
            hall.wall(x,3.03,21.9,z,top,PAPER,[
                (6.59+i*5.97,5.2,z+.59,z+2.91,5) for i in range(3)],True)
        hall.wall(21.91,-27,-2.4,z,top,PAINT,[
            (-22.5+i*8.05,5.82,z+.62,z+2.87,6) for i in range(3)])
        for x in (-18.56,-10.84):
            for y in (9.44,15.48):
                hall.b(x,y,z,.44,.44,top-z,PAPER)
                hall.b(x,y,z,.49,.49,1.1,GREEN)
        for x in (-22.12,-14.74,-6.82):
            hall.lamp(x,15.43,top,2.38,True,6,225)
            if f:
                hall.lamp(x,6.34,top,2.38,True,5,180)
        for x in (-23.06,-17.6,-12.14,-6.68):
            for y in (6.59,12.47,18.72):
                if f==0 and y<10:continue
                if f==1:
                    hall.shelf(x,y+1.62,z)
                    hall.table(x,y-.15,z,2.47,.85)
                    hall.seat(x,y-1,z)
                else:
                    hall.bench(x,y+.88,z,2.09,-1,GREEN if f==2 else RED)
                    hall.table(x,y,z,1.85,.74,.675)
                    hall.bench(x,y-.88,z,2.09,1,GREEN if f==2 else RED)
                    g.cyl((x+.45,y,z+.747),.079,.14,PAPER,7)


def projector(hall,x,y,z):
    hall.b(x,y,z,.57,.67,1.16,IRON)
    hall.b(x,y,z+1.16,.68,1.04,.55,GREEN)
    hall.g.beam((x,y-.51,z+1.48),(x,y-.89,z+1.48),.141,INK,10)
    hall.g.beam((x,y-.89,z+1.48),(x,y-.91,z+1.48),.109,'#FEDC8D*1.5',10)
    for yy in (y-.42,y+.42):
        hall.g.beam((x-.18,yy,z+1.99),(x+.19,yy,z+1.99),.338,DARK,14)
        hall.g.beam((x-.20,yy,z+1.99),(x+.21,yy,z+1.99),.274,OAK,14)
        for i in range(5):
            a=tau*i/5
            h,v=yy+.159*cos(a),z+1.99+.159*sin(a)
            hall.g.beam((x-.219,h,v),(x+.227,h,v),.076,DARK,7)


def cinema_upper(g):
    hall=Hall(g,'工人电影院 · 楼座与池座')
    b=hall.b
    z=22.58
    b(-14.675,12.36,22.27,24.65,19.14,.31,'#763930')
    hall.wall(-26.87,3.03,21.93,z,34.47,PAPER,[(7.4,6.65,24,32.84,6)],True)
    hall.wall(21.81,-27,-2.35,z,34.47,PAPER,[
        (-22.8,5.47,23.61,32.58,5),(-4.1,2.71,23.61,32.58,3)])
    b(-14.20,21.64,z,15,.25,11.86,WOOD)
    b(-16.94,5.65,z,.22,5.3,11.9,WOOD)
    b(-16.94,16.6,z,.22,9.99,11.9,WOOD)
    b(-16.94,10.04,25.6,.22,3.67,8.87,WOOD)
    b(-5.09,12.27,z,.23,18.6,11.86,WOOD)
    b(-2.45,6.53,z,.23,7.22,11.86,PAPER)
    # 工人影院放映银幕与侧幕，后排阶梯留出左右走道。
    b(-10.98,3.85,z,11.44,1.58,.65,OAK)
    b(-10.98,3.19,23.25,11.4,.34,10.8,RED)
    b(-10.98,3.48,24.75,8.66,.14,4.48,INK)
    b(-10.98,3.58,24.84,8.47,.067,4.286,'#D3DCCB*0.65')
    # 胶片片头的同心圆与倒计时，剪影直接落在银幕上。
    def film(u,v,d):
        return -10.98-u,3.615+d,26.98+v
    def leader(points,d,color):
        g.poly([film(u,v,d) for u,v in points],color)
    leader([(0,0),(0,2.136),(4.227,2.136),(4.227,.98)],.003,'#8F9B93*0.44')
    for radius in (1.63,1.78):
        for j in range(42):
            a,beta=tau*j/42,tau*(j+1)/42
            leader([(r*cos(t),r*sin(t)) for t,r in
                    ((a,radius),(beta,radius),(beta,radius+.043),(a,radius+.043))],
                   .009,'#FCFFF6*0.93')
    b(-10.98,3.631,26.965,8.44,.003,.032,IRON)
    b(-10.98,3.631,24.85,.032,.003,4.256,IRON)
    leader([(-.548,1.036),(-.655,-.113),(-.396,-.113),(-.25,.007),
            (0,.092),(.242,.042),(.39,-.116),(.424,-.371),(.375,-.61),
            (.209,-.788),(-.028,-.839),(-.247,-.781),(-.412,-.561),
            (-.703,-.609),(-.624,-.812),(-.451,-.991),(-.19,-1.103),
            (.141,-1.098),(.41,-.989),(.635,-.785),(.728,-.464),
            (.705,-.116),(.579,.121),(.361,.282),(.078,.343),(-.201,.312),
            (-.337,.242),(-.29,.762),(.568,.762),(.568,1.036)],.031,INK)
    for s in (-1,1):
        for i in range(6):
            g.cyl((-10.98+s*(4.53+.201*i),3.64,27.78),.165,9.06,
                  '#751D24' if i%2 else RED,8)
        b(-10.98+s*4.61,4.35,23.24,.62,.6,1.51,INK)
    for i in range(10):
        y=6.04+1.267*i
        base=z+.19*i
        if i:b(-10.98,y,z,11.68,1.267,.19*i,'#7F3C36')
        for s in (-1,1):
            b(-10.98+s*5.34,y-.617,base,.33,.039,.043,TUBE)
            for k in range(7):
                x=-10.98+s*(.91+k*.626)
                hall.seat(x,y,base,'#AF3935' if (k+i)%4 else '#8D2C2B',-1)
                b(x+s*.264,y,base+.261,.065,.46,.374,WOOD)
    # 放映间的两个小孔直接对着银幕。
    b(-10.98,19.84,z,11.68,3.34,1.9,WOOD)
    hall.wall(18.5,-16.91,-5.03,z+1.9,34.46,WOOD,[
        (-12.82,.95,25.68,26.23,1),(-9.13,.95,25.68,26.23,1)])
    for x in (-12.82,-9.13):projector(hall,x,19.51,z+1.9)
    for y in (6.1,11.14,16.23):
        for x in (-16.72,-5.29):
            b(x,y,24.81,.126,1.21,.28,GOLD)
            b(x,y,24.9,.137,1.14,.097,TUBE)
        b(-11,y,33.09,11.66,.43,1.38,'#71372E')
        hall.lamp(-11,y,30.76,3.5,True,7,380)
        for x in (-12.27,-9.73):
            g.beam((x,y,30.74),(x,y,33.16),.037,IRON)
    # 沿高窗设置回廊。外立面的竖肋仍可看见内部休息区。
    hall.wall(2.92,-26.76,-16.98,z,34.46,PAINT,[(-21.03,6.48,z,34.11,6)])
    hall.wall(-2.42,12.14,21.78,z,34.46,PAINT,[(16.98,8.28,z,32.97,8)],True)
    for floor in range(3):
        zz=z+floor*3.96
        if floor:
            b(-21.93,12.44,zz-.19,9.84,18.7,.19,OAK)
            b(-3.73,12.45,zz-.19,2.57,18.65,.19,OAK)
        for y in (5.41,11.34,17.28):
            hall.lamp(-21.8,y,zz+3.68,2.3,True,5,250)
            hall.bench(-22.28,y+.85,zz,3.16,-1,RED)
            hall.table(-22.28,y-.12,zz,2.64,.72,.57)
        for y in (14.38,18.7):
            hall.bench(-3.71,y,zz,1.77,-1,GREEN)
            hall.lamp(-3.71,y,zz+3.58,1.22,True,2.42,93)


def cinema_crown(g):
    hall=Hall(g,'工人电影院 · 屋顶机务室')
    for x in (-23.12,-20.72,-18.32):
        projector(hall,x,8.36,40.13)
        hall.seat(x,9.62,40.13,RED,-1)
        hall.lamp(x,8.36,43.47,1.49,True)
    hall.table(-20.72,11.28,40.13,5.84,.9)
    for x in (-22.55,-19.94):
        for i in range(4):
            g.cyl((x,11.28,40.96+.11*i),.348,.101,IRON if i%2 else OAK,12)


def blackboard(hall,x,y,z,width=4.3):
    hall.b(x,y,z+.79,width,.097,1.72,WOOD)
    hall.b(x,y-.062,z+.86,width-.12,.04,1.57,'#244D43')
    hall.b(x,y-.119,z+.806,width,.156,.043,OAK)
    for i in range(3):
        hall.b(x-.64+i*.31,y-.162,z+.849,.116,.021,.018,PAPER)


def art_class(hall,x,y,z):
    # 木画架、绷框画布与调色板。
    g=hall.g
    for i in range(3):
        xx=x+(i-1)*1.83
        for s in (-1,1):
            g.beam((xx+s*.39,y-.11,z),(xx,y+.17,z+1.8),.032,WOOD,5)
        g.beam((xx,y+.48,z),(xx,y+.17,z+1.77),.041,OAK,5)
        hall.b(xx,y-.02,z+.71,.86,.19,.057,OAK)
        hall.b(xx,y,z+.76,.75,.077,.87,PAPER)
        for j in range(3):
            hall.b(xx,y-.055,z+.82+j*.254,.62,.04,.255,
                   ((GREEN,GOLD,PAINT),(BLUE,PAPER,RED),(PAINT,OAK,BLUE))[i][j])
        g.beam((xx+.16,y-.074,z+1.33),(xx+.16,y-.091,z+1.33),.109,GOLD,9)
        hall.seat(xx,y-.91,z,WOOD)


def youth(g):
    names=('报名厅','舞蹈排练室','美术班','音乐教室','航模班','乒乓球室','阅读室')
    for i,name in enumerate(names):
        hall=Hall(g,'少年宫 · '+name)
        b=hall.b
        z=.49 if not i else i*3.57
        top=3.38+i*3.57
        b(-59.04,3.81,0 if not i else z-.19,15.18,17.48,z if not i else .19,'#AE855E')
        if i==6:b(-59.04,3.81,top,15.18,17.48,.73,PAPER)
        for x in (-66.52,-51.56):
            hall.wall(x,-4.93,12.56,z,top,'#B9AC92',[
                (-1.89+j*5.63,4.64,.75+i*3.57,3.07+i*3.57,5) for j in range(3)],True)
        hall.wall(12.45,-66.43,-51.65,z,top,'#B9AC92',[
            (-64.05+j*5,4.21,.75+i*3.57,3.07+i*3.57,4) for j in range(3)])
        hall.wall(-4.82,-66.43,-51.65,z,top,PAINT,[(-60.9,2.4,z,z+2.34,0)])
        # 前厅以回转梯串起所有教室。梯间外框和星饰保持原比例。
        b(-60.93,-5.85,z-.15,11.62,1.88,.15,'#AE855E')
        for x in (-65.18,-56.68):
            b(x,-7.49,z-.15,3.11,1.39,.15,'#AE855E')
        if not i:
            b(-60.93,-6.33,0,11.62,4.83,z,GREEN)
        for x in (-66.62,-55.23):
            b(x,-6.55,z,.22,3.42,top-z+.19,PAINT)
        if i<6:
            height=(i+1)*3.57-z
            for step in range(16):
                b(-58.3-step*.34,-7.44,z+height*(step+1)/16-.151,.343,1.23,.151,OAK)
            g.beam((-58.15,-6.84,z+.92),(-63.68,-6.84,z+height+.92),.043,RED)
            for j in range(6):
                g.beam((-58.3-j*1.02,-6.84,z+height*(j*3+1)/16),
                       (-58.3-j*1.02,-6.84,z+height*(j*3+1)/16+.91),.025,IRON,5)
        hall.lamp(-61,-5.8,top,2,True,4,97)
        # 教室均保留中央过道，正面穿过门厅，侧面透过钢窗看见同一套陈设。
        for x in (-62.53,-55.61):
            for y in (-1.65,4.07,9.8):
                hall.lamp(x,y,top,2.89,False,4.6,185)
            if i==0:
                b(x,2.54,z,5.6,.8,1.03,GREEN)
                b(x,2.53,z+1.03,5.74,.83,.09,OAK)
                hall.till(x,2.47,z+1.12)
                hall.bench(x,6.3,z,4.16,-1,RED)
                hall.bench(x,9.72,z,4.16,-1,RED)
                b(x,4.25,z,5.34,.19,2.49,PAINT)
                hall.posters(x-1.83,4.09,z+.82,4)
            elif i==1:
                for y in (-3,10.9):
                    g.beam((x-3.33,y,z+.96),(x+3.34,y,z+.96),.047,WOOD)
                    for k in (-3,-1,1,3):
                        b(x+k,y,z,.058,.058,.97,IRON)
                for j in range(27):
                    b(x-3.45+j*.255,3.94,z,.013,13.68,.008,WOOD)
                b(x,.43,z+.01,3.9,1.66,.034,RED)
            elif i==2:
                for y in (-1.35,3.47,8.36):
                    art_class(hall,x,y,z)
                hall.shelf(x,11.78,z)
            elif i==5:
                for y in (-.51,5.84):
                    hall.table(x,y,z,1.55,2.76)
                    b(x,y,z+.77,1.56,2.76,.043,BLUE)
                    b(x,y,z+.813,1.6,.02,.165,PAPER)
                    b(x,y,z+.813,.024,2.76,.004,PAPER)
                    g.cyl((x+.39,y-.79,z+.825),.089,.019,RED,9)
                hall.bench(x,11.44,z,4.02,-1,RED)
            else:
                for y in (-1.87,1.79,5.45,9.11):
                    for s in (-1,1):
                        xx=x+s*1.39
                        hall.table(xx,y,z,2,.83)
                        for k in (-1,1):
                            hall.seat(xx+.52*k,y-.79,z)
                        if i==3:
                            b(xx,y-.09,z+.77,1.74,.46,.13,INK)
                            b(xx,y-.19,z+.9,1.65,.23,.02,PAPER)
                            for k in range(14):b(xx-.754+.116*k,y-.105,z+.92,.032,.128,.022,INK)
                        if i==4:
                            b(xx,y,z+.8,.91,.104,.096,WOOD)
                            b(xx+.13,y,z+.896,.28,.79,.026,PAPER)
                            b(xx-.36,y,z+.896,.13,.31,.023,RED)
                        if i==6:
                            b(xx,y,z+.77,.36,.29,.065,RED)
                            b(xx,y,z+.835,.35,.27,.016,PAPER)
                hall.shelf(x,11.86,z)


def studio(g):
    hall=Hall(g,'少年宫 · 悬挑美术教室')
    hall.b(-51.38,-6.43,21.39,7.93,4.69,.46,OAK)
    hall.b(-51.38,-6.81,24.85,7.93,5.4,1.59,PAPER)
    hall.b(-51.38,-4.27,21.85,7.93,.21,3,PAINT)
    blackboard(hall,-51.34,-4.43,21.85)
    art_class(hall,-51.46,-6.17,21.85)
    for x in (-53.3,-49.43):
        hall.lamp(x,-6.55,24.85,2.6,True,3.4,140)


def receiver(hall,x,y,z,wide=.84):
    hall.b(x,y,z,wide,.31,.45,WOOD)
    hall.b(x-wide*.15,y-.172,z+.057,wide*.594,.038,.335,'#C4A876')
    hall.b(x+wide*.29,y-.174,z+.229,wide*.231,.041,.147,INK)
    hall.b(x+wide*.29,y-.201,z+.274,wide*.188,.017,.037,'#9CDCBD*1.1')
    for s in (-1,1):
        xx=x+wide*(.29+s*.076)
        hall.g.beam((xx,y-.16,z+.135),(xx,y-.221,z+.135),.049,IRON,7)


def assembly(hall,x,y,z,n):
    hall.table(x,y,z,n*1.72,.964,.84)
    hall.b(x,y,z+.84,n*1.72,.94,.043,GREEN)
    for i in range(n):
        xx=x+(i-(n-1)/2)*1.72
        hall.seat(xx,y-.91,z,WOOD)
        receiver(hall,xx,y,z+.883)
        hall.b(xx+.56,y-.114,z+.883,.219,.32,.058,BLUE)
        hall.b(xx+.56,y-.114,z+.941,.201,.299,.014,PAPER)
    for s in (-1,1):
        hall.b(x+s*(n*.86-.16),y+.34,z+.84,.044,.044,1.22,IRON)
    hall.b(x,y+.34,z+2.02,n*1.72,.22,.107,PAINT)
    hall.b(x,y+.27,z+1.989,n*1.72-.13,.086,.038,TUBE)


def factory(g):
    levels=(.45,4.05,7.82,11.61,15.58)
    for i,title in enumerate(('机芯装配','样机检测','校准车间','总装线')):
        hall=Hall(g,'天鹅厂 · '+title)
        z=levels[i]
        h=levels[i+1]-.34
        a=2.04+3.78*i
        wall='#AB624B'
        hall.wall(-.01,-49.58,-28.42,z,h,wall,[
            (-46.95+j*5.30,4.41,a-1.24,a+1.24,5) for j in range(4)])
        hall.wall(14.16,-49.58,-28.42,z,h,wall,[
            (-46+j*7,5.91,a-1.215,a+1.215,5) for j in range(3)])
        for x in (-49.48,-28.52):
            hall.wall(x,.08,14.08,z,h,wall,[
                (2.36+j*4.66,3.74,a-1.24,a+1.24,4) for j in range(3)],True)
        for x in (-44.18,-33.91):
            for k,y in enumerate((2.35,6.97,11.56)):
                hall.lamp(x,y-.52,h,4.15,False,5.56,320)
                if (k+i)%4==1:
                    for u in (-3.11,0,3.11):
                        hall.shelf(x+u,y+.63,z,4)
                        hall.b(x+u,y-.15,z,1.79,.77,.79,GREEN)
                        hall.b(x+u,y-.03,z+.79,1.79,.44,.88,PAINT)
                        for j in range(4):
                            hall.b(x+u-.6+j*.4,y-.266,z+1.23,.255,.034,.23,PAPER)
                            hall.b(x+u-.6+j*.4,y-.27,z+.926,.097,.034,.09,REDLIGHT)
                else:
                    assembly(hall,x,y,z,4)
            hall.b(x,7.05,h-.28,10.35,.26,.28,IRON)
        for y in (4.79,9.48):
            hall.b(-39,y,z,.48,.48,h-z,PAPER)
            hall.b(-39,y,z,.51,.51,1.27,GREEN)
            hall.b(-39,y,h-.29,20.84,.28,.29,IRON)
        for x in (-39.95,-38.08):
            hall.b(x,7.07,z,.084,13.79,.012,GOLD)
    hall=Hall(g,'天鹅厂 · 试制车间')
    hall.b(-41.91,-.586,15.38,15.24,1.062,.2,IRON)
    hall.b(-31.32,-.338,15.38,5.94,.565,.2,IRON)
    hall.wall(-1.02,-49.53,-34.29,15.58,18.39,wall,
              [(-47.63+i*3.81,3.22,15.905,17.975,4) for i in range(4)])
    hall.b(-41.91,3.31,15.58,15.23,.18,2.81,PAINT)
    for x in (-49.42,-34.39):
        hall.b(x,1.13,15.58,.21,4.31,2.81,wall)
    for x in (-45.73,-38.00):
        assembly(hall,x,1.05,15.58,4)
        hall.lamp(x,.52,18.38,3.6,False,4,175)
    hall.wall(-.5,-34.31,-28.36,15.58,21.28,'#BCC9B4',[(-31.35,4.95,15.93,17.55,5)])
    hall.b(-28.46,1.51,15.58,.21,3.74,5.68,PAPER)
    hall.b(-31.37,3.33,15.58,5.89,.22,5.69,PAPER)
    hall.b(-31.37,1.43,18.37,5.89,4.02,2.91,PAINT)
    assembly(hall,-31.31,1.48,15.58,2)
    hall.lamp(-31.31,.76,18.37,2.4)


def dispatch(g):
    hall=Hall(g,'天鹅厂 · 弧面调度室')
    z=23.51
    hall.b(-39.25,-.15,23.43,7.95,2.21,.08,OAK)
    hall.wall(-1.08,-43.22,-35.28,z,25.52,PAPER,[(-39.25,7.59,23.76,25.32,8)])
    for x in (-43.11,-35.39):
        hall.wall(x,-.98,.93,z,25.52,PAPER,[(0,1.68,23.76,25.32,2)],True)
    hall.b(-39.25,.884,z,7.91,.131,2.01,PAINT)
    for x in (-41.82,-39.25,-36.68):
        hall.table(x,.262,z,2.25,.68)
        receiver(hall,x,.23,z+.77)
        hall.seat(x,-.465,z)
        hall.lamp(x,.012,25.51,1.44,True,1.6,54)


def amusement_shop(g,x,y,z,label,w,bg):
    hall=Hall(g,'大世界 · '+label.replace(' ',''))
    # 小食部后面是上街楼梯，退进 1.68 米把操作台留在阶前。
    back=y+.32 if '小' in label else y+1.98
    front=y-2
    mid=(back+front)/2
    d=back-front
    hall.b(x,mid,z,w,d,.12,bg)
    hall.b(x,mid,z+2.76,w,d,1.14,bg)
    base=z+.12
    hall.wall(back-.1,x-w/2,x+w/2,base,z+2.76,PAPER)
    for side in (-1,1):
        hall.wall(x+side*(w/2-.1),front,back-.2,base,z+2.76,PAINT,
                  [(mid,d-.71,base+.94,z+2.42,2)],True)
    half=w/2-.22
    glass=half-.61
    hall.wall(front+.08,x-half-.03,x+half+.03,base,z+2.76,PAPER,
              [(x-(glass/2+.61),glass,base+.14,z+2.64,2),
               (x,1.22,base,z+2.64,0),(x+(glass/2+.61),glass,base+.14,z+2.64,2)])
    hall.lamp(x,mid,z+2.75,2.01,True,3.4,140)
    if '冰' in label:
        for u in (-1.76,1.76):
            hall.bench(x+u,mid+.69,base,1.85,-1,RED)
            hall.table(x+u,mid,base,1.58,.67,.71)
            hall.bench(x+u,mid-.72,base,1.85,1,GREEN)
            for v in (-.32,.32):
                g.cyl((x+u+v,mid,base+.81),.085,.2,PAPER,8)
        hall.posters(x-1.83,back-.25,base+1.02,4)
    else:
        hall.b(x,front+.83,base,w-2.24,.52,.94,bg)
        hall.b(x,front+.83,base+.94,w-2.16,.61,.086,OAK)
        hall.till(x+.82,front+.81,base+1.026)
        if '小' in label:
            for k in range(6):
                g.cyl((x-2.19+k*.42,front+.82,base+1.213),.161,.355,COLORS[k],8)
            hall.posters(x-1.83,back-.22,base+1,4)
        elif '冲' in label or '沖' in label:
            hall.shelf(x-1.18,back-.48,base,4)
            hall.posters(x+.86,back-.23,base+.86,2)
            hall.b(x-.73,front+.79,base+1.026,.54,.22,.39,INK)
            g.beam((x-.73,front+.76,base+1.219),(x-.73,front+.53,base+1.219),.139,IRON,10)
        else:
            hall.seat(x,mid,base,RED,-1)
            for xx in (-.72,.72):
                hall.b(x+xx,front+.65,base+1.03,.054,.072,1.46,GOLD)
            hall.posters(x-1.23,back-.235,base+.87,3)


def machine(hall,x,y,z,k):
    b=hall.b
    col=(RED,BLUE,GREEN)[k%3]
    b(x,y,z,.81,.74,.94,INK)
    b(x,y,z+.92,.87,.92,.116,col)
    b(x,y+.124,z+1.034,.81,.53,.89,IRON)
    b(x,y-.155,z+1.141,.69,.055,.505,'#112941')
    b(x,y-.207,z+1.719,.85,.21,.244,col)
    b(x,y-.321,z+1.778,.69,.018,.121,REDLIGHT if k%2 else '#B6EFDB*1.8')
    # 将屏幕里的小方块做成薄面，保留低分辨率游戏的轮廓。
    for j in range(5):
        u=x-.239+j*.105
        h=z+1.25+.072*((j*j+k)%5)
        hall.g.poly([(u+a,y-.194,h+c) for a,c in ((0,0),(.064,0),(.064,.056),(0,.056))],
                    TUBE if j%2 else REDLIGHT)
    b(x-.16,y-.331,z+1.037,.048,.046,.116,RED)
    b(x-.16,y-.331,z+1.13,.085,.082,.068,REDLIGHT)
    for s in (-1,1):b(x+.17+.065*s,y-.324,z+1.037,.072,.078,.028,GOLD)
    hall.seat(x,y-.94,z,col)


def fun_base(g):
    for i in range(2):
        h=Hall(g,'大世界 · '+('百货地下商场','售票大堂')[i])
        b=h.b
        z=.135 if not i else 4.2
        top=3.99 if not i else 8.08
        b(74.5,-4,0 if not i else 3.99,35,25,z if not i else .21,OAK)
        if i:
            h.wall(-16.4,57,92,z,top,'#C98E84',
                   [(71.43,4.76,z+.096,7.35,4),(75.5,3.38,z,7.35,0),(79.57,4.76,z+.096,7.35,4)])
        else:
            h.wall(-16.4,57,92,z,top,'#C98E84',
                   [(60.9,6.14,z+.45,3.42,5),(66.32,3.41,z+.45,3.42,3)])
        for x in (57.1,91.9):
            h.wall(x,-16.3,8.32,z,top,'#C98E84',
                   [(-11.74+7.8*j,6.9,z+.69,top-.49,5) for j in range(3)],True)
        h.wall(8.41,57,92,z,top,PAINT,[(74.46,13.113,z+.56,top-.47,9)])
        for x in (62.7,70.64,78.53,86.6):
            for y in (-12.46,-4.42,3.78):
                h.lamp(x,y,top,3.11,i==1,5.63,262)
                b(x-3.59,y+3.44,z,.45,.45,top-z,PAPER)
                b(x-3.59,y+3.44,z,.5,.5,1.16,GREEN)
                if i:
                    if -13<y<-12 and x in (70.64,78.53):
                        b(x,y,z,5.88,.82,1,RED)
                        b(x,y,z+1,5.93,.88,.059,GOLD)
                        for s in (-1,1): h.till(x+1.23*s,y,z+1.059)
                        b(x,y+1.78,z,5.88,.18,2.74,PAINT)
                        h.posters(x-1.83,y+1.61,z+.78,4)
                    else:
                        h.bench(x,y,z,4.63,-1,GREEN)
                        h.bench(x,y+.73,z,4.63,1,RED)
                else:
                    h.shelf(x-1.15,y+.86,z,4)
                    h.shelf(x+1.15,y+.86,z,4)
                    h.b(x,y-.71,z,3.84,.77,.99,GREEN)
                    h.till(x,y-.71,z+.99)
    h=Hall(g,'大世界 · 电玩厅')
    for x in (68.11,91.89):
        h.wall(x,-9.1,9.2,8.4,12.28,GREEN,
               [(-6.8+i*4.51,3.61,8.84,11.88,3) for i in range(4)],True)
    for y in (-8.99,9.09):
        h.wall(y,68.19,91.81,8.4,12.28,GREEN,
               [(69.96+3.34*i,3.18,8.4 if i==3 else 8.75,11.73,0 if i==3 else 3)
                for i in range(7)])
    for i,y in enumerate((-6.33,-2.07,2.19,6.45)):
        for x in (72,80,88):
            h.lamp(x,y-.79,12.25,2.59,False,5,163)
            for j in range(5):
                machine(h,x+(j-2)*1.074,y,8.4,i+j)


def disco(g,cx,cy,z,i):
    hall=Hall(g,'麗都舞廳 · %s 层'%(i+1))
    def ring(k,h):
        return (cx+4.8*cos(k*tau/20),cy+4.8*sin(k*tau/20),z+h)
    for k in range(20):
        g.glaze([ring(k,.685),ring(k+1,.685),ring(k+1,2.923),ring(k,2.923)])
    g.cyl((cx,cy,z+3.12),4.79,.39,GREEN,20)
    g.cyl((cx,cy,z+.71),4.78,.052,WOOD,20)
    for x in range(7):
        for y in range(6):
            hall.b(cx+.65*(x-3),cy+.65*(y-2.5),z+.735,.623,.623,.022,
                   ('#377F7D*0.82','#942F37*0.81','#D1A257*0.89')[(x+y+i)%3])
    for s in (-1,1):
        hall.bench(cx,cy+s*3.53,z+.735,4.53,-s,RED)
        hall.table(cx,cy+s*2.75,z+.735,3.5,.55,.54)
        hall.lamp(cx+s*2.3,cy, z+2.92,1.6,True,3.2,86)
        for sign in (-1,1):
            hall.b(cx+s*3.53,cy+sign*1.87,z+.735,.56,.53,1.36,INK)
            for t in (1.09,1.69):
                g.beam((cx+s*3.54,cy+sign*1.87,t+z),(cx+s*3.218,cy+sign*1.87,t+z),.21,IRON,9)
    g.beam((cx,cy,z+2.56),(cx,cy,z+2.95),.035,INK)
    g.sphere((cx,cy,z+2.42),.261,'#AEE9E0*1.3',10,6)


def lodging(g,x,y,w,d,count,body):
    game=x==95
    hall=Hall(g,'大世界 · '+('金龍遊戲機' if game else '東方旅社' if w>12 else '旅社西翼'))
    # 低区西翼和东翼避让原有百货屋面，不能让两栋楼的玻璃在室内重叠。
    front=y-d/2 if game else 9.32
    rear=y+d/2
    x0,x1=x-w/2,x+w/2
    for j in range(count):
        z=j*3.1
        base=z+.16
        top=z+3.11
        hall.b(x,(front+rear)/2,z,w,rear-front,.16,OAK)
        for p in (front+.11,rear-.11):
            if j==0 and p<y:
                hall.wall(p,x0,x1,base,top,body,[(x-w*.285,w*.30,base+.54,z+2.72,2),
                         (x,w*.215,base,z+2.72,0),(x+w*.285,w*.30,base+.54,z+2.72,2)])
            else:
                hall.wall(p,x0,x1,base,top,body,[(x,w-.86,z+.83,z+2.77,round(w/1.36))])
        steps=round((rear-front)/3)
        for u in (x0+.11,x1-.11):
            if game and u<x:
                hall.wall(u,front+.19,rear-.19,base,top,body)
            else:
                pitch=(rear-front)/steps
                hall.wall(u,front+.19,rear-.19,base,top,body,
                          [(front+(k+.5)*pitch,pitch-.67,z+.85,z+2.54,2)
                           for k in range(steps)],True)
        if game:
            for i in range(5):
                v=front+3.06+i*3.86
                for k in (-1,0,1):machine(hall,x+k*1.136-.68,v,base,k+j)
                if i%2==0:hall.lamp(x,v-1,top,1.91,False,4.4,184)
            continue
        if j==0:
            hall.b(x,front+3.6,base,w*.565,.74,1.04,GREEN)
            hall.b(x,front+3.6,base+1.04,w*.585,.84,.081,GOLD)
            hall.till(x+1,front+3.6,base+1.125)
            hall.shelf(x-1.23,front+5.27,base,5)
            hall.shelf(x+1.23,front+5.27,base,5)
            hall.bench(x,rear-1.23,base,5.23,-1,RED)
            hall.lamp(x,front+2.35,top,3.65,True,5.71,286)
            continue
        n=round(w/3.58)
        for k in range(n):
            xx=x0+w*(k+.5)/n
            mid=(front+rear)*.5
            hall.b(xx,mid,base,w/n,.16,top-base,PAINT)
            if k:
                hall.b(xx-w/(2*n),mid,base,.13,rear-front-.39,top-base,PAPER)
            for s in (-1,1):
                yy=mid+s*1.43
                hall.b(xx-.52,yy,base,1.45,2.22,.36,DARK)
                hall.b(xx-.52,yy,base+.36,1.45,2.22,.17,PAPER)
                hall.b(xx-.52,yy+.34*s,base+.53,1.451,1.49,.061,PAINT if (k+j)%2 else RED)
                hall.b(xx-.52,yy-.8*s,base+.533,1.08,.43,.12,PAPER)
                hall.table(xx+.83,yy-s*.31,base,.72,1.13)
                if (j+k)%3==0:
                    hall.lamp(xx,yy+.39*s,top,1.05,True,2.76,64)
