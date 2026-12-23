"""西山旧邨、机电设计院、无线电台和跨街宿舍。西山三层街的基底各自独立。"""
from math import cos, sin, pi, tau
from random import Random
from routes import rail, walk
from skyline import rink


def build(g):
    import high_rooms as hr
    stone='#CCBCA0'; pale='#D9CAAB'; amber='#F8C36D*1.4'
    deep='#324246'; blue='#32626C'; green='#75A098'; red='#9B4037'
    rose='#B37E6D'; beige='#A99886'; iron='#493B39'; gold='#CF8B40'
    glass=['#334446','#57645E','#505856','#405458','#445253','#635443']
    rng=Random(1804)
    def part(name):g.group('33 西山 · 筒楼与无线电台',name)
    def b(x,y,z,w,d,h,c):g.box((x,y,z+h*.5),(w,d,h),c)
    def cyl(x,y,z,r,h,c,n=20):g.cyl((x,y,z+h/2),r,h,c,n)
    def plaque(name,x,y,z,w,h,c,side=0,vertical=False,fg=pale):
        a=side*pi/2; u=sin(a);v=-cos(a)
        g.box((x,y,z),(.52,w,h) if side%2 else (w,.52,h),c)
        for q in [-1,1]:
            g.box((x+u*.28,y+v*.28,z+q*(h/2-.26)),(.08,w,.18) if side%2 else (w,.08,.18),beige)
        g.text(name,(x+u*.33,y+v*.33,z),min(.75*h,.84*w/len(name)) if not vertical else min(.78*w,.84*h/len(name)),fg,vertical,a)
    def flats(x,y,z,w,d,n,c,kind=0,step=3.22,rooms=None):
        end=z+step*n
        if rooms:
            for k in range(n):
                if k not in rooms:
                    b(x,y,z+k*step,w,d,step,c)
                    continue
                label,method,u,v,W,D=rooms[k]
                h=step-.46 if k==n-1 else step
                room=hr.Hall(g,label,u,v,z+k*step,h)
                hr.shell(g,hr.rect(x,y,w,d),z+k*step,h,c,.704,.402,3.12,
                         doors=(0,1) if not k else ())
                if method=='餐厅':room.cafe(W,D)
                if method=='阅览':room.cafe(W,D,True)
                if method=='机房':room.control(W,D)
                if method=='教室':room.offices(W,D)
                if method=='礼堂':room.stage(W,D,2.5)
                room.finish()
        else:
            b(x,y,z,w,d,n*step-.19,c)
        b(x,y,end-.46,w+.75,d+.76,.46,stone)
        for side in range(4):
            u=(1,0,-1,0)[side];v=(0,1,0,-1)[side]
            length,depth=(d,w) if side%2 else (w,d)
            def xy(a,t):return (x+u*a+v*(depth*.5+t),y+v*a-u*(depth*.5+t))
            def ribbon(a,t,h,span,high,col):
                g.poly([(*xy(a+q*span/2,t),h+e*high) for q,e in [(-1,0),(1,0),(1,1),(-1,1)]],col)
            cnt=max(2,round(length/(4.7 if kind else 3.45)))
            pitch=(length-.96)/cnt
            for k in range(n):
                h=z+k*step
                for j in range(cnt):
                    a=(j+.5-cnt/2)*pitch
                    col=amber if rng.random()<.036 else rng.choice(glass)
                    if rooms and k in rooms:continue
                    ribbon(a,.057,h+.78,pitch*(.94 if kind else .71),step*.59,col)
                    if kind and side in (0,1):
                        ribbon(a,.1,h+.72,.1,step*.62,beige)
                        ribbon(a,.11,h+step*.64,pitch*.95,.095,beige)
                if kind==2 or (kind==1 and k%4==0):
                    a,t=xy(0,.33)
                    b(a,t,h+.04,.76 if v else length,length if v else .76,.53,stone if k%5 else blue)
            if kind==0:
                for j in range(2,cnt,3):
                    a,t=xy((j-cnt/2)*pitch,.27)
                    b(a,t,z,.54,.55,end-z,stone)
        return end

    # 用整座屋顶托起旧邨环院。洞口朝向学校，楼层从西北逐段跌至敞开的东南门洞。
    part('登云邨 · 上街地坪与戏水池')
    cx,cy=-134,-96
    b(-134,-95,95.79,59,80,1.55,beige)
    b(-134,-95,97.34,59.5,80.8,.49,stone)
    b(-148,-63,45,14,26,51,green)
    b(-144,-129,33,15,16,63,rose)
    for k in range(13):
        b(-155.1,-63,47+k*3.58,.23,22,2.1,deep)
        b(-144,-137.1,39+k*4.2,13,.25,2.54,blue)
    cyl(cx,cy,97.81,15,.44,pale,40)
    cyl(cx,cy,98.25,11.43,.18,blue,40)
    cyl(cx,cy,98.43,10.98,.08,'#55A8A7',40)
    cyl(cx,cy,98.48,5.25,.29,stone)
    # 天井下的蘑菇凉亭与跳色栏圈。
    for j in range(3):
        x=cx-2+3*j;y=cy+3*sin(j*3.4)
        cyl(x,y,98.74,.31,3+j,pale)
        cyl(x,y,101.72+j,2.6,.22,pale)
        for k in range(12):
            g.poly([(x,y,103.1+j)]+[(x+2.63*cos(a),y+2.63*sin(a),101.95+j) for a in [k*tau/12,(k+1)*tau/12]],pale if k%2 else [red,blue,gold][j])
    for j in range(8):
        a=j*pi/4
        x,y=cx+13*cos(a),cy+13*sin(a)
        cyl(x,y,98.2,.11,2.65,iron,6);g.sphere((x,y,100.89),.43,amber,8,4)
    start=.41;delta=tau/32
    def at(k,r,h):
        a=start+k*delta
        return cx+r*cos(a),cy+r*sin(a),h
    def arc(k,r1,r2,h,thick,c):
        ring=[at(i,r,h) for i,r in [(k,r1),(k,r2),(k+1,r2),(k+1,r1)]]
        g.extrude(ring,(0,0,thick),c)
    def band(k,r,h,high,c,left=.03,right=.97):
        p=[at(k+s,r,z) for s,z in [(left,h),(right,h),(right,h+high),(left,h+high)]]
        g.poly(p if r>21 else p[::-1],c)
    for k in range(27):
        part('登云邨 · 弧形走廊 %d'%(1+k//6))
        n=[16,25,31,29,22,18,12][k//4]
        z=97.83; roof=z+n*3.03
        col=[stone,rose,stone,green,beige,stone,rose][k//4]
        arc(k,18.7,27.95,z,n*3.03,col)
        arc(k,16.6,28.46,roof-.11,.68,pale)
        arc(k,17.1,17.42,roof+.53,.95,col)
        arc(k,27.6,27.94,roof+.53,.95,col)
        if k%4 in [1,2]:arc(k,20,25,roof+.57,3.2,beige)
        for j in range(n):
            h=z+j*3.03
            band(k,28.04,h+.7,1.72,rng.choice(glass),.08,.92)
            band(k,28.09,h+.68,1.8,stone,.47,.51)
            band(k,28.1,h+1.99,.09,beige,.08,.92)
            if k%3==0:
                arc(k,27.93,29.17,h,.7,blue if j%7==1 else stone)
                band(k,29,h+.7,2.32,rng.choice(glass))
                for e in [.01,.33,.66,.95]:band(k,29.06,h+.65,2.38,pale,e,e+.032)
            elif j%4==0:arc(k,27.9,28.33,h,.24,stone)
            band(k,18.64,h+.04,2.39,rng.choice(glass) if rng.random()>.027 else amber)
            arc(k,16.36,18.78,h,.24,stone)
            band(k,16.34,h+.19,.8,[red,green,blue,beige][(j//5)%4],0,1)
            band(k,16.29,h+1.14,.092,pale,0,1)
        g.beam(at(k+.025,16.58,z),at(k+.025,16.58,roof),.16,stone,6)
    for k,n in [(0,16),(27,12)]:
        x,y,_=at(k,22,0)
        cyl(x,y,97.85,3.67,n*3.03+4.1,stone)
        for j in range(n):
            g.beam((x+3.48,y,99.52+j*3.03),(x+3.81,y,99.52+j*3.03),1.06,blue,12)
        cyl(x,y,101.95+n*3.03,4.2,.49,red)
    plaque('登雲邨',-109.68,-107.2,107.8,5.32,17,red,1,True)
    b(-112,-108,97.85,4.21,5,19.2,stone)
    part('西山 · 门洞里的餐厅和升降梯')
    flats(-126,-129,97.83,20,10,4,green,1,rooms={
        i:('登云邨 · 海燕冰室 %d'%(i+1),'餐厅' if i<3 else '阅览',-126,-129,18.9,9.74)
        for i in range(4)})
    plaque('海燕冰室',-126,-134.43,109.14,18.6,3.52,blue)
    flats(-115,-64,97.83,17,12,3,rose)
    b(-106.4,-119,-95.95,5,9,193.95,beige)
    for j in range(21):b(-103.78,-119,9.5+j*4.15,.37,5.3,2.72,deep)
    walk(g,'登云邨至工人招待所',[(-106,-119,58),(-97,-116.6,58)],3.4,'glass')

    # 十字交叠的旧设计院。纵、横翼各自有整层教室和外挑的工艺试验室。
    part('机电设计院 · 三根交通核')
    b(-134,-6,118.17,59.2,98,2.21,beige)
    b(-134,-6,120.38,60.1,98.6,.69,stone)
    for x,y,w,d,top,c in [(-148,-34,15,19,230,rose),(-122,-11,16,19,274,green),(-149,25,16,20,253,stone)]:
        b(x,y,121,w,d,top-121,c)
        for side in [-1,1]:
            for k in [-1,1]:
                b(x+side*(w/2+.33),y+k*d*.32,121,.92,1.16,top-121,pale)
                b(x+w*k*.31,y+side*(d/2+.35),121,1.65,.8,top-121,beige)
            for j in range(int((top-121)/3.45)):
                b(x+side*(w/2+.14),y,121.87+3.45*j,.5,d*.42,1.94,deep if j%8 else blue)
                b(x,y+side*(d/2+.15),121.87+3.45*j,w*.46,.49,1.86,deep)
        b(x,y,top,w+1.4,d+1.3,.85,stone)
    for j,(x,y,w,d,z,n,c) in enumerate([
            (-135,-32,63,18,136,5,stone),(-135,25,62,18,147,4,rose),
            (-115,0,18,92,165,6,green),(-150,-4,18,97,179,6,beige),
            (-130,-29,79,21,201,5,stone),(-130,22,80,21,212,5,red),
            (-118,-5,19,91,236,5,stone),(-133,-12,70,17,258,4,green)]):
        part('机电设计院 · '+['广播器材','装配试验','学员宿舍','研究所','绘图楼','空中大礼堂','报务学校','少年活动站'][j])
        b(x,y,z-1,w+.86,d+.86,1,iron)
        # 电梯核贯穿各翼，教室和机房布置在悬挑端，跨层斜撑避开前排座椅。
        spaces=[
            ('广播器材 · 联调席','机房',-121.8,-32,21,12),
            ('装配试验 · 工位','教室',-119,25,21,12),
            None,
            ('研究所 · 终端室','教室',-150,-4,12,23),
            ('绘图楼 · 设计室','教室',-116,-29,27,14),
            ('空中大礼堂 · 讲堂','礼堂',-113,22,19,14),
            ('报务学校 · 机房','教室',-118,20,12,25),
            ('少年活动站 · 读书室','阅览',-106,-12,11,12)]
        rooms=None
        if spaces[j]:
            label,method,u,v,W,D=spaces[j]
            rooms={k:(label+' %d'%(k+1),method if k==2 else '教室',u,v,W,D)
                   for k in range(1,n)}
        flats(x,y,z,w,d,n,c,2,3.55,rooms)
        # 翼端斜托与窗间深肋。
        for s in (-1,1):
            for t in (-1,1):
                if w>d:
                    xx=x+s*(w/2-.8);yy=y+t*d*.39
                    g.beam((xx-12*s,yy,z-1.24),(xx,yy,z+4.5),.84,pale,5)
                else:
                    xx=x+t*w*.39;yy=y+s*(d/2-.8)
                    g.beam((xx,yy-12*s,z-1.24),(xx,yy,z+4.5),.84,pale,5)
            m=round(max(w,d)/7)
            for k in range(m+1):
                off=(k/m-.5)*(max(w,d)-.82)
                a=x+off if w>d else x+s*w/2
                t=y+s*d/2 if w>d else y+off
                b(a,t,z-1.24,.63 if w>d else 2.42,2.42 if w>d else .63,3.55*n+1.47,pale)
    # 局部空中院子再生出住宅、画室、传达室和球灯。
    part('机电设计院 · 夹层屋顶街')
    for x,y,z,w,d,n,c in [(-147,-5,121.07,18,31,8,rose),(-115,-46,121.07,18,12,4,beige),
            (-135,37,121.07,21,11,5,green),(-97,-29,218.75,10,16,3,rose),
            (-150,22,229.75,13,14,5,green),
            (-115,-35,253.75,13,16,3,rose),(-156,-12,272.2,15,14,2,stone)]:
        flats(x,y,z,w,d,n,c,1)
    for k in [-1,1]:
        b(-126+k*12,-41.6,210,1,4.85,1.36,iron)
        b(-90,22+k*6,220,3.1,1,1.36,iron)
        b(-126+k*13,-21,265,1,1.78,1.36,iron)
        b(-105.26,10+k*7,173,1.42,1,1.35,iron)
    plaque('机电设计院',-126,-44.22,211,32,5.8,red)
    plaque('工人日报',-88.24,22,221,17,5,blue,1)
    plaque('少年活动站',-125,-22.1,265.4,36,6.31,blue)
    plaque('电子仪表',-104.36,10,173.8,24,5,red,1)
    for sx in [-1,1]:
        g.beam((-148+sx*4,-21,214),(-148+sx*4,-13,257.7),.86,stone,6)
    # 底部承托悬臂，给斜交的楼翼留出架空街。
    for y,z,low in [(-32,136,121),(25,147,121),(-29,201,171),(22,212,185)]:
        for k in [-1,1]:
            g.beam((-123,y+5.4*k,low),(-103,y+5.4*k,z-.2),1.18,beige,7)
    for x,y,z,u,v,h in [(-147,-38,218,-147,-12,258),(-121,-15,228,-121,-32,236),(-122,-10,256,-146,-12,258)]:
        for k in [-1,1]:g.beam((x+4*k,y,z),(u+4*k,v,h),1.1,beige,6)
    # 屋顶亭和楼翼下的实柱使挑出部分回落到承重井。
    for y in [-15,-8]:
        b(-150,y,199.72,2.14,1.94,59.1,stone)
        g.beam((-150,y,231.71),(-161,y,257.2),1.32,beige,5)
    rail(g,(-163,-54.13,121.07),(-107,-54.13,121.07))
    rail(g,(-163,42.45,121.07),(-105,42.45,121.07))
    rail(g,(-163.5,-54,121.07),(-163.5,42.45,121.07))
    for y,u in [(-52,-40),(-15,41)]:rail(g,(-104.21,y,121.07),(-104.21,u,121.07))
    for y,u in [(-134,-120),(-112,-62)]:rail(g,(-104.37,y,97.83),(-104.37,u,97.83))
    for j in range(3):
        x=-153+5.7*j
        cyl(x,-34,218.73,2.14,3.57,blue)
        cyl(x,-34,222.29,2.23,.27,pale)
    for i in range(2):b(-153+i*6.8,9,199.83,5.7,8.2,2.21,stone)
    for k in range(5):
        x=-151+9*k
        cyl(x,-51,121.07,.145,3.7,iron,7);g.sphere((x,-51,124.84),.62,amber,8,5)
    rink(g,-123,-12)
    # 西北角的测控台，碟面是同心多边环拼成的抛物面。
    part('西岭 · 无线电收讯台')
    b(-134,71,129.53,61,56,2.63,beige)
    b(-134,71,132.16,62,56.4,.64,stone)
    flats(-120,73,132.8,22,41,16,rose,1)
    flats(-148,67,132.8,17,44,25,green)
    flats(-134,82,132.8,11,23,14,beige)
    for z in [146,163,180]:
        flats(-134,56,z,13,13,3,stone,2)
    b(-136,68,212.64,47,36,3.6,pale)
    for v in [-1,1]:g.beam((-142,68+11*v,183.3),(-117,68+11*v,213),1.51,stone,7)
    room=hr.Hall(g,'西岭 · 无线电收讯机房',-135,68,216.26,7.2)
    hr.shell(g,hr.oval(-135,68,12,12,20),216.26,7.2,red,1.04,1.31)
    room.control(14,15)
    for i in range(5):room.rack((i-2)*2.62,6.43,2.46,False)
    room.finish()
    cyl(-135,68,223.46,8.55,10.5,stone)
    for a in range(16):
        u=a*tau/16
        cyl(-135+8.6*cos(u),68+8.6*sin(u),223.46,.39,10.53,iron,6)
    def dish(i,r,t=0):
        a=i*tau/32
        l,m=cos(a)*r,sin(a)*r
        h=r*r*.016+t
        return (-135+.8*l-.414*m+.434*h,68+.6*l+.552*m-.579*h,234+.724*m+.69*h)
    for k in range(32):
        for r in [0,6,12,18,24]:
            p=[dish(k,r),dish(k,30 if r==24 else r+6),dish(k+1,r+6)]
            if r:p.append(dish(k+1,r))
            g.poly(p,pale if k%4 else stone)
            g.beam(dish(k,r,-.25),dish(k,r+6,-.25),.29,iron,5)
        g.beam(dish(k,30),dish(k+1,30),.55,red,6)
        if k%8==0:g.beam(dish(k,27),dish(0,0,29),.39,iron,5)
    g.sphere(dish(0,0,29),2.26,red,10,6)
    for k in (-1,1):
        b(-108.59,68,164.6+10*k,1.04,3.2,.8,iron)
    plaque('无线电台',-107.86,68,165,6.74,28,red,1,True)
    # 三层货栈楔入大院南口。红砖礼堂用折扇形屋顶，老百货牌和一组斜角窗朝外环。
    part('红棉舞场 · 南门歌厅')
    flats(-149,-155,32.9,27,25,15,rose,1)
    flats(-115,-159,54.92,26,25,6,green)
    b(-132,-155,74.1,61,21,1.5,beige)
    b(-129,-155,75.6,50,19,5.64,red)
    room=hr.Hall(g,'红棉歌舞厅 · 舞池与乐台',-129,-155,81.24,11.66)
    hr.shell(g,hr.rect(-129,-155,50,19),81.24,11.66,red,.71,1.47,4.1)
    room.stage(46,18.5,8.8,True)
    room.finish()
    for k in range(12):
        x=-153.5+4.1*k
        b(x,-165,76.76,.68,1.92,15.51,stone)
    for k in range(7):
        x=-157+k*8
        g.extrude([(x,-168,92.9),(x+4,-168,97.6),(x+8,-168,92.9)],(0,25,0),stone)
        g.extrude([(x+.57,-168.12,93.08),(x+4,-168.12,97.1),(x+7.43,-168.12,93.08)],(0,.19,0),blue)
        g.beam((x+4,-169,97.7),(x+4,-143,97.7),.24,red,6)
    plaque('红棉歌舞厅',-128,-168.85,82.71,28.1,5.62,red)
    for k in (-1,1):
        b(-128+9*k,-166.7,82.1,.73,4.02,1.3,iron)
    # 三座排风筒共用一座屋脊设备间，落在混凝土基座上。
    b(-143.7,-150,92.84,11.2,5.72,5.32,beige)
    b(-143.7,-150,98.16,11.75,6.24,.38,stone)
    for j in range(3):
        x=-147+3.3*j
        cyl(x,-150,98.54,1.55,.71,iron)
        cyl(x,-150,99.25,1.38,25.75+12*j,beige)
        for k in range(3):cyl(x,-150,112+12*j+5*k,1.42,2.45,red)
        cyl(x,-150,125+12*j,1.52,.52,stone)
        cyl(x,-150,125.52+12*j,1.22,.04,deep)
    # 中街上方，青年工人宿舍从南岸向北挑出四层，再转向接入正街东楼。
    part('工会 · 青工公寓与连体大食堂')
    flats(-25,-42.7,40.72,9.35,31.6,4,green,1,rooms={
        i:('工会 · 第二食堂 %d'%(i+1),'餐厅',-25,-43.12,8.83,28.3) for i in range(4)})
    flats(-29.3,-22,40.72,12,13,4,stone,2)
    for x in [-29,-21.15]:
        g.beam((x,-56.6,34.91),(x,-48.1,40.9),.51,iron,5)
        g.beam((x if x<-26 else -27.75,-14.52,34.91),(x,-26.1,40.9),.62,iron,5)
    b(-25,-42.7,40.07,9.67,31.6,.74,beige)
    b(-29.3,-22,40.07,12.6,13,.74,beige)
    for k in (-1,1):
        b(-19.86,-42+5*k,47.1,1.1,.64,.8,iron)
    plaque('第二食堂',-19.11,-42,47.5,12.9,3.35,red,1)
