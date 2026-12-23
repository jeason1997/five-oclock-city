"""医院与三角地架空线。横担相对道路方向偏转，线从瓷颈外侧回头，端部双夹收线。"""
from finekit import *
from finekit import mat
from mathutils import Vector as V
from math import pi,tau,sin,cos,atan2,radians
from functools import lru_cache

Z=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))
bak='#392E28+m'
iron='#5B4E45+m'
brass='#947359+m'
oxide='#815741+s'
steel='#928B7E+m'
dull='#787064+m'
weather='#60544A+s'
strap='#726353+m'
rubber='#24232A'
wire='#29272A'
silver='#B0AA94+m'
black='#1D2021'
green='#6E837B+s'

@lru_cache(None)
def porcelain(tone):
    """老釉面保留小范围粗糙度差异和强掠射高光。"""
    m=mat(tone).copy()
    m.name='街线 · 细裂象牙釉 '+tone
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    for key,val in [('Roughness',.201),('Specular IOR Level',.514),('IOR',1.49),
                    ('Coat Weight',.406),('Coat Roughness',.127)]:
        bs.inputs[key].default_value=val
    tex=nt.nodes.new('ShaderNodeTexNoise')
    tex.location=(-675,148)
    tex.inputs['Scale'].default_value=94
    tex.inputs['Detail'].default_value=2.9
    geo=nt.nodes.new('ShaderNodeNewGeometry');geo.location=(-877,135)
    nt.links.new(geo.outputs['Position'],tex.inputs[0])
    bump=nt.nodes.new('ShaderNodeBump');bump.location=(-235,10)
    bump.inputs['Strength'].default_value=.116
    bump.inputs['Distance'].default_value=.0003
    nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m

