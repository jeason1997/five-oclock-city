"""顺旧地块斜插到大平台之间的楼翼、屋顶街和住宅外梯。"""
from math import pi, tau, cos, sin, radians
from random import Random
from routes import stairs, rail


def build(g):
    import annex,civil
    cream='#D1C4AA'; green='#789B90'; pink='#BD8B7B'; blue='#3B676B'
    gray='#8F887D'; ochre='#BC9268'; dark='#323E43'; red='#9C4034'; steel='#57483F'
    bulb='#FFCD88*1.25'; light='#EDDDAB'
    rng=Random(416)
    panes=[dark,'#415657','#4B5655','#48555C','#3D484C','#52585A']
    def part(name):g.group('36 接坡 · 顺街加建',name)
    def box(x,y,z,w,d,h,c):g.box((x,y,z+h/2),(w,d,h),c)
    def wing(label,x,y,z,w,d,h,deg,c,style=0,sign='',back=False,sign_x=0):
        # 每栋有自己的走向。砖墙转角、连续玻璃廊、铁框封阳台共用当地坐标。
        part(label)
        a=radians(deg);u,v=cos(a),sin(a)
        def p(l,t,b):return x+u*l-v*t,y+v*l+u*t,z+b
        def rect(l,t,b,m,n,f,col):
            g.extrude([p(l+i*m,t+j*n,b) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],(0,0,f),col)
        public=annex.tower(g,label+' '+sign,x,y,z,w,d,h,c,a,style,3.16,back)
        if not public:rect(0,0,0,w,d,h-.15,c)
        rect(0,0,h-.55,w+.71,d+.71,.55,cream)
        for side in range(4):
            L,D=(w,d) if side%2==0 else (d,w)
            e=(1,0,-1,0)[side];f=(0,1,0,-1)[side]
            def point(q,t,b):return p(q*e+(D*.5+t)*f,q*f-(D*.5+t)*e,b)
            def panel(q,t,b,span,ht,col):
                g.poly([point(q+offset*span,t,b+ht*m) for offset,m in [(-.5,0),(.5,0),(.5,1),(-.5,1)]],col)
            def strip(q,t,b,span,dep,ht,col):
                g.extrude([point(q+off*span,t+f1*dep,b) for off,f1 in [(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]],(0,0,ht),col)
            k=max(1,int(h/3.16)); step=h/k; n=max(2,round((L-1)/3.82)); pitch=(L-1)/n
            front=side==(2 if back else 0)
            for j in range(k):
                b=j*step
                if (z+b<0 or side==2 and not front) and j%4:
                    col=rng.choice(panes)
                    if not public:panel(0,.06,b+.72,L-1.17,step*.52,col)
                    continue
                for i in range(n):
                    q=(i+.5-n/2)*pitch
                    col=bulb if rng.random()<.021 else rng.choice(panes)
                    if not public:panel(q,.08,b+.63,pitch*(.94 if style else .69),step*.61,col)
                    if front:
                        if not public:panel(q,.13,b+.7,.116,step*.58,gray)
                        if not public and style==2 and i==1:
                            strip(q,.61,b,pitch,1.36,.72,green)
                            strip(q,.66,b+.71,pitch-.2,1.29,step-.71,dark)
                            for f2 in [-1,0,1]:panel(q+f2*pitch*.28,1.36,b+.68,.105,step-.68,gray)
                    if front and j%4==1 and i%3==2:strip(q,.28,b+.09,1.02,.81,.75,cream)
                if front and (style==1 or j%4==0):
                    strip(0,.42,b-.06,L+.17,.92,.55,cream if j%5 else blue)
            if front and style!=1:
                for k in range(n+1):
                    if k%3!=1:strip(pitch*(k-n/2),.24,0,.39,.66,h+.36,cream)
        if sign:
            s=1 if back else -1
            height=min(4.35,.57*w/len(sign),.41*h)
            height=min(height,(w-2*abs(sign_x)-.35)/(len(sign)+1.26))
            m=height*(len(sign)+1.26)
            rect(sign_x,s*(d/2+1.11),h-height*1.75,m,.69,height*1.43,blue if style==1 else red)
            for l in [-.4,.4]:rect(sign_x+l*m,s*(d/2+.31),h-height*1.4,.37,1.69,.64,steel)
            g.text(sign,p(sign_x,s*(d/2+1.51),h-height*1.04),height,light,False,a+(pi if back else 0))
        if style!=2:
            rect(.16*w,.1*d,h,w*.42,d*.43,3.56,gray)
            rect(.16*w,.1*d,h+3.51,w*.46,d*.47,.24,green)
            pt=p(-.31*w,.22*d,h)
            g.beam(pt,(pt[0],pt[1],pt[2]+5.72),.098,steel,6)
            for i in range(3):g.beam(p(-.31*w-1.59,.22*d,h+5.7-i*.39),p(-.31*w+1.59,.22*d,h+5.7-i*.39),.062,steel,5)
    # 不同地块退入山坡，背向的楼顶成为另一条巷的入口。北面补上旧货栈的后进。
    wing('南关 · 南华旅社',-77,-140,37,40,13,58,-8,pink,2,'南華旅社',True)
    wing('南关 · 女工夜校',-68,-157,11.8,36,10,58,11,green,1,'制衣社')
    wing('南关 · 礼堂侧翼',-94,-136,38,13,23,79,12,cream,0,'影院',True)
    wing('南关 · 旧澡堂',-53,-150,12,20,10,38,-14,ochre,1,'浴室',True)
    wing('南关 · 明渠东楼',-11,-143,-95.92,24,8,127,16,pink,1,'华南书店')
    wing('南关 · 旧食品厂',-32,-151,-95.91,15,15,144,-12,green,2,'糖厂')
    wing('南关 · 邮车调度',14,-161,56,28,13,33,10,cream,0,'邮车调度',True)
    wing('南关 · 乡镇电话',54,-161,30,39,14,24,-6,green,1,'长途电话',True)
    wing('小东街 · 船员家属楼',158,-144.9,-95.9,16,10,248,5,ochre,0,'海员之家')
    wing('小东街 · 码头冷库',134,-139,-95.91,29,9,183,-4,blue,1,'冷库',True,9)
    # 后坡阶梯向东北逐次加高，两个切角挡住过于直白的场地边线。
    wing('北岭 · 粮库',114,122,-95.92,16,39,239,-9,pink,1)
    wing('北岭 · 造纸厂宿舍',144,114,-95.93,36,24,272,-7,green,2,'造纸厂')
    wing('北岭 · 石阶钟表巷',147,144,-95.91,28,18,247,17,ochre,0)
    wing('北岭 · 测候站后院',110,153,-95.9,46,14,265,3,cream,2)
    wing('北岭 · 北台家属楼',122,140,129,16,20,94,12,green,1,'北台')
    wing('北岭 · 红砖档案馆',71,154,-95.91,25,16,306,-8,pink,0,'档案馆')
    wing('北岭 · 工厂公寓',38,153,-95.9,42,15,265,3,gray,1)
    wing('北岭 · 二轻局东楼',27,154,165,13,14,74,6,green,2,'轻工')
    wing('北岭 · 打印社',-10,152,-95.9,48,15,260,-4,ochre,0)
    wing('北岭 · 外贸粮栈',-98,150,-95.9,43,15,295,-6,green,1)
    wing('北岭 · 茶仓里',-130,143,-95.98,20,24,312,12,cream,2)
    wing('北岭 · 流动图书站',-148,131,-95.93,22,27,245,-12,red,1,'图书站')
    part('北岭 · 石砌地基')
    box(-1,155,-98.94,326,21,2.98,'#666258')
    # 旧楼顶另起三条斜街，落差带来的地方加设外廊，下面仍能看见厂区。
    wing('天街 · 校医院',-99.4,74,54,13,48,96,9,green,1,'校医院')
    wing('天街 · 悬挑洗衣楼',-80,90,108,29,16,44,6,pink,2,'洗衣')
    wing('天街 · 空中体育组',-73,86,151.91,16,12,28,-5,cream,0,'体校')
    wing('天街 · 图书馆家属院',-20,95,103,31,14,45,-6,ochre,1,'文印室')
    wing('天街 · 仓库顶的药房',55,94,107,25,13,24,-7,green,2,'药房')
    wing('天街 · 五交化',88,91,53,17,32,97,-17,pink,1,'五交化')
    wing('天街 · 机务新村',100,54,79,13,45,100,-8,green,0,'机务新村')
    wing('天街 · 挂在侧边的联营百货',97,5,95,14,35,47,13,ochre,2,'百货',True)
    wing('天街 · 电影机械厂',107,-42,76,18,33,48,-12,cream,1,'机械厂')
    wing('天街 · 五层锅炉工宿舍',90,-88,58,36,14,34,17,pink,1,'职工宿舍')
    wing('天街 · 东南向旧烟楼',98,-116,48,9,23,74,-8,green,2)
    wing('天街 · 鞋厂车间',-91,-91,68,18,37,53,-11,pink,1,'鞋厂')
    # 承台与立柱把朝街挑出的部分落回下层平台。
    part('换乘层 · 短柱与鱼腹梁')
    for x,y,z,w,d,bottom in [(-99.4,74,54,12,44,17.12),(-80,90,108,27,16,57),
             (-20,95,103,28,13,30),(55,94,107,25,10,19),(88,91,53,19,31,16),
             (100,54,79,13,41,17),(97,5,95,12,33,26),(107,-42,76,17,30,-96),
             (90,-88,58,32,15,0),(98,-116,48,9,19,0),(-91,-91,68,15,29,8.55)]:
        box(x,y,z-1.34,w+1,d+.5,1.36,gray)
        for s in [-1,1]:
            for k in [-1,1]:
                xx=x+w*s*.29;yy=y+d*k*.31
                box(xx,yy,bottom,1.43,1.57,z-bottom-1.01,gray)
                g.beam((xx,yy,z-7.2),(xx+s*.17*w,yy+k*.14*d,z-1.19),.62,cream,6)
    # 西山登云邨的天井边走出门廊，沿八跑外梯攀上设计院。平台净高按原标高取差。
    part('登云邨 · 公共梯')
    box(-103.5,-57,97.31,12.3,9.5,.52,cream)
    box(-105,-57,52,3,5.2,45.34,gray)
    box(-103.5,-57,120.55,12.3,2.01,.52,cream)
    box(-105,-55,120.55,3.64,3.52,.52,cream)
    box(-100.58,-47.7,85.4,6,2.2,12.42,gray)
    box(-103.4,-47.7,84.83,6.75,2.5,1,gray)
    for i in range(8):
        y1,y2=((-56,-48.7) if not i%2 else (-48.7,-56))
        x=-101.9 if not i%2 else -99.25
        z=97.83+i*2.905
        stairs(g,'登云邨 · 上街梯',(x,y1,z),(x,y2,z+2.905),2.31)
        part('登云邨 · 公共梯')
        box(-100.58,y1+(-1 if i%2==0 else 1),z-.38,5.42,2.17,.38,cream)
    for y in [-58,-46.6]:
        box(-100.58,y,97.8,.67,.58,23.17,gray)
    for z in [97.83,121.07]:
        rail(g,(-109.1,-58.01,z),(-97.64,-58.01,z))
    for i in range(1,8):
        y=-46.79 if i%2 else -57.95
        h=97.83+2.905*i
        rail(g,(-103.31,y,h),(-97.93,y,h))
        for x in [-103.11,-98]:
            box(x,y,97.78,.28,.31,h-97.76,gray)
    rail(g,(-103.2,-56,121.07),(-103.2,-54,121.07))
    rail(g,(-97.74,-58,121.07),(-97.74,-56,121.07))
    # 向街挑出一层冰室，以楼顶雨棚接入主楼。
    part('登云邨 · 机电招待所')
    for x,y in [(-108,-41),(-108,30),(-113,41)]:
        civil.levels(g,'机电招待所门店'+str(y),x,y,121.08,7.88,5.62,1,cream,
                     '食堂' if y==30 else '百货',1,3.48)
        box(x,y-3.32,123.76,8.39,2.22,.32,red)
    for x,y,h,t in [(-108,-41,121,'洗印'),(-108,30,121,'茶楼'),(-113,41,121,'门市部')]:
        box(x,y-4.32,h+2.81,6.44,.25,.98,cream)
        g.text(t,(x,y-4.48,h+3.31),.73,red)
    wing('设计院 · 下檐冷饮店',-103.7,-26.45,121.07,8.75,15.1,5.2,0,blue,0,'冷饮店')
    part('登云邨 · 天台街市')
    box(-102,-27.5,120.39,11.2,23,.68,cream)
    rail(g,(-96.6,-39,121.07),(-96.6,-16,121.07))
    for y in [-36,-29,-22]:
        g.beam((-108,y,112.4),(-98,y,120.3),.62,gray,6)
    for x,y,z in [(-151,130,149),(-94,-133,117),(-109,153,199),(-87,90,152),(144,141,151),(38,156,169)]:
        for k in range(10):
            def mast(m,j):
                a=tau*j/3
                return x+(1.53-m*.127)*cos(a),y+(1.53-m*.127)*sin(a),z+m*2.16
            for i in range(3):
                c=red if k%4<2 else cream
                g.beam(mast(k,i),mast(k+1,i),.095,c,5)
                g.beam(mast(k,i),mast(k,i+1),.11,c,5)
                g.beam(mast(k,i),mast(k+1,i+1),.065,steel,5)
        g.sphere((x,y,z+21.6),.43,'#FF5220*3',8,4)
