"""重开精模，逐点检查桥、车轮、洞门、编组和资源引用。"""
import bpy, math, json
from mathutils import Vector
from pathlib import Path
import numpy as np

root=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
report={}
report['机位']={o.name:[list(o.location),round(math.degrees(2*math.atan(o.data.sensor_height/2/o.data.lens)),3)] for o in scene.objects if o.type=='CAMERA'}
report['集合']={c.name:len(c.objects) for c in scene.collection.children}
report['网格']=len(bpy.data.meshes)
report['原始多边形']=sum(len(m.polygons) for m in bpy.data.meshes)
def tris(m):return len(m.loops)-2*len(m.polygons)
table={};seen=set()
for o in scene.objects:
    if o.type!='MESH':continue
    cat=o.users_collection[0].name
    data=table.setdefault(cat,dict(对象=0,展开三角=0,独立三角=0))
    data['对象']+=1
    geo=o.evaluated_get(dg).data
    data['展开三角']+=tris(geo)
    key=o.data.as_pointer() if not o.modifiers else o.as_pointer()
    if key not in seen:
        seen.add(key);data['独立三角']+=tris(geo)
report['按集合分解']=dict(sorted(table.items()))
report['求值三角形']=sum(t['展开三角'] for t in table.values())
report['核心区']={k:sum(t[k] for s,t in table.items() if not s.startswith(('09 · 远景楼群','90 ·'))) for k in ('对象','独立三角','展开三角')}
report['日照向量']=list(scene.objects['五点的斜照'].rotation_euler.to_matrix() @ Vector((0,0,1)))
report['布局相机核对']={}
for i,eye,dest,fov in ((3,(47,-51,18),(29,-11,18.5),53),(6,(4,-40,23),(-12,9,25),56)):
    o=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(f'{i:02} ·'))
    report['布局相机核对'][o.name]=bool((o.location-Vector(eye)).length<.0001 and (o.rotation_euler.to_matrix() @ Vector((0,0,-1))-(Vector(dest)-Vector(eye)).normalized()).length<1e-5 and abs(report['机位'][o.name][1]-fov)<.0001)
report['外围原位遮挡']={'网格数':sum(t['对象'] for s,t in table.items() if s.startswith('90 ·')),'渲染隐藏':sum(int(o.hide_render) for o in scene.objects if o.name.startswith('参照 · '))}
report['材质']=len(bpy.data.materials)
report['外部库']=[l.filepath for l in bpy.data.libraries]
report['外部图像']=[l.filepath for l in bpy.data.images if l.source=='FILE' and l.filepath]
report['外部字体']=[l.filepath for l in bpy.data.fonts if l.filepath and not l.filepath.startswith('<')]
verts=sum(len(m.vertices) for m in bpy.data.meshes)
report['顶点']=verts
bad=[]
for m in bpy.data.meshes:
    a=np.empty(len(m.vertices)*3,dtype='f')
    m.vertices.foreach_get('co',a)
    if not np.all(np.isfinite(a)):bad.append(m.name)
report['坐标异常']=bad
def cast(p,d=(0,0,-1),r=5):
    hit,pt,n,t,o,m=scene.ray_cast(dg,Vector(p),Vector(d),distance=r)
    if not hit:return None,None
    return round(pt.z,4),o.name
def check(ps,top=1.85):
    out=[]
    for x,y,z in ps:
        a,name=cast((x,y,z+top),r=top+.55)
        if a is None or abs(a-z)>.065:
            out.append([round(x,3),round(y,3),round(z,3),a,name])
    return {'采样点':len(ps),'异常点':out}
p=[(12.6+32.8*i/120,-23.5-1.51*math.sin(math.pi*i/120)**2,7.2+1.8*i/120) for i in range(121)]
p+=[(11,-23.5+.092*j,7.2) for j in range(15)]
p+=[(47,-59.18+j*.2,9) for j in range(228)]
p+=[(11+.2*j,-23.5,7.2) for j in range(8)]
p+=[(45.4+.2*j,-23.5,9) for j in range(8)]
report['桥头接缝与通行净高']=check(p,2.06)
report['车顶净空']={}
for x in (-15,-10,-4,-2.32,4.6,14.37,18.4,23.5):
    hit,name=cast((x,6.5,20.425),(0,0,1),3.5)
    report['车顶净空'][x]=[round(hit-20.425,3) if hit else '露天',name]
report['窗外视线']=[cast((4.08,3.05,18.91),(0,1,0),5)]
report['钢轨顶面']=[cast((x,6.5+s*.7525,16.032),r=.05) for s in (-1,1) for x in (-7.6,-3,2,6.42,10.47,15.02,21)]
report['车厢走道']=check([(x*.1,6.5,17.19) for x in range(-35,91,3)],1.7)
report['月台边缘']=check([(x,8.19,17.19) for x in range(15,26)],1.72)
print('精模独立与展开',report['核心区'],report['外围原位遮挡'],report['布局相机核对'])
report['轨面核对']=all(z==16 and '钢轨' in o for z,o in report['钢轨顶面'])
report['桥面横向复查']=check([(12.6+32.8*i/96,-23.5-1.51*math.sin(math.pi*i/96)**2+d,7.2+1.8*i/96) for d in (-1.08,1.08) for i in range(97)],2.06)
# 在每个轮对正下方分别对车轮和钢轨发射射线，使遮挡不会把车轮的高度误当轨顶高度。
def local_z(o,x,y):
    obj=o.evaluated_get(dg)
    inv=obj.matrix_world.inverted()
    p=inv@Vector((x,y,16.12))
    d=inv.to_3x3()@Vector((0,0,-1))
    hit,at,normal,idx=obj.ray_cast(p,d,distance=.21)
    if hit:return (obj.matrix_world@at).z
track=[o for o in scene.objects if o.type=='MESH' and o.name.startswith('钢轨 ·')]
wheels=[o for o in scene.objects if o.type=='MESH' and '转向架' in o.name]
def surface(obs,x,y):
    hits=[v for o in obs if (v:=local_z(o,x,y)) is not None]
    return round(max(hits),5) if hits else None
touch=[]
for center in (-12.05,2.75,17.55):
    for axle in (-5.018,5.018):
        u=center+axle
        bogie=[ob for ob in wheels if abs(ob.matrix_world.translation.x-u)<.002]
        for shift in (-.885,.885):
            for sign in (-1,1):
                x=u+shift;y=6.50+sign*.7525
                tread=surface(bogie,x,y)
                rail=surface(track,x,y)
                touch.append([round(x,4),round(y,4),tread,rail,round((tread-rail)*1000,3) if tread and rail else None])
report['车轮与轨道接触']={'字段':['X','Y','踏面高度','轨顶高度','间距毫米'],'读数':touch,'未通过':[p for p in touch if p[-1] is None or abs(p[-1])>.3]}
print('轮轨接触实测',len(touch),'异常',report['车轮与轨道接触']['未通过'])
report['异常外部依赖']=bool(report['外部库'] or report['外部图像'] or report['外部字体'])
(root/'过程'/globals().get('报告名称','核心精模检查.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('桥与列车',report['桥头接缝与通行净高'],report['车厢走道'],report['月台边缘'])
print('原始多边形与三角面',report['原始多边形'],report['求值三角形'])
