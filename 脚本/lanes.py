"""下城架空公交。主道和支线在分岔处共用边线，坡度不同，随后汇流。"""
from math import ceil, pi
from mathutils import Vector

wall='#BCB099'; gray='#908D80'; edge='#D9CBB0'; steel='#524C43'
teal='#3E7474'; brick='#A04637'; glass='#2F4145'; ochre='#DEAE59'
bulb='#FFD094*1.8'; head='#FBEEBE*2.15'; red='#EB4121*1.1'

def build(g):
    def part(name):
        g.group('27 下城公交与坡道',name)
    def box(x,y,z,w,d,h,c):
        g.box((x,y,z+h/2),(w,d,h),c)
    def rod(a,b,r,c):
        g.beam(a,b,r,c,5)
    def stop(x,y,z,side,target,label):
        # 候车檐、站牌、沿楼接驳板均和车道标高对齐。
        part('招呼站 · '+label)
        sign=side
        def Y(d):return y+sign*d
        depth=abs(y-target)
        box(x,Y(1.22),z-.76,13,2.5,.94,wall)
        box(x,y,z+.08,12.9,.17,.13,ochre)
        box(x+3,(target+y)/2,z-.56,3.3,depth,.74,wall)
        for k in (-1,1):
            a=x+3+1.57*k
            box(a,(target+Y(2.42))*.5,z+.17,.16,depth-2.42,.74,teal)
            rod((a,Y(2.42),z+.93),(a,target,z+.93),.08,edge)
            rod((x+4*k,target,z-6),(x+4*k,Y(.2),z-.59),.28,gray)
        box(x+3,target,z+.15,3.2,1.56,3.2,gray)
        box(x+3,target-sign*.85,z+.18,2.63,.25,2.57,glass)
        box(x+3,target-sign*.78,z+2.78,3.36,1.97,.28,teal)
        for a,w in [(-2.57,7.86),(5.56,1.86)]:box(x+a,Y(2.35),z+.15,w,.18,.81,gray)
        for a in (-5.5,-2.4,.7):
            box(x+a,Y(2),z+.17,.15,.15,2.89,teal)
            rod((x+a,Y(2),z+2),(x+a,Y(.33),z+3.11),.061,teal)
        box(x-2.4,Y(1.24),z+3,7.43,2.49,.28,teal)
        box(x-2.4,Y(.07),z+2.86,6.8,.12,.11,bulb)
        box(x-2.5,Y(1.76),z+.56,5.4,.41,.11,brick)
        box(x+5.48,Y(.84),z+.18,.13,.13,3,steel)
        g.beam((x+5.48,Y(.73),z+3),(x+5.48,Y(.95),z+3),.63,brick,10)
        box(x+5.48,Y(.84),z+3,1.29,.26,.24,edge)
        box(x+5.48,Y(.84),z+1.77,1.23,.2,1.08,edge)
        for h in (1.95,2.23,2.51):box(x+5.48,Y(.84),z+h,1.03,.24,.098,teal)
        box(x-2.4,Y(.13),z+3.21,5.5,.26,1.02,brick)
        g.text(label,(x-2.4,Y(-.04),z+3.72),.78,edge,angle=0 if side==1 else pi)
    def bus(x,y,z,s,col):
        # 停车段为水平直道。车体沿行驶方向翻转，车门朝靠站一侧。
        part('老式公交车 '+str(x))
        def b(a,d,k,w,t,h,c):box(x+s*a,y+s*d,z+k,w,t,h,c)
        b(0,0,.38,9.6,2.26,.94,col)
        b(0,0,1.26,9.58,2.29,.41,edge)
        b(0,0,1.66,9.46,2.28,1.22,glass)
        b(0,0,2.86,9.56,2.38,.17,edge)
        b(0,0,3.02,9.21,2.17,.15,wall)
        b(-1,0,3.14,1.92,1.25,.15,gray)
        for q in (-1,1):
            b(q*4.8,0,.41,.16,2.32,.16,steel)
            b(0,1.14*q,1.03,9.56,.046,.085,ochre)
            for i in range(-4,5):
                b(i*1.155,1.14*q,1.62,.082,.047,1.25,edge)
            for k in (-3.04,3.0):
                g.beam((x+k,y+q*.93,z+.504),(x+k,y+q*1.22,z+.504),.512,'#292627',10)
                g.beam((x+k,y+q*1.21,z+.504),(x+k,y+q*1.24,z+.504),.28,gray,8)
            b(4.81,q*.79,.73,.09,.32,.26,head)
            b(-4.82,q*.85,.81,.08,.33,.24,red)
            b(4.72,q*1.19,1.17,.18,.35,.13,steel)
            b(4.73,q*1.34,1.29,.12,.23,.41,glass)
        b(4.73,0,1.64,.06,.09,1.24,wall)
        b(4.77,0,2.52,.12,1.33,.41,steel)
        b(4.85,0,2.61,.06,.89,.2,bulb)
        b(4.82,0,.65,.09,.93,.41,steel)
        for d in (-1.7,4.06):
            b(d,-1.18,.41,1.05,.075,2.45,steel)
            b(d,-1.22,.5,.91,.045,2.28,glass)
            b(d,-1.25,.41,.07,.046,2.45,gray)

    def road(name,path,w,piers,stops,branch=None):
        # 横断面依车道主方向按 x 排列，分岔起、终端共用主道侧的一条边线。
        part(name)
        def at(x):
            for (l,y,z),(r,v,h) in zip(path,path[1:]):
                if l<=x<=r:
                    t=(x-l)/(r-l)
                    return Vector((x,y+t*(v-y),z+t*(h-z)))
            raise ValueError(x)
        def pier(x,y,z,r):
            # 南坡跨在货仓上的桥脚收在屋顶，跨度较大的节点落在实地。
            bottom=-96
            if y<-190:
                for cx,cy,width,h in [(-115,-209,38,-39),(-83,-209,21,-57),
                        (-51,-210,33,-32),(-15,-210,36,-67),(20,-211,22,-46),
                        (52,-209,29,-62),(87,-206,35,-43),(123,-208,20,-32)]:
                    if abs(x-cx)<width*.5 and abs(y-cy)<6:
                        bottom=h-.24
                        box(x,y,bottom,2.54,2.54,1.38,wall)
                        break
            box(x,y,bottom,1.72,1.87,z-1.17-bottom,gray)
            box(x,y,z-2.44,2.62,2*r-.18,1.35,wall)
            for s in (-1,1):
                rod((x,y,z-8.23),(x,y+s*(r-.66),z-2.35),.48,wall)
        for x in piers:pier(*at(x),w)
        keys={x for x,y,z in path}
        for x,s,_,_ in stops:keys.update([x-6.5,x+6.5])
        if branch:
            lo,hi,spurs=branch
            keys.update((lo,lo+14,hi-14,hi))
        def strip(a,b,left,right,junction,center=True):
            p=Vector(a);q=Vector(b)
            def u(t,s,dz=0):
                return p.lerp(q,t)+Vector((0,s,dz))
            def band(l,r,h,depth,c):
                g.extrude([u(0,l,h),u(1,l,h),u(1,r,h),u(0,r,h)],(0,0,-depth),c)
            band(left,right,-.008,1.13,wall)
            g.poly([u(0,left),u(1,left),u(1,right),u(0,right)],'#575855')
            for side,outer in [(-1,left),(1,right)]:
                c=outer-side*.17
                band(c-.15,c+.15,-1.12,.88,gray)
                if side in junction:continue
                band(c-.16,c+.16,.63,.84,gray)
                band(c-.11,c+.11,1.02,.39,teal)
            if center:
                n=ceil((q.x-p.x)/6.15)
                for i in range(n):
                    l=(i+.17)/n;r=(i+.68)/n
                    g.poly([u(l,-.083,.029),u(r,-.083,.029),u(r,.083,.029),u(l,.083,.029)],'#DECCA1')
        xs=sorted(keys)
        for a,b in zip(xs,xs[1:]):
            opening=[s for x,s,_,_ in stops if x-6.5<=a and x+6.5>=b]
            if branch and (lo<=a and b<=lo+14 or hi-14<=a and b<=hi):opening.append(1)
            strip(at(a),at(b),-w,w,opening)
        # 单行匝道各用一个 14 米的开口与干线并合。开口对侧也留出转向净空。
        if branch:
            offset=Vector((0,w+2,0))
            spur=[at(lo)+offset,at(lo+14)+offset,*map(Vector,spurs),at(hi-14)+offset,at(hi)+offset]
            for i,(a,b) in enumerate(zip(spur,spur[1:])):
                strip(a,b,-2,2,[-1] if i==0 or i==len(spur)-2 else [],False)
                if i>0:pier(*a,2)
        for i,x in enumerate(piers):
            s=-1 if i%2==1 or branch else 1
            if any(abs(x-pos)<8 for pos,_,_,_ in stops):continue
            X,Y,Z=at(x); y=Y+(w-.17)*s
            box(X,y,Z,.27,.27,1.4,gray)
            rod((X,y,Z+1.35),(X,y,Z+4.86),.096,teal)
            rod((X,y,Z+4.86),(X,y-1.69*s,Z+5.38),.091,teal)
            box(X,y-1.91*s,Z+5.26,.48,1.17,.2,steel)
            box(X,y-1.91*s,Z+5.21,.36,1.04,.07,bulb)
        for j,(x,s,target,label) in enumerate(stops):
            _,y,z=at(x)
            stop(x,y+s*w,z,s,target,label)
            bus(x,y+s*(w-1.64),z,-s,[brick,teal,'#415F80'][j])
        for i in (0,-1):
            # 洞门包住与旧楼相接的一段路基，标明隧道净空。
            part(name+' · 洞门')
            x,y,z=path[i]
            s=-1 if i else 1
            box(x+s*.4,y,z,.6,2*w,5.1,'#232427')
            for side in (-1,1):
                box(x+s*.83,y+side*w,z-1.15,1.75,.75,6.7,wall)
                for j in range(3):
                    box(x+s*1.79,y+side*w,z+1+j*1.32,.21,.72,.62,brick)
            box(x+s*1.45,y,z+5.06,3.76,2*w+1.07,.87,wall)
            box(x+s*2.86,y,z+4.95,.23,2*w-1.08,.14,bulb)
    road('江岸路 · 旧码头快慢线',[
        (-105.5,-39,-28),(-94,-39,-28),(-84,-42.1,-29.4),(-72,-42.1,-29.4),
        (-62,-39.2,-28.1),(-46,-37.4,-27.8),(-29,-37.9,-29.7),(-23,-39.4,-30.25),
        (-9,-39.4,-30.25),(9,-43.6,-32.36),(24,-43.6,-33.4),(40,-40.4,-32.2),
        (54,-40.4,-32.2),(62,-40,-31.55),(77,-40,-31.55),(87,-41.21,-30.61),
        (97,-39,-29.66),(105,-39,-29.66)],3.59,
        [-96,-71,-52,-27,-6,16,37,57,75,97],[(69,-1,-55.28,'食堂')],
        (-23,54,[(8,-32.98,-29.3),(24,-31.53,-30.36)]))
    road('北岭路 · 厂街',[
        (-107,29,-16),(-90,29,-16),(-77,28.08,-17.43),(-64,27.28,-17.4),
        (-44,30.32,-15.3),(-29,28.72,-14.7),(-14,28.72,-14.7),
        (8,27.06,-16.8),(30,26.65,-19.54),(42,29.11,-20.6),
        (58,29.11,-20.6),(72,31.1,-19.63),(94,31.17,-17.39),
        (109,32.38,-16.33),(120.5,32.38,-16.33)],3.54,
        [-98,-80,-61,-39,-14,4,23,43,64,85,101,117],[(-21,1,36.54,'北岭'),(50,-1,20.5,'邮电')])
    road('南坡 · 货场双层外环',[
        (-138,-199,-8.3),(-131,-199,-8.3),(-119,-205.2,-9.1),(-107,-207.4,-9.9),
        (-89,-204.2,-10.7),(-74,-204.2,-10.7),(-60,-207.48,-11.4),
        (-46,-207.48,-11.4),(-25,-211.28,-13.6),(-5,-213.9,-16.4),
        (10,-213.9,-17.64),(26,-209.9,-17.8),(40,-209.9,-17.8),
        (55,-207.62,-16.34),(72,-204.73,-14.65),(91,-204.73,-14.65),
        (104,-204.86,-14.16),(120,-205,-13.41),(133,-202,-12.62),(137,-202,-12.62)],4.1,
        [-128,-107,-84,-60,-42,-21,2,23,45,66,80,108,126],
        [(-79,1,-192.12,'纺织'),(80,1,-195.32,'南岸')],
        (-60,40,[(-25,-201.33,-10.65),(-4,-206.14,-11.87),(12,-206.57,-14.53)]))
