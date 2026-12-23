"""工人电影院。南向看台、售票层、铁路洞门、双层悬挑与屋顶机务室。尺寸单位为米。"""
from finekit import *
from math import sin, cos, pi, tau, atan2, hypot, ceil, floor
from functools import lru_cache
from random import Random

cement='#C2BEB3+s'
bone='#D1C7B8+s'
dense='#938E85+s'
mint='#9EAEA7+s'
red='#99483C+s'
pipe='#774F40+m'
dark='#3A3934+m'
frame='#866957+m'
lip='#BFA48A+m'
sill='#AAA499+s'
jade='#507771+m'
light='#FFEDBE*2.7'
black='#232526'
pane=['#45545B+g','#475355+g','#32474F+g','#546060+g','#48595C+g']
timber='#846452+s'
ochre='#A4825B'
ivory='#ECDAB5'
umber='#53473E'
slate='#525B5E+m'

def part(s):
    group('06 · 工人电影院',s)

def lamp(name,xyz,power,color=(1,.795,.56),size=1.0):
    import bpy
    from finekit import coll
    data=bpy.data.lights.new(name,'AREA')
    ob=bpy.data.objects.new(name,data)
    coll('06 · 工人电影院').objects.link(ob)
    data.energy=power
    data.color=color
    data.shape='DISK'
    data.size=size
    ob.location=xyz

def interpolate(a,b,u):
    return tuple(x+(y-x)*u for x,y in zip(a,b))

