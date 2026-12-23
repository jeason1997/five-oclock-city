"""佛前桥 · 造像。所有石刻由截面、刀口曲线和局部曲面重建，单位米。"""
import bpy
import numpy as np
from math import pi, tau, radians


def ease(x):
    u = np.clip(x, 0., 1.)
    return u*u*(3.-2.*u)


def bell(x, width):
    return np.exp(-np.square(x/width))


def spline(x, pairs):
    """非均匀分布的分段三次厄米曲线，极值点处限制过冲。"""
    t, y = np.array(pairs, float).T
    s = np.diff(y)/np.diff(t)
    m = np.r_[s[0], np.where(s[1:]*s[:-1] > 0, .5*(s[:-1]+s[1:]), 0.), s[-1]]
    x = np.clip(x, t[0], t[-1])
    i = np.searchsorted(t, x, side='right').clip(1, len(t)-1)-1
    h = t[i+1]-t[i]
    a = (x-t[i])/h
    return y[i] + (y[i+1]-y[i])*ease(a) + h*a*(1-a)*((1-a)*m[i]-a*m[i+1])


def stone(name, rgb, dark=False):
    """矿物底色、沿墙流痕、晶粒、刻痕色沉层。物体坐标以实米采样。"""
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = .84
    bs.inputs['Specular IOR Level'].default_value = .145 if dark else .185
    def new(kind, label, x, y):
        a = nodes.new('ShaderNode'+kind)
        a.label = label
        a.location = x,y
        return a
    tex = new('TexCoord','石坯空间',-1600,250).outputs['Object']
    def noise(y, label, scale, stretch=(1,1,1)):
        v = new('VectorMath',label,-1350,y)
        v.operation = 'MULTIPLY'
        link(tex,v.inputs[0])
        v.inputs[1].default_value = stretch
        n = new('TexNoise',label,-1120,y)
        link(v.outputs[0],n.inputs['Vector'])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 3.
        n.inputs['Roughness'].default_value = .63
        return n.outputs[0]
    def tint(y, label, fac, a, b, col=(1,1,1)):
        r = new('ValToRGB',label,-890,y)
        for e,p,g in zip(r.color_ramp.elements,(.31,.70),(a,b)):
            e.position=p
            e.color = (*(g*c for c in col),1)
        link(fac,r.inputs['Fac'])
        return r.outputs[0]
    def mul(x,y,a,b):
        n=new('MixRGB','叠色',x,y)
        n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1
        link(a,n.inputs[1])
        link(b,n.inputs[2])
        return n.outputs[0]
    matrix = tint(730,'砂岩',noise(730,'天然色斑',.94),.783,1.19,rgb)
    rain = tint(300,'流挂边缘',noise(300,'水道',8.51,(1,1,.16)),.798,1.095)
    pore = noise(-130,'砂眼',35.6)
    mica = tint(-130,'云母',pore,.54,1.43)
    pits=noise(-570,'结壳边缘',11.57)
    salt=tint(-570,'零星矿物斑',pits,.443 if dark else .532,1.09)
    salt.node.color_ramp.elements[0].position=.315
    salt.node.color_ramp.elements[1].position=.478
    patina = new('Attribute','刀口沉积',-595,-425)
    patina.attribute_name='刻痕'
    col = mul(-550,430,matrix,rain)
    col = mul(-370,205,col,mica)
    col = mul(-176,205,col,patina.outputs['Fac'])
    col = mul(-170,516,col,salt)
    link(col,bs.inputs['Base Color'])
    erosion=new('Bump','风化粗糙面',-533,-808)
    link(salt,erosion.inputs['Height'])
    erosion.inputs['Distance'].default_value=.022
    erosion.inputs['Strength'].default_value=.312 if dark else .223
    bump = new('Bump','石面颗粒',-260,-230)
    link(erosion.outputs[0],bump.inputs['Normal'])
    link(pore,bump.inputs['Height'])
    bump.inputs['Distance'].default_value=.014 if not dark else .023
    bump.inputs['Strength'].default_value=.50
    link(bump.outputs[0],bs.inputs['Normal'])
    return mat


