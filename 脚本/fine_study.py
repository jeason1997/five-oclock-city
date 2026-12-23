"""从已保存的工程直接渲染。灰模和三角线只覆盖本次会话材质，结束后不保存工程。"""
import bpy,sys,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
assert '--reuse' in args
if '--gpu' in args:
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for d in p.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in p.devices):sc.cycles.device='GPU'
def clay(lines):
    ma=bpy.data.materials.new('核查')
    ma.use_nodes=True
    nt=ma.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.48,.482,.46,1)
    bs.inputs['Roughness'].default_value=.78
    if lines:
        w=nt.nodes.new('ShaderNodeWireframe')
        w.use_pixel_size=True
        w.inputs[0].default_value=.94
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=(.64,.631,.594,1)
        mix.inputs[2].default_value=(.027,.044,.053,1)
        nt.links.new(w.outputs[0],mix.inputs[0])
        # 法线明度只用于检查面与边。用恒定的观察光避免间接光噪点盖住细线。
        def scalar(a,x,y):
            n=nt.nodes.new('ShaderNodeMath');n.operation='MULTIPLY_ADD'
            nt.links.new(a,n.inputs[0]);n.inputs[1].default_value=x;n.inputs[2].default_value=y
            return n.outputs[0]
        def dot(a,b):
            n=nt.nodes.new('ShaderNodeVectorMath');n.operation='DOT_PRODUCT'
            nt.links.new(a,n.inputs[0])
            if isinstance(b,tuple):n.inputs[1].default_value=b
            else:nt.links.new(b,n.inputs[1])
            return n.outputs['Value']
        geom=nt.nodes.new('ShaderNodeNewGeometry')
        normal=geom.outputs['Normal']
        v0=scalar(dot(normal,(-.394,-.498,.771)),.477,.685)
        v1=scalar(dot(normal,geom.outputs['Incoming']),.63,.45)
        product=nt.nodes.new('ShaderNodeMath');product.operation='MULTIPLY'
        nt.links.new(v0,product.inputs[0]);nt.links.new(v1,product.inputs[1])
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(mix.outputs[0],em.inputs[0])
        nt.links.new(product.outputs[0],em.inputs[1])
        nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return ma
sc.render.use_persistent_data=True
sc.render.resolution_percentage=100
sc.render.resolution_y=int(os.getenv('FINE_H',984))
sc.render.resolution_x=sc.render.resolution_y*3//2
sc.view_settings.exposure=-.02
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
slots=[]
for me in bpy.data.meshes:
    for i,m in enumerate(me.materials):
        if m is None:continue
        b=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        if b and (b.inputs['Alpha'].default_value<.95 or b.inputs['Emission Strength'].default_value>.4):continue
        if '玻璃' in m.name:continue
        slots.append((me,i))
for lines,ids in ((False,(3,6,36,35,37)),(True,(38,40,31,41,49))):
    kind='线框' if lines else '灰模'
    mat=clay(lines)
    for me,i in slots:me.materials[i]=mat
    sc.cycles.samples=24 if lines else 12
    if lines:
        sc.cycles.max_bounces=0
        sc.cycles.adaptive_threshold=.014
        sc.render.filter_size=1.12
    sc.cycles.use_denoising=not lines
    for n in ids:
        if any(i.isdecimal() for i in args) and str(n) not in args:continue
        sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(f'{n:02} · '))
        sc.render.resolution_x=round(sc.render.resolution_y*306/334) if n==36 else sc.render.resolution_y*3//2
        sc.render.filepath=str(root/'预览'/f'精模_{kind}_{n:02}.png')
        bpy.ops.render.render(write_still=True)
