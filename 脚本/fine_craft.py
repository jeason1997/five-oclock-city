"""可见近景的工艺与室内。各组按实际窗格、开间和街道标高装配。"""
from finekit import *
from fine_street import Face,wall,pale,cream,steel,dark,pink,rose,mint,teal,jade,alu,red,wine,ink,light,sign
from math import sin,cos,tau,pi,sqrt
from random import Random
from mathutils import Vector
from fine_bridge import tubez
rand=Random(1995)
nickel='#B1A894+m';nut='#71624D+m';rubber='#343737'; brass='#AE8F53+m'
def rod(f,a,b,r,c,n=10):beam(f.p(*a),f.p(*b),r,c,n)
def ring(f,x,v,z,r,t,mat):
    tube([f.p(x+cos(tau*i/40)*r,v,z+sin(tau*i/40)*r) for i in range(41)],t,mat,7)
def pin(f,x,v,z,r=.018):
    f.rod(x,v,z,x,v+r*.49,z,r,alu,10)
    f.rod(x,v+.32*r,z,x,v+.98*r,z,r*.764,nut,6)
def lathe(f,u,v,z,profile,c,n=24):
    vs=[f.p(u+r*cos(tau*j/n),v-r*sin(tau*j/n),z+h) for r,h in profile for j in range(n)]
    fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(profile)-1) for j in range(n)]
    mesh(vs,fs,c,True)
    mesh(vs[:n]+vs[-n:],[tuple(reversed(range(n))),tuple(range(n,n*2))],c)
def steelwork(f,u,z,w,h,n,op,frame,v):
    # 钢窗双道止口、内侧压条、外翻气窗、扳手、合页与雨沿。
    b=f.b
    x0=u-w/2
    for i in range(n):
        x=x0+(i+.5)*w/n
        sw=w/n-.053
        for s in (-1,1):
            b(x+s*(sw/2-.014),v+.038,z+h*.364,.019,.038,h*.216,alu)
            b(x,v+.028,z+h*.364+s*(.126*h-.033),sw,.04,.021,frame)
        if op==i:continue
        for s in (-1,1):
            xx=x+s*(sw/2-.009)
            b(xx,v+.037,z-.13*h,.022,.033,h*.709,frame)
            b(xx-s*.017,v+.017,z-.13*h,.011,.019,h*.699,rubber)
            b(x,v+.037,z-.13*h+s*(.37*h-.038),sw,.037,.026,frame)
            b(x,v+.018,z-.13*h+s*(.37*h-.058),sw-.057,.026,.012,rubber)
        if i==0 or i==n-1:
            s=1 if i==0 else -1
            for dz in (-.349,.128):
                xx=x-s*sw*.508
                f.rod(xx,v+.061,z+dz*h-.057,xx,v+.061,z+dz*h+.057,.019,nut)
                b(xx+s*.028,v+.061,z+dz*h,.062,.011,.075,frame)
            xx=x+s*sw*.446
            b(xx,v+.059,z-.2,.037,.02,.139,nut)
            f.rod(xx,v+.066,z-.191,xx,v+.124,z-.191,.013,nickel)
            f.rod(xx,v+.124,z-.191,xx-.043*s,v+.124,z-.313,.012,nickel)
    b(u,.043,z+h*.5+.063,w+.14,.135,.059,'#A2988A+s')
    b(u,.104,z+h*.5+.032,w+.171,.037,.028,steel)
def casement(f,x,v,z,a,sw,wh,s):
    # 开启扇随转角走的拉手、风钩与内圈。
    p=f.p(x,v,0); g=Face(p[0],p[1],f.a+a)
    for t in (-1,1):
        g.b(t*(sw*.5-.031),.018,z,.012,.031,wh-.076,alu)
        g.b(0,.018,z+t*(wh*.5-.031),sw-.063,.031,.013,alu)
    q=-s*(sw/2-.037)
    g.b(q,.039,z,.044,.026,.17,nut,.005)
    g.rod(q,.069,z,q+.039*s,.094,z-.141,.016,alu)
    beam(g.p(q,-.023,z-wh*.5+.048),f.p(x-s*sw*.21,-.183,z-wh*.5+.066),.011,steel)
