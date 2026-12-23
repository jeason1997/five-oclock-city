"""三角地临街的穿花水泥墙、顶层录像厅值班亭和老宿舍钢窗。
本模块仅生成独立增补件，所有坐标均沿用原有米制空间。
"""
from math import sin,cos,tau,pi
from random import Random
from finekit import group,box,block,bar,beam,tube,extrude,mesh,ball,label

wall='#C6BBA9+s'
stone='#B6AB99+s'
lime='#D9CDB7+s'
grit='#968B7A+s'
teal='#39645E+m'
jade='#456C64+s'
green='#3D635E+t'
rust='#844B37+m'
red='#8A4231+s'
dark='#463B35+m'
buff='#BBA687+m'
trim='#C3B59A+m'
wood='#926E4E+s'
ink='#302F2C'
zinc='#778484+m'
glass=['#4B6F69+g','#57736F+g','#57766C+g','#4A6464+g']
cat='06F · 三角地楼顶与西翼窗景'

def part(n):
    group(cat,'西街 · '+n)

def relief():
    # 花墙沿屋顶内院纵向布置。东侧仍留出一条有栏杆的走道。
    part('四瓣水泥透孔砖')
    x=-18.438
    a=-21.402
    w=.476
    b=a+6*w
    h=20.543
    rnd=Random(761)
    x0=x-.086
    x1=x+.086
    block(x-.111,x+.111,a-.144,b+.124,20.014,h-.066,stone,.012)
    block(x-.128,x+.128,a-.146,b+.139,h-.085,h,wall,.008)
    for i in range(7):
        y=a+i*w
        box((x,y,h+2*w),(.19,.033,w*4+.012),wall,.004)
    for i in range(5):
        z=h+i*w
        box((x+.001,(a+b)/2,z),(.188,b-a,.032),wall,.003)
    # 每砖四枚角花、四个瓣尖与一个中心圈。缝隙里能看见屋脊和后楼。
    for i in range(6):
        for j in range(4):
            y=a+(i+.5)*w
            z=h+(j+.5)*w
            c=rnd.choice([stone,wall,wall,lime])
            def leaf(u,v):
                return (x1,y+u,z+v)
            for k in range(4):
                t=k*pi/2
                def p(u,v):
                    return leaf(u*cos(t)-v*sin(t),v*cos(t)+u*sin(t))
                # 用两条相切弧围合角部，中心保留小圆孔。
                path=[p(.224,.224),p(.159,.224)]
                path.extend(p(.046+.113*(1-sin(m*pi/24)),.052+.172*cos(m*pi/24)) for m in range(1,13))
                path.extend([p(.034,.036),p(.052,.046)])
                path.extend(p(.052+.172*sin(m*pi/24),.046+.113*(1-cos(m*pi/24))) for m in range(1,13))
                extrude(path,(-.172,0,0),c,.003)
                path=[p(.224,.061),p(.214,.056),p(.176,.021),p(.168,0),p(.176,-.021),p(.214,-.056),p(.224,-.061)]
                extrude(path,(-.172,0,0),c,.002)
            vs=[]
            for xx in (x0+.002,x1-.002):
                for r in (.031,.059):
                    vs.extend((xx,y+r*cos(tau*k/20),z+r*sin(tau*k/20)) for k in range(20))
            faces=[]
            for k in range(20):
                l=(k+1)%20
                faces.extend([(k,k+40,l+40,l),(k+20,l+20,l+60,k+60),
                              (k,l,l+20,k+20),(k+40,k+60,l+60,l+40)])
            mesh(vs,faces,c)
    part('花墙柱脚、压顶和屋面收边')
    for y in (a-.108,b+.101):
        box((x,y,21.212),(.278,.206,2.407),wall,.011)
        box((x,y,20.159),(.326,.256,.293),grit,.016)
        for z in (20.297,22.334):
            box((x,y,z),(.292,.237,.064),lime,.006)
    for i in range(3):
        y=a-.248+(i+.5)*(b-a+.496)/3
        box((x,y,22.517),(.392,(b-a+.496)/3-.01,.128),lime,.011)
        box((x+.144,y,22.444),(.059,(b-a+.49)/3-.017,.033),grit,.004)
    # 沿屋面矮墙的红色铁栏。局部替换式补焊片仍可辨。
    block(-23.638,x-.055,a-.215,a-.024,20.011,20.187,wall,.008)
    for i in range(7):
        xx=-23.511+i*.818
        box((xx,a-.117,20.197),(.143,.147,.032),dark,.005)
        box((xx,a-.117,20.804),(.051,.056,1.239),rust,.007)
        for k in (-1,1):
            beam((xx+.044*k,a-.164,20.209),(xx+.044*k,a-.164,20.237),.014,buff,6)
    for z,r in ((20.516,.027),(21.013,.025),(21.398,.043)):
        beam((-23.611,a-.117,z),(x-.044,a-.117,z),r,rust,14)
    for j in range(12):
        xx=-23.496+(j+.5)*.407
        box((xx,a-.13,20.771),(.019,.031,.534),red,.003)
    # 把原栏杆预埋板之间的缺栏段补上窄护脚。
    for j in range(7):
        yy=-23.514+1.074*j
        box((-16.134,yy+.498,20.127),(.106,1.058,.226),grit,.007)
        if j in (1,3,5):
            box((-16.116,yy+.748,20.123),(.144,.316,.233),wall,.008)
    for j in range(10):
        y=-23.796+j*.807
        box((-16.125,y,20.643),(.042,.042,1.218),rust,.006)
        box((-16.125,y,20.241),(.123,.136,.037),dark,.008)
    for z in (20.672,21.254):
        beam((-16.125,-23.82,z),(-16.125,-23.53,z),.028,rust)
    for j in range(8):
        x0=-23.719+j*.936
        box((x0,-23.902,20.636),(.036,.057,1.228),red,.005)
    beam((-23.838,-23.913,21.251),(-16.125,-23.913,21.251),.036,rust,16)
    for i in range(10):
        y=-23.882+.807*i
        box((-15.941,y+.393,19.941),(.087,.771,.177),wall,.005)
        for dy in (.094,.681):
            beam((-15.903,y+dy,19.935),(-15.889,y+dy,19.935),.022,grit,10)

