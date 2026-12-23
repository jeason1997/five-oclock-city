"""外区沿坡楼翼的连续开窗。远景保留板、墙、货架等立体轮廓，重要厅室另用专用模型。"""
from math import cos,sin
from civil import CREAM,WOOD,JADE,BRICK,TEAL,IRON,BLUE,DARK,GOLD,IVORY,LIT,INK


def classify(label):
    for names,kind in [
            ('家属 公寓 宿舍 职工楼 新村','住宅'),
            ('旅社 招待所 旅馆 疗养 医院 病房','床位'),
            ('影院 礼堂 放映 录像','影院'),
            ('夜校 体校 艺术团 文化站 学校','课堂'),
            ('糖厂 机械 厂 车间 机修 印刷','设备'),
            ('货 仓 书店 粮 栈 档案 纸 图书 药房 五交 商场 洗衣 市场 冷库','仓储'),
            ('浴 浴室','更衣'), ('餐 食堂 冷饮','餐厅')]:
        if any(k in label for k in names.split()):return kind
    return '办公'


def tower(g,label,x,y,z,w,d,h,c,a=0,style=0,step=3.18,back=False):
    """同一坐标系生成旋转后的侧窗与室内，保留原平台和檐口的高度。"""
    role=classify(label)
    if role=='住宅':return False
    old=g.cur
    co,si=cos(a),sin(a)
    def p(u,v,k):
        return (x+u*co-v*si,y+u*si+v*co,z+k)
    def box(u,v,b,l,t,r,col):
        g.face3([p(u+l*i,v+t*j,b+q*r) for q in (0,1)
                 for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],
                [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col)
    n=max(1,int(h/step))
    f=h/n
    for j in range(n):
        # 每层独立命名，可逐层隐藏或替换成精修模型。
        g.group('45 外区营业与公共楼',label+' · %02d层'%(j+1))
        base=j*f
        tint=(BRICK,TEAL,JADE,BLUE)[j%4]
        box(0,0,base,w,d,.14,'#998C7D')
        if j==n-1:box(0,0,h-.14,w,d,.14,CREAM)
        for s in range(4):
            L,D=(w,d) if s%2==0 else (d,w)
            e=(1,0,-1,0)[s]
            t=(0,1,0,-1)[s]
            def at(q,k,v=0):return p(q*e+(D/2-v)*t,q*t-(D/2-v)*e,base+k)
            def panel(l,r,b,k,col,v=0):
                thick=.065 if col==IRON else .154
                q=(l+r)*.5
                u=q*e+(D/2-v-thick*.5)*t
                y0=q*t-(D/2-v-thick*.5)*e
                box(u,y0,base+b,thick if t else r-l,r-l if t else thick,k-b,col)
            sill=.72
            head=f-.58
            cols=max(2,round(L/3.7))
            panel(-L/2,L/2,head,f,c)
            door=s==(2 if back else 0) and (not j or j%6==1)
            if door:
                panel(-L/2,-1,0,sill,c)
                panel(1,L/2,0,sill,c)
            else:
                panel(-L/2,L/2,0,sill,c)
            for left,right in ([(-L/2,-1),(1,L/2)] if door else [(-L/2,L/2)]):
                g.glaze([at(u,k,.028) for u,k in [(left,sill),(right,sill),(right,head),(left,head)]])
                panel(left,right,head-.385,head-.315,IRON,-.028)
                panel(left,right,sill-.068,sill+.017,CREAM,-.137)
                panel(left,right,head-.061,head+.013,IRON,-.037)
            for col in range(cols+1):
                q=(col/cols-.5)*L
                if door and abs(q)<1:continue
                r=(.48,.13,.295)[style%3]
                panel(max(-L/2,q-r),min(L/2,q+r),sill,head,c)
        # 前后各一列功能间，中央留纵向过道，侧窗看得见同一排家具。
        b=base+.14
        count=max(1,int(w/6.5))
        pitch=(w-.68)/count
        rows=max(1,int(d/6.8))
        depth=(d-.72)/rows
        for i in range(count):
            u=(i-(count-1)*.5)*pitch
            for k in range(rows):
                v=(k-(rows-1)*.5)*depth
                if role=='床位':
                    box(u,v+.96,b,1.42,.108,1.08,WOOD)
                    box(u,v,b,1.34,2.05,.424,DARK)
                    box(u,v,b+.424,1.34,2.05,.126,IVORY)
                    box(u,v-.29,b+.55,1.34,1.43,.09,tint)
                    box(u,v+.711,b+.55,.92,.382,.12,CREAM)
                    box(u+1.42,v+.47,b,.71,.85,1.87,WOOD)
                elif role=='设备':
                    box(u,v,b,2.88,1.33,.892,TEAL)
                    box(u-.734,v,b+.89,1.14,1.28,.953,JADE)
                    box(u+.513,v,b+1.14,1.54,.28,.29,IRON)
                    box(u+1.01,v,b+.89,.41,.883,.75,TEAL)
                elif role in ('仓储','更衣'):
                    box(u,v+.63,b,3.12,.88,2.16,JADE if role=='更衣' else DARK)
                    for r in (-1,0,1):
                        box(u+r,v+.143,b+.22,.935,.14,1.72,TEAL if role=='更衣' else (WOOD,GOLD,CREAM)[(j+r)%3])
                    box(u,v-.71,b,2.42,.58,.49,WOOD)
                elif role=='影院':
                    for r in (-1,1):
                        box(u,v+r*.835,b,3.31,.61,.47,BRICK)
                        box(u,v+r*.835-.31,b+.46,3.31,.11,.56,BRICK)
                else:
                    box(u,v,b+.69,2.39,.885,.093,WOOD)
                    for r in (-1,1):box(u+r*1.02,v,b,.09,.774,.69,DARK)
                    box(u,v-.78,b,1.84,.41,.46,tint)
                    if role=='办公':
                        box(u+.51,v,b+.783,.48,.44,.45,CREAM)
                        box(u+.51,v-.22,b+.861,.38,.013,.31,INK)
                    if role=='餐厅':box(u,v+.78,b,1.84,.41,.46,tint)
                if k==rows//2:
                    box(u,v,base+f-.243,1.52,.26,.084,LIT if (i+j)%3 else IVORY)
        if role in ('影院','课堂'):
            box(0,d/2-.34,b+.89,min(w*.71,7),.136,1.61,IVORY if role=='影院' else TEAL)
        if j%3==0:
            g.lamp(p(0,0,base+f-.35),p(-w*.32,-d*.32,b),p(w*.32,d*.32,base+f-.14),86,False,.68)
    g.group(*old)
    return True
