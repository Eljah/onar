from model import *
import sys,ctypes as ct,os
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from functools import lru_cache
from pathlib import Path
Path('frames').mkdir(exist_ok=True)
draw=ct.CDLL('./raster.so').draw
draw.argtypes=[ct.c_int]*3+[ct.c_void_p]*4
W,D=960,768
A=2
w,h=W*A,D*A
navy='193441';gray='55717c';steel='b8cacf';gold='f7a321';teal='148581';black='122431';red='cd5327'
@lru_cache(None)
def mesh(n):
 if n:
    z=np.arange(n)*2*pi/n
    base=np.stack((np.cos(z),np.sin(z),np.zeros(n)),1)
    top=base+[0,0,1]
    b=np.roll(base,1,0);t=np.roll(top,1,0)
    return np.concatenate([np.stack(f,1) for f in ((b,base,top),(b,top,t),(base,b,base*0),(t,top,base*0+[0,0,1]))])-[0,0,.5]
 v=np.array([[a,b,c] for c in (-.5,.5) for b in (-.5,.5) for a in (-.5,.5)])
 return v[[tri for i,j,k,l in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)] for tri in [(i,j,k),(i,k,l)]]]
off=np.loadtxt('results/offset.csv',delimiter=',')
def scene(t,body=False):
 H,D,N,arms,T,U,F,roll,g,release,frac,saw=pose(t,off[round(t/.05)])
 polys=[];color=[]
 def part(c,m,col,n=0):
    tri=mesh(n)@m+c;polys.append(tri);color.append(np.broadcast_to(np.frombuffer(bytes.fromhex(col),dtype=np.uint8),(len(tri),3)))
 def box(c,sz,col,f=X,y=Y,u=Z):part(c,np.array([f,y,u])*np.array(sz)[:,None],col)
 def cyl(c,axis,r,L,col,n=16):
    a=unit(axis);p=unit(np.cross(a,Y if abs(a[1])<.9 else Z));part(c,np.array([p*r,np.cross(a,p)*r,a*L]),col,n)
 def rod(p,q,r,col):
    if np.linalg.norm(q-p)>1e-7:cyl((p+q)/2,q-p,r,np.linalg.norm(q-p),col,12)
 def panel(x,z,d,c):box(H+x*N+z*D,d,c,N,Y,D)
 panel(0,0,[1.1,1.45,1],gray);panel(-.2,1.9,[1.4,1.55,3],teal)
 panel(.47,2.3,[.53,1.29,1.3],gold);panel(.57,2.43,[.44,1.32,.78],navy)
 for j in range(6):panel(-.81,1+j*.32,[.46,1.64,.16],navy)
 panel(0,4.175,[1.15,1.1,1.55],teal)
 panel(0,4.32,[1.21,1.14,.53],black);panel(0,4.86,[1.19,1.16,.18],gold)
 cyl(H+2.8*D,Y,.26,2.09,gray)
 for i,(B,K,A0,S,E,P,Q,M,C,_,dist,beta) in enumerate(arms):
    s=2*i-1
    if i:
        for a,b,level,width,thick,c in [(S,E,.94,.18,.36,navy),(E,P,1.37,.2,.48,teal),(P,Q,1.15,.2,.48,gold),(Q,M,.93,.18,.28,gray)]:
            a=a.copy();b=b.copy();a[1]=b[1]=level+H[1]
            u=unit(b-a)
            box((a+b)/2,[np.linalg.norm(b-a),width,thick],c,u,Y,np.cross(u,Y))
            box((a+b)/2+Y*width*.5,[np.linalg.norm(b-a)*.64,.004,thick*.45],navy,u,Y,np.cross(u,Y))
        for o,span in [(S,.31),(E,.59),(P,.42),(Q,.42),(M,.25)]:
            cyl(o,Y,.18,span,navy);cyl(o+Y*span/2,Y,.12,.008,gold)
    for p,q,rr in [(B,K,.24),(K,A0,.22)]+([] if i else [(S,E,.18),(E,M,.15)]):
        rod(p,q,rr,navy);rod(p*.85+q*.15,p*.36+q*.64,rr*1.08,gray)
    for o in [B,K,A0]+([] if i else [S,E,M]):
        cyl(o,Y,.24,.34,gold);cyl(o+.175*s*Y,Y,.155,.035,navy)
    box(A0-.3*Z,[3.1,1.07,.4],navy)
    for j in [-1,0,1]:box(A0+X*j-.14*Z,[.86,1.08,.15],teal)
    # Open-bottom roller jaws, axes tilted with the log
    width=rad(dist)+.045+.23*(1-g+release)
    hub=C+F*(-.28)+Y*(s*.22)
    rod(M,hub,.094,gray)
    for sign in [-1,1]:
        pivot=C+sign*width*Y
        rod(hub,pivot-.12*F,.049,gold)
        rod(pivot-.12*F,pivot,.043,teal)
        cyl(pivot,U,.046,.24,gold if not i else 'de5229')
        cyl(pivot,U,.048,.09,navy)
    for sign in [-1,1]:
        cyl(C-.17*U+sign*width*Y,F,.046,.096,teal,10)
    if i and 22.6<t<24.4:box(C-.095*F,[.14,.46,.05],gold,F,Y,U)
 foot=arms[0][2]
 a=foot+V(.38,-.44,.08);b=V(saw[0],a[1],a[2])
 rod(a,b,.06,gray);rod(b,saw+.08*Z,.043,gold)
 cyl(saw,Z,.32,.046,steel,24);cyl(saw,Z,.07,.1,gray)
 if body:return np.concatenate(polys)
 cyl(V(2.06,0,.095),Z,.09,.19,'87512d')
 for j in range(22):
    u=length*(j+.5)/22
    cyl(T+u*U,U,rad(u),length/22+.001,'a35e2f')
    v=F*cos(roll)+Y*sin(roll)
    if j in [4,5,6,7,8,9,10,11,12,13]:
        cyl(T+u*U+v*rad(u)*.94,U,.026,length/22,'ffe388')
 for u in (0,length):cyl(T+u*U,U,rad(u),.012,'efb16b')
 # Detached top is omitted after separation.
 if t<24.5:
    cutpoint=T+length*U
    top=Z*cos(.58*r(t,23.7,24.5))+X*sin(.58*r(t,23.7,24.5))
    rod(cutpoint,cutpoint+top*(14.81-length),.026,'945126')
    for j in range(42):
        u=8.45+j*.148
        if u<length and arms[1][10]>=u:continue
        angle=j*2.4+roll
        v=X*cos(angle)+Y*sin(angle)
        base=T+u*Z if u<length else cutpoint+(u-length)*top
        last=base
        for k in range(1,4):
            q=base+v*(1.73-.23*(u-8.45))*k/3+Z*(.12*k)
            if q[2]<10.3 and abs(q[1])<.9:q[0]=max(q[0],H[0]+.86)
            rod(last,q,.04 if k==1 else .11,'347855' if j%2 else '205f4a')
            if k>1:rod(last,q+.25*Z,.09,'43835d')
            last=q
 return np.concatenate(polys),np.concatenate(color)
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n*A)
def render(t):
 tri,col=scene(t)
 im=Image.new('RGB',(w,h),'#e8f0ec')
 d=ImageDraw.Draw(im)
 def text(x,y,s,size=16,c='#163443'):d.text((x*A,y*A),s,font=font(size),fill=c,anchor='lm')
 def rect(x,y,b,c,color):d.rectangle((x*A,y*A,b*A,c*A),fill=color)
 def cam(az,el,scale,origin,x,y):
    eye=V(cos(az)*cos(el),sin(az)*cos(el),sin(el))
    side=V(-sin(az),cos(az),0)
    return lambda pts:((pts-origin)@np.stack([side,-np.cross(eye,side),eye]).T*scale+[x,y,0])*A
 def paint(project,im,crop=False):
    mask=tri[:,:,2].min(1)<1.0 if crop else slice(None)
    mesh_tri=tri[mask]
    ar=np.array(im);z=np.full(ar.shape[:2],-1e7,'f');q=np.ascontiguousarray(project(mesh_tri),'f')
    normal=np.cross(mesh_tri[:,1]-mesh_tri[:,0],mesh_tri[:,2]-mesh_tri[:,0])
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-8)
    rgb=np.ascontiguousarray(np.clip(col[mask]*(.65+.47*abs(normal@unit(V(-.55,-.3,1))))[:,None],0,255),np.uint8)
    draw(ar.shape[1],ar.shape[0],len(q),q.ctypes.data,rgb.ctypes.data,z.ctypes.data,ar.ctypes.data)
    return Image.fromarray(ar)
 H,D,N,arms,T,U,F,roll,g,release,frac,saw=pose(t,off[round(t/.05)])
 zoom=r(t,24.5,30)
 tilt=r(t,46,61)
 scale=37+14*zoom-6*tilt
 target=.6+zoom*.7-3.7*r(t,32,39)+4.6*tilt
 project=cam(1.22,.14+.12*tilt,scale,X*target,480,680-96*tilt)
 for i in range(-23,24):
    for a,b in [(V(i,-20,0),V(i,20,0)),(V(-28,i,0),V(28,i,0))]:
        d.line([tuple(k[:2]) for k in project(np.stack([a,b]))],'#cedbd6',2)
 for s in [-1,1]:d.line([tuple(k[:2]) for k in project(np.stack([V(-28,.08+s*1.5,0),V(28,.08+s*1.5,0)]))],'#82a99a',4)
 im=paint(project,im)
 d=ImageDraw.Draw(im)
 rect(0,0,W,74,'#123542');text(25,36,'ОНАР  /  17',23,'#f9b43c')
 stages=[(0,'Подход к сосне'),(7.6,'Захват ствола двумя руками'),(11,'Рез у комля'),(15.5,'Подъём ствола'),(18,'Проворот и удаление ветвей'),(23,'Отсечение верхушки  •  Ø 60 мм'),(24.5,'Спуск головки по стволу'),(29,'Второй полуоборот и перехват'),(32,'Вертикальная переноска'),(40,'Смещение в обход пня'),(43,'Подготовка к укладке'),(48,'Наклон с подачей через ролики'),(60,'Опускание на грунт'),(63,'Размыкание захватов'),(65,'Возврат в стойку')]
 text(207,36,[s for a,s in stages if t>=a][-1],22,'white')
 text(821,36,'%04.1f с'%t,19,'#9cddd1')
 rect(0,705,960,768,'white')
 rect(0,703,960*t/73,708,'#0c817d')
 text(24,738,'Ствол  %.2f м'%(14.81 if t<24.5 else length),17)
 text(261,738,'Наклон  %.1f°'%np.degrees(atan2(U[0],U[2])),17)
 text(485,738,'Проворот  %.0f°'%np.degrees(roll),17)
 text(715,738,'Кинематика  /  × 4',16,'#397468')
 if 15<t<41:
    text(55,126,'Вид с торца',16)
    def circ(x,y,rr,c):d.ellipse(((x-rr)*A,(y-rr)*A,(x+rr)*A,(y+rr)*A),fill=c)
    circ(117,216,62,'#87512d');circ(117,216,55,'#dca268')
    for i in range(1,5):d.ellipse(tuple(k*A for k in (117-i*11,216-i*11,117+i*11,216+i*11)),outline='#ab6a39',width=2)
    d.line((117*A,216*A,(117+57*cos(roll))*A,(216-57*sin(roll))*A),'#fff2ac',9)
    for s in [-1,1]:circ(117+78*s,216,16,'#196663')
    text(41,311,"Крутят ролики рук",15)
 return im.resize((960,768),Image.Resampling.LANCZOS)
def frame(i):render(i*.25).save('frames/%03d.png'%i,compress_level=1)
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as pool:pool.map(frame,range(293))
