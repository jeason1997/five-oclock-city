"""既有佛像的二次雕刻。以原石坯的局部坐标工作，不移动台座，不变更材质槽和网格拓扑。"""
import bpy
import numpy as np
from math import pi


def 柔(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)


def 圆(t,w):
    return np.exp(-np.square(t/w))


def 水线(x,z):
    # 只在檐口对应的发际、眶下缘和侧额落刀，沟底较深，旁边留一缕细窄的钙化边。
    到=np.zeros_like(z)
    边=np.zeros_like(z)
    for a,b,l,w,d,slant in (
        (-6.78,20.89,3.41,.131,.16,-.15),(-5.26,20.75,2.79,.081,.19,.08),
        (-4.16,20.77,1.51,.114,.21,-.086),(-2.85,20.91,2.88,.093,.129,.135),
        (-.46,20.78,1.87,.105,.156,.034),(1.79,20.89,2.06,.085,.152,-.03),
        (4.84,20.96,3.66,.080,.166,.014),(5.96,20.88,2.63,.153,.094,.07),
        (-6.31,16.01,5.14,.075,.154,.22),(-5.48,15.24,3.41,.074,.116,.124),
        (-3.673,14.978,4.05,.078,.255,-.059),(-3.144,14.996,2.03,.064,.167,.062),
        (2.91,14.86,2.12,.066,.147,.091),(4.091,14.98,3.87,.069,.191,.068),
        (5.367,15.117,5.664,.107,.183,.22),(5.824,15.168,4.96,.054,.194,.15),
        (6.361,17.31,5.31,.076,.121,.26),(6.91,17.34,2.01,.051,.113,.048)):
        mask=(abs(x-a)<.78)&(z<b+.05)&(z>b-l)
        t=(b-z[mask])/l
        # 水流略循颧面外偏，局部叉开，至末端逐渐干涸。
        k=x[mask]-a-slant*t-.021*np.sin(11*t+1.32*a)*t-.007*np.sin(t*47+2*a)
        width=w*(1.15-.64*t+.17*np.cos(t*18-a))
        amount=d*柔((1.-t)/.74)*柔((t+.023)/.114)*(.93+.07*np.sin(33*t+a))
        到[mask]+=amount*(.56*圆(k,width)+.28*圆(k,2.75*width)+.39*圆(k+.43*width,.34*width)
                         +.4*圆(k-width*2.92,.43*w)*柔((t-.07)/.12))
        边[mask]+=amount*.33*圆(k-1.33*width,.53*width)
    return 到,边


