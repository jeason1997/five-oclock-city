"""建筑老化、暗室、反射光和伴随镜头距离的空气透视。"""
import bpy
from fine_surface import Surface
from mathutils import Vector as V

def weather(s,kind):
    code=s.mat.name.split('#')[-1][:6]
    # 压顶、雨披、梁底沿接触处生成锈水，风化面共用一条高度和粗糙度遮罩。
    painted=code in ('8E4035','803730','244240','974A41','457272','346562','99483C','283E3D')
    panel=kind in ('水磨石','方砖')
    broad=s.noise(2.68,'淡水碱',-941,-3691,4,(1,1,.643))
    trail=s.noise(15.76,'雨水冲刷',-932,-4142,3,(1,1,.089))
    pore=s.noise(53.3,'边沿风化',-906,-4679,2)
    dirt=s.mix('MIX',.321,trail,broad,'冲刷与砂眼',-471,-3703)
    # 用来自上方的局部交界限定檐下暗带，避免无差别涂黑整栋建筑。
    geo=s.geo
    edge=s.node('AmbientOcclusion','檐下滞尘',-512,-4146)
    edge.inputs['Distance'].default_value=.622 if not painted else .117
    edge.samples=4
    axis=s.node('VectorMath','檐下探测方向',-1146,-5165)
    axis.operation='ADD'
    s.plug(geo.outputs['Normal'],axis.inputs[0])
    axis.inputs[1].default_value=(0,0,.86)
    norm=s.node('VectorMath','沿墙向上',-850,-5194)
    norm.operation='NORMALIZE'
    s.plug(axis.outputs[0],norm.inputs[0]);s.plug(norm.outputs[0],edge.inputs['Normal'])
    strip=s.remap(dirt,.311,.599,1,.02,'集水浓淡',-228,-3713)
    near=s.remap(edge.outputs['AO'],.39,.955,.994,.046,'墙缝积水',-185,-4216)
    tint=s.op('MULTIPLY',strip,near,'积尘受水斑影响',102,-3793)
    fac=s.op('MULTIPLY',tint,.564 if panel else .718,'檐下深浅',341,-3778)
    # 露骨料、白华与非均匀颜料。近景仍能看见细颗粒与旧漆剥落的不同反光。
    abras=s.mix('MIX',.412,pore,broad,'脱漆分布',-218,-4543)
    patches=s.remap(abras,.626,.719,0,.871 if painted else .308,'掉漆边缘',184,-4411)
    old=s.get('Base Color')
    stained=s.mix('MULTIPLY',fac,old,(.181,.127,.084,1),'雨渍',1812,1187)
    aged=s.mix('MIX',patches,stained,(.507,.39,.277,1) if painted else (.73,.661,.59,1),'陈年粉化',2084,1210)
    grain=s.remap(pore,.295,.723,.609 if not painted else .512,1.287,'旧漆细斑',533,-4368)
    col=s.mix('MULTIPLY',.72 if not panel else .5,aged,grain,'微褪色',2327,1243)
    if painted:col=s.mix('MULTIPLY',1,col,(1.025,.944,.946,1),'老化漆基',2563,1214)
    elif code in ('CBC8BE','E2D9C9','C1BEB4','AFAFA9','C2BEB3','BEB9AF'):
        col=s.mix('MULTIPLY',1,col,(.857,.883,.929,1),'灰墙漫反射率',2557,1174)
    s.set('Base Color',col)
    rough=s.mix('MIX',tint,s.get('Roughness'),(.868,)*3+(1,),'积尘消光',1921,-646)
    s.set('Roughness',rough)
    if painted:s.bump(patches,.252,.0031,'漆层缺损',1961,-1385)
    s.bs.location=(2860,539);s.out.location=(3211,538)

