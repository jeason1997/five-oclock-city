"""正街东楼与上跨青工公寓交界。只处理已附加到精修副本的局部网格。"""
import bpy,bmesh
from mathutils import Vector as V
from finekit import group,block,box,beam,extrude,bar,frame,tube

CAT='15 · 东楼挑梁与墙座'
ORIGIN='参照 · 工会 · 青工公寓与连体大食堂'
paint='#758681+m'
trim='#899792+m'
web='#687C7A+m'
edge='#716055+m'
dark='#473F38+m'
bright='#A49783+m'
joint='#584C42+m'
gray='#ABAA9D+s'
seal='#423C35+s'

def release():
    # 截取两根分离的旧五棱杆。按端面及连通性确认，拒绝误切屋面或其他建筑。
    src=bpy.data.objects[ORIGIN]
    assert src.data.users==1
    m=bmesh.new()
    m.from_mesh(src.data)
    world=src.matrix_world
    local=world.inverted()
    ends=[]
    for x in (-29,-27.75):
        face,=[f for f in m.faces if len(f.verts)==5 and
               ((world@f.calc_center_median())-V((x,-14.52,34.91))).length<.002]
        vs=set(face.verts)
        vs.update(v for u in list(vs) for e in u.link_edges for v in e.verts)
        assert len(vs)==10 and len({f for v in vs for f in v.link_faces})==7
        ends.extend(vs)
    bmesh.ops.delete(m,geom=ends,context='VERTS')
    # 原附楼的北檐、窗带和楼板伸入了东楼。只收进临墙这一面，南侧坐标、楼高及其余建筑保持原位。
    for v in m.verts:
        p=world@v.co
        if p.y>-18.0 and p.z>=40:
            p.y-=2.42
            v.co=local@p
    m.to_mesh(src.data)
    m.free()
    src.data.update()
    src['接驳修整']='北端退檐，原五边形斜杆两根改由第15组梁座承托'
    # 冷凝机连同原支架下移至同一窗间墙，避开左侧落水管。
    ac,=[o for o in bpy.context.scene.objects if o.name.startswith('冷凝机 · 斜托架和盘管') and
         (o.matrix_world@(sum((V(p) for p in o.bound_box),V())/8)-V((-29.798,-16.271,35.352))).length<.08]
    ac.location.x-=.236
    ac.location.z-=1.36
    ac['移位']='为东楼西侧墙座让出窗间墙'

def stud(p,vec,r=.026):
    p=V(p);v=V(vec).normalized()*r
    beam(p-v*.043,p+v*.29,r*1.32,dark,32)
    beam(p+v*.288,p+v*.993,r,bright,6)
    beam(p+v*.992,p+v*1.233,r*.55,joint,24)

def part(name):group(CAT,'挑梁 · '+name)


