"""核心区二次精修。从原版独立精模读入几何，再套用光材校样。"""
import bpy,os,sys,importlib,time
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'脚本'))
sys.dont_write_bytecode=True
import finekit as K
import fine_look as look
import fine_surface
cache=root/'过程'
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
start=time.time()
def say(*a):print(round(time.time()-start,2),*a,flush=True)
def extra_views():
    col=sc.objects['06 · 穿楼地铁'].users_collection[0]
    for num,label,eye,at,lens in (
        (56,'冰室天桥入口',(-3.43,-12.492,11.975),(-6.43,-4.88,9.343),41),
        (57,'桥下街巷',(-2.817,-3.414,4.709),(.377,2.514,3.602),31),
        (58,'穿楼车站外墙',(15.38,-8.65,35.19),(20.26,2.05,34.54),32),
        (59,'门诊桥头',(44.02,-32.434,11.756),(47.05,-23.24,9.372),38),
        (52,'砖筒与烟羽',(-24,1,41),(-40.3,18.55,47),33),
        (53,'东楼窗间梁座',(-22.49,-22.96,34.39),(-27.98,-16.77,36.025),46),
        (54,'窗外斜撑侧面',(-27.74,-18.037,35.17),(-29.875,-16.729,35.912),40),
        (55,'公寓挑梁仰视',(-18.06,-24.86,33.03),(-27.92,-19.998,37.447),32)):
        title=f'{num} · {label}'
        cam=bpy.data.cameras.new(title)
        cam.sensor_fit='VERTICAL';cam.sensor_height=24
        cam.lens=lens;cam.clip_end=600;cam.clip_start=.03
        ob=bpy.data.objects.new(title,cam);col.objects.link(ob)
        ob.location=eye
        ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()

street='--streets' in args
def pieces():
    if street:importlib.import_module('refine_bind').read_layout()
    extra_views()
    original={o.name for o in sc.objects}
    old={m.name:m for m in bpy.data.materials}
    # 同一批现有材质沿用旧槽。避免重复加载后同一种涂装产生 .001 后缀。
    original_mat=K.mat
    def existing(c):
        if isinstance(c,str):
            kind=c.split('+')[-1] if '+' in c else ''
            name={'s':'雨淋灰浆','p':'水磨石','m':'金属','t':'方砖','g':'窗玻璃'}.get(kind,'灯' if '*' in c else '色漆')+' '+c
            if name in old:return old[name]
        return original_mat(c)
    K.mat=existing
    for module in os.getenv('DETAIL_MODULES','works,street,west,block,statue').split(','):
        if module:
            say('细化',module)
            importlib.import_module('refine_'+module).build()
    if '--old-brace' not in args:importlib.import_module('refine_brace').build()
    if street:
        for name in os.getenv('STREET_MODULES','kiosk,station,hospital,approach').split(','):
            if name:
                say('街面',name)
                importlib.import_module('refine_'+name).build()
    K.finish()
    bpy.context.view_layer.update()
    added=[o for o in sc.objects if o.name not in original and o.type=='MESH']
    say('新增网格',len(added),'基础面数',sum(len(o.data.polygons) for o in added))
    if '--joint-check' in args:importlib.import_module('refine_check').inspect(street=street)
    if '--clay' in args:
        gray=bpy.data.materials.new('石膏')
        gray.use_nodes=True
        bs=gray.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(.431,.436,.427,1)
        bs.inputs['Roughness'].default_value=.762
        accent=gray.copy()
        accent.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.287,.433,.471,1)
        for ob in [o for o in sc.objects if o.type=='MESH']:
            new=ob.name not in original or '线跨' in ob.name or '夹角宿舍 · 竹棚' in ob.name
            for i,slot in enumerate(ob.material_slots):
                if not slot.material or '+g' in slot.name or slot.name.startswith('灯 '):continue
                slot.link='OBJECT'
                slot.material=accent if new else gray
        look.sky()
        sc.view_settings.exposure=-.06
        return
    look.core=[o for o in sc.objects if o.type=='MESH' and not any(c.name.startswith(('90 ·','90B ·')) for c in o.users_collection)]
    look.mats=sorted({s.material for o in look.core for s in o.material_slots if s.material},key=lambda m:m.name)
    look.sky();look.bounce();look.finish()
    fine_surface.apply(look.mats)
    if '--grade' in args:importlib.import_module('refine_finish').build(sc,look.mats)
    if '--smoke' in args:importlib.import_module('refine_smoke').build()
    say('材质',len(look.mats))
def render():
    if '--gpu' in args:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='OPTIX'
        if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
    sc.render.use_persistent_data=True
    sc.cycles.samples=int(os.getenv('FINE_SPP',64))
    sc.cycles.adaptive_threshold=.018
    h=int(os.getenv('FINE_H',1280))
    sc.render.resolution_y=h
    label='旧撑' if '--old-brace' in args else '关闭烟雾' if '--no-plume' in args else '结构' if '--clay' in args else '精修'
    if street:label='街面'+label
    for n in [int(t) for t in args if t.isdecimal()]:
        sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(f'{n:02} ·'))
        sc.render.resolution_x=round(h*306/334) if n==36 else h*3//2
        tag='街道复勘' if label=='精修' and n in (56,57,58,59) else label
        sc.render.filepath=str(cache/(os.getenv('DETAIL_TAG',tag)+f'_{n:02}.png'))
        say('机位',sc.camera.name)
        bpy.ops.render.render(write_still=True)
dst=cache/('五点钟_核心区精修_桥街细部.blend' if street else '五点钟_核心区精修_灰青午后.blend')
def reference():
    return {o.name:(tuple(tuple(row) for row in o.matrix_world),o.hide_render,len(o.data.polygons))
            for o in bpy.context.scene.objects if o.type=='MESH' and any(c.name.startswith('90 ·') for c in o.users_collection)}

if '--reopen' in args:
    base=reference()
    bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    if '--check' in args:
        import runpy
        now=reference()
        changes=[name for name in base if base[name]!=now.get(name)]
        say('参与遮挡的外围网格',len(now),'发生调整',changes[:5])
        expected={importlib.import_module('refine_brace').ORIGIN}
        if street:expected.update(importlib.import_module('refine_bind').verify())
        assert now.keys()==base.keys() and set(changes)==expected
        assert all(not q[1] for q in now.values())
        if street:importlib.import_module('refine_walk').verify()
        importlib.import_module('refine_check').inspect(street=street)
        runpy.run_path(str(root/'脚本'/'fine_check.py'),init_globals={'报告名称':'桥街几何复核.json' if street else '精修几何复核.json'})
    if '--no-plume' in args:bpy.data.collections['14 · 锅炉烟羽｜可独立关闭'].hide_render=True
else:
    pieces()
    if '--save' in args:
        if '--clay' in args or '--old-brace' in args or not all(k in args for k in ('--grade','--smoke')):
            raise ValueError('保存精修版须同时开启 --grade 和 --smoke，关闭旧梁对照和白模选项。')
        sc.camera=sc.objects['06 · 穿楼地铁']
        sc.render.use_persistent_data=False
        sc.render.resolution_x,sc.render.resolution_y=1920,1280
        sc.cycles.samples=64
        sc.cycles.adaptive_threshold=.018
        sc.cycles.device='CPU'
        sc.render.filepath='//精修_'
        bpy.context.preferences.filepaths.save_version=0
        bpy.context.preferences.filepaths.file_preview_type='NONE'
        bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
        say('存档',dst.name)

if any(t.isdecimal() for t in args):render()