@lru_cache(None)
def aged(color,kind='陶片'):
    """同一组渗水、露底和盐析分布跨过不同色釉，保持缺损处的连续性。"""
    from finekit import mat,rgb
    m=mat(color[:7]).copy()
    m.name='工人影院 · '+kind+' '+color[:7]
    nt=m.node_tree;links=nt.links;nodes=nt.nodes
    bs=nodes.get('Principled BSDF')
    bs.location=(990,0)
    nodes.get('Material Output').location=(1350,0)
    def node(k,x,y):
        a=nodes.new('ShaderNode'+k)
        a.location=(x,y)
        return a
    def plug(v,t):
        if isinstance(v,(int,float,tuple)):t.default_value=v
        else:links.new(v,t)
    def mix(a,b,f,x,y,mode='MIX'):
        n=node('MixRGB',x,y)
        n.blend_type=mode
        for i,v in enumerate((f,a,b)):plug(v,n.inputs[i])
        return n.outputs[0]
    def curve(f,x,y,pairs):
        n=node('ValToRGB',x,y)
        ramp=n.color_ramp
        for i,(pos,c) in enumerate(pairs):
            e=ramp.elements[i] if i<2 else ramp.elements.new(pos)
            e.position=pos
            e.color=(c,c,c,1) if isinstance(c,(float,int)) else rgb(c)
        plug(f,n.inputs[0])
        return n.outputs[0]
    pos=node('NewGeometry',-2130,360).outputs['Position']
    def noise(a,y,d=4,rough=.657):
        v=node('VectorMath',-1920,y)
        v.operation='MULTIPLY';plug(pos,v.inputs[0])
        plug(a,v.inputs[1])
        n=node('TexNoise',-1690,y)
        plug(v.outputs[0],n.inputs['Vector'])
        n.inputs['Scale'].default_value=1
        n.inputs['Detail'].default_value=d
        n.inputs['Roughness'].default_value=rough
        return n.outputs[0]
    condens=noise((3.98,3.98,.54),1120,4)
    pock=noise((18,18,19),740,3)
    lime=noise((.483,.483,.693),366,4)
    scab=noise((3.61,3.61,2.9),-36,5)
    grit=noise((86,85,76),-462,2)
    wash=mix(condens,lime,.31,-1412,1167)
    shade=curve(wash,-1142,1220,[(.29,.21),(.69,1.17),(.485,.904)])
    pigment=mix(rgb(color[:7]),shade,1,-794,982,'MULTIPLY')
    if kind=='陶片':
        piece=node('VectorMath',-1440,-944)
        piece.operation='MULTIPLY'
        plug(pos,piece.inputs[0])
        plug((98/14.288,0,84/11.95),piece.inputs[1])
        off=node('VectorMath',-1216,-944)
        off.operation='ADD';plug(piece.outputs[0],off.inputs[0])
        plug((16.905*98/14.288,0,-22.275*84/11.95),off.inputs[1])
        cell=node('VectorMath',-984,-944)
        cell.operation='FLOOR';plug(off.outputs[0],cell.inputs[0])
        random=node('TexWhiteNoise',-754,-944);plug(cell.outputs[0],random.inputs[0])
        tone=curve(random.outputs[0],-510,-924,[(.002,.7),(.982,1.205)])
        pigment=mix(pigment,tone,.77,-491,865,'MULTIPLY')
    blister=mix(scab,pock,.43,-1412,324)
    peel=mix(blister,condens,.219,-1176,322)
    salts=curve(lime,-1062,591,[(.31,.008),(.694,.26 if kind=='陶片' else .085)])
    fade=mix(pigment,rgb('#DFD2B7'),salts,-235,693)
    low,high=(.37,.428) if kind=='陶片' else (.348,.396)
    coat=curve(peel,-902,323,[(low,1),(high,0)])
    material=curve(grit,-729,60,[(.237,'#423834'),(.729,'#C8B9A6'),(.466,'#867568')])
    if kind=='铁字':
        material=curve(grit,-712,-318,[(.303,'#4B332B'),(.607,'#99604D')])
    fleck=curve(pock,-1168,69,[(.278,.803),(.361,0)])
    damage=mix(coat,fleck,1,-382,315,'LIGHTEN')
    exposed=mix(fade,material,damage,18,412)
    powder=curve(grit,-429,-41,[(.284,.48),(.679,1.12)])
    result=mix(exposed,powder,.417,279,398,'MULTIPLY')
    plug(result,bs.inputs['Base Color'])
    h=mix(pock,grit,.28,-122,-148)
    p=mix(h,damage,.769,203,-104,'SUBTRACT')
    b=node('Bump',522,-62)
    plug(p,b.inputs['Height'])
    b.inputs['Strength'].default_value=.463
    b.inputs['Distance'].default_value=.022 if kind!='铁字' else .008
    plug(b.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=.59 if kind=='陶片' else .779
    return m

@lru_cache(None)
def smoked(glaze,k):
    from finekit import mat
    m=mat(glaze).copy()
    m.name='工人影院 · 钢窗'+str(k)+' '+glaze
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Alpha'].default_value=(.381,.261,.607,.52,.413,.563)[k]
    bs.inputs['Roughness'].default_value=(.274,.164,.434,.29,.323,.229)[k]
    bs.inputs['Emission Strength'].default_value=(.286,.368,.214,.122,.149,.189)[k]
    return m

def wash_marks(x,y,z,w,h,seed):
    """压顶接缝和饰面下缘的冲刷，水痕由上向下逐渐收窄。"""
    rnd=Random(seed)
    for i in range(rnd.randint(2,5)):
        sx=x+rnd.uniform(-w*.47,w*.47)
        a=rnd.uniform(.008,.055)
        length=rnd.uniform(.12,1)*h
        pts=[]
        for s in (-1,1):
            for k in (range(10) if s<0 else range(9,-1,-1)):
                t=k/9
                r=a*(1-t*.96)*rnd.uniform(.51,1.28)
                cx=sx+.008*sin(k*1.48+i)+.007*sin(k*.558)
                pts.append((cx+r*s,y-i*.0007,z-t*length))
        extrude(pts,(0,.008,0),rnd.choice(('#A28C79+s','#A8A193+s','#B9AC99+s','#8F8170+s')))

def coping(x0,x1,y,z,h,count,shade):
    """用单独混凝土压顶板、滴水槽和拼缝封边。"""
    w=(x1-x0)/count
    block(x0,x1,y+.025,y+.114,z,z+h,dense)
    for i in range(count):
        x=x0+(i+.5)*w
        box((x,y+.036,z+h/2),(w-.019,.102,h),aged(shade,'灰塑'),.01)
        box((x,y+.007,z+.031),(w-.017,.066,.053),sill,.009)
        if i%2: wash_marks(x-w/2+.012,y-.019,z+h,.17,h,i+33)

def expansion():
    part('山墙 · 压顶板、嵌缝和吊环')
    coping(-16.91,-2.61,2.268,34.247,.336,14,'#CEC6B9')
    coping(-16.91,-2.61,2.213,22.037,.236,12,'#BEB7A9')
    coping(-26.98,-2.07,2.231,34.607,.334,24,'#CAC0B1')
    coping(-26.98,-2.07,1.752,15.011,.497,23,'#BBB4A9')
    for j in range(10):
        x=-26.18+2.623*j
        for dx in (-.116,.116):
            beam((x+dx,2.645,34.941),(x+dx,2.645,35.171),.022,pipe)
        beam((x-.116,2.645,35.16),(x+.116,2.645,35.16),.022,pipe)
    part('门洞 · 拱面压缝和雨水导流')
    for j in range(10):
        a=j*pi/18
        bar((-10.35-1.632*sin(a),2.413,19.66+1.632*cos(a)),
            (-10.35-2.34*sin(a),2.413,19.66+2.34*cos(a)),.024,.015,dense)
    for k in range(5):
        x=-10.27+1.55*k
        box((x,2.409,21.694),(.014,.021,.757),dense)
        wash_marks(x,2.415,22.031,.39,.73,k+2)
    for j in range(3):
        z=16.613+1.172*j
        box((-12.451,2.406,z),(.865,.033,.018),dense)
    for j in range(9):
        z=16.608+j*1.93
        box((-2.361,2.171 if z>22 else 2.41,z),(.435,.023,.02),dense)
        if z>22:wash_marks(-2.258,2.178,z,.25,1.06,j+22)
    part('门厅 · 钢窗拉手、插销和挑檐')
    for k in range(3):
        x=-24.45+2.383*(k+.5)
        for j in range(12):
            z=16.12+1.481*j
            if k==2 and j<3:continue
            for s in (-1,1):
                u=x+s*.939
                for zz in (z+.199,z+1.19):
                    beam((u,3.014,zz),(u,3.014,zz+.144),.027,dark)
                if (j+k)%3==0:
                    bar((x+s*.01,3.038,z+.538),(x+s*.205,2.899,z+.536),.035,.029,lip)
                    bar((x+s*.205,2.899,z+.536),(x+s*.205,2.899,z+.411),.035,.029,lip)
        for z in (22.599,26.536,30.462):
            box((x,2.805,z),(1.978,.571,.092),aged('#AC9B85','灰塑'),.01)
            wash_marks(x,2.516,z+.042,.718,.082,k+4)
        # 遮住部分窗格的旧布帘有不同的褶宽和开度。
        for z,s,width in ((23.064,-1,.43+.131*k),(30.601,1,.718-.13*k)):
            path=[(x+s*(.937-width*j/48),3.429+.068*cos(j*.807),z+.024*sin(j*.46)) for j in range(49)]
            mesh(path+[(xx,yy,z+3.031) for xx,yy,zz in path],
                 [(j,j+1,j+50,j+49) for j in range(48)],('#97816A+s','#817669+s','#ADA28F+s')[k],True)
            beam((x-.983,3.43,z+3.031),(x+.983,3.43,z+3.031),.024,pipe)
    part('挑楼 · 斜撑挂件与机房窗台')
    for k in range(1,5):
        for z in (40.302,42.991):
            x=-20.39+(.248*k-.62)*(5.59-(z-40.14)*.089)
            box((x,3.231+(z-40.143)*.089,z),(.208,.09,.212),frame,.01)
            for u in (-.063,.063):
                beam((x+u,3.168+(z-40.143)*.089,z),(x+u,3.234+(z-40.143)*.089,z),.023,lip,8)
    for j in range(7):
        x=-23.572+j*1.06
        bar((x,2.947,39.752),(x,2.977,40.116),.039,.014,dense)
        bar((x,3.283,43.421),(x,3.326,43.916),.037,.014,dense)
    for s in (-1,1):
        for k in range(2):
            u=s*(1.56+k*1.11)
            bar((-20.39+u*.56,5.616,36.991),(-20.39+u,2.942,39.726),.021,.023,dense)
    part('影字 · 面板铆接与脚板')
    for x,z in [(15,9),(62,9),(15,39),(62,39),(5,53),(70,53),(14,68),(61,68),
                (14,83),(61,83),(38,92),(36,120),(102,6),(104,41),(117,74),
                (81,30),(81,67),(84,108),(17,99),(7,113),(60,100)]:
        u=-12.4+x*.0475;v=41.41-z*.046
        beam((u,3.66,v),(u,3.704,v),.035,'#8C5446+m',10)
        beam((u,3.65,v),(u,3.664,v),.021,lip,6)
    # 右山墙落水斗同下段排水立管相接，避开洞门通行净空。
    part('东墙 · 落水斗和铸铁承插管')
    for y in (3.085,9.979):
        x=-1.812
        pipe_co='#857A70+m'
        box((-1.966,y,34.663),(.489,.491,.471),slate,.027)
        box((-1.947,y,34.869),(.551,.562,.076),lip,.012)
        beam((x,y,34.474),(x,y,34.254),.145,pipe_co,14)
        yz=4.47 if y<5 else 8.782
        tube([(x,y,34.462),(x,y,15.97),(x,y,15.842),(x,y+.15*(1 if y<5 else -1),15.677),
              (x,yz,15.677),(-1.87,yz,15.526),(-1.877,yz,15.312)],.077,pipe_co,14)
        for j in range(8):
            z=16.83+j*2.31
            beam((x,y,z-.096),(x,y,z+.096),.088,pipe_co,14)
            beam((x,y,z-.051),(x,y,z+.051),.103,frame,14)
            box((-1.983,y,z),(.254,.079,.092),dark)
            box((-2.038,y,z),(.086,.253,.219),pipe,.012)
            for s in (-1,1):
                beam((-2.0,y+s*.084,z),(-1.966,y+s*.084,z),.019,lip,6)
    part('东墙 · 外墙板嵌缝')
    for j in range(6):
        z=22.6+j*2.002
        for yy,le in ((3.881,2.327),(10.276,2.342)):
            box((-2.064,yy,z),(.023,le,.023),dense)
        for yy in (4.891,9.251):
            box((-2.065,yy,z+1),(.021,.015,1.974),dense)

def clip(poly,axis,value,side):
    result=[]
    for i,p in enumerate(poly):
        q=poly[i-1]
        a,b=(q[axis]-value)*side,(p[axis]-value)*side
        if (a<0)!=(b<0):
            result.append(interpolate(q,p,a/(a-b)))
        if b>=0:result.append(p)
    return result

def tesserae(layers):
    """将放射线和每片燕翼在 98×84 的釉砖格网上裁开，跨花砖不填缝。"""
    rnd=Random(2392)
    cols,rows=98,84
    left,bottom=-16.905,22.275
    w,h=14.288/cols,11.95/rows
    work={}
    for path,c,d in layers:
        path=[(u*cols,v*rows) for u,v in path]
        for i in range(max(0,floor(min(u for u,v in path))),min(cols,ceil(max(u for u,v in path)))):
            strip=clip(clip(path,0,i+.019+(i%7==0)*.021,1),0,i+.98-(i%7==6)*.021,-1)
            if len(strip)<3:continue
            for j in range(max(0,floor(min(v for u,v in strip))),min(rows,ceil(max(v for u,v in strip)))):
                q=clip(clip(strip,1,j+.019+(j%6==0)*.025,1),1,j+.98-(j%6==5)*.025,-1)
                if len(q)<3:continue
                if abs(sum(p[0]*q[k-1][1]-p[1]*q[k-1][0] for k,p in enumerate(q)))<.00005:continue
                work.setdefault((i,j),[]).append((q,aged(c),d))
    loss=set()
    for _ in range(47):
        i,j=rnd.randrange(cols),rnd.randrange(rows)
        for _ in range(rnd.randint(1,5)):
            loss.add((i,j))
            i+=rnd.choice([-1,0,1]);j+=rnd.choice([-1,0,1])
    part('飞燕 · 单片釉砖及脱落修补')
    for (i,j),pieces in work.items():
        base=2.369+rnd.uniform(-.003,.003)
        ax=rnd.uniform(-.003,.003)
        az=rnd.uniform(-.002,.002)
        if (i,j) in loss:
            if rnd.random()<.21:continue
            base+=rnd.uniform(.003,.013)
            edge=rnd.choice([-1,1])
            for p,c,d in pieces:
                if d:continue
                pts=clip(p,0,i+rnd.uniform(.28,.81),edge)
                if len(pts)>2:
                    extrude([(left+u*w,base,bottom+v*h) for u,v in pts],(0,.046,0),
                            aged(rnd.choice(('#AEA18A','#BDAC92','#877E73')),'露灰'))
            continue
        for poly,c,d in pieces:
            pts=[(left+u*w,base-d+ax*(u-i)+az*(v-j),bottom+v*h) for u,v in poly]
            extrude(pts,(0,.051 if not d else d+.001,0),c)

def hopper(x,y,z,w,h,theta,side,glass):
    """上悬钢窗。框、玻璃、连杆以同一铰轴翻出，空下的后部有墙洞。"""
    def p(u,v,t):
        q=v*cos(theta)-t*sin(theta)
        height=z-t*cos(theta)-v*sin(theta)
        return (y-q,x+u,height) if side else (x+u,y+q,height)
    delta=(.017*cos(theta),0,.017*sin(theta)) if side else (0,-.017*cos(theta),.017*sin(theta))
    extrude([p(u,.009,t) for u,t in [(0,0),(w,0),(w,h),(0,h)]],delta,glass)
    for u in (0,w):
        bar(p(u,0,0),p(u,0,h),.059,.068,frame)
        bar(p(u,-.038,0),p(u,-.038,h),.025,.018,lip)
        bar(p(u,0,h*.754),p(u,.014,h*.886),.025,.022,dark)
        ax=x+u
        base=(y,ax,z-.47*h) if side else (ax,y,z-.47*h)
        bar(base,p(u,0,h*.616),.021,.035,pipe)
    for t in (0,h):
        bar(p(0,0,t),p(w,0,t),.071,.058,frame)
        bar(p(0,-.038,t),p(w,-.038,t),.022,.022,lip)
    for u in (.061,w-.185):
        beam(p(u,0,0),p(u+.123,0,0),.044,pipe,12)
    tube([p(u,v,h) for u,v in [(w*.5-.103,0),(w*.5-.103,-.083),(w*.5+.103,-.083),(w*.5+.103,0)]],.016,lip)

def frame_grid(x0,x1,y,z0,z1,n,m,side=False,seed=0,deep=True):
    # 窗框嵌入洞口，内外各一层压条。侧窗位于东墙，局部横轴取世界 Y。
    rnd=Random(seed+round(5*x0+2*z1))
    def rect(a,b,dy,t,lo,hi,c):
        if side:block(y-dy-t*.5,y-dy+t*.5,a,b,lo,hi,c)
        else:block(a,b,y+dy-t*.5,y+dy+t*.5,lo,hi,c)
    w=(x1-x0)/n
    h=(z1-z0)/m
    for j in range(n+1):
        u=x0+j*w
        r=.06 if j==0 or j==n else .037
        rect(u-r,u+r,0,.125,z0-.05,z1+.05,frame)
        if deep:rect(u-r*.46,u+r*.46,-.073,.024,z0,z1,lip)
    for k in range(m+1):
        z=z0+k*h
        r=.071 if k==0 or k==m else .044
        rect(x0,x1,0,.133,z-r,z+r,frame)
        if deep:rect(x0,x1,-.078,.025,z-r*.39,z+r*.39,lip)
        if k==m:continue
        for j in range(n):
            a=x0+j*w
            p=rnd.choice(pane)
            glass=smoked(p,rnd.randrange(6))
            moving=(not side and y==2.546 and seed in (0,2,14,21,30) and j==1 and k==m-1)
            moving|=(side and seed in (102,104) and j==2 and k==1)
            moving|=(not side and y==2.795 and j==1 and k==2)
            if moving:
                hopper(a+.057,y-.028,z+h-.056,w-.114,h-.118,.31+seed%4*.07,side,glass)
            else:
                rect(a+.031,a+w-.031,0,.018,z+.04,z+h-.04,glass)
            if deep:
                for dx in (.061,w-.061):
                    rect(a+dx-.01,a+dx+.01,-.028,.032,z+.063,z+h-.062,pipe)
                rect(a+.046,a+w-.046,-.043,.041,z+.051,z+.071,pipe)
            if deep and j%3==0 and k==0:
                rect(a+w-.12,a+w-.07,-.077,.065,z+.2,z+.34,dark)
    rect(x0-.07,x1+.07,-.18,.57,z0-.095,z0-.01,sill)
    rect(x0-.05,x1+.05,-.46,.025,z0-.066,z0-.02,bone)

def rail(a,b,h=1.05,n=0,c=jade):
    if not n:n=max(1,ceil(hypot(b[0]-a[0],b[1]-a[1])/1.68))
    def p(f,z):
        x,y,q=interpolate(a,b,f)
        return (x,y,q+z)
    for j in range(n+1):
        u=j/n
        beam(p(u,-.055),p(u,h),.043,c)
        beam(p(u,-.015),p(u,.098),.071,dark,12)
        beam(p(u,h-.103),p(u,h-.048),.051,pipe)
        if abs(a[2]-b[2])<.01 and a[1]<3.1:
            x,y,z=p(u,0)
            box((x,y,z+.013),(.194,.181,.03),pipe,.005)
            for s in (-1,1):
                beam((x+.067*s,y-.059,z+.027),(x+.067*s,y-.059,z+.055),.016,lip,6)
            beam(p(u,.46*h-.051),p(u,.46*h+.051),.052,slate)
            for t in (-.049,.049):
                if (not j and t<0) or (j==n and t>0):continue
                d=hypot(b[0]-a[0],b[1]-a[1])
                beam(p(u+t/d,h),p(u+1.6*t/d,h),.054,pipe)
            if j in (0,n):ball(p(u,h),.051,c)
    for k,r in ((.46,.027),(1,.047)):
        beam(p(0,h*k),p(1,h*k),r,c,12)

def fluorescent(x,y,z,w=1.6):
    box((x,y,z),(w+.15,.19,.115),slate,.012)
    for xx in (x-w*.5,x+w*.5):
        box((xx,y,z-.086),(.06,.116,.115),cement)
    beam((x-w*.5,y,z-.095),(x+w*.5,y,z-.095),.04,light,10)

def mural():
    # 在同一个山墙上铺出相邻的彩釉色带，各带共边，避免多层整面相叠。
    part('飞燕 · 仰角墙基、伸缩缝和压顶')
    block(-17.33,-2.07,2.53,3.15,22.05,34.64,cement)
    block(-17.33,-16.91,2.035,2.57,22.02,34.62,bone,.028)
    block(-2.61,-2.07,2.18,2.53,22.04,34.63,cement,.016)
    block(-16.91,-2.61,2.24,2.54,22.03,22.27,bone,.016)
    block(-16.91,-2.61,2.27,2.54,34.23,34.57,bone,.018)
    block(-16.91,-2.61,2.387,2.53,22.27,34.23,aged('#857867','露灰'))
    part('飞燕 · 放射线琉璃砖')
    layers=[]
    def surface(path,c,depth=0):
        if sum(path[i-1][0]*v-u*path[i-1][1] for i,(u,v) in enumerate(path))<0:path.reverse()
        layers.append((path,c,depth))
    sand='#D7A262'
    blue='#556679'
    clay='#A34539'
    white='#F2EDDB'
    borders=[(0,1),(1,1),(1,.789),(1,.634),(1,.454),(1,.378),(1,.207),(1,0),
             (.72,0),(.60,0),(.38,0),(.29,0),(0,0)]
    for i,c in enumerate([sand,sand,blue,sand,blue,clay,blue,sand,blue,clay,blue,sand]):
        surface([(0,.864),borders[i],borders[i+1]],c)
    surface([(0,1),(.235,1)]+[(.235*cos(t*pi/48),1-.31*sin(t*pi/48)) for t in range(1,25)],'#E7BF8A+t',.003)
    part('飞燕 · 五只剪影')
    # 每翼用三次贝塞尔描轮廓，分出颈、燕尾和翅根。
    bird=[(-.93,-.2)]
    for a,b,d in [
        ((-.80,-.17),(-.82,.056),(-.51,.094)),
        ((-.21,.56),(.038,.77),(.637,.967)),
        ((.31,.741),(.088,.326),(-.008,.10)),
        ((.30,.042),(.76,.126),(1.17,.26)),
        ((.87,.034),(.62,.006),(.315,-.047)),
        ((.626,-.077),(.886,-.042),(1.17,-.028)),
        ((.808,-.153),(.545,-.219),(.091,-.23)),
        ((.253,-.44),(.48,-.684),(.945,-.868)),
        ((.239,-.808),(-.288,-.561),(-.536,-.222)),
        ((-.66,-.189),(-.706,-.144),(-.93,-.2))]:
        st=bird[-1]
        for j in range(1,10):
            t=j/9;s=1-t
            bird.append(tuple(s**3*u+3*s*s*t*v+3*s*t*t*w+t**3*q for u,v,w,q in zip(st,a,b,d)))
    for u,v,r,rot in [(.308,.605,1.22,-.24),(.625,.728,1.33,.075),(.862,.853,.99,.18),
                       (.341,.297,1.12,-.49),(.607,.443,.925,.30)]:
        surface([(u+r*(x*cos(rot)-z*sin(rot))/14.288,v+r*(z*cos(rot)+x*sin(rot))/11.95) for x,z in bird[:-1]],white,.007)
    tesserae(layers)

def marquee():
    part('影 · 三角钢桁架与检修爬梯')
    for x in (-12.06,-9.54,-7.02):
        for y in (4.21,7.31):
            box((x,y,35.095),(.57,.62,.3),sill,.025)
            box((x,y,35.265),(.43,.47,.04),dark)
            for dx in (-.145,.145):
                for dy in (-.16,.16):
                    beam((x+dx,y+dy,35.28),(x+dx,y+dy,35.35),.038,pipe,6)
        bar((x,4.21,35.22),(x,4.21,40.92),.13,.15,pipe)
        bar((x,4.21,35.32),(x,7.31,35.32),.12,.1,dark)
        bar((x,4.21,40.56),(x,7.31,35.32),.105,.11,pipe)
        for k in range(3):
            z=35.32+1.31*k
            bar((x,4.21,z),(x,7.31-.775*k,z),.072,.072,pipe)
            bar((x,4.21,z+1.31),(x,7.31-.775*k,z),.07,.07,pipe)
    for z in (35.77,37.56,39.12,40.72):
        bar((-12.38,4.064,z),(-6.75,4.064,z),.164,.106,dark)
        for x in (-12.06,-9.54,-7.02):
            box((x,4.064,z),(.246,.235,.19),pipe)
    # 独立笔画背面的小角码。
    for x,z in [(-11.79,36.54),(-9.87,36.61),(-8.54,39.45),(-8.21,37.98),(-7.88,36.27),(-11.71,40.11)]:
        near=min((35.77,37.56,39.12,40.72),key=lambda h:abs(h-z))
        bar((x,4.046,z),(x,4.046,near),.095,.144,dark)
    for x in (-12.06,-9.54):
        bar((x,7.31,35.32),(x+2.52,7.31,35.32),.1,.13,pipe)
        bar((x,4.21,35.32),(x+2.52,7.31,35.32),.083,.075,pipe)
    for x in (-7.29,-6.80):
        beam((x,4.47,35.26),(x,4.47,40.55),.034,pipe)
    for j in range(17):
        beam((-7.29,4.47,35.5+.30*j),(-6.8,4.47,35.5+.30*j),.024,dark)
    part('影 · 手工包边搪瓷铁字')
    # 拆成笔画焊接，方框中间留孔；端面压一圈较浅的卷边。
    def stroke(poly):
        def point(x,z,y):return (-12.40+.0475*x,y,41.41-.046*z)
        path=[point(x,z,3.68) for x,z in poly]
        extrude(path,(0,.31,0),aged('#A84F40','铁字'),.012)
        tube(path+[path[0]],.019,'#C6856A+m',8)
    for x,y,w,h,d in [(11,4,55,39,11),(9,63,57,25,9)]:
        stroke([(x,y),(x+w,y),(x+w,y+h),(x+w-d,y+h),(x+w-d,y+d),(x+d,y+d),(x+d,y+h),(x,y+h)])
        stroke([(x+d,y+h-d),(x+w-d,y+h-d),(x+w-d,y+h),(x+d,y+h)])
    stroke([(22,20),(55,20),(55,27),(22,27)])
    stroke([(1,48),(74,48),(74,59),(1,59)])
    stroke([(28,42),(44,42),(44,49),(28,49)])
    stroke([(31,88),(45,88),(45,115),(42,123),(36,126),(24,126),(21,114),(31,114)])
    stroke([(13,90),(25,95),(8,121),(-2,114)])
    stroke([(50,96),(59,88),(70,101),(62,111)])
    for i,(x,y) in enumerate([(69,28),(70,65),(67,107)]):
        if i==2:
            x=73
        stroke([(x,y),(x+32+i*4,y-32-i*2),(x+44+i*4,y-23-i*2),(x+11,y+11)])


def crown():
    # 放映楼的八折悬挑底梁，窗框沿倒斜立面插值。
    part('天台 · 八角挑楼')
    cx,cy=-20.39,8.88
    base=[(-.62,-1),(.62,-1),(1,-.62),(1,.62),(.62,1),(-.62,1),(-1,.62),(-1,-.62)]
    def ring(r,z):return [(cx+x*r,cy+y*r,z) for x,y in base]
    def solid(r1,z1,r2,z2,c):
        mesh(ring(r1,z1)+ring(r2,z2),
             [(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]+[tuple(range(7,-1,-1)),tuple(range(8,16))],c)
    solid(3.26,34.94,3.26,36.98,cement)
    solid(3.24,36.98,5.93,39.73,sill)
    solid(5.93,39.73,5.90,40.097,bone)
    solid(5.8,40.097,5.8,40.138,'#5E605B+s')
    # 机房地坪切缝，与折角平面相交的部分收成梯形。
    for j in range(18):
        y0=-5.586+.62*j
        y1=y0+.606
        a0=min(5.57,9.023-abs(y0))
        a1=min(5.57,9.023-abs(y1))
        for s in (-1,1):
            for k in range(9):
                a,b=.62*k+.006,.62*k+.613
                if a>=max(a0,a1):continue
                path=[(a,y0),(b,y0),(b,y1),(a,y1)]
                # 边缘瓷砖按八边形边界裁切。
                raw=path;path=[]
                for i,(u,v) in enumerate(raw):
                    u0,v0=raw[i-1]
                    r0=a0+(a1-a0)*(v0-y0)/.606-u0
                    r=a0+(a1-a0)*(v-y0)/.606-u
                    if (r0<0)!=(r<0):
                        path.append(interpolate((u0,v0),(u,v),r0/(r0-r)))
                    if r>=0:path.append((u,v))
                if len(path)>2:
                    extrude([(cx+s*u,cy+v,40.137) for u,v in path],(0,0,.008),
                            ('#888B81','#898A7E','#848876','#818677')[(17*k+j*j)%4])
    solid(5.59,43.40,5.53,43.93,bone)
    solid(5.46,43.93,5.46,44.04,dense)
    solid(5.565,43.95,5.565,44.02,pipe)
    lo,hi=ring(5.59,40.14),ring(5.3,43.4)
    for k,(u,v) in enumerate(base):
        def f(a,t):
            return interpolate(interpolate(lo[k-1],lo[k],a),interpolate(hi[k-1],hi[k],a),t)
        n=2 if k%2==0 else 5
        for j in range(n+1):
            bar(f(j/n,0),f(j/n,1),.128,.125,frame)
            bar(f(j/n,0),f(j/n,1),.047,.145,lip)
            if j<n:
                pts=[f(j/n,0),f((j+1)/n,0),f((j+1)/n,1),f(j/n,1)]
                extrude(pts,(-.014*(u+base[k-1][0]),-.014*(v+base[k-1][1]),0),pane[(j+k*2)%5])
        for t in (.02,.76,.979):bar(f(0,t),f(1,t),.145,.13,frame)
        if k in (1,3,5,7):
            a,b=f(0,.025),f(1,.025)
            bar(a,b,.36,.064,timber)
            a=(cx+.935*(a[0]-cx),cy+.935*(a[1]-cy),40.145)
            b=(cx+.935*(b[0]-cx),cy+.935*(b[1]-cy),40.145)
            rail(a,b,h=.914,n=5,c=pipe)
        # 转角包柱由混凝土托臂一直折进女儿墙。
        a,b=-v*.215,u*.215
        extrude([(cx+r*u-a,cy+r*v-b,z) for r,z in (
            (3.19,36.62),(6.13,39.61),(5.77,43.97),(5.05,43.97),
            (5.42,39.94),(3.19,37.42))],(2*a,2*b,0),bone,.018)
    part('机务室 · 胶片盘、双机和操纵台')
    lamp('放映间照度',(-23.27,7.63,43.064),114,size=2.7)
    for x in (-22.35,-19.92):
        box((x,8.24,40.28),(.78,.94,.28),dark,.04)
        box((x,8.24,40.8),(.38,.62,.86),slate,.08)
        box((x,8.2,41.39),(.55,1.05,.55),jade,.052)
        box((x,8.79,41.4),(.72,.51,.62),dark,.07)
        # 弧光灯箱的散热鳍片、侧开检修板和柱脚。
        for s in (-1,1):
            for j in range(7):box((x+.364*s,8.6+j*.062,41.48),(.021,.028,.29),black)
            for y in (7.885,8.572):
                beam((x+.318*s,y,40.268),(x+.318*s,y,40.323),.037,frame,6)
            box((x+s*.194,8.24,40.817),(.023,.56,.682),dark,.009)
            for i in range(7):box((x+s*.219,8.24,40.604+i*.056),(.041,.421,.018),slate)
            box((x+s*.278,8.19,41.386),(.032,.893,.453),dark,.014)
            box((x+s*.294,8.19,41.386),(.026,.819,.411),jade,.012)
            for y in (7.842,8.527):
                for z in (41.218,41.553):
                    beam((x+s*.297,y,z),(x+s*.324,y,z),.019,lip,8)
            box((x+s*.315,8.414,41.43),(.018,.247,.131),lip,.006)
            label('长 江',(x+s*.326,8.414,41.452),.044,black,angle=s*pi/2,font='song',depth=.003)
            label('35 型',(x+s*.326,8.414,41.392),.029,black,angle=s*pi/2,font='hei',depth=.003)
            for i in range(3):
                y=8.313+i*.085
                beam((x+s*.307,y,41.279),(x+s*.342,y,41.279),.031,dark,16)
                beam((x+s*.342,y,41.279),(x+s*.356,y,41.279),.021,red if i==0 else ivory,16)
            for z,y,r in [(41.379,8.071,.127),(41.237,7.931,.049),(41.537,7.968,.05)]:
                beam((x+s*.307,y,z),(x+s*.348,y,z),r,dark,26)
                beam((x+s*.345,y,z),(x+s*.369,y,z),r*.886,lip,26)
                beam((x+s*.369,y,z),(x+s*.391,y,z),r*.313,slate,14)
                if r>.1:
                    for i in range(12):
                        a=tau*i/12
                        beam((x+s*.365,y+.087*cos(a),z+.087*sin(a)),
                             (x+s*.372,y+.087*cos(a),z+.087*sin(a)),.008,dark,8)
            bar((x+s*.362,8.119,41.395),(x+s*.393,8.188,41.542),.023,.023,slate)
            beam((x+s*.392,8.188,41.542),(x+s*.482,8.188,41.542),.022,red,12)
        for i in range(8):
            y=7.38+.028*i
            beam((x,y,41.46),(x,y+.014,41.46),.165,slate,36)
        for y,l,r,c in [(7.66,.28,.157,dark),(7.41,.11,.123,frame),(7.36,.04,.086,light)]:
            beam((x,y,41.46),(x,y-l,41.46),r,c,24)
        for y in (7.74,8.62):
            bar((x,8.2,41.47),(x,y,42.03),.09,.09,slate)
            beam((x-.17,y,42.03),(x+.17,y,42.03),.294,umber,48)
            for s in (-1,1):
                def at(d):return (x+s*d,y,42.03)
                beam(at(.17),at(.201),.115,slate,32)
                beam(at(.2),at(.226),.064,lip,20)
                beam(at(.226),at(.242),.034,dark,8)
                def r_pt(a,r,dp=.174):
                    return (x+s*dp,y+r*cos(a),42.03+r*sin(a))
                for j in range(6):
                    a=tau*j/6
                    extrude([r_pt(a+q,r) for q,r in ((-.39,.101),(-.113,.324),(.113,.324),(.39,.101))],
                            (s*.023,0,0),slate,.004)
                for r,c,d in ((.321,slate,.023),(.343,lip,.007),(.101,lip,.006)):
                    tube([r_pt(tau*j/52,r,.187) for j in range(53)],d,c,10)
        tube([(x-.164,8.99,41.131),(x-.311,9.11,41.02),(x-.39,9.09,40.232),
              (x-.415,9.003,40.173),(x-.637,8.652,40.171),(x-.613,8.016,40.169),
              (x-.513,7.743,40.169),(x-.27,7.739,40.172)],.018,black,10)
        box((x-.271,7.739,40.17),(.118,.145,.053),slate,.007)
        fluorescent(x,8.36,43.32)
    box((-20.43,11.41,40.935),(5.95,1,.095),timber,.015)
    for x in (-23.22,-20.3,-17.65):
        box((x,11.41,40.527),(.3,.9,.812),jade)
        for j in range(3):beam((x,11.4,40.985+.111*j),(x,11.4,41.09+.111*j),.34,slate,28)
        box((x+.67,11.29,41.013),(.417,.34,.053),ivory,.007)
        box((x+.68,11.309,41.049),(.287,.248,.023),red,.005,rot=.24)
    for x in (-22.77,-19.915):
        beam((x,9.607,40.146),(x,9.607,40.204),.242,dark,24)
        beam((x,9.607,40.19),(x,9.607,40.653),.046,frame)
        beam((x,9.607,40.645),(x,9.607,40.732),.219,timber,24)
        tube([(x-.181,9.607,40.682),(x-.181,9.853,40.73),(x-.181,9.853,41.02),
              (x+.181,9.853,41.02),(x+.181,9.853,40.73),(x+.181,9.607,40.682)],.025,pipe)
        box((x,9.872,41.058),(.47,.082,.194),timber,.031)
    part('天台 · 风井和天线')
    block(-13.5,-5.5,14.2,19.7,34.94,37.15,sill)
    block(-13.7,-5.3,14,19.9,37.15,37.38,bone,.02)
    for i in range(3):
        x=-12.22+2.72*i
        box((x,14.125,36.12),(1.92,.15,1.38),dark)
        for j in range(10):box((x,14.01,35.56+j*.123),(1.81,.18,.047),slate)
    rail((-26.85,2.59,34.94),(-2.25,2.59,34.94),.64,c=pipe)
    rail((-2.25,2.59,34.94),(-2.25,21.83,34.94),.64,c=pipe)
    for k in range(3):
        x=-4.94+k*.92
        y=4.8+1.45*k
        h=38.35+.91*k
        box((x,y,35.065),(.49,.55,.25),sill)
        beam((x,y,35.16),(x,y,h),.051,dark)
        beam((x-1,y,h),(x+1,y,h),.025,pipe)
        for i in range(8):
            u=x-.98+i*.272;w=.51-i*.034
            beam((u,y-w,h+.024),(u,y+w,h+.024),.017,slate,6)
        tube([(x-.16,y,h),(x-.25,y-.07,h-.2),(x+.05,y,h-.43),(x+.05,y,35.12),(x,14.2,35.04)],.016,black)

def tunnel():
    part('铁路层 · 穿堂、拱券与门洞')
    block(-27,-2,9.46,22,15.52,22.19,dense)
    block(-27,-2,2.72,9.46,22.03,22.53,dense)
    for j in range(7):
        x=-26.5+3.94*j
        box((x,9.36,18.64),(.36,.39,6.24),sill)
        box((x,6.4,21.87),(.43,6.24,.39),sill)
        if j<6:
            fluorescent(x+1.62,8.93,21.88,2.39)
            for xx in (x+.82,x+2.42):
                beam((xx,8.93,21.88),(xx,8.93,22.07),.017,pipe)
    for z in (18.5,18.76,19.01,20.98):
        beam((-27,9.08,z),(-2,9.08,z),.06,dark)
    for x in (-27,-2.67):
        for s in (-1,1):
            edge=3.81 if s<0 else 3.28
            section=[(edge,15.52),(edge,22.45),(0,22.45),(0,21.61)]
            section+=[(1.49+1.31*sin(pi*i/32),20.30+1.31*cos(pi*i/32)) for i in range(17)]
            section.append((2.8,15.52))
            extrude([(x,6.5+s*y,z) for y,z in section],(.67,0,0),cement,.014)
    # 正面照相方向也留出完整拱形的侧开口。
    pts=[(-12.91,15.52),(-12.91,22.20),(-2.0,22.20),(-2,21.29)]
    pts+=[(-10.35-1.63*sin(pi*i/48),19.66+1.63*cos(pi*i/48)) for i in range(25)]
    pts.append((-11.98,15.52))
    extrude([(x,2.417,z) for x,z in pts],(0,.968,0),cement,.021)
    block(-2.67,-2,2.417,2.73,15.52,21.31,cement)
    block(-17.12,-12.81,2.62,3.4,15.52,16.06,cement)
    block(-17.12,-12.81,2.62,3.4,21.27,22.16,cement)
    block(-17.09,-12.81,3.53,3.65,16.04,21.28,umber)
    frame_grid(-17.14,-12.89,2.795,16.06,21.28,5,3)
    for i in range(6):
        box((-16.65+i*.63,3.29,18.955),(.594,.04,4.46),['#514B44','#61574D','#464744'][i%3])
    rail((-17.49,2.04,15.51),(-2.17,2.04,15.51),.56,10,c=slate)

def fins():
    part('门厅 · 通高钢窗、四榀斜挑肋')
    block(-27,-24.53,2.19,3.41,15.52,35.03,aged('#9AADAA','灰塑'),.016)
    for j in range(14):
        z=15.54+1.383*j
        for k in range(2):
            x=-26.388+1.214*k
            box((x,2.18,z+.684),(1.199,.053,1.365),aged('#A9BEB2','灰塑'),.008)
            if j%3==0:wash_marks(x,2.15,z+1.364,.73,.92,12*k+j)
    block(-24.53,-17.02,2.89,3.46,33.91,34.84,sill)
    block(-24.53,-17.02,2.89,3.52,15.52,16.07,cement)
    block(-24.53,-17.02,3.56,3.68,15.52,22.04,umber)
    block(-24.53,-17.02,3.57,3.66,22.04,22.53,sill)
    block(-17.55,-16.98,2.58,3.51,15.53,34.71,cement)
    for i in range(4):
        x=-24.45+i*2.383
        path=[(1.396,15.53),(1.396,34.91),(2.612,34.61),(3.53,34.58),(3.53,15.53)]
        extrude([(x-.218,y,z) for y,z in path],(.436,0,0),aged('#D1C7B8','灰塑'),.018)
        for z in (19.9,24.4,28.94,33.3):
            box((x,1.39,z),(.406,.014,.017),dense)
            wash_marks(x,1.393,z,.28,.945,i+int(z))
            for s in (-1,1):
                box((x+.218*s,2.302,z),(.021,1.781,.02),dense)
                for y in (1.653,2.566):
                    beam((x+s*.208,y,z-.223),(x+s*.224,y,z-.223),.039,dense,12)
        if i<3:
            x0=x+.21;x1=x+2.383-.21
            if i==2:
                frame_grid(x0,x1,3.095,19.58,33.91,2,9)
                frame_grid(x0,x1,3.095,16.07,17.05,2,1)
                frame_grid(x0,x1,3.095,17.11,19.52,2,1)
                for u in (-18.61,-18.375):
                    beam((u,2.948,17.97),(u,2.948,18.57),.027,lip)
                    for z in (17.99,18.55):
                        beam((u,2.948,z),(u,3.095,z),.016,frame)
            else:frame_grid(x0,x1,3.095,16.07,33.91,2,12)
    from finekit import _texts
    label('工人电影院',(-25.78,2.109,26.09),1.567,'#AB4A37+s',True,font='kai',depth=.092,aspect=1.15)
    _texts[-1][0].data.offset=.012
    # 从钢窗外能看见真实的中庭栏杆、逐层休息廊和挑空。
    # 西墙只盖住铁路拱顶以上，隧道沿 X 两头完全贯通。
    block(-27,-26.61,3.41,22,22.3,34.66,mint)
    block(-17.32,-17.02,3.41,21.93,22.53,34.66,mint)
    for z in (22.53,26.45,30.37):
        if z>22.55:block(-26.61,-17.32,5.02,21.76,z-.27,z,sill)
        rail((-26.41,5.16,z),(-17.46,5.16,z))
        for x in (-24.28,-20.26):
            box((x,7.34,z+.473),(2.59,.62,.134),timber,.028)
            box((x,7.59,z+.77),(2.59,.09,.56),timber,.025)
            for dx in (-1.08,1.08):
                box((x+dx,7.33,z+.23),(.078,.46,.46),jade)
        for y in (7.88,12.89,18.08):
            box((-25.5,y,z+1.96),(.46,.49,3.92),cement)
    block(-27,-2,21.65,22,22.16,34.65,sill)
    block(-27,-2,2.34,22,34.47,34.94,cement)
    block(-27.06,-1.94,2.24,22.05,34.91,34.975,bone)
    # 东走道有三层采光窗，窗台向巷内伸出，外框收于两端落水立管之间。
    part('东廊 · 翻窗、水泥窗楣和检修格栅')
    block(-2.46,-2.07,2.68,5.114,22.17,34.54,cement)
    block(-2.46,-2.07,8.972,11.49,22.17,34.54,cement)
    for i,(a,b) in enumerate(((22.17,26),(26,30),(30,34.54))):
        lo=a+.948;hi=b-.658
        block(-2.46,-2.07,5.114,8.972,a,lo,cement)
        block(-2.46,-2.07,5.114,8.972,hi,b,cement)
        frame_grid(5.114,8.972,-2.319,lo,hi,4,2,True,102+i)
        block(-2.177,-1.835,4.95,9.123,hi+.012,hi+.148,sill,.011)
        block(-1.952,-1.827,4.96,9.112,hi-.024,hi+.02,lip,.006)
        for yy in (5.067,9.029):
            block(-2.134,-1.992,yy-.059,yy+.059,lo-.114,hi+.137,bone,.008)
        # 内侧木靠凳与局部的暗色门扇，只经过个别窗格。
        if i==1:
            box((-4.36,6.85,a+.462),(.527,2.636,.087),timber,.022)
            for yy in (5.762,7.983):
                box((-4.36,yy,a+.228),(.43,.087,.456),dark)
            for j in range(3):
                box((-4.58,6.85,a+.566+.123*j),(.089,2.636,.087),timber,.018)
        else:
            box((-4.837,6.39,a+1.183),(.12,1.386,2.371),umber)
            box((-4.756,6.39,a+1.183),(.067,1.271,2.188),jade)
            box((-4.719,6.39,a+1.64),(.049,.846,.642),pane[2])
    block(-2.46,-2.07,11.49,21.75,22.17,23.91,cement)
    block(-2.46,-2.07,11.49,21.75,32.93,34.52,cement)
    for i in range(5):
        y=11.62+i*2.48
        box((-2.127,y,28.42),(.781,.31,10.49),bone,.014)
        if i==1:
            frame_grid(y+.13,y+2.35,-2.348,23.91,25.94,2,1,True)
            frame_grid(y+.13,y+2.35,-2.348,26.05,28.48,2,1,True)
            frame_grid(y+.13,y+2.35,-2.348,28.53,32.93,2,3,True)
            for yy in (y+1.134,y+1.332):
                tube([(-2.347,yy,26.9),(-2.19,yy,26.9),(-2.19,yy,27.35),(-2.347,yy,27.35)],.024,lip)
            block(-2.47,-.876,y-.17,y+2.65,25.81,26,cement,.018)
            rail((-.95,y-.1,26),(-.95,y+2.585,26))
            for yy in (y-.1,y+2.585):
                rail((-2.152,yy,26),(-.95,yy,26))
                bar((-2.127,yy,24.78),(-1,yy,25.81),.121,.162,pipe)
        elif i!=4:frame_grid(y+.13,y+2.35,-2.348,23.91,32.93,2,6,True)
    for z in (26,30):
        block(-5.3,-2.43,3.08,21.65,z-.19,z,dense)


def bridge(x,a,b,z,w,covered=False):
    part('街桥 · '+{17.1:'往三角地',7.9:'往冰室',4:'往儿童商场'}[z])
    block(x-w/2,x+w/2,a,b,z-.26,z-.04,cement,.012)
    n=ceil((b-a)/.81)
    for j in range(n):
        y=a+(b-a)*j/n
        block(x-w/2,x+w/2,y,y+(b-a)/n-.009,z-.041,z,dense)
    for s in (-1,1):
        u=x+s*(w/2-.067)
        box((u,(a+b)*.5,z-.25),(.219,b-a,.39),sill,.015)
        rail((u,a,z),(u,b,z),c=jade)
        box((u,(a+b)*.5,z+.048),(.163,b-a,.117),sill)
    if not covered:return
    part('冰室引桥 · 瓦楞铁皮、檩条和天沟')
    r=w/2+.155
    for s in (-1,1):
        u=x+s*(w/2-.095)
        box((u,(a+b)/2,z+2.55),(.12,b-a,.137),pipe)
        for i in range(4):
            v=a+.17+i*(b-a-.34)/3
            box((u,v,z+1.255),(.128,.123,2.68),pipe,.008)
            bar((u,v,z+2.18),(u-.46*s,v,z+2.586),.064,.079,pipe)
            if s==-1:
                bar((x-r,v,z+2.59),(x,v,z+2.817),.092,.097,pipe)
                bar((x+r,v,z+2.59),(x,v,z+2.817),.092,.097,pipe)
        beam((x+s*r,a,z+2.583),(x+s*r,b,z+2.583),.059,slate)
        pts=[(x+s*r*j/120,a-.07,z+2.89-.237*j/120+.025*cos(j*pi*.33333)) for j in range(121)]
        poly=pts+[(u,v,q-.011) for u,v,q in pts[::-1]]
        extrude(poly,(0,b-a+.137,0),'#8A9191+m')
        for i in range(1,4):
            v=a+(b-a)*i/4
            bar((x,v,z+2.917),(x+s*r,v,z+2.679),.052,.027,slate)
    beam((x,a-.08,z+2.9),(x,b+.08,z+2.9),.049,slate)

def posters():
    # 两幅自绘剪纸式电影海报。分层金属相框、薄纸和压玻璃独立。
    part('售票处 · 自绘海报窗')
    for j,x in enumerate((-16.315,-13.804)):
        y=2.11
        z=11.23;w=2.315;h=3.41
        sepia=('#48423E','#75483B')[j]
        paper=('#B2A286','#D9BE95')[j]
        middle=('#736E60','#AA785F')[j]
        box((x,y+.117,z),(w,.17,h),dark,.019)
        box((x,y+.023,z),(w-.11,.028,h-.11),lip)
        box((x,y,z),(w-.18,.022,h-.18),paper)
        for s in (-1,1):
            box((x+s*(w/2-.042),y,z),(.084,.117,h),frame,.012)
            box((x,y,z+s*(h/2-.042)),(w,.117,.084),frame,.012)
            for t in (-1,1):
                beam((x+s*1.111,y-.06,z+1.648*t),(x+s*1.111,y-.085,z+1.648*t),.017,slate,8)
        def pict(path,c,k=0):
            extrude([(x+u,y-.014-k*.0013,z+v) for u,v in path],(0,.0016,0),c)
        def oval(x0,z0,a,b,c,k):
            pict([(x0+a*cos(tau*t/40),z0+b*sin(tau*t/40)) for t in range(40)],c,k)
        pict([(-.961,-.733),(.961,-.733),(.961,1.44),(-.961,1.44)],middle)
        oval(.32,.759,.54,.54,'#C28E68' if j else paper,1)
        if not j:
            for i in range(3):
                pict([(-.96,-.75),(-.96,.261-.26*i),(-.63,.73-.351*i),(-.31,.61-.369*i),
                      (.04,.43-.289*i),(.61,.55-.312*i),(.96,.52-.44*i),(.96,-.75)],('#827C66',sepia,middle)[i],2+i)
            pict([(-.73,-.26),(-.55,.59),(-.43,-.24)],paper,5)
            pict([(-.52,-.25),(-.55,.43),(-.18,-.12)],paper,5)
            pict([(-.84,-.3),(.07,-.19),(-.12,-.42),(-.64,-.46)],sepia,5)
            for u,v in ((-.64,1.08),(-.38,.91)):
                pict([(u-.2,v+.13),(u+.01,v+.04),(u+.205,v+.162),(u,v-.049)],sepia,6)
        else:
            # 侧面剪影和衣领
            pict([(-.92,-.78),(-.79,-.21),(-.15,.064),(.094,.159),(.63,-.15),(.903,-.78)],sepia,2)
            oval(-.19,.694,.61,.716,sepia,2)
            pict([(-.36,.55),(-.216,.876),(.093,1.18),(.38,1.042),(.412,.773),(.543,.547),
                  (.426,.496),(.407,.424),(.363,.404),(.401,.351),(.361,.207),(.11,.222),
                  (.018,-.109),(-.357,.069)],paper,3)
            pict([(.113,.745),(.35,.69),(.246,.66)],sepia,4)
            pict([(-.398,.153),(-.129,-.1),(.02,-.523),(-.56,-.044)],middle,4)
            pict([(.078,.142),(.339,-.062),(.021,-.512)],middle,4)
        label(('渡 口','春风又绿')[j],(x,y-.032,z-1.062),.364,sepia,font='kai',depth=.004,aspect=.865)
        label('工人文化宫 放映队',(x,y-.031,z-1.385),.095,sepia,font='fang',depth=.004)
        from finekit import mat
        glass=mat('#414444+g')
        glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.072
        box((x,y-.056,z),(w-.136,.009,h-.118),glass)

def ticket():
    # 柜台按露台标高上方 1.14 米落位，上部过梁保持原始天际线。
    dz=-.743
    part('售票处 · 拼砖台基和磨石檐口')
    wall='#C8AE8F+t'
    block(-17.87,-2.85,2.235,2.82,7.9,9.74+dz,wall)
    block(-17.87,-2.85,2.21,2.86,13.16,14.89,wall)
    block(-17.87,-12.46,2.22,2.82,9.74+dz,13.16,wall)
    block(-17.87,-2.85,2.149,2.74,7.9,8.29,dense)
    block(-17.87,-2.85,2.197,2.73,13.07,13.22,lip)
    block(-17.87,-2.85,2.003,2.46,14.80,14.99,dense)
    for i in range(3):
        label('售票处'[i],(-11.84+i*1.402,2.172,13.968),1.067,red,font='kai',depth=.097)
    for j in range(4):
        u=-12.364+j*3.143
        block(u-.109,u+.109,2.235,2.775,9.74+dz,13.16,wall)
    for j in range(3):
        u=-10.7925+j*3.143
        part('售票处 · '+str(j+3)+' 号窗')
        box((u,2.268,9.703+dz),(3.109,1.19,.145),sill,.018)
        box((u,1.698,9.629+dz),(3.02,.084,.113),lip)
        for s in (-1,1):
            box((u+1.388*s,2.393,11.41+dz/2),(.125,.318,3.401-dz),frame,.01)
            box((u+s*1.379,2.22,11.41+dz/2),(.059,.047,3.364-dz),lip)
            box((u+s*1.519,3.54,10.89+dz),(.069,1.4,2.27),timber)
            bar((u+s*1.015,2.308,8.438),(u+s*1.015,1.748,8.881),.073,.058,pipe)
        # 上格编号玻璃、下格防护圆钢、对话喇叭孔、取票小口与开票簿。
        box((u,2.419,12.497),(2.67,.048,.936),pane[2])
        for z in (13.015,11.963,9.808+dz):
            box((u,2.336,z),(2.763,.23,.112),frame)
            box((u,2.207,z),(2.763,.033,.055),lip)
        for k in range(-7,8):
            start=10.282+dz if abs(k)<=1 else 9.857+dz
            beam((u+k*.182,2.336,start),(u+k*.182,2.336,11.924),.018,lip,10)
        for z in (10.282+dz,10.377,11.773):beam((u-1.386,2.337,z),(u+1.386,2.337,z),.024,lip)
        for s in (-1,1):
            box((u+s*.802,2.504,10.875+dz/2),(1.063,.027,2.016-dz),pane[4])
        box((u,2.52,11.10+dz/2),(.526,.032,1.63-dz),pane[3])
        box((u,2.361,9.795+dz),(.573,.86,.053),dark,.012)
        box((u-.079,2.302,9.832+dz),(.231,.195,.019),ivory)
        box((u-.072,2.219,9.845+dz),(.217,.012,.008),red)
        # 凸字有真实挂脚，尾窗留作非营业窗。
        if j!=2:
            label(str(j+3),(u,2.373,12.474),.581,'#FCE6BC*0.45',font='song',depth=.039)
        else:
            fluorescent(u,2.89,12.938,1.81)
            box((u+.678,2.241,10.585),(.924,.049,.354),bone)
            label('暂停服务',(u+.678,2.205,10.585),.154,red,font='fang',depth=.009)
        box((u,3.009,9.553+dz),(2.914,1.12,.1),timber)
        box((u-.92,3.027,9.765+dz),(.405,.28,.329),timber)
        for dx in (-1.155,1.155):
            box((u+dx,3.27,9.147+dz),(.105,.085,.79),frame)
            bar((u+dx,3.27,9.222+dz),(u+dx,3.5,9.512+dz),.065,.061,pipe)
        for i in range(2):
            box((u+.695,3.164,9.655+.102*i+dz),(.48,.341,.102),[bone,ochre][i])
        box((u+.57,4.58,10.84),(.99,.098,1.1),timber)
        for i in range(3):
            box((u+.57,4.505,10.388+.252*i),(.782,.056,.129),bone)
        # 票价牌、圆形通话网、红色告示和小票组成窗口前景。
        box((u-.817,2.287,9.652),(.823,.062,.623),frame,.014)
        box((u-.817,2.25,9.652),(.775,.015,.572),ivory)
        for k,(msg,col,h) in enumerate([('今日放映',red,.101),('渡 口',umber,.083),('春风又绿',umber,.083)]):
            label(msg,(u-.817,2.235,9.811-k*.166),h,col,font='kai',depth=.006)
        for zz in (9.56,9.718):box((u-.817,2.238,zz),(.64,.006,.009),red)
        beam((u,2.248,9.737),(u,2.34,9.737),.147,frame,28)
        beam((u,2.198,9.737),(u,2.25,9.737),.121,lip,28)
        for i in range(-3,4):
            for k in range(-3,4):
                if k*k+i*i>10:continue
                dx=i*.031;zz=9.737+k*.031
                beam((u+dx,2.196,zz),(u+dx,2.198,zz),.0102,dark,7)
        if j==1:
            box((u+.733,2.291,9.808),(.51,.022,.72),'#A73B2A+s')
            label('一人一票',(u+.733,2.268,9.81),.124,ivory,True,font='kai',depth=.006)
        lamp('售票窗照明',(u,3.68,11.634),33 if j!=2 else 62,size=1.25)
    block(-12.46,-2.82,2.77,8.74,7.912,8.032,dense)
    block(-12.46,-2.82,4.644,4.93,8.021,14.89,mint)
    posters()
    part('售票处 · 露台和檐下栏')
    block(-17.976,-2.08,.363,2.548,7.56,7.885,sill,.022)
    for i in range(23):
        a=-17.976+i*.691
        block(a,a+.684,.372,2.269,7.867,7.90,cement)
    for x0,x1 in ((-17.856,-8.277),(-5.723,-2.227)):
        rail((x0,.504,7.9),(x1,.504,7.9),1.135)
    rail((-2.227,.504,7.9),(-2.227,2.582,7.9))
    for x in (-16.405,-13.021,-9.625,-5.97,-2.836):
        bar((x,2.487,6.31),(x,.721,7.564),.146,.178,dense)

def stair():
    part('消防梯 · 槽钢、回转平台和外栏')
    # 窄巷中四跑交替折返。由一层上行，平台单独落柱。
    lo=-.502
    hi=4.03
    for x in (-1.731,4.645):
        for y in (9.596,11.461):
            box((x,y,6.01),(.122,.133,12.05),dark)
            box((x,y,.135),(.34,.376,.27),dense)
            box((x,y,.292),(.231,.26,.047),pipe)
    for j in range(5):
        left=(j%2==0)
        z=j*2.971+.065
        x=lo if left else hi
        end=-1.987 if left else 4.785
        block(x,end,9.425,11.636,z-.186,z,slate)
        for y in (9.472,11.588):rail((x,y,z),(end,y,z),c=pipe)
        if not left:rail((end,9.472,z),(end,11.588,z),c=pipe)
        if j==4:
            rail((x,10.535,z),(x,9.484,z),c=pipe)
            break
        y=9.989 if left else 11.052
        x1=hi if left else lo
        for k in range(17):
            px=x+(x1-x)*(k+.5)/17
            zz=z+(k+1)*2.971/17
            box((px,y,zz-.04),(.282,1.023,.082),slate)
            box((px-.129*(1 if left else -1),y,zz),(.032,1.019,.021),pipe)
        for s in (-1,1):
            yy=y+s*.475
            bar((x,yy,z-.081),(x1,yy,z+2.89),.079,.194,dark)
            rail((x,yy,z+.075),(x1,yy,z+3.043),c=pipe)
        if j==0:rail((x,10.538,z),(x,11.606,z),c=pipe)
    part('消防梯 · 镀锌落水管')
    for y in (4.47,8.782):
        tube([(-2.033,y,15.447),(-1.877,y,15.312),(-1.841,y,14.96),(-1.841,y,.435),(-1.605,y,.176)],.076,slate,12)
        for j in range(6):
            z=1.54+j*2.272
            box((-1.977,y,z),(.183,.072,.12),dark)
            beam((-1.841,y,z-.04),(-1.841,y,z+.04),.097,pipe,12)


def lower():
    part('裙房 · 框架、梁与承台')
    block(-27,-2,2.386,22,-.24,.04,sill)
    block(-27,-2,2.8,22,3.72,4,cement)
    block(-27,-2,2.762,22,7.603,7.9,cement)
    block(-27,-18.03,2.77,21.67,11.31,11.6,cement)
    block(-27,-2,1.787,22,14.91,15.52,sill,.017)
    block(-27,-2,1.766,2.04,14.998,15.527,cement,.02)
    block(-27,-26.69,2.666,21.88,0,14.94,mint)
    block(-27,-2.05,21.67,22,0,14.94,cement)
    for x in (-26.72,-22.31,-18.04,-12.956,-7.93,-2.503):
        for y in (7.1,14.18,20.986):
            box((x,y,7.49),(.49,.534,14.98),cement,.028)
            box((x,y,14.598),(.69,.782,.622),sill)
        box((x,12.35,14.531),(.58,18.69,.768),dense)
    for x in (-26.66,-22.338,-18.021,-12.967,-7.91,-2.548):
        top=15.05 if x<-17 or x>-3 else 7.611
        box((x,2.47,top/2),(.636,.824,top),cement,.019)
        box((x,2.429,.38),(.694,.883,.76),sill,.014)
    for j,(a,b) in enumerate(((.04,3.72),(4,7.603),(7.9,11.31),(11.6,14.91))):
        part('裙房 · '+['首层资料室','二层门厅','三层茶座','四层办公室'][j])
        row=(-26.37,-22.338,-18.021,-12.967,-7.91,-2.548)
        for i in range(5 if j<2 else 2):
            l=row[i]+(.01 if i==0 else .301)
            r=row[i+1]-.301
            bottom=(a+.052 if (j==0 and i==3) or (j==1 and i==1) else a+.658)
            top=b-.463
            block(l,r,2.302,2.806,a,bottom,mint)
            block(l,r,2.302,2.806,top,b,bone)
            frame_grid(l,r,2.546,bottom,top,4,2,seed=i+10*j)
            if i%2==0:
                box(((l+r)/2,5.51,a+1.17),(r-l-.35,.421,2.34),umber)
                for k in range(4):
                    box(((l+r)/2,5.20,a+.25+.571*k),(r-l-.32,.312,.052),timber)
            elif j==2:fluorescent((l+r)/2,3.65,b-.08,1.94)
        if j<2:
            box((-13.92,9.2,a+1.92),(22.4,.245,3.84),mint)
        else:
            box((-18.098,8.45,(a+b)*.5),(.215,11.621,b-a),mint)
        box((-22.26,2.218,b+.071),(9.57,.352,.244),bone,.01)
        # 沿东侧防火梯开检修门，首层及三层为全高采光。
    part('东巷 · 侧窗、疏散门')
    block(-2.396,-2.042,2.55,3.31,.04,14.93,mint)
    block(-2.396,-2.042,21.05,21.93,.04,14.93,mint)
    for j in range(3):
        z=.065+j*5.942
        end=.065+(j+1)*5.942 if j<2 else 14.91
        block(-2.4,-2.042,9.36,11.692,z+2.43,end,sill)
        frame_grid(9.41,11.64,-2.231,z+.055,z+2.43,2,1,True)
        block(-2.578,-1.958,9.34,11.76,z-.134,z,dense)
        for y in (10.38,10.67):
            beam((-2.108,y,z+.912),(-2.108,y,z+1.34),.022,lip)
    for y0,y1 in ((3.31,9.39),(11.68,21.05)):
        for i,(a,b) in enumerate(((.04,4),(4,7.9),(7.9,11.6),(11.6,14.91))):
            block(-2.4,-2.042,y0,y1,a,a+.834,mint)
            block(-2.4,-2.042,y0,y1,b-.57,b,cement)
            frame_grid(y0,y1,-2.234,a+.833,b-.57,6 if y0<8 else 9,2,True,deep=False)
    block(-2.165,-1.899,3.126,9.394,3.68,4.048,bone)
    block(-2.165,-1.899,3.126,9.394,7.58,7.932,bone)
    bridge(-19,-2.49,2.486,4,2.70)
    bridge(-7,-6.14,.373,7.9,2.70,True)
    for x in (-8.283,-5.717):
        beam((x,.371,8.95),(x,.518,9.035),.046,jade)
        beam((x,.371,8.383),(x,.518,8.422),.027,jade)
    bridge(-19,-8,1.294,17.1,2.36)
    block(-20.182,-17.511,1.224,3.148,16.817,17.097,sill)
    rail((-17.887,1.198,17.1),(-17.564,1.423,17.1))
    rail((-20.109,1.236,17.1),(-19.692,1.453,17.1))
    ticket()
    stair()

def auditorium():
    part('观众厅 · 银幕与片头')
    velour='#75382F+s'
    base='#4F2925+s'
    block(-16.981,-5.095,3.119,21.875,22.033,22.53,base)
    block(-26.63,-17.02,3.35,21.71,22.13,22.53,sill)
    block(-5.095,-2.098,3.16,21.769,22.171,22.53,dense)
    block(-5.163,-4.89,3.02,21.794,22.53,34.497,timber)
    block(-16.944,-5.149,3.125,4.992,22.528,23.25,timber)
    block(-16.918,-5.149,3.15,3.38,23.25,34.49,velour)
    block(-15.754,-6.167,3.38,3.59,24.337,29.414,black,.036)
    block(-15.614,-6.307,3.59,3.618,24.473,29.27,'#C9CFBE*0.75')
    xc=-10.96;zc=26.876
    def film(poly,c,y):
        extrude([(xc-u,3.62+y,zc+v) for u,v in poly],(0,-.001,0),c)
    film([(0,0),(.14,2.39),(4.645,2.39),(4.645,1.493)],'#9EA898*0.48',.001)
    for r in (1.89,2.037):
        path=[(xc+r*cos(tau*i/74),3.64,zc+r*sin(tau*i/74)) for i in range(75)]
        tube(path,.022,'#F2EDD9*1.3',6)
    box((xc,3.633,zc),(9.31,.006,.027),slate)
    box((xc,3.633,zc),(.027,.006,4.81),slate)
    label('5',(xc,3.645,zc),2.256,black,angle=pi,font='hei',depth=.015,aspect=1.21)
    for s in (-1,1):
        # 侧幕显式褶皱，落到台面。
        path=[(xc+s*(4.678+.022*i),3.705+.119*sin(i*tau/14),23.245) for i in range(56)]
        extrude(path+[(x,y-.031,z) for x,y,z in path[::-1]],(0,0,9.9),velour)
        box((xc+s*5.176,4.395,24.105),(.651,.67,1.71),dark,.023)
        for z,r in ((23.694,.21),(24.429,.155),(24.74,.062)):
            beam((xc+s*5.176,4.731,z),(xc+s*5.176,4.805,z),r,black,20)
    for i in range(4):
        z=31.67+i*.55
        box((xc,3.926,z),(11.725,.26,.565),velour,.038)
    # 钢丝轨下的幕布横楣、纵褶和两组台口灯。
    for j in range(6):
        u=xc-4.875+j*1.95
        top=[(u-.975+1.95*k/70,3.851+.055*sin(k*tau/10),31.84) for k in range(71)]
        pts=top+[(x,y,30.615-.37*sin(k*pi/70)) for k,(x,y,z) in enumerate(top)][::-1]
        # 非共面布片按褶皱逐条成面。
        faces=[(k,k+1,140-k,141-k) for k in range(70)]
        mesh(pts,faces,velour)
        tube([(x,y+.013,z+.025) for x,y,z in pts[71:]],.022,ochre)
    for s in (-1,1):
        for j in range(3):
            box((xc+s*5.329,5.106+j*.151,23.066-j*.229),(.814,.172,.168),timber,.008)
        lamp('侧幕暖光',(xc+s*4.617,4.182,30.29),102,size=1.45)
        for i in range(11):
            y=5.635+1.18*i
            xx=-16.956 if s==-1 else -5.177
            for k in range(3):
                box((xx,y,24.316+3.107*k),(.119,1.158,3.082),
                    ('#977354+s','#70513B+s','#7E5D44+s')[(i+2*k)%3],.012)
            for k in range(5):
                box((xx-.071*s,y+.195*k-.4,28.12),(.066,.042,5.175),timber)
        for z in (25.548,30.942,31.096):
            box(((-16.849 if s==-1 else -5.274),11.821,z),(.096,13.57,.074),ochre)
        # 两侧隔音门扇位于台口，灭灯后仍能看到出口。
        x=-16.798 if s==-1 else -5.327
        for u in (-1,1):
            yy=5.883+u*.434
            box((x,yy,23.68),(.129,.858,2.292),dark,.014)
            box((x-.071*s,yy,23.68),(.061,.778,2.201),base,.013)
            box((x-.11*s,yy,24.134),(.036,.482,.634),pane[1])
            beam((x-.141*s,yy-.21*u,23.42),(x-.141*s,yy-.21*u,23.79),.024,lip)
        box((x,5.883,25.042),(.195,.996,.266),dark)
        label('安全出口',(x-.119*s,5.883,25.045),.139,'#A6F9B0*1.28',angle=-s*pi/2,font='hei',depth=.009)
        for i in range(3):
            y=8.91+i*3.314
            box((x,y,26.67),(.322,.541,.912),black,.032)
            for j in range(12):
                box((x-.17*s,y,26.289+j*.068),(.048,.473,.022),slate)
    # 台口暗槽设引导灯和检修盖板。
    for i in range(19):
        box((xc-5.42+i*.598,5.008,22.892),(.583,.037,.674),timber,.007)
    for x in (xc-2.38,xc,xc+2.38):
        box((x,5.043,22.738),(.529,.04,.128),dark,.012)
        box((x,5.063,22.737),(.386,.027,.041),'#FFD08E*1.2')
    part('观众厅 · 池座和放映窗')
    for i in range(9):
        y=6.236+1.336*i
        z=22.53+.213*i
        if i:block(-16.968,-5.162,y-.668,y+.668,22.529,z,base)
        for s in (-1,1):
            xx=xc+s*5.199
            box((xx,y-.516,z+.004),(.912,.058,.014),'#D4A853*0.57')
            for j in range(7):
                x=xc+s*(.925+j*.567)
                box((x,y,z+.221),(.239,.256,.44),dark)
                box((x,y-.016,z+.417),(.496,.517,.095),velour,.042)
                bar((x,y+.185,z+.402),(x,y+.273,z+.865),.484,.107,'#974537+s')
                box((x,y+.273,z+.863),(.49,.125,.072),velour,.026)
                box((x+s*.255,y+.022,z+.437),(.051,.077,.418),dark)
                box((x+s*.255,y,z+.656),(.069,.425,.048),timber,.016)
                box((x,y+.351,z+.788),(.148,.035,.082),ochre,.008)
                if i>=6:
                    label(str(2*j+(1 if s<0 else 2)),(x,y+.374,z+.788),.043,black,angle=pi,font='hei',depth=.006)
                box((x,y+.341,z+.586),(.381,.044,.159),timber,.013)
            if i%3==1:
                xw=xc+s*(5.838 if s==1 else 5.991)
                box((xw-.106*s,y,z+1.745),(.217,.733,.466),timber)
                box((xw-.218*s,y,z+1.745),(.061,.637,.158),'#FFE1A6*1.7')
                lamp('走道壁灯',(xw-.31*s,y,z+1.758),13,(1,.585,.308),.732)
    block(-16.973,-5.162,17.592,21.796,22.516,24.447,base)
    block(-16.973,-5.162,18.67,18.953,24.446,25.719,timber)
    block(-16.973,-5.162,18.67,18.953,26.363,34.49,timber)
    for a,b in ((-16.973,-13.248),(-12.193,-9.846),(-8.791,-5.162)):
        block(a,b,18.67,18.953,25.716,26.366,timber)
    for x in (-12.722,-9.319):
        frame_grid(x-.52,x+.52,18.742,25.718,26.364,1,1)
        box((x,19.68,25.29),(.551,.715,1.687),dark,.051)
        beam((x,19.338,26.01),(x,19.041,26.01),.159,slate,20)
        beam((x,19.048,26.01),(x,18.998,26.01),.112,'#EDE8D2*3.7',20)
    for y in (6.38,9.925,13.47,17.015):
        box((xc,y,33.72),(11.73,.314,1.674),base)
        for x in (-12.404,-9.516):
            beam((x,y,31.509),(x,y,33.106),.039,slate)
        fluorescent(xc,y,31.534,3.658)
        lamp('观众厅散场灯',(xc,y,31.284),314,(1,.823,.62),3.31)

def build():
    lower()
    tunnel()
    fins()
    auditorium()
    mural()
    crown()
    marquee()
    expansion()
    frontage()

def frontage():
    part('售票处 · 分块墙砖、铜框和雨棚吊码')
    rnd=Random(16382)
    from finekit import _texts
    # 老式釉面条砖门楣，接缝中露出水泥灰底，拼角设包边和专用滴水线。
    for j in range(5):
        for k in range(34):
            x=-17.688+(k+.5)*.435
            z=13.218+(j+.5)*.313
            box((x,2.206+rnd.uniform(-.002,.002),z),(.427,.036,.305),
                rnd.choice(('#CDB598+t','#D0BCA5+t','#CBB497+t','#CCB99A+t')),.004)
    for x in (-17.663,-2.908):
        box((x,2.121,13.971),(.064,.253,1.684),frame,.007)
        for z in (13.331,14.591):
            beam((x,1.975,z),(x,2.013,z),.021,dark,6)
    for z in (13.246,14.755):
        box((-10.289,2.127,z),(14.732,.136,.063),frame,.004)
        box((-10.289,2.046,z),(14.731,.028,.031),lip,.005)
    # 拆下来的旧广告吊轨还在门楣上方，雨水从板缝排出。
    box((-10.368,1.972,14.828),(14.783,.111,.081),slate,.011)
    for j in range(11):
        x=-17.374+j*1.421
        box((x,2.038,14.811),(.114,.296,.186),pipe,.012)
        for dz in (-.045,.045):
            beam((x,1.888,14.81+dz),(x,1.863,14.81+dz),.02,lip,6)
        if j not in (4,5,6):
            wash_marks(x,2.182,14.709,.262,.985,j)
    for i in range(3):
        x=-10.793+i*3.143
        for dx in (-1.336,1.336):
            beam((x+dx,2.297,9.018),(x+dx,2.297,11.965),.039,pipe)
            for z in (9.161,10.35,11.802,12.825):
                beam((x+dx,2.202,z),(x+dx,2.174,z),.022,frame,6)
        # 承接架、窗槛加厚的磨石面层和脚踏防滑带。
        for s in (-1,1):
            box((x+s*1.015,2.22,8.625),(.153,.069,.56),frame,.006)
            box((x+s*1.015,1.986,8.873),(.134,.545,.038),pipe,.004)
            for z in (8.408,8.791):
                beam((x+s*1.015,2.191,z),(x+s*1.015,2.157,z),.023,lip,6)
            for z in (9.241,10.154,11.572):
                box((x+s*1.375,2.286,z),(.162,.072,.05),pipe,.009)
        box((x,1.713,9.021),(3.057,.046,.04),lip,.011)
        for k in range(4):
            box((x,1.543-.056*k,7.908),(1.362,.026,.015),slate,.004)
        # 黄铜槽内的电影票和手写场次，纸带有首尾两联。
        for j in range(2):
            t=x-.083+j*.093
            box((t,2.224,9.11),(.087,.145,.003),ivory)
            for dy in (-.044,-.039,.023,.032):
                box((t,2.224+dy,9.112),(.065,.003,.001),red)
        box((x,2.452,9.624),(.336,.091,.044),frame,.006)
        # 配电管和营业牌连接链从窗横档落下。
        if i==2:
            for dx in (-.31,.31):
                tube([(x+.68+dx,2.234,10.765),(x+.68+dx,2.273,10.963),(x+.68+dx,2.325,11.759)],.009,pipe)
        card=['午场  14·30','晚场  19·00','休息'][i]
        box((x+.55,4.487,10.935),(.81,.024,.231),ivory)
        label(card,(x+.55,4.466,10.935),.083,umber,font='fang',depth=.006)
    for x in (-17.574,-12.499):
        box((x,2.139,11.104),(.113,.106,3.796),frame,.011)
        for z in (9.334,12.837):
            beam((x,2.05,z),(x,2.126,z),.025,lip,6)
    # 海报橱窗下部斜水和外翻板的连续铰链。
    for x in (-16.315,-13.804):
        box((x,2.13,9.446),(2.427,.325,.107),dense,.016)
        box((x,2.104,12.995),(2.394,.267,.084),frame,.01)
        for j in range(7):
            beam((x-.984+j*.282,2.025,12.905),(x-.824+j*.282,2.025,12.905),.028,lip)
        for j in (-1,1):
            u=x+j*.736
            box((u,2.026,9.555),(.112,.036,.136),pipe,.017)
            beam((u,2.014,9.569),(u,1.992,9.569),.029,lip,12)
            box((u,1.989,9.569),(.009,.008,.032),dark)
    part('售票廊 · 地坪花带、立边石和檐底吊架')
    for i in range(34):
        x=-17.913+(i+.5)*.4621
        if not -8.396<x<-5.625:
            box((x,.43,7.903),(.452,.183,.105),sill,.011)
        box((x,.386,7.699),(.454,.144,.251),aged('#B7AD98','灰塑'),.012)
        if i%4==1:wash_marks(x,.31,7.781,.16,.186,i+24)
    for z in (7.55,7.481):
        beam((-17.714,.687,z),(-2.324,.687,z),.029,slate)
    for x in (-16.405,-13.021,-9.625,-5.97,-2.836):
        box((x,.712,7.505),(.084,.21,.172),frame,.006)
        box((x,2.39,6.313),(.265,.169,.331),slate,.015)
        for z in (6.201,6.418):
            beam((x,2.306,z),(x,2.267,z),.029,lip,6)
    part('引桥 · 瓦钩和槽口排水')
    for s in (-1,1):
        x=-7+s*1.505
        # 铆接 U 形水槽与镀锌片瓦相邻，接水口贴紧檐线。
        p=[(x+.084*cos(pi*i/16),-6.173,10.52-.084*sin(pi*i/16)) for i in range(17)]
        p+=[(x+.072*cos(pi*i/16),-6.173,10.52-.072*sin(pi*i/16)) for i in range(16,-1,-1)]
        extrude(p,(0,6.547,0),slate)
        for j in range(8):
            y=-5.965+j*.861
            bar((x,y,10.431),(-7+s*1.211,y,10.472),.045,.061,pipe)
            tube([(x+.092*cos(pi*k/16),y,10.537-.103*sin(pi*k/16)) for k in range(17)],.011,frame)
            for k in range(1,5):
                u=-7+s*k*.301
                z=10.824-.0474*k
                beam((u,y,z-.026),(u,y,z+.022),.019,frame,6)
        tube([(x,.16,10.457),(x,.16,10.337),(-7+s*1.47,.16,10.203),(-7+s*1.343,.16,10.073),
              (-7+s*1.343,.16,7.62),(-7+s*1.343,.104,7.387),(-7+s*1.343,-.067,7.289)],.041,slate)
        for z in (8.072,9.672):
            box((-7+s*1.299,.16,z),(.176,.136,.054),pipe,.005)
    eaves_and_hall()

def eaves_and_hall():
    # 将连续的厚拱边拆成预制券块，内侧嵌一条钢制保护边。
    part('穿楼洞口 · 水泥券石和折边护角')
    for j in range(12):
        low=pi*j/24+.003
        hi=pi*(j+1)/24-.003
        p=[]
        for r,angles in ((1.637,(low,(low+hi)*.5,hi)),(1.943,(hi,(low+hi)*.5,low))):
            p.extend((-10.35-r*sin(t),2.379,19.66+r*cos(t)) for t in angles)
        extrude(p,(0,.083,0),aged(('#B3AC9F','#BEB8AE','#BCB4A6')[j%3],'灰塑'),.003)
    for i in range(8):
        x=-10.348+(i+.5)*.959
        box((x,2.409,21.443),(.949,.065,.286),aged('#BCB4A6','灰塑'),.007)
        box((x,2.848,21.319),(.947,.887,.104),dense,.007)
        if i%2==0:
            box((x,2.823,21.234),(.184,.757,.094),slate,.012)
            for y in (2.592,3.038):beam((x,y,21.181),(x,y,21.126),.035,frame,6)
    for i in range(4):
        z=15.532+(i+.5)*1.032
        box((-12.138,2.406,z),(.297,.063,1.02),aged('#BCB4A6','灰塑'),.006)
    a=[(-2.648,2.352,21.307),(-10.35,2.352,21.307)]
    a+=[(-10.35-1.652*sin(k*pi/64),2.352,19.66+1.652*cos(k*pi/64)) for k in range(1,33)]
    a.append((-12.002,2.352,15.578))
    tube(a,.027,slate,12)
    for x in (-16.391,-14.114,-11.941,-9.524,-7.334,-5.046,-2.826):
        box((x,1.785,15.254),(.069,.114,.511),slate,.007)
        for z in (15.079,15.427):beam((x,1.682,z),(x,1.752,z),.024,lip,6)
    part('门厅 · 暗格、台阶和卷帘盒')
    for i in range(5):
        x=-16.71+i*.848
        for j in range(2):
            y=3.211-.109*j
            box((x,y,17.818+j*1.401),(.755,.124,.085),frame,.011)
            for u in (-.313,.313):
                bar((x+u,y,17.806+j*1.401),(x+u,3.531,17.495+j*1.401),.055,.039,pipe)
    for x in (-24.17,-20.22,-15.477,-10.389,-5.312):
        box((x,2.172,3.407),(3.237,.336,.222),aged('#A59B8D','灰塑'),.02)
        box((x,1.993,3.399),(3.207,.064,.087),frame,.008)
        for s in (-1,1):
            box((x+s*1.534,2.304,3.371),(.15,.526,.267),slate,.011)
            beam((x+s*1.534,2.004,3.385),(x+s*1.534,2.063,3.385),.031,lip,6)
    for x in (-24.309,-15.509,-5.212):
        for j in range(3):
            for k in range(3):
                u=x+(j-1)*.687
                h=.43+.565*k
                box((u,5.108,h),(.57,.393,.314),('#9C7D5D+s','#88745A+s','#A18561+s')[(j+k)%3],.018)
                box((u,4.907,h),(.17,.023,.074),ivory)
                box((u,4.888,h),(.112,.014,.016),umber)
    part('屋面 · 影字钢架节点和折角窗帘')
    for x in (-12.06,-9.54,-7.02):
        for z in (35.77,37.56,39.12,40.72):
            box((x,4.194,z),(.312,.142,.366),pipe,.015)
            for s in (-1,1):
                beam((x+s*.117,4.115,z+.098),(x+s*.117,4.026,z+.098),.026,lip,6)
        for y in (4.21,7.31):
            for s in (-1,1):
                extrude([(x+.08*s,y-.159,35.283),(x+.08*s,y+.159,35.283),(x+.08*s,y,35.68)],(.026*s,0,0),pipe,.004)
    # 放映室靠窗一端保留暗帘，折边随挑台外倾。
    for x,w in ((-23.497,.54),(-18.996,.283),(-17.802,.62)):
        low=[(x+w*j/32,3.638+.047*cos(j*.945),40.25+.017*sin(j*.82)) for j in range(33)]
        top=[(u+.078,v+.268,43.284) for u,v,z in low]
        mesh(low+top,[(j,j+1,j+34,j+33) for j in range(32)],'#9F907A+s',True)
    beam((-23.628,3.906,43.288),(-17.171,3.906,43.288),.031,slate,12)
    for x in (-23.528,-20.355,-17.291):
        bar((x,3.906,43.288),(x,3.906,43.434),.052,.043,pipe)
