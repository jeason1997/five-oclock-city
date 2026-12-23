"""近景窗式外机与卷口铁皮雨披。每种样式共用可编辑网格，保留单台拆装能力。"""
import bpy
import finekit as K
from math import sin,cos,pi,tau
from mathutils import Vector
from functools import lru_cache

锌='#BCB8A8+m'
钉='#A6987F+m'
锈='#755541+m'
钢='#645247+m'
暗='#353736+m'
黑='#242625'
铜='#A46D4B+m'


class 组件:
    def __init__(self):
        self.v=[];self.f=[];self.p=[];self.s=[];self.c={}
    def 加(self,v,faces,c,s=False):
        a=len(self.v)
        self.v.extend((x,-y,z) for x,y,z in v)
        j=self.c.setdefault(c,len(self.c))
        for face in faces:
            self.f.append(tuple(a+k for k in face))
            self.p.append(j);self.s.append(s)
    def 环面(self,rows,c,wrap=True,close=False,cap=False,s=True,rev=False):
        m=len(rows);n=len(rows[0])
        faces=[]
        for i in range(m if close else m-1):
            a=i*n;b=(i+1)%m*n
            for j in range(n if wrap else n-1):
                k=(j+1)%n
                faces.append((a+j,a+k,b+k,b+j))
        self.加([q for row in rows for q in row],(face[::-1] if rev else face for face in faces),c,s)
        if cap:
            for k in (0,-1):
                self.加(rows[k],[tuple(range(n))[::-1 if (k==0)!=rev else 1]],c)
    def 壳(self,x,y,z,w,d,h,c,r=0):
        def edges(q):
            if r<=0:return [(x+i*w/2,q,z+j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            return [(x+i*(w/2-r)+r*cos(k*pi/2+l*pi/14),q,z+j*(h/2-r)+r*sin(k*pi/2+l*pi/14))
                    for k,(i,j) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for l in range(8)]
        self.环面([edges(y-d/2),edges(y+d/2)],c,cap=True,s=r>0)
    def 轴(self,x,z,profile,c,n=40,seal=False):
        rows=[[(x+r*cos(tau*k/n),y,z+r*sin(tau*k/n)) for k in range(n)] for y,r in profile]
        self.环面(rows,c,close=not seal,cap=seal,s=n>6)
    def 管(self,path,r,c,n=8,cap=True):
        ps=list(map(Vector,path));t=ps[1]-ps[0]
        a=Vector((1,0,0)) if abs(t.normalized().x)<.85 else Vector((0,1,0))
        rows=[]
        for j,p in enumerate(ps):
            t=(ps[min(j+1,len(ps)-1)]-ps[max(0,j-1)]).normalized()
            if abs(a.dot(t))>.999:
                a=Vector((1,0,0)) if abs(t.x)<.85 else Vector((0,1,0))
            b=a.cross(t).normalized();a=t.cross(b).normalized()
            rows.append([p+r*(a*cos(tau*i/n)+b*sin(tau*i/n)) for i in range(n)])
        self.环面(rows,c,cap=cap,s=n>6)
    def 螺丝(self,x,y,z,r=.009):
        self.轴(x,z,[(y,r*1.48),(y+.002,r*1.48)],钉,24,True)
        self.轴(x,z,[(y+.002,r),(y+.009,r),(y+.011,.89*r)],钢,6,True)
    def 成品(self,name):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for c in self.c:me.materials.append(K.mat(c))
        me.polygons.foreach_set('material_index',self.p)
        me.polygons.foreach_set('use_smooth',self.s)
        me.update()
        return me


def 放置(f,u,z,me,scale=(1,1,1)):
    ob=bpy.data.objects.new(me.name,me)
    K.coll(K._group[0]).objects.link(ob)
    ob.location=f.p(u,0,z)
    ob.rotation_euler[2]=f.a
    ob.scale=scale


@lru_cache(None)
def 雨披(n,shade):
    g=组件();b=g.壳
    w=n*.147
    # 浪高三十八毫米，保留真实双面厚度和反卷边。两端冲压钝化，横向解算真实弧形截面。
    col=('#60787B+m','#68767A+m','#637E79+m')[shade]
    marks=[(.009,.058),(.01,.016),(.019,.006),(.035,0.),(.763,-.207),(.82,-.224)]
    for i in range(1,8):
        a=i*pi*.88/7
        marks.append((.82+.014*sin(a),-.238+.014*cos(a)))
    nr=n*22
    def pt(i,y,z,off=0):
        t=i/nr
        wv=.019*cos(i*tau/22)
        return ((t-.5)*w,y,z+off+wv*min(1.,y/.037)-.0042*sin(t*pi)*y)
    def strip(off):
        return [[pt(i,v,h,off) for i in range(nr+1)] for v,h in marks]
    top=strip(.0012);under=strip(-.0012)
    # 板面与底面法线分开，折口处保留实厚。
    g.环面(top,col,wrap=False,rev=True)
    g.环面(under,col,wrap=False)
    for j in (0,-1):
        g.环面([top[j],under[j]],锌,wrap=False,rev=j==-1)
        g.环面([[row[j] for row in top],[row[j] for row in under]],锌,wrap=False,rev=j==0)
    b(0,.012,.053,w+.015,.035,.041,锌)
    b(0,.046,-.047,w,.036,.032,钢)
    b(0,.75,-.251,w,.029,.037,钢)
    for j in range(0,n+1,3):
        x=(j/n-.5)*w
        for y,h in ((.048,.014),(.75,-.189)):
            g.管([(x,y,h-.064),(x,y,h+.003)],.0047,钢,6)
            g.管([(x,y,h),(x,y,h+.007)],.0107,钉,8)
    for factor in ((-.402,.402) if n<25 else (-.433,0,.433)):
        x=factor*w
        b(x,.014,-.302,.042,.03,.608,锈)
        g.管([(x,.016,-.061),(x,.757,-.268)],.017,钢,8)
        g.管([(x,.017,-.564),(x,.752,-.274)],.017,钢,8)
        g.管([(x,.32,-.439),(x,.32,-.124)],.012,锈,8)
        for h in (-.067,-.511):g.螺丝(x,.031,h,.012)
        for t in (-1,1):
            g.加([(x+t*.016,y,h) for y,h in ((.598,-.202),(.751,-.248),(.598,-.324))],[(0,1,2)],钢)
    return g.成品('雨披 · 波纹卷边和抗风斜撑')


def awning(f,u,z,w,d=.82):
    n=max(6,round(w/.147))
    # 同规格铁皮仅小幅顺墙伸缩，安装深度和顶部锚固点按原窗位对齐。
    shade=n%3
    放置(f,u,z,雨披(n,shade),(w/(n*.147),d/.82,1))


def 风扇(g,front,shade):
    x=-.128;y=front;z=.002
    # 冷凝器深色回风腔与压模环，叶轮退入端圈内。
    g.轴(x,z,[(y-.003,.236),(y+.004,.236)],黑,96,True)
    g.轴(x,z,[(y,.232),(y+.043,.232),(y+.051,.229),(y+.052,.222),(y+.047,.216),(y,.217)],锌,96)
    # 五枚弯掠叶轮，横截面随叶展扭转，叶尖离壳保留七毫米。
    for i in range(5):
        rows=[]
        for r,a,w,h in ((.038,-.22,.26,.019),(.059,-.16,.27,.021),(.103,-.095,.29,.028),
                        (.149,.033,.34,.033),(.187,.242,.344,.031),(.203,.352,.289,.024),(.209,.39,.171,.020)):
            row=[]
            for j in range(16):
                q=(j/15-.5)*2
                angle=i*tau/5+a+w*q+.13*shade
                row.append((x+r*cos(angle),y+h+.008*q+.003*cos(q*pi),z+r*sin(angle)))
            rows.append(row)
        g.环面(rows,'#827767+m',wrap=False,rev=True)
        g.环面([rows[-1],[(u,v-.004,t) for u,v,t in rows[-1]]],钢,wrap=False)
    g.轴(x,z,[(y,.043),(y+.032,.046),(y+.039,.044),(y+.045,.036)],暗,32,True)
    # 最外圈钢丝带拱度，以三只环扣点焊在高出的横撑上。
    wire='#ABA798+m' if shade!=1 else '#878477+m'
    for i in range(10):
        r=.046+.0198*i
        v=y+.053+.014*(1-r/.229)
        g.轴(x,z,[(v+.00284*sin(j*tau/10),r+.00284*cos(j*tau/10)) for j in range(10)],wire,64 if i<5 else 92)
    for j in range(12):
        a=tau*j/12
        g.管([(x+r*cos(a),y+h,z+r*sin(a)) for r,h in ((.025,.072),(.212,.059),(.229,.055),(.241,.026))],.003,锌,12)
    g.轴(x,z,[(y+.066,.034),(y+.072,.037),(y+.078,.032),(y+.079,.026)],锌,32,True)
    g.轴(x,z,[(y+.078,.019),(y+.081,.019)],钢,24,True)
    g.螺丝(x,y+.081,z,.007)


def 弯管(points):
    """在每个折点两侧取三分之一段的弯管长度，直段与弯段相切。"""
    p=list(map(Vector,points))
    result=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        start=b.lerp(a,.335)
        end=b.lerp(c,.335)
        for q in (0.,.25,.5,.75,1.):
            result.append(start*((1-q)**2)+b*(2*q*(1-q))+end*(q*q))
    return result+[p[-1]]


@lru_cache(None)
def 机箱(variant,offset):
    g=组件();b=g.壳
    body=('#D3C9B5+s','#BFBBA9+s','#B4C0B7+s')[variant]
    cover=('#D8CEBA+m','#CBC6B3+m','#C1C8BC+m')[variant]
    v=offset
    # 机器的脚架从墙体向外伸出，让出背后排水立管的空间。
    for s in (-1,1):
        x=.148 if offset and s>0 else s*.36
        b(x,.014,-.36,.058,.03,.718,钢,.009)
        b(x-.022*s,.034,-.36,.013,.05,.718,锈)
        b(x,.29+.5*v,-.31,.06,.58+v,.019,钢)
        b(x+.022*s,.29+.5*v,-.337,.012,.58+v,.041,锈)
        g.管([(x,.045,-.673),(x,.486+v,-.329)],.016,钢,8)
        for h in (-.665,-.394,-.092):g.螺丝(x,.03,h,.0125)
        for q in (.127,.448):
            b(x,q+v,-.289,.087,.072,.027,黑,.007)
            b(x,q+v,-.27,.132,.066,.014,锌,.004)
            g.管([(x+.039*s,q+v,-.332),(x+.039*s,q+v,-.258)],.007,钢,6)
    b(0,.272+v,0,1,.389,.538,body,.029)
    b(0,.289+v,.273,1.024,.461,.031,cover,.011)
    b(0,.292+v,-.253,1.009,.441,.027,锌,.009)
    b(.376,.489+v,.001,.236,.045,.502,cover,.011)
    b(.247,.485+v,0,.011,.039,.508,钢,.004)
    # 百叶盖内衬、斜叶、红漆铭牌和黄铜铆钉。
    b(.373,.515+v,-.067,.165,.013,.204,暗,.006)
    for j in range(10):
        h=-.155+j*.0199
        rows=[[(x,y+v,h+d) for x in (.288,.456)] for y,d in ((.518,.006),(.525,.006),(.531,-.001),(.531,-.006))]
        g.环面(rows,cover,wrap=False)
    b(.373,.518+v,.173,.142,.016,.046,'#904032+s',.009)
    for h in (.165,.177):
        b(.37,.527+v,h,.093,.003,.003,'#E2D7B5')
    for dx in (-.455,.198,.467):
        for dz in (-.207,.214):
            g.螺丝(dx,.465+v if dx!=.467 else .511+v,dz,.009)
    for s in (-1,1):
        b(.498*s,.258+v,.064,.014,.258,.302,暗)
        for i in range(13):
            b(.506*s,.259+v,-.074+.023*i,.019,.252,.011,cover,.004)
    风扇(g,.4665+v,variant)
    # 冷媒两管从箱体右侧出，黄铜六角接头、保温层、包扎箍和穿墙套圈。
    for i in range(2):
        z=-.118-.066*i
        y=.25+v+i*.074
        r=.012+.005*i
        for beg,end,rad,col in ((.495,.531,.024,铜),(.526,.559,.027,钉),(.559,.602,r,铜)):
            g.管([(beg,y,z),(end,y,z)],rad,col,6 if rad>.025 else 10)
        path=[(.594,y,z),(.629,y,z),(.659,y,z-.009),(.68,y,z-.027),(.694,y,z-.067),
              (.694,y,z-.146),(.698,.247+v*.89,z-.304),(.722,.199+v*.7,z-.398),
              (.744,.16+v*.49,z-.427),(.752,.118+v*.37,z-.441),(.751,-.037,z-.443)]
        g.管(弯管(path),r+.006,'#B7AC92+s',12)
        for t in (.098,.144):
            g.管([(.694,y,z-t),(.694,y,z-t-.011)],r+.008,钢,9)
        g.轴(.751,z-.443,[(-.01,.038),(.012,.038)],灰套,16,True)
    # 排水软管经独立小卡箍贴墙落下。
    g.管(弯管([(.259,.254+v,-.247),(.259,.254+v,-.355),(.274,.248+v,-.389),(.32,.228+v,-.421),
          (.489,.139+v*.43,-.48),(.545,.091,-.561),(.559,.045,-.631),(.565,.042,-.965),
          (.569,.056,-1.017),(.587,.117,-1.053)]),.013,'#A5A591+s',10)
    b(.562,.026,-.844,.062,.054,.023,钢)
    return g.成品('冷凝机 · 斜托架和盘管')


灰套='#8C8174+s'


def ac(f,u,z):
    special=abs(f.x-13.6)<.01 and abs(f.y+18)<.01 and -2.6<u<-2.1
    shade=int(abs(f.x*13+u*9.12+z*6.2))%3
    放置(f,u,z,机箱(shade,.167 if special else 0.))
