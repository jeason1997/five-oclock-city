"""《五点钟》核心区光材校样。只读正式精模，只向过程目录输出校样。"""
import bpy,os,sys
from collections import Counter
from pathlib import Path

root=Path(__file__).resolve().parents[1]
cache=root/'过程'
args=sys.argv[sys.argv.index('--')+1:]
sc=bpy.context.scene
if not bpy.data.filepath or Path(bpy.data.filepath).name!='五点钟_核心精模.blend':
    raise RuntimeError('请从精模.py 启动并加 --reuse 加载原版核心精模。')
core=[o for o in sc.objects if o.type=='MESH' and not o.hide_render and not any(c.name.startswith('90 ·') for c in o.users_collection)]
mats=sorted({m.material for o in core for m in o.material_slots if m.material},key=lambda m:m.name)
def active(m):
    if not m.node_tree:return set()
    nodes=set()
    todo=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
    while todo:
        n=todo.pop()
        if n in nodes:continue
        nodes.add(n)
        todo.extend(l.from_node for i in n.inputs for l in i.links)
    return nodes
def audit(label):
    counters=Counter()
    summary=[]
    for m in mats:
        nodes=active(m)
        flag={n.type for n in nodes}
        for n in nodes:
            if n.type=='BSDF_PRINCIPLED':
                flag.update(i.name for i in n.inputs if i.is_linked)
        counters.update(flag)
        summary.append(m.name+'  '+' '.join(sorted(flag)))
    detail=[f'核心及远景网格对象数 {len(core)} 材质槽去重 {len(mats)}',str(counters),str(Counter(m.name.split()[0] for m in mats).most_common(18))]
    print(label,*detail,flush=True)
    (cache/(label+'材质核查.txt')).write_text('\n'.join(detail+summary),encoding='utf8')
def sky():
    # 保留所有遮挡、太阳和相机。天光分别控制首次入射和巷内的二次漫反射。
    nt=sc.world.node_tree
    bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    path=nt.nodes.new('ShaderNodeLightPath')
    path.location=(-990,410)
    gain=nt.nodes.new('ShaderNodeMapRange')
    gain.location=(-695,420)
    gain.label='街巷漫反射补偿'
    nt.links.new(path.outputs['Diffuse Depth'],gain.inputs[0])
    for i,v in enumerate((1,3,2.32,5.8),1):gain.inputs[i].default_value=v
    nt.links.new(gain.outputs[0],bg.inputs['Strength'])
    bg.inputs['Color'].default_value=(.79,.89,1,1)
    cy=sc.cycles
    cy.max_bounces=10
    cy.diffuse_bounces=6
    cy.glossy_bounces=4
    cy.transparent_max_bounces=16
    cy.sample_clamp_indirect=9
    cy.blur_glossy=.46
    sc.view_settings.look='None'
    sc.view_settings.exposure=.84
    sc.view_settings.gamma=1.14

