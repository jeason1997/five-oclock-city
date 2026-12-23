"""核心区光材校样。按实际米制尺度组织旧石材、薄玻璃、外墙和涂装的着色节点。"""
import bpy
from finekit import rgb

class Surface:
    def __init__(self,m):
        self.mat=m
        self.nt=m.node_tree
        self.nodes=self.nt.nodes
        self.bs=next(n for n in self.nodes if n.type=='BSDF_PRINCIPLED')
        self.out=next(n for n in self.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
        self.bs.location=(1710,480)
        self.out.location=(2100,480)
        geo=next((n for n in self.nodes if n.type=='NEW_GEOMETRY'),None)
        self.geo=geo or self.node('NewGeometry','表面坐标',-2050,-1670)
        self.xyz=self.geo.outputs['Position']
    def node(self,typ,label,x,y):
        n=self.nodes.new('ShaderNode'+typ)
        n.label=label
        n.location=(x,y)
        return n
    def plug(self,v,target):
        if hasattr(v,'is_output'):
            self.nt.links.new(v,target)
        else:
            for edge in list(target.links):self.nt.links.remove(edge)
            target.default_value=v
    def set(self,k,v):
        self.plug(v,self.bs.inputs[k])
    def get(self,k):
        i=self.bs.inputs[k]
        return i.links[0].from_socket if i.is_linked else i.default_value
    def mix(self,mode,fac,a,b,label,x,y):
        n=self.node('MixRGB',label,x,y)
        n.blend_type=mode
        for i,v in enumerate([fac,a,b]):self.plug(v,n.inputs[i])
        return n.outputs[0]
    def op(self,mode,a,b,label,x,y):
        n=self.node('Math',label,x,y)
        n.operation=mode
        self.plug(a,n.inputs[0]);self.plug(b,n.inputs[1])
        return n.outputs[0]
    def remap(self,t,u,v,a,b,label,x,y):
        n=self.node('MapRange',label,x,y)
        n.clamp=True
        for i,k in enumerate([t,u,v,a,b]):self.plug(k,n.inputs[i])
        return n.outputs[0]
    def noise(self,scale,label,x,y,d=3,stretch=None):
        pos=self.xyz
        if stretch:
            v=self.node('VectorMath',label+' · 走向',x-242,y)
            v.operation='MULTIPLY'
            self.plug(pos,v.inputs[0]);self.plug(stretch,v.inputs[1])
            pos=v.outputs[0]
        n=self.node('TexNoise',label,x,y)
        self.plug(pos,n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=d
        n.inputs['Roughness'].default_value=.59
        return n.outputs['Fac']
    def bump(self,height,r,d,label,x,y):
        n=self.node('Bump',label,x,y)
        if self.bs.inputs['Normal'].is_linked:self.plug(self.get('Normal'),n.inputs['Normal'])
        n.inputs['Distance'].default_value=d
        n.inputs['Strength'].default_value=r
        self.plug(height,n.inputs['Height'])
        self.set('Normal',n.outputs[0])
        return n.outputs[0]
    def stone(self,dark):
        # 保留雕刻面的刻痕属性，分开调水垢、孔洞与微表面。
        for n in list(self.nodes):
            if n.type=='VALTORGB':
                if n.label=='砂岩':
                    col=(.071,.074,.082) if dark else (.358,.305,.264)
                    for e,w in zip(n.color_ramp.elements,(.768,1.177)):e.color=(*(c*w for c in col),1)
                elif n.label in ('流挂边缘','云母','零星矿物斑'):
                    lo,hi={'流挂边缘':(.895,1.054),'云母':(.693,1.25),'零星矿物斑':(.637 if dark else .668,1.056)}[n.label]
                    for e,c in zip(n.color_ramp.elements,(lo,hi)):e.color=(c,c,c,1)
            if n.type=='TEX_NOISE' and n.label in ('砂眼','结壳边缘'):
                n.inputs['Scale'].default_value=53 if n.label=='砂眼' else 16.3
            if n.type=='BUMP':
                n.inputs['Distance'].default_value=.0085 if n.label=='风化粗糙面' else .0052
                n.inputs['Strength'].default_value=.32 if dark else .274
        pits=next(n for n in self.nodes if n.type=='TEX_NOISE' and n.label=='结壳边缘')
        self.xyz=next(n for n in self.nodes if n.type=='TEX_COORD').outputs['Object']
        grain=self.noise(287,'晶粒细孔',-610,-1320,2)
        mask=self.mix('MIX',.43,pits.outputs[0],grain,'砂岩面抛磨与结壳',85,-633)
        self.set('Roughness',self.remap(mask,.32,.68,.851 if dark else .907,.438 if dark else .548,'晶粒粗糙度',455,-575))
        self.set('Specular IOR Level',.27 if dark else .293)
        self.bump(grain,.24,.00071,'近观砂面',797,-1006)
    def glass(self):
        # 薄窗片的直通、沾灰层与菲涅耳反射分开计算。保留光线穿过多片门窗后的透色。
        m=self.mat
        variant=int(m.name.split('钢窗')[1][0]) if '钢窗' in m.name else None
        carriage='#699092' in m.name
        display='#414444' in m.name
        booth=any(s in m.name for s in ('32474F','546060','48595C')) and variant is None
        coat=(.082,.055,.123,.103,.076,.098)[variant] if variant is not None else (.059 if carriage else .052)
        mirror=.029 if display else .055 if booth else .056 if carriage else .081 if variant is not None else .083
        old=tuple(self.get('Base Color'))
        film=self.noise(6.3,'旧玻璃清洗痕',-1190,296,4,(1,1,.34))
        dust=self.noise(91,'细灰',-1190,-188,2)
        blemish=self.mix('MIX',.18,film,dust,'灰尘分布',-840,190)
        rough=self.remap(blemish,.317,.685,coat+.136,coat-.031,'镜面散射',-486,-98)
        waviness=self.noise(2.34,'玻璃起伏',-841,-664,2,(1,1,.56))
        normal=self.bump(waviness,.133,.006,'玻面微弯',-542,-654)
        self.set('Alpha',1)
        self.set('Roughness',rough)
        self.set('Base Color',(.94,.975,1,1))
        self.set('Metallic',1)
        self.set('Emission Strength',0)
        self.bs.label='镜面反射瓣'
        self.bs.location=(446,-442)
        f=self.node('Fresnel','薄板入射角',-244,-547)
        f.inputs['IOR'].default_value=1.52
        self.plug(normal,f.inputs['Normal'])
        scale=self.remap(f.outputs[0],.04,1,mirror,.967,'正面与掠射反射率',-20,98)
        side=self.remap(self.geo.outputs['Backfacing'],0,1,1,.51,'双面玻璃背界面',-247,471)
        factor=self.op('MULTIPLY',scale,side,'反射分量',297,282)
        clear=self.node('BsdfTransparent','青灰玻璃透色',176,1016)
        clear.inputs[0].default_value=(.981,.984,.987,1) if display else (.815+.415*old[0],.886+.295*old[1],.898+.271*old[2],1)
        dirty=self.node('BsdfDiffuse','积灰漫反射',188,742)
        dirty.inputs[0].default_value=(.218+.4*old[0],.282+.44*old[1],.315+.46*old[2],1)
        haze=self.remap(blemish,.32,.665,.024 if display else .123 if carriage or booth else .187,.005 if display else .034,'水痕与积灰',-253,957)
        filtered=self.node('MixShader','尘层透光',640,822)
        for i,val in enumerate([haze,clear.outputs[0],dirty.outputs[0]]):self.plug(val,filtered.inputs[i])
        pane=self.node('MixShader','薄玻璃反射与透射',1029,481)
        for i,val in enumerate([factor,filtered.outputs[0],self.bs.outputs[0]]):self.plug(val,pane.inputs[i])
        self.out.location=(1330,480)
        self.plug(pane.outputs[0],self.out.inputs[0])

    def facade(self,kind):
        # 一份潮湿度控制泥水的颜色、局部高光和微高度，不能把三路独立噪声当作三种材料。
        code=self.mat.name.split('#')[-1][:6]
        sign=code in ('244240','E2D2B6','8E4035','803730','457272','346562','974A41','99483C')
        tile=kind=='方砖'
        chip=kind=='水磨石'
        concrete=not (sign or tile or chip)
        for n in list(self.nodes):
            if n.type=='AMBIENT_OCCLUSION':
                n.inputs['Distance'].default_value=.27
                for e in n.outputs[1].links:e.to_node.inputs[0].default_value=.189
            elif n.type=='BUMP':
                n.inputs['Distance'].default_value=.0062 if tile else .005
                n.inputs['Strength'].default_value=.23 if concrete else .13
            elif n.type=='TEX_NOISE' and n.inputs['Scale'].default_value==66:
                n.inputs['Scale'].default_value=48
            elif n.type=='MIX_RGB' and n.blend_type=='ADD' and chip:
                n.inputs[0].default_value=.65
        mask=self.noise(13.5,'毛细渗水',-954,-1486,4,(1,1,.083))
        grains=self.noise(119,'石英颗粒',-955,-1967,2)
        patch=self.noise(4.63,'局部褪色',-952,-2463,4)
        rain=self.mix('MIX',.36,mask,patch,'积水与旧污',-516,-1485)
        occ=self.remap(rain,.294,.506,.735 if concrete else .48,0,'雨线浓淡',-224,-1436)
        base=self.get('Base Color')
        # 让狭窄的立面雨线集中在窗台、压顶等几何交接处，保留完整灰墙。
        contact=next(n.outputs[1] for n in self.nodes if n.type=='AMBIENT_OCCLUSION')
        weight=self.remap(contact,.17,1,1.18,.382 if concrete else .291,'檐下积污',-163,-1830)
        drain=self.op('MULTIPLY',occ,weight,'压顶与窗台冲刷',174,-1291)
        base=self.mix('MULTIPLY',drain,base,(.299,.229,.17,1),'泥水痕',381,697)
        salt=self.mix('MIX',.345,grains,patch,'粉化斑',-242,-2310)
        chips=self.remap(salt,.628,.713,0,.852 if sign else .57,'零星露底',145,-2140)
        color=(.53,.47,.377,1) if sign else (.765,.73,.654,1)
        col=self.mix('MIX',chips,base,color,'石灰析白与涂层剥落',683,681)
        if chip:
            # 浅色粗粒和细暗骨料并置，减少原版等高的白点。
            pits=self.remap(grains,.273,.386,.604,0,'深色骨料',216,-2450)
            col=self.mix('MULTIPLY',pits,col,(.234,.196,.177,1),'水磨面',1008,753)
            # 远看能分开的浅白石屑，按碎石核到表面的距离改变颗粒直径。
            aggregate=self.node('TexVoronoi','粗骨料晶核',-1007,-3016)
            aggregate.feature='F1'
            # 石屑破口用细噪声扭曲晶核，避免近看出现整齐的圆点。
            warp=self.node('VectorMath','碎石棱角',-1356,-2960)
            warp.operation='MULTIPLY_ADD'
            self.plug(grains.node.outputs['Color'],warp.inputs[0])
            self.plug((.029,.029,.029),warp.inputs[1])
            self.plug(self.xyz,warp.inputs[2])
            self.plug(warp.outputs[0],aggregate.inputs['Vector'])
            aggregate.inputs['Scale'].default_value=13.5
            aggregate.distance='MANHATTAN'
            radius=self.remap(patch,.326,.701,.086,.337,'级配粒径',-519,-2981)
            zone=self.op('SUBTRACT',radius,aggregate.outputs['Distance'],'颗粒轮廓',-236,-2992)
            edge=self.remap(zone,-.037,.041,0,.842,'浅色石屑',140,-3030)
            col=self.mix('MIX',edge,col,(.888,.858,.795,1),'水磨石露白',1034,1216)
        if concrete:
            col=self.mix('MULTIPLY',.72,col,(.842,.877,.909,1),'冷灰粉墙',1030,711)
        if sign:
            col=self.mix('MULTIPLY',1,col,(1.137,1.097,1.041,1),'招牌面漆',1017,710)
        if chip:
            col=self.mix('MULTIPLY',1,col,(.934,.98,1.026,1),'老粉墙',1267,745)
        if concrete or sign:
            leak=self.noise(32,'窄雨线',-899,-2978,2,(1,1,.079))
            wet=self.remap(leak,.271,.401,.634,0,'细沟积尘',-491,-2801)
            spots=self.op('MULTIPLY',weight,wet,'交界渗水',-158,-2841)
            col=self.mix('MULTIPLY',spots,col,(.197,.146,.096,1),'窗沿与立缝',1311,1204)
        self.set('Base Color',col)
        pair=(.356,.697) if sign else (.241,.514) if tile else (.426,.712) if chip else (.565,.905)
        rough=self.remap(rain,.332,.659,pair[0],pair[1],'湿润与粉化',427,-821)
        self.set('Roughness',self.remap(self.op('ADD',rough,chips,'露底失光',709,-984),0,1,0,.977,'粗糙度',1008,-852))
        self.set('Specular IOR Level',.465 if tile or sign else .333)
        if tile or sign:
            self.set('Coat Weight',self.remap(chips,0,.602,.23,0,'釉面与面漆',1107,-1422))
            self.set('Coat Roughness',rough)
        height=self.op('SUBTRACT',grains,chips,'孔洞与崩点',490,-2048)
        if chip:height=self.op('ADD',height,edge,'石屑抛磨',795,-2611)
        self.bump(height,.205 if concrete else .139,.00191 if concrete or sign else .00116,'骨料纹理',1016,-1995)

    def metal(self):
        # 氧化区为介质，擦亮的裸金属保留有色镜面。金属度和粗糙度共用同一片磨耗。
        code=self.mat.name.split('#')[-1][:6]
        painted=code in ('467774','385A57','507771','3C6C6E','457272','497175')
        aluminum=code in ('C7BBA8','C5BFB0','89887F','AF9F87','938576','927867','795F4F')
        old=self.get('Base Color')
        pits=self.noise(37,'点蚀',-798,-1612,3)
        brush=self.noise(183,'拉丝与打磨',-796,-2118,2,(.18,.18,1))
        grime=self.mix('MIX',.34,pits,brush,'磨耗',-441,-1649)
        patina=self.remap(grime,.291,.464,.73 if aluminum else .908,0,'氧化斑',-135,-1645)
        self.set('Metallic',self.remap(patina,0,.82,.133 if painted else .836,.48 if painted else .081,'面漆、露铁与氧化层',458,-1545))
        rust=(.37,.304,.232,1) if aluminum else (.176,.081,.037,1)
        pigment=self.mix('MIX',patina,old,rust,'锈蚀与包浆',468,715)
        self.set('Base Color',self.mix('MULTIPLY',1,pigment,(1.598,1.57,1.553,1) if aluminum else (1.148,1.16,1.166,1),'材质反射色',898,710))
        self.set('Roughness',self.mix('MIX',patina,self.get('Roughness'),(.739,)*3+(1,),'失光区',1022,-476))
        self.set('Specular IOR Level',.467)
        if painted:
            self.set('Coat Weight',.221)
            self.set('Coat Roughness',.27)
        self.get('Normal').node.inputs['Distance'].default_value=.00123
        self.bump(brush,.133,.000371,'加工纹路',1107,-1317)
    def cinema(self):
        tile='陶片' in self.mat.name
        iron='铁字' in self.mat.name
        b=self.get('Normal').node
        b.inputs['Distance'].default_value=.005 if iron else .012
        b.inputs['Strength'].default_value=.304
        chip=b.inputs['Height'].links[0].from_node.inputs[2].links[0].from_socket
        # 沿用原壁画按陶片编号生成的色差和剥损位置，缺釉处露出吸光的陶土。
        fleck=self.noise(76,'细砂',-45,-1007,3)
        rough=self.remap(fleck,.293,.693,.22 if tile else .424,.449 if tile else .769,'细小失光斑',321,-946)
        self.set('Roughness',self.mix('MIX',chip,rough,(.818,)*3+(1,),'缺釉处吸光',1002,-609))
        self.set('Specular IOR Level',.416 if tile or iron else .288)
        if tile or iron:
            self.set('Coat Weight',self.remap(chip,0,1,.203,0,'老釉面',1001,-992))
            self.set('Coat Roughness',rough)
            self.plug(self.get('Normal'),self.bs.inputs['Coat Normal'])
        if iron:self.set('Metallic',self.remap(chip,0,1,.06,.633,'铁字漆膜',1385,-1059))
        tone={'#A34539':'#9D5446','#556679':'#5E6B77','#A84F40':'#984B3D'}
        for n in self.nodes:
            if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[1].is_linked:
                for orig,new in tone.items():
                    if self.mat.name.endswith(orig):n.inputs[1].default_value=rgb(new)

    def paint(self):
        code=self.mat.name.split('#')[-1]
        fabric=code in ('C6AE99','CCC2AD','C3B8A9','A7AC9D')
        rubber=code in ('262725','292D2D','2B3134','232526','272731','24232A','1D2021')
        glaze='街线' in self.mat.name
        scuff=self.noise(12.43,'局部磨损',-650,827,3)
        grain=self.noise(315,'微观表层',-650,236,2)
        mask=self.mix('MIX',.346,scuff,grain,'轻微粉化',-151,503)
        tone=self.remap(mask,.312,.711,.798,1.129,'色泽不匀',263,1033)
        self.set('Base Color',self.mix('MULTIPLY',1,self.get('Base Color'),tone,'底色与表面磨损',903,845))
        low,high=(.141,.314) if glaze else (.693,.91) if fabric else (.473,.753) if rubber else (.356,.679)
        self.set('Roughness',self.remap(mask,.334,.672,low,high,'粗糙度变化',653,245))
        self.set('Specular IOR Level',.425 if glaze else .261 if rubber else .367)
        if fabric:self.set('Sheen Weight',.256)
        self.bump(grain,.142,.000194 if glaze else .00049,'釉面与底材细纹',932,-312)

    def train(self):
        if '地胶' in self.mat.name:return
        grit=self.noise(35,'浮尘与油迹',-496,-1020,3,(1.21,1,.39))
        self.set('Coat Roughness',self.remap(grit,.289,.696,.136,.361,'清漆散射',504,-1032))
        self.set('Specular IOR Level',.391)
        if '裙板' in self.mat.name or '外板' in self.mat.name:
            self.set('Coat Weight',.243)
            self.set('Base Color',self.mix('MULTIPLY',1,self.get('Base Color'),(.754,.825,.853,1) if '裙板' in self.mat.name else (.972,.963,.942,1),'车身褪色',572,793))
        for n in list(self.nodes):
            if n.type=='AMBIENT_OCCLUSION':
                for edge in n.outputs[1].links:edge.to_node.inputs[0].default_value=.352

def apply(mats):
    for m in mats:
        kind=m.name.split()[0]
        if kind=='灯':
            if '#FFD795' in m.name:
                # 乳白玻璃罩在边缘处光程更长，漫射出光柔和地向灯座一侧收暗。
                s=Surface(m)
                layer=s.node('LayerWeight','乳白灯罩',-583,556)
                falloff=s.remap(layer.outputs['Facing'],0,1,1.808,.506,'灯罩边缘衰减',-227,578)
                nz=s.node('SeparateXYZ','灯罩朝向',-611,84)
                s.plug(s.geo.outputs['Normal'],nz.inputs[0])
                shade=s.remap(nz.outputs[2],-.78,.27,.453,1,'灯座遮挡',-218,44)
                s.set('Emission Strength',s.op('MULTIPLY',falloff,shade,'钨丝灯透光',383,425))
                s.set('Emission Color',(.998,.675,.319,1))
                s.set('Base Color',(.467,.379,.244,1))
                s.set('Roughness',.354)
            continue
        s=Surface(m)
        if m.name.startswith(('窗玻璃','工人影院 · 钢窗')):s.glass()
        elif m.name.startswith(('造像','螺髻')):s.stone(m.name.startswith('螺髻'))
        elif kind in ('水磨石','雨淋灰浆','方砖'):s.facade(kind)
        elif kind in ('金属','低压线'):s.metal()
        elif kind=='工人影院':s.cinema()
        elif kind=='新村线':s.train()
        elif kind in ('街线','色漆'):s.paint()
        else:raise RuntimeError('未分类材质 '+m.name)
