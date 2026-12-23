"""精模共用造型。单位米，局部坐标架能把同一套工法用于楼房转角。"""
import bpy, math, os
from mathutils import Vector, Matrix
from math import pi, tau, sin, cos
from pathlib import Path
from collections import defaultdict
from functools import lru_cache

__all__='group box block beam bar tube ball extrude mesh label'.split()
_bins={}
_group=('构件','默认')
_cols={}
_fonts={}
_texts=[]
def group(cat,name):
    global _group
    if _group != (cat,name):
        flush()
    _group=(cat,name)
def coll(name):
    if name not in _cols:
        c=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        _cols[name]=c
    return _cols[name]
def _put(v,f,c,b=0,s=False):
    a,t,ix,d=_bins.setdefault((round(b,5),s),([],[],[],{}))
    i=len(a)
    a.extend(v)
    t.extend([tuple(i+u for u in face) for face in f])
    ix.extend([d.setdefault(c,len(d))]*len(f))
def mesh(verts,faces,c,smooth=False):
    _put(list(verts),list(faces),c,0,smooth)
def flush():
    for (b,s),(vs,fs,ix,d) in _bins.items():
        if not vs: continue
        name=_group[1]
        me=bpy.data.meshes.new(name)
        me.from_pydata(vs,[],fs)
        for col in d: me.materials.append(mat(col))
        if len(d)>1: me.polygons.foreach_set('material_index',ix)
        if s==2:me.polygons.foreach_set('use_smooth',[len(f)==4 for f in fs])
        elif s:me.shade_smooth()
        me.update()
        o=bpy.data.objects.new(name,me)
        coll(_group[0]).objects.link(o)
        o['分组构件']=True
        if b>0:
            mod=o.modifiers.new('磨边','BEVEL')
            mod.width=b
            mod.segments=3 if b>=.007 else 2
            mod.harden_normals=True
            mod.use_clamp_overlap=False
            mod.angle_limit=.48
    _bins.clear()

_cube=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(p,size,c,b=0,rot=0):
    x,y,z=p
    w,d,h=[abs(i)*.5 for i in size]
    if min(w,d,h)<.000001:return
    # 所有近景实墙、门窗、亮条及机电外壳都按尺寸分档开边，玻璃与薄贴片除外。
    if not b and -49<x<56 and -62<y<22 and 0<z<48 and not (isinstance(c,str) and c.endswith('+g')):
        small=min(w,d,h)
        if small>=.086:b=.008
        elif small>=.031:b=.003
        elif small>=.014 and y<2 and z<35:b=.0015
    u,v=cos(rot),sin(rot)
    _put([(x+i*u-j*v,y+i*v+j*u,z+k) for k in (-h,h) for i,j in ((-w,-d),(w,-d),(w,d),(-w,d))],_cube,c,min(b,w*.91,d*.91,h*.91))
def block(x0,x1,y0,y1,z0,z1,c,b=0):
    box(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),c,b)
def frame(a,p):
    u=Vector(p)-Vector(a)
    v=Vector((-u.y,u.x,0))
    if v.length<1e-7:v=Vector((1,0,0))
    v.normalize()
    return v,u.cross(v).normalized()
def bar(a,p,w,d,c):
    u,v=frame(a,p)
    u*=w*.5
    v*=d*.5
    _put([tuple(Vector(t)+r) for t in (a,p) for r in (-u-v,u-v,u+v,-u+v)],_cube,c,min(.005,.06*min(w,d),.12*(Vector(a)-Vector(p)).length) if min(w,d)>.033 else 0)
