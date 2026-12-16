from dynamic import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
knots=np.loadtxt('track.csv',skiprows=1,delimiter=',')[::10]
fn=CubicSpline(knots[:,0],knots[:,1:5])
def pic(row):
 t,a,fx,fz,cop,mu,ts,te,tw,th,pk,ta,F,Q=row
 r=state(a,fn(a),5.15)
 H,d,k,z,sx,sz,ex,ez,wx,si,co=[r[n] for n in 'H d k z sx sz ex ez wx si co'.split()]
 ink='#173247';teal='#00817b';gold='#ed9628';paper='#f6f7f2'
 im=Image.new('RGB',(960,600),paper);p=ImageDraw.Draw(im)
 def label(x,y,s,n=16,c=ink):p.text((x,y),s,c,font(n))
 def pt(x,y):return (round(700+55*(x-d)),round(447-55*y))
 def world(x,h):return pt(x*si-h*co,H+x*co+h*si)
 p.rectangle((0,0,960,55),ink);label(20,13,'ОНАР  /  27      Подъём со спины',22,'white')
 label(605,13,f'{t:.0f} с   /   60 с          {a:.1f}°',21,gold)
 for x in range(-9,3):
    u,v=pt(x+d,0);p.line((u,70,u,447),'#e1e7e3')
 for b in boxes+[('head',0,0,0,4.175,1.21,1.16,1.55)]:
    n,_,x,y,h,dx,dy,dh=b
    p.polygon([world(x+i*dx/2,h+j*dh/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],fill=('#61839a' if n.startswith(('runner','cross','pad')) else '#bfd1d3'),outline=ink)
 def links(points,color,w):
    p.line([pt(*v) for v in points],color,w)
    for v in points:
        x,y=pt(*v);p.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),color,ink,2)
 links([(sx,sz),(0,H),(k,z),(d,.5)],ink,24)
 links([(sx,sz),(ex,ez),(wx,.48)],teal,20)
 p.rectangle([pt(d-1.55,.39),pt(d+1.55,0)],ink)
 p.rectangle([pt(wx-.2,.48),pt(wx+.2,0)],teal)
 p.line((20,448,940,448),ink,3)
 for x,v,h in [(wx,Q,F),(d+cop,fx,fz)]:
    i,j=pt(x,0);u=i+v*.76;w=j-h*.76;p.line((i,j,u,w),gold,5);p.ellipse((u-5,w-5,u+5,w+5),gold)
 for x in [417,700]:p.line((x,451,x,480),teal,3)
 p.line((417,469,700,469),teal,2);p.rectangle((501,452,640,485),paper);label(533,456,'5,15 м',19,teal)
 label(22,500,f'На кисть   {F:.1f} кН          На стопу   {fz:.1f} кН         Требуемое трение   μ = {mu:.3f}',18)
 label(22,543,'Показаны вертикальные нагрузки. Рыжие линии — реакции грунта. Шаг сетки 1 м.',15)
 label(22,567,'При 70° таз остаётся в 1 м от грунта. Отпускание кисти и выход в стойку не подтверждены.',15)
 return im
frames=[pic(q) for q in np.loadtxt('motion.csv',delimiter=',',skiprows=1)[::5]]
frames[-1].save('/tmp/last27.png')
frames[0].save('ONAR27.gif',save_all=True,append_images=frames[1:],duration=[750]+[65]*119+[2200],loop=0,optimize=False)
