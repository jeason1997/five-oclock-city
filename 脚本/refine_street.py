"""门诊与夹角宿舍。按现场的窗洞尺寸构造防盗窗、分块饰面、钢窗、临窗陈设和吊檐。"""
from finekit import *
from fine_street import Face,wall,pale,alu,steel,red,teal,dark,ink,rose,pink
from fine_craft import wash,cloth,jars,kettle,servicebox
from fine_finish import fastener
from math import sin,cos,pi,tau
from random import Random
import bpy
from mathutils import Vector as V
rng=Random(23111984)
old='#746255+m'
patina='#4C7270+m'
rust='#8E5A46+m'
brass='#A58965+m'
seam='#75685E+s'
stone='#B8ACA0+s'
metal='#A89981+m'
light='#FFE7AE*3.7'
tubeLight='#FFEAC1*3.6'
cat='12 · 夹角宿舍与门诊'

def trim(f,u,z,w,h):
    b=f.b
    for s in (-1,1):
        b(u+s*(w/2+.029),.011,z,.068,.041,h+.139,stone,.006)
        b(u+s*(w/2-.014),.004,z,.021,.032,h+.043,metal,.003)
        b(u+.5*s*w,.026,z+h*.36,.039,.039,.12,steel,.003)
        b(u+s*(w/2+.068),.002,z,.009,.008,h+.155,seam)
    b(u,.021,z+h*.5+.039,w+.133,.082,.081,stone,.006)
    b(u,.064,z+h*.5+.017,w+.157,.017,.023,dark,.002)
    b(u,.076,z-h*.5-.083,w+.191,.089,.065,stone,.004)
    for s in (-1,1):
        x=u+s*(w*.5-.147)
        b(x,.065,z-h*.5-.126,.095,.118,.086,stone,.005)
        fastener(f,x,.126,z-h*.5-.126,.011)

def curtain(f,u,z,w,h,c,phase):
    vs=[];fs=[]
    for j in range(31):
        t=j/30
        for k in range(7):
            p=k/6
            v=-.399+.048*cos(t*tau*7+phase+.44*p)+.019*sin(5*t+p)
            vs.append(f.p(u+w*(t-.5)*(1-.088*sin(pi*p)),v,z+h*(.5-p)+.014*sin(t*33+phase)*p))
            if j and k:
                a=j*7+k
                fs.append((a-8,a-7,a,a-1))
    mesh(vs,fs,c,True)
    tube(vs[6::7],.006,'#A79986',7)
    for k in (0,30):tube(vs[k*7:k*7+7],.005,'#C8BFB1',7)

def room(f,u,z,w,h,j,lit=False):
    b=f.b
    base=z-.5*h
    b(u,-.57,base+.013,w-.035,.438,.057,'#8C7861+s',.004)
    if j%4!=1:
        width=w*(.31 if j%4==0 else .468 if j%4==2 else .712)
        curtain(f,u+(-1 if j%2 else 1)*(w-width)*.49,z,width,h+.19,rng.choice(['#A9A9A5','#D5CAB8','#BAC9C7','#C3B29D']),j)
    if j%4==2:
        jars(f,u-.697,-.346,base+.045,4)
        kettle(f,u+.31,-.529,base+.045,.806)
    if j%4==1:
        b(u,-1.15,z-.139,w*.77,.33,.064,old)
        for i in range(7):
            b(u-.675+i*.172,-1.15,z+.034,.142,.233,.29+.042*sin(i*3.21),rng.choice(['#9E8670','#CDC4AF','#778F85','#A7AC9D']),.011)
            b(u-.675+i*.172,-1.026,z+.065,.104,.008,.034,'#D1BFA4')
    if lit:
        b(u,-.857,z+h*.5-.079,1.198,.246,.094,metal,.011)
        for v in (-.788,-.909):f.rod(u-.528,v,z+h*.5-.141,u+.528,v,z+h*.5-.141,.031,tubeLight,24)
        b(u,-1.59,z+.001,2.11,.081,1.784,'#B38A5F')
        data=bpy.data.lights.new('室内日光灯','AREA')
        data.shape='RECTANGLE';data.size=1.078;data.size_y=.179
        data.energy=21;data.color=(1,.789,.571)
        obj=bpy.data.objects.new('窗内暖光',data)
        from finekit import coll
        coll(cat).objects.link(obj)
        obj.location=f.p(u,-.78,z+h*.5-.184)
        obj.rotation_euler=(V(f.p(u,-1.18,z-.637))-obj.location).to_track_quat('-Z','Y').to_euler()