def hinge(f,u,z):
    for dx in (-.414,.414):
        for dz in (-.219,.21):pin(f,u+dx,.515,z+dz,.013)
    for i in range(21):
        f.b(u-.312+i*.018,.538,z,.005,.012,.414,alu)
    f.b(u+.365,.518,z+.086,.149,.015,.049,'#405F65')
    for i in range(10):
        f.b(u+.495,.256,z-.162+i*.033,.027,.235,.014,dark)
    f.b(u,.282,z+.291,1.031,.477,.029,alu,.009)
    for s in (-1,1):
        x=u+s*.362
        for k in (-.655,-.398,-.111):
            pin(f,x,.048,z+k,.018)
        f.b(x,.307,z-.351,.027,.47,.019,nut)
    tube([f.p(u+x,v,z+h) for x,v,h in ((.43,.16,-.178),(.526,.229,-.312),(.62,.296,-.59),(.663,.198,-.72),(.663,.152,-.989),(.681,.116,-1.09),(.707,.081,-1.173))],.014,'#ADB19C',8)
def cloth(f,u,v,z,typ,c,short=False):
    # 摆幅、领口与下摆均在衣服局部坐标中生成。两面收边，用圆管吊架。
    w=(.222 if typ==0 else .128 if typ==1 else .239)
    h=(.68,.732,.928)[typ]
    a=-.26 if short else .17
    def pt(x,t,y=0):
        r=(sin(39*x+t*1.4)*.012+sin(62*x-2*t)*.007+.022*cos(7*t+x*6)+t*.022+y)
        return f.p(u+x*cos(a)-r*sin(a),v+r*cos(a)+x*sin(a),z-t*h+.009*sin(x*22+2*t))
    if typ<2:
        tube([f.p(u+x,v,z+d) for x,d in ((.031,.201),(.027,.233),(-.022,.23),(-.023,.184),(0,.146),(0,.123),(-.196,-.022),(.196,-.022),(.002,.123))],.0055,dark,6)
    vs=[];fs=[]
    for k in range(2):
        for i in range(25):
            t=i/24
            for j in range(31):
                q=j/15-1
                sx=w*(1+.044*t)
                if typ==0:sx+=.129*max(0,1-abs(t-.181)/.196)
                if typ==1:sx+=.066*min(1,t*4.03)
                h0=(.115*max(0,1-abs(q)*2)**.75 if typ==0 else .207*max(0,1-abs(q)*1.362)**.47) if typ<2 else 0
                vs.append(pt(sx*q,t+(1-t)*h0,(1-2*k)*(.018+.02*sin(pi*t))*(1-q*q)))
                if i and j:
                    p=len(vs)-1
                    fs.append((p-32,p-31,p,p-1))
    mesh(vs,fs,c,True)
    if typ==2:
        for j in range(1,16):
            tube([pt(w*(i/11-1)*(1+.044*j/16),j/16,.045) for i in range(23)],.0032,'#E7CBB3',5)
        for i in range(1,9):
            tube([pt(w*(i/4.5-1)*(1+.044*j/20),j/20,.045) for j in range(21)],.0038,'#DEC7BF',5)
        for dx in (-.167,.174):f.b(u+dx,v,z+.004,.019,.056,.1,brass,.004)
    elif typ==0:
        tube([pt(0,.12+.87*i/18,.044) for i in range(19)],.007,'#8499A4',6)
        for j in range(5):ball(pt(0,.215+.125*j,.049),.007,pale,8,5)
        for s in (-1,1):
            mesh([pt(x*s,t,.049) for x,t in ((0,.124),(.095,.009),(.124,.118),(.058,.169))],[(0,1,2,3)],'#D0D5D9')