def exhaust(x,y,z):
    """放映亭东窗上的排风扇，出风口穿透窗扇。"""
    def disk(u,r,c,n=32):
        beam((x+u,y,z),(x+u+.022,y,z),r,c,n)
    for s in (-1,1):
        box((x,y+s*.268,z),(.164,.052,.581),trim,.009)
        box((x,y,z+s*.267),(.154,.527,.054),trim,.009)
        for t in (-1,1):
            beam((x+.076,y+s*.266,z+t*.26),(x+.101,y+s*.266,z+t*.26),.011,dark,6)
    for a in range(4):
        theta=pi*a/2
        def p(u,v):return (x+.063,y+u*cos(theta)-v*sin(theta),z+v*cos(theta)+u*sin(theta))
        path=[p(.245,.245),p(.245,0)]+[p(.234*cos(i*pi/32),.234*sin(i*pi/32)) for i in range(17)]+[p(0,.245)]
        extrude(path,(-.122,0,0),buff,.004)
    disk(-.111,.102,ink);disk(.021,.071,buff);disk(.042,.046,dark)
    beam((x-.112,y,z),(x+.066,y,z),.028,dark)
    for s in (-1,1):
        bar((x-.101,y-.266,z+s*.253),(x-.101,y+.266,z-s*.253),.022,.016,dark)
        for t in (-1,1):
            bar((x-.102,y+s*.266,z+t*.253),(x-.069,y+s*.266,z+t*.253),.028,.031,trim)
    for i in range(5):
        t=tau*i/5+.26
        def blade(u,v):return (x+.019,y+u*cos(t)-v*sin(t),z+v*cos(t)+u*sin(t))
        path=[blade(u,v) for u,v in ((.029,.021),(.083,.051),(.163,.063),(.192,.046),(.207,-.012),(.19,-.074),(.168,-.091),(.112,-.041),(.04,-.022))]
        extrude(path,(-.027,0,0),lime,.005)
    for r in (.053,.127,.185,.234):
        tube([(x+.082,y+r*cos(i*tau/44),z+r*sin(i*tau/44)) for i in range(45)],.006 if r<.2 else .013,buff)
    for j in range(8):
        t=j*pi/4
        beam((x+.087,y+.033*cos(t),z+.033*sin(t)),(x+.087,y+.251*cos(t),z+.251*sin(t)),.005,dark)

