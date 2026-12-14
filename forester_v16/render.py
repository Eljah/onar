from fold import *
import sys,ctypes as ct,os
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from functools import lru_cache
from pathlib import Path
Path('frames').mkdir(exist_ok=True)
draw=ct.CDLL('./raster.so').draw
draw.argtypes=[ct.c_int]*3+[ct.c_void_p]*4
W,D=960,820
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
def scene(t):
 H,arms,tr,saw,g=pose(t)
 polys=[];color=[]
 def part(c,m,col,n=0):
    tri=mesh(n)@m+c;polys.append(tri);color.append(np.broadcast_to(np.frombuffer(bytes.fromhex(col),dtype=np.uint8),(len(tri),3)))
 def box(c,sz,col,f=X,y=Y,u=Z):part(c,np.array([f,y,u])*np.array(sz)[:,None],col)
 def cyl(c,axis,r,L,col,n=16):
    a=unit(axis);p=unit(np.cross(a,Y if abs(a[1])<.9 else Z));part(c,np.array([p*r,np.cross(a,p)*r,a*L]),col,n)
 def rod(p,q,r,col):
    if np.linalg.norm(q-p)>1e-7:cyl((p+q)/2,q-p,r,np.linalg.norm(q-p),col,12)
 box(H,[1.1,1.45,1],gray)
 box(H+Z*1.9-.2*X,[1.4,1.55,3],teal)
 box(H+Z*2.3+.47*X,[.53,1.29,1.3],gold)
 box(H+Z*2.43+.57*X,[.44,1.32,.78],navy)
 for j in range(6):box(H+Z*(1+j*.32)-.81*X,[.46,1.64,.16],navy)
 box(H+Z*4.175,[1.15,1.1,1.55],teal)
 box(H+Z*4.32,[1.21,1.14,.53],black)
 box(H+Z*4.86,[1.19,1.16,.18],gold)
 cyl(H+2.8*Z,Y,.26,2.13,gray)
 for s,(B,K,A0,S,E,M,C,ext) in zip([-1,1],arms):
    if s==1:
        (S,E,P,Q,M,C),angles=shape(t)
        for a,b,level,width,thick,coat in [(S,E,.94,.18,.36,navy),(E,P,1.37,.20,.48,teal),(P,Q,1.15,.20,.48,gold),(Q,M,.93,.18,.28,gray)]:
            a,b=beam(a,b,level);u=unit(b-a)
            box((a+b)/2,[np.linalg.norm(b-a),width,thick],coat,u,Y,np.cross(u,Y))
            box((a+b)/2+Y*width*.501,[np.linalg.norm(b-a)*.64,.004,thick*.45],navy,u,Y,np.cross(u,Y))
        for o,span in [(S,.34),(E,.59),(P,.42),(Q,.42),(M,.25)]:
            cyl(o,Y,.19,span,navy)
            cyl(o+Y*(span/2),Y,.13,.01,gold)
            cyl(o+Y*(span/2+.005),Y,.077,.01,steel)
    for p,q,r in [(B,K,.24),(K,A0,.22)]+([(S,E,.19),(E,M,.16)] if s==-1 else []):
        rod(p,q,r,navy)
        rod(p*.85+q*.15,p*.36+q*.64,r*1.14,gray)
        rod(p*.36+q*.64,p*.30+q*.70,r*1.18,gold)
    for o,r in [(B,.35),(K,.32),(A0,.27)]+([(S,.32),(E,.25),(M,.2)] if s==-1 else []):
        cyl(o,Y,r,.42,gold);cyl(o+.215*s*Y,Y,.72*r,.06,navy);cyl(o+.24*s*Y,Y,.38*r,.04,steel)
    box(A0-.3*Z,[3.1,1.07,.4],navy)
    for j in [-1,0,1]:box(A0+X*j-.14*Z,[.86,1.08,.15],teal)
    rod(M,C+.27*s*Y,.126,steel)
    shut=ramp(t,8.2,9.1)
    if shut>0:
        rr=.09-.006*max(0,min(11,int((C[2]-tr[2]-.19)*12/14.81)))
        for sign in [-1,1]:rod(C+sign*.28*X,C+sign*(.28-(.28-rr)*shut)*X,.049,gray)
    for sign in [-1,1]:
        o=C+.28*s*Y
        for j in range(6):
            ang=(j+1)/6*(1.2+1.53*shut)
            v=C+.28*(X*sign*sin(ang)+Y*s*cos(ang))
            rod(o,v,.066,gold if s<0 else 'd25b24');o=v
        if s==1:rod(C+.21*sign*X,C+.13*sign*X+.1*Z,.045,steel)
 o=arms[0][2]+V(.4,-.44,0)
 rod(o,saw[0]*X+o[1]*Y+.5*Z,.084,gray)
 rod(V(saw[0],o[1],.50),V(saw[0],saw[1],.5),.052,gold)
 rod(V(saw[0],saw[1],.5),saw,.055,navy)
 cyl(saw,Z,.32,.045,steel,32);cyl(saw,Z,.07,.095,navy)
 cyl(V(2.06,0,.095),Z,.09,.19,'975933')
 for j in range(12):cyl(tr+(.19+(j+.5)*14.81/12)*Z,Z,.09-.006*j,14.81/12,'995627',10)
 # Crown envelope. Compress branches toward the front of the cab, then release.
 for j in range(56):
    z=8.68+j*.105
    theta=j*2.39996
    v=X*cos(theta)+Y*sin(theta)
    length=(1.92-.24*(z-8.68))*(.9+.1*sin(j*8.1))
    base=tr+z*Z
    cut=15+11*inverse((z-8.35)/6.65)
    u=max(0,t-cut)
    if u>1.85:continue
    if u>0:base=base+v*.48*u-Z*min(z-.12,4.9*u*u)
    last=base
    for i in range(1,5):
        d=i*.25
        q=base+v*length*d+Z*(.43*d-.27*sin(pi*d))
        if q[2]<10.25 and abs(q[1])<.87 and q[0]<H[0]+.87 and not u:
            q[0]=H[0]+.87
            q[2]+=.3*d
        if np.linalg.norm(q-last)<.002:continue
        rod(last,q,.035 if i==1 else .022,'7a5837')
        if i>=2:
            for b in [-1,1]:
                tip=q+V(-v[1],v[0],0)*b*.22+Z*.22
                rod(last,tip,.104,['266b4f','287854','3a885d','195b46'][j%4])
        last=q
 return np.concatenate(polys),np.concatenate(color)
