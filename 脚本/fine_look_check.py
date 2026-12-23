"""后台重开光材校样，逐件对比原精模的几何数据、渲染可见性、日光和相机。"""
import bpy,sys,json,hashlib
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cache=root/'过程'
scene_file=cache/'五点钟_核心精模_光材校样.blend'
if Path(bpy.data.filepath).name!='五点钟_核心精模.blend':
    raise RuntimeError('需要通过精模.py 加 --reuse 指定初始场景。')

def checksum(mesh):
    digest=hashlib.sha256()
    for values,key,n,t in ((mesh.vertices,'co',3,np.float32),(mesh.loops,'vertex_index',1,np.int32),
                            (mesh.polygons,'loop_start',1,np.int32),(mesh.polygons,'material_index',1,np.int32)):
        a=np.empty(len(values)*n,dtype=t)
        values.foreach_get(key,a)
        digest.update(a)
    return digest.hexdigest()

def snapshot():
    sc=bpy.context.scene
    meshes={m.name:checksum(m) for m in {o.data for o in sc.objects if o.type=='MESH'}}
    objects={}
    for o in sc.objects:
        position=tuple(k for row in o.matrix_world for k in row)
        visible=(o.hide_render,o.visible_camera,o.visible_shadow,o.visible_diffuse,o.visible_glossy,
                 tuple(sorted((c.name,c.hide_render) for c in o.users_collection)))
        if o.type=='MESH':
            state=(meshes[o.data.name],tuple(i.name for i in o.material_slots))
        elif o.type=='CAMERA':
            state=(o.data.lens,o.data.shift_x,o.data.shift_y,o.data.sensor_fit,o.data.sensor_height,o.data.sensor_width)
        elif o.type=='LIGHT':
            state=(o.data.type,o.data.energy,tuple(o.data.color),o.data.angle if o.data.type=='SUN' else 0.)
        else:continue
        objects[o.name]=(position,visible,state)
    return objects

before=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(scene_file),load_ui=False,use_scripts=False)
sc=bpy.context.scene
after=snapshot()
changed=[k for k in before if before[k]!=after.get(k)]
added=sorted(after.keys()-before.keys())
environment=[o for o in sc.objects if o.type=='MESH' and any(c.name.startswith('90 ·') for c in o.users_collection)]
lights=bpy.data.collections['00B · 街巷反射补光｜可关闭']
report={
    '校样':scene_file.name,
    '原场景变动的网格、摄影机或灯光对象':changed,
    '网格数':sum(o.type=='MESH' for o in sc.objects),
    '摄影机数':sum(o.type=='CAMERA' for o in sc.objects),
    '保留原位的外围网格数':len(environment),
    '隐藏或不投影的外围网格':[o.name for o in environment if o.hide_render or not o.visible_shadow or not o.visible_camera],
    '新增对象':added,
    '外部图片':[i.filepath for i in bpy.data.images if i.filepath and not i.packed_file],
    '外部库':[lib.filepath for lib in bpy.data.libraries],
    '默认输出':sc.render.filepath,
    '合成器':sc.compositing_node_group.name,
    '默认机位':sc.camera.name
}
print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
(cache/'光材复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
assert not changed and set(added)=={o.name for o in lights.objects}
assert len(environment)==1134 and not report['隐藏或不投影的外围网格']
assert not report['外部库'] and not report['外部图片'] and sc.render.filepath.startswith('//')
assert '五点的斜照' in after and sc.camera.name.startswith('03 ·')
print('重开验证通过。',flush=True)

# 从磁盘重开的校样直接拍细节，避免再次建材质或重设光照。
args=sys.argv[sys.argv.index('--')+1:]
if '--gpu' in args:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
sc.render.use_persistent_data=True
for n in (int(a) for a in args if a.isdecimal()):
    sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(f'{n:02} ·'))
    h=sc.render.resolution_y
    sc.render.resolution_x=round(h*306/334) if n==36 else h*3//2
    sc.render.filepath=str(cache/f'校样_{n:02}.png')
    bpy.ops.render.render(write_still=True)