def wash(f,u,z,w):
    f.rod(u-w*.5,.72,z,u+w*.5,.72,z,.018,nickel)
    for s in (-1,1):
        x=u+s*.47*w
        f.rod(x,0,z+.055,x,.769,z,.021,steel)
        f.rod(x,.086,z-.264,x,.637,z,.016,steel)
        f.b(x,.013,z-.098,.119,.037,.384,steel)
        pin(f,x,.04,z+.045)
    for i,(typ,co) in enumerate(((1,'#DDDAD0'),(0,'#ABBFC8'),(2,'#B9776A'))):
        cloth(f,u+(i-1)*w*.313,.714,z-(.209 if typ<2 else 0),typ,co,i==0)
def kettle(f,x,v,z,s=1):
    def turn(seq,c):lathe(f,x,v,z,[(s*r,s*h) for r,h in seq],c,36)
    turn([(.109,0),(.135,.018),(.153,.066),(.156,.126),(.149,.199),(.124,.23),(.105,.24),(.104,.254)],alu)
    turn([(.108,.252),(.111,.264),(.084,.275),(.032,.283)],nickel)
    turn([(.018,.28),(.029,.292),(.024,.318)],ink)
    tube([f.p(x+s*.17*cos(j*pi/25),v,z+s*(.18+.231*sin(j*pi/25))) for j in range(26)],.013*s,dark)
    tube([f.p(x+s*dx,v,z+s*dz) for dx,dz in ((.12,.067),(.171,.103),(.196,.156),(.221,.251),(.253,.266))],.028*s,nickel)
    for sgn in (-1,1):
        f.b(x+sgn*.16*s,v,z+.176*s,.044*s,.039*s,.064*s,steel,.006)
def jars(f,u,v,z,num):
    for j in range(num):
        x=u+.178*j
        h=rand.uniform(.16,.297)
        r=rand.uniform(.048,.078)
        c=rand.choice(('#DECEAF','#A3794B','#566251+g','#F0DFA9','#927355','#899679'))
        lathe(f,x,v,z,[(r-.004,0),(r,.012),(r,h-.047),(r*.77,h-.021),(r*.77,h)],c)
        lathe(f,x,v,z,[(r*.85,h),(r*.85,h+.023)],rand.choice([dark,red,alu]))
        f.b(x,v+r,z+h*.457,.068,.008,.051,cream)
def kitchen(f,u,z):
    f.b(u,-.713,z+.846,2.021,.792,.064,'#CFBCAE+t')
    for j in (-1,0,1):
        x=u+j*.666
        f.b(x,-.741,z+.394,.651,.642,.806,'#977B61+s')
        f.b(x,-.411,z+.405,.531,.048,.71,'#755E4A+s')
        f.b(x,-.372,z+.659,.198,.046,.021,alu)
    kettle(f,u-.559,-.546,z+.879,.947)
    jars(f,u+.333,-.491,z+.881,4)
    for i in range(7):
        lathe(f,u+.011,-.586,z+.882+i*.021,[(.056,0),(.093,.056),(.106,.067),(.098,.074),(.072,.048)],'#DFDAC6',24)
    f.rod(u-.871,-.703,z+2.18,u+.912,-.703,z+2.18,.014,dark)
    for k in range(4):
        x=u+.282+.163*k
        f.rod(x,-.705,z+2.18,x,-.704,z+1.9,.009,alu)
        ball(f.p(x,-.704,z+1.886),(.057,.038,.067),alu,16,10)
def bench(f,u,z):
    for k in range(3):
        x=u+(k-1)*.598
        f.b(x,-.98,z+.472,.566,.53,.085,'#C09D73+s',.027)
        f.b(x,-1.209,z+.769,.566,.066,.476,'#A2835A+s',.026)
        for s in (-1,1):
            f.b(x+s*.17,-.973,z+.234,.032,.412,.446,jade,.015)
            f.b(x+s*.17,-1.185,z+.636,.034,.034,.36,jade)
