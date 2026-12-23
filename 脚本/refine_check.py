"""复核东楼节点。对实际求值后的三角面做空间相交检查。"""
import bpy,json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as T
from refine_brace import CAT,ORIGIN
import numpy as np

cache=Path(__file__).resolve().parents[1]/'过程'
def inspect(street=False):
    sc=bpy.context.scene
    dg=bpy.context.evaluated_depsgraph_get()
    low=(-35.7,-28.62,33.2);high=(-22.7,-13.157,54.76)
    data={}
    def bounds(ps):
        return [(min(a),max(a)) for a in zip(*ps)]
    def overlap(a,b):
        return all(u<=j and v>=i for (u,v),(i,j) in zip(a,b))
    region=list(zip(low,high))
    for ob in sc.objects:
        if ob.type!='MESH' or ob.hide_render:continue
        geo=ob.evaluated_get(dg)
        bb=bounds([geo.matrix_world@V(p) for p in geo.bound_box])
        if not overlap(bb,region):continue
        me=geo.data
        ps=np.empty((len(me.vertices),3),dtype='f')
        me.vertices.foreach_get('co',ps.ravel())
        matrix=np.asarray(geo.matrix_world,dtype='f')
        ps=ps@matrix[:3,:3].T+matrix[:3,3]
        tris=np.empty((len(me.loop_triangles),3),dtype='i')
        me.loop_triangles.foreach_get('vertices',tris.ravel())
        pts=ps[tris]
        tris=tris[((pts.max(1)>=low)&(pts.min(1)<=high)).all(1)]
        if not len(tris):continue
        data[ob.name]=(bb,T.FromPolygons(ps.tolist(),tris.tolist(),all_triangles=True),ps,tris)
    def compare(aa,bb):
        hits={}
        for a in aa:
            ab,at,ap,af=data[a]
            for b in bb:
                if a==b:continue
                region2,bt,_,_=data[b]
                if not overlap(ab,region2):continue
                h=at.overlap(bt)
                if h:
                    pp=ap[af[[i for i,_ in h]]].reshape((-1,3))
                    hits[a+' / '+b]=[len(h),np.round(pp.min(0).astype(float),4).tolist(),np.round(pp.max(0).astype(float),4).tolist()]
        return hits
    def tests(key):return [n for n in data if key in n]
    support=[n for n in data if n.startswith('挑梁 · ') and '公寓挑板' not in n]
    local=[n for n in data if not n.startswith('挑梁 · ') and n!=ORIGIN]
    comp=[n for n in local if sc.objects[n].get('移位')]
    block=[n for n in local if n.startswith(('正街东楼','圆窗楼','雨披 ·','冷凝机','西街 · 东楼','西梯 ·','梨木窗','铸铁排水立管'))]
    report={'检查对象数':len(data),'两梁及支座与外部构件':compare(support,local+[ORIGIN]),
            '上方公寓与东楼':compare([ORIGIN]+tests('挑梁 · 公寓挑板'),block),
            '移位冷凝机与周边':compare(comp,local)}
    for s in ('东','西'):
        base=tests('挑梁 · '+s+'下座')
        shaft=tests('挑梁 · '+s+'工字钢')
        if base and shaft:
            def points(names):return np.concatenate([data[n][2] for n in names])
            wall=points(base)
            steel=points(shaft)
            report[s+'侧斜梁']={'墙面Y':-16.,'墙座后缘Y':round(float(wall[:,1].max()),5),
                           '钢梁至墙面最小水平退距':round(-16.-float(steel[:,1].max()),4),
                           '下翼缘最低标高':round(float(steel[:,2].min()),4)}
    if support:
        # BVH 将贴合面也报告为接触。保留原始配对，仅对落在墙面以里或打到窗、雨披的情况报错。
        hits=report['两梁及支座与外部构件']
        errors=[k for k,(_,lo,hi) in hits.items() if '下座' not in k or hi[1]>-15.99999
                or k.split(' / ')[1] not in ('正街东楼 · 南窗带 1层起','正街东楼 · 东窗带 1层起')]
        errors+=list(report['上方公寓与东楼'])
        errors+=[k for k,(_,lo,hi) in report['移位冷凝机与周边'].items()
                 if not k.endswith(' / 正街东楼 · 南窗带 1层起') or hi[1]>-15.96]
        report['非预期相交']=errors
        report['判据']='两处背板允许接触外墙面。冷凝机管头和墙套可埋入实墙最多40毫米。保留三角面接触对、涉及三角面的外包范围供核对。'
        assert len(comp)==1 and len(support)>20
        assert all(report[s+'侧斜梁']['墙座后缘Y']==-16.0 for s in ('东','西'))
        assert not errors,errors
    dst=cache/(('桥街挑梁节点复核.json' if street else '挑梁节点复核.json') if support else '旧梁相交.json')
    dst.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print('挑梁复核',str(report)[:1350],flush=True)
    return report
