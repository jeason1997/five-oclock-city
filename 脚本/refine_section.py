"""按两次梁轴方向从求值网格切出西梁纵剖。用相同的 Y、Z 比例对照外墙基准。"""
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
cache=root/'过程'
def section(after,offset=.00763):
    sc=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    shapes=[]
    for ob in sc.objects:
        if ob.type!='MESH':continue
        if ob.name.startswith(('正街东楼 · 南窗带','正街东楼 · 楼板及内墙','雨披 · 波纹卷边','冷凝机 · 斜托架')):
            order=0
        elif not after and ob.name.startswith('参照 · 工会 · 青工公寓'):
            order=1
        elif after and ob.name.startswith('挑梁 · 西'):
            order=2
        else:continue
        if offset>.02 and '西下座' not in ob.name:continue
        obj=ob.evaluated_get(dg)
        bounds=zip(*(obj.matrix_world@Vector(v) for v in obj.bound_box))
        if any(max(t)<a or min(t)>b for t,a,b in zip(bounds,(-30.22,-19,33),(-28.65,-13,38))):continue
        me=obj.data
        mat=np.array(obj.matrix_world)
        pts=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get('co',pts.ravel())
        pts=pts@mat[:3,:3].T+mat[:3,3]
        tri=np.empty((len(me.loop_triangles),3),dtype='i')
        me.loop_triangles.foreach_get('vertices',tri.ravel())
        # 主剖面切过腹板，加剖相邻的侧耳板。
        x,y,z=pts.T
        plane=x+29.89-offset-(y+16.72)*.45/7.48 if after else x+29.-offset
        cross=(plane[tri].min(1)<0)&(plane[tri].max(1)>0)
        good=(z[tri].min(1)<37.8)&(z[tri].max(1)>33.9)&(y[tri].max(1)>-18.97)&(y[tri].min(1)<-13.54)
        if order or '楼板' in ob.name or '南窗带' in ob.name:good=np.ones_like(good)
        if order==1:
            idx=set(np.nonzero((z<35.55)&(y>-15.2)&(abs(x+29)<.663))[0])
            mask=np.isin(tri,list(idx)).any(axis=1)
            ids=np.unique(tri[mask])
            assert len(ids)==10
            good=np.isin(tri,ids).all(axis=1)
        adj=defaultdict(set)
        for f in tri[cross&good]:
            line=[]
            for i,j in zip(f,[f[1],f[2],f[0]]):
                a=plane[i];b=plane[j]
                if (a<0)==(b<0):continue
                q=pts[i]+(pts[j]-pts[i])*(a/(a-b))
                line.append((round(335+float(q[1]+16)*147,3),round(310-float(q[2]-35.43)*147,3)))
            if len(line)!=2 or line[0]==line[1]:continue
            a,b=line;adj[a].add(b);adj[b].add(a)
        if order==1:
            # 原斜撑是凸五棱柱。同一条边两侧的独立面存有微小浮点差，取本杆的截点凸包闭合。
            keys=sorted(adj)
            def chain(seq):
                res=[]
                for x0,y0 in seq:
                    while len(res)>1:
                        x1,y1=res[-2];x2,y2=res[-1]
                        if (x2-x1)*(y0-y1)-(x0-x1)*(y2-y1)>0:break
                        res.pop()
                    res.append((x0,y0))
                return res[:-1]
            d='M'+' '.join('%.2f,%.2f'%q for q in (chain(keys)+chain(keys[::-1])))+'Z'
            shapes.append((1,f'<path d="{d}" fill="#d46946" stroke="#ac3d1d" stroke-width="1.5"/>'))
            continue
        while adj:
            p=next((k for k in adj if len(adj[k])==1),next(iter(adj)))
            route=[p]
            while p in adj:
                q=adj[p].pop();adj[q].discard(p)
                if not adj[p]:del adj[p]
                if not adj[q]:del adj[q]
                route.append(q);p=q
                if p==route[0]:break
            d='M'+' '.join('%.2f,%.2f'%j for j in route)
            col=['#b4c0bf','#d46946','#227367'][order] if route[0]==route[-1] else 'none'
            stroke=['#778786','#ac3d1d','#104d45'][order]
            shapes.append((order,f'<path d="{d}" fill="{col}" stroke="{stroke}" stroke-width=".96" />'))
    shape=''.join(s for _,s in sorted(shapes))
    if offset>.02:return shape
    if after:shape=section(True,.07763)+section(True,.04583)+shape
    tint='#19695d' if after else '#a54427'
    title='修后　钢梁经墙座落在窗间墙' if after else '修前　五棱斜撑穿过窗带和楼板'
    note='背板后缘与外墙齐平' if after else '梁端中心越过外墙 1.48 m'
    return f"""<svg viewBox="0 0 680 526" width="680" height="526">
    <defs><clipPath id="cut{int(after)}"><rect x="16" y="70" width="648" height="376"/></clipPath></defs>
    <rect width="680" height="526" rx="8" fill="#faf9f6"/>
    <text x="25" y="44" font-size="23" fill="{tint}" font-weight="bold">{title}</text>
    <g clip-path="url(#cut{int(after)})">
    <rect x="16" y="70" width="648" height="376" fill="#edf2f1"/>
    <rect x="335" y="70" width="329" height="376" fill="#f2eee6"/>
    <g fill-opacity=".77">{shape}</g>
    <line x1="335" y1="70" x2="335" y2="448" stroke="#2b3736" stroke-width="1.45" stroke-dasharray="7 4"/>
    <g font-size="17" fill="#47534e"><text x="190" y="98">室外</text><text x="404" y="104">室内</text>
    <text x="567" y="278">楼板</text></g></g>
    <text x="335" y="472" font-size="15" fill="#465451" text-anchor="middle">外墙基准</text>
    <text x="335" y="504" font-size="20" fill="{tint}" font-weight="bold" text-anchor="middle">{note}</text></svg>"""
base=section(False)
bpy.ops.wm.open_mainfile(filepath=str(cache/'五点钟_核心区精修_灰青午后.blend'),load_ui=False,use_scripts=False)
after=section(True)
doc=f"""<!doctype html><html lang="zh"><meta charset="UTF-8">
<style>body{{margin:0;padding:18px;background:#203435;color:#f5f6ee;font-family:'Microsoft YaHei',sans-serif}}
main{{display:flex;gap:14px}}header{{font-size:24px;padding:2px 4px 16px}}span{{font-size:16px;float:right;color:#d2dcd9;line-height:32px}}</style>
<header>正街东楼　/　西斜撑纵剖<span>Blender 网格实切　·　沿各版梁轴纵剖，修后叠加相邻耳板剖面　·　同一比例</span></header>
<main>{base}{after}</main></html>"""
(cache/'西斜撑剖面.html').write_text(doc,encoding='utf8')
