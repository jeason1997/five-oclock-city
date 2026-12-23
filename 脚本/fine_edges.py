"""桥下临空护面、临近天桥的步行屋面、远处原窗洞加装窗框。"""
import bpy
from math import sin,cos,pi,tau,atan2
from random import Random
from mathutils import Vector
from finekit import *
from finekit import mat
from fine_street import Face,pale,steel,ink,teal,alu,dark,wall,mint,jade
from fine_bridge import tubez
from fine_finish import fastener
R=Random(859)
rust='#7D5D42+m';seat='#3D5351+m';fix='#96836B+m'
def edge():
    group('08D · 佛前桥下街面','临江路 · 石护面、球墨柱套及不锈钢压边')
    for k in range(12,25):
        x=-97+6*k
        # 墙内的原砌体及芯管保留。面砖、顶盖与止水全按原轴线收口。
        for i in range(6):
            u=x-2.47+i*.988
            box((u,-27,.557),(.982,.378,.074),pale,.012)
            for s in (-1,1):
                box((u,-27+s*.153,.261),(.982,.032,.521),R.choice((wall,'#B3ABA1+s','#B1AA9F+s')),.006)
                box((u,-27+s*.164,.421),(.946,.026,.036),dark,.003)
                for q in (-.404,.404):
                    beam((u+q,-27+s*.17,.152),(u+q,-27+s*.182,.152),.024,rust,18)
        beam((x-2.967,-27,1.06),(x+2.967,-27,1.06),.068,seat,44)
        for s in (-1,1):
            a=x+s*2.946
            beam((a-.041,-27,1.06),(a+.041,-27,1.06),.078,rust,40)
            ball((a+.024*s,-27,1.06),(.033,.069,.069),fix,32,16)
        beam((x-2.697,-27,.781),(x+2.697,-27,.781),.024,seat,20)
        for v in (-2.7,-1.35,0,1.35,2.7):
            a=x+v
            wide=abs(v)!=1.35
            r=.081 if wide else .038
            tubez(a,-27,.579,.482,r,seat,40)
            for h,w,t,c in ((.591,r+.039,.034,rust),(.624,r+.014,.039,seat),(.761,r+.008,.048,seat),(.983,r+.011,.09,seat),(1.071,r+.008,.025,rust)):
                tubez(a,-27,h,t,w,c,32)
            ball((a,-27,1.094),(r+.008,r+.008,.036),seat,28,14)
            for i in range(4):
                ang=(.5+i)*tau/4
                X=a+(r+.021)*cos(ang);Y=-27+(r+.021)*sin(ang)
                tubez(X,Y,.624,.016,.01,fix,6)
            beam((a,-26.943,.796),(a,-26.895,.796),.014,fix,6)
        for i in range(20):
            a=x-2.565+i*.27
            tubez(a,-27,.582,.416,.011,seat,12)
            tubez(a,-27,.593,.029,.023,rust,20)
        if k%3==2:
            f=Face(x,-26.824,pi)
            f.b(0,.009,.258,.681,.036,.239,teal,.01)
            label('当 心 临 空',f.p(0,.031,.257),.091,pale,angle=pi,font='song',depth=.006)
            for s in (-.304,.304):fastener(f,s,.031,.254,.01)
def hydrants():
    group('08D · 佛前桥下街面','消火栓 · 接合器、铸字与防护圈')
    for x,y in ((14.652,-26.005),(44.121,-25.945)):
        f=Face(x,y,pi*.79)
        for h,r,t,c in ((.191,.161,.015,'#9E4533+m'),(.219,.135,.024,rust),(.597,.133,.019,rust),(.812,.062,.017,fix)):
            tubez(x,y,h,t,r,c,60)
        for j in range(8):
            a=j*tau/8
            px=x+.174*cos(a);py=y+.174*sin(a)
            tubez(px,py,.15,.004,.023,rust,22)
            tubez(px,py,.172,.01,.008,fix,16)
        for s in (-1,1):
            for j in range(10):
                a=j*tau/10
                dx=.223*s;dy=.086*sin(a);dz=.086*cos(a)
                beam((x+dx-.019,y+dy,.516+dz),(x+dx+.019,y+dy,.516+dz),.007,rust,12)
        f.b(0,.126,.353,.111,.012,.105,'#823D32+m',.006)
        label('消 防',f.p(0,.135,.373),.026,'#D6C99C+m',angle=f.a,font='song',depth=.003)
        label('  65  ',f.p(0,.135,.332),.028,'#D6C99C+m',angle=f.a,font='song',depth=.003)
