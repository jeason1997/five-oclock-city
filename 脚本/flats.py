"""南向实开窗住宅。用局部坐标组合不同的家属楼户型，窗台、隔墙和家具共享楼层标高。"""
from math import sin, cos, tau
from random import Random

# 地坪到吊顶 2.66 米，窗洞对齐原立面的中心和上下沿。
STEP = 2.85
SLAB = .10
HEAD = 2.66
SILL = .685
TOP = 2.255
WALL = .16
ASH = '#68564B'
OAK = '#965E42'
WALNUT = '#573D33'
ALMOND = '#CEB38B'
WHITE = '#E1D8BE'
ENAMEL = '#A5C4BC'
GREEN = '#57837C'
OCHRE = '#BA843F'
RUST = '#9E4738'
IRON = '#424542'
CERAMIC = '#EBE2CC'
CYAN = '#739799'
PAPER = '#D3C9AB'
DARK = '#283239'
COVER = ('#8DA7A6', '#BE998D', '#A2A386', '#B08C65', '#808EA0')
PAINT = ('#95A8A0', '#7F978E', '#8B9FA3', '#ACA48D')
PLASTER = ('#CCC3A9', '#B7B5AA', '#C8C8BC', '#D1C2A8')
SHADE = ('#BFA98D', '#758F91', '#91A28E', '#C79D94', '#BEC4BC')
PAGES = (RUST, OCHRE, ENAMEL, GREEN, PAPER, '#586875')
BULB = '#FFCE92*1.65'
TUBE = '#CFDED3*1.20'