def bounce():
    # 灰白建筑的反射光。单设可关的漫射面光，参与场景遮挡，不在玻璃里形成白色灯板。
    from mathutils import Vector
    coll=bpy.data.collections.new('00B · 街巷反射补光｜可关闭')
    sc.collection.children.link(coll)
    for name,pos,aim,power,size,c in (
            ('医院外墙反光',(40,-19.3,22.6),(32,-16,14),181,7.6,(1,.766,.553)),
            ('影院对街反光',(-11.3,-7.4,17.3),(-13,2,12),427,11.2,(1,.914,.792)),
            ('楼间天井反光',(22.08,-15.4,25.9),(18.9,-13.2,19.8),51,5.9,(.871,.942,1)),
            ('左翼窗下反光',(-12.6,-24.8,28.7),(-23,-17,23),488,13.8,(.92,.967,1))):
        light=bpy.data.lights.new(name,'AREA')
        light.energy=power
        light.color=c
        light.shape='DISK'
        light.size=size
        light.specular_factor=0
        obj=bpy.data.objects.new(name,light)
        coll.objects.link(obj)
        obj.visible_glossy=False
        obj.location=pos
        obj.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    # 保留漫反射环境强度，用较暗的天际色控制窗户映出的天空。
    nt=sc.world.node_tree
    sky=next(n for n in nt.nodes if n.type=='BACKGROUND')
    path=next(n for n in nt.nodes if n.type=='LIGHT_PATH')
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.label='天际反射与街巷漫射分离'
    mix.location=(-410,587)
    nt.links.new(path.outputs['Is Glossy Ray'],mix.inputs[0])
    nt.links.new(sky.inputs[1].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value=(.352,.352,.352,1)
    nt.links.new(mix.outputs[0],sky.inputs['Strength'])
    sc.view_settings.exposure=.818
    sc.view_settings.gamma=1.119

def finish():
    # 降噪后适度还原细线，为强光添加轻微辉光。禁用合成后可以看到原始 Cycles 结果。
    graph=bpy.data.node_groups.new('冲印 · 降噪后还原细部','CompositorNodeTree')
    graph.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=graph.nodes.new('CompositorNodeRLayers')
    f=graph.nodes.new('CompositorNodeFilter')
    f.location=(-90,0)
    f.label='微量锐化'
    f.inputs['Type'].default_value='Diamond Sharpen'
    f.inputs['Factor'].default_value=.059
    dst=graph.nodes.new('NodeGroupOutput')
    src.location=(-780,0)
    compress=graph.nodes.new('ShaderNodeGamma')
    compress.location=(-416,0)
    compress.inputs['Gamma'].default_value=.416667
    restore=graph.nodes.new('ShaderNodeGamma')
    restore.location=(201,0)
    restore.inputs['Gamma'].default_value=2.4
    glare=graph.nodes.new('CompositorNodeGlare')
    glare.location=(419,0)
    glare.label='乳白灯罩与亮窗微光'
    glare.inputs['Type'].default_value='Fog Glow'
    glare.inputs['Quality'].default_value='High'
    glare.inputs['Threshold'].default_value=1.315
    glare.inputs['Strength'].default_value=.184
    glare.inputs['Size'].default_value=.398
    dst.location=(753,0)
    for i,j in ((src,compress),(compress,f),(f,restore),(restore,glare),(glare,dst)):
        graph.links.new(i.outputs[0],j.inputs[0])
    sc.compositing_node_group=graph
    sc.render.use_compositing=True

def run():
    if '--refine' in args and ('--base' in args or '--surface' not in args):
        raise ValueError('--refine 需要搭配 --surface 且不与 --base 共用。')
    audit('原版')
    label='原版'
    if '--base' not in args:
        sky()
        label='光照'
    if '--surface' in args:
        sys.dont_write_bytecode=True
        sys.path.insert(0,str(root/'脚本'))
        import fine_surface
        fine_surface.apply(mats)
        label='材质' if '--base' in args else '光材'
        if '--refine' in args:
            bounce()
            finish()
            label='校样'
        audit(label)
    if '--save' in args:
        if '--refine' not in args:raise ValueError('只另存完整的光材校样。')
        sc.camera=bpy.data.objects['03 · 佛前桥']
        sc.render.use_persistent_data=False
        sc.render.resolution_x,sc.render.resolution_y=1536,1024
        sc.cycles.samples=48
        sc.cycles.adaptive_threshold=.022
        sc.cycles.device='CPU'
        sc.render.filepath='//校样_'
        bpy.context.preferences.filepaths.save_version=0
        bpy.context.preferences.filepaths.file_preview_type='NONE'
        dst=cache/'五点钟_核心精模_光材校样.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
        print('已保存独立校样',dst.name,flush=True)
    if '--gpu' in args:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX'
        prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='OPTIX'
        if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
    sc.cycles.samples=int(os.environ.get('FINE_SPP',20))
    sc.cycles.adaptive_threshold=.022
    sc.render.resolution_y=h=int(os.environ.get('FINE_H',768))
    sc.render.use_persistent_data=True
    for n in [int(a) for a in args if a.isdecimal()]:
        sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(f'{n:02} ·'))
        sc.render.resolution_x=round(h*306/334) if n==36 else h*3//2
        sc.render.filepath=str(cache/f'{label}_{n:02}.png')
        print('试渲',label,sc.camera.name,flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':run()
