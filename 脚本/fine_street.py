"""双街口。水平轴 u 沿立面向右，v 为距外墙的有符号挑出量，室内为负。"""
from finekit import *
from fine_bridge import railing,tubez
from math import sin,cos,pi,tau,ceil,sqrt
from random import Random
R=Random(51291)
wall='#CBC8BE+s'; pale='#E2D9C9+s'; cream='#E5DCC5'; steel='#795F4F+m'; dark='#494339+m'
pink='#C99391+p'; rose='#CA9D95+p'; mint='#8BA7A1+t'; teal='#457272+s'; jade='#385A57+m'
alu='#C7BBA8+m'; red='#8E4035+s'; wine='#803730+s'; ink='#2B3134'; light='#FFE8B9*3.5'
panes=['#62747B+g','#4D6266+g','#687871+g','#576B6C+g','#829395+g']
def sign(text,x,y,z,w,h,bg,fg,vert=False,font='kai',back=.8,side=0,bulbs=False):
    # 搪瓷招牌、包边、支承后座与铆钉
    f=Face(x,y,side)
    b=f.b
    b(0,0,z,w,.252,h,bg,.028)
    for a in (-1,1):
        b(a*(w/2-.084),.134,z,.032,.028,h-.13,fg)
        b(a*(w/2-.018),.118,z,.034,.063,h,dark)
        b(0,.136,z+a*(h/2-.081),w-.128,.032,.032,fg)
        b(0,.086,z+a*h/2,w+.08,.258,.046,alu)
        for j in range(max(2,round(w/.42))):
            u=(j/(max(2,round(w/.42))-1)-.5)*(w-.25)
            ball(f.p(u,.164,z+a*(h/2-.09)),.043 if bulbs else .023,'#FFF2CA*1.35' if bulbs else steel,8,5)
        b(0,-back*.5,z+a*.32*h,min(.133,w*.14),back,.119,dark)
        f.rod(0,-back,z+a*.32*h-.36,0,-.19,z+a*.32*h,.043,dark)
    ht=min(w*.748,h*.825/len(text)) if vert else min(h*.705,w*.755/len(text))
    if vert:
        for j,k in enumerate(text): label(k,f.p(0,.185,z+(.5*(len(text)-1)-j)*h*.856/len(text)),ht,fg,font=font,depth=.059,angle=side)
    else:
        pitch=min(ht*1.29,(w-.24)/len(text))
        for j,k in enumerate(text):label(k,f.p((j+.5-len(text)*.5)*pitch,.183,z),ht,fg,font=font,depth=.062,angle=side)
