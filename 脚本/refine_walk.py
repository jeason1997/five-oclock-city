"""检查两桥表面与可行走净空。东楼支撑与原布局牌匾另行核对。"""
import bpy,json
from mathutils import Vector
from pathlib import Path
def verify():
    dg=bpy.context.evaluated_depsgraph_get()
    scene=bpy.context.scene
    checks={}
    for key,x0,y0,y1,w,z in (
        ('冰室与售票廊',-7,-8.813,1.44,.941,7.9),
        ('门诊与桥头',47,-31.24,-14.729,1.023,9)):
        samples=[]
        for j in range(181):
            y=y0+(y1-y0)*j/180
            for x in (x0-w,x0,x0+w):
                hit,p,n,i,o,m=scene.ray_cast(dg,Vector((x,y,z+2.06)),Vector((0,0,-1)),distance=2.175)
                if not hit or abs(p.z-z)>.064:
                    samples.append([x,y,p.z if hit else None,o.name if hit else None])
        checks[key]={'测试净高':2.06,'测试点':543,'异常':samples}
    (Path(__file__).resolve().parents[1]/'过程'/'街面通行核验.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
    print('通行核验',[(k,len(v['异常'])) for k,v in checks.items()],flush=True)
    assert all(not row['异常'] for row in checks.values()),'桥面或净空发生变化，详见街面通行核验.json'
    return checks