def mesh(coll, name, points, mat, sediment=1., inward=False):
    """一组同拓扑的闭合环，一次写入，并保留四边面经纬线。"""
    xyz = np.asarray(points,dtype=np.float32)
    if xyz.ndim == 3:
        xyz = xyz[None,...]
    count,h,w,_=xyz.shape
    v=xyz.reshape(-1,3)
    ids=np.arange(len(v)).reshape(count,h,w)
    a=ids[:,:-1,:]
    b=np.roll(a,-1,axis=2)
    quads=np.stack((a,b,b+w,a+w),axis=-1).reshape(-1,4)
    faces=quads.tolist()
    faces.extend(ids[:,0,::-1].tolist())
    faces.extend(ids[:,-1,:].tolist())
    data=bpy.data.meshes.new(name)
    data.from_pydata(v.tolist(),[],faces)
    data.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    data.polygons[-1].use_smooth=False
    if inward:
        data.flip_normals()
    tint=data.attributes.new('刻痕','FLOAT','POINT')
    tint.data.foreach_set('value',np.broadcast_to(sediment,xyz.shape[:-1]).astype(np.float32).ravel())
    data.materials.append(mat)
    data.update()
    obj=bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    obj.location=(30,-9,0)
    obj.rotation_euler[2]=radians(15)
    return obj


def channels(x,z):
    """积水从发际、下睑、鼻翼与耳根向下分叉，洇出的边缘随水位衰减。"""
    rng=np.random.default_rng(2451)
    stain=np.zeros_like(z)
    for a,top,length,w,f in [
        (-6.13,21.42,5.11,.121,.22),(-3.75,21.48,2.47,.16,.28),(-1.63,21.52,1.73,.23,.17),
        (1.24,21.46,2.26,.103,.21),(3.06,21.41,3.00,.075,.23),(4.31,21.41,1.72,.154,.18),
        (-5.29,14.92,5.53,.117,.21),(-3.92,14.66,4.14,.107,.29),(-3.27,14.60,3.82,.055,.24),
        (-2.91,14.56,1.53,.097,.13),(3.46,14.53,2.30,.074,.20),(4.62,14.84,5.48,.066,.22),
        (5.24,14.99,6.03,.13,.31),(5.75,15.39,4.91,.081,.24),(6.47,17.38,2.34,.052,.25),
        (-1.36,11.43,1.99,.047,.13),(1.45,11.43,1.09,.041,.17),(-6.92,12.28,3.88,.11,.20)]:
        ix=(np.abs(x-a)<w*6+.326)&(z<top+.2)&(z>top-length-.2)
        h=(top-z[ix])/length
        path=x[ix]-a-.11*np.sin(h*2.3+a)*h-.017*np.sin(h*16.1+a)
        width=w*(1.12-.63*h+.11*np.cos(h*17.))
        run=ease((1.03-h)/.74)*ease((h+.036)/.12)
        stain[ix]+=f*run*(.23*bell(path,3.2*width)+.58*bell(path,width)+.36*bell(path+width*.64,width*.32))
        for i in (-1,1):
            w2=rng.uniform(.24,.56)*w
            stain[ix]+=f*rng.uniform(.34,.687)*bell(path+i*w*2.26,w2)*run
    return stain*1.40


