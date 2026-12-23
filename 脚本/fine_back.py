"""核心区背后的远景楼壳。仅搭建从两条街缝可见的各面，不包含背街室内。"""
from finekit import *
from math import ceil, pi
from random import Random

群='09 · 远景楼群'
灰='#AFAFA9+s'
浅='#C1BEB4+s'
砖='#839997+t'
铁='#5B5149+m'
青='#56726F+m'
管='#88918C+m'
窗色=('#384448','#424E53','#485355','#495551','#4F5C5E','#56605D','#536365','#47535A')
def 立面(idx,side,x,y,length,N,step,kind,wall,far):
    """以沿墙、离墙、高程为局部坐标。窗玻璃后退，外墙在窗上下和两侧真实挑出。"""
    def p(u,v,z):
        if side==1:return x+v,y+u,z
        if side==-1:return x-v,y-u,z
        return x+u,y-v,z
    def b(u,v,z,w,d,h,c):
        box(p(u,v,z),(d,w,h) if side else (w,d,h),c)
    def rect(u,v,z,w,h,c):
        points=[p(u+i*w/2,v,z+j*h/2) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        mesh(points,[(0,1,2,3)],c)
    rng=Random(1978+idx*13+side)
    n=max(3,round(length/(4.12 if far else (3.26 if idx in (0,6) else 3.59))))
    pitch=length/n
    grid='#8F7B67+m' if kind in (0,2) else '#948878+m'
    h=(1.57,1.83,1.71,1.56)[kind]
    w=pitch*(.61,.864,.705,.79)[kind]
    deep=(.176,.241,.199,.154)[kind]
    # 水平混凝土窗间墙、连续山墙竖筋及最下端不透光的服务层。
    zbase=step*2
    b(length*.5,.5*deep,zbase*.5,length,deep,zbase,wall)
    for j in range(n+1):
        W=(pitch-w)*(.5 if j in (0,n) else 1.)
        u=(W/2 if j==0 else (length-W/2 if j==n else j*pitch))
        b(u,deep*.5,zbase+(N-2)*step*.5,W,deep,(N-2)*step,wall)
        if kind==0 and j and j<n and (idx==0 or j%3==1):
            b(u,deep+.107,zbase+(N-2)*step*.5,.42,.217,(N-2)*step,浅)
        if not far and j in (1,n-1):
            u+=.34 if kind==0 else 0
            beam(p(u,deep+.165,0),p(u,deep+.165,N*step),.074,管,8)
            for t in range(1,N,2):
                b(u,deep+.11,t*step+.47,.195,.26,.085,铁)
    for k in range(2,N):
        z=step*(k+.53)
        for j in range(n):
            u=(j+.5)*pitch
            top=step*(k+1)-z-h/2
            sill=z-h/2-step*k
            b(u,deep*.5,k*step+sill/2,w,deep,sill,砖 if kind==1 else wall)
            b(u,deep*.5,(k+1)*step-top/2,w,deep,top,wall)
            # 玻璃在外墙内约二十厘米，窗格、亮子与零星打开的钢窗另设。
            if far:
                rect(u,.012,z,w,h,rng.choice(窗色))
                rect(u,.032,z,.078,h,grid)
                rect(u,.036,z+h*.163,w,.068,grid)
                continue
            lites=3 if kind==1 or kind==2 else 2
            for l in range(lites):
                tone=rng.choice(窗色)
                if rng.random()<.018:tone=rng.choice(('#9D9079','#827973','#DBC395*0.48'))
                rect(u+((l+.5)/lites-.5)*w,.014,z,w/lites,h,tone)
                if l:b(u+(l/lites-.5)*w,.051,z,.058,.063,h,grid)
            b(u,.081,z+h*.156,w,.048,.056,grid)
            b(u,deep*.673,z-h*.5,w+.125,deep*1.43,.093,浅)
            if (k*41+j*17+idx*7)%27==3:
                # 窗缝里支起的小扇及外开窗撑脚。
                a=u-w/2
                r=a+w/lites
                for t in (a,r):
                    bar(p(t,.06,z+h/2),p(t,.41,z+h*.212),.049,.055,铁)
                bar(p(a,.41,z+h*.212),p(r,.41,z+h*.212),.057,.049,铁)
                mesh([p(t,d,q) for t,d,q in [(a,.405,z+h*.21),(r,.405,z+h*.21),
                                                (r,.06,z+h*.5),(a,.06,z+h*.5)]],[(0,1,2,3)],'#4B5D5E')
            if kind==2 and j%3==1 and k>4:
                b(u,.62,z-h*.5-.53,pitch-.17,1.27,.177,浅)
                b(u,1.16,z-h*.5-.252,pitch-.19,.172,.39,wall)
                b(u,1.15,z-h*.5+.307,pitch-.18,.088,.084,青)
                for t in (-.45,-.179,.179,.45):
                    b(u+pitch*t,1.15,z-h*.5+.105,.065,.065,.426,铁)
                for t in (-1,1):
                    b(u+t*(pitch-.28)/2,.697,z-h*.5-.067,.093,1.05,.829,灰)
            elif rng.random()<.061 and k>3:
                # 压缩机外罩、风扇凹槽、托角。
                a=u+w*.215
                b(a,.416,z-h/2-.341,.81,.445,.52,'#C8BFAE+s')
                for t in (-1.,1.):
                    b(a+t*.259,.411,z-h/2-.64,.048,.52,.082,铁)
                    bar(p(a+t*.259,.63,z-h/2-.62),p(a+t*.259,.16,z-h/2-.96),.047,.041,铁)
                beam(p(a-.08,.633,z-h/2-.349),p(a-.08,.668,z-h/2-.349),.189,'#564F49',12)
        if kind in (1,3) or (kind==2 and k%4==1):
            b(length/2,deep+.08,k*step+.042,length+.072,.163,.156,浅)
    b(length/2,deep*.5,step*N+.269,length,deep+.12,.53,wall)
    b(length/2,deep*.5,step*N+.589,length+.39,deep+.36,.126,浅)


def 背牌():
    group(群,'电讯主楼 · 邮电局搪瓷牌')
    # 把第八版街区的局部坐标叠加北岭标高，06 投影中心约为 (810, 86)。
    x,y,z=-19.73,45.34,66.30
    w,h=4.68,13.86
    box((x,y,z),(w,.388,h),'#385A53+s')
    for s in (-1,1):
        for a,d,o in ((w/2,.12,.24),(w/2-.176,.045,.212)):
            box((x+s*a,y-o,z),(d,.096,h+.091),'#644C39+m' if d>.1 else '#BFA87A+m')
        box((x,y-.224,z+s*h/2),(w,.116,.123),铁)
        for k in range(6):
            q=z+(k-2.5)*2.52
            bar((x+s*1.924,y+.128,q),(x+s*1.924,46.25,q),.117,.132,铁)
            bar((x+s*1.924,y+.208,q),(x+s*1.924,46.17,q-.488),.073,.088,铁)
    label('邮电局',(x,y-.283,z),3.45,'#E3D2AC+s',True,font='song',depth=.145)

def build():
    # 只替换第八版邮局主楼与邮工宿舍的窗墙。其余远楼从原布局按实位附加。
    from finekit import coll
    for idx,(name,x0,x1,y0,y1,lo,n,kind) in enumerate((
            ('电讯主楼',-20,-6,46,58,34.57,14,0),('邮工宿舍',0,12,39,55,17.1,21,1))):
        group(群,name+' · 实位窗墙')
        block(x0,x1,y0,y1,0,2.85*n,灰)
        立面(idx,0,x0,y0,x1-x0,n,2.85,kind,灰,False)
        立面(idx,1,x1,y0,y1-y0,n,2.85,kind,灰,False)
        立面(idx,-1,x0,y1,y1-y0,n,2.85,kind,灰,False)
        group(群,name+' · 上部收口')
        for ob in coll(群).objects:
            if ob.name.startswith(name+' · 实位窗墙'):ob.location.z=lo
    背牌()