def roofs():
    group('08 · 下街铺面与戏院','天桥入口 · 铺装与防水折边')
    for x0,x1,y0,y1,z in ((-11.5,-1.5,-14,-6,7.9),(-1.25,6.25,-11.5,-4.5,8.),(-8.45,-2.05,-21.42,-15.88,4.1),(-15.84,-8.84,-23.6,-16.9,6.7),(6.6,18.6,-22,-18,11.5),(19.66,21.84,-21.535,-18.285,4.18),(22,38,-20.9,-17.3,4.42),(38.14,41.39,-20.89,-17.7,3.885),(51.81,56.81,-22.585,-14.855,4.6)):
        n=round((x1-x0)/.791);m=round((y1-y0)/.662)
        w=(x1-x0)/n;d=(y1-y0)/m
        for i in range(n):
            for j in range(m):
                box((x0+(i+.5)*w,y0+(j+.5)*d,z+.009),(w-.006,d-.006,.019),R.choice(('#ADA9A2+s','#ABA7A0+s','#ACA59A+s','#A8A699+s')),.003)
        for s in (x0,x1):
            for j in range(m):box((s,y0+(j+.5)*d,z+.044),(.122,d-.005,.114),wall,.01)
        f=Face((x0+x1)/2,y0)
        f.b(0,.054,z-.04,x1-x0+.108,.09,.096,alu,.009)
        for i in range(n):
            f.b(-.5*(x1-x0)+(i+.5)*w,.101,z-.043,.036,.017,.119,dark)
        for s in (-1,1):
            u=x0+.393 if s<0 else x1-.393
            box((u,y0+.441,z+.02),(.405,.259,.01),ink)
            for j in range(11):box((u-.185+j*.037,y0+.441,z+.024),(.014,.266,.011),steel)
    # 冰室和快餐楼的墙顶带管卡的回形进水管，中央通往影院的天桥保持敞开。
    for s in (-1.59,-1.29):
        for j in range(5):
            y=-10.99+j*1.106
            box((s,y,8.069),(.193,.149,.163),wall,.031)
            tubez(s,y,8.138,.061,.042,dark)
            beam((s,y-.046,8.219),(s,y+.046,8.219),.072,rust,26)
        tube([(s,-11.29,7.847),(s,-11.29,8.134),(s,-11.276,8.18),(s,-11.235,8.216),(s,-11.206,8.219),(s,-6.628,8.219),(s,-6.573,8.2),(s,-6.536,8.16),(s,-6.532,8.099),(s,-6.532,7.854)],.058,alu,24)
def distant():
    # 只对构图内原参照窗条做立体加框，不改变楼体、挑台、相机或遮挡关系。
    group('09 · 远景楼群','主画边缘 · 原位窗带的立体压框')
    sc=bpy.context.scene
    sc.view_layers[0].update()
    planes=[]
    for name in ('03 · 佛前桥','06 · 穿楼地铁'):
        cam=sc.objects[name]
        planes.append((cam.location.copy(),cam.matrix_world.inverted(),cam.data.lens/12))
    panes={'#3A494E','#445658','#374449','#526064','#5A6661','#3E4849','#62594C'}
    colors=('#465354','#44514E','#4B5559','#59605D','#616664','#686964')
    trim=('#AB9B88+m','#ADA99E+m','#817366+m','#957F68+m')
    for ob in list(sc.objects):
        if not ob.name.startswith('参照 · '):continue
        if not ob.name.startswith(('参照 · 上城 · 09','参照 · 上城 · 10','参照 · 上城 · 23','参照 · 上城 · 24','参照 · 纺织厂女子公寓','参照 · 游乐宫的老百货楼','参照 · 医院与站厅','参照 · 工人文化宫和影院','参照 · 邮电局与车站台基')):continue
        a=ob.data
        names=[m.name.split(' ')[-1][:7] if m else '' for m in a.materials]
        slots={i for i,t in enumerate(names) if t in panes}
        for poly in a.polygons:
            if poly.material_index not in slots or len(poly.vertices)!=4:continue
            p=ob.matrix_world@poly.center
            if p.z<-11:continue
            nor=ob.matrix_world.to_3x3()@poly.normal
            if abs(nor.z)>.01:continue
            show=False
            for eye,T,r in planes:
                if (eye-p).dot(nor)<3.:continue
                v=T@p
                if v.z<0 and abs(v.y)*r<-v.z*1.09 and abs(v.x)*r<-v.z*1.65:show=True;break
            if not show:continue
            vs=[ob.matrix_world@a.vertices[j].co for j in poly.vertices]
            h=max(q.z for q in vs)-min(q.z for q in vs)
            w=max(max(q.x for q in vs)-min(q.x for q in vs),max(q.y for q in vs)-min(q.y for q in vs))
            if not (1.19<h<2.61 and w>1.407):continue
            f=Face(p.x,p.y,atan2(nor.x,-nor.y))
            n=max(1,round(w/3.68))
            pitch=w/n
            for k in range(n):
                x=(k+.5-.5*n)*pitch
                u=pitch*(.88 if n>1 else 1)
                frame=R.choice(trim)
                f.b(x,.012,p.z,u,.023,h,R.choice(colors)+'+m')
                for t in (-1,1):
                    f.b(x+t*u*.492,.061,p.z,.074,.134,h+.126,frame)
                    f.b(x,.071,p.z+t*h*.5,u+.148,.194 if t>0 else .272,.101,frame if t>0 else wall)
                f.b(x,.058,p.z+h*.231,u,.104,.061,frame)
                for j in range(1,round(u/.86)):
                    f.b(x+u*(j/round(u/.86)-.5),.041,p.z,.054,.079,h,frame)
                if R.random()<.167:
                    f.b(x-u*.296,.093,p.z-.132,u*.291,.031,h*.689,R.choice(('#B59E78+s','#706756+s','#797770+s')))
    print('原窗带加框完毕',flush=True)