def visage(c,m):
    # 在睑缝、唇缝和鼻翼处加密；沿刀口弧线布置面片。
    rings=[(3.30,6.95,22),(6.95,7.7,15),(7.7,8.32,30),(8.32,8.72,26),(8.72,9.60,26),
           (9.60,11.24,25),(11.24,12.50,61),(12.50,14.1,29),(14.1,14.88,46),
           (14.88,15.86,68),(15.86,17.02,22),(17.02,18.60,52),(18.60,22.4,32),
           (22.40,25.60,9)]
    level = np.concatenate([np.linspace(a,b,n,endpoint=False) for a,b,n in rings])[:,None]
    ang=np.r_[np.linspace(-1.12,1.12,562,endpoint=False),np.linspace(1.12,tau-1.12,102,endpoint=False)][None,:]
    cs,sn=np.cos(ang),np.sin(ang)
    # 铺设耳下颌、颏、颊和额结节的连续截面。
    contour=[(3.3,2.74,5.26,3.52),(3.66,4.03,6.42,4.84),(4.2,5.21,7.06,6.12),
             (5.2,6.38,7.37,7.04),(7.2,7.54,7.39,7.77),(9.5,8.15,7.43,8.24),
             (12.65,8.53,7.56,8.54),(14.10,8.59,7.41,8.71),(16.7,8.58,7.13,8.76),
             (18.4,8.50,7.4,8.79),(20.55,8.28,7.34,8.50),(22.3,7.77,6.95,7.36),
             (24.7,6.31,5.50,5.9),(25.60,4.97,4.34,4.2)]
    def section(z,j):
        return spline(z,[(a[0],a[j]) for a in contour])
    r = np.abs(section(level,1)*sn)
    t = np.clip((r-1.15)/4.97,0,1)
    l = np.clip(r/2.48,0,1)
    # 由眼内眦入刀，眼尾提起。唇珠中央收窄，双侧略昂。
    arc = .367-.352*np.sin(pi*t)+.594*t**4-.11*t-.116*bell(t,.038)+.049*bell(t-.05,.093)
    smile=.181*l**2.32-.029*bell(r,.32)-.046*bell(l-1.,.052)
    z = level + arc*bell(level-15,1.45)*ease((7.7-r)/1.4)+smile*bell(level-8.52,1.02)
    x=section(z,1)*sn
    r=abs(x)
    signed = ease(cs*3.9)
    y=np.where(cs>0,-section(z,2)*cs*(1+.224*sn*sn),-section(z,3)*cs)
    y += .23*(1-cs**2)
    depth=.51*bell(r-4.08,2.98)*bell(z-11.98,3.36)+.193*bell(r-5.37,1.72)*bell(z-13.52,2.31)
    depth+=.177*bell(r-5.41,2.35)*bell(z-8.6,2.78)
    depth+=.13*bell(r-3.48,2.03)*bell(z-18.83,1.69)
    patina=1.-.224*bell(z-20.99,.57)
    # 眉弓的下沿深，最高点外移。两端顺势切入眼窝。
    a=np.clip((r-.77)/5.72,0.,1.)
    h=np.sin(np.pi*a)
    lift=17.22 + .876*(1-(2*a-1)**2)**1.11+.28*a
    brow=z-lift
    half=.217*np.maximum(h,0.)**.78*(1.21-.57*a)+.008
    depth += .39*h**.71*bell(brow-.10,.58) - .11*h*bell(brow+.5,.52)
    depth += .145*h*ease((brow+half+.042)/.092)*ease((half+.08-brow)/.31)
    patina -= .81*ease((half-abs(brow)+.037)/.072)*ease(h*19)
    # 上眼睑覆住下眼睑，睫缘与双眼皮分别下切。
    lid=level-15.0
    wave=np.sin(pi*t)
    area=wave**.63
    f=bell(r-3.6,2.31)
    depth-=.273*bell(z-16.11,1.54)*f
    depth+=.35*bell(lid-.58,.66)*f+.061*bell(lid+.42,.29)*f
    edge=(.102+.048*bell(t-.46,.226))*area
    upper=lid-edge
    lower=lid+edge
    fold=.252+.183*wave-.084*t**4
    bottom=.274+.291*area
    depth+=area*(.174*bell(upper-.118,.198)+.08*bell(lower+.142,.152))
    depth-=area*(.19*bell(lid,.117)+.046*bell(lid-fold,.055)+.031*bell(lid+bottom,.083))
    depth+=area*(.076*bell(upper-.034,.04)+.047*bell(lower+.029,.05)+.048*bell(lid+bottom-.132,.127))
    depth-=.167*bell(r-1.21,.167)*bell(lid,.151)
    line=ease(wave*17)
    iris=ease((.146-abs(t-.48))/.044)
    patina-=(.675+.279*iris)*ease((edge+.021-abs(lid))/.052)*line
    patina-=.264*ease((.056-abs(lid-fold))/.047)*line
    patina-=.06*area*bell(lid+bottom,.091)
    patina-=.38*bell(upper-.019,.032)*line
    # 鼻骨按纵向剖面生长，翼沟围出两翼，鼻孔雕在鼻翼下缘内。
    nose=spline(z,[(10.45,0),(11.12,.39),(11.36,1.04),(11.50,1.68),(11.68,2.09),(11.96,2.31),
                   (12.23,2.394),(12.51,2.375),(12.85,2.22),(13.36,1.81),(14.88,1.27),
                   (16.14,.84),(17.28,.37),(18.29,.04),(19.22,0)])
    width=spline(z,[(10.45,.36),(11.39,.718),(11.78,1.155),(12.32,1.221),
                    (13.66,1.015),(15.68,.91),(17.27,1.24),(19.22,1.69)])
    depth+=nose*(1-.096*bell(z-12.27,1.44))*np.exp(-np.power(r/(width*1.039),2.37))
    wing = np.sqrt(((r-1.195)/.658)**2+((z-12.054)/.758)**2)
    depth+=1.041*ease((1.16-wing)/1.04)**.64*(.42+.58*ease((r-.598)/.612))
    depth-=.071*bell(wing-1.096,.124)*ease((r-.94)/.47)
    patina-=.073*bell(wing-1.076,.089)*ease((r-1.)/.52)
    depth+=.154*bell(r,.61)*bell(z-11.61,.44)
    depth+=.312*bell(r-1.03,.816)*bell(z-12.8,1.34)
    t=np.clip((r-.382)/1.021,0.,1.)
    nostril=z-(11.436+.155*np.sin(t*pi)+.039*t)
    width=np.sin(t*pi)**.603
    depth-=.326*bell(nostril,.09)*width
    depth+=.074*bell(nostril-.144,.091)*width
    patina-=.94*ease((.125*width+.024-abs(nostril))/.062)*ease(width*6)
    # 人中、口角窝和唇下凹。上下唇共用一列轮廓。
    depth+=.483*bell(r,3.06)*bell(z-9.33,2.34)
    depth+=.11*bell(r-.35,.248)*bell(z-10.18,.85)
    depth-=.092*bell(r,.233)*bell(z-10.03,.82)
    depth-=.092*bell(r-2.427,.217)*bell(z-8.63,.244)
    e=level-8.52
    u=(1.-l**2.47)**.88
    peak=.276+.036*bell(r-.56,.38)-.049*bell(r,.219)
    depth+=.376*u*ease((peak+.223-e)/.319)*ease((e+.03)/.158)
    bevel=e+.642-.213*l*l
    depth+=u**1.15*ease((bevel+.167)/.325)*ease((.026-e)/.31)*(.424-.48*(e+.386)**2)
    depth-=.166*u**.45*bell(e,.042)
    depth-=.106*bell(r,1.67)*bell(e+.942,.295)
    depth+=.214*bell(r,2.652)*bell(z-6.15,1.184)
    patina-=.86*ease((.068-np.abs(e))/.056)*u**.203
    patina-=.516*ease((peak+.067-e)/.077)*ease((e+.004)/.104)*u**.72
    patina-=.116*bell(bevel+.069,.114)*u
    patina-=.176*bell(r-2.286,.13)*bell(e,.059)
    drip=channels(x,z)
    patina=np.clip(patina*(1.-drip),.029,1.)
    depth-=.024*drip
    # 同一张连续面胚保证斜角可见完整的侧鼻、眼窝和颌面。
    # 抬起下颌与唇峰，缩短人中。颧部向两侧展开，额角和下颌交界保持圆润。
    elev=spline(z,[(3.3,4.215),(5.5,6.573),(8.52,9.318),(11.6,12.273),(15,15.453),(17.3,17.388),(20,20),(25.6,25.6)])
    coords=np.stack((x+.33,y-signed*depth,elev),axis=-1)
    mesh(c,'砂岩主石 · 眉骨至颏',coords,m,1.-signed*(1.-patina))