def booth():
    part('录像厅外的退票亭 · 基座和钢窗')
    x0,x1=-18.565,-16.432
    y0,y1=-18.388,-15.949
    xc=(x0+x1)/2;yc=(y0+y1)/2
    z0=20.025;lo=20.757;hi=22.463
    box((xc,yc,20.069),(x1-x0+.157,y1-y0+.149,.111),grit,.009)
    # 先砌浅绿色墙裙，西向空出完整的钢门。
    block(x0,x1,y0-.035,y0+.094,z0,lo,green,.007)
    block(x1-.115,x1+.034,y0,y1,z0,lo,green,.007)
    block(x0,x1,y1-.075,y1+.032,z0,hi,jade,.008)
    block(x0-.039,x0+.106,y0,y0+1.453,z0,hi,jade,.008)
    for y in (y0,y1):
        for x in (x0,x1):
            box((x,y,21.354),(.106,.106,2.62),teal,.009)
            box((x,y,20.217),(.136,.139,.308),dark,.012)
    for z in (lo,22.104,hi):
        box((xc,y0,z),(x1-x0,.11,.072),trim,.004)
        box((x1,yc,z),(.11,y1-y0,.072),trim,.004)
    # 正面四个玻璃分格和背面可开启的老式木门。
    w=(x1-x0)/4
    for j in range(4):
        x=x0+(j+.5)*w
        for a,b in ((lo,22.104),(22.104,hi)):
            box((x,y0+.012,(a+b)/2),(w-.026,.011,b-a-.047),glass[j])
        if j:
            box((x-w/2,y0,(hi+lo)/2),(.052,.113,hi-lo),trim,.005)
        box((x,y0-.055,20.475),(w-.045,.049,.419),jade,.005)
    box((x0,y1-.519,21.255),(.101,.912,2.246),wood,.006)
    for i in range(6):
        box((x0-.061,y1-.892+i*.145,21.013),(.039,.133,1.561),jade,.005)
    box((x0-.057,y1-.519,22.02),(.042,.721,.441),glass[1])
    beam((x0-.044,y1-.874,21.084),(x0-.122,y1-.874,21.084),.029,buff)
    ball((x0-.136,y1-.874,21.084),.05,trim)
    w=(y1-y0)/3
    for j in range(3):
        y=y0+(j+.5)*w
        if j:
            box((x1,y-w/2,21.61),(.132,.049,1.708),trim,.004)
            box((x1+.016,y-w/2,20.465),(.095,.041,.504),teal,.003)
        box((x1-.007,y,22.279),(.012,w-.051,.306),glass[j+1])
        box((x1+.016,y,20.476),(.064,w-.097,.471),jade,.005)
        if j==2:
            z=21.219
            for d in (-1,1):
                box((x1,y+d*.324,z),(.064,w/2-.283,.601),teal,.004)
                box((x1,y,z+d*.311),(.109,w,.05),trim,.004)
            for a,b in ((lo+.04,z-.336),(z+.336,22.083)):
                box((x1,y,(a+b)*.5),(.011,w-.049,b-a),glass[1])
            exhaust(x1+.035,y,z)
        else:
            box((x1-.013,y,21.429),(.014,w-.056,1.311),glass[j])
            box((x1+.025,y,21.899),(.101,w-.047,.034),teal,.003)
            for h in (21.146,21.262):
                beam((x1+.044,y-.316,h),(x1+.116,y-.316,h),.012,buff)
            beam((x1+.112,y-.316,21.132),(x1+.112,y-.316,21.282),.017,buff)
    part('退票亭 · 冲压铁皮和卷缘')
    box((xc,yc,22.497),(2.346,2.574,.072),teal,.011)
    for i in range(4):
        y=y0+.083+i*.731
        box((xc,y,22.548),(2.48,.056,.064),dark,.005)
    low=-18.603;high=-15.836
    # 避开原雨披和西杆，卷边末端不侵入检修位。
    for j in range(3):
        x=-18.774+j*.853
        section=[(x+k*.853/58,low,22.607+.029*cos(k*tau/9.666666)) for k in range(59)]
        extrude(section+[(u,v,w-.012) for u,v,w in section[::-1]],(0,high-low,0),zinc)
        for y in (y0+.083,y0+1.545,y0+2.276):
            for dx in (.143,.426,.712):
                beam((x+dx,y,22.577),(x+dx,y,22.655),.018,buff,6)
    for y in (low,high):
        box((xc,y,22.534),(2.574,.056,.124),teal,.007)
    for x in (-18.775,-16.208):
        box((x,yc,22.537),(.053,2.786,.098),trim,.005)
    part('退票亭 · 磁带架与售票小窗')
    box((-17.127,-17.31,20.931),(.527,1.739,.071),wood,.014)
    for y in (-18.043,-16.564):
        box((-17.127,y,20.52),(.417,.07,.801),wood,.008)
    box((-18.267,-17.661,21.185),(.242,1.236,2.065),dark,.019)
    rnd=Random(52)
    for k in range(4):
        h=20.561+k*.387
        box((-18.057,-17.661,h),(.317,1.266,.032),wood)
        for j in range(16):
            y=-18.203+j*.072
            box((-17.975,y,h+.147),(.145,.068,.258),rnd.choice([ink,red,stone,teal,rust]),.004)
            box((-17.895,y,h+.179),(.011,.056,.076),lime)
    for k in range(4):
        box((-17.081,-17.57,20.986+k*.04),(.344,.214,.038),[lime,stone,red,wall][k],.006)
    box((-17.386,-17.031,22.296),(.135,1.376,.09),trim,.014)
    beam((-17.386,-17.681,22.225),(-17.386,-16.387,22.225),.028,'#FFF3CF*2.3',16)
    for y in (-17.678,-16.392):
        box((-17.386,y,22.361),(.049,.052,.281),dark)
    box((x1+.062,y0+.832,20.457),(.043,1.034,.247),teal,.009)
    label('录像带出租',(x1+.088,y0+.832,20.457),.149,lime,angle=pi/2,font='kai',depth=.012)


