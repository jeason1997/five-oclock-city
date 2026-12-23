"""只读核对原布局中牌匾的父级，复原曾被负高程筛选截断的父子关系。"""
import bpy,json
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
prefix='参照 · '
cache=root/'过程'
def world(o):
    if o.parent:return world(o.parent)@o.matrix_parent_inverse@o.matrix_basis
    return o.matrix_basis.copy()
def read_layout():
    # 读局部变换时沿父链计算。未加入场景的对象不能直接取依赖图中的世界矩阵。
    sc=bpy.context.scene
    local={o.name[len(prefix):]:o for o in sc.objects if o.name.startswith(prefix)}
    with bpy.data.libraries.load(str(root/'五点钟_街区布局.blend'),link=False) as (a,b):
        names=[n for n in a.objects if n in local]
        b.objects=names.copy()
    rows={};count=0;total=0;parents={}
    for name,src in zip(names,b.objects):
        obj=local[name]
        if not src or len(src.data.vertices)!=len(obj.data.vertices):continue
        total+=1
        if name.startswith('牌匾 · '):count+=1
        m=world(src)
        if max(abs(v) for row in (m-obj.matrix_world) for v in row)<.0002:continue
        assert src.parent and not obj.parent and src.parent.type=='MESH',name
        assert max(abs(v) for row in (src.matrix_basis-obj.matrix_basis) for v in row)<.0002,name
        parents[src.parent.name]=src.parent
        rows[obj.name]={'父级':src.parent.name,'原布局':[list(row) for row in m],'复原前':list(obj.matrix_world.translation)}
        obj.parent=src.parent
        obj.matrix_parent_inverse=src.matrix_parent_inverse.copy()
    if parents:
        col=bpy.data.collections.new('90B · 原布局下街招牌的宿主')
        sc.collection.children.link(col)
        for parent in parents.values():
            col.objects.link(parent)
            for m in parent.data.materials:
                if m and m.use_nodes:
                    bs=m.node_tree.nodes.get('Principled BSDF')
                    if bs:bs.inputs['Emission Strength'].default_value=min(.115,bs.inputs['Emission Strength'].default_value)
            assert parent.parent is None
    bpy.data.batch_remove(ids=[o for o in b.objects if o and o not in parents.values()])
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.view_layer.update()
    report={'核对对象':total,'核对招牌':count,'恢复父级数':len(parents),'复原对象':rows}
    (cache/'下街归位.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('外围核对',total,'牌匾',count,'调整',len(rows),'父级数',len(parents),flush=True)
    assert total==len(local) and count==sum(k.startswith('牌匾 · ') for k in local)
    return verify()
def verify():
    sc=bpy.context.scene
    data=json.loads((cache/'下街归位.json').read_text(encoding='utf8'))
    for name,q in data['复原对象'].items():
        obj=sc.objects[name]
        assert obj.parent and obj.parent.name==q['父级']
        assert max(abs(i) for row in (obj.matrix_world-Matrix(q['原布局'])) for i in row)<.0002,name
    return set(data['复原对象'])
if __name__=='__main__':read_layout()