def auricles(c,m):
    # 耳甲腔、耳轮沟和耳屏分布在一片回折曲面上，耳垂保持饱满。
    for side,name in ((-1,'西耳'),(1,'东耳')):
        t=np.linspace(0,tau,106,endpoint=False)[None,:]
        f=np.linspace(-pi/2+.013,pi/2-.013,85)[:,None]
        d=np.cos(f)
        u=d*np.cos(t)
        v=d*np.sin(t)
        h=v*5.65+13.01
        w=spline(v,[(-1,1.87),(-.89,2.14),(-.6,1.39),(-.36,1.13),(.03,1.54),
                    (.39,1.89),(.68,2.15),(1,2.23)])
        across=w*u+.49*v+.824*bell(v+.813,.316)
        concha=bell(u-.043,.481)*bell(v-.213,.281)
        helix=bell(d-.878,.118)*ease((v+.516)/.628)
        anti=bell(u-.409+.974*(v-.21)**2,.152)*bell(v-.359,.351)
        notch=bell(u+.262,.177)*bell(v-.088,.077)
        fork=bell(u-.412-.401*v,.084)*bell(v-.415,.197)
        bowl=bell(u-.017,.238)*bell(v-.121,.099)
        crus=bell(v-.318+.111*u,.042)*bell(u+.26,.357)
        g=ease(f*9.)
        out=np.sin(f)*(1.189+.211*bell(v+.856,.295))
        out+=g*(-.541*concha+.544*helix+.458*anti+.468*notch+.261*fork-.554*bowl+.318*crus)
        x=.33+side*(8.584+.517*across+.856*out-.348*bell(v+.887,.381))
        y=-1.049+.856*across-.517*out
        tone=.92-g*(.331*concha+.13*bell(d-.713,.111)+.32*bowl)
        mesh(c,name+' · 耳轮及垂珠',np.stack((x,y,h),axis=-1),m,tone,side<0)


