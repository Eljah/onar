from compact import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n*2)
cases=[mesh(2,0),mesh(.60,.36)]
W,H=1600,1040
def frame(deg):
 rad=deg*pi/180
 im=Image.new('RGB',(W,H),'#eef3f4');d=ImageDraw.Draw(im)
 def text(x,y,s,n=16,c='#163443'):
    d.text((x*2,y*2),s,font=font(n),anchor='mm',fill=c)
 d.rectangle((0,0,W,144),'#143544')
 text(400,23,'ОНАР    /    Проверка поворота в полосе 3 м',21,'white')
 text(400,52,'Вид со стороны стоп     •     Угол крена %d°     •     %s'%(deg,'На животе' if deg==180 else 'На спине' if deg==0 else 'На боку' if deg==90 else 'Промежуточная поза'),14,'#a1dfd6')
 for idx,(tri,col) in enumerate(cases):
    x=200+400*idx
    text(x,96,['v12   /   Конечности вытянуты','v13   /   Компактный корпус'][idx],16)
    q=tri@np.array([[0,0,1],[cos(rad),-sin(rad),0],[-sin(rad),-cos(rad),0]])
    width=np.ptp(q[:,:,0]);s=202
    q[:,:,0]=(q[:,:,0]-(q[:,:,0].min()+q[:,:,0].max())/2)*s+x*2
    q[:,:,1]=(q[:,:,1]-q[:,:,1].max())*s+844
    for b in (-303,303):
        z=x*2+b
        d.rectangle((z-2,227,z+2,848),'#c46650')
    d.line((x*2-367,845,x*2+367,845),'#617680',4)
    ar=np.array(im);depth=np.full((H,W),-1e7,'f')
    q=np.ascontiguousarray(q,'f');rgb=np.ascontiguousarray(col,'uint8')
    a.draw(W,H,len(q),q.ctypes.data,rgb.ctypes.data,depth.ctypes.data,ar.ctypes.data)
    im=Image.fromarray(ar);d=ImageDraw.Draw(im)
    text(x,446,('%.3f м    /    %+.0f мм на сторону'%(width,500*(3-width))).replace('.',','),16,'#087367' if width<=3 else '#bd4028')
 text(400,492,'Проверка габарита с центрированием на каждом угле. Движение опор не рассчитано.',13)
 return im.resize((800,520),Image.Resampling.LANCZOS)
frames=[frame(i) for i in range(180,-1,-2)]
frames[0].save('results/ONAR-roll.gif',save_all=True,append_images=frames[1:],duration=[1100 if i in [0,45,90] else 100 for i in range(91)],loop=0)
frames[59].save('/tmp/compare.png')