@lru_cache(None)
def ring(n):return [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
@lru_cache(None)
def wrap(n):
    return [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
def beam(a,p,r,c,n=10):
    # 把接近镜头的圆柱分为圆管、轴套和紧固件，光滑侧壁与端面采用分离法线。
    ab=Vector(p)-Vector(a)
    length=ab.length
    if length<.000001 or r<.000001:return
    u,v=frame(a,p)
    close=-52<a[0]<58 and -63<a[1]<23 and -.6<a[2]<55
    hexnut=n==6 and length<r*4.8
    if not hexnut and n>=5 and close:
        n=max(n,10 if r<.012 else 14 if r<.022 else 20 if r<.042 else 28 if r<.09 else 36 if r<.185 else 48 if r<.65 else 64)
    if not hexnut and n>=7 and not close:n=max(10,n)
    axis=ab.normalized()
    dirs=[u*x+v*y for x,y in ring(n)]
    d=min(length*.128,r*.083,.0081)
    # 圈边压出退刀槽。很小的长直栏杆采用连续管壁，单独交由接头模块收口。
    if hexnut:
        k=min(.142*r,.24*length)
        prof=[(0,r*.842),(k,r),(length-k,r),(length,r*.836)]
    elif close and n>=12 and r>=.032 and length<r*6.2:
        prof=[(0,r-d),(.294*d,r-.293*d),(d,r),(length-d,r),(length-.293*d,r-.293*d),(length,r-d)]
    else:prof=[(0,r),(length,r)]
    vs=[tuple(Vector(a)+axis*h+t*q) for h,q in prof for t in dirs]
    fs=[tuple(idx+j*n for idx in face) for j in range(len(prof)-1) for face in wrap(n)]
    fs.extend((tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))))
    _put(vs,fs,c,0,2 if not hexnut and n>5 else False)
def tube(points,r,c,n=8):
    pts=[Vector(p) for p in points]
    if len(pts)<2:return
    if r>=.012:n=max(n,10 if r<.023 else 14 if r<.05 else 22 if r<.11 else 32)
    vs=[]; fs=[]
    u=frame(pts[0],pts[1])[0]
    for i,p in enumerate(pts):
        a=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        v=a.cross(u).normalized()
        if not v.length: u,v=frame(p,p+a)
        u=v.cross(a)
        vs.extend([tuple(p+(u*x+v*y)*r) for x,y in ring(n)])
        if i: fs.extend([tuple((i-1)*n+k for k in q) for q in wrap(n)])
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    _put(vs,fs,c,0,True)
def ball(p,r,c,n=16,m=10):
    x,y,z=p
    a,b,d=(r,)*3 if isinstance(r,(float,int)) else r
    if max(a,b,d)>.29:n=max(n,56);m=max(m,32)
    elif max(a,b,d)>.072:n=max(n,36);m=max(m,20)
    elif max(a,b,d)>.028:n=max(n,18);m=max(m,10)
    vs=[(x+a*u*sin(pi*i/m),y+b*v*sin(pi*i/m),z-d*cos(pi*i/m)) for i in range(1,m) for u,v in ring(n)]
    j=len(vs)
    vs.extend([(x,y,z-d),(x,y,z+d)])
    fs=[tuple(k*n+t for t in f) for k in range(m-2) for f in wrap(n)]
    fs+=[(j,(i+1)%n,i) for i in range(n)]+[(j+1,j-n+i,j-n+(i+1)%n) for i in range(n)]
    _put(vs,fs,c,0,True)
def extrude(pts,delta,c,b=0):
    v=[Vector(p) for p in pts]; a=Vector(delta)
    if (v[0]-v[-1]).length<1e-6:v.pop()
    n=len(v)
    if sum(v[i-1].cross(v[i]).dot(a) for i in range(n))<0:v.reverse()
    _put([tuple(i) for i in v]+[tuple(i+a) for i in v],wrap(n)+[tuple(reversed(range(n))),tuple(range(n,2*n))],c,min(b,a.length*.4))
def label(text,p,h,c,vertical=False,angle=0,font='kai',depth=.026,aspect=1):
    if font not in _fonts:
        file={'kai':'simkai.ttf','song':'simsun.ttc','hei':'simhei.ttf','fang':'simfang.ttf'}.get(font,font)
        path=Path(os.environ['SystemRoot'])/'Fonts'/file
        _fonts[font]=bpy.data.fonts.load(str(path))
    s=bpy.data.curves.new(text,'FONT')
    s.font=_fonts[font];s.body='\n'.join(text) if vertical else text
    s.align_x='CENTER';s.align_y='CENTER';s.space_line=1.04
    s.size=1;s.resolution_u=12
    s.fill_mode='BOTH'
    s.extrude=.5*depth/max(h,.01)
    s.bevel_depth=min(.004,.1*s.extrude)
    s.bevel_resolution=2
    s.materials.append(mat(c))
    ob=bpy.data.objects.new(text,s)
    coll(_group[0]).objects.link(ob)
    _texts.append((ob,angle,p,h,aspect,vertical,len(text)))