def crown(c,m):
    """髻心与每排螺发。螺旋棱由切平面的极坐标螺纹实际刻出。"""
    def cap(u,v):
        su,cu=np.sin(u),np.cos(u)
        a=np.maximum(v,0.)
        cv=np.cos(a)
        x=.33+8.65*cv*su
        y=.305-8.08*cu*cv*(1+.222*su**2*cv)
        z=21.11+8.006*np.sin(v)-.124*np.cos(3*u)*cv**2
        return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
    def bottom(u):
        return .021-.527*ease((.585-np.cos(u))/.503)+.285*bell(np.cos(u)-.08,.268)
    u=np.linspace(0,tau,166,endpoint=False)[None,:]
    v=bottom(u)+(pi*.497-bottom(u))*np.linspace(0,1,36)[:,None]
    base=cap(u,v)
    # 发际底面在额头和颞部内收，闭合在石胚内部。
    edge=base[0].copy()
    edge[:,:2]=.80*edge[:,:2]+.20*np.array([.33,.305])
    base=np.concatenate((edge[None,:,:],base),axis=0)
    mesh(c,'螺髻 · 青石底胎',base,m,.544)
    def norm(a):
        return a/np.linalg.norm(a,axis=-1,keepdims=True)
    rng=np.random.default_rng(1978)
    for row in range(-4,13):
        ang=row*(pi/2-.034)/12+.027
        n=max(1,round(50*np.cos(max(ang,0.))))
        u=np.arange(n)*tau/n+(.32 if row%2 else 0.)*tau/n
        u=u[ang+.061>=bottom(u)]
        if not len(u):continue
        v=ang+rng.uniform(-.0032,.0032,len(u))
        center=cap(u,v)
        tangent=norm(cap(u+.003,v)-cap(u-.003,v))
        normal=norm(np.cross(tangent,cap(u,v+.003)-cap(u,v-.003)))
        vertical=np.cross(normal,tangent)
        def field(a): return a[:,None,None,:]
        a=np.linspace(0,tau,48,endpoint=False)[None,None,:]
        radius=np.r_[.773,.986,np.linspace(1,.012,40)][None,:,None]
        start=rng.uniform(-.627,.572,len(u))[:,None,None]
        phase=tau*radius*3.164-a+start+.083*np.sin(a*4+start)
        # 刀痕首尾相接；外缘略有收分，中央饱满。
        score=(.50+.50*np.cos(phase))**2.17
        fade=ease((1.-radius)/.154)*ease(radius/.154)
        h=.424*(1-radius**2)**.56+.013
        h=h-(.063*score+.011*np.sin(phase*2.))*fade+.019*bell(radius-.092,.075)
        h+=.0041*np.sin(11*a+radius*11.6+start)*fade
        h[:,:2,:]=np.array([-.209,-.071])[None,:,None]
        s=rng.uniform(.974,1.021,len(u))[:,None,None]
        a1=.551*radius*np.cos(a)*s
        a2=.580*radius*np.sin(a)*s
        pts=field(center)+field(normal)*h[...,None]+field(tangent)*a1[...,None]+field(vertical)*a2[...,None]
        tint=(1-.504*score*fade)*rng.uniform(.878,1.14,len(u))[:,None,None]
        mesh(c,'螺发 · 第%02d圈 · %d枚'%(row+5,len(u)),pts,m,tint)