class Face:
    def __init__(self,x,y,a=0):
        self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def p(self,u,v,z):
        return (self.x+u*self.c+v*self.s,self.y+u*self.s-v*self.c,z)
    def b(self,u,v,z,w,d,h,c,r=0,rot=0):
        box(self.p(u,v,z),(w,d,h),c,r,self.a+rot)
    def rod(self,x,y,z,u,v,k,r,c,n=8):
        beam(self.p(x,y,z),self.p(u,v,k),r,c,n)
    def pipe(self,u,lo,hi):
        t=.147
        tube([self.p(u,v,z) for v,z in ((.353,lo),(.353,lo+.1),(t,lo+.32),(t,hi-.24),(.23,hi-.14),(.41,hi-.09),(.42,hi+.16))],.069,alu,12)
        for k in range(ceil((hi-lo)/2.94)):
            z=lo+.69+k*2.94
            self.rod(u,t,z,u,t,z+.087,.087,steel,12)
            self.b(u,t*.5,z,.184,.117,.043,dark)
            self.rod(u,t,z+.178,u,t,z+.313,.08,alu,12)
    def awning(self,u,z,w,d=.82):
        import fine_ac
        R.choice(range(3))
        fine_ac.awning(self,u,z,w,d)
    def fan(self,u,v,z,r):
        self.rod(u,v-.081,z,u,v+.021,z,r,ink,56)
        for j in range(6):
            a=tau*j/6
            vs=[self.p(u+r*rad*cos(a+k),v+.037,z+r*rad*sin(a+k)) for rad,k in ((.17,0),(.77,.12),(.94,.52),(.8,.78),(.23,.43))]
            mesh(vs,[tuple(range(5))],'#766E5B+m')
        for j in (2,4,6,8,10):
            tube([self.p(u+r*j*.1*cos(a*tau/54),v+.045,z+r*j*.1*sin(a*tau/54)) for a in range(55)],.006,alu,10)
        for i in range(4):
            a=pi*i/4
            self.rod(u-r*cos(a),v+.049,z-r*sin(a),u+r*cos(a),v+.049,z+r*sin(a),.006,alu,5)
        self.rod(u,v,z,u,v+.062,z,.045,alu,12)
    def ac(self,u,z):
        import fine_ac
        fine_ac.ac(self,u,z)
    def cage(self,u,z,w,h,d=.48):
        b=self.b
        for s in (-1,1):
            b(u,d,z+s*h/2,w+.116,.045,.043,steel)
            b(u+s*w/2,d/2,z-h/2,.05,d,.05,steel)
            b(u+s*w/2,d/2,z+h/2,.05,d,.05,steel)
            for j in range(4):b(u+s*w/2,d*j/4,z,.02,.02,h,steel)
        for v in (-.32,.26):b(u,d,z+h*v,w,.028,.024,dark)
        for j in range(round(w/.129)+1):
            x=u+w*(j/round(w/.129)-.5)
            self.rod(x,d+.017,z-h/2,x,d+.017,z+h/2,.012,steel,6)
        for j in range(int(w/.36)):
            x=u-w/2+.193+.36*j
            tube([self.p(x+.137*cos(a*pi/7),d,z-.32*h+.149+.136*sin(a*pi/7)) for a in range(15)],.011,steel,5)
    def laundry(self,u,z,w):
        from fine_craft import wash
        wash(self,u,z,w)
    def window(self,u,z,w,h,style=0,opened=False,curtain=False,front=-.115):
        b=self.b
        frame=R.choice([steel,'#927867+m','#938576+m','#AF9F87+m']) if not style else jade
        n=max(2,round(w/.68))
        v=front
        for s in (-1,1):
            b(u,v,z+h*.5*s,w+.075,.112,.066,frame)
            b(u+s*w/2,v,z,.064,.114,h,frame)
        b(u,v,z+h*.24,w,.091,.053,frame)
        for i in (-1,1):
            b(u+i*(w*.5-.046),v+.035,z,.021,.082,h-.065,alu)
        b(u,v+.055,z+h*.24+.012,w,.017,.016,alu)
        b(u,v+.088,z-h/2-.045,w+.181,.325,.092,'#B2A591+s',.007)
        b(u,v+.193,z-h/2-.071,w+.16,.098,.026,dark)
        if front<0:
            for side in (-1,1):
                # 窗台两端及下口的砂浆水痕
                x0=u+side*(w*.5-.061)
                for dx in (-.043,.0,.029):
                    le=.062+abs(sin((x0+dx)*94+z*3.17))*.292
                    mesh([self.p(x0+dx+dv,.002,z-h/2-.076-dz) for dv,dz in ((-.012,0),(.008,0),(.006,le),(-.008,le*.718))],[(0,1,2,3)],'#887967+s')
        k=R.choice([0,n-1]) if opened else -1
        detail=(self.y<0 and (self.x>-35 and self.x<53) and z<41.49) or (self.y<15 and self.x<14 and z<34) or (self.x==43 and not self.a and z<43)
        from fine_craft import steelwork,casement
        if detail:steelwork(self,u,z,w,h,n,k,frame,v)
        for j in range(n):
            x=u-w*.5+(j+.5)*w/n
            if j:b(x-w/n*.5,v,z,.039,.079,h,frame)
            glass=R.choice(panes)
            if j==k:
                b(x,v-.012,z+h*.37,w/n-.018,.014,h*.26,glass)
                s=-1 if k==0 else 1
                a=s*R.uniform(.49,1.19);dx=w/n*.5
                hinge=x+dx*s
                mid=hinge-dx*s*cos(a);ex=v+.062+dx*abs(sin(a))
                for l in (-1,1):
                    b(mid,ex,z-.13*h+l*.36*h,w/n,.052,.039,frame,rot=a)
                    b(mid+l*dx*cos(a),ex-l*dx*sin(a),z-.13*h,.036,.047,.742*h,frame,rot=a)
                b(mid,ex,z-.13*h,w/n,.013,h*.709,glass,rot=a)
                if detail:casement(self,mid,ex,z-.13*h,a,w/n,.72*h,s)
            else:
                mesh([self.p(x+k*(w/n-.016),v-.017,z+t*(h-.035)) for k,t in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],[(0,1,2,3)],glass)
                if j%2==0:b(x,v+.037,z-.101,w/n,.029,.023,frame)
        if curtain:
            for s in (-1,1):
                c=R.choice(['#C6AE99','#CCC2AD','#C3B8A9','#A7AC9D'])
                width=w*R.uniform(.16,.396)
                vs=[]
                for i in range(17):
                    x=u+s*(w/2-i*width/16)
                    q=-.272-.052*cos(i*pi*.5)
                    vs.extend((self.p(x,q,z+h*.57),self.p(x+s*.049,q-.03,z-h*.52+.016*sin(i))))
                mesh(vs,[(i,i+1,i+3,i+2) for i in range(0,32,2)],c,True)
    def interior(self,u,z,w,mode):
        b=self.b
        # 邻窗共用同一开间内的货架、吊灯与台面
        if mode in ('布店','食堂','五金'):
            b(u,-1.01,z+.874,w*.93,.58,.124,alu,.01)
            b(u,-1.01,z+.43,w*.86,.4,.878,'#846651+s')
            if mode=='食堂':
                for j in (-.45,0,.42):
                    self.rod(u+j,-1,z+.93,u+j,-1,z+1.31,.179,alu,16)
                    self.rod(u+j,-1,z+1.3,u+j,-1,z+1.34,.196,alu,16)
                    self.rod(u+j,-1,z+1.34,u+j,-1,z+1.38,.051,ink,12)
                self.rod(u,-1.5,z+2.12,u,-1.5,z+2.69,.022,alu)
                for j in range(3):b(u+.306*cos(tau*j/3),-1.5-.306*sin(tau*j/3),z+2.12,.624,.104,.026,alu,rot=tau*j/3)
                for j,t in enumerate(('叉烧饭','牛肉饭','云吞面')):
                    x=u+.54+.22*j
                    b(x,-.35,z+1.62,.19,.019,.65,'#C9866B')
                    label(t,self.p(x,-.33,z+1.62),.155,ink,True,self.a,'kai',.006)
            else:
                for j in range(4):
                    b(u,-2.08,z+.398+j*.456,w*.87,.42,.041,steel)
                    for k in range(5):
                        b(u+(k-2)*w*.164,-2.04,z+.573+j*.456,.38,.351,R.uniform(.24,.38),R.choice(['#B38A5F','#C6AF8A','#7B7159']))
                self.fan(u-.43,-.71,z+1.316,.201)
                b(u-.43,-.74,z+1.105,.045,.067,.355,alu)
        b(u,-1.09,z+2.4,min(w*.652,1.38),.132,.094,alu)
        b(u,-1.09,z+2.338,min(w*.641,1.36),.089,.056,'#FFEAC1*12',.01)
    def door(self,u,z,w,h=2.63,wood=steel):
        b=self.b
        for s in (-1,1):
            x=u+w*.25*s
            b(x,-.122,z+.302,w*.5,.108,.604,wood,.021)
            b(x,-.127,z+h*.5+.259,w*.5,.014,h-.619,'#648387+g')
            for d in (-1,1): b(x+w*.235*d,-.12,z+h*.5,.079,.124,h,wood)
            for k in (h-.042,h-.422,1.04,.624):b(x,-.123,z+k,w*.497,.114,.079,wood)
            self.rod(u+s*.152,-.006,z+.923,u+s*.152,-.006,z+1.42,.025,alu)
            for k in (.934,1.41):self.rod(u+s*.152,-.116,z+k,u+s*.152,.01,z+k,.022,alu)
            # 半玻璃木门下裙板的企口、踢脚金属护套和门铰。两扇都做可见执手座。
            b(x,-.061,z+.324,w*.419,.024,.466,'#78563C+s',.012)
            for side in (-1,1):
                b(x+side*w*.207,-.047,z+.324,.023,.02,.467,wood,.004)
                b(x,-.049,z+.324+side*.222,w*.406,.022,.025,wood,.004)
            b(x,-.042,z+.083,w*.481,.017,.08,alu,.008)
            for t in (-.202,-.085,.085,.202):self.rod(x+w*t,-.035,z+.083,x+w*t,-.029,z+.083,.008,steel,12)
            for h0 in (.34,1.192,h-.58):
                u0=x+s*w*.238
                b(u0-.025*s,-.056,z+h0,.089,.018,.124,alu,.006)
                self.rod(u0,-.038,z+h0-.078,u0,-.038,z+h0+.078,.016,steel,24)
                for e in (-.036,.036):self.rod(u0-.042*s,-.047,z+h0+e,u0-.042*s,-.04,z+h0+e,.008,dark)
            for dz in (.934,1.41):
                self.rod(u+s*.152,-.105,z+dz,u+s*.152,-.054,z+dz,.046,steel,32)
                self.rod(u+s*.152,-.055,z+dz,u+s*.152,-.036,z+dz,.036,alu,32)
        b(u,-.017,z+.017,w+.036,.43,.034,alu)