def finish():
    flush()
    # 文字固化为可独立编辑的网格，打开工程不需在另一台电脑安装字体。
    dg=bpy.context.evaluated_depsgraph_get()
    for ob,ang,p,h,sx,vert,n in _texts:
        ev=ob.evaluated_get(dg)
        vs=[Vector(v) for v in ev.bound_box]
        center=sum(vs,Vector())/8
        scale=h*((n-.08)*1.08 if vert else 1)/max(.01,vs[6].y-vs[0].y)
        me=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
        me.transform(Matrix.Diagonal((scale*sx,scale,scale,1))@Matrix.Translation(-center))
        tx=bpy.data.objects.new(ob.name+' · 铸字',me)
        ob.users_collection[0].objects.link(tx)
        tx.location=p;tx.rotation_euler=(pi/2,0,ang)
    for ob,*_ in _texts:
        s=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(s)
    for font in _fonts.values():
        bpy.data.fonts.remove(font,do_unlink=True)
    _texts.clear()
    # 每份构件的操作原点移到包围盒中心，保留米制世界坐标与可编辑倒角。
    for cat in _cols.values():
        if cat.name.startswith('90'):continue
        for o in cat.objects:
            if o.type!='MESH' or not o.get('分组构件') or o.data.users!=1 or o.rotation_euler[0]!=0:continue
            p=sum((Vector(t) for t in o.bound_box),Vector())/8
            if p.length<1e-4:continue
            o.data.transform(Matrix.Translation(-p))
            o.location+=o.rotation_euler.to_matrix()@p

def rgb(x):
    return tuple(((int(x[i:i+2],16)/255+.055)/1.055)**2.4 for i in (1,3,5))+(1,)
