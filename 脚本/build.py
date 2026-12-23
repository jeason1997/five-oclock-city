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
    ('全城鸟瞰',(312,-815,468),(-8,-18,102),48),
    ('佛前桥',(47,-51,18),(29,-11,18.5),53),
    ('放学路',(-81,-38,19),(-21,-41,1),68),
    ('象滑梯',(-10,-96,16.6),(-14,-66,17),55),
    ('穿楼地铁',(4,-40,23),(-12,9,25),56),
    ('百步梯',(73.8,-117.45,3.35),(63,-121.5,-9.6),73),
    ('子弟校',(-30,-102,42),(-59,-72,27.5),53),
    ('游乐宫',(66,-41,32),(76,3,33),60),
    ('机床厂',(-34,-7,81),(-70,54,37),55),
    ('东街',(7,-48,39),(31,-12,19),68),
    ('街区俯视',(18,-125,927),(-5,21,140),39),
    ('佛前桥全景',(35,-59,104),(32,-41,6),53),
    ('下层街市',(10,-42,-4),(-43,-35,2),76),
    ('少年宫',(-66,-49,33),(-44,1,25),51),
    ('高层街坊',(-8,-35,69),(4,35,69),63),
    ('梯下回望',(78,-136,-12),(62,-120,-16),82),
    ('老校门',(-62,-86,24.7),(-74,-66,24),80),
    ('北岭天井',(-53,26,66),(-5,29,16),65),
    ('穿城高架',(81,67,66),(8,68,58),51),
    ('上城',(29,-297,240),(-10,78,189),68),
    ('星海大厦',(39,-135,284),(-30,122,269),68),
    ('天文馆',(2,40,197),(55,120,182),55),
    ('机电院',(5,-144,213),(-125,1,223),66),
    ('登云邨',(-49,-131,182),(-137,-94,143),62),
    ('收讯台',(-22,13,284),(-135,68,229),54),
    ('东山民航',(34,-59,262),(134,53,235),69),
    ('跳水馆',(38,-110,248),(135,-34,184),53),
    ('环翠邨',(35,-187,187),(132,-103,171),64),
    ('南岸客运',(2,-271,165),(115,-167,132),59),
    ('俯看中街',(58,-178,179),(-54,45,79),60),
    ('钟楼餐厅',(-12,30,389),(-48,129,373),56),
    ('北岭仰望',(21,-91,109),(-33,100,183),73),
    ('旱冰场',(-102,-64,311),(-123,-12,276.8),53),
    ('圆天井',(-118,-101,181),(-140,-95,113),58),
    ('上街梯',(-74,-73,121),(-111,-53,112),60),
    ('航空塔',(24,15,312),(138,58,288),53),
    ('跳台',(120,-61,203),(131,-25,186),67),
    ('楼顶街',(100,-148,128),(134,-126,121),63),
    ('江岸路',(-7,-39,-23),(36,-37,-31),68),
    # 室内组按十个地点成对安排，主视角进屋，第二视角看临街开口或上下层。
    ('美都冰室',(-7.74,-13.49,1.63),(-6.78,-9.4,1.2),65),
    ('戏院门厅',(14.19,-21.6,1.53),(11.72,-18.81,1.41),72),
    ('理发店',(-12.95,-23.15,1.58),(-12.27,-18.37,1.19),62),
    ('西岸客厅',(-93.32,-20.54,12.94),(-91.94,-17.23,12.71),73),
    ('邮工宿舍',(6.71,39.43,44.26),(5.82,42.2,43.88),67),
    ('新华书店',(-52.41,-23.87,1.62),(-54.98,-18.9,1.35),63),
    ('友谊百货',(36.52,-79.31,1.64),(32.6,-69,1.38),61),
    ('电器行',(-28.4,-22.34,1.55),(-29.18,-17.63,1.26),63),
    ('海燕冰室',(138.7,-133.23,114.59),(142,-130.24,114.31),66),
    ('旋转餐厅',(-48.2,110.3,392.64),(-37.6,110.4,392.05),61),
    ('冰室街口',(-8,-15.8,1.68),(-5.8,-9.8,1.30),60),
    ('戏院门外',(13.42,-25.18,1.66),(12.15,-20,1.45),53),
    ('理发店门前',(-11,-26,1.7),(-12.5,-20,1.27),62),
    ('西岸窗外',(-92.45,-23.8,13.18),(-92.5,-18.7,12.92),48),
    ('邮工窗外',(8.71,34.1,44.04),(7.02,41,44.22),51),
    ('书店门前',(-52,-26.42,1.5),(-54,-20,1.35),59),
    ('百货骑楼',(37.72,-81.32,1.61),(35.54,-74.17,1.44),60),
    ('电器橱窗',(-28,-25.85,1.72),(-29,-21,1.57),52),
    ('环翠邨商街',(136,-137.52,114.63),(142.7,-131,114.4),64),
    ('餐厅外观',(-35,66,397),(-48,129,395),51)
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
    sun=bpy.data.objects.new(ld.name,ld);group.objects.link(sun);sun.location=(-44,-54,65);sun.rotation_euler=Vector((.27,.846,-.68)).to_track_quat('-Z','Y').to_euler()
    for i,(title,pos,look,angle) in enumerate(shots):
        name=f'{i+1:02d} · {title}'
        data=bpy.data.cameras.new(name);obj=bpy.data.objects.new(name,data);group.objects.link(obj)
        obj.location=pos;obj.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        data.sensor_fit='VERTICAL';data.sensor_height=24;data.lens=12/math.tan(math.radians(angle*.5))
        data.clip_end=2000;data.display_size=.8
        if i==20:sc.camera=obj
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

def vertices(ranges):
    # 三角面按世界坐标、法线、色块和灯光打包。无需图像贴片或在线模型文件。
    dtype=np.dtype([('pt','<f4',(3,)),('nl','i1',(4,)),('color','u1',(4,))])
    count=0
    # 玻璃单独放在缓冲尾部，不进入日光阴影和不透明通道。
    def pane(o):return o.users_collection[0].name=='40 透光玻璃'
    for obj in sorted((o for o in bpy.context.scene.objects if o.type=='MESH'),key=pane):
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
        # 网页每次转头只提交落入视锥的建筑。包围盒向外多留少量余量。
        bounds=np.r_[pp.min(axis=0)-.025,pp.max(axis=0)+.025]
        ranges.append([n*3,*[round(float(v),3) for v in bounds],int(pane(obj))])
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
    ranges=[]
    raw=b''.join(vertices(ranges))
    (ROOT/'过程'/'bounds.json').write_text(json.dumps(ranges,separators=(',',':')),'utf8')
    (ROOT/'过程'/'scene.gz').write_bytes(gzip.compress(raw,compresslevel=2,mtime=0))
    views=[dict(name=n,eye=pos,target=look,fov=f) for n,pos,look,f in shots]
    (ROOT/'过程'/'views.json').write_text(json.dumps(views,ensure_ascii=False),'utf8')
    (ROOT/'过程'/'lamps.json').write_text(json.dumps([[*pos,w if warm else -w,*lo,r,*hi,0]
        for pos,lo,hi,w,warm,r,_ in g.lamps],separators=(',',':')),'utf8')
    print('LIGHTS',len(g.lamps),flush=True)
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