def 面部(p,c):
    x,y,z=p.T.copy()
    x-=.33
    r=abs(x)
    front=柔((-y-.71)/3.1)
    # 原坯各圈的高度经过非线性提颌。反求旧坯的刀口标高，保留现有眼缝和唇缝拓扑。
    from stone import spline
    source=np.linspace(3.3,25.60,4097)
    raised=spline(source,[(3.3,4.215),(5.5,6.573),(8.52,9.318),(11.6,12.273),
                          (15,15.453),(17.3,17.388),(20,20),(25.6,25.6)])
    h=np.interp(z,raised,source)
    t=np.clip((r-1.15)/4.97,0.,1.)
    wave=np.maximum(0.,np.sin(pi*t))
    arc=.367-.352*wave+.594*t**4-.11*t-.116*圆(t,.038)+.049*圆(t-.05,.093)
    l=np.clip(r/2.48,0,1)
    smile=.181*l**2.32-.029*圆(r,.32)-.046*圆(l-1.,.052)
    if len(x)==463*664:
        # 背面中轴的经度为 π，先解开原有抬眼弧和唇峰偏置，再沿同纬读出刀口。
        idx=281+281+51
        back=source+(.367-.116+.049*圆(.05,.093))*圆(source-15,1.45)-.029*圆(source-8.52,1.02)
        level=np.repeat(np.interp(h.reshape(463,664)[:,idx],back,source),664)
    else:
        level=h.copy()
        for _ in range(5):
            level=h-arc*圆(level-15,1.45)*柔((7.7-r)/1.4)-smile*圆(level-8.52,1.02)
    # 让面中、唇际分别回落到佛前桥正面样张的高度，眼尾仍向上收。
    drop=.824*柔((19.84-z)/8.53)*柔((z-4.59)/3.47)
    dz=-drop
    dx=np.zeros_like(z)
    d=np.zeros_like(z)
    tone=np.ones_like(z)
    # 眉峰稍向外移，收低眉梢和眉头，眉下保留铲刀的硬转角。
    a=np.clip((r-.77)/5.72,0.,1.)
    arch=np.maximum(0.,np.sin(pi*a))
    brow=h-(17.22+.876*(1-(2*a-1)**2)**1.11+.28*a)
    half=.217*arch**.78*(1.21-.57*a)+.008
    dz+=(.08*arch-.034+.019*圆(a-.67,.22))*圆(brow,.624)
    dx+=(.234*柔((r-3.49)/2.76)-.035*圆(r-.924,.36))*圆(brow,.814)*柔((8.04-r)/1.031)
    d+=.027*arch*圆(brow+.49*half,.176)-.039*arch*圆(brow+half+.155,.267)
    tone-=.117*arch*圆(brow+half+.023,.062)
    # 从目尾向内收刻三条不同深度的刀路。下眼皮留圆背，不与睑线粘连。
    lid=level-15.
    edge=(.102+.048*圆(t-.46,.226))*wave**.63
    fold=.252+.183*wave-.084*t**4
    bag=.274+.291*wave**.63
    mask=柔(wave*9)
    dx+=(.149*柔((r-3.66)/2.215)+.055*圆(r-1.289,.566))*圆(lid,.833)*柔((7.5-r)/1.143)
    dz+=(.186*柔((t-.565)/.44)-.031*wave+.019)*圆(lid,.864)*柔((7.53-r)/1.115)
    d+=wave**.68*(.038*圆(lid-edge-.061,.09)-.033*圆(lid-fold,.059)
                   +.041*圆(lid+edge+.116,.132)-.035*圆(lid+bag,.081))
    d-=.041*圆(lid,.056)*mask+.032*圆(r-1.208,.193)*圆(lid-.006,.136)
    tone-=.307*mask*圆(lid-fold,.044)+.181*wave*圆(lid+bag,.083)
    tone-=.079*mask*圆(lid+edge+.148,.042)
    # 佛鼻原坯的两翼几乎与鼻尖齐平。收翼、圆鼻头，鼻翼外缘低切一圈，避免正视成两颗球。
    b=np.sqrt(((r-1.195)/.658)**2+((h-12.054)/.758)**2)
    d+=.163*圆(r,.585)*圆(h-12.06,.665)
    d-=.306*圆(r-1.019,.397)*圆(h-12.126,.561)
    # 让鼻根至翼尖保持单向递减的截面，去掉铲痕上方的第二个明暗峰。
    d-=.316*圆(r-1.145,.373)*圆(h-12.096,.61)
    d-=.133*圆(r-1.35,.376)*圆(h-12.246,.504)
    d+=.039*圆(b-1.045,.107)*柔((r-1.08)/.459)
    d+=.045*圆(r,.166)*圆(h-12.42,1.06)
    dx-=.129*圆(r-1.62,.981)*圆(h-12.13,1.05)
    q=np.clip((r-.382)/1.021,0.,1.)
    crease=h-(11.436+.155*np.sin(q*pi)+.039*q)
    size=np.maximum(0.,np.sin(q*pi))**.662
    d+=size*(.036*圆(crease-.115,.076)-.076*圆(crease+.014,.065))
    d+=.062*圆(r,.279)*圆(h-11.44,.211)
    dz-=.041*圆(r,.386)*圆(h-11.6,.348)
    tone-=.147*size*圆(crease-.071,.059)
    tone-=.078*圆(b-1.046,.094)*柔((r-1.07)/.429)
    # 上唇唇珠浅收，中缝下刻，削去原来偏平直的两角。
    e=level-8.52
    lip=(1.-l**2.47)**.85
    dx-=.127*圆(r-2.32,.976)*圆(e,.967)
    dz+=(-.063*l*l-.021*圆(r,.229))*圆(e,.721)*柔((3.16-r)/.71)
    bevel=e+.642-.213*l*l
    d+=lip*(.069*圆(e-.147,.129)+.072*圆(bevel-.223,.207)-.063*圆(bevel+.103,.117))
    d-=.042*lip*圆(e,.051)+.042*圆(r-2.364,.182)*圆(e,.127)
    tone-=.21*lip*圆(e-.178,.137)+.12*lip*圆(bevel+.047,.079)
    # 轻微压窄下颌外侧，提升颧弓的前后层次，耳前形成浅收分。
    dx-=.162*圆(r-7.55,1.50)*圆(z-9.39,2.63)
    d+=.058*圆(r-4.931,1.54)*圆(z-13.28,1.883)-.09*圆(r-6.49,.89)*圆(z-10.63,2.93)
    run,salt=水线(x,z)
    d-=.036*run
    tone+=salt-run
    tedge=柔((r-4.91)/2.961)
    tone-=.066*tedge*圆(z-12.77,5.2)
    tone-=.065*圆(z-20.877,.48)*(.79+.21*np.cos(x*5.8))
    p[:,0]+=front*np.sign(x)*dx
    p[:,1]-=front*d
    p[:,2]+=front*dz
    c*=1.+front*(tone-1.)