def register(f,u,z):
    f.b(u,-1.688,z+.896,1.861,.738,.118,'#85674C+s')
    f.b(u,-1.866,z+.427,1.78,.315,.854,'#AC9071+s')
    f.b(u,-1.395,z+.445,1.78,.067,.838,mint)
    for j in (-.526,.3):
        for k in range(5):f.b(u+j,-1.555,z+.981+.021*k,.248,.323,.017,rand.choice([cream,teal,alu,red]))
    f.b(u-.054,-1.54,z+1.022,.271,.247,.131,rubber,.027)
    lathe(f,u-.054,-1.521,z+1.079,[(.077,0),(.091,.021),(.087,.027)],nickel)
    f.rod(u-.181,-1.662,z+1.126,u+.071,-1.659,z+1.126,.033,ink)
    for s in (-1,1):
        ball(f.p(u-.054+.137*s,-1.656,z+1.117),(.044,.051,.048),ink)
def servicebox(f,u,z):
    f.b(u,.161,z,.681,.244,.879,'#88857B+m',.018)
    f.b(u,.3,z,.578,.047,.803,'#C5BDAC+s',.014)
    for dx in (-.207,.207):
        for dz in (-.313,.313):pin(f,u+dx,.338,z+dz)
    for j in range(5):f.b(u,.343,z-.218+j*.041,.354,.029,.017,steel)
    f.b(u,.346,z+.151,.25,.023,.117,ink,.008)
    for i in range(4):f.b(u-.071+i*.045,.36,z+.151,.025,.009,.057,cream)
    for k in range(4):
        x=u-.176+k*.102
        f.rod(x,.17,z-.48,x,.17,z-.389,.032,alu)
        tube([f.p(x+dx,v,z+dz) for dx,v,dz in ((0,.17,-.446),(0,.17,-.81-k*.075),(.046,.156,-.912-k*.075),(.16,.145,-.96-k*.075),(.831,.143,-.96-k*.075),(.931,.14,-.849-k*.075),(.931,-.113,-.774-k*.075))],.017,ink)
def eaves(f,u,z,w,d,col):
    # 下翻滴水挑檐，折板端缝、骑缝条、灯架和承重肋。
    f.b(u,d/2,z,w,d,.181,col,.023)
    for j in range(round(w/.316)+1):
        x=u+(j/round(w/.316)-.5)*w
        f.b(x,d/2,z+.094,.016,d,.039,alu)
        f.b(x,d,z-.062,.018,.019,.282,dark)
    for h in (-.174,.098):f.b(u,d+.014,z+h,w+.059,.057,.043,nickel)
    f.b(u,d-.016,z-.047,w,.058,.241,col)
    for s in (-1,1):
        x=u+s*w*.415
        f.rod(x,d-.043,z+.111,x,.094,z+.764,.021,steel)
        f.b(x,.03,z+.764,.121,.079,.203,nut)
        pin(f,x,.061,z+.786)
        f.b(x,d*.5,z-.112,.064,d,.091,steel)
    f.b(u,.758,z-.159,1.516,.217,.086,alu,.014)
    for t in (.682,.818):f.rod(u-.689,t,z-.207,u+.689,t,z-.207,.025,'#FFF5CA*6',18)


def poster(f,x,z,w,h,title,mat=teal,v=.075):
    f.b(x,v,z,w,.061,h,mat,.009)
    f.b(x,v+.038,z,w-.066,.029,h-.069,'#E4D8C1')
    for s in (-1,1):
        f.b(x+s*(w/2-.012),v+.047,z,.031,.062,h,alu)
        f.b(x,v+.049,z+s*(h/2-.012),w,.064,.032,alu)
    label(title,f.p(x,v+.071,z+h*.326),min(w*.676/len(title),h*.147),red,font='song',depth=.004,angle=f.a)
    for j in range(10):
        k=rand.uniform(.416,.787)*w
        f.b(x-w*.381+k*.5,v+.057,z+h*(.18-j*.0521),k,.007,.009,'#675744')
    f.b(x,v+.06,z-h*.376,.764*w,.006,.015,red)