def seam_lines(f,w,dz,levels,pitch,ratio):
    b=f.b
    for j in levels:
        z=dz*j
        for zz in (z+.164,z+dz*.27-.101):
            b(0,.003,zz,w-.018,.009,.014,seam,.0018)
            b(0,.009,zz+.018,w-.011,.018,.014,'#D2B8AA+s',.002)
        for k in range(round(w/pitch)):
            u=(k+.5)*pitch-w*.5
            if k:b(u-.5*pitch,.004,z+.5*dz,.013,.011,dz-.015,seam,.001)
            for y in (-1,1):
                a=u+y*pitch*(ratio*.5+.057)
                b(a,.004,z+.569*dz,.009,.007,.92*dz,seam,.001)
                for m in (.331,.788):
                    f.rod(a,.003,z+dz*m,a,.014,z+dz*m,.017,metal,12)

def clinic():
    f=Face(47,-13.5)
    group(cat,'门诊楼 · 水磨石企口与钢窗压条')
    seam_lines(f,11,3,range(2,8),11/3,.694)
    for j in (2,3,4,5,6):
        for k in (-1,0,1):
            if (j==3 and k==0) or (j==6 and k>0):continue
            u=k*11/3
            z=3*(j+.571)
            trim(f,u,z,2.545,1.806)
            room(f,u,z,2.545,1.806,j*3+k,(j,k) in ((4,0),(3,1)))
    group(cat,'门诊楼 · 旧空调、百叶与落水管')
    f.ac(-3.92,12.303)
    # 带引风扇和半掩窗帘的老式钢窗外挑架
    u,z=3.589,16.74
    for s in (-1,1):
        f.b(u+s*.954,.369,z,.054,.86,1.579,old,.005)
        f.b(u,.794,z+s*.732,1.96,.053,.058,old,.005)
        f.b(u,.409,z+s*.753,1.987,.876,.044,alu,.005)
        f.rod(u+s*.754,.707,z-.77,u+s*.754,.043,z-1.301,.031,steel)
    for j in range(5):f.b(u-.913+.457*j,.802,z,.035,.048,1.467,alu,.003)
    curtain(f,u,z+.131,1.798,1.086,'#BFBAB1',.134)
    for i in range(17):
        x=u-.896+i*.112
        f.rod(x,.791,z-.695,x,.791,z+.579,.012,old,12)
    # 上层压顶石折边，招牌分块及顺墙线槽。
    for a in (-1,1):
        f.b(a*5.51,.997,21.927,.043,.047,1.96,'#9D9380+m',.003)
        f.b(0,.995,21.943+a*.95,11.118,.037,.036,'#AB9F8F+m',.004)
        f.b(a*5.412,.021,15.13,.057,.059,11.57,'#9C947F+m',.006)
    for i in range(17):
        x=-5.352+i*.669
        f.b(x,1.044,23.028,.019,.121,.151,old,.003)
        for z in (21.067,22.804):fastener(f,x,1.,z,.015)
    group(cat,'候诊口 · 遮雨铜檐与检修灯')
    f.b(0,.727,11.918,3.544,1.592,.166,patina,.012)
    for i in range(22):
        x=-1.719+i*.164
        f.b(x,.711,12.027,.029,1.509,.062,teal,.006)
    f.b(0,1.547,11.944,3.591,.076,.195,patina,.009)
    f.b(0,.991,11.749,1.631,.28,.096,metal,.004)
    f.rod(-.682,1.062,11.678,.682,1.062,11.678,.034,light,22)
    for a in (-1,1):
        f.b(1.486*a,.106,10.409,.132,.19,2.771,steel,.012)
        f.rod(1.486*a,1.32,11.868,1.486*a,.063,11.166,.033,metal)
    group(cat,'诊所屋面 · 铁皮花槽与药草')
    for u in (-4.58,2.614):
        f.b(u,-.554,24.283,1.388,.426,.384,'#91624C+s',.029)
        f.b(u,-.554,24.457,1.437,.459,.078,'#B28167+s',.012)
        f.b(u,-.554,24.506,1.36,.393,.037,'#44352D')
        for t in range(64):
            a=rng.uniform(0,tau)
            p=V(f.p(u+rng.uniform(-.61,.61),-.54+rng.uniform(-.114,.112),24.5))
            q=p+V((.14*cos(a),.099*sin(a),rng.uniform(.15,.52)))
            beam(p,q,.005,'#6C6240',8)
            for k in range(7):
                b=a+k*2.4
                v=p.lerp(q,.3+k*.113)
                d=V((.113*cos(b),.127*sin(b),rng.uniform(-.031,.088)))
                w=V((-.043*sin(b),.041*cos(b),-.015))
                mesh([v,v+d*.49+w,v+d,v+d*.48-w,v+d*.55+V((0,0,.026))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(['#586046','#66724F','#546043','#394639','#899256']),True)


def build():
    clinic()
    dorm()
    rear_link()
    annex()


def dorm():
    import numpy as np
    # 棚架与招牌原来同批建网格，按材料选取竹竿和扎绳，不动招牌、脚座或楼体。
    o=bpy.data.objects['夹角宿舍 · 竹棚与绳结']
    m=o.data
    idx={i for i,v in enumerate(m.materials) if any(k in v.name for k in ['B9915B','C19768','C49767','CBB78A','795F4F'])}
    ids=set()
    for p in m.polygons:
        if p.material_index in idx:ids.update(p.vertices)
    data=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',data)
    data=data.reshape(-1,3)
    ox=14.81-o.location.x
    data[list(ids),0]=ox+(data[list(ids),0]-ox)*.743
    m.vertices.foreach_set('co',data.ravel());m.update()
    group(cat,'竹棚 · 结节、抱箍与上料板')
    for i in range(5):
        x=14.81+(8.58+i*1.457-14.81)*.743
        for k in range(36):
            z=11.665+k*.536+rng.uniform(-.067,.067)
            t=x+.036*.743*(z-11.52)/19.69
            beam((t,-19.144,z),(t,-19.144,z+.026),.056,'#A48155+s',18)
        for j in range(10):
            z=12.139+1.968*j
            for k in range(3):
                tube([(x+.013+.069*cos(a*tau/24),-19.158+.14*sin(a*tau/24),z+.047+.0132*k+.018*cos(a*tau/24)) for a in range(25)],.007,'#BFAB81+s',10)
    f=Face(19,-10,pi/2)
    group(cat,'宿舍东墙 · 窗沿、晾晒、空调与内帘')
    seam_lines(f,16,2.85,range(4,11),3.2,.63)
    for j in range(4,11):
        z=(j+.571)*2.85
        for k,u in enumerate((-6.4,-3.2,0,3.2,6.4)):
            trim(f,u,z,2.016,1.716)
            if k<3 or j>7:room(f,u,z,2.016,1.716,k*7+j,(j,k) in ((8,0),(6,1)))
    for u,j in [(-5.98,9),(-.518,8),(-5.682,6),(-3.699,4),(2.819,9)]:
        f.ac(u,2.85*j+.338)
    for u,j in [(-6.4,4),(-3.2,7)]:
        z=(j+.571)*2.85
        f.rod(u-.954,.782,z+.595,u+.954,.782,z+.595,.021,metal)
        for a in (-.852,.852):
            f.rod(u+a,.018,z+.494,u+a,.812,z+.595,.027,steel)
        cloth(f,u-.336,.776,z+.39,0,'#DFDCCE')
        cloth(f,u+.388,.776,z+.388,1,'#C2CADA',True)
    group(cat,'转角楼正面 · 暖水管与防雨披')
    f=Face(13.6,-18)
    seam_lines(f,10.8,2.85,range(4,11),3.6,.63)
    f.pipe(-5.328,11.551,31.486)
    for j in range(4,11):
        z=(j+.571)*2.85
        trim(f,0,z,2.268,1.716)
        room(f,0,z,2.269,1.716,j,j==7)
        if j in (6,8,10):
            f.awning(0,z+1.063,2.722,.933)
            f.cage(0,z,2.405,1.793,.788)
        if j>=5:
            x=-3.6
            trim(f,x,z,2.268,1.716)
            if j in (6,8):room(f,x,z,2.268,1.716,j,False)
            for a in (-1,1):
                f.b(x+a*1.259,.449,z-.943,.051,.928,.103,metal,.004)
                f.rod(x+a*1.259,.072,z-1.233,x+a*1.259,.726,z-.94,.024,steel)
        if j in (6,8,10):f.ac(-2.434,j*2.85+.319)
    # 七层挑窗内的搁板只占下半窗，窗外铁皮顶两侧实做斜撑。
    f.b(-3.6,.321,17.981,2.3,.43,.071,old,.005)
    jars(f,-4.293,.354,18.026,4);kettle(f,-3.116,.344,18.025,1.13)
    f.awning(-3.61,17.04,2.768,.85)
    group(cat,'圆角阳台 · 弧形瓷片滴水、落缝和搁架')
    for j in range(7):
        z=11.5+2.85*j
        for d,h in ((1.948,.284),(1.934,2.764),(1.84,.58)):
            tube([(17-d*cos(a*pi/96),-18-d*sin(a*pi/96),z+h) for a in range(97)],.015,patina if h==.58 else stone,10)
        for a in range(17):
            t=(a+.5)*pi/17
            x=17-1.926*cos(t);y=-18-1.926*sin(t)
            for h,l in ((.118,.311),(2.677,.129)):
                beam((x,y,z+h-l/2),(x,y,z+h+l/2),.0095,seam,10)
            if a%2==1:
                f=Face(17-1.806*cos(t),-18-1.806*sin(t),t-pi/2)
                f.rod(0,0,z+.372,0,0,z+.799,.017,patina)
        if j in [0,2,4,5]:
            f=Face(17,-18)
            f.b(0,1.072,z+.831,1.379,.482,.074,metal,.007)
            for s in (-.576,.576):f.b(s,1.057,z+.559,.05,.052,.529,steel,.004)
            if j==2:f.fan(.12,1.083,z+1.351,.344)
            else:jars(f,-.501,1.084,z+.871,6)
    group(cat,'戏院招牌 · 包角搪瓷与灯座')
    for k in (-1,1):
        z=11.312+k*.843
        box((12.6,-23.104,z),(11.869,.085,.042),'#CFC2AB+m',.006)
        for j in range(29):
            x=12.6+(j/28-.5)*11.585
            beam((x,-23.078,z),(x,-23.16,z),.046,old,18)
            ball((x,-23.182,z),(.031,.042,.031),'#FFDF9A*1.2',20,14)

def rear_link():
    group('13 · 后街实景延伸','跨巷旅社 · 转角钢窗与青釉窗裙')
    # 老版跨巷旅社层高 3.1 米。按其窗裙外缘在原实体之外建独立窗套。
    f=Face(63.25,8.641)
    for i in range(7):
        z=14.715+i*3.1
        f.b(0,.001,z+.296,10.695,.113,.589,'#607F7D+t')
        f.b(0,.053,z+.661,10.802,.256,.144,stone,.006)
        f.b(0,.05,z+2.922,10.779,.215,.361,wall,.011)
        f.b(0,.167,z+2.768,10.769,.071,.045,metal,.005)
        for k in range(4):
            x=(k-1.5)*2.658
            f.b(x-1.269,.034,z+1.697,.143,.279,3.102,wall,.009)
            f.b(x+.063,-.034,z+1.718,2.525,.047,2.037,rng.choice(['#41525A','#465455','#35484D','#4D5557']))
            for q in range(5):
                f.b(x-1.185+q*.625,.024,z+1.721,.045,.074,2.051,old,.004)
            for t in (.761,2.23,2.726):f.b(x+.062,.029,z+t,2.528,.089,.042,metal,.004)
            if (k*71+i*39)%5==0:f.ac(x+.506,z+.106)
            if (i+k*3)%5==1:f.awning(x+.084,z+2.769,2.55,.52)
        f.b(5.305,.053,z+1.69,.157,.144,3.11,stone,.01)
    f.pipe(-5.106,13.993,36.31)
    group('13 · 后街实景延伸','医院连廊 · 雨篷、斜撑、铆板和电缆槽')
    # 街面版补回东巷百货的外墙后，压条和管槽终止在承口前。
    import sys
    join='--streets' in sys.argv
    south=(54.64,-6.656,19.8,4.38) if join else (54.775,-6.656,19.8,4.65)
    for x,y,z,w in [south,(54.55,11.045,31.35,7.1)]:
        f=Face(x,y)
        f.b(0,.034,z-.189,w,.143,.545,stone,.007)
        f.b(0,.083,z-.498,w,.138,.104,metal,.006)
        f.b(0,.128,z+.056,w,.127,.072,patina,.004)
        for j in range(3):
            h=z+.384+j*.333
            f.rod(-w/2,.117,h,w/2,.117,h,.036,patina,18)
        for j in range(6):
            u=(j/5-.5)*w
            f.rod(u,.119,z+.036,u,.119,z+1.125,.043,old,16)
            for h in (z+.232,z+2.704):
                f.b(u,.098,h,.229,.064,.304,steel,.008)
                for a in (-1,1):fastener(f,u+.061*a,.136,h+.066,.017)
        for j in range(2):
            h=z-.611-j*.114
            f.rod(-w/2,.048,h,w/2,.048,h,.043,alu,14)
            for u in (-w*.401,0,w*.404):f.b(u,.036,h,.038,.164,.203,rust,.004)
        f.b(0,.017,z+2.927,w,.341,.201,'#789490+m',.009)
        for j in range(4):
            a=w*(j/4-.5)
            f.b(a,.052,z+1.448,.076,.146,2.856,steel,.006)
            f.b(a+w/8,-.19,z+1.804,w/4,.043,2.03,'#546060+g')
            f.b(a+w/8,-.05,z+2.268,w/4,.083,.053,metal,.004)
            if j%2==0:bar(f.p(a,.073,z+.193),f.p(a+w/4,.073,z+2.795),.075,.115,steel)
        f.b(w*.5,.052,z+1.448,.076,.146,2.856,steel,.006)


def annex():
    # 左楼的架空层保持通风，原中心筒外包固定高窗和可开的下悬窗扇。
    group('13 · 后街实景延伸','东楼设备层 · 旧钢窗、闸箱与线槽')
    f=Face(-29.408,-10,pi/2)
    for k in range(2):
        u=-1.268+2.536*k
        f.b(u,.01,23.27,2.454,.129,4.426,'#41616A')
        f.b(u,.086,21.741,2.518,.196,1.513,'#6E8A84+t')
        f.window(u,23.59,2.384,2.032,1,k==0,False,.146)
        trim(f,u,23.59,2.38,2.032)
        f.b(u,.077,25.077,2.543,.213,.848,wall,.008)
        f.b(u,.167,22.46,2.606,.275,.129,pale,.01)
    for u in (-2.498,0,2.498):f.b(u,.094,23.284,.108,.223,4.583,stone,.005)
    f.pipe(-2.307,20.163,25.638)
    f=Face(-31.8,-12.594)
    for i in range(4):
        u=-1.626+i*1.086
        f.b(u,.021,23.421,1.06,.118,3.85,'#4D5858')
        for j in range(24):
            p=21.677+j*.151
            f.b(u,.096,p,1.064,.216,.025,alu,.002)
            f.b(u,.191,p-.023,1.063,.037,.032,old,.003)
        for s in (-1,1):f.b(u+s*.519,.123,23.408,.05,.21,3.859,patina,.005)
    # 梁下电管用通长吊带兜住，回弯接至梁侧。立管沿柱外敷设并接入柱脚。
    for j in range(3):
        v=-16.633-j*.112
        tube([(-37.32,-16.494,26.047),(-37.32,v+.046,26.047),(-37.283,v,26.047),
              (-26.79+.117*j,v,26.047),(-26.742+.117*j,v+.05,26.047),
              (-26.742+.117*j,-16.493,26.047)],.041,old,20)
    for i in range(9):
        x=-37.06+i*1.266
        box((x,-16.738,25.983),(.062,.426,.039),steel,.005)
        for v in (-16.547,-16.928):
            box((x,v,26.292),(.033,.03,.602),steel,.003)
            box((x,v,26.572),(.11,.096,.031),old,.003)
    for i in range(2):
        y=-14.234+i*.204
        x=-27.548
        tube([(-26.064,y,25.598),(-26.064,y,25.399),(-26.172,y,25.212),
              (-27.414,y,21.763),(-27.523,y,21.557),(x,y,21.393),(x,y,20.826),
              (-27.601,y,20.764),(-27.773,y,20.764)],.052 if i==0 else .038,old,20)
        for u,z in ((x,21.064),(-26.136,25.274)):
            beam((u,y,z-.044),(u,y,z+.044),.067 if i==0 else .054,steel,24)
            if z<22:bar((u,y,z),(-27.776,y,z),.036,.047,steel)
            else:bar((u,y,z),(-26.36,y,z+.323),.04,.04,steel)
    # 箱梁侧面的排水管、泄水口、防水压条、锚具及接缝。
    group('13 · 后街实景延伸','箱梁外缘 · 排水槽、锚具及支管')
    for i in range(14):
        x=-2.03+i*1.157
        box((x+.574,4.151,15.26),(1.146,.059,.387),rng.choice(['#AEAAA1+s','#ACA79C+s','#B2AFA6+s']),.004)
        box((x+.573,4.118,15.493),(1.151,.135,.064),stone,.004)
        for s in (-1,1):
            a=x+.572+s*.458
            beam((a,4.113,15.324),(a,4.156,15.324),.026,old,12)
            beam((a,4.105,15.324),(a,4.121,15.324),.017,alu,6)
        if i%2==0:
            box((x+.132,4.194,15.018),(.053,.259,.364),steel,.004)
            beam((x+.132,4.076,14.839),(x+.132,4.076,14.924),.091,dark,18)
    beam((-2.118,4.077,14.898),(13.99,4.077,14.898),.063,metal,22)
    tube([(4.76,4.08,14.899),(4.76,4.08,14.583),(4.76,4.337,14.306),(4.76,4.486,14.148),(4.76,4.486,13.462),(4.76,5.37,12.259),(4.76,5.534,11.999),(4.76,5.534,.289)],.094,alu,20)
    for i in range(5):
        z=11.278-i*2.466
        beam((4.76,5.534,z),(4.76,5.534,z+.103),.111,old,20)
        box((4.76,5.573,z+.053),(.362,.113,.062),steel,.005)
    # 把搪瓷眼沿鹅头弧面朝喙方向挪到可见侧，铜丝睫毛同转。
    from mathutils import Matrix
    eyes=bpy.data.objects['搪瓷喙 · 眼睛和铜丝睫毛']
    me=eyes.data
    ids={i for p in me.polygons if me.materials[p.material_index].name.endswith('#382F29') for i in p.vertices}
    for k in ids:
        v=me.vertices[k]
        p=eyes.matrix_world@v.co
        side=-1 if p.y<6.31 else 1
        c=V((-33.485,6.31+side*1.55,33.571))
        q=V((-32.807,6.31+side*1.425,33.776))
        rot=Matrix.Rotation(-side*.247,3,'Z')@Matrix.Rotation(side*.138,3,'X')
        v.co=eyes.matrix_world.inverted()@(q+rot@(p-c)*1.075)
    me.update()
