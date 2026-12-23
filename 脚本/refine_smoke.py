"""锅炉排烟。闭合的体积边界随风偏移，烟团密度由三维坐标、湍流和径向扩张联合控制。"""
import bpy,math
from math import tau,sin,cos
import os

def plume(coll,title,start,radius,height,drift,seed,density):
    # 沿烟道截面放样体积域，侧面没有表面着色。内部与壳体分别求值。
    pts=[];faces=[];rings=44;steps=32
    for j in range(steps+1):
        t=j/steps
        r=radius*(1.57+8.1*t)
        for i in range(rings):
            a=tau*i/rings
            pts.append((drift*t*t+r*cos(a),.31*drift*t*t+r*sin(a),height*t-.063))
            if j:
                b=rings*(j-1);k=(i+1)%rings
                faces.append((b+i,b+k,b+rings+k,b+rings+i))
    faces.extend((tuple(reversed(range(rings))),tuple(range(steps*rings,(steps+1)*rings))))
    me=bpy.data.meshes.new(title);me.from_pydata(pts,[],faces);me.update()
    ob=bpy.data.objects.new(title,me);ob.location=start;coll.objects.link(ob)
    ob.display_type='WIRE';ob.hide_select=False
    mat=bpy.data.materials.new(title+' · 散射与消光')
    mat.use_nodes=True;me.materials.append(mat)
    nt=mat.node_tree;nt.nodes.clear()
    def link(x,i):
        if hasattr(x,'node'):nt.links.new(x,i)
        else:i.default_value=x
    def node(n,text,x,y):
        m=nt.nodes.new('ShaderNode'+n);m.label=text;m.location=(x,y)
        return m
    def op(kind,a,b,text,x,y):
        m=node('Math',text,x,y);m.operation=kind
        link(a,m.inputs[0]);link(b,m.inputs[1]);return m.outputs[0]
    def vec(kind,a,b,text,x,y):
        m=node('VectorMath',text,x,y);m.operation=kind
        link(a,m.inputs[0])
        if kind!='LENGTH':link(b,m.inputs['Scale' if kind=='SCALE' else 1])
        return m.outputs['Value' if kind=='LENGTH' else 'Vector']
    def ramp(v,a,b,c,d,text,x,y):
        m=node('MapRange',text,x,y);m.clamp=True;m.interpolation_type='SMOOTHERSTEP'
        for i,k in enumerate((v,a,b,c,d)):link(k,m.inputs[i])
        return m.outputs[0]
    def field(v,scale,d,w,text,x,y):
        m=node('TexNoise',text,x,y);m.noise_dimensions='4D'
        for k,s in [('Vector',v),('Scale',scale),('Detail',d),('W',w),('Roughness',.59),('Distortion',.321)]:link(s,m.inputs[k])
        return m
    pos=node('TexCoord','筒口局部空间',-2070,500).outputs['Object']
    q=node('SeparateXYZ','烟柱高度',-1860,401);link(pos,q.inputs[0])
    t=op('DIVIDE',q.outputs[2],height,'归一高度',-1660,413)
    t2=op('MULTIPLY',t,t,'风偏增量',-1430,611)
    offset=vec('SCALE',(drift,.31*drift,0),t2,'随风偏移',-1230,710)
    r=vec('MULTIPLY',pos,(1,1,0),'水平截面',-1520,951)
    local=vec('SUBTRACT',r,offset,'以风线为中心',-903,860)
    turb=field(pos,.353/radius,4.1,seed,'翻卷涡流',-1505,-86)
    distort=vec('SUBTRACT',turb.outputs['Color'],(.5,.5,.5),'中心化',-1162,-230)
    amp=op('MULTIPLY',t,17.1*radius,'扩散幅度',-1150,48)
    amp=op('ADD',amp,.512*radius,'底部扰动',-934,73)
    shift=vec('SCALE',distort,amp,'横向湍动',-719,-85)
    shift=vec('MULTIPLY',shift,(1,1,0),'涡旋偏置',-505,-61)
    distorted=vec('ADD',local,shift,'扰动的截面',-231,638)
    dist=vec('LENGTH',distorted,None,'距烟芯',5,728)
    w=op('MULTIPLY',t,4.7*radius,'扩张',-422,378)
    w=op('ADD',w,radius*1.13,'半径',-214,374)
    norm=op('DIVIDE',dist,w,'烟羽截面',252,630)
    fall=ramp(norm,.14,1.031,1.,0.,'羽缘消散',492,695)
    mist=field(pos,1.25/radius,3.1,seed+8,'蒸汽薄缕',-430,-426)
    fine=ramp(mist.outputs[0],.31,.676,.13,1.139,'细微密度',-57,-357)
    large=ramp(turb.outputs[0],.312,.666,.136,1.29,'断续烟团',-84,-719)
    fade=ramp(t,.021,.918,1.,0.,'高度稀释',-333,-1067)
    thinning=op('MULTIPLY',t,5.7,'流速衰减',-54,-1111)
    dilution=op('ADD',thinning,1.,'扩散体积',174,-1090)
    smoke=op('DIVIDE',fade,dilution,'沿程浓度',374,-1049)
    for i,(s,n) in enumerate(((large,'烟团'),(fine,'轻雾'),(fall,'径向消散'),(smoke,'高度衰减'))):
        density=op('MULTIPLY',density,s,n,463+i*208,-244-i*105)
    volume=node('VolumePrincipled','烟雾物理体积',1391,398)
    link(density,volume.inputs['Density'])
    volume.inputs['Color'].default_value=(.856,.868,.881,1)
    volume.inputs['Anisotropy'].default_value=.086
    if 'Density Attribute' in volume.inputs:volume.inputs['Density Attribute'].default_value=''
    out=node('OutputMaterial','真实体积',1800,380)
    link(volume.outputs[0],out.inputs['Volume'])
    ob['风偏距离']=drift;ob['烟道半径']=radius

def build():
    c=bpy.data.collections.new('14 · 锅炉烟羽｜可独立关闭')
    bpy.context.scene.collection.children.link(c)
    gain=float(os.getenv('PLUME_GAIN','1'))
    plume(c,'无线电厂 · 灰白蒸汽',(-41.719,18.55,43.357),.867,17.9,11.87,1.373,gain*3.69)
    plume(c,'机械厂 · 远烟',(-86.68,67.74,80.123),1.33,23.8,16.1,4.788,gain*1.776)
    bpy.context.scene.cycles.volume_bounces=1