class Room:
    """每格朝里为正 Y。左右镜像会同时翻转门洞、开关和整组家具。"""
    def __init__(self, g, x, y, z, pitch, rear, seed, mirror):
        self.g = g
        self.x, self.y, self.z = x, y, z
        self.half = pitch / 2
        self.rear = rear
        self.sign = -1 if mirror else 1
        self.rng = Random(seed)
        self.cloth = self.rng.choice(COVER)
        self.on = False

    def p(self, x, y, z):
        return self.x + x * self.sign, self.y + y, self.z + z

    def box(self, x, y, z, w, d, h, mat):
        """以物体底面中心定位。"""
        self.g.box(self.p(x, y, z + h * .5), (w, d, h), mat)

    def drum(self, x, y, z, r, height, mat, n=8):
        self.g.cyl(self.p(x, y, z + height * .5), r, height, mat, n)

    def back_panel(self, x, z, w, h, mat, gap=.01):
        y = self.rear - gap
        self.g.poly([self.p(u, y, v) for u, v in
                     ((x-w/2, z), (x+w/2, z), (x+w/2, z+h), (x-w/2, z+h))], mat)

    def curtain(self, width, closed):
        # 褶皱逐道加深，保证拉开的两片也有具体体积，窗框外仍可看到内墙。
        color = self.rng.choice(SHADE)
        a = width * .5
        edge = min(self.half - .19, a + .095)
        bottom = self.rng.choice((.47, .52, .65))
        self.box(0, .254, 2.38, edge * 2 + .055, .043, .04, ASH)
        for side in (-1, 1):
            span = edge if closed else self.rng.uniform(.16, .39) * edge
            n = 18 if closed else 8
            verts = []
            for k in range(n + 1):
                xx = side * (edge - k * span / n)
                yy = .253 + .046 * (k % 2)
                verts.extend((self.p(xx, yy, bottom), self.p(xx, yy, 2.39)))
            self.g.face3(verts, [(k, k + 2, k + 3, k + 1) for k in range(0, n*2, 2)], color)
            if not closed:
                self.box(side * (edge - span / 2), .243, 1.06, span, .024, .05, ALMOND)

    def calendar(self, x, z):
        # 挂历上方有红色封边，下面是露出的月份和周行。
        self.back_panel(x, z, .36, .54, PAPER, .022)
        self.back_panel(x, z+.44, .36, .105, RUST, .032)
        self.back_panel(x, z+.21, .095, .156, RUST, .032)
        for i in range(3):
            self.back_panel(x, z+.046+.046*i, .265, .016, ASH, .032)

    def picture(self, x, z):
        self.box(x, self.rear-.032, z, .84, .055, .54, WALNUT)
        self.back_panel(x, z+.04, .76, .46, PAPER, .064)
        self.back_panel(x, z+.09, .64, .35, CYAN, .071)
        self.back_panel(x, z+.09, .64, .13, GREEN, .078)
        self.back_panel(x-.13, z+.25, .10, .10, OCHRE, .08)

    def books(self, x, y, z, n):
        for i in range(n):
            self.box(x+i*.075, y, z, .066, .18, self.rng.uniform(.16, .30),
                     self.rng.choice(PAGES))

    def lamp(self, kind, on):
        # 插座和生活电器沿实体墙布置。起居室、卧室用奶白灯，厨房用日光管。
        self.on = on
        y = self.rear*.51
        if on:
            height = {'厨房':2.506, '饭厅':1.977}.get(kind, 2.46)
            self.g.lamp(self.p(-.04 if kind=='饭厅' else 0,y,height),
                        self.p(-self.half,0,-.006), self.p(self.half,self.rear,HEAD+.006),
                        36 if kind=='饭厅' else 53, kind!='厨房', .32 if kind=='厨房' else .18)
        if kind == '厨房':
            self.box(0, y, 2.58, .95, .15, .08, ASH)
            self.box(0, y, 2.54, .86, .098, .04, TUBE if on else CERAMIC)
        elif kind == '饭厅':
            self.box(-.04, y, 2.15, .024, .024, .51, IRON)
            self.drum(-.04, y, 2.09, .14, .10, GREEN)
            self.drum(-.04, y, 2.04, .26, .055, ENAMEL)
            self.drum(-.04, y, 2.01, .21, .033, BULB if on else CERAMIC)
        else:
            self.drum(0, y, 2.58, .23, .08, ASH)
            self.drum(0, y, 2.50, .20, .08, BULB if on else CERAMIC)

    def doorway(self, plaster, skirting, west, east):
        # 过道入口在左后角，过梁与分色墙避开净高 2.04 米的门洞。
        a, r, b = self.half, self.rear, self.box
        center = -a + .76
        if self.on:
            plaster += '*0.13'
            skirting += '*0.09'
        lm, rm = (west, east) if self.sign == 1 else (east, west)
        for x, length in ((-a+.16+lm*.5, .32-lm), (.60-rm*.5, 2*a-1.20-rm)):
            b(x, r+.06, 0, length, .12, 1.04, skirting)
            b(x, r+.06, 1.04, length, .12, HEAD-1.04, plaster)
        b(center, r+.06, 2.04, .88, .12, HEAD-2.04, plaster)
        b(center, r-.03, 2.04, 1.01, .062, .082, ASH)
        for dx in (-.455, .455):
            b(center+dx, r-.03, 0, .074, .062, 2.04, ASH)
        if self.rng.random() < .46:
            b(center, r+.072, 0, .87, .044, 2.032, '#865B43')
            b(center, r+.038, .22, .62, .026, .68, OAK)
            b(center, r+.038, 1.08, .62, .026, .73, '#B9B7A6')
            b(center+.32, r+.002, .958, .075, .09, .054, ALMOND)
        b(center+.60, r-.015, 1.105, .075, .03, .12, CERAMIC)

    def flask(self, x, y, z):
        self.drum(x, y, z, .078, .29, RUST)
        self.drum(x, y, z+.29, .062, .063, WHITE)
        self.box(x+.086, y, z+.10, .035, .038, .15, ALMOND)

    def chair(self, x, y, side):
        b = self.box
        b(x, y, .408, .42, .44, .054, OAK)
        for dx in (-.175, .175):
            for dy in (-.17, .17):
                b(x+dx, y+dy, 0, .043, .042, .408, WALNUT)
                if dx*side > 0:
                    b(x+dx, y+dy, .462, .043, .042, .398, WALNUT)
        b(x+side*.178, y, .684, .042, .298, .153, OAK)

    def dining(self):
        a, r, b = self.half, self.rear, self.box
        # 带玻璃门的餐边柜和瓷碗架。
        x = .49
        b(x, r-.26, 0, 1.47, .46, .93, OAK)
        b(x, r-.26, .93, 1.55, .50, .065, ALMOND)
        b(x, r-.14, 1.27, 1.42, .26, .70, WALNUT)
        for dx in (-.335,.335):
            b(x+dx, r-.277, 1.33, .61, .024, .565, CYAN)
            b(x+dx, r-.503, .08, .61, .028, .74, ALMOND)
        self.flask(.81, r-.26, .995)
        self.drum(.28, r-.21, .995, .124, .17, CERAMIC)
        b(.28, r-.21, 1.165, .16, .15, .04, ALMOND)
        y = .51*r
        b(-.04, y, .70, 1.15, .79, .07, self.cloth)
        for dx in (-.48, .48):
            for dy in (-.31, .31):
                b(-.04+dx, y+dy, 0, .06, .06, .70, WALNUT)
        for side in (-1,1):
            self.chair(-.04+.714*side, y, side)
            self.drum(-.04+side*.348, y, .77, .084, .06, CERAMIC)
        self.drum(-.04, y, .77, .167, .048, CYAN)
        self.drum(-.04, y, .818, .13, .021, OCHRE)
        if a > 1.66:
            self.calendar(a-.305, 1.36)
        # 老式方格桌布、竹筷和餐柜上的饼干盒。
        for i in range(7):
            dx = (i-3)*.16
            self.g.poly([self.p(dx+u-.04,y+v,.773) for u,v in
                         ((0,-.39),(.028,-.39),(.028,.39),(0,.39))], ALMOND)
        for i in range(5):
            dy = (i-2)*.16
            self.g.poly([self.p(u-.04,y+dy+v,.775) for u,v in
                         ((-.57,0),(.57,0),(.57,.018),(-.57,.018))], WHITE)
        for side in (-1,1):
            for gap in (0,.029):
                b(-.04+side*.34,y-.14-gap,.777,.221,.012,.011,WALNUT)
        for i,mat in enumerate((RUST, GREEN, ALMOND)):
            b(.12+i*.336,r-.16,1.97,.282,.235,.16,mat)
            b(.12+i*.336,r-.16,2.13,.292,.245,.021,PAPER)
        for i in range(4):
            self.back_panel(.29+i*.132,1.429,.091,.185,PAPER,.306)

    def fan(self, x, y, z):
        # 窗边的湖绿色老台扇，用同一圈索引画出护圈和叶片。
        b = self.box
        b(x, y, z, .268, .21, .047, GREEN)
        b(x, y+.036, z+.047, .057, .072, .245, ENAMEL)
        z += .357
        b(x, y+.042, z-.065, .122, .168, .135, GREEN)
        circles = []
        for radius, depth in ((.034,-.08),(.179,-.052),(.184,.031)):
            for i in range(12):
                a = tau*i/12
                circles.append(self.p(x+radius*cos(a),y+depth,z+radius*sin(a)))
        self.g.face3(circles, [(i,i+12,i+13,i+14) for i in (1,5,9)] +
                     [(i+12,12+(i+1)%12,24+(i+1)%12,i+24) for i in range(12)], GREEN)
        for i in range(6):
            a = tau*i/12
            self.g.poly([self.p(x+u*cos(a)-v*sin(a),y-.088,z+u*sin(a)+v*cos(a))
                         for u,v in ((-.18,-.004),(.18,-.004),(.18,.004),(-.18,.004))], IRON)
        self.g.poly(circles[:12], ALMOND)

    def clock(self, x, z):
        for y, radius, mat in ((.035,.226, WALNUT), (.049,.195, WHITE)):
            self.g.poly([self.p(x+radius*cos(tau*i/16),self.rear-y,z+radius*sin(tau*i/16))
                         for i in range(16)],mat)
        self.back_panel(x,z,.016,.15,DARK,.062)
        self.g.poly([self.p(x+u,self.rear-.068,z+v) for u,v in
                     ((0,0),(.018,.006),(.071,-.109),(.054,-.116))],DARK)

    def television(self, x, y):
        # 窗边看沙发方向，电视沿墙斜放。外壳、显像管、频道旋钮和天线使用同一局部轴。
        def q(u,v,z):
            return self.p(x+.6*u+.8*v, y-.8*u+.6*v, z)

        def housing(u,v,z,w,d,h,mat):
            vv = [q(u+dx*w/2,v+dy*d/2,zz)
                  for zz in (z,z+h) for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))]
            faces = ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
            if self.sign < 0:
                faces = tuple(f[::-1] for f in faces)
            self.g.face3(vv,faces,mat)

        housing(0,0,0,.84,.56,.62,OAK)
        housing(0,0,.62,.88,.59,.046,WALNUT)
        housing(0,-.278,.21,.714,.033,.32,ASH)
        housing(0,0,.666,.702,.50,.528,IRON)
        housing(-.053,-.248,.708,.52,.06,.421,DARK)
        housing(-.053,-.279,.728,.482,.045,.381,'#6E909B*0.28')
        for h in (.924,1.024):
            housing(.268,-.254,h,.072,.047,.071,ALMOND)
        for side in (-1,1):
            self.g.beam(q(0,.11,1.19), q(side*.21,.11,1.47), .012, IRON, 4)

    def sitting(self):
        a, r, b = self.half, self.rear, self.box
        # 侧坐的木扶手沙发，与斜置的电视留出小过道。
        x, y = -a+.57, r-2.21
        b(x, y, .106, .72, 1.83, .194, WALNUT)
        b(x-.23, y, .30, .20, 1.42, .63, self.cloth)
        for side in (-1,1):
            b(x+.03, y+side*.818, .30, .66, .18, .32, self.cloth)
            b(x+.117, y+side*.363, .30, .46, .71, .16, self.cloth)
            b(x+.022, y+side*.818, .62, .634, .143, .047, OAK)
            b(x, y+side*.72, 0, .54, .09, .106, WALNUT)
        b(x-.058, y+.35, .46, .10, .40, .33, ALMOND)
        self.picture(.25, 1.48)
        self.clock(1.07, 2.088)
        # 矮茶几和电视柜。
        b(-.04, y, .41, .54, .98, .06, ALMOND)
        b(-.04, y, .122, .408, .796, .043, ASH)
        for dy in (-.43, .43):
            b(-.04, y+dy, 0, .42, .064, .41, OAK)
        b(-.04, y+.18, .47, .229, .315, .055, RUST)
        b(-.04, y+.18, .525, .201, .277, .031, WHITE)
        self.drum(-.08, y-.27, .47, .046, .091, CERAMIC, 6)
        self.television(a-.711,r-.873)
        b(a-.47, 1.16, 0, .52, 1.20, .754, OAK)
        b(a-.47, 1.16, .754, .543, 1.235, .051, ALMOND)
        self.fan(a-.47, 1.179, .805)
        self.books(a-.58,.765,.805,4)
        # 红棕编织地毯，靠沙发上方挂三联旧画。
        for width,depth,hue,z in ((1.81,2.11,'#914C40',.007),(1.68,1.98,ALMOND,.011),
                                  (1.61,1.91,'#7A4842',.014)):
            self.g.poly([self.p(u*width,y+v*depth,z) for u,v in
                         ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],hue)
        for side in (-1,1):
            for i in range(7):
                yy=y+(i-3)*.245
                for size,z,hue in ((.098,.018,ALMOND),(.052,.021,CYAN)):
                    self.g.poly([self.p(.63*side+u*size,yy+v*size,z)
                                 for u,v in ((-1,0),(0,-1),(1,0),(0,1))],hue)
        for i,hue in enumerate((GREEN,'#7F9095',RUST)):
            yy=y+(i-1)*.482
            b(-a+.108,yy,1.37,.187,.413,.648,WALNUT)
            b(-a+.211,yy,1.406,.02,.361,.579,PAPER)
            b(-a+.227,yy,1.495,.012,.273,.387,hue)
            b(-a+.24,yy+.056,1.735,.014,.071,.073,ALMOND)
        # 老式录放机与暗绿色计数窗。
        def front(u,v,z):
            return self.p(a-.711+.6*u+.8*v,r-.873-.8*u+.6*v,z)
        for u,z,w,h,depth,col in ((-.276,.282,.553,.178,-.303,DARK),
                                   (-.215,.358,.209,.062,-.311,ASH),
                                   (.071,.373,.152,.031,-.313,ENAMEL)):
            self.g.poly([front(u+dx,depth,z+dz) for dx,dz in
                        ((0,0),(w,0),(w,h),(0,h))],col)

    def bed(self):
        a, r, b = self.half, self.rear, self.box
        # 木床、花布被面及叠好的毛巾被。
        x = a-.945
        y = r-1.18
        b(x, y, 0, 1.39, 2.05, .27, OAK)
        b(x, y+.971, .27, 1.39, .11, .61, WALNUT)
        b(x, y-.054, .27, 1.37, 1.94, .143, WHITE)
        for dx in (-.33,.33):
            b(x+dx, y+.627, .413, .594, .38, .106, PAPER)
        b(x, y-.293, .41, 1.39, 1.419, .117, self.cloth)
        b(x, y-.785, .526, 1.27, .319, .13, ALMOND)
        b(x, y-.556, .527, 1.39, .05, .012, WHITE)
        # 衣柜靠窗侧，另一侧可以看到窗台小桌上的书。
        x, y = -a+.55, 1.50
        b(x, y, 0, .68, 1.06, 2.01, OAK)
        for dy in (-.258,.258):
            b(x+.354, y+dy, .106, .036, .49, 1.849, ALMOND)
            b(x+.396, y+.33*dy, .85, .05, .033, .14, WALNUT)
        b(x, y-.548, 1.353, .416, .038, .38, PAPER)
        b(x, y-.572, 1.435, .31, .02, .234, self.cloth)
        b(-.01, .738, .72, 1.02, .47, .057, OAK)
        for dx in (-.43,.43):
            b(-.01+dx, .738, 0, .072, .43, .72, WALNUT)
        self.books(-.391, .70, .777, 4)
        self.calendar(.47, 1.41)
        # 床上菱纹被套和衣柜顶的旧行李箱。
        for i in range(5):
            for k in range(4):
                self.g.poly([self.p(a-.945+(i-2)*.252+u,r-1.25+(k-1.5)*.208+v,.532)
                             for u,v in ((-.085,0),(0,-.072),(.085,0),(0,.072))],
                            WHITE if (i+k)%2 else ALMOND)
        for level,mat in enumerate((WALNUT, GREEN)):
            b(x,y,2.01+level*.209,.567,.845,.207,mat)
            for dy in (-.289,.289):
                b(x,y+dy,2.01+level*.209,.58,.046,.209,ALMOND)
        for i in range(6):
            self.g.poly([self.p(-.53+u,r-1.32+(i-3)*.189+v,.009)
                         for u,v in ((-.265,0),(.265,0),(.265,.174),(-.265,.174))],
                        (RUST,PAPER,GREEN)[i%3])
        self.back_panel(1.035,1.57,.393,.32,ASH,.036)
        self.back_panel(1.035,1.60,.337,.26,PAPER,.041)
        self.back_panel(1.035,1.62,.286,.213,CYAN,.046)
        if self.rng.random() < .55:
            self.fan(.247, .798, .777)
        else:
            self.drum(.243,.719,.777,.094,.033, GREEN)
            self.g.beam(self.p(.243,.719,.81), self.p(.318,.719,1.114), .022, GREEN, 6)
            self.drum(.302,.719,1.104,.124,.09,ENAMEL)
            self.drum(.302,.719,1.092,.098,.012,BULB if self.on else WHITE)

    def kitchen(self):
        a, r, b = self.half, self.rear, self.box
        # 冰箱靠侧墙，搪瓷钢板柜分上、下两段，灶台避开过道门。
        x, y = -a+.53, 1.49
        b(x, y, 0, .682, .67, 1.722, ENAMEL)
        for z, h in ((.083, 1.127), (1.24, .45)):
            b(x, y-.367, z, .67, .064, h, WHITE)
            b(x+.227, y-.417, z+h-.115, .065, .036, .105, ASH)
        x = .512
        b(x, r-.374, .02, 1.576, .66, .78, GREEN)
        for dx in (-.522, 0, .522):
            b(x+dx, r-.73, .082, .481, .052, .65, ENAMEL)
            b(x+dx+.115, r-.772, .632, .129, .032, .031, IRON)
        b(x, r-.36, .80, 1.625, .706, .055, CERAMIC)
        b(x, r-.197, 1.635, 1.60, .35, .653, ENAMEL)
        for dx in (-.56, -.182):
            b(x+dx, r-.394, 1.675, .33, .044, .56, CYAN)
        b(x+.374, r-.268, 1.509, .76, .519, .126, ASH)
        b(x+.374, r-.325, 1.486, .613, .106, .023, TUBE)
        b(x+.374, r-.366, .854, .58, .46, .04, IRON)
        self.drum(x+.386, r-.349, .894, .165, .23, CERAMIC)
        self.drum(x+.386, r-.349, 1.124, .185, .033, ASH)
        b(x+.386, r-.349, 1.157, .067, .033, .04, DARK)
        self.flask(.032, r-.352, .855)
        # 近窗折叠桌与水盆。
        b(a-.49, 1.21, .72, .572, 1.17, .054, ALMOND)
        for dy in (-.48, .48):
            b(a-.49, 1.21+dy, 0, .405, .062, .723, WALNUT)
        self.drum(a-.49, 1.282, .774, .18, .114, CYAN)
        for i in range(3):
            b(a-.63+i*.14, .79, .774, .111, .126, .172, PAGES[i])
        # 搪瓷格砖、炒勺与调味瓶。连到右墙的洗菜台。
        self.back_panel(x,.856,1.61,.777,CERAMIC,.011)
        for k in range(8):
            self.back_panel(x-.616+k*.178,.856,.012,.774,CYAN,.015)
        for k in range(4):
            self.back_panel(x,.895+k*.184,1.606,.012,CYAN,.018)
        b(.116,r-.09,1.518,.658,.046,.043,ASH)
        for i,mat in enumerate((IRON,OAK,IRON)):
            xx=-.089+i*.183
            b(xx,r-.133,1.256,.024,.031,.281,mat)
            b(xx,r-.133,1.157,.094,.034,.105,mat)
        for i,mat in enumerate((GREEN, RUST, OCHRE)):
            b(.232+i*.131,r-.22,.855,.106,.119,.191,mat)
            b(.232+i*.131,r-.22,1.046,.066,.067,.054,WHITE)
        b(a-.45,2.566,0,.531,1.343,.787,ENAMEL)
        b(a-.45,2.566,.787,.556,1.391,.071,WHITE)
        b(a-.45,2.498,.858,.382,.619,.017,ASH)
        b(a-.45,2.498,.875,.329,.561,.009,CYAN)
        b(a-.261,2.925,.858,.047,.045,.349,IRON)
        b(a-.375,2.925,1.177,.244,.045,.037,IRON)
        b(a-.138,2.572,1.526,.181,1.278,.734,GREEN)
        for i in range(3):
            b(a-.248,2.16+i*.41,1.573,.041,.377,.627,ENAMEL)
        for k in range(6):
            self.g.poly([self.p(u,r-1.73+.115*k+v,.008) for u,v in
                         ((-.253,0),(.799,0),(.799,.11),(-.253,.11))],
                        ASH if k%2 else CYAN)


