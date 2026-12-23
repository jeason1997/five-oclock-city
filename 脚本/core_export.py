"""在后台从桥街存档提取三维网格和相机。只写「过程」，不改 Blender 工程。"""
import bpy, gzip, json, math, time
from pathlib import Path
from mathutils import Vector
import numpy as np

root = Path(__file__).resolve().parents[1]
cache = root / '过程'
source = cache / '五点钟_核心区精修_桥街细部.blend'
bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
start = time.monotonic()

def camera(o):
    number, title = o.name.split(' · ', 1)
    eye = o.matrix_world.translation
    axis = o.matrix_world.to_quaternion() @ Vector((0,0,-1))
    # 以中心射线交点作为环绕目标，主机位沿用原有构图中心。
    hit, pos, *_ = scene.ray_cast(graph, eye, axis, distance=240)
    dist = (pos-eye).length if hit else 9
    center = {3:(29,-11,18.5),6:(-12,9,25)}.get(int(number))
    dist = (Vector(center)-eye).length if center else max(.32,dist)
    fov = math.degrees(o.data.angle_y)
    return dict(id=int(number), name=title, eye=list(eye), target=list(eye+axis*dist), fov=fov)

def surface(m):
    if not m:
        return (166,157,148,0,0,False)
    color=np.array(m.diffuse_color[:3]).clip(0,1)
    rgb=np.where(color<.0031308,12.92*color,1.055*color**(1/2.4)-.055)
    glow=0
    if m.node_tree and (b:=m.node_tree.nodes.get('Principled BSDF')):
        glow=b.inputs['Emission Strength'].default_value
    name=m.name
    window=('+g' in name or name.startswith('窗玻璃') or m.diffuse_color[3]<.7)
    # 顶点第四个法线分量携带表面类别。颜色空间在片元阶段还原。
    kind=1 if name.startswith(('金属','新村线','街线','低压线')) else (
        2 if name.startswith(('雨淋灰浆','水磨石','造像','螺髻')) else (
        3 if '陶片' in name or '方砖' in name else 0))
    if name.startswith(('造像','螺髻')):kind=4
    return (*np.rint(rgb*255).astype('u1'),min(255,round(glow*32)),kind*30,window)

def read(items, attr, width, dtype):
    a=np.empty(len(items)*width,dtype)
    items.foreach_get(attr,a)
    return a.reshape((-1,width)) if width>1 else a

# 独立包围盒量化，避免远处的高楼影响近处销轴的精度。共享网格只保存一次。
vertex=np.dtype([('pos','<u2',3),('pad','<u2'),('normal','i1',4),('tint','u1',4)])
def geometry(ob, me, basis, mats):
    me.calc_loop_triangles()
    triangles=me.loop_triangles
    if not len(triangles):return
    co=read(me.vertices,'co',3,'f')@basis.T
    index=read(triangles,'vertices',3,'i')
    smooth=read(triangles,'use_smooth',1,'?')
    material=read(triangles,'material_index',1,'i')
    palette=np.array([surface(m) for m in mats] or [surface(None)],'u1')
    transparent=palette[material,5]
    if smooth.any():
        nn=read(me.vertices,'normal',3,'f')@np.linalg.inv(basis)
        nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    for pane in np.unique(transparent):
        mask=transparent==pane
        codes=material[mask]*2+smooth[mask]
        ids=index[mask].ravel()
        # 同一点若跨材质或跨平滑边界则拆开，硬边通过屏幕偏导恢复面法线。
        keys,inv=np.unique((ids.astype('i8')<<32)|np.repeat(codes,3),return_inverse=True)
        source_ids=keys>>32
        mat=(keys&0xffffffff)>>1
        soft=(keys&1)!=0
        out=np.zeros(len(keys),dtype=vertex)
        points=co[source_ids]
        low=points.min(0)
        span=points.max(0)-low
        out['pos']=np.rint((points-low)/np.maximum(span,1e-10)*65535).clip(0,65535)
        if soft.any():
            out['normal'][soft,:3]=np.rint(nn[source_ids[soft]]*127).clip(-127,127)
        out['normal'][:,3]=palette[mat,4]
        out['tint']=palette[mat,:4]
        yield int(pane),low,span,out,inv.ravel().astype('<i4')

def export():
    views=sorted((camera(o) for o in scene.objects if o.type=='CAMERA'),key=lambda v:v['id'])
    assert len({v['id'] for v in views})==len(views) and {3,6,56,57,58,59}<={v['id'] for v in views}
    objects=[o for o in scene.objects if o.type=='MESH' and not o.hide_render
             and not any(c.name.startswith('14 · 锅炉烟羽') for c in o.users_collection)]
    parts={}
    draws=[]
    vertices=indices=last=0
    with gzip.open(cache/'精修顶点.gz','wb',compresslevel=3) as vp, gzip.open(cache/'精修索引.gz','wb',compresslevel=3) as ip:
        for i,o in enumerate(objects):
            mm=np.array(o.matrix_world,dtype='f')
            basis=mm[:3,:3]
            mats=tuple(s.material for s in o.material_slots)
            # 近看的两座梁架保留修改器磨边，其余构件直接取完整基础网格，不复制细碎磨边面。
            bevel=bool(o.modifiers) and o.users_collection[0].name.startswith('15 ·')
            key=(o.data,basis.tobytes(),mats,bevel)
            if key not in parts:
                parts[key]=[]
                me=o.evaluated_get(graph).data if bevel else o.data
                for pane,lo,span,arr,idx in geometry(o,me,basis,mats):
                    parts[key].append((pane,lo,span,indices,len(idx)))
                    vp.write(arr.tobytes())
                    idx+=vertices
                    ip.write(np.diff(idx,prepend=np.int32(last)).astype('<i4').tobytes())
                    last=int(idx[-1])
                    indices+=len(idx)
                    vertices+=len(arr)
            for pane,lo,span,first,count in parts[key]:
                low=lo+mm[:3,3]
                draws.append([count,*map(float,low),*map(float,low+span),pane,first])
            if i%500==0:print('网格',i,'顶点',vertices,'秒',round(time.monotonic()-start,1),flush=True)
    draws.sort(key=lambda d:d[7])
    meta=dict(views=views,bounds=draws,vertices=vertices,indices=indices)
    (cache/'精修漫游.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('精修网页',len(objects),'网格',len(views),'机位',vertices,'独立顶点',indices//3,'独立三角形',
          sum(b[0] for b in draws)//3,'展开三角形',flush=True)

export()
