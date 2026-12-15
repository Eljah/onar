from power import *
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
runs=[cycle(),cycle(-1.52,110)]
def sample(t):
 a=runs[int(t>=6)]
 j=600+round((t%6)/a['dt'])
 H=a['H'][j]
 H0,D,N,arms,T,U,F,roll,g,release,frac,saw=a['tmp']
 shift=H-H0
 new=[]
 for i,x in enumerate(arms):
    new.append((a['B'][j,i],a['K'][j,i],a['A'][j,i],*[point+shift for point in x[3:9]],*x[9:]))
 return H,D,N,new,T+shift,U,F,roll,g,release,a['w'][j],a['A'][j,0]+V(1.67,.035,-.31)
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
 panel(0,0,[1.1,1.12,.75],gray)
 panel(-.955,1.91,[1.19,.92,2.98],teal)
 panel(-.955,2.82,[1.24,1, .38],gold)
 panel(-.52,2.82,[1.18,.8,.42],navy)
 panel(-.45,3.43,[.6,.65,.86],teal)
 for j in range(6):panel(-1.55,1+j*.27,[.12,.95,.14],navy)
 panel(0,4.175,[1.15,1.1,1.55],teal)
 panel(0,4.32,[1.21,1.14,.53],black);panel(0,4.86,[1.19,1.16,.18],gold)
 cyl(H+2.8*D,Y,.26,2.09,gray)
 for i,(B,K,A0,S,E,P,Q,M,C,_,dist,beta) in enumerate(arms):
    s=2*i-1
    for p,q,rr in [(B,K,.24),(K,A0,.22)]+[(S,E,.18),(E,M,.15)]:
        rod(p,q,rr,navy);rod(p*.85+q*.15,p*.36+q*.64,rr*1.08,gray)
    for o in [B,K,A0]+[S,E,M]:
        cyl(o,Y,.24,.34,gold);cyl(o+.175*s*Y,Y,.155,.035,navy)
    normal=unit(np.cross(B-A0,X))
    up=np.cross(X,normal)
    for direction in [-1,1]:
        barloc=B+normal*.365*s+direction*.286*up
        cyl(barloc,X,.12,2.64,teal)
        cyl(barloc+X*1.32,X,.12,.04,gold)
    cyl(B+.365*s*normal,normal,.27,.17,gold)
    cyl(B+.45*s*normal,normal,.13,.024,navy)
    cyl(A0+.31*s*normal,normal,.18,.13,gold)
    box(A0-.428*Z,[3.10,1.07,.144],navy)
    for j in [-1,0,1]:box(A0+X*j-.34*Z,[.86,1.07,.08],teal)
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
 foot=arms[0][2]
 o,v=bar(0,foot)
 for sign in [-1,1]:box(o-.325*Y+sign*.066*Z,[.26,.85,.05],teal)
 box(o-.325*Y-.11*X,[.065,.85,.18],navy)
 cyl(o+.115*Z,Z,.085,.29,gold)
 box(saw,[.65,.11,.016],steel,v,np.cross(Z,v),Z)
 cyl(o+.65*v,Z,.055,.016,gold)
 if body:return np.concatenate(polys)
 if t>=6:
    for k in range(18):cyl(T+U*(k+.5)*length/18,U,rad((k+.5)*length/18),length/18+.003,'9e5b35')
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
 back=t>=6
 u=t%6
 a=runs[int(back)]
 j=600+round(u/a['dt'])
 dist=abs(H[0]-a['H'][600,0])
 project=cam(-1.12,.15,50,X*H[0],470,661)
 for i in range(-42,42):
    for v,b in [(V(i,-9,0),V(i,9,0)),(V(-42,i,0),V(42,i,0))]:
        d.line([tuple(k[:2]) for k in project(np.stack([v,b]))],'#cedbd6',2)
 for s in [-1,1]:d.line([tuple(k[:2]) for k in project(np.stack([V(-40,s*1.5,0),V(40,s*1.5,0)]))],'#26958c',5)
 for m in range(-38,39,2):
    x,y=project(np.array([m,-1.5,0]))[:2]/A
    if 20<x<940 and y<684:text(x,y+13,str(m),12,'#49686a')
 im=paint(project,im);d=ImageDraw.Draw(im)
 rect(0,0,W,74,'#123542');text(25,36,'ОНАР  /  22',23,'#f9b43c')
 text(213,36,'Назад со стволом  •  110 кг' if back else 'Вперёд  •  без груза',22,'white')
 text(814,36,'%04.2f с'%u,19,'#9cddd1')
 text(40,139,'Средняя скорость',16)
 text(40,182,'1,52 м/с',30,'#107e79')
 text(40,235,'От начала фрагмента',15)
 text(40,270,'%.2f м'%dist,23)
 text(40,320,'Опора справа',15)
 rect(40,340,210,352,'#c1d3d1');rect(40,340,40+170*max(frac,0),352,'#128a85')
 rect(0,705,960,768,'white')
 rect(0,703,960*u/6,708,'#0c817d')
 text(22,738,'Стопа  %.1f кПа'%a['pressure'][j],17)
 text(252,738,'Расход  %.0f л/мин'%a['flow'][j],17)
 text(550,738,'Дорога  3 м',17)
 text(744,738,'Темп  /  × 1',16,'#397468')
 return im.resize((960,768),Image.Resampling.LANCZOS)
def frame(i):render(i/20).save('frames/%03d.png'%i,compress_level=1)
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as pool:pool.map(frame,range(240))