def clinic():
    group('04 · 人民医院','外科候诊室与钢窗')
    f=Face(47,-13.5)
    for i in (0,3):
        z=i*3
        eaves(f,0,z+2.849,3.736,1.46,teal)
        for a in (-1,1):
            x=a*1.381
            f.b(x,.005,z+1.344,.132,.252,2.71,'#D1C6B1+t')
            f.b(x,.096,z+.216,.181,.188,.437,'#7B776D+s')
            for h in (.317,.524,2.338,2.567): f.b(x,.134,z+h,.148,.039,.034,alu)
            f.b(x*.502,.005,z+.357,.876,.021,.356,'#886048+s',.012)
            f.b(x*.502,.023,z+.342,.822,.026,.283,'#694935+s',.01)
            for k in (.296,.414,.529,1.993,2.149,2.289):pin(f,x*.875,.007,z+k)
            f.b(a*.437,.011,z+1.41,.164,.027,.261,'#DDD9C1',.008)
            label('推',f.p(a*.437,.034,z+1.411),.119,wine,font='song',depth=.008)
            f.rod(a*.6,.016,z+.648,a*.6,.016,z+.98,.01,alu)
        f.b(0,.011,z+2.418,.981,.035,.276,'#215C5D',.014)
        label('门  诊' if i==0 else '外  科',f.p(0,.037,z+2.431),.18,cream,font='song',depth=.008)
        f.b(0,-3.15,z+1.345,4.31,.168,2.749,'#CFCAAA+s')
        f.b(0,-3.048,z+.682,4.31,.032,1.312,'#71938A+t')
        register(f,-.28,z)
        poster(f,-1.872,z+1.505,.612,.938,'门诊时间',v=.085)
        poster(f,1.78,z+1.542,.425,.786,'就诊须知',v=.09)
        poster(f,0,z+1.795,1.226,.84,'挂号收费',v=-3.036)
        for k in range(8):
            f.b(0,.111+k*.092,z+.011,2.51,.017,.009,nut)
        for dx in (-.56,0,.56):
            f.b(dx,-1.123,z+2.623,.032,.038,.691,alu)
        f.b(0,-1.128,z+2.278,1.555,.072,.378,teal,.014)
        label('挂 号 处',f.p(0,-1.069,z+2.267),.22,cream,font='kai',depth=.007)
    for k in (-1,1):bench(f,k*3.665,9)
    for x,z in ((3.617,12),(-3.65,18),(.0,15)):
        f.b(x,-.634,z+.913,2.247,.554,.048,alu)
        f.b(x,-.71,z+.447,2.179,.395,.894,'#948770+s')
        for j in range(7):
            f.b(x-.95+j*.321,-.407,z+.49,.306,.107,.819,'#C3C4AB')
            f.b(x-.95+j*.321,-.34,z+.729,.128,.026,.026,nickel)
        jars(f,x-.334,-.521,z+.951,7)
        for i in range(5):
            f.b(x-.75,-.62,z+.979+.043*i,.242,.286,.043,'#AC8E61')
    f.pipe(5.172,.29,23.897)
    for k in (1,2,4,5,6):
        x=-3.66 if k%2 else 3.669
        f.b(x,-.31,3*k+2.684,2.341,.06,.058,alu)
        for i in range(5):f.b(x-.89+i*.445,-.328,3*k+2.508,.018,.038,.277,nut)
    for x in (-4.97,-4.11,-2.78,-2.01,.22,1.316,2.841,4.132,5.021):
        f.b(x,.973,21.876,.012,.012,1.78,'#958B77')
    # 屋面招牌与立柱相接的双层角钢、背拉和落水斗。
    for z in (17.426,18.984):
        for x in (46.722,48.394,50.95):
            bar((x,-13.485,z),(x,-14.679,z),.083,.124,steel)
            bar((x,-13.47,z-.427),(x,-14.531,z),.061,.067,steel)
    for z in (7.22,13.289):servicebox(f,5.113,z)
    group('04 · 人民医院','急诊灯箱与住院楼窗下格栅')
    f=Face(49,-14.735)
    for h in (17.178,19.241):
        f.b(0,.112,h,5.483,.34,.068,nut,.008)
        for j in range(31):
            x=-2.553+j*.17
            f.b(x,.278,h,.063,.013,.04,alu)
    f=Face(43,2)
    for j in range(8,15):
        z=j*2.85
        for k in range(6):
            x=(k-2.5)*3.5
            if (k+3*j)%5==0:
                for i in range(10):
                    f.b(x,-.326,z+2.567-.055*i,2.676,.042,.027,'#BFB293')
                for s in (-1,1):f.rod(x+.91*s,-.34,z+1.991,x+.91*s,-.34,z+2.569,.006,steel)
            if (k+j*4)%7==0:
                f.b(x,-.945,z+.766,1.14,.482,.073,'#C1C1A8')
                f.b(x,-.968,z+.385,1.066,.426,.748,'#859490')
                jars(f,x-.295,-.923,z+.803,4)
    for i in range(7):
        x=(i-3)*3.5
        f.b(x,.124,34.4,.191,.287,22.393,wall,.018)
        for j in range(9,16):
            f.b(x,.257,j*2.85+.133,.209,.046,.049,nickel)