def corner_balcony():
    """正街东楼四层转角，保留原来的内钢窗，外包轻型钢框玻璃廊。"""
    part('东楼 · 转角绿玻璃外廊')
    # 上跨公寓的斜梁中心由 (-27.75,-14.52) 向东南伸出。
    # 把西南角切成斜面，托梁沿上一层雨披两侧走，避免穿过旧防盗笼。
    xl,xr=-24.866,-24.181
    yf,yb=-17.813,-13.319
    z=35.756
    corner=(-26.121,-15.793)
    anchor=(-26.403,-15.569)
    outline=[corner,(xl,yf),(xr,yf),(xr,yb),(-26.417,yb),anchor]
    for h,d,c in ((-.02,.135,stone),(.109,.033,grit),(2.63,.11,teal),(2.739,.052,zinc)):
        extrude([(x,y,z+h) for x,y in outline],(0,0,d),c,.012)
    for x,y in (corner,(xl,yf),(xr,yf),(xr,yb)):
        box((x,y,z+1.385),(.099,.096,2.57),trim,.008)
        box((x,y,z+.197),(.118,.124,.201),dark,.01)
    for a,b,n,j in [(corner,(xl,yf),4,0),((xr,yf),(xr,yb),7,1),
                    ((xl,yf),(xr,yf),1,2),((xr,yb),(-26.395,yb),4,3)]:
        dx=(b[0]-a[0])/n;dy=(b[1]-a[1])/n
        def p(u,d,h):
            length=(dx**2+dy**2)**.5
            return (a[0]+dx*u+dy*d/length,a[1]+dy*u-dx*d/length,z+h)
        for k in range(n+1):
            box(p(k,0,1.403),(.057,.056,2.52),trim,.004)
            box(p(k,.035,1.377),(.022,.025,2.48),buff,.004)
            if k>=n:continue
            for lo,hi,c in ((.169,.711,jade if k%3 else green),(.741,2.167,glass[(j*2+k)%4]),(2.189,2.6,glass[(j+k+1)%4])):
                bar(p(k+.002,0,(lo+hi)/2),p(k+.998,0,(lo+hi)/2),.013 if lo>.7 else .049,hi-lo,c)
            if k%2 and n>2:
                bar(p(k+.897,.054,1.34),p(k+.897,.054,1.491),.031,.027,dark)
                for h in (1.364,1.464):bar(p(k+.897,.055,h),p(k+.989,.03,h),.02,.023,buff)
        for h,r,w,c in ((.134,.092,.074,dark),(.729,.098,.069,trim),(2.18,.063,.046,buff),
                        (2.617,.104,.08,trim),(2.688,.139,.105,teal),(2.753,.131,.052,zinc)):
            bar(p(0,.018,h),p(n,.018,h),r,w,c)
        # 窗下挂衣横杆、压条与水槽端盖。
        if j==1:
            beam(p(1,-.237,2.407),p(n-1,-.237,2.407),.024,trim,14)
            for u in (1,n-1):
                beam(p(u,-.237,2.407),p(u,-.237,2.657),.021,dark)
            for u in (1.154,5.921):
                pts=[]
                for k in range(33):
                    pts.append(p(u+.885*k/32 if u<2 else u-.924*k/32,-.234+.047*cos(tau*k/7),.816+.031*sin(k*.72)))
                mesh(pts+[(x,y,z+2.411) for x,y,_ in pts],[(i,i+1,i+34,i+33) for i in range(32)],'#A7AC9D',True)
    # 双面封边托梁，利用窗间墙的空隙布置锚板和斜撑。
    bar((*anchor,z+1.337),(*corner,z+1.337),.034,2.604,jade)
    for y in (-15.801,-13.244):
        box((-26.379,y,z-1.151),(.056,.063,.441),iron,.005)
        for h in (-.994,-1.325):
            beam((-26.364,y,z+h),(-26.327,y,z+h),.023,buff,6)
        x=-26.148 if y<-15 else -26.421
        bar((x,y,z-.099),(xr,y,z-.099),.058,.168,dark)
        bar((-26.385,y,z-1.233),(xr-.193,y,z-.152),.069,.102,iron)
        bar((-25.729,y,z-.879),(-25.729,y,z-.123),.048,.06,iron)
        for u in (-25.712,-24.636):
            beam((u,y,z-.165),(u,y,z-.209),.023,buff,6)
    for x in (-24.892,-24.313):
        bar((x,yf+.067,z-.081),(x,yb+.081,z-.081),.081,.131,dark)
    for j in range(6):
        y=yf+.242+j*.766
        bar((xr-.04,y,z-.069),(min(-24.854-.616*(y-yf),-24.862) if y<-15.775 else -26.375,y,z-.069),.059,.103,iron)

