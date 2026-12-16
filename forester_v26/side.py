from frame import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def pic(r,t):
 a,H,_,_,_,_,_,d=t
 _,_,wx,ex,F,Ts,Te,Ta,usage,*_=r
 th=radians(a)
 def world(x,z):return (x*sin(th)-z*cos(th),H+x*cos(th)+z*sin(th))
 sx,sz=world(0,2.8)
 ez=sz-sqrt(max(0,1.85**2-(ex-sx)**2))
 if abs(np.hypot(wx-ex,ez-.48)-1.95)>.001:ez=2*sz-ez
 assert abs(np.hypot(wx-ex,ez-.48)-1.95)<.001
 r2=d*d+(H-.5)**2+.13**2
 l=sqrt((6.25-r2/4)/r2)
 k=d/2+l*(H-.5);z=(H+.5)/2+l*d
 ink='#19394a';teal='#008780';gold='#ec932d';paper='#f7f7f3'
 im=Image.new('RGB',(960,570),paper);p=ImageDraw.Draw(im)
 def label(x,y,s,n=16,c=ink):p.text((x,y),s,c,font(n))
 def pt(x,y):return (int(520+68*x),int(432-68*y))
 p.rectangle((0,0,960,52),ink);label(20,12,'ОНАР   /   26      Опора руками за плечами',21,'white')
 label(800,12,f'{int(a)}° / 53°',21,gold)
 for b in boxes+[('head',0,0,0,4.175,1.21,1.16,1.55)]:
    _,_,x,y,u,dx,dy,du=b
    p.polygon([pt(*world(x+i*dx/2,u+j*du/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],fill='#bfd1d3',outline=ink)
 def links(points,color,w):
    p.line([pt(*v) for v in points],color,w)
    for v in points:
        x,y=pt(*v);p.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),color,ink,2)
 links([(sx,sz),(0,H),(k,z),(d,.5)],ink,26)
 links([(sx,sz),(ex,ez),(wx,.48)],teal,22)
 p.rectangle([pt(d-1.55,.39),pt(d+1.55,0)],ink)
 p.rectangle([pt(wx-.2,.48),pt(wx+.2,0)],teal)
 p.line((20,433,940,433),ink,3)
 for x in [wx,d+Ta/(31345*.00981/2-F)]:
    u,v=pt(x,0);p.line((u,v,u,v-44),gold,5);p.polygon([(u-8,v-40),(u+8,v-40),(u,v-54)],gold)
 label(22,451,f'На кисть   {F:.1f} кН          Плечо   {Ts:.1f} кН·м          Локоть   {Te:.1f} кН·м',20)
 label(22,495,'Вид сбоку. Руки вынесены наружу на 365 мм с каждой стороны. Стрелки — реакции опор.',16)
 label(22,526,'Показаны отдельные статические позы с подвижными контактами. Таз принят за начало по горизонтали.',14)
 return im
p=np.loadtxt('results/push.csv',delimiter=',',skiprows=1)[::2]
t=np.genfromtxt('results/seat.csv',delimiter=',',skip_header=1)
frames=[pic(r,t[int(r[0])]) for r in p]
frames[0].save('results/ONAR26-push.gif',save_all=True,append_images=frames[1:],duration=[1000]+[100]*52+[2000],loop=0)
