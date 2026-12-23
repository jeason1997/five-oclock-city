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
        # 只取营业厅和南向居室的净空，避让门框、楼板与窗台的结构收边。
        a, b = boxes[obj]
        if home:
            lo = (a[0]+.1, a[1]+.18, a[2]+.12)
            hi = (b[0]-.1, a[1]+4.14, a[2]+2.5)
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

    signs = shops = floors = 0
    for obj in boxes:
        cat = obj.users_collection[0].name
        if obj.name.startswith('牌匾'):
            signs += 1
            signage(obj)
        elif cat == '38 铺面内装':
            shops += 1
            room(obj, False)
        elif cat == '33 住宅内景' and obj.name.endswith('分户'):
            floors += 1
            room(obj, True)
    print(f'已抽查 {signs} 个招牌文字物件、{shops} 个营业厅、{floors} 层住宅。')
    for entry in problems:
        print('请复核', *entry)
    if problems:
        raise RuntimeError(f'{len(problems)} 处几何关系需要复核')
    if not all((signs, shops, floors)):
        raise RuntimeError('未找到全部检查对象')


if __name__ == '__main__':
    import bpy
    check(bpy.context.scene)