def cage(x,z):
    part('东楼 · 外焊窗笼和雨水槽')
    yy=-16.875
    h=1.847;w=2.075
    for s in (-1,1):
        u=x+s*w*.5
        box((u,yy,z),(.049,.056,h+.049),dark,.005)
        box((u,-16.186,z),(.048,.061,h+.291),iron,.004)
        for k in range(1,6):
            y=yy+.139*k
            beam((u,y,z-h/2),(u,y,z+h/2),.012,rust,8)
        for a in (-1,1):
            v=z+a*h/2
            box((u,(yy-16.186)/2,v),(.059,.727,.047),rust,.004)
            v+=a*.148
            box((u,-16.09,v),(.063,.199,.055),iron,.004)
            box((u,-16.021,v),(.109,.048,.119),iron,.006)
            beam((u,-16.038,v),(u,-16.079,v),.019,buff,6)
        bar((u,yy+.056,z-h/2),(u,-16.026,z-h/2-.415),.032,.036,iron)
    for i in range(18):
        u=x-w*.5+(i+.5)*w/18
        beam((u,yy,z-h/2),(u,yy,z+h/2),.013,rust,10)
    for t in (-h*.5,-.627,.166,.703,h*.5):
        box((x,yy+.017,z+t),(w+.077,.042,.034 if abs(t)<.8 else .049),dark,.004)
    for i in range(9):
        q=x-w*.5+(i+.5)*w/9
        tube([(q+.107*cos(tau*k/26),yy+.014,z-.515+.123*sin(tau*k/26)) for k in range(27)],.009,buff)
    for i in range(7):
        box((x,yy+.038+i*.108,z-h*.5),(w,.033,.025),iron,.004)
    box((x,yy+.367,z+h*.5+.031),(w+.071,.879,.042),zinc,.009)
    for i in range(17):
        u=x-w*.5+i*w/16
        box((u,yy+.367,z+h*.5+.061),(.024,.874,.026),slate,.005)