@lru_cache(None)
def inverse(x):
 a,b=0.,1.
 for i in range(25):
    m=(a+b)/2
    if ease(m)<x:a=m
    else:b=m
 return (a+b)/2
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
 project=cam(1.19,.11,44,V(.66,0,0),290,785)
 for i in range(-15,14):
    for a,b in [(V(i,-15,0),V(i,16,0)),(V(-22,i,0),V(22,i,0))]:
        d.line([tuple(k[:2]) for k in project(np.stack([a,b]))],'#c8d8d0',2)
 im=paint(project,im)
 d=ImageDraw.Draw(im)
 rect(0,0,960,73,'#102f39');text(24,35,'ОНАР   /   16',25,'#ffc365')
 labels=[(0,'Подход к сосне'),(6,'Два захвата на стволе'),(9,'Выдвижение пилы на правой ноге'),(10,'Рез у комля'),(12,'Возврат пилы'),(13,'Подъём ствола на 18 см'),(15,'Снятие ветвей от основания кроны'),(25.6,'Верхний захват у вершины')]
 text(225,36,[s for a,s in labels if t>=a][-1],23,'white')
 rect(576,73,960,820,'#ffffff')
 text(604,111,'РАСКРЫТИЕ ЛЕВОЙ РУКИ',17)
 pts,theta=shape(t)
 rect(599,141,935,559,'#e8f0ec')
 x0=766;z0=350
 ss=340/max(4,np.ptp(pts[:,2]))
 def pt(v):return ((x0+ss*(v[0]-np.mean(pts[:5,0])))*A,(z0-ss*(v[2]-(pts[:,2].min()+pts[:,2].max())/2))*A)
 for j in [0,3,2,1]:
    col=['#1c3642','#16837f','#e79f28','#627f8d'][j]
    d.line([pt(pts[j]),pt(pts[j+1])],fill=col,width=A*16)
 for k,p in enumerate(pts[:5]):
    x,y=pt(p)
    for r,c in [(10,'#153445'),(5,'#f9c05c')]:d.ellipse((x-r*A,y-r*A,x+r*A,y+r*A),fill=c)
 text(612,541,'Вид сбоку   /   масштаб меняется',13)
 text(604,599,'Угол раскрытия',17);text(834,599,'%3.0f°'%np.degrees(theta[3]),20,'#087767')
 text(604,644,'Захват над землёй',17);text(834,644,('%.2f м'%pts[-1,2]).replace('.',','),18,'#087767')
 text(604,694,'Три звена по 2,10 м',18)
 text(604,729,'Кинематика без удара ветвей',15,'#875821')
 rect(604,766,930,772,'#d2e1da');rect(604,766,604+326*t/28,772,'#0f8176')
 return im.resize((W,D),Image.Resampling.LANCZOS)
def frame(j):render(j/5).save('frames/%03d.png'%j,compress_level=1)
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as p:p.map(frame,range(141))
