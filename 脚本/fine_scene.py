"""《五点钟》核心区相机、照明与后台渲染。"""
import bpy, sys, json, math, os, time, importlib
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'脚本'))
from finekit import finish
args=sys.argv[sys.argv.index('--')+1:]
sc=bpy.context.scene
def camera(n,name,eye,target,fov):
    data=bpy.data.cameras.new(name)
    data.sensor_fit='VERTICAL'
    data.sensor_height=24
    data.lens=12/math.tan(math.radians(fov*.5))
    data.clip_start=.055
    data.clip_end=420
    ob=bpy.data.objects.new(f'{n:02} · '+name,data)
    cams.objects.link(ob)
    ob.location=eye
    ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return ob
def sun():
    s=bpy.data.lights.new('西晒','SUN')
    ob=bpy.data.objects.new('五点的斜照',s)
    cams.objects.link(ob)
    ob.location=(42,-55,64)
    return ob
def light():
    ob=bpy.data.objects.get('五点的斜照') or sun()
    ob.data.energy=4.4
    ob.data.color=(1.0,.81,.59)
    ob.data.angle=.055
    ob.rotation_euler=Vector((-.27,-.846,.68)).to_track_quat('Z','Y').to_euler()
    sc.world.use_nodes=True
    sky=sc.world.node_tree.nodes.get('Background')
    sky.inputs[0].default_value=(.74,.86,1,1)
    sky.inputs[1].default_value=1.52
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.74
    sc.view_settings.gamma=1.129
    sc.render.engine='CYCLES'
    cy=sc.cycles
    cy.max_bounces=5;cy.diffuse_bounces=3;cy.glossy_bounces=2
    cy.transparent_max_bounces=9
    cy.use_denoising=True
    cy.denoiser='OPENIMAGEDENOISE'
    cy.samples=32
    cy.adaptive_threshold=.035
    cy.sample_clamp_indirect=3
    cy.blur_glossy=.8
    sc.render.resolution_x=1536;sc.render.resolution_y=1024
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath='//预览/精模_'
if '--reuse' not in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.world=bpy.data.worlds.new('灰青午后')
    sc.unit_settings.system='METRIC'
    cams=bpy.data.collections.new('00 · 机位与日光')
    sc.collection.children.link(cams)
    views=json.loads((base/'过程'/'views.json').read_text(encoding='utf-8-sig')) if (base/'过程'/'views.json').exists() else None
    for key,data in {130:('放映机务',(-24.52,7.03,41.66),(-20.12,8.53,41.44),62),131:('工人电影院',(-10.95,17.84,25.96),(-10.96,3.4,26.75),47),3:('佛前桥',(47,-51,18),(29,-11,18.5),53),6:('穿楼地铁',(4,-40,23),(-12,9,25),56),
        81:('客室',(-3.62,6.34,18.58),(6.94,6.58,18.36),62),91:('列车外窗',(4.08,3.05,18.91),(5.14,6.73,18.49),51)}.items():
        if views:
            ref=views[key-1]
            assert tuple(ref['eye'])==data[1] and tuple(ref['target'])==data[2] and ref['fov']==data[3]
        camera(key,*data)
    camera(21,'侧光石刻',(16.4,-33.5,16.9),(31.6,-14.4,16.6),39)
    camera(22,'桥头回望',(40.5,-28.8,11.74),(25.24,-20.5,11.09),38)
    camera(23,'列车与轨枕',(8,-4.5,17.48),(-2,5.2,17.88),31)
    camera(24,'放映室挑台',(-3,-16,39),(-17,4,34.7),44)
    camera(25,'家属院街角',(1,-30,22),(13.4,-17.4,21),43)
    camera(26,'门诊入口',(46.57,-21.615,10.582),(47,-13.5,10.762),41)
    camera(27,'售票廊',(-13.85,-4.77,10.76),(-10.72,2.24,11.23),53)
    camera(28,'桥下街面',(30,-31.1,2.3),(19,-20,4),48)
    camera(29,'俯看两翼',(56,-56,51),(29,-19,10),49)
    camera(36,'佛前桥斜俯视',(68,-40.9,42.88),(29.54,-10.31,15.408),32.22)
    camera(37,'圆角窗与竹棚',(11.9,-32.58,21.6),(15.3,-17.34,20.641),40)
    camera(34,'眼鼻与唇线',(37,-39,14),(31,-14,13.5),34.8)
    camera(35,'轴箱与轮对',(4.35,1.81,16.99),(6.921,5.617,16.743),24.5)
    camera(30,'竹棚与快餐小窗',(12.79,-24.67,17.416),(10,-17.46,16.155),34)
    camera(31,'桥灯与预埋件',(34.41,-29.45,10.672),(31.596,-26.484,9.686),37)
    camera(32,'圆窗楼转角',(-14.85,-26.3,32.4),(-26.3,-11.95,32.63),39)
    camera(33,'门厅与挑檐',(15.76,-34.28,10.271),(12.63,-22.31,9.387),42)
    camera(38,'轴端连接与开口销',(9.212,4.854,16.535),(9.074,5.327,16.482),29)
    camera(39,'高线横担',(5.92,-14.58,26.55),(6.91,-12.34,25.63),43)
    camera(40,'瓷瓶与绑线',(6.13,-13.07,26.46),(6.46,-12.195,26.103),28)
    camera(41,'窗机与角钢托架',(10.668,-19.053,23.039),(10.988,-18.451,22.944),65)
    camera(42,'天台蓄水箱',(19.565,-12.725,35.308),(16.296,-7.925,32.78),35)
    camera(43,'桥下街沿',(16.108,-25.102,1.341),(14.652,-26.005,.557),42)
    camera(44,'茶室街面',(18.44,-26.37,1.623),(20.486,-21.586,1.961),47)
    camera(45,'佛座旁街',(21.46,-16.823,4.687),(26.813,-14.053,3.916),54)
    camera(46,'列车侧窗与门槛',(2.126,1.316,18.273),(4.119,5.107,18.391),39)
    camera(47,'旧窗与外墙',(23.456,-15.854,21.893),(19.008,-13.117,21.576),35)
    camera(48,'桥面与石像',(24.52,-25.665,9.631),(30.532,-16.545,16.781),79)
    camera(49,'工人影院瓷砖',(-4.14,-1.842,31.432),(-9.725,3.338,29.329),29)
    camera(51,'水箅与井盖',(23.63,-23.739,.939),(24.068,-22.914,.043),48)
    camera(50,'城际架梁',(-49.402,20.799,81.306),(-75.2,36,83),32)
    for module in os.getenv('FINE_PARTS','fine_context,fine_street,fine_finish,fine_bridge,fine_cinema,fine_metro,fine_landmarks,fine_back,fine_truss,fine_ground,fine_edges,stone').split(','):
        print('造型',module,time.time(),flush=True)
        importlib.import_module(module).build()
    finish()
    sc.camera=bpy.data.objects['03 · 佛前桥']
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_perspective='CAMERA'
            sp.region_3d.view_camera_zoom=9
            sp.clip_end=440
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.overlay.show_overlays=False
    print('网格与面数',len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
else: cams=bpy.data.collections['00 · 机位与日光']
light()
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
if '--test' not in args and '--reuse' not in args:
    bpy.ops.wm.save_as_mainfile(filepath=str(base/'五点钟_核心精模.blend'),compress=True)
if '--gpu' in args:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX'
    prefs.refresh_devices()
    for d in prefs.devices:
        print(d.type,d.name,flush=True)
        d.use=d.type=='OPTIX'
    if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
sc.cycles.samples=int(os.getenv('FINE_SPP','4' if '--test' in args else '24'))
sc.render.resolution_y=int(os.getenv('FINE_H','448' if '--test' in args else '1024'))
sc.render.resolution_x=sc.render.resolution_y*3//2
sc.render.use_persistent_data=True
for arg in args:
    if not arg.isdecimal():continue
    sc.camera=next(o for o in cams.objects if o.name.startswith(f'{int(arg):02} ·'))
    sc.render.resolution_x=round(sc.render.resolution_y*306/334) if int(arg)==36 else sc.render.resolution_y*3//2
    sc.render.filepath=str(base/('过程' if '--test' in args else '预览')/('精模_'+sc.camera.name.replace(' · ','_')+'.png'))
    print('机位',sc.camera.name,time.time(),flush=True)
    bpy.ops.render.render(write_still=True)