def response(s,kind):
    name=s.mat.name
    if '陶片' in name or '铁字' in name:
        base=s.get('Base Color')
        # 釉砖在直晒区保留色料，只有脱釉处暴露陶土。
        gain=(.867,.774,.718,1) if '铁字' in name else (.864,.876,.92,1)
        if '556679' in name:gain=(.748,.826,.913,1)
        s.set('Base Color',s.mix('MULTIPLY',1,base,gain,'氧化色料',1109,687))
    if kind=='新村线' and ('外板' in name or '裙板' in name):
        runoff=s.noise(64,'窗下滴水',-771,-1500,3,(1,1,.054))
        dust=s.remap(runoff,.234,.532,.521,.0,'板缝与铆钉留痕',-176,-1547)
        base=s.mix('MULTIPLY',dust,s.get('Base Color'),(.412,.308,.166,1),'车窗水垢',905,736)
        s.set('Base Color',s.mix('MULTIPLY',1,base,(.712,.844,.845,1) if '裙板' in name else (.928,.904,.846,1),'喷漆旧色',1191,791))
    if kind=='窗玻璃' or '钢窗' in name:
        carriage='#699092' in name
        for n in s.nodes:
            if n.label=='青灰玻璃透色':
                if carriage:n.inputs[0].default_value=(.767,.862,.838,1)
                elif '#414444' not in name:n.inputs[0].default_value=(.849,.919,.933,1)
            if n.label=='镜面反射瓣':n.inputs['Base Color'].default_value=(.813,.906,.985,1)
    if kind=='金属' and name.endswith(('#758681+m','#899792+m','#687C7A+m','#716055+m')):
        # 脱落底漆和向下锈水，与原来的细小点蚀在不同尺度上起作用。
        broad=s.noise(3.61,'涂层鼓包',-852,-2641,5)
        flow=s.noise(21.4,'锌漆流挂',-851,-3059,3,(1,1,.209))
        pits=s.noise(98.2,'露铁边缘',-853,-3492,2)
        veins=s.mix('MIX',.372,broad,flow,'板面风化',-373,-2792)
        chips=s.mix('MIX',.183,veins,pits,'漆屑裂口',-143,-2836)
        exposed=s.remap(chips,.607,.658,.0,.91,'底漆破损',173,-2917)
        dirt=s.remap(veins,.343,.641,1.39,.747,'旧绿漆退色',250,-2671)
        base=s.mix('MULTIPLY',1,s.get('Base Color'),dirt,'退色区',1188,1161)
        s.set('Base Color',s.mix('MIX',exposed,base,(.217,.088,.031,1),'裸露红锈',1567,1021))
        s.set('Metallic',s.mix('MIX',exposed,(.236,.236,.236,1),(.095,.095,.095,1),'面漆和氧化铁',1297,88))
        s.set('Roughness',s.mix('MIX',exposed,s.get('Roughness'),(.87,.87,.87,1),'锈蚀消光',1346,-563))
        s.bump(exposed,.341,.0022,'漆层起皮',1215,-1081)
        s.bs.location=(1923,539);s.out.location=(2250,566)
    if kind=='金属' and any(t in name for t in ('#795F4F','#938576','#927867','#AF9F87','#C7BBA8')):
        s.set('Base Color',s.mix('MULTIPLY',1,s.get('Base Color'),(.927,.898,.857,1),'钢窗黄铜压线',1223,898))
    if name.startswith('造像'):
        fossil=s.noise(8.2,'石灰水垢',-134,-1849,3,(1,1,.15))
        runoff=s.remap(fossil,.311,.554,.192,0,'分叉雨痕',273,-1874)
        base=s.mix('MULTIPLY',runoff,s.get('Base Color'),(.471,.364,.297,1),'润湿赤褐',1064,990)
        s.set('Base Color',s.mix('MULTIPLY',1,base,(.931,.962,.992,1),'岩面冷灰',1351,955))

def air(sc):
    # 保留完整遮挡。雾深通道只作用于镜头远处，近处玻璃和灯不额外提灰。
    view=bpy.context.view_layer
    view.use_pass_mist=True
    sc.world.mist_settings.start=37.
    sc.world.mist_settings.depth=140.
    sc.world.mist_settings.falloff='LINEAR'
    g=sc.compositing_node_group
    layer=next(n for n in g.nodes if n.bl_idname=='CompositorNodeRLayers')
    layer.location=(-1788,30)
    view.update_render_passes()
    src=layer.outputs['Image']
    next_input=src.links[0].to_socket
    atten=g.nodes.new('ShaderNodeMath');atten.operation='MULTIPLY'
    atten.location=(-1434,-345);atten.label='楼群深度衰减'
    # 薄玻璃经过多次概率透射，原始雾通道有椒盐噪点。仅净化距离遮罩并保留其平均值。
    clean=g.nodes.new('CompositorNodeDenoise')
    clean.location=(-1655,-563);clean.label='仅净化雾深，保留前景原片'
    g.links.new(layer.outputs['Mist'],clean.inputs['Image'])
    g.links.new(clean.outputs['Image'],atten.inputs[0]);atten.inputs[1].default_value=.153
    mist=g.nodes.new('ShaderNodeMix')
    mist.data_type='RGBA';mist.blend_type='MIX';mist.label='灰青空气透视'
    mist.location=(-1130,208)
    g.links.new(atten.outputs[0],mist.inputs[0]);g.links.new(src,mist.inputs[6])
    mist.inputs[7].default_value=(.309,.384,.441,1)
    g.links.new(mist.outputs[2],next_input)
    for n in g.nodes:
        if n.bl_idname=='CompositorNodeFilter':n.inputs['Factor'].default_value=.111
        if n.bl_idname=='CompositorNodeGlare':
            n.inputs['Strength'].default_value=.245
            n.inputs['Threshold'].default_value=1.28
    sc.render.filter_size=1.19
    sc.view_settings.exposure=.862
    sc.view_settings.gamma=1.131

def build(sc,mats):
    for m in mats:
        kind=m.name.split()[0]
        if kind in ('方砖','雨淋灰浆','水磨石'):
            weather(Surface(m),kind)
        elif kind in ('窗玻璃','工人影院','金属','新村线') or m.name.startswith('造像'):response(Surface(m),kind)
    for o in sc.objects:
        if o.type!='LIGHT':continue
        if o.name.startswith('窗内暖光'):o.data.energy=10.5
        if o.name=='医院外墙反光':
            o.data.energy=267
            o.data.size=6.75
            o.data.color=(1,.719,.466)
        if o.name=='影院对街反光':o.data.energy=486
        if o.name=='左翼窗下反光':o.data.energy=628
    air(sc)
