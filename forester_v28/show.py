from next import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def pic(row):
 t,a,fx,fz,cop,mu,ts,te,tw,th,pk,ta,F,Q,phase,U,*_=row
 r=cycle(t);wz=r['wz']
 title=['Подъём со спины','Перенос веса на таз','Перестановка обеих кистей','Разгрузка таза','Поворот корпуса до вертикали'][int(phase)]
 H,d,k,z,sx,sz,ex,ez,wx,si,co=[r[n] for n in 'H d k z sx sz ex ez wx si co'.split()]
 ink='#173247';teal='#00817b';gold='#ed9628';paper='#f6f7f2'
 im=Image.new('RGB',(960,600),paper);p=ImageDraw.Draw(im)
 def label(x,y,s,n=16,c=ink):p.text((x,y),s,c,font(n))
 def pt(x,y):return (round(700+55*(x-d)),round(447-55*y))
 def world(x,h):return pt(x*si-h*co,H+x*co+h*si)
 p.rectangle((0,0,960,55),ink);label(20,13,'ОНАР  /  28     '+title,22,'white')
 label(605,13,f'{t:.0f} с   /   170 с          {a:.1f}°',21,gold)
 for x in range(-9,3):
    u,v=pt(x+d,0);p.line((u,70,u,447),'#e1e7e3')
 from pack import saddles
 for b in boxes+saddles+[('head',0,0,0,4.175,1.21,1.16,1.55)]:
    n,_,x,y,h,dx,dy,dh=b
    if n=="seat":continue
    p.polygon([world(x+i*dx/2,h+j*dh/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],fill=('#61839a' if n.startswith(('runner','cross','pad')) else '#bfd1d3'),outline=ink)
 def links(points,color,w):
    p.line([pt(*v) for v in points],color,w)
    for v in points:
        x,y=pt(*v);p.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),color,ink,2)
 links([(sx,sz),(0,H),(k,z),(d,.5)],ink,24)
 links([(sx,sz),(ex,ez),(wx,wz)],teal,20)
 p.rectangle([pt(d-1.55,.39),pt(d+1.55,0)],ink)
 p.rectangle([pt(wx-.2,wz),pt(wx+.2,wz-.48)],teal)
 i,j=world(ax,az)
 p.ellipse((i-8,j-8,i+8,j+8),'#bc4b30',ink,2)
 if U>0:p.line((i,447,i,447-U*.22),'#bc4b30',5)
 p.line((20,448,940,448),ink,3)
 for x,v,h in [(wx,Q,F),(d+cop,fx,fz)]:
    if h<.01:continue
    i,j=pt(x,0);u=i+v*.76;w=j-h*.76;p.line((i,j,u,w),gold,5);p.ellipse((u-5,w-5,u+5,w+5),gold)
 for x in [417,486]:p.line((x,450,x,471),teal,3)
 p.line((417,462,486,462),teal,2);label(500,451,'1,25 м  •  смещение кистей',16,teal)
 label(25,500,f'На кисть    {F:.1f} кН         На стопу    {fz:.1f} кН          На таз    {U:.1f} кН',20)
 label(25,540,'Боковая проекция. Красным показана тазовая опора. Шаг сетки 1 м.',16)
 label(25,566,'В конце корпус вертикален, обе руки нагружены. Разгибание ног в расчёт не входит.',16)
 return im
data=np.loadtxt('cycle.csv',delimiter=',',skiprows=1)
frames=[pic(data[i]) for i in [*range(0,900,15),*range(900,1300,8),*range(1300,1701,10)]]
for i in [0,85,-1]:frames[i].save(f'/tmp/show28_{i}.png')
frames[0].save('ONAR28.gif',save_all=True,append_images=frames[1:],duration=[700]+[80]*(len(frames)-2)+[1800],loop=0,optimize=True)
