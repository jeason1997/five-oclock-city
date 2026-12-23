"""沿坡配楼。实墙开窗，楼层内只沿选定的开间挖出真实的临街用房。"""
from math import cos,sin,ceil
from random import Random
from annex_rooms import program, furnish

_FRAME='#524842'
_SILL='#D3C6AF'
_PANES=('#3F5257','#435558','#374849','#536061','#505453','#42545A','#5D6058')
_DRAPES=('#877263','#77837B','#9B9079','#637677','#8F7A70')


def _rooms(label,n,step,back):
    """按街道、天台与相邻平台确定展示房间，每层至多一间。楼层从零起计。"""
    front=2 if back else 0
    schedule=program(label)
    # 宽立面靠街，窄翼的侧间接受侧巷采光。按楼名打散展示层，避免成片亮窗。
    seed=sum(ord(k) for k in label)
    picks=[(0,front,0)]
    if n>=5:
        picks.append((max(2,n-2-seed%max(1,n//5)),(front+1+2*(seed%2))%4,1 if seed%3 else -1))
    if n>=13:
        picks.append((int(n*(.36+.04*(seed%5))),front,-1 if seed%2 else 1))
    if n>=38:
        picks.append((n//5,(front+2)%4,1))
    if n>=70:
        picks.append((int(n*.68),(front+3)%4,-1))
    if '礼堂侧翼' in label:
        # 西侧可见放映机，南端窗朝向红棉歌厅的天台。
        picks=[(0,2,0),(8,1,-1),(19,3,1),(22,0,1)]
    if label=='邮电广播站':
        picks=[(0,0,0),(17,1,-1),(round(116/step),2,0),(n-6,0,1)]
    if label=='大众录像厅':
        picks=[(0,0,0),(n//2,0,-1),(n-3,3,-1)]
    return {floor:(side,edge,use) for (floor,side,edge),use in zip(picks,schedule) if floor<n}


def tower(g,label,x,y,z,w,d,h,c,a=0,style=0,step=3.18,back=False):
    """墙、楼板、窗框、内装共用楼体坐标。入口层不再贯穿整栋楼。"""
    if any(key in label for key in ('家属','公寓','宿舍','职工楼','新村')):return False
    old=g.cur
    co,si=cos(a),sin(a)
    rng=Random(round(97*x+101*y+131*z)+sum(map(ord,label)))
    n=max(1,int(h/step))
    f=h/n
    rooms=_rooms(label,n,f,back)
    def grid(s):
        L,D=(w,d) if not s%2 else (d,w)
        count=max(2,round((L-.76)/3.72))
        return L,D,count,(L-.76)/count
    def wall(s):
        # 水平从左至右，进深朝楼内。转角时相邻立面的纵轴就是本室的深度轴。
        L,D,_,_=grid(s)
        u,v=(1,0,-1,0)[s],(0,1,0,-1)[s]
        ex,ey=u*co-v*si,u*si+v*co
        def p(q,t,k):
            return x+q*ex+(D/2-t)*ey,y+q*ey-(D/2-t)*ex,z+level+k
        def b(q,t,k,width,depth,height,col):
            x0,x1=q-width/2,q+width/2
            y0,y1=t-depth/2,t+depth/2
            g.face3([p(i,j,m) for m in (k,k+height)
                     for i,j in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],
                    [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col)
        return p,b
    for j in range(n):
        level=j*f
        windows=set()
        entry=None
        prefix=label.strip()+' · %02d层'%(j+1)
        g.group('45 外区营业与公共楼',prefix)
        p,b=wall(0)
        # 外墙厚 32 厘米，毛坯体块覆盖其余全部空间。真实房间有独立楼板、顶板和三面围护。
        if j not in rooms:
            b(0,d/2,0,w-.64,d-.64,f,c)
        else:
            s,edge,usage=rooms[j]
            L,D,count,pitch=grid(s)
            _,_,cross,dy=grid(s+1)
            span=2 if count%2==0 or edge else 3
            first=0 if edge<0 else count-span if edge>0 else (count-span)//2
            lo=-L/2+.38+first*pitch
            hi=lo+span*pitch
            deep=min(cross-1,max(1,ceil(4.56/dy)))
            depth=.38+deep*dy
            if depth<4.72:depth=min(D-.55,5.13)
            mid=(lo+hi)/2
            windows.update((s,k) for k in range(first,first+span))
            if edge and deep*dy+.38<=depth+.001:
                side=(s+edge)%4
                windows.update((side,k if edge>0 else cross-1-k) for k in range(deep))
            if not j:entry=(s,first+span//2)
            p,b=wall(s)
            b(0,D/2,0,L-.64,D-.64,.15,'#A59A86')
            b(0,D/2,f-.15,L-.64,D-.64,.15,'#DDD2BF')
            b(0,(depth+D-.32)/2,.15,L-.64,D-.32-depth,f-.3,c)
            for left,right in ((-L/2+.32,lo),(hi,L/2-.32)):
                if right-left>.001:
                    b((left+right)/2,(.32+depth)/2,.15,right-left,depth-.32,f-.3,c)
            g.group('45 外区营业与公共楼',prefix+' · '+usage)
            def at(u,v,t):return p(u+mid,v,t+.15)
            def box(u,v,t,*size):b(u+mid,v,t+.15,*size)
            furnish(g,at,box,usage,(hi-lo)/2,depth,f-.3,rng,edge)
            g.group('45 外区营业与公共楼',prefix)
        sill=.78 if style==1 else .84
        head=min(f-.61,3.18)
        for s in range(4):
            L,D,count,pitch=grid(s)
            p,b=wall(s)
            gap=(.47,.31,.515)[style%3]
            length=L-.64 if s%2 else L
            def band(l,r,bot,top,col,th=.32,front=0.):
                if r-l>.001:b((l+r)/2,front+th/2,bot,r-l,th,top-bot,col)
            band(-length/2,length/2,head,f,c)
            door=entry[1] if entry and entry[0]==s else -1
            if door<0:band(-length/2,length/2,0,sill,c)
            end=-length/2
            for k in range(count):
                q=(k+.5-count/2)*pitch
                span=pitch-2*gap
                l,r=q-span/2,q+span/2
                band(end,l,sill,head,c)
                end=r
                isdoor=k==door
                if door>=0 and not isdoor:
                    band(q-pitch/2,q+pitch/2,0,sill,c)
                if isdoor:
                    band(q-pitch/2,l,0,sill,c)
                    band(r,q+pitch/2,0,sill,c)
                    band(l,r,0,.15,_SILL)
                    band(l,r,.15,.62,'#485E5A',.105,.108)
                    band(l-.15,r+.15,head+.035,head+.17,_SILL,1.24,-1.03)
                low=.62 if isdoor else sill
                def sheet(l,r,t,bot,top,col):
                    g.poly([p(q,t,m) for q,m in ((l,bot),(r,bot),(r,top),(l,top))],col)
                if (s,k) in windows:
                    g.glaze([p(i,.166,t) for i,t in ((l,low),(r,low),(r,head),(l,head))])
                    for center in (l+.036,q,r-.036):
                        band(center-.035,center+.035,low,head,_FRAME,.108,.11)
                    for bar in (low,head-.47,head-.07):
                        band(l,r,bar,bar+.066,_FRAME,.086,.105)
                    if isdoor:
                        for delta in (-.17,.17):
                            b(q+delta,.068,1.03,.035,.09,.39,'#C9AD74')
                    else:
                        band(l-.07,r+.07,sill-.089,sill+.014,_SILL,.49,-.18)
                        if rng.random()<.38:
                            drop=rng.uniform(.25,.55)
                            band(l,r,head-drop,head,'#B8B69D',.031,.24)
                else:
                    # 旧钢窗后暗面退进墙内；间歇出现的半帘和遮光板各自服从单个窗洞。
                    tone=rng.choice(_PANES)
                    curtain=rng.random()
                    sheet(l,r,.21,sill,head,tone)
                    if curtain<.28:
                        fabric=rng.choice(_DRAPES)
                        if curtain<.10:
                            sheet(l,r,.196,head-rng.uniform(.39,1.36),head,fabric)
                        else:
                            for side in (-1,1):
                                a0=l if side<0 else r
                                a1=a0-side*span*rng.uniform(.12,.38)
                                sheet(min(a0,a1),max(a0,a1),.196,sill,head,fabric)
                    if .28<=curtain<.335:
                        for stripe in range(5):
                            high=head-.17-.125*stripe
                            sheet(l,r,.187,high-.091,high,'#A59980')
                    sheet(q-.041,q+.041,.15,sill,head,_FRAME)
                    sheet(l,r,.146,head-.47,head-.402,_FRAME)
                    if style!=1 or j%4==0:band(l-.04,r+.04,sill-.075,sill+.018,_SILL,.336,-.104)
            band(end,length/2,sill,head,c)
            if door>=0:
                band(-length/2,-L/2+.38,0,sill,c)
                band(L/2-.38,length/2,0,sill,c)
    g.group(*old)
    return True