def turn(p,profile,c,n=28):
    """按旋转截面车制，圆角在轮廓内完成。末端盖用独立平法线。"""
    x,y,z=p
    v=[];f=[]
    ring=[(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
    for h,r in profile:
        a=len(v)
        v.extend((x+r*u,y+r*w,z+h) for u,w in ring)
        if a:f.extend((a-n+i,a-n+(i+1)%n,a+(i+1)%n,a+i) for i in range(n))
    f.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
    mesh(v,f,c,2)

def hoop(p,z,r,w,c,n=24):
    tube([p+V((r*cos(tau*i/n),r*sin(tau*i/n),z)) for i in range(n+1)],w,c,6)

def stud(p,axis,r=.013,deep=.021):
    """接触面、垫圈、六角螺母和余牙。"""
    beam(p-axis*.001,p+axis*r*.27,r*1.37,steel,10)
    beam(p+axis*.24*r,p+axis*deep,r,iron,6)
    beam(p+axis*.92*deep,p+axis*(deep+r*.35),r*.604,brass,9)

def coil(p,axis,r,n,advance,thick,c,phase=0,samples=10):
    u=axis.cross(Z)
    if u.length<.001:u=X
    u=u.normalized()
    v=axis.cross(u).normalized()
    pts=[]
    for i in range(round(n*samples)+1):
        a=tau*i/samples+phase
        pts.append(p+axis*(advance*i/samples)+(u*cos(a)+v*sin(a))*r)
    tube(pts,thick,c,5)

@lru_cache(None)
def patina(color):
    """轧钢边缘旧漆不均、局部氧化，避免短距离看到整块纯色。"""
    from finekit import rgb
    m=mat(color).copy()
    m.name='低压线 · 氧化金属 '+color
    nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
    original=bs.inputs['Base Color'].links[0].from_socket
    def node(t,x,y):
        n=nt.nodes.new('ShaderNode'+t);n.location=(x,y)
        return n
    grain=node('TexNoise',-1030,-835)
    grain.inputs['Scale'].default_value=49
    grain.inputs['Detail'].default_value=5
    grain.inputs['Roughness'].default_value=.724
    tex=node('NewGeometry',-1385,-877)
    nt.links.new(tex.outputs['Position'],grain.inputs[0])
    pat=node('ValToRGB',-680,-775)
    nt.links.new(grain.outputs['Fac'],pat.inputs[0])
    for i,(pos,tone) in enumerate(((.34,'#503321'),(.648,'#B3A083'),(.466,'#907C63'),(.563,'#524943'))):
        e=pat.color_ramp.elements[i] if i<2 else pat.color_ramp.elements.new(pos)
        e.position=pos;e.color=rgb(tone)
    mix=node('MixRGB',-215,-459)
    mix.inputs[0].default_value=.311
    nt.links.new(original,mix.inputs[1])
    nt.links.new(pat.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    return m

def line_spline(points,r,c,n=10):
    # 每四个控制点一组，穿过端点，跨段共享切向。
    points=list(map(V,points))
    path=[points[0]]
    for i in range(0,len(points)-1,3):
        a,b,d,e=points[i:i+4]
        for k in range(1,n+1):
            t=k/n;q=1-t
            path.append(a*(q**3)+b*(3*t*q*q)+d*(3*q*t*t)+e*(t**3))
    tube(path,r,c,9)

def bottle(p,tone):
    # 铸铁销的下部从角钢座穿出，由双层垫圈和锁母收紧。
    turn(p,[(.021,.022),(.025,.036),(.034,.036),(.037,.033),(.039,.024),
            (.051,.022),(.056,.033),(.067,.033),(.071,.031)],dull,20)
    beam(p-Z*.069,p+Z*.038,.014,steel,12)
    beam(p+Z*.014,p+Z*.02,.029,strap,16)
    beam(p-Z*.006,p+Z*.015,.025,iron,6)
    coil(p-Z*.06,Z,.0145,4,.009,.0022,steel)
    # 釉瓷裙下反口、积灰阴线和肩部真实喉槽，避免把台阶叠成圆柱。
    turn(p,[(.061,.03),(.061,.038),(.064,.041),(.072,.042),(.083,.042),
            (.088,.049),(.091,.064),(.089,.078),(.084,.086),(.082,.092),
            (.084,.096),(.088,.098),(.093,.097),(.101,.089),(.107,.079),
            (.116,.063),(.119,.051),(.123,.044),(.129,.041),(.136,.041),
            (.141,.048),(.142,.064),(.138,.073),(.137,.082),(.14,.087),
            (.145,.088),(.15,.085),(.159,.073),(.165,.061),(.168,.055),
            (.171,.057),(.174,.068),(.179,.071),(.183,.07),(.189,.062),
            (.192,.054),(.197,.048),(.206,.045),(.214,.0448),(.222,.046),
            (.228,.051),(.231,.059),(.235,.067),(.241,.069),(.248,.068),
            (.254,.063),(.257,.057),(.26,.032),(.26,.007)],porcelain(tone),30)

def mount(p,dir,normal,rot):
    # 反折式角钢横担中间留出抱箍长度，端面保留板厚、防锈面和收口。
    for s in (-1,1):
        def at(a,b,h):return p+dir*(s*a)+normal*b+Z*h
        sect=[(-.055,.024),(.055,.024),(.055,-.057),(.044,-.057),
              (.044,.006),(.038,.012),(-.044,.012),(-.044,-.009),(-.055,-.009)]
        extrude([at(.094,b,h) for b,h in sect],dir*(s*.535),patina(iron),.002)
        # 角钢根部的连接耳及三角角撑，紧固件中心位于角钢腹板。
        box(at(.183,.046,-.016),(.186,.035,.086),strap,.004,rot)
        for u in (.136,.229):
            stud(at(u,.029,-.022),-normal,.014,.018)
        brace=[(.098,-.243),(.13,-.243),(.47,-.066),(.51,-.066),(.51,-.042),
               (.461,-.042),(.12,-.214),(.098,-.214)]
        extrude([at(u,.036,h) for u,h in brace],normal*.024,patina(strap),.003)
        box(at(.485,.035,-.046),(.137,.026,.086),iron,.003,rot)
        stud(at(.481,.022,-.052),-normal,.015,.018)
        box(at(.139,.036,-.229),(.098,.044,.059),strap,.004,rot)
        stud(at(.143,.014,-.229),-normal,.013,.016)
        # 开口两头的冲孔搭边及铆钉。
        for k in (.315,.572):
            beam(at(k,.043,-.019),at(k,.033,-.019),.012,dull,10)

def band(p,r=.093,w=.064):
    # 两瓣半箍，均有外翻耳板和贯穿式长螺栓。
    for s in (-1,1):
        path=[(r*cos(j*pi/20),s*r*sin(j*pi/20)) for j in range(21)]
        path+=[((r+.012)*cos(j*pi/20),s*(r+.012)*sin(j*pi/20)) for j in range(20,-1,-1)]
        extrude([p+V((u,v,-w/2)) for u,v in path],Z*w,patina(strap))
        for k in (-1,1):
            box(p+X*(k*(r+.024))+Y*(s*.009),(.052,.012,w*.84),iron,.002)
        q=p+X*(r+.028)*s
        beam(q-Y*.043,q+Y*.032,.009,dull,10)
        stud(q-Y*.015,-Y,.013,.016)
        beam(q+Y*.013,q+Y*.03,.014,brass,6)

def post(x,y,base,h,D,N,rot):
    p=V((x,y,h))
    start=V((x,y,base))
    turn(start,[(0,.136),(.061,.134),(.126,.124),(.236,.12),(h-base-3.21,.096),
                (h-base+.446,.092),(h-base+.454,.087)],weather,32)
    turn(start,[(.012,.208),(.029,.221),(.118,.221),(.158,.175),(.179,.149),
                (.194,.147),(.32,.145),(.357,.138),(.369,.121)],dull,28)
    for i in range(4):
        a=pi*.25+i*pi*.5
        stud(start+V((.193*cos(a),.193*sin(a),.142)),Z,.019,.025)
    turn(p,[(.348,.091),(.355,.109),(.367,.112),(.388,.112),(.401,.106),
            (.412,.097),(.448,.097),(.458,.094),(.47,.072),(.476,.034),(.477,.009)],iron,32)
    hoop(p,.373,.113,.005,brass)
    for j in range(3):
        q=p-Z*.51*j
        band(q-Z*.012,.092,.091)
        band(q-Z*.226,.092,.054)
        mount(q,D,N,rot)
    return p

def terminate(p,outward,n,grade):
    # 瓷瓶中心高 210 毫米。线在远杆一侧兜回，朝跨中走出，锚夹紧贴回折尾缆。
    center=p+Z*.21
    bend=.062
    take=center+n*bend
    axis=(outward+Z*grade).normalized()
    loop=[center+(n*cos(pi*i/18)-outward*sin(pi*i/18))*bend for i in range(19)]
    for i in range(1,13):
        t=i/12
        loop.append(center+outward*(.194*t)+n*(bend*(2*t*t*(3-2*t)-1))+Z*(axis.z*.194*t-.031*t))
    loop.extend([take+axis*.265-Z*.031,take+axis*.385-Z*.031,take+axis*.421-Z*.045])
    tube(loop,.015,wire,10)
    # 双片并沟线夹。夹片、线槽和压紧螺栓均按线的局部坐标放置。
    up=(Z-axis*axis.z).normalized()
    for t in (.214,.318):
        q=take+axis*t-up*.0155
        for sign in (-1,1):
            def at(a,b,v):return q+axis*a+n*b*sign+up*v
            sec=[(.004,-.04),(.024,-.036),(.026,.035),(.004,.04),
                 (.004,.03),(.014,.021),(.014,.011),(.005,.002),
                 (.005,-.002),(.014,-.011),(.014,-.021),(.004,-.03)]
            extrude([at(-.024,b,v) for b,v in sec],axis*.048,patina(dull),.0014)
        beam(q-n*.048,q+n*.041,.0075,steel,10)
        stud(q-n*.025,-n,.011,.013)
        beam(q+n*.023,q+n*.037,.012,iron,6)
    coil(take+axis*.102,axis,.0181,5,.011,.0041,brass,samples=10)
    # 绑扎线贴着退刀槽和护套，末端沿线收束。
    tube([center+(n*cos(pi*i/15)-outward*sin(pi*i/15))*.059+Z*.014 for i in range(16)],.0036,brass,6)
    return take,loop[-1]

def meter(p):
    # 箱体背面抱固，面板的玻璃读数窗和分闸手柄均有独立包边。
    def pt(u,v,h):return p+V((u,v,h))
    def block(u,v,h,w,d,l,c,b=.002):
        box(pt(u,v,h),(w,d,l),c,b)
    for z in (-1.934,-2.431):
        band(p+Z*z,.096,.069)
        block(0,-.13,z,.571,.052,.058,dull,.005)
        for u in (-.258,.258):stud(pt(u,-.156,z),-Y,.013,.015)
    block(0,-.231,-2.174,.493,.193,.733,patina('#807F74+m'),.02)
    block(0,-.239,-1.812,.542,.256,.051,dull,.012)
    block(0,-.353,-1.85,.532,.024,.055,iron,.006)
    block(0,-.334,-2.18,.456,.021,.652,black,.006)
    block(0,-.351,-2.183,.443,.025,.638,'#A39F8E+s',.007)
    for z in (-1.963,-2.405):
        beam(pt(-.226,-.356,z-.056),pt(-.226,-.356,z+.056),.016,dull,12)
        for d in (-.046,.018):
            beam(pt(-.226,-.356,z+d),pt(-.226,-.356,z+d+.032),.021,strap,14)
        block(-.19,-.37,z,.061,.009,.053,dull)
        stud(pt(-.176,-.374,z),-Y,.008,.008)
    block(0,-.37,-2.023,.334,.021,.225,strap,.011)
    block(0,-.383,-2.023,.291,.018,.182,bak,.006)
    block(0,-.395,-2.014,.25,.009,.143,'#D7CDAE+s',.005)
    for j in range(13):
        a=(j-6)*.153
        u=V((sin(a),0,cos(a)))
        q=pt(0,-.401,-2.071)
        bar(q+u*(.096 if j%3==0 else .105),q+u*.116,.004,.003,black)
    q=pt(0,-.404,-2.057)
    bar(q,pt(-.026,-.404,-1.974),.004,.004,oxide)
    beam(q,q-Y*.006,.009,dark,10)
    label('A',pt(.041,-.404,-2.033),.021,dark,font='song',depth=.001)
    block(0,-.412,-2.022,.278,.006,.177,'#515B5E+g',0)
    for u in (-.149,.149):
        for z in (-1.932,-2.114):
            beam(pt(u,-.381,z),pt(u,-.387,z),.0065,silver,8)
    block(-.083,-.376,-2.227,.135,.029,.117,iron,.009)
    beam(pt(-.083,-.391,-2.226),pt(-.083,-.417,-2.226),.042,bak,16)
    bar(pt(-.083,-.431,-2.263),pt(-.083,-.416,-2.191),.014,.016,red)
    for i in range(3):
        u=.025+i*.049
        beam(pt(u,-.363,-2.202),pt(u,-.385,-2.202),.014,bak,12)
        beam(pt(u,-.386,-2.202),pt(u,-.391,-2.202),.009,[red,brass,green][i],10)
    for j in range(4):
        h=-2.352-j*.028
        for u in (-.071,.071):
            block(u,-.365,h,.106,.004,.012,bak,0)
            block(u,-.374,h+.006,.117,.029,.012,dull,.004)
    beam(pt(.18,-.366,-2.269),pt(.18,-.386,-2.269),.02,dull,14)
    block(.18,-.389,-2.269,.004,.007,.026,black,0)
    for u in (-.128,.128):
        turn(pt(u,-.231,-1.788),[(0,.029),(.015,.03),(.02,.024),(.034,.022),(.042,.014)],bak,14)
        turn(pt(u,-.231,-2.626),[(0,.019),(.03,.024),(.054,.031),(.083,.036),(.091,.032)],dull,14)
        line_spline([pt(u,-.231,-2.626),pt(u,-.231,-2.913),pt(u*.4,-.122,-2.786),pt(u*.26,-.12,-3.03)],.016,rubber)
        tube([pt(u*.26,-.12,-3.03),pt(u*.26,-.12,-3.528)],.022,dull,12)
    block(0,-.117,-3.513,.141,.054,.089,strap,.009)
    for u in (-.054,.054):stud(pt(u,-.142,-3.515),-Y,.009,.012)

red='#924839+s'
dark='#4D4338+m'

def poles(a,b,h,k,sag=2):
    import finekit
    category,name=finekit._group
    if name=='三角地高线' and h<20:name='三角地低线'
    span=V((b[0]-a[0],b[1]-a[1],0))
    rot=atan2(span.y,span.x)-radians(25)
    D=V((cos(rot),sin(rot),0));N=Z.cross(D)
    d=span.normalized()
    lateral=Z.cross(d)
    ends=[]
    for side,(point,z) in enumerate(((a,h),(b,k))):
        title=name+(' · 西杆' if side==0 else ' · 东杆')
        group(category,title+' · 柱、紧箍和撑架')
        p=post(*point,z,D,N,rot)
        group(category,title+' · 压接瓷瓶')
        end=[]
        for j in range(3):
            for s in (-1,1):
                q=p+D*(s*(.454 if j!=1 else .342))-Z*.51*j
                bottle(q,('#E6DECB','#DEDBC9','#ECE1C8')[j])
                dip=sag+.13*len(end)
                degree=((k-h)*(1-2*side)-4*dip)/span.length
                take,tip=terminate(q,d*(1-2*side),-s*lateral,degree)
                end.append(take)
                if j==2:
                    # 末排导线引至电表，回线带滴水弯再向上接入格兰头。
                    pos=p+V((s*.128,-.231,-1.746))
                    m=p+V((s*.573,-.28,-1.56))
                    btm=p+V((s*.365,-.32,-1.895))
                    line_spline([tip,tip-Z*.227,m+V((s*.104,.107,.167)),m,
                                 m-V((s*.069,.033,.1)),btm+V((s*.095,.002,-.001)),btm,
                                 btm-V((s*.118,.025,-.008)),pos+V((s*.076,.003,.314)),pos],.012,wire,15)
                    beam(tip+Z*.008,tip-Z*.046,.019,bak,12)
                else:
                    beam(tip-Z*.004,tip+d*(2*side-1)*.026+Z*.017,.017,bak,10)
        ends.append(end)
        group(category,title+' · 表箱与开关')
        meter(p)
        # 从表底的卡箍往地脚送管，不在半空截断。
        for u in (-.033,.033):
            tube([p+V((u,-.12,-3.51)),p+V((u,-.123,-3.655)),
                  V((p.x+u,p.y-.132,point[2]+.45)),V((p.x+u,p.y-.132,point[2]+.153))],.019,dull,10)
        for j in range(1,int((z-point[2]-3.5)/2.68)+1):
            box(p+V((0,-.12,-3.513-j*2.68)),(.139,.061,.046),iron,.004)
    group(category,name+' · 线跨')
    for j,(start,end) in enumerate(zip(*ends)):
        dip=sag+.13*j
        tube([start.lerp(end,i/54)-Z*(4*dip*i/54*(1-i/54)) for i in range(55)],.015,wire,10)
    group(category,name)
