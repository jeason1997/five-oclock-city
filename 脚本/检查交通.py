"""按成品车辆和站房的包围盒查找玻璃，检查玻璃两侧是否还有不透明的整面墙。"""
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _kind(obj):
    group = obj.users_collection[0].name
    name = obj.name
    if group == '04 穿楼地铁':
        if '通窗车身' in name:
            return '列车'
        if name.startswith('新村站 · 承台'):
            return '地铁站'
    if group == '19 南站客运场':
        if '路 · 南站始发' in name:
            return '始发客车'
        if name.startswith('转角调度舱'):
            return '调度舱'
        if name.startswith('客运南站 · ') and '屋面' not in name:
            return '南站大厅'
    if group == '27 下城公交与坡道' and name.startswith('老式公交车'):
        return '下城公交'


def check(scene):
    """在完整工程中运行，公交数量及站房增层均随工程自动更新。"""
    bounds, hosts, panes, trees = {}, {}, [], {}
    failures, totals = [], Counter()
    for obj in scene.objects:
        if obj.type != 'MESH' or not obj.users_collection:
            continue
        if obj.users_collection[0].name == '40 透光玻璃':
            for face in obj.data.polygons:
                pts = [obj.matrix_world @ obj.data.vertices[v].co for v in face.vertices]
                if len(pts) == 4:
                    panes.append((sum(pts, Vector())*.25, pts))
            continue
        corners = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
        bounds[obj] = tuple(tuple(f(a) for a in zip(*corners)) for f in (min, max))
        kind = _kind(obj)
        if kind:
            hosts[obj] = kind

    def tree(obj):
        if obj not in trees:
            verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
            trees[obj] = BVHTree.FromPolygons(verts, [p.vertices[:] for p in obj.data.polygons])
        return trees[obj]

    for obj, kind in hosts.items():
        a, b = bounds[obj]
        nearby = [other for other, (lo,hi) in bounds.items()
                  if all(lo[i] < b[i]+.31 and hi[i] > a[i]-.31 for i in range(3))]
        axes = set()
        count = 0
        for center, pts in panes:
            if not all(a[i]-.025 < center[i] < b[i]+.025 for i in range(3)):
                continue
            normal = (pts[1]-pts[0]).cross(pts[2]-pts[0]).normalized()
            if abs(normal.z) > .02:
                continue
            count += 1
            axes.add(int(abs(normal.y)>abs(normal.x)))
            # 错开横梃与中梃，玻璃正反各检查 18 cm。只报大面积封堵，允许雨刮和扶手。
            rays = [(center.lerp(v,ratio)-normal*.18,normal,.36)
                    for v in pts for ratio in (.266,.46,.724)]
            for other in nearby:
                lo,hi = bounds[other]
                if any(not lo[i]-.19 < center[i] < hi[i]+.19
                       for i in range(3) if abs(normal[i])>.999):
                    continue
                if center.z < lo[2]-.5 or center.z > hi[2]+.5:
                    continue
                mesh = tree(other)
                if sum(mesh.ray_cast(*ray)[0] is not None for ray in rays) >= 9:
                    failures.append((obj.name, '窗洞阻挡', other.name, tuple(round(x,2) for x in center)))
        totals[kind] += count
        if not count or len(axes)<2:
            failures.append((obj.name,'缺少正面或侧面玻璃',count))
        if kind in ('列车','始发客车','下城公交'):
            # 动态判断客室长轴。横贯中间座区的视线可以发现实心车体和贯穿通道的隔板。
            along = int((b[1]-a[1])>(b[0]-a[0]))
            direction = Vector((0,1,0) if along else (1,0,0))
            start = (Vector(a)+Vector(b))*.5
            start[along] = a[along]+(b[along]-a[along])*.2
            start.z += .16 if kind=='列车' else .45
            length = (b[along]-a[along])*.6
            for other in nearby:
                if tree(other).ray_cast(start,direction,length)[0] is not None:
                    failures.append((obj.name,'中间走道阻挡',other.name))
    for kind in ('列车','地铁站','始发客车','南站大厅','调度舱','下城公交'):
        if not totals[kind]:
            failures.append((kind,'未找到实窗'))
    print('已核对交通窗共',sum(totals.values()),'面。',dict(totals))
    for problem in failures:
        print('请复核', *problem)
    if failures:
        raise RuntimeError(f'{len(failures)} 处交通空间需要复核')
    return dict(totals)


if __name__ == '__main__':
    import bpy
    check(bpy.context.scene)
