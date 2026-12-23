"""把第八版外围建筑原位附加为本地集合。只读载入；旧相机、旧的核心区及内装不参加。"""
import bpy
from pathlib import Path
from mathutils import Vector
from finekit import coll

def keep(cat,o):
    s=cat[:2]
    name=o.name
    if o.type!='MESH':return False
    if cat=='33 住宅内景':
        return '外窗' in name and not name.startswith(('夹角宿舍','车间宿舍','老剧场后街','邮工宿舍','东站上盖','站下街坊'))
    if s in ('01','02','03','04','05','08','26','38','40','41','46'):return False
    if s=='10':
        return not name.startswith(('戏院门厅','佛前桥','医院南门','西梯','南梯','病房至门诊','棚架','冰室后院','三角地至','儿童商场后街','影院后廊','铁路维护天桥','上街梯 -32'))
    if s=='09' and not ('五金' in name or '照相馆' in name or '電器' in name):return False
    if s=='17' and name.startswith(('佛座与小卖部','南华戏院','霓虹转角','三角地','影院外街','医院雨篷','病房之上','楼顶立体广告','楼顶加层 22','楼顶加层 47','楼顶加层 13.6','楼顶加层 -31.8','牌匾 · 住','牌匾 · 急诊','牌匾 · 交电','牌匾 · 五金批发','牌匾 · 南華','牌匾 · 门 诊','牌匾 · 邮电局','牌匾 · 录像厅','牌匾 · 莲花','牌匾 · 蓮花','牌匾 · 茶室')):return False
    if s=='18' and name.startswith(('工人新村 · 三角地','邮工宿舍','电讯主楼')):return False
    if s=='21' and name.startswith('正街东楼'):return False
    if s=='24' and name.startswith(('正街东楼','架空外廊 -32')):return False
    if s in ('30','43','44') and any(v in name for v in ('夹角宿舍','东站上盖','站下街坊','老剧场后街','五金批发','工人新村 · 三角地','车间宿舍','悬挑放映室','人民医院','儿童商场','美都冰室','金城快餐','南華戲院','人民理发店','丹凤小食','蓮花浴室','茶室','配镜','电讯主楼')):return False
    if s=='45' and name.count(' · ')>1 and not any(k in name for k in ('外墙','屋顶','屋面')):return False
    return True

def build():
    src=Path(__file__).resolve().parents[1]/'五点钟_街区布局.blend'
    cache=src.parent/'过程'/'外围原位引用.blend'
    if cache.exists() and cache.stat().st_mtime>max(src.stat().st_mtime,Path(__file__).stat().st_mtime):
        with bpy.data.libraries.load(str(cache),link=False) as (a,b):
            b.collections=[c for c in a.collections if c.startswith('90')]
        bpy.context.scene.collection.children.link(b.collections[0])
        return
    with bpy.data.libraries.load(str(src),link=False) as (a,b):
        b.collections=[c for c in a.collections if c[:2] not in ('00','01','02','03','04','05','26','38','40','41','46')]
    layer=coll('90 · 第八版外围建筑｜原位遮挡参照')
    count=0
    for col in b.collections:
        if col is None:continue
        for ob in list(col.objects):
            if not keep(col.name,ob):continue
            if ob.parent and not keep(col.name,ob.parent):continue
            if not len(ob.data.vertices):continue
            if not col.name.startswith('20') and max(p[2] for p in ob.bound_box)+ob.location.z<-.3:continue
            ob['定位分组']=col.name
            ob.name='参照 · '+ob.name
            layer.objects.link(ob)
            count+=1
    bpy.data.batch_remove(ids=[c for c in b.collections if c])
    bpy.data.orphans_purge(do_recursive=True)
    # 远处草模只提供漫反射、轮廓和自然遮挡。避免原示意色里的高亮窗成为额外强灯。
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        s=m.node_tree.nodes.get('Principled BSDF')
        if not s:continue
        c=list(m.diffuse_color)
        y=sum(c[:3])/3
        c=[(c[i]*.49+y*.51)*(.86,.93,1.0)[i] for i in range(3)]+[1.]
        s.inputs['Base Color'].default_value=c
        s.inputs['Emission Strength'].default_value=min(.115,s.inputs['Emission Strength'].default_value)
        m.diffuse_color=c
    bpy.data.libraries.write(str(cache),{layer},compress=True)
    print('外围原位建筑',count,flush=True)
