"""以相同的立体网格写入 Blender 工程和离线漫游网页。"""
from pathlib import Path
import sys,math,json,bpy,gzip,base64,time
from mathutils import Vector
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from geo import Geometry
import blocks

shots=[
    ('中街',(62,-46,47),(5,-22,18),64),
    ('全城鸟瞰',(166,-507,352),(0,-23,-16),53),
    ('佛前桥',(47,-51,18),(29,-11,18.5),53),
    ('放学路',(-81,-38,19),(-21,-41,1),68),
    ('象滑梯',(-8,-98,16.5),(-14,-66,17),53),
    ('穿楼地铁',(4,-40,23),(-12,9,25),56),
    ('百步梯',(73.8,-117.45,3.35),(63,-121.5,-9.6),73),
    ('子弟校',(-30,-102,42),(-59,-72,27.5),53),
    ('游乐宫',(66,-41,32),(76,3,33),60),
    ('机床厂',(-34,-7,81),(-70,54,37),55),
    ('东街',(7,-48,39),(31,-12,19),68),
    ('街区俯视',(18,-134,352),(-5,0,6),51),
    ('佛前桥全景',(35,-59,104),(32,-41,6),53),
    ('下层街市',(10,-42,-4),(-43,-35,2),76),
    ('少年宫',(-66,-49,33),(-44,1,25),51),
    ('高层街坊',(-8,-35,69),(4,35,69),63),
    ('梯下回望',(78,-136,-12),(62,-120,-16),82),
    ('老校门',(-62,-86,24.7),(-74,-66,24),80),
    ('北岭天井',(-53,26,66),(-5,29,16),65),
    ('穿城高架',(81,67,66),(8,68,58),51)
]
def lights_and_cameras():
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2
    sc.render.resolution_x=1280;sc.render.resolution_y=800;sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.world=bpy.data.worlds.new('晴朗的午后')
    if not sc.world.node_tree:sc.world.use_nodes=True
    w=sc.world.node_tree; bg=w.nodes.get('Background')
    bg.inputs[0].default_value=(.5,.66,.93,1);bg.inputs[1].default_value=.63
    mix=w.nodes.new('ShaderNodeMixShader');path=w.nodes.new('ShaderNodeLightPath');sky=w.nodes.new('ShaderNodeBackground')
    sky.inputs[0].default_value=(.095,.33,.81,1)
    w.links.new(path.outputs['Is Camera Ray'],mix.inputs[0]);w.links.new(bg.outputs[0],mix.inputs[1]);w.links.new(sky.outputs[0],mix.inputs[2]);w.links.new(mix.outputs[0],w.nodes.get('World Output').inputs[0])
    ld=bpy.data.lights.new('十七时 · 斜阳','SUN');ld.energy=4.4;ld.color=(1,.81,.59);ld.angle=.055
    group=bpy.data.collections.new('00 观察机位与阳光');sc.collection.children.link(group)
    sun=bpy.data.objects.new(ld.name,ld);group.objects.link(sun);sun.location=(-44,-54,65);sun.rotation_euler=Vector((.46,.78,-.685)).to_track_quat('-Z','Y').to_euler()
    for i,(title,pos,look,angle) in enumerate(shots):
        name=f'{i+1:02d} · {title}'
        data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data);group.objects.link(obj)
        obj.location=pos;obj.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        data.sensor_fit='VERTICAL';data.sensor_height=24;data.lens=12/math.tan(math.radians(angle*.5))
        data.clip_end=1000;data.display_size=.8
        if i==0:sc.camera=obj
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.shading.color_type='MATERIAL';space.shading.light='STUDIO'
                space.shading.show_cavity=True;space.shading.cavity_type='WORLD';space.overlay.show_overlays=False
                space.clip_end=1500;space.region_3d.view_distance=68;space.region_3d.view_location=(-3,7,19)
                space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=9
    sc.render.filepath='//预览/街区_'
    sc.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.context.view_layer.update()

def vertices():
    # 三角面按世界坐标、法线、色块和灯光打包。无需图像贴片或在线模型文件。
    dtype=np.dtype([('pt','<f4',(3,)),('nl','i1',(4,)),('color','u1',(4,))])
    count=0
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH': continue
        me=obj.data
        me.calc_loop_triangles()
        n=len(me.loop_triangles)
        if not n:continue
        count+=n
        arr=np.zeros(n*3,dtype=dtype)
        p=np.empty(len(me.vertices)*3,'f')
        me.vertices.foreach_get('co',p)
        ind=np.empty(n*3,'i');me.loop_triangles.foreach_get('vertices',ind)
        mm=np.array(obj.matrix_world,dtype='f')
        pp=p.reshape((-1,3))@mm[:3,:3].T+mm[:3,3]
        arr['pt']=pp[ind]
        nn=np.empty(3*n,'f');me.loop_triangles.foreach_get('normal',nn)
        norms=np.repeat(nn.reshape((-1,3)),3,axis=0)
        use=np.empty(n,'?');me.loop_triangles.foreach_get('use_smooth',use)
        if use.any():
            vn=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('normal',vn)
            mask=np.repeat(use,3)
            norms[mask]=vn.reshape((-1,3))[ind[mask]]
        arr['nl'][:,:3]=np.rint((norms@mm[:3,:3].T)*127).clip(-127,127).astype('i1')
        cols=[]
        for m in me.materials:
            col=np.array(m.diffuse_color[:3])
            rgb=np.where(col<.0031308,12.92*col,1.055*col**(1/2.4)-.055)
            val=0
            if m.name.startswith('灯光'):val=m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value
            cols.append([*np.rint(rgb*255).clip(0,255).astype('u1'),min(255,round(val*32))])
        color_index=np.empty(n,'i');me.loop_triangles.foreach_get('material_index',color_index)
        arr['color']=np.repeat(np.array(cols or [[171,161,148,0]],'u1')[color_index],3,axis=0)
        yield arr.tobytes()
    print('TRIANGLES',count,flush=True)
def export():
    raw=b''.join(vertices())
    (ROOT/'过程'/'scene.gz').write_bytes(gzip.compress(raw,compresslevel=2,mtime=0))
    views=[dict(name=n,eye=pos,target=look,fov=f) for n,pos,look,f in shots]
    (ROOT/'过程'/'views.json').write_text(json.dumps(views,ensure_ascii=False),'utf8')
    import pack
    pack.pack()

start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
g=Geometry()
blocks.build(g)
print('GEOMETRY',len(g.parts),len(g.signs),round(time.time()-start,2),flush=True)
g.emit()
lights_and_cameras()
print('MESHES',g.meshcount,round(time.time()-start,2),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'五点钟_街区布局.blend'),compress=True)
export()
print('FINISHED',round(time.time()-start,2))