def pedestal(c,m):
    # 颈部和仰莲座以独立开料截面旋成，便于调整落点和水位。
    def turn(name,profile,tone=1.,flutes=0):
        t=np.linspace(0,tau,192,endpoint=False)[None,:]
        z,r=np.asarray(profile).T
        variation=.066*flutes*np.cos(24*t)
        x=(r[:,None]+variation)*np.sin(t)
        y=-.22-(r[:,None]+variation)*np.cos(t)
        mesh(c,name,np.stack((x,y,np.broadcast_to(z[:,None],x.shape)),axis=-1),m,tone)
    turn('石台 · 束腰',[(0,6.24),(.075,6.33),(.33,6.33),(.38,6.25),(.41,6.11),(.503,6.09),
                     (.523,6.20),(.68,6.20),(.83,6.04),(1.05,5.69),(1.26,5.50),(1.34,5.49),
                     (1.42,5.38),(1.51,5.43),(2.24,5.43),(2.32,5.53),(2.4,5.72),(2.53,5.86),
                     (2.69,5.90),(2.78,5.77),(2.89,5.28)],.75)
    turn('石台 · 瓜棱束带',[(1.53,5.44),(1.59,5.55),(1.64,5.60),(2.11,5.60),(2.17,5.53),
                     (2.21,5.44)],.85,1)
    turn('颈身 · 三道横纹',[(2.83,5.08),(2.96,5.12),(3.32,5.04),(3.59,5.01),(3.65,4.93),
                     (3.72,5.01),(4.09,5.08),(4.27,5.06),(4.34,4.98),(4.45,5.08),
                     (4.86,5.19),(4.94,5.12),(5.04,5.24),(5.38,5.39),(6.1,5.56),(6.55,5.62)],.941)


def build():
    coll=bpy.data.collections.new('03 · 大佛石窟')
    bpy.context.scene.collection.children.link(coll)
    sandstone=stone('造像｜细粒灰黄砂岩',(.371,.299,.243))
    basalt=stone('螺髻｜青灰玄武岩',(.084,.092,.107),True)
    visage(coll,sandstone)
    auricles(coll,sandstone)
    crown(coll,basalt)
    pedestal(coll,sandstone)
    return coll