def tower(name,x,y,w,d,n,mat,start=0,ht=2.85,style='',cat='05 · 两翼建筑',faces=(0,1,2),detail=1):
    # 逐层围合。楼板、窗台、过梁、分户墙与管井分开。留出角间的通视。
    end=start+n*ht
    group(cat,name+' · 楼板及内墙')
    for i in range(n+1):
        z=start+i*ht
        box((x,y,z-.086),(w-.34,d-.34,.172),'#A29B8D')
        if i==n:break
        box((x,y+.025*d,z+ht/2),(w-.31*d,.19,ht),'#9A9184')
        box((x,y+d*.215,z+ht/2),(.16,d*.57,ht),'#80796F')
        if d>7:box((x,y-.04*d,z+ht/2),(w-.298*d,.125,ht),'#A69E8D')
    for side,(ang,u0,v0,length) in enumerate(((0,x,y-d/2,w),(pi/2,x+w/2,y,d),(-pi/2,x-w/2,y,d),(pi,x,y+d/2,w))):
        f=Face(u0,v0,ang);b=f.b
        group(cat,name+' · '+'南东西北'[side]+'立面')
        if side not in faces:
            b(0,-.121,(start+end)*.5,length,.242,end-start,mat)
            continue
        bays=max(1,round(length/(3.7 if style=='病房' else 3.24)))
        pitch=length/bays
        for i in range(n):
            lo=start+i*ht;z=lo+ht*.571
            if i%4==0:group(cat,name+' · '+'南东西北'[side]+f'窗带 {i+1}层起')
            for j in range(bays):
                u=(j+.5)*pitch-length/2
                wide=style in ('病房','商楼','机房')
                wd=pitch*(.847 if wide else .63)
                wh=min(ht*.602,1.958)
                door=(style=='门诊' and side==0 and j==bays//2 and i in (0,3)) or (style=='五金' and side==3 and j==bays//2 and i==6)
                if style=='门诊' and side==0:wd=pitch*.694
                if style=='夹角' and not side and j==bays-1 and i>=4:wd=pitch*.86
                if door:
                    z0=lo;z1=lo+2.624
                else:z0=z-wh/2;z1=z+wh/2
                if (not side and style=='上盖' and j==bays//2) or (side==1 and style=='西塔' and j==bays-1):
                    b(u,.011,lo+ht/2,pitch,.312,ht,'#929892+s')
                    if i%2==1 or (style=='西塔' and i==0):
                        f.rod(u,.129,z,u,.245,z,.814,wall,40)
                        f.rod(u,.231,z,u,.26,z,.661,ink,40)
                        f.rod(u,.247,z,u,.283,z,.613,'#435357',40)
                        for k in range(2):b(u,.292,z,.059 if k else 1.225,.085,1.225 if k else .059,alu)
                        tube([f.p(u+.719*cos(tau*l/48),.241,z+.719*sin(tau*l/48)) for l in range(49)],.045,pale,8)
                    continue
                for s in (-1,1):
                    b(u+s*(pitch+wd)/4,-.123,lo+ht/2,(pitch-wd)/2,.246,ht,mat)
                if z0>lo:b(u,-.123,(lo+z0)/2,wd,.246,z0-lo,mint if wide and style!='机房' else mat)
                b(u,-.123,(z1+lo+ht)/2,wd,.246,lo+ht-z1,mat)
                if j and (j%2==0 or bays<=3):
                    b(u-pitch*.5,-1.59,lo+ht*.5,.116,2.82,ht,'#A79986')
                if door:
                    f.door(u,lo,wd)
                    b(u,.48,lo+2.791,wd+.9,1.54,.209,teal,.028)
                    b(u,.623,lo+2.659,1.458,.113,.072,light)
                    b(u,-1.75,lo+2.56,1.63,.19,.036,light)
                    continue
                cage=style=='夹角' and side==0 and j==0 and 5<=i<=10
                eatery=cage and i==5
                opened=detail and R.random()<(.153 if style in ('病房','上盖') else .284) and not cage
                f.window(u,z,wd,wh,0,opened,R.random()<.396 and not eatery and detail)
                if eatery or (style=='五金' and side==1 and i in (4,5) and j==1):
                    f.interior(u,lo,wd,'食堂' if eatery else '五金')
                elif R.random()<.049:
                    b(u,-.72,lo+ht-.415,1.267,.095,.079,'#FFDB9F*10')
                if not detail:continue
                if cage or (style=='夹角' and side==2 and i>3 and (j+i)%4==0) or (style=='西塔' and j==0 and i%3!=0):
                    b(u,.335,z0-.121,wd+.445,.729,.196,mat,.016)
                    if eatery or i==6:
                        f.window(u,z,wd+.078,wh,1,False,False,.564)
                        for s in (-1,1): b(u+(wd/2+.045)*s,.281,z,.032,.612,wh,jade)
                    elif cage and i==9:
                        f.laundry(u,z1-.18,wd+.012)
                    else:f.cage(u,z,wd+.255,wh+.119,.58)
                    if i not in (5,9):f.awning(u,z1+.227,wd+.52,.871)
                elif style=='夹角' and not side and j==1 and i>3:
                    b(u,.411,z0-.067,wd+.52,.902,.171,mat,.012)
                    b(u,.833,z0+.271,wd+.52,.137,.647,mat)
                    f.rod(u-wd/2-.26,.829,z0+.768,u+wd/2+.26,.829,z0+.768,.036,steel)
                    if i==9:f.laundry(u,z1+.132,wd)
                elif i>0 and R.random()<(.185 if style not in ('病房','上盖') else .095) and not (style=='夹角' and side==0 and j==2):
                    # 上下两层之间的设备带，避开落水管和已单独布置的挑窗与外机。
                    obstacle=(style=='夹角' and ((side==0 and j<=1) or (side==2 and i>=5))) or (style=='西塔' and side==1 and j==0) or (style=='门诊' and side==0 and (i>=5 or j==1))
                    if not obstacle:f.ac(u+.113*wd,z0-.455)
                elif i>0 and R.random()<.106 and style not in ('病房','上盖'):
                    if not (style=='夹角' and ((side==0 and j<2) or (side==2 and i>=4))):
                        f.awning(u,z1+.118,wd+.289)
                    else:R.choice(range(3))
                elif style=='夹角' and i==3 and side==1 and j==2:f.laundry(u,z1-.07,wd)
            if style in ('病房','商楼') or (style=='门诊' and i%2==0):
                b(0,.044,lo+.141,length+.117,.143,.176,pale,.015)
            if style=='病房':b(0,.03,lo+.678,length,.091,.059,teal)
        if detail and n>1:
            if style!='夹角' or side!=0:f.pipe(-length/2+(pitch*.978 if not(style=='门诊' and side==0) else .215),start+.16,end)
            if length>12:f.pipe(length/2-pitch,start+.22,end)
    group(cat,name+' · 女儿墙与水落口')
    box((x,y,end-.021),(w+.204,d+.201,.193),wall,.027)
    for u in (-1,1):
        for a,b,m in ((.126,.198,mat),(.248,.066,pale)):
            box((x,y+u*(d/2-.036),end+a),(w+.153,b+.054,b),m,.009)
            box((x+u*(w/2-.036),y,end+a),(b+.054,d,b),m,.009)
def arc_bays():
    group('05 · 两翼建筑','夹角宿舍 · 半圆阳台')
    x=17;y=-18;rad=1.924
    for i in range(7):
        z=11.5+i*2.85
        for k,r,t,h,mat in ((0,rad,z-.11,.228,pale),(1,rad-.022,z+.113,.246,wall),(2,rad+.034,z+.36,.063,pale),(3,rad,z+2.636,.166,wall),(4,rad+.035,z+2.812,.111,pale)):
            pts=[(x-r*cos(pi*j/72),y-r*sin(pi*j/72),t) for j in range(73)]
            if k==0:extrude(pts,(0,0,h),mat)
            else:extrude(pts+[(x-(r-.17)*cos(pi*j/72),y-(r-.17)*sin(pi*j/72),t) for j in reversed(range(73))],(0,0,h),mat)
        for j in range(9):
            a=(j+.5)*pi/9-pi/2
            f=Face(x+1.457*sin(a),y-1.457*cos(a),a)
            f.b(0,0,z+1.485,.519,.021,2.378,R.choice(panes))
            f.b(-.252,0,z+1.48,.048,.088,2.386,alu)
            for h in (.359,.789,2.138,2.572):f.b(0,.03,z+h,.537,.054,.051,alu)
            if j%2==0:f.rod(0,.353,z+.393,0,.353,z+1.011,.027,jade)
        for h in (.792,1.017):
            tube([(x-1.81*cos(pi*j/72),y-1.81*sin(pi*j/72),z+h) for j in range(73)],.034,jade)
        if i in (1,3):
            f=Face(x,y)
            f.b(0,.82,z+.783,.76,.462,.087,alu)
            f.b(0,.99,z+.946,.056,.062,.298,alu)
            f.fan(0,1.04,z+1.236,.272)
    z=31.45
    extrude([(x-1.965*cos(pi*j/72),y-1.965*sin(pi*j/72),z) for j in range(73)],(0,0,.196),pale,.022)
    group('05 · 两翼建筑','夹角宿舍 · 竹棚与绳结')
    for i in range(5):
        x=8.58+i*1.457
        y=-19.144
        beam((x,y,11.52),(x+.036,y,31.21),.055,'#B9915B+s')
        if i<3:
            for j in range(3):
                beam((x,y-.124,11.788+j*6.165),(x+2.914,y-.124,17.953+j*6.165),.049,'#C19768+s')
        for j in range(10):
            z=12.139+1.968*j
            if i==0:beam((8.29,y-.081,z),(14.86,y-.081,z),.046,'#C49767+s')
            if i%2==0 and j%2==1:beam((x,y,z),(x,-17.9,z),.04,steel)
            for a in (-1,1):beam((x-.096,y-.143,z+a*.091),(x+.109,y-.143,z-a*.096),.021,'#CBB78A')
    sign('百樂門',13.938,-19.756,21.68,1.793,5.542,'#244240+s','#EADCBD',True,'kai',1.84)
    sign('金城快餐',8.04,-21,15,1.768,6.008,'#E2D2B6+s',red,True,'song',3.168)
    for z in (13.05,16.945):bar((7.96,-20.82,z),(8.67,-17.83,z),.106,.12,dark)
def clinic():
    cat='04 · 人民医院'
    tower('门诊楼',47,-7,11,13,8,rose,ht=3,style='门诊',cat=cat)
    tower('住院部',43,11,21,18,16,wall,style='病房',cat=cat)
    tower('门诊天台值班室',46.13,-9.427,6.74,4.761,1,wall,24.07,2.35,'机房',cat)
    group(cat,'急诊与门诊招牌')
    box((46.13,-9.41,26.571),(7.14,5.17,.21),red,.035)
    sign('住院部',45,1.357,42.52,10.7,2.84,pale,red,font='song')
    sign('急诊',49,-14.735,18.22,5.344,1.934,wine,pale,font='song',back=1.293)
    sign('配镜',41.879,-14.912,15.06,1.494,3.19,pale,'#21484A',True,'song',1.457)
    box((47,-13.96,21.93),(11.161,1.005,1.946),pale,.022)
    box((47,-14.164,22.975),(11.29,.795,.164),wall,.019)
    for j,k in enumerate('人民医院'):label(k,(47+(j-1.5)*1.623,-14.552,21.995),1.262,red,font='kai',depth=.133)
    railing((41.59,-13.347,24.082),(52.395,-13.347,24.082))
    for x in (42.843,51.136):
        box((x,-15.32,2.068),(.336,.369,4.132),wall)
        box((x,-14.021,18.04),(.194,1.419,.153),dark)
    box((47,-14.81,4.125),(11,3.13,.34),teal,.036)
    sign('门诊',47,-16.33,3.79,3.799,.742,teal,pale,font='kai')
    for z in (14.25,19.8):
        box((44,.754,z-.121),(2.668,3.114,.244),wall)
        for x in (42.73,45.27):railing((x,-.44,z),(x,2.017,z))
    for w,h in ((3.286,.821),(.821,3.277)):box((45,2.236,47.51),(w,.301,h),red)
    box((45,2.24,45.825),(.328,.217,.67),ironcol)
ironcol='#534F45+m'


def shop(name,x,y,w,d,h,color,z=0,mat=wall,board=1,more=0):
    f=Face(x,y-d*.5)
    b=f.b
    n=4 if name=='南華戏院门厅' else max(1,round(w/2.58))
    group('08 · 下街铺面与戏院',name+' · 店堂')
    box((x,y,z+h-.127),(w+.081,d+.084,.254),mat,.019)
    box((x,y+d*.5-.101,z+h*.5),(w,.199,h),'#9C9485+s')
    box((x,y,z-.009),(w,d,.021),'#A19A8D+t')
    for s in (-1,1):
        if s==1 and name.startswith('南華'):
            g=Face(x+w/2,y,pi/2)
            for k in (-1,1):
                g.b(k*d*.25,-.093,z+.462,d*.5,.186,.924,mat)
                g.b(k*d*.25,-.093,z+(h+2.615)*.5,d*.5,.186,h-2.615,mat)
                g.window(k*d*.25,z+1.77,d*.5-.21,1.69,1)
            for k in (-1,0,1):g.b(k*d*.5,-.093,z+1.77,.21,.186,1.692,mat)
        else:box((x+s*(w/2-.093),y,z+h/2),(.186,d,h),mat)
    height=min(h-.467,2.669)
    b(0,-.128,z+(height+h)*.5,w,.256,h-height,mat)
    for i in range(n):
        u=w*((i+.5)/n-.5);p=w/n
        b(u-.5*p+.076,-.157,z+height/2,.152,.314,height,mat)
        if i==(1 if name=='南華戏院门厅' else n//2):
            f.door(u+.039,z,p-.205,height)
        else:
            b(u,-.149,z+.288,p,.294,.576,mat)
            f.window(u+.041,z+(height+.576)*.5,p-.196,height-.587,1,False,i==0)
        if more and i%3==0:f.interior(u,z,p,'五金' if more==1 else '候车')
        if i%2 or n<3:
            b(u,-.57,z+height-.106,1.231,.137,.068,light)
            b(u,-d*.67,z+.787,1.397,.369,.121,steel)
            for s in (-1,1):b(u+s*.513,-d*.67,z+.345,.054,.067,.691,dark)
    if board:
        sign(name,x,y-d/2-.267,z+h-.55,w-.033,1.014,color,pale,font='song' if w>6 else 'kai',back=.38)
        b(0,.36,z+h-1.128,w+.103,.816,.116,color)
def theatre():
    shop('南華戲院下铺',12.6,-20,12,4,3.55,red,board=0,more=2)
    shop('南華戲院夹层',12.6,-20,12,4,3.65,red,z=3.55,board=0)
    shop('南華戏院门厅',12.6,-20,12,4,4.3,red,z=7.2,board=0,more=2)
    group('08 · 下街铺面与戏院','南華戲院 · 灯泡檐')
    # 落桥处保留平整的检票门槛
    box((11,-21.96,7.166),(3.2,.503,.068),wall)
    box((12.6,-22.482,10.378),(12.28,1.602,.162),red,.045)
    sign('南華戲院',12.6,-22.941,11.312,11.835,1.768,wine,cream,font='song',back=.966,bulbs=True)
    for u in range(4):
        box((8.21+u*2.9,-22.664,10.242),(1.56,.103,.081),light,.015)
    for u in (6.939,18.217):
        box((u,-22.12,8.77),(.332,.356,3.234),pale)
    shop('茶室',20.23,-19.91,3.22,3.25,4.18,wine)
    shop('莲花浴室',30,-19.1,16,3.6,4.39,teal,.03,mat=wall,more=2)
    shop('报刊亭',39.763,-19.296,3.254,3.2,3.885,'#4D645B+s')
    shop('眼镜店',54.31,-18.72,5,7.73,4.6,'#557974+s',more=1)
    shop('金城快餐',2.5,-8,7.5,7,4.05,red,more=1)
    shop('金城楼上',2.5,-8,7.5,7,3.95,teal,z=4.05,board=0)
    shop('美都冰室',-6.5,-10,10,8,4.021,red,more=2)
    shop('冰室二楼',-6.5,-10,10,8,3.879,teal,z=4.021,board=0)
    shop('儿童商场',-19,-5,15,5.1,4,teal)
    group('08 · 下街铺面与戏院','冰室招牌与上街平台')
    sign('美都冰室',-10.8,-15.55,11.85,1.685,5.956,'#283E3D+s','#DFC7A7',True,'kai',1.672)
    for x in (-11.46,-10.2):
        box((x,-14.025,10.973),(.097,.113,6.39),steel)
    # 两个屋面天桥到达处与屋顶女儿墙留洞
    for x,y,z,a,b in [(-7,-6,7.9,-11.5,-1.5),(-19,-2.45,4,-26.5,-11.5)]:
        for m,t in [(a,x-1.405),(x+1.405,b)]:railing((m,y-.07,z),(t,y-.07,z))
    shop('人民理发店',-12.34,-20.25,7,6.7,6.7,red)
    shop('丹凤小食',-5.25,-18.65,6.4,5.54,4.1,teal)
def west():
    tower('三角地',-20,-19.8,8,8.9,7,wall,style='五金',faces=(0,1,2,3))
    tower('车间宿舍',-31.8,-10,9,13,7,wall)
    # 第八版正街东楼的塔心、抬升梁、中心筒和上下段退台。
    tower('正街东楼',-31.8,-10,10.8,12,6,wall,27.32,2.751,'西塔',faces=(0,1,2,3))
    group('05 · 两翼建筑','圆窗楼 · 转换层')
    box((-31.8,-10,26.972),(12.8,14,.77),wall,.042)
    box((-31.8,-10,26.096),(11.8,13,1.03),'#666561+s',.038)
    box((-31.8,-10,23.12),(4.72,5.1,6.13),'#9E9D97+s',.036)
    for sx in (-1,1):
        for sy in (-1,1):
            x=-31.8+3.348*sx;y=-10+3.84*sy
            box((x,y,23.41),(1.37,1.54,6.6),wall,.037)
            bar((x,y,20.88),(x+1.62*sx,y+1.8*sy,25.79),1.223,1.33,wall)
    box((-31.8,-10,44.355),(13,14.2,1.06),wall)
    for s in (-1,1):
        box((-31.8+4.752*s,-10,46.743),(1.67,11.1,4.23),wall)
    box((-31.8,-10,46.66),(8.1,9.96,3.68),dark)
    box((-31.8,-10,48.72),(11.8,13,.87),wall)
    tower('正街东楼退台',-32.526,-10,9.072,11.04,5,wall,49.126,2.975,detail=0)
    for s in (-1,1):box((-32.526,-10+5.44*s,64.323),(10.162,.22,.646),pale)
    extrude([(-37.581,-16.071,64.286),(-37.581,-10,68.715),(-37.581,-3.929,64.286)],(10.11,0,0),wall)
    group('05 · 两翼建筑','三角地 · 批发部与录像厅')
    sign('五金批发',-14.32,-21.02,18.28,2.36,9.32,wine,pale,True,'kai',.38)
    sign('交电',-19.4,-24.58,17.98,7.6,2.65,'#497175+t',pale,font='hei')
    for z in (14.76,21.541):box((-15.222,-20.823,z),(2.993,.184,.201),dark)
    for y in (-23.914,-15.595):
        railing((-23.848,y,20.01),(-16.14,y,20.01))
    railing((-16.13,-23.914,20.01),(-16.13,-15.595,20.01))
    box((-19,-12.302,16.885),(7.662,6.167,.43),wall)
    box((-19,-8.571,16.93),(2.38,1.595,.34),wall)
    for x in (-20.15,-17.85):railing((x,-9.41,17.1),(x,-8,17.1))
    for dx in (-3.234,3.234):bar((-19+dx,-15.8,13.79),(-19+dx,-10.783,16.714),.235,.302,ironcol)
    # 低层为通廊，沿两侧留出实窗、转角小铺及通风花格
    for x in (-22.55,-15.45):
        f=Face(x,-12.298,pi/2)
        for j in range(2):
            f.window((j-.5)*2.83,18.794,2.645,1.61)
            f.b((j-.5)*2.83,0,17.54,2.836,.252,.908,mint)
            f.b((j-.5)*2.83,0,19.816,2.836,.252,.426,wall)
        for j in (-1,0,1):f.b(j*2.831,0,18.47,.232,.279,2.962,wall)
    box((-19,-12.294,19.964),(7.713,6.19,.216),wall)
    tower('录像厅',-17.795,-12.862,4.712,4.42,1,teal,20.07,2.55,'机房',faces=(0,1))
    group('05 · 两翼建筑','录像厅出挑檐与花墙')
    Face(-17.795,-15.057).awning(0,22.753,5.019,.674)
    sign('录像厅',-14.243,-14.586,20.767,3.199,1.386,'#244847+s',pale,False,'kai',.588)
    for z in (19.54,20.436):bar((-15.472,-14.304,z),(-13.64,-14.331,20.61),.064,.079,dark)
    for j in range(8):
        for k in range(3):
            x=-22.423+.289*j;z=20.257+k*.289
            box((x,-15.113,z),(.289,.219,.028),wall)
            box((x-.144,-15.113,z+.144),(.028,.219,.289),wall)
            for s in (-1,1):bar((x-.111,-15.113,z+.146-.111*s),(x+.111,-15.113,z+.146+.111*s),.173,.033,wall)
    for x in (-15.989,-15.656):
        tubez(x,-15.186,20.034,1.31,.034,steel)
def station():
    cat='06C · 东站及旧剧场后街'
    tower('轨道东站上盖',22,11.5,16,19,11,wall,21.42,2.85,'上盖',cat)
    tower('站下街坊',22,11.5,16,19,5,rose,style='商楼',cat=cat,detail=0)
    group(cat,'东站台 · 轨道洞口')
    block(14,30,2,21,14.204,15.519,wall)
    block(14,30,2,21,20.977,21.412,wall)
    block(14,30,2,4,15.506,20.987,wall)
    block(14,30,8.08,21,15.514,17.19,wall)
    block(14,30,17.55,21,17.183,20.985,mint)
    block(25.63,30,4,8.08,15.51,21,ink)
    box((21.99,8.305,17.204),(15.97,.241,.024),'#CBA462')
    for x in (14.367,18.334,22.337,26.332):
        box((x,10.98,19.04),(.458,.49,3.827),mint)
        box((x,8.91,20.918),(2.467,.174,.062),'#E1F2C4*3')
    tower('旧剧场后街',4.5,16.6,10,9,13,'#A9B3AD+s',cat=cat)
    group(cat,'剧场上层 · 倒梯形挑楼')
    for s in (-1,1):
        x=4.5+s*3.208
        bar((x,12.612,36.99),(x+s*2.4,12.612,43.468),1.08,1.03,wall)
        bar((x,16,36.99),(x+s*2.4,16,43.468),1.08,1.03,wall)
    f=Face(4.5,15.046)
    f.b(0,-1.97,40.26,7.592,3.981,6.4,'#ADA99D+s')
    f.window(0,41.717,5.54,1.645,front=.08)
    f.ac(-.61,40.496)
    box((4.5,15.316,43.661),(12.958,7.412,.836),pale,.041)
def build():
    tower('夹角宿舍',13.6,-10,10.8,16,11,pink,style='夹角')
    arc_bays()
    tower('夹角天台',12.286,-13.403,6.651,5.134,1,wall,31.472,2.4,'机房')
    box((12.29,-13.413,33.981),(7.316,5.583,.175),'#415F69+m')
    clinic()
    theatre()
    west()
    station()
    refinements()
    from fine_craft import decorate
    decorate()

def refinements():
    group('05 · 两翼建筑','梨木窗与水斗')
    f=Face(13.6,-18)
    f.pipe(-5.051,11.57,31.487)
    f.pipe(-1.91,11.51,31.4)
    # 下缘避开前一层窗楣和铁皮，风机上盖在挑板下。托杆避开雨披挂耳。
    for i in (6,7,8):f.ac(-2.528,i*2.85+.153)
    Face(19,-10,pi*.5).pipe(-6.255,11.56,31.37)
    f=Face(-26.4,-10,pi/2)
    f.pipe(.173,27.431,43.959)
    f.pipe(5.976,27.482,43.936)
    for j in [1,3,5]:f.ac(-1.214,27.632+j*2.751)
    f.cage(-1.545,31.641,2.078,1.818)
    for j in (1,3,4):
        f=Face(-31.8,-16)
        f.ac(1.865,27.486+2.751*j)
    for j in (1,4):
        f=Face(-26.4,-10,pi/2)
        u=-4.5;z=28.891+2.751*j
        f.b(u,.58,z-1.144,2.785,1.176,.191,wall)
        f.b(u,1.087,z-.865,2.787,.172,.446,teal)
        f.window(u,z+.041,2.691,1.881,front=1.123)
        f.b(u,.543,z+1.044,2.824,1.391,.128,wall)
        for s in (-1,1):
            f.b(u+1.352*s,.566,z,.031,1.126,2.009,'#628285+g')
            for k in (0,1,2):f.b(u+1.352*s,.527*k,z,.054,.064,1.995,alu)
        f.awning(u,z+1.236,2.872,1.453)
    # 门楣上的时钟与红十字，桥头小告示。
    f=Face(47,-13.5)
    f.ac(4.255,15.37)
    f.awning(-3.656,6.81,2.53)
    f.b(-3.664,.061,19.64,.807,.084,1.016,pale)
    f.b(-3.664,.115,19.64,.139,.038,.687,red)
    f.b(-3.664,.116,19.64,.557,.039,.139,red)
    f.b(1.622,.051,10.673,.436,.056,.73,teal)
    label('门诊',f.p(1.622,.106,10.673),.184,pale,True,font='song',depth=.01)
    # 一组房间只在复看角度可辨，暖光照到窗帘与室内台面。
    import bpy
    from finekit import coll
    def lamp(name,p,w,d,power,col):
        data=bpy.data.lights.new(name,'AREA');data.shape='RECTANGLE'
        data.size=w;data.size_y=d;data.energy=power;data.color=col
        o=bpy.data.objects.new(name,data)
        coll('00B · 局部实灯').objects.link(o)
        o.location=p
    for i in range(6):
        lamp('新村线 · 顶灯',(-3.31+2.064*i,6.5,19.288),1.85,1.12,17,(1,.947,.882))
    for p in ((20.465,-20.065,2.734),(39.69,-19.758,2.526),(46.8,-12.26,11.51),(47,-12.36,14.561),(43.4,-12.788,20.62),(46,-10.7,26.1),
              (10.04,-17.328,16.84),(17.169,-18.291,22.445),(-16.71,-19.785,16.89),(-17.199,-14.4,22.213),
              (10.894,-21.425,9.914),(14,-21.021,2.52),(31,-20.11,2.58),(20,-20.915,2.581),
              (-2.145,13.46,19.745),(7.9,13.01,19.783),(43.52,3.2,33.77)):
        lamp('窗灯',p,1.42,.265,69,(1,.666,.389))
    # 住宅平台左接原有侧梯，桥上不设截断的门槛。
    group('08 · 下街铺面与戏院','沿街检修台和墙裙')
    for x in (10.53,13.84,16.37):
        box((x,-22.196,5.071),(.194,.224,3.211),wall)
    for z in (3.55,10.23):
        box((12.6,-22.208,z),(12.126,.311,.165),pale)
    for x in (6.873,18.216):
        tubez(x,-22.317,.24,9.826,.059,alu)
    Face(18.795,-20,pi/2).awning(-.17,9.931,3.74)
