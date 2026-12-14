from trials import *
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
runs=[np.loadtxt('results/'+k+'.csv',delimiter=',',skiprows=1) for k in ['step','rise']]
def sample(t):
 if t<10.5:return state(min(t,10),False,runs[0][min(200,round(t*20)),1:3])
 return state(min(t-10.5,12),True)
def scene(t,body=False):
 H,D,N,arms,T,U,F,roll,g,release,frac,saw=sample(t)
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
    for p,q,rr in [(B,K,.24),(K,A0,.22)]+[(S,E,.18),(E,M,.15)]:
        rod(p,q,rr,navy);rod(p*.85+q*.15,p*.36+q*.64,rr*1.08,gray)
    for o in [B,K,A0]+[S,E,M]:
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
    if t>=10.5:
        box(M-.43*Z,[.60,.60,.10],gold)
        rod(M,M-.40*Z,.115,navy)
 foot=arms[0][2]
 o,v=bar(0,foot)
 for sign in [-1,1]:box(o-.325*Y+sign*.066*Z,[.26,.85,.05],teal)
 box(o-.325*Y-.11*X,[.065,.85,.18],navy)
 cyl(o+.115*Z,Z,.085,.29,gold)
 box(saw,[.65,.11,.016],steel,v,np.cross(Z,v),Z)
 cyl(o+.65*v,Z,.055,.016,gold)
 if body:return np.concatenate(polys)
 if t<10.5:
    cyl(V(0,-.56,.20),Z,.15,.4,'855135')
    cyl(V(0,-.56,.397),Z,.144,.008,'fac180')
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
 H,D,N,arms,T,U,F,roll,g,release,frac,saw=sample(t)
 up=t>=10.5
 u=min(12,t-10.5) if up else min(t,10)
 row=runs[int(up)][round(u*20)]
 project=cam(-1.19 if not up else -1.12,.16,54,V(1.6 if up else .5,0,0),465,658)
 for i in range(-20,21):
    for a,b in [(V(i,-12,0),V(i,12,0)),(V(-20,i,0),V(20,i,0))]:
        d.line([tuple(k[:2]) for k in project(np.stack([a,b]))],'#cedbd6',2)
 mid=0 if up else .378
 for s in [-1,1]:d.line([tuple(k[:2]) for k in project(np.stack([V(-20,mid+s*1.5,0),V(20,mid+s*1.5,0)]))],'#26958c',5)
 im=paint(project,im)
 if not up:
    inset=paint(cam(-1.49,.09,132,V(0,-.56,0),200,318),Image.new('RGB',im.size,'#dce7e4'),True)
    im.paste(inset.crop((50,366,750,664)),(50,366))
 d=ImageDraw.Draw(im)
 rect(0,0,W,74,'#123542');text(25,36,'ОНАР  /  19',23,'#f9b43c')
 text(220,36,'Подъём с опорой на кисти' if up else 'Перешагивание пня  •  400 мм',22,'white')
 text(817,36,'%04.1f с'%u,19,'#9cddd1')
 if not up:
    rect(25,148,375,183,'#123542')
    text(40,165,'Правая стопа  /  шина убрана',16,'white')
 else:
    text(40,133,'Упор на одну кисть',17)
    text(40,177,'%.1f кН'%row[8],29,'#137975')
    text(40,222,'Дерево отпущено',16)
 rect(0,705,960,768,'white')
 rect(0,703,960*u/(12 if up else 10),708,'#0c817d')
 text(23,738,'Стопа  %.1f кПа'%row[10],17)
 text(263,738,'Высота таза  %.2f м'%H[2],17)
 text(555,738,'Дорога  3 м',17)
 text(744,738,'Расчёт  /  × 2',16,'#397468')
 return im.resize((960,768),Image.Resampling.LANCZOS)
def frame(i):render(i*.1).save('frames/%03d.png'%i,compress_level=1)
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as pool:pool.map(frame,range(231))