@lru_cache(None)
def mat(c):
    if isinstance(c,bpy.types.Material):return c
    co=rgb(c)
    kind=c.split('+')[-1] if '+' in c else ''
    power=float(c.split('*')[-1]) if '*' in c else 0
    m=bpy.data.materials.new({'s':'雨淋灰浆','p':'水磨石','m':'金属','t':'方砖','g':'窗玻璃'}.get(kind,'灯' if power else '色漆')+' '+c)
    m.diffuse_color=co
    m.use_nodes=True
    nt=m.node_tree; nd=nt.nodes
    def link(a,b):nt.links.new(a,b)
    def node(typ,x,y):
        r=nd.new('ShaderNode'+typ);r.location=(x,y);return r
    bs=nd.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=co
    bs.inputs['Roughness'].default_value=.66
    bs.inputs['Specular IOR Level'].default_value=.28
    if power:
        bs.inputs['Emission Color'].default_value=co
        bs.inputs['Emission Strength'].default_value=power
    if kind=='g':
        bs.inputs['Metallic'].default_value=.25
        bs.inputs['Roughness'].default_value=.24
        bs.inputs['Specular IOR Level'].default_value=.68
        bs.inputs['Alpha'].default_value=.226
        bs.inputs['Emission Color'].default_value=co
        bs.inputs['Emission Strength'].default_value=.056
        m.diffuse_color=(*co[:3],.45)
    if kind=='m':
        bs.inputs['Metallic'].default_value=.56
        bs.inputs['Roughness'].default_value=.395
    if kind in ('s','p','t','m'):
        pos=node('NewGeometry',-1540,200).outputs['Position']
        def vec(axis,y):
            v=node('VectorMath',-1330,y);v.operation='MULTIPLY'
            link(pos,v.inputs[0]);v.inputs[1].default_value=axis
            return v.outputs[0]
        def noise(v,sc,y,detail=3):
            t=node('TexNoise',-1110,y)
            link(v,t.inputs['Vector']);t.inputs['Scale'].default_value=sc
            t.inputs['Detail'].default_value=detail
            return t.outputs['Fac']
        def ramp(v,pts,x,y):
            t=node('ValToRGB',x,y);r=t.color_ramp
            for i,(a,b) in enumerate(pts):
                el=r.elements[i] if i<2 else r.elements.new(a)
                el.position=a;el.color=b
            link(v,t.inputs[0]);return t.outputs[0]
        def tint(v,g=1):return (v*co[0],v*g*co[1],v*g*g*co[2],1)
        def mul(a,b,x,y,mode='MULTIPLY',f=1):
            k=node('MixRGB',x,y);k.blend_type=mode
            k.inputs[0].default_value=f
            link(a,k.inputs[1]);link(b,k.inputs[2])
            return k.outputs[0]
        flow=noise(vec((3.2,3.2,.426),440),1.95,500,4)
        fleck=noise(pos,32 if kind!='p' else 66,80,2)
        mask=mul(flow,noise(pos,.84,-285,4),-870,430,'MIX',.46)
        col=ramp(mask,[(.28,tint(.361,.901)),(.716,tint(1.212)),(.465,tint(.865,.99))],-655,530)
        if kind=='p':
            col=mul(col,ramp(fleck,[(.595,(0,0,0,1)),(.665,(.376,.362,.356,1))],-700,80),-355,440,'ADD',.89)
        else:
            col=mul(col,ramp(fleck,[(.28,(.36,.314,.282,1)),(.665,(1.26,1.23,1.22,1))],-585,150),-355,435,'MULTIPLY',.187 if kind=='m' else .293)
        height=fleck
        if kind=='t':
            # 顺墙取坐标，转角两面的瓷砖高度对齐。
            q=node('SeparateXYZ',-1070,-600);link(pos,q.inputs[0])
            def op(k,a,b,x,y):
                z=node('Math',x,y);z.operation=k
                for i,v in enumerate((a,b)):
                    if type(v) in (float,int):z.inputs[i].default_value=v
                    else:link(v,z.inputs[i])
                return z.outputs[0]
            u=op('ADD',q.outputs[0],q.outputs[1],-895,-595)
            def sine(x,y):return op('SINE',op('MULTIPLY',x,46,-713,y),0,-540,y)
            grid=op('MINIMUM',sine(u,-520),sine(q.outputs[2],-715),-365,-610)
            seam=op('LESS_THAN',grid,-.966,-178,-610)
            col=mul(col,seam,-128,490,'SUBTRACT',.048)
            height=mul(fleck,seam,-426,-116,'SUBTRACT',.34)
        bump=node('Bump',-130,-145)
        bump.inputs['Strength'].default_value=.216
        bump.inputs['Distance'].default_value=.009 if kind!='m' else .0038
        link(height,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
        if kind=='m':
            # 金属近观。氧化斑让镜面粗糙度变化，细颗粒在加工面侧光下仍能辨认。
            pit=noise(pos,279,-916,2)
            buff=mul(pit,mask,-689,-874,'MIX',.564)
            rough=ramp(buff,[(.345,(.218,)*3+(1,)),(.656,(.619,)*3+(1,))],-426,-896)
            link(rough,bs.inputs['Roughness'])
            stain=ramp(buff,[(.317,(.314,.222,.169,1)),(.451,(.923,.894,.87,1)),(.654,(1.149,1.133,1.084,1))],-389,-1156)
            col=mul(col,stain,-96,530,'MULTIPLY',.62)
            link(mul(pit,height,-448,31,'MIX',.71),bump.inputs['Height'])
        if kind in ('p','t','s'):
            ao=node('AmbientOcclusion',-304,877)
            ao.inputs['Distance'].default_value=.53
            ao.samples=3
            col=mul(col,ao.outputs[1],-74,740,'MULTIPLY',.44)
        link(col,bs.inputs['Base Color'])
    return m