def build():
    edge()
    hydrants()
    roofs()
    shopfitting()
    distant()


def shopfitting():
    from fine_craft import kettle,jars,lathe
    from fine_street import cream,red
    group('08 · 下街铺面与戏院','茶室 · 老茶柜、茶盅与价目')
    f=Face(20.23,-21.535)
    b=f.b
    b(0,-2.832,1.267,2.736,.113,2.324,'#4C392C+s',.019)
    for k in range(6):
        z=.165+k*.431
        b(0,-2.696,z,2.712,.331,.045,steel,.007)
        if k==5:break
        for j in range(4):
            x=(j-1.5)*.656
            if k<2:
                b(x,-2.501,z+.211,.634,.06,.384,'#836049+s',.014)
                b(x,-2.451,z+.234,.15,.031,.03,alu,.004)
            elif (k+j)%4:
                jars(f,x-.18,-2.653,z+.026,3)
            else:
                kettle(f,x,-2.684,z+.027,.703)
    for s in (-1,1):
        b(s*1.365,-2.701,1.247,.052,.36,2.241,steel,.013)
        b(s*1.196,-1.418,.47,.374,1.543,.939,'#835C45+s',.016)
        b(s*1.196,-1.418,.961,.424,1.585,.058,wall,.008)
        for j in range(4):
            b(s*1.196,-1.148-j*.251,1.01,.215,.181,.032,(steel,teal)[j%2],.012)
            lathe(f,s*1.192,-1.15-j*.251,1.031,[(.041,0),(.05,.021),(.067,.074),(.069,.088),(.06,.088),(.038,.017)],cream,32)
    for i,txt in enumerate(('龙井','茉莉','铁观音','普洱')):
        x=(i-1.5)*.417
        b(x,-.942,2.019,.314,.034,.551,'#994933+s',.008)
        label(txt,f.p(x,-.921,2.027),.127,cream,True,font='kai',depth=.008)
        for s in (-1,1):f.rod(x+.083*s,-.941,2.295,x+.083*s,-.94,2.591,.006,steel)
    x=-.741
    b(x,-.101,1.433,.379,.027,.199,teal,.014)
    label('营 业 中',f.p(x,-.082,1.433),.078,cream,font='song',depth=.004)
    for s in (-1,1):
        f.rod(x+.152*s,-.095,1.517,x,-.079,1.721,.005,steel)
        fastener(f,x+.145*s,-.079,1.489,.008)
    f.rod(x,-.124,1.721,x,-.065,1.721,.013,alu)
    group('08 · 下街铺面与戏院','报刊亭 · 订报单与报夹')
    f=Face(39.763,-20.896)
    for s in (-1,1):
        x=s*.93
        f.b(x,-.638,.442,.631,.42,.853,teal,.009)
        for k in range(4):
            z=.901+.263*k
            f.b(x,-.621,z,.673,.363,.055,steel,.009)
            for j in range(5):
                y=-.491-.047*j
                f.b(x,y,z+.135,.526,.02,.201,cream)
                f.b(x,y+.012,z+.184,.45,.006,.032,red)
                for m in range(5):f.b(x,y+.013,z+.155-.02*m,.453,.006,.006,dark)
        for u in (-.333,.333):f.b(x+u,-.773,1.411,.042,.07,1.13,steel)
    f.b(0,-1.083,2.394,1.176,.082,.341,red,.012)
    label('代 订 报 刊',f.p(0,-1.032,2.397),.183,cream,font='song',depth=.012)
    for x in (-.445,.445):f.rod(x,-1.081,2.555,x,-1.081,3.675,.009,steel)
