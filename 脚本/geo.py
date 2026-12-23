"""统一色块几何接口。以可移动的建筑构件为单位合并网格，中文招牌转为本地网格。"""
import bpy, math, os
from math import cos,sin,pi,tau
from mathutils import Vector
from pathlib import Path

def linear(c):
    raw=bytes.fromhex(c.lstrip('#'))
    return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in raw)+(1.0,)

class Geometry:
    def __init__(self):
        self.mats={}; self.parts={}; self.collections={}; self.offset=(0,0,0)
        self.lamps=[]
        self.panes=[]
        self.stores={}; self.shop_info={}; self.signs=[];self.roots={}; self.meshcount=0
        font=Path(os.environ.get('WINDIR','.'))/'Fonts'/'simhei.ttf'
        if not font.is_file(): font=Path(os.environ.get('WINDIR','.'))/'Fonts'/'msyh.ttc'
        self.font=bpy.data.fonts.load(str(font))
    def group(self,cat,name):
        k=(cat,name)
        self.cur=k
        self.verts,self.faces,self.indices,self.matter,self.smooth=self.parts.setdefault(k,([],[],[],{},[]))
    def shop_shell(self,name,x,y,z,w,d,h,c,side=-1):
        # 首层净空与临街框架分组，记录全局坐标给店铺内装。
        t=.19
        opening=min(h-.22,2.78)
        self.box((x,y,z+.045),(w,d,.09),c)
        top=3.05 if h>=6.55 else h
        self.box((x,y,z+(top+opening)/2),(w,d,top-opening),c)
        from store_rooms import CORNER_WINDOWS,SHOP_FLOOR,wall_strips
        window=CORNER_WINDOWS.get(name)
        for s in [-1,1]:
            cut=window if window and window[0]==s else None
            for a,b,low,high in wall_strips(cut,d,-SHOP_FLOOR,opening-SHOP_FLOOR):
                self.box((x+s*(w-t)/2,y+side*(d-a-b)/2,z+SHOP_FLOOR+(low+high)/2),
                         (t,b-a,high-low),c)
        self.box((x,y-side*(d-t)/2,z+opening/2),(w-2*t,t,opening),c)
        self.group('30 可拆店面',f'橱窗 {len(self.stores)+1:02} · {name}')
        ox,oy,oz=self.offset
        self.shop_info[self.cur]=(name,x+ox,y+oy,z+oz,w,d,h,c,side)
        self.stores[self.cur]=(w-2*t,d-t,opening-.09)
        self.box((x,y+side*(d/2-.09),z+.18),(w-2*t,.14,.3),c)
    def glaze(self,points):
        """单层老窗玻璃，单独收集，保证外墙和房间先于玻璃绘制。"""
        self.panes.append([tuple(a+b for a,b in zip(p,self.offset)) for p in points])

    def lamp(self,center,low,high,watts,warm=True,radius=.21):
        """记录灯具位置和所属房间的净空，供离线渲染和网页共用。"""
        def world(p):
            return [round(float(v+s),4) for v,s in zip(p,self.offset)]
        ends=list(zip(low,high))
        self.lamps.append((world(center),world(map(min,ends)),world(map(max,ends)),
                           watts,warm,radius,self.cur[1]))

    def mat(self,color):
        if color not in self.mats:
            c,_,power=color.partition('*')
            m=bpy.data.materials.new(('灯光 ' if power else '色块 ')+color)
            m.diffuse_color=linear(c)
            m.use_nodes=True
            sh=m.node_tree.nodes.get('Principled BSDF')
            sh.inputs['Base Color'].default_value=m.diffuse_color
            sh.inputs['Roughness'].default_value=.78
            sh.inputs['Specular IOR Level'].default_value=.17
            if power:
                sh.inputs['Emission Color'].default_value=m.diffuse_color
                sh.inputs['Emission Strength'].default_value=float(power)
            self.mats[color]=m
        return self.mats[color]
    def face3(self,verts,faces,color,smooth=False):
        idx=self.matter.setdefault(color,len(self.matter))
        start=len(self.verts)
        if self.offset==(0,0,0): self.verts.extend(verts)
        else:
            a,b,c=self.offset
            self.verts.extend([(x+a,y+b,z+c) for x,y,z in verts])
        for f in faces:
            if smooth:self.smooth.append(len(self.faces))
            self.faces.append(tuple(start+i for i in f))
            self.indices.append(idx)
    def box(self,center,size,color):
        x,y,z=center
        a,b,c=[abs(v)*.5 for v in size]
        self.face3(((x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c),
                    (x-a,y-b,z+c),(x+a,y-b,z+c),(x+a,y+b,z+c),(x-a,y+b,z+c)),
                   ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)),color)
    def poly(self,verts,color):
        self.face3(verts,[range(len(verts))],color)
    def extrude(self,verts,vec,color):
        vv=[Vector(v) for v in verts]
        n=len(vv); d=Vector(vec)
        if sum((a.cross(b) for a,b in zip(vv,vv[1:]+vv[:1])),Vector()).dot(d)<0: vv.reverse()
        self.face3(vv+[v+d for v in vv],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],color)
    def cyl(self,center,radius,height,color,n=16):
        x,y,z=center
        self.extrude([(x+radius*cos(i*tau/n),y+radius*sin(i*tau/n),z-height*.5) for i in range(n)],(0,0,height),color)
    def beam(self,p1,p2,radius,color,n=8):
        a=Vector(p1); d=Vector(p2)-a
        if d.length<.0001:return
        u=d.orthogonal().normalized()*radius;v=d.normalized().cross(u)
        self.extrude([a+u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)],d,color)
    def sphere(self,center,radii,color,n=16,m=10):
        x,y,z=center
        a,b,c=radii if isinstance(radii,(list,tuple)) else (radii,)*3
        vs=[(x,y,z-c)]
        for j in range(1,m):
            lat=j*pi/m
            for i in range(n):
                r=i*tau/n
                vs.append((x+a*cos(r)*sin(lat),y+b*sin(r)*sin(lat),z-c*cos(lat)))
        vs.append((x,y,z+c))
        fs=[]
        for i in range(n):
            k=(i+1)%n
            fs.extend([(0,k+1,i+1),((m-2)*n+i+1,(m-2)*n+k+1,len(vs)-1)])
            for j in range(m-2):
                u=j*n+1
                fs.append((i+u,k+u,k+u+n,i+u+n))
        self.face3(vs,fs,color,True)
    def text(self,label,center,height,color,vertical=False,angle=0):
        self.signs.append((self.cur,label,Vector(center)+Vector(self.offset),height,color,vertical,angle))
    def collection(self,k):
        if k not in self.collections:
            c=bpy.data.collections.new(k);bpy.context.scene.collection.children.link(c)
            self.collections[k]=c
        return self.collections[k]
    def emit(self):
        if self.panes:
            self.offset=(0,0,0)
            self.group('40 透光玻璃','临街橱窗与住宅窗玻璃')
            for pane in self.panes:
                self.poly(pane,'#90B9C0')
        fixtures=self.collection('39 室内照明')
        for center,_,_,watts,warm,radius,title in self.lamps:
            ld=bpy.data.lights.new('灯 · '+title,'AREA')
            ld.energy=watts
            ld.shape='DISK'
            ld.size=radius*2
            ld.color=(1,.695,.407) if warm else (.86,.965,1)
            node=bpy.data.objects.new(ld.name,ld)
            node.location=center
            fixtures.objects.link(node)
        for (cat,title),(vv,ff,ids,mats,smooth) in self.parts.items():
            if not vv:continue
            me=bpy.data.meshes.new(title);me.from_pydata(vv,[],ff)
            for col in mats:me.materials.append(self.mat(col))
            me.polygons.foreach_set('material_index',ids)
            for f in smooth:me.polygons[f].use_smooth=True
            me.update()
            obj=bpy.data.objects.new(title,me);self.collection(cat).objects.link(obj)
            if cat=='40 透光玻璃':
                # 用独立薄玻璃材质，避免修改其他物件共享的同色色块。
                material=me.materials[0].copy()
                material.name='浅青透光玻璃'
                material.diffuse_color=(*material.diffuse_color[:3],.095)
                shader=material.node_tree.nodes.get('Principled BSDF')
                shader.inputs['Alpha'].default_value=.095
                shader.inputs['Roughness'].default_value=.16
                me.materials[0]=material
                obj.visible_shadow=False
            self.meshcount+=len(ff)
            center=sum((Vector(p) for p in obj.bound_box),Vector())/8
            from mathutils import Matrix
            me.transform(Matrix.Translation(-center))
            obj.location=center
            self.roots[(cat,title)]=obj
            if (cat,title) in self.stores:
                obj['店铺净宽深高（米）']=self.stores[(cat,title)]
            vv.clear();ff.clear();ids.clear()
        for k,label,pos,h,color,vertical,ang in self.signs:
            cr=bpy.data.curves.new(label,'FONT');cr.body='\n'.join(label) if vertical else label
            cr.font=self.font;cr.size=h*1.10;cr.space_line=.97;cr.space_character=1.04
            cr.align_x='CENTER';cr.align_y='CENTER';cr.resolution_u=3;cr.extrude=min(.07,h*.026)
            cr.materials.append(self.mat(color))
            obj=bpy.data.objects.new('字 · '+label,cr);self.collection(k[0]).objects.link(obj)
            obj.location=pos;obj.rotation_euler=(pi/2,0,ang)
            root=self.roots.get(k)
            if root:obj.parent=root;obj.location=pos-root.location
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        items=[ob for ob in bpy.context.scene.objects if ob.type=='FONT']
        converted=[bpy.data.meshes.new_from_object(ob.evaluated_get(dg)) for ob in items]
        for ob,me in zip(items,converted):
            cr=ob.data
            n=bpy.data.objects.new('牌匾 · '+cr.name,me)
            ob.users_collection[0].objects.link(n)
            n.parent=ob.parent;n.location=ob.location;n.rotation_euler=ob.rotation_euler
            bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cr)
        bpy.data.fonts.remove(self.font,do_unlink=True)
        bpy.context.view_layer.update()