def families():
    group('05 · 两翼建筑','西梯 · 天线箱与木格窗')
    f=Face(-26.4,-10,pi/2)
    for x,z in ((-2.825,28.516),(-.205,29.046),(2.863,36.18)):
        servicebox(f,x,z)
    f.pipe(-3.122,27.324,43.824)
    for x,j in ((-4.5,0),(-1.5,2),(1.5,4),(1.5,0)):
        kitchen(f,x,27.32+j*2.751)
    for u,i in ((-1.5,3),(1.5,1),(-4.5,2)):
        f.cage(u,28.89+2.751*i,2.082,1.764,.362)
        f.awning(u,30.015+2.751*i,2.365,.588)
    f=Face(-16,-19.8,pi/2)
    f.pipe(-1.519,.091,19.84)
    f.pipe(4.209,.104,19.881)
    for i in (2,4):f.awning(-2.993,2.805+i*2.85,2.212)
    f.cage(2.969,10.146,2.02,1.774,.562)
    poster(f,-1.172,15.804,.548,.848,'本月特价',v=-.391)
    f=Face(-17.795,-15.057)
    kitchen(f,.802,20.087)
    for j in range(3):
        f.b(-1.249,-.591,20.512+j*.521,1.653,.317,.047,dark)
        for i in range(22):
            f.b(-1.995+.069*i,-.598,20.647+j*.521,.062,.147,.237,rand.choice([alu,red,jade,cream,steel,ink]))
    group('05 · 两翼建筑','竹棚 · 外挑灶间与晒台')
    f=Face(13.6,-18)
    f.pipe(-1.479,11.763,31.377)
    for z in (11.91,20.318,29.039):
        for u in (-4.878,-1.592):
            f.rod(u,.043,z,u,1.124,z,.043,steel)
            for h in (-.109,.102):pin(f,u,.106,z+h)
    for u,i in ((-3.6,6),(-3.6,8),(0,7)):kitchen(f,u,2.85*i)
    f.cage(-3.601,19.127,2.486,1.885,.765)
    eaves(f,-3.6,16.929,2.613,.875,'#68817B+m')
    for z in (17.026,19.82,22.728,25.55,28.418,31.297):
        for x in (-5.021,-3.609,-2.163):
            if x>-2.5 and z in (17.026,19.82,22.728):continue
            f.b(x,.073,z,.144,.159,.117,steel)
        if z not in (17.026,19.82,22.728):f.b(-3.6,.074,z,3.465,.152,.056,pale)
    # 竹棚外沿手绑的八字与横向扣件。
    for i in range(5):
        x=8.58+i*1.457
        for k in range(10):
            z=12.139+1.968*k
            for j in range(-1,2):
                tube([(x+.129*cos(tau*l/16),-19.198+.126*sin(tau*l/16),z+j*.021+.023*sin(tau*l/16)) for l in range(17)],.009,'#AC8656',5)
            for v in (.508,1.105,1.585):
                tubez(x+.01,-19.144,z+v,.021,.065,'#806444',9)
    for i in range(4):
        x=8.798+i*1.451
        z=17.852+i*.209
        beam((x,-19.238,z),(x,-19.237,z+.237),.076,'#9D784A',10)
    f=Face(8.2,-10,-pi/2)
    for u,i in ((3.2,6),(6.4,9),(0,7),(-3.2,5)):
        kitchen(f,u,2.85*i)
    for i in (5,7,8,9):
        u=6.4 if i%2 else 3.2
        f.b(u,.492,2.85*i+.854,2.53,1.017,.129,pink,.016)
        f.b(u,.911,2.85*i+1.122,2.54,.163,.603,pink,.013)
        for s in (-1,1):
            x=u+1.209*s
            f.b(x,.491,2.85*i+1.151,.119,.814,.626,pink)
        f.cage(u,2.85*i+1.919,2.379,.971,.923)
        f.awning(u,2.85*i+2.656,2.701,1.099)
    # 圆角凸窗的栏杆弯头、细立杆、波浪帘、桌扇、电源线。
    group('05 · 两翼建筑','半圆阳台 · 铜窗与帘轨')
    for i in range(7):
        z=11.5+2.85*i
        for j in range(21):
            a=pi*(j+.5)/21
            x=17-1.821*cos(a);y=-18-1.821*sin(a)
            tubez(x,y,z+.39,.61,.012,steel)
            if not j%2:tubez(x,y,z+.365,.061,.038,alu)
        for h in (.237,2.639,2.82):
            tube([(17-1.947*cos(pi*j/72),-18-1.947*sin(pi*j/72),z+h) for j in range(73)],.022,alu)
        if i in (1,3):continue
        for k in (0,1):
            vs=[];fs=[]
            for j in range(54):
                a=(pi if k else 0)+(1-2*k)*(.052+j*.0213)
                r=1.319+.043*sin(2.35*j)
                vs.extend([(17-r*cos(a),-18-r*sin(a),z+b) for b in (.39+.016*cos(j),2.605)])
                if j:fs.append((2*j-2,2*j-1,2*j+1,2*j))
            mesh(vs,fs,rand.choice(['#D3BBA3','#A5AD9B','#AE9687']),True)
        if i==2:
            f=Face(17,-18)
            f.b(0,.877,z+.651,1.192,.558,.08,steel)
            kettle(f,-.27,.892,z+.7)
            jars(f,.011,.948,z+.694,3)
