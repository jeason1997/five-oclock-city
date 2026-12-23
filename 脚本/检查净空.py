"""在 Blender 后台检查招牌、临窗住宅及店铺的外来遮挡。保留正常的安装接触。"""
from itertools import product
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def check(scene):
    boxes = {}
    cache = {}
    problems = []

    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        corners = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
        boxes[obj] = tuple(tuple(f(axis) for axis in zip(*corners)) for f in (min, max))

    def nearby(obj, margin):
        lo, hi = boxes[obj]
        for other, (a, b) in boxes.items():
            if other != obj and not any(a[i] > hi[i] + margin or b[i] < lo[i] - margin for i in range(3)):
                yield other

    def tree(obj):
        if obj not in cache:
            points = [obj.matrix_world @ v.co for v in obj.data.vertices]
            cache[obj] = BVHTree.FromPolygons(points, [p.vertices[:] for p in obj.data.polygons])
        return cache[obj]

    def signage(obj):
        normal = (obj.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        corners = [v.co for v in obj.data.vertices if v.co.z >= -.001]
        if not corners:
            return
        rays = [obj.matrix_world @ p + normal * .008 for p in corners[::max(1, len(corners)//180)]]
        touching = set(nearby(obj, 0))
        for other in nearby(obj, 1.5):
            if other.users_collection[0].name == '40 透光玻璃':
                continue
            target = tree(other)
            if other != obj.parent and other in touching and tree(obj).overlap(target):
                problems.append((obj.name, '立体字相交', other.name))
                continue
            blocked = sum(target.ray_cast(p, normal, 1.45)[0] is not None for p in rays)
            if blocked > .025 * len(rays):
                problems.append((obj.name, f'前方遮挡 {blocked/len(rays):.1%}', other.name))

    def room(obj, home):
        # 覆盖营业厅和住宅的整层进深，避让门框、楼板与窗台的结构收边。
        a, b = boxes[obj]
        if home:
            lo = (a[0]+.1, a[1]+.18, a[2]+.12)
            hi = (b[0]-.1, b[1]-.12, a[2]+2.5)
        else:
            lo = (a[0]+.145, a[1]+.19, a[2]+.11)
            hi = (b[0]-.145, b[1]-.19, a[2]+2.43)
        rays = []
        for axis in range(3):
            u, v = (axis+1) % 3, (axis+2) % 3
            direction = Vector([int(axis == k) for k in range(3)])
            for s, t in product((.03, .23, .5, .77, .97), repeat=2):
                p = Vector(lo)
                p[u] += s*(hi[u]-lo[u])
                p[v] += t*(hi[v]-lo[v])
                rays.append((p, direction, hi[axis]-lo[axis]))
        for other in nearby(obj, 0):
            if other.name.startswith('牌匾') or other.name.endswith(' · 可替换橱窗'):
                continue
            if other.users_collection[0].name[:2] in ('30', '33', '38', '40'):
                continue
            target = tree(other)
            if any(target.ray_cast(*r)[0] is not None for r in rays):
                problems.append((obj.name, '室内净空', other.name))

    # 从成品玻璃网格反查外墙，能同时发现实墙、暗色占位片和内衬挡住窗洞的情况。
    # 只测窗框到内墙皮这段路径，屋内的窗帘保持原有开合状态。
    panes = []
    for obj in boxes:
        if obj.users_collection[0].name != '40 透光玻璃':
            continue
        for face in obj.data.polygons:
            points = [obj.matrix_world @ obj.data.vertices[i].co for i in face.vertices]
            a, b = [Vector(tuple(f(s) for s in zip(*points))) for f in (min, max)]
            axis = 0 if b.x-a.x < .002 else 1 if b.y-a.y < .002 else None
            if axis is not None and b.z-a.z > .65:
                panes.append((axis, (a+b)*.5, b-a))

    counts = [0, 0, 0, 0]
    def windows(obj, home):
        a, b = boxes[obj]
        if home:
            # 外窗物件的界限包含侧窗台挑出的 20.4 厘米，南侧墙身在原建筑上。
            x0,x1,y0,y1 = a[0]+.204,b[0]-.204,a[1]-.16,b[1]-.204
            if obj.name.startswith('西岸宿舍南翼 '):
                y1=b[1]
        else:
            x0,x1,y0,y1 = a[0]-.2,b[0]+.2,a[1],b[1]
        solids = [other for other in nearby(obj,.42)
                  if other.users_collection[0].name != '40 透光玻璃']
        solids.append(obj)
        sides = [0]*4
        for axis, p, size in panes:
            if not (a[2] < p.z < b[2] and x0 < p.x < x1 and y0 < p.y < y1):
                continue
            # 商业单测山墙的新增橱窗。正门有多扇推拉门，另做室内净空检查。
            if not home and axis:
                continue
            distances = (p.x-x0,x1-p.x,p.y-y0,y1-p.y)
            face = min(range(4),key=distances.__getitem__)
            if distances[face] > .125 or face//2 != axis:
                continue
            sides[face] += 1
            direction = Vector((1,0,0) if not axis else (0,1,0))
            if face%2:
                direction.negate()
            cross = 1-axis
            rays = []
            for s,t in product((-.32,-.13,.13,.32),(.38,.61)):
                pt = p-direction*(.26+distances[face])
                pt[cross] += size[cross]*s
                pt.z += size.z*(t-.5)
                rays.append((pt,direction,.424 if home else .54))
            for other in solids:
                lo,hi=boxes[other]
                if (lo[2]>p.z+.3 or hi[2]<p.z-.3 or lo[axis]>p[axis]+.4 or hi[axis]<p[axis]-.4 or
                    lo[cross]>p[cross]+size[cross]*.5 or hi[cross]<p[cross]-size[cross]*.5):
                    continue
                target = tree(other)
                if sum(target.ray_cast(*r)[0] is not None for r in rays) >= 6:
                    problems.append((obj.name,'西东南北'[face]+'窗遮挡',other.name,tuple(round(v,2) for v in p)))
        if home:
            if not all(sides[:3]) or (not sides[3] and not obj.name.startswith('西岸宿舍南翼 ')):
                problems.append((obj.name,'缺少开窗方向',sides))
            counts[0]+=sides[2]
            counts[1]+=sum(sides[:2])
            counts[2]+=sides[3]
        else:
            counts[3]+=sum(sides)

    signs = shops = floors = 0
    for obj in boxes:
        cat = obj.users_collection[0].name
        if obj.name.startswith('牌匾'):
            signs += 1
            signage(obj)
        elif cat == '38 铺面内装':
            shops += 1
            room(obj, False)
            windows(obj, False)
        elif cat == '33 住宅内景' and obj.name.endswith('层外窗'):
            windows(obj, True)
        elif cat == '33 住宅内景' and obj.name.endswith('分户'):
            floors += 1
            room(obj, True)
    print(f'已抽查 {signs} 个招牌文字物件、{shops} 个营业厅、{floors} 层住宅。')
    print('已核对住宅南窗 %s 扇、侧窗 %s 扇、北窗 %s 扇、店铺侧窗 %s 扇。'%tuple(counts))
    if not all(counts) or counts[3]<5:
        problems.append(('未找到全部窗组',counts))
    for entry in problems:
        print('请复核', *entry)
    if problems:
        raise RuntimeError(f'{len(problems)} 处几何关系需要复核')
    if not all((signs, shops, floors)):
        raise RuntimeError('未找到全部检查对象')


if __name__ == '__main__':
    import bpy
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import 检查交通
    check(bpy.context.scene)
    检查交通.check(bpy.context.scene)