def services():
    part('楼缝 · 表箱、检修口和铸铁雨水管')
    # 正街东楼可见转角，四层窗笼左边是带翻盖的老配电表箱。
    x=-26.636;y=-16.167
    for z in (28.983,32.07):
        box((x,y+.053,z),(.431,.232,.634),slate,.021)
        box((x,y-.071,z),(.381,.06,.569),stone,.011)
        box((x,y-.112,z+.083),(.279,.031,.195),dark,.006)
        box((x,y-.138,z+.092),(.231,.026,.141),lime,.005)
        box((x,y-.162,z+.097),(.219,.021,.108),glass[3])
        box((x,y-.176,z+.131),(.275,.081,.019),slate)
        for t in range(3):
            box((x-.056,y-.104,z-.201+.032*t),(.177,.027,.015),iron,.003)
        beam((x+.123,y-.111,z-.17),(x+.123,y-.139,z-.17),.024,buff)
        for s in (-1,1):
            box((x-.178,y-.106,z+.167*s),(.066,.03,.077),dark,.004)
        box((x,y+.015,z+.342),(.522,.361,.069),grit,.011)
    # 转角落水管由贴墙管卡固定，接向转换层后排入屋面天沟。
    x=-25.954; y=-16.066
    tube([(x,y,35.853),(x,y,27.852),(x+.021,y,27.688),(x+.214,y,27.501),
          (x+.346,y,27.477),(x+.461,y,27.391)],.064,zinc,14)
    for j in range(6):
        z=27.96+1.401*j
        beam((x,y,z-.066),(x,y,z+.066),.076,trim,20)
        beam((x,y,z-.022),(x,y,z+.019),.083,iron,20)
        bar((-26.445,-15.978,z),(x,y,z),.041,.066,dark)
    box((x,y,35.637),(.194,.213,.228),slate,.021)
    box((x,y,35.754),(.24,.253,.045),trim,.015)
    # 楼下挑台底的分板明缝、检修口压板与吊装孔。
    for y in (-15.454,-12.748,-10.043,-7.343,-4.639):
        for z,r in ((26.604,.024),(27.325,.018)):
            box((-25.394,y,z),(.027,2.613,r),grit)
        box((-25.395,y+.51,26.954),(.029,.024,.719),grit)
        for dy in (-.703,.403):
            beam((-25.422,y+dy,26.936),(-25.367,y+dy,26.936),.031,grit)
    box((-27.417,-16.829,26.496),(2.811,.301,.161),slate,.021)
    for k in range(6):
        u=-28.671+k*.483
        box((u,-16.986,26.486),(.121,.044,.24),dark,.009)
        for s in (-1,1):
            beam((u,-17.021,26.49+.078*s),(u,-17.063,26.49+.078*s),.021,buff,6)

iron='#534B45+m'
slate='#677679+m'

def build():
    relief()
    booth()
    corner_balcony()
    for z in (28.891,31.642):cage(-28.023,z)
    services()