def yards():
    group('06C · 东站及旧剧场后街','后座飞楼 · 高窗改造')
    # 第八版转换层中心筒的表面安装高侧窗与排风装置，不动其斜撑和挑梁。
    f=Face(4.7,13.95)
    f.b(0,.087,40.707,4.391,.174,3.766,'#A39887+s')
    f.b(0,.19,41.001,4.168,.087,2.458,'#344449')
    f.window(0,41,4.084,2.334,front=.306)
    f.ac(-.536,39.395)
    for k in range(3):
        f=Face(4.7,11.95)
        for j in range(3):
            x=(j-1)*3.598
            f.b(x,.512,46.14+3.46*k,2.867,.154,1.927,'#38484A')
            f.window(x,46.14+3.46*k,2.813,1.841,front=.616)
        f.b(0,.534,44.566+3.46*k,10.98,.534,.329,mint)
        f.b(0,.742,44.78+3.46*k,11.17,.249,.153,wall)
    f=Face(4.5,12.1)
    f.pipe(-.463,0,37)
    f.pipe(3.918,.14,36.981)
    for i in range(5,12):
        z0=2.85*i
        for x in (-3.335,0,3.335):
            if (i+round(x))%5==0:
                kitchen(f,x,z0)
            elif (i-int(x))%4==0:
                f.cage(x,z0+1.626,2.177,1.793,.369)
            if x==0 and i==7:wash(f,x,z0+2.431,2.251)
    # 一组修理间转角气窗和贴墙设备
    f.cage(-3.335,24.387,2.328,1.836,.442)
    for x in (-3.34,3.337):f.awning(x,30.831,2.522,.754)
def decorate():
    clinic()
    families()
    yards()