def open_floor(g, name, x, y, w, d, j, base, c, style, bays, pitch, cat):
    """替换一层实心板楼。沿用调用者的街区偏移，立面十字窗棂由原立面生成。"""
    original = g.cur
    y0 = y-d/2
    left = x-w/2
    width = pitch*(.91 if style == 1 else .71)
    jamb = (pitch-width)/2
    center = bays//2 if style == 2 and bays % 2 else None
    # 窗洞底 0.785，顶 2.355。窗棂、透光玻璃、布帘由外向内排列。
    bottom = SLAB+SILL
    top = SLAB+TOP
    b = g.box
    b((x, y0+WALL/2, base+bottom/2), (w, WALL, bottom), c)
    b((x, y0+WALL/2, base+(top+STEP)/2), (w, WALL, STEP-top), c)
    for i in range(bays+1):
        near = max(left, left+i*pitch-jamb)
        far = min(left+w, left+i*pitch+jamb)
        b(((near+far)/2, y0+WALL/2, base+(top+bottom)/2), (far-near, WALL, top-bottom), c)
    if center is not None:
        b((x, y0+WALL/2, base+(top+bottom)/2), (width, WALL, top-bottom), c)
    for side in (-1, 1):
        b((x+side*(w/2-WALL/2), y, base+STEP/2), (WALL, d-2*WALL, STEP), c)
    b((x, y+d/2-WALL/2, base+STEP/2), (w, WALL, STEP), c)
    b((x, y, base+SLAB/2), (w-2*WALL, d-2*WALL, SLAB), '#927D68')
    cap = STEP-SLAB-HEAD
    b((x, y, base+STEP-cap/2), (w-2*WALL, d-2*WALL, cap), '#C3B59F')

    seed = sum((i+1)*ord(s) for i, s in enumerate(name)) + j*113
    rng = Random(seed)
    plaster = rng.choice(PLASTER)
    paint = rng.choice(PAINT)
    rear = min(4.51, d-1.46)
    z = base+SLAB
    try:
        g.group('33 住宅内景', f'{name} · {j+1:02}层分户')
        # 南卧室、起居室和厨餐间面对内廊。进深足够时，背面再隔出北屋。
        north = rear+1.56
        if d > north+1.88:
            b((x, y0+north, z+HEAD/2), (w-.32, .11, HEAD), paint)
            for k in range(1, bays):
                if k % 2:
                    b((left+pitch*k, y0+(north+.055+d-WALL)/2, z+HEAD/2),
                      (.12, d-WALL-north-.055, HEAD), plaster)
            for k in range(0, bays, 2):
                b((left+pitch*(k+.5), y0+north-.087, z+1.022),
                  (.893, .064, 2.044), ASH)
        shift = seed % 4
        for i in range(1, bays):
            # 相邻的起居室与餐厅共用一道宽门洞，门楣沿用原分色墙。
            if (shift+i)%4 == 1 and center not in (i-1,i):
                low_y, high_y = 1.79, rear-.96
                spans = ((WALL,low_y), (high_y,rear))
                b((left+i*pitch, y0+(low_y+high_y)/2, z+2.41),
                  (.104, high_y-low_y, .5), plaster)
                b((left+i*pitch, y0+(low_y+high_y)/2, z+2.126),
                  (.139, high_y-low_y, .068), ASH)
            else:
                spans = ((WALL,rear),)
            for near, far in spans:
                for low, high, color in ((0,1.04,paint), (1.04,HEAD,plaster)):
                    b((left+i*pitch, y0+(near+far)/2, z+(low+high)/2),
                      (.104, far-near, high-low), color)

        # 住户的物件排布由楼名和层号确定，复拍同一户时保持相同。
        kinds = ('起居室', '饭厅', '卧室', '厨房')
        kits = (Room.sitting, Room.dining, Room.bed, Room.kitchen)
        for i in range(bays):
            if i == center:
                continue
            xx = left+pitch*(i+.5)
            code = (shift+i) % 4
            kind = kinds[code]
            g.group('33 住宅内景', f'{name} · {j+1:02}层{i+1:02}窗 · {kind}')
            mirror = (i+j)%2
            if kind == '起居室' and i+1 < bays and i+1 != center:
                mirror = False
            room = Room(g, xx, y0, z, pitch, rear, seed+i*11, mirror)
            state = rng.random()
            room.lamp(kind, rng.random() < .37)
            room.doorway(plaster, paint, WALL if i == 0 else 0, WALL if i == bays-1 else 0)
            # 框料和窗台压进立面，室内侧的窗帘独立挂在窗框后。
            for edge in (-1, 1):
                room.box(edge*(width/2-.028), .053, SILL+.046, .056, .133, TOP-SILL-.097, ASH)
            room.box(0, .084, TOP-.051, width, .153, .051, ASH)
            room.box(0, .084, SILL, width, .174, .046, '#A79882')
            g.glaze([room.p(s*(width/2-.034),.023,h)
                     for s,h in [(-1,SILL+.042),(1,SILL+.042),(1,TOP-.05),(-1,TOP-.05)]])
            if kind != '厨房' and (state < .71 or kind == '卧室'):
                room.curtain(width, state < .17 and i != 1)
            kits[code](room)
    finally:
        g.group(*original)
