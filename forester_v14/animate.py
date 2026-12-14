from rise import *
import sys,ctypes as ct,os
from PIL import Image,ImageFont,ImageDraw,ImageFilter
from functools import lru_cache
from pathlib import Path
Path('frames').mkdir(exist_ok=True)
draw=ct.CDLL('./raster.so').draw
draw.argtypes=[ct.c_int]*3+[ct.c_void_p]*4
W,D=960,680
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
offs=np.loadtxt('results/offset.csv',delimiter=',')
def model(t,robot_only=False):
 H,U,F,pairs,_,_=state(t,offs[round(t/dt)])
 polys=[];color=[]
 def part(c,m,col,n=0):
    tri=mesh(n)@m+c;polys.append(tri);color.append(np.broadcast_to(np.frombuffer(bytes.fromhex(col),dtype=np.uint8),(len(tri),3)))
 def box(c,sz,col,f=X,y=Y,u=Z):part(c,np.array([f,y,u])*np.array(sz)[:,None],col)
 def cyl(c,axis,r,L,col,n=16):
    a=unit(axis);p=unit(np.cross(a,Y if abs(a[1])<.9 else Z));part(c,np.array([p*r,np.cross(a,p)*r,a*L]),col,n)
 def rod(p,q,r,col):cyl((p+q)/2,q-p,r,np.linalg.norm(q-p),col,12)
 def panel(x,z,sz,col):box(H+x*F+z*U,sz,col,F,Y,U)
 panel(-1.91,.90,[.06,1.54,2.70],gray)
 panel(0,0,[.82,1.41,.66],gray)
 panel(-.55,.81,[.37,1.38,2.06],gray)
 panel(-.16,1.81,[.88,.84,.32],teal)
 cyl(H+2.8*U,Y,.216,2.13,gray)
 cyl(H,Y,.25,1.32,gray)
 panel(.05,1.61,[.67,.89,2.03],navy)
 panel(-.97,3.03,[1.12,1.52,2.06],teal)
 for i in range(6):panel(-.98,2.45+i*.20,[.76,1.57,.082],navy)
 panel(.26,2.35,[.97,1.07,1.2],gold)
 panel(.46,2.52,[.66,1.11,.61],black)
 panel(.54,2.56,[.52,1.13,.36],'598da1')
 panel(.25,3.23,[.48,.57,.79],gray)
 panel(.42,4.02,[.98,1.1,1.06],teal)
 panel(.47,4.14,[1.01,1.14,.4],navy)
 panel(.76,4.15,[.48,1.16,.13],'91e7dd')
 panel(.42,4.59,[.97,1.13,.11],gold)
 cyl(H+.5*U,F,.39,.85,steel)
 for s in (-1,1):
    y=Y*s
    def mir(v):return v*[1,s,1]
    hip,k,a,p,e,m=pairs[int(s>0)]
    hip=H+.43*y
    for j in range(3):
        o=H+.79*j*U+.41*y
        cyl(o-.99*F,F,.365,.565,teal);cyl(o-1.56*F,F,.29,.55,navy)
        cyl(o-1.32*F,F,.304,.055,steel);cyl(o-1.78*F,F,.30,.05,gold)
    for p0,q0,r in [(hip,k,.245),(k,a,.219),(p,e,.196),(e,m,.166)]:
        rod(p0,q0,r,navy)
        rod(.8*p0+.2*q0,.43*p0+.57*q0,r*1.14,gray)
        rod(.37*p0+.63*q0,.15*p0+.85*q0,r*.94,steel)
        rod(.41*p0+.59*q0,.375*p0+.625*q0,r*1.06,gold)
    for o,r in [(hip,.34),(k,.30),(a,.25),(p,.31),(e,.235)]:
        cyl(o,Y,r,.42,gold)
        cyl(o+.17*y,Y,r*.69,.05,navy);cyl(o+.19*y,Y,r*.38,.045,steel)
    # diagram of the auxiliary knee drive
    d=unit((a-k)*[1,0,1]);r=.5*d
    for o in (hip,k):rod(o+.38*y,o+.38*y+r,.088,gold)
    rod(hip+.38*y+r,k+.38*y+r,.073,steel)
    o=a+.44*(k-a)+.345*y
    cyl(o,Y,.56,.22,teal,28);cyl(o+.12*y,Y,.45,.035,navy,28);cyl(o+.153*y,Y,.32,.045,gray,24)
    cyl(o+.19*y,Y,.13,.04,gold)
    ex,ez=X,Z
    def shoe(x,z,sz,col):box(a+x*ex+(z-.5)*ez,sz,col,ex,Y,ez)
    for x,L in [(-1.20,.68),(0,1.68),(1.20,.68)]:
        shoe(x,.18,[L,1.07,.32],navy)
        shoe(x,.335,[L*.94,1.01,.07],teal)
        for j in range(4):shoe(x+L*(j-1.5)/4,.04,[L/5,1.07,.08],black)
    for x in (-.85,.85):cyl(a+x*ex-.27*ez,Y,.09,1.07,gold)
    cyl(m,Y,.32,.31,teal)
    cyl(m+.16*y,Y,.19,.055,steel)
    rod(m,m-.78*Z,.135,steel)
    box(m-.78*Z,[1.60,.55,.14],gray)
    box(m-.69*Z,[1.30,.46,.07],gold)
    box(m+.35*X-.13*Z,[.64,.51,.62],teal)
    for side in (-1,1):
        o=m+.54*X-.14*Z+.19*side*Y
        rod(o,m+.99*X-.14*Z+side*(.21-.117*(sm((t-16)/1.1)-sm((t-18)/.7)))*Y,.066,gold)
    if s==-1:
        box(m+(.21+.50*(sm((t-17.1)/.55)-sm((t-17.7)/.48)))*X-.54*Z,[.88,.15,.065],steel)
        if 17.1<t<18.1:box(m+.88*X-.54*Z,[.38,.32,.08],gold)
 if not robot_only:
    angle=pi/2*sm((t-18.5)/3.5)
    u=X*sin(angle)+Z*cos(angle)
    foot=point(4.22,.398,-1.01)
    cyl(foot-.199*Z,Z,.095,.398,'754832')
    foot=foot+X*.14*sm((t-18.5)/1.2)-.31*Z*sm((t-21.6)/.4)
    rod(foot,foot+7.6*u,.09,'925f3e')
    for i in range(11):
        z=4.5+i*.27
        cyl(foot+u*z,u,.77-.056*i,.41,'367260' if i%2 else '286353',9)
 return np.concatenate(polys),np.concatenate(color)
