"""主视线复核。沿原来的供电走向放样线束，补建进线管、槽钢、钢担与联箱。"""
import bpy
from finekit import *
from mathutils import Vector as V
from math import pi,cos,sin,tau
import numpy as np
from fine_street import Face,alu,steel,dark
from fine_craft import servicebox
from fine_poles import coil,stud,line_spline
Z=V((0,0,1))
rubber='#1D2021'
case='#807C70+m'
hot='#76513B+m'
cat='11 · 架空线与支承'

def relocate(prefix,L,R,shift_a,shift_b,g,drop):
    """只改电杆与线缆；固定接线处和底座，按每层横担单独修正导线垂度。"""
    ends={}
    for side,delta,p in [('西杆',shift_a,L),('东杆',shift_b,R)]:
        x,y,z,h=p
        dx,dy,dz=delta
        for ob in [ob for ob in bpy.context.scene.objects if ob.name.startswith(prefix+' · '+side)]:
            ob.location.x+=dx
            ob.location.y+=dy
            if not dz:continue
            # 保留原装压板起伏、端子尺寸和柱脚。只在中间净杆升降。
            a=np.empty(len(ob.data.vertices)*3,'f')
            ob.data.vertices.foreach_get('co',a)
            t=a[2::3]+ob.location.z
            a[2::3]+=dz*np.clip((t-z-.42)/(h-z-4.07),0.,1.)
            ob.data.vertices.foreach_set('co',a);ob.data.update()
        ends[side]=V((x+dx,y+dy,h+dz))
    obj=bpy.data.objects[prefix+' · 线跨']
    me=obj.data
    q=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get('co',q)
    # 同一跨六根独立线，每根 55 个圆环，端面共用圆环顶点。
    step=len(me.vertices)//6
    assert step%55==0 and step*6==len(me.vertices)
    A,B=V(shift_a),V(shift_b)
    for i in range(6):
        a=q.reshape(-1,3)[i*step:(i+1)*step]
        rings=a.reshape(55,-1,3)
        mid=rings.mean(axis=1,keepdims=True)
        rings[:]=mid+(rings-mid)*(g if i%2==0 else g*.888)
        for j in range(55):
            t=j/54
            rings[j]+=np.array(A.lerp(B,t)-Z*(4*drop*t*(1-t)))
    me.vertices.foreach_set('co',q);me.update()
    group(cat,prefix+' · 托架配电回路')
    for key,p in ends.items():
        s=-1 if key=='西杆' else 1
        if prefix=='三角地高线' and s==1:continue
        # 一侧扁钢担、引线抱箍、耐张线环与架空入户线的回水弯。
        for d in [1.16,1.55]:
            beam(p-Z*d,p+V((s*.582,0,-d)),.035,steel,18)
            for j in range(3):
                u=p+V((s*(.216+j*.155),0,-d))
                beam(u,u+Z*.134,.014,dark,16)
                for az in [.061,.079,.113]:beam(u+Z*az,u+Z*(az+.014),.045,'#E6DECB',24)
                line_spline([u+Z*.097,u+V((s*.116,-.117,.087)),u+V((s*.125,-.142,-.235-j*.049)),u+V((s*.077,-.123,-.377-j*.048)),p+V((s*.233,-.079,-1.701-j*.018)),p+V((s*.156,-.047,-1.684-j*.091)),p+V((s*.143,-.087,-1.745))],.0107,rubber,12)
            beam(p-Z*(d+.24),p+V((s*.37,0,-d)),.021,steel,14)
        for dx in (-.118,.118):
            beam(p+V((dx,.021,-2.417)),p+V((dx,.021,-3.672)),.014,case)
    return ends

def build():
    relocate('急诊配电',(41.25,-21.46,0,13.61),(52.9,-22.96,0,14.173),(.07,.27,-.473),(-.46,.31,-.15),1.841,-.221)
    relocate('三角地高线',(-16.975,-15.33,19.845,25.381),(6.91,-12.34,0,25.94),(-1.65,0,1.674),(0,0,0),1.789,1.053)
    relocate('三角地低线',(-14.96,-16.83,0,16.74),(6.905,-16.88,0,16.91),(-.068,0,-1.114),(-.254,.155,-.612),1.982,.113)
    group(cat,'屋面进线 · 槽钢支角与套管')
    for x,y,z in [(-18.625,-15.33,19.845)]:
        box((x,y,z+.061),(.556,.552,.124),'#9E9386+s',.019)
        for i in (-1,1):
            bar((x+i*.549,y-.38,z+.056),(x,y,z+.959),.047,.069,steel)
            box((x+i*.549,y-.38,z+.038),(.17,.18,.08),dark,.006)
            stud(V((x+i*.549,y-.38,z+.072)),Z,.027,.026)
    group(cat,'医院入线 · 表箱与滴水弯')
    f=Face(47,-13.5)
    for s in [-1,1]:
        u=s*4.971
        servicebox(f,u,11.765)
        for j in range(2):
            pt=V(f.p(u+s*(.13+j*.054),.12,12.216))
            end=V((41.32 if s==-1 else 52.44,-21.19 if s==-1 else -22.65,12.89 if s==-1 else 13.73))
            path=[pt,pt+Z*.254,pt+V((0,-.112,.225)),pt+V((0,-.327,-.047))]
            path+=[path[-1].lerp(end,t/29)-Z*(4*(.54+.1*j)*t/29*(1-t/29)) for t in range(1,30)]
            tube(path,.0138,rubber,12)
            f.rod(u+j*.049,.081,9.12,u+j*.049,.081,11.354,.018,alu)
        for i in range(3):f.b(u+.011,.054,9.143+i*.88,.179,.091,.045,steel,.004)