def 耳廓(p,c,side):
    x,y,z=p.T.copy()
    # 以原来的耳屏为固定点，耳垂沿下颌自然垂落，耳轮上缘顺额角内敛。
    u=side*(x-.33)-8.584
    along=.517*u+.856*(y+1.049)
    out=.856*u-.517*(y+1.049)
    k=(z-13.01)/5.65
    lobe=柔((-k-.229)/.771)
    pinna=柔((k+.32)/.82)
    bound=柔((out+.05)/.6)
    p[:,2]+=.267*pinna-1.043*lobe
    p[:,0]+=side*(-.121*pinna-.13*lobe+.083*lobe*along)
    p[:,1]-=.191*lobe
    bowl=圆(along-.15,.471)*圆(k-.166,.286)
    roll=圆(along-.997,.311)*圆(k-.217,.417)
    relief=bound*(.104*roll-.086*bowl)
    p[:,0]+=side*.856*relief
    p[:,1]-=.517*relief
    c*=1.-.152*bowl*bound-.121*圆(along-.032,.176)*圆(k+.591,.48)*bound-.026*lobe


def 发际(p,c,base):
    x,y,z=p.T.copy()
    side=柔((abs(x-.33)-6.25)/2.15)*柔((1.92-y)/3.31)
    top=柔((z-19.62)/1.42)
    p[:,2]+=.302*top+.392*柔((z-21.18)/8.31)-.102*side*柔((20.46-z)/1.39)
    p[:,0]+=.009*(x-.33)*top
    # 额角局部错落，每簇的微小缺口在纹理极薄处仍会投下真实阴影。
    if base:
        return
    # 螺发在圆心收束，取每颗末圈中心作为尺度和位移的锚点，不移动发根。
    if len(c)%2016:return
    heads=p.reshape(-1,42,48,3)
    axis=heads[:,-1,:,:].mean(axis=1)-heads[:,0,:,:].mean(axis=1)
    axis/=np.maximum(np.linalg.norm(axis,axis=1,keepdims=True),1.e-6)
    centre=heads[:,-1,:,:].mean(axis=1)
    phase=(centre[:,0]*2.8131+centre[:,1]*5.217+centre[:,2]*3.43)[:,None,None]
    r=np.linspace(0.,1.,42)[None,:,None]
    a=np.arange(48)[None,None,:]*pi/24.
    wear=柔(r*3.)*(.56+.44*np.sin(phase*3.19))
    nick=.016*圆(r-.532,.233)*圆(np.sin((a+phase)*.5),.154)
    heads+=axis[:,None,None,:]*(wear*(.017*np.cos(phase)-nick))[...,None]
    c*=.954+.045*np.cos(x*2.83+y*1.97+z*.792)


def build():
    coll=bpy.data.collections.get('03 · 大佛石窟')
    if coll is None:
        raise RuntimeError('原精模未找到造像集合')
    prefix=('砂岩主石','西耳','东耳','螺髻','螺发')
    count=0
    for ob in coll.all_objects:
        if ob.type!='MESH' or not ob.name.startswith(prefix):continue
        me=ob.data
        if me.get('二次刀路'):continue
        attr=me.attributes.get('刻痕')
        if attr is None or attr.domain!='POINT':continue
        count+=1
        p=np.empty((len(me.vertices),3),np.float32)
        c=np.empty(len(p),np.float32)
        me.vertices.foreach_get('co',p.ravel())
        attr.data.foreach_get('value',c)
        if ob.name.startswith('砂岩主石'):面部(p,c)
        elif ob.name.startswith(('西耳','东耳')):耳廓(p,c,-1 if ob.name.startswith('西耳') else 1)
        else:发际(p,c,ob.name.startswith('螺髻'))
        if not np.isfinite(p).all() or not np.isfinite(c).all():
            raise ValueError(ob.name+' 的曲面数据异常')
        me.vertices.foreach_set('co',p.ravel())
        attr.data.foreach_set('value',np.clip(c,.022,1.16))
        me['二次刀路']=True
        me.update()
    print('二次雕刻 · 原位网格',count,flush=True)