@lru_cache(None)
def font(size,bold=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size*A)
@lru_cache(None)
def table(f):return np.genfromtxt('results/'+f+'.csv',delimiter=',',names=True)
def render(t):
    tris,col=model(t)
    az,el=np.radians([-62,12])
    view=np.array([cos(az)*cos(el),sin(az)*cos(el),sin(el)])
    side=np.array([-sin(az),cos(az),0]);up=np.cross(view,side)
    cam=np.array([side,-up,view]).T
    target=-.48+4.58*sm((t-14)/9)-7.05*sm((t-24)/11)
    scale=A*(47-3*sm((t-15)/5)+4*sm((t-25)/12))
    def project(v):return (v-X*target)@cam*scale+[w*.5,h-109*A,0]
    N=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);N=N/np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-8)
    N*=np.where((N@view)<0,-1,1)[:,None]
    c=np.clip(.58+.49*np.maximum(0,N@unit(point(-.5,1,-.6)))+.13*np.maximum(0,N@unit(point(1,.6,.7))),.48,1.2)
    rgb=np.ascontiguousarray(np.minimum(255,col*c[:,None]),np.uint8)
    def paint(im,tri,col):
        ar=np.array(im);z=np.full((h,w),-1e8,'f');q=np.ascontiguousarray(project(tri),'f')
        draw(w,h,len(q),q.ctypes.data,col.ctypes.data,z.ctypes.data,ar.ctypes.data)
        return Image.fromarray(ar)
    im=Image.new('RGB',(w,h),'#edf2f1');dr=ImageDraw.Draw(im)
    def line(a,b,col,sz=1):dr.line([tuple(q[:2]) for q in project(np.stack([a,b]))],col,sz)
    for i in range(-24,23):
        line(point(i,0,-9),point(i,0,11),'#cedad9',2)
    for j in range(-9,12):line(point(-23,0,j),point(22,0,j),'#cedad9',2)
    for s in (-1,1):line(point(-23,0,s*1.5),point(22,0,s*1.5),'#a3b7ba',3)
    shadow=tris-tris[:,:,2:3]*point(-.33,1,-.34)
    mask=paint(Image.new('RGB',(w,h)),shadow,np.full_like(rgb,90)).convert('L').filter(ImageFilter.GaussianBlur(9))
    im=Image.composite(Image.new('RGB',(w,h),'#637b82'),im,mask)
    im=paint(im,tris,rgb);dr=ImageDraw.Draw(im)
    def txt(x,y,s,sz,col='#163341',b=False):dr.text((x*A,y*A),s,fill=col,font=font(sz,b))
    phases=[(0,'Подход к стволу'),(12,'Наклон и захват'),(17,'Рез и освобождение дерева'),(22,'Возврат в стойку'),(24,'Отход от пня'),(36,'Управляемое опускание вперёд'),(41.5,'Опора на руки и стопы'),(45,'Подъём с опорных площадок'),(55,'Возврат в стойку')]
    j=max(i for i,(tt,_) in enumerate(phases) if t>=tt)
    dr.rectangle((0,0,w,80*A),fill='#173644')
    txt(27,10,'ОНАР   /   14      •      РАСЧЁТНЫЙ ЦИКЛ     /     25,35 т      •      ДОРОГА   3 м',14,'#91d7ce',True)
    txt(26,33,phases[j][1],26,'#ffffff',True)
    txt(798,24,'%02d / 56 с'%int(t+.01),24,'#ffc668',True)
    dr.rectangle((0,h-65*A,w,h),fill='#ffffff')
    dr.rectangle((0,h-65*A,t*w/56,h-60*A),fill='#148581')
    row=table('cycle')[round(t/dt)]
    txt(25,636,'Стопа  %.0f кПа       Колено  %.0f кН·м       Опора руки  %.1f кН'%(row['foot_kPa'],row['knee'],row['hand']),18,'#173644',True)
    txt(743,637,'Без расчёта удара',16,'#ad502c',True)
    return im.resize((W,D),Image.Resampling.LANCZOS)
if __name__=='__main__':
    from multiprocessing import Pool
    def write(j):render(j/5).save('frames/%03d.png'%j,compress_level=1)
    with Pool(4) as pool:pool.map(write,range(281))