def support(name,base,end):
    a=V(base);b=V(end)
    x,y,z=a
    d=(b-a).normalized()
    L=(b-a).length
    u,v=frame(a,b)
    run=V((d.x,d.y,0)).normalized()
    up=V((0,0,1))
    def p(t,i=0,k=0):return a+d*t+u*i+v*k
    def strip(t0,t1,j,k,w,h,c):
        bar(p(t0,j,k),p(t1,j,k),w,h,c)
    # 墙座放在两侧窗间墙，后沿贴外墙面。上座经横向分配梁抵住公寓底板。
    part(name+'下座 · 预埋板与耳板')
    box((x,-16.018,z),(.534,.036,.734),seal,.007)
    box((x,-16.065,z),(.556,.058,.756),trim,.009)
    # 两片耳板共用的补强衬板贴紧锚板。斜向支座也保持全宽承压。
    box((x,-16.106,z),(.293,.024,.665),paint,.004)
    for s in (-1,1):
        for h in (-.31,-.121,.121,.31):
            stud((x+.218*s,-16.094,z+h),(0,-1,0),.031)
        box((x,-16.117,z+s*.227),(.327,.054,.034),edge,.006)
    for top,q in enumerate((a,b)):
        if top:
            part(name+'上座 · 抗剪座板与加腋')
            box((q.x,q.y,39.788),(.993,.958,.058),paint,.011)
            box((q.x,q.y,39.834),(.938,.904,.034),dark,.006)
            for i in (-.386,.386):
                for j in (-.374,0,.374):stud((q.x+i,q.y+j,39.759),(0,0,-1),.03)
        for s in (-1,1):
            if top:
                path=[q+run*h+up*k for h,k in [(-.369,.318),(-.176,-.128),(-.073,-.207),(.139,-.189),(.234,-.074),(.361,.318)]]
            else:
                path=[q+V((0,h,k)) for h,k in ((.617-u.y*s*.082,-.314),(.617-u.y*s*.082,.314),(-.061,.196),(-.196,.094),(-.199,-.087),(-.061,-.196))]
            extrude([r+u*s*.052 for r in path],u*s*.056,paint,.006)
            for i,j,r,c in ((.108,.138,.154,edge),(.138,.151,.124,bright),(.151,.183,.105,web),(.183,.217,.077,joint)):
                beam(q+u*i*s,q+u*j*s,r,c,48)
            beam(q+u*.217*s,q+u*.238*s,.064,bright,6)
            for sign in (-1,1):
                stud(q+(u*.138*s+up*.128*sign),s*u,.014)
            # 销端止退垫片、防松开口销和两只短弯脚。
            beam(q+u*.238*s,q+u*.269*s,.039,joint,40)
            tip=q+u*.253*s
            tube([tip+up*.084+run*.027,tip+up*.052,tip-up*.056,tip-up*.065+run*.008,
                  tip-up*.066+run*.019,tip-up*.056+run*.026,tip-up*.046+run*.02,
                  tip-up*.044+run*.009,tip+up*.053+run*.008,tip+up*.086-run*.016],.0048,bright,14)
            if not top:
                for side in (-1,1):
                    cx=x+(.082*s+.028*side)*u.x
                    beam((cx,-16.12,z-.296),(cx,-16.12,z+.296),.011,edge,14)
        beam(q-u*.122,q+u*.122,.078,joint,48)
        direction=(1,-1)[top]
        extrude([q-u*.047+d*(t*direction)+v*h for t,h in ((-.17,-.077),(-.086,-.181),(.414,-.28),(.414,.28),(-.086,.181),(-.17,.077))],u*.094,web,.007)
    part(name+'工字钢 · 翼缘与腹板')
    for start,stop in ((.348,L*.51-.003),(L*.51+.003,L-.348)):
        strip(start,stop,0,0,.032,.559,web)
        for s in (-1,1):
            strip(start,stop,0,.301*s,.46,.043,paint)
            strip(start,stop,.209*s,-.272,.035,.015,edge)
            for side in (-1,1):
                # 腹板和翼缘相接处的连续角焊缝。
                beam(p(start,.018*side,.279*s),p(stop,.018*side,.279*s),.009,joint,12)
    part(name+'横肋 · 切角、焊趾与封头')
    for t in (.4,.789,L*.223,L*.384,L*.639,L*.806,L-.789,L-.4):
        for s in (-1,1):
            profile=((.016,-.246),(.053,-.279),(.195,-.279),(.207,-.265),(.207,.265),(.195,.279),(.053,.279),(.016,.246))
            extrude([p(t-.015,s*i,h) for i,h in profile],d*.03,trim,.004)
    part(name+'接长 · 夹板和高强螺栓')
    for s in (-1,1):
        t=L*.51
        strip(t-.312,t+.312,0,.336*s,.411,.027,trim)
        strip(t-.366,t+.366,.03*s,0,.028,.467,paint)
        for off in (-.249,-.116,.116,.249):
            for k in (-1,1):
                stud(p(t+off,.132*k,.3495*s),v*s,.025)
            for h in (-.161,0,.161):
                stud(p(t+off,.044*s,h),u*s,.023)
        for t in (.542,L-.542):
            strip(t-.18,t+.18,0,.337*s,.427,.029,edge)
            for k in (-1,1):
                for r in (-1,1):
                    stud(p(t+.109*r,k*.14,.3515*s),s*v,.024)
    # 腹板两侧封板和鳍板，不把内端留成开口。
    for t in (.352,L-.352):
        strip(t-.015,t+.015,0,0,.458,.559,web)
    return a,b

def soffit():
    part('公寓挑板 · 模板缝、滴水与端梁')
    # 在原公寓底板下分格。板边与东楼屋檐之间留出采光缝。
    for i in range(10):
        x=-34.97+i*1.26
        for j in range(5):
            y=-18.978-j*2.116
            box((x,y,40.042),(1.251,2.104,.056),[gray,'#AEAFA5+s','#B1AC9E+s'][(j+2*i)%3],.004)
            for dx in (-.449,.449):
                for dy in (-.729,.729):beam((x+dx,y+dy,40.011),(x+dx,y+dy,40.015),.023,'#7D776B+s',20)
    for i in range(8):
        x=-34.814+i*1.575
        box((x,-17.894,40.372),(1.569,.052,.744),gray,.008)
        box((x,-17.843,40.049),(1.571,.11,.068),trim,.007)
    for y in (-18.28,-21.45,-24.2,-27.97):
        box((-29.3,y,39.932),(12.55,1.037 if y==-24.2 else .363,.164),'#918D84+s',.012)
    for x in (-35.34,-23.25):
        box((x,-23.197,39.93),(.294,10.41,.162),gray,.013)
    # 沿内檐的镀锌电管，以扁钢吊卡固定。
    for dy in (0,.102):
        beam((-35.513,-18.077+dy,39.769),(-23.077,-18.077+dy,39.769),.04,edge,24)
    for j in range(10):
        x=-35.33+1.34*j
        box((x,-18.054,39.707),(.073,.344,.045),trim,.006)
        box((x,-18.194,39.78),(.073,.051,.15),web,.005)
        for dy in (0,.102):beam((x-.034,-18.077+dy,39.769),(x+.034,-18.077+dy,39.769),.052,trim,24)

def build():
    release()
    support('西',(-29.89,-16.72,35.817),(-30.34,-24.2,39.441))
    support('东',(-26.703,-16.72,35.817),(-24.512,-24.2,39.441))
    soffit()
