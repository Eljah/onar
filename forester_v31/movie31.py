from uneven import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
navy='#17344a';green='#007869';orange='#bc4d16';gold='#fac558'
def frame(r,i):
 y=r['y'][i];t,a,H,d,angle,U,F=y[:7]
 im=Image.new('RGB',(960,590),'#f4f7f6');p=ImageDraw.Draw(im)
 def txt(x,z,s,c=navy,n=16):p.text((x,z),s,c,font(n))
 def pt(x,z):return round(304+44*x),round(510-44*z)
 def line(A,B,c,w):p.line([pt(*A),pt(*B)],c,w)
 def dot(A,r,c):
    x,z=pt(*A);p.ellipse((x-r,z-r,x+r,z+r),c,navy,2)
 p.rectangle((0,0,960,54),navy);txt(20,11,'ОНАР   /   31      Подъём без роликов', 'white',22);txt(790,14,f'{t+24:.0f} / 188 с',gold,18)
 for u in range(0,11,2):
    line((-6,u),(5,u),'#d8e2e4',1);txt(11,pt(0,u)[1]-8,str(u)+' м',navy,12)
 line((-6,0),(5,0),navy,4)
 def body(x,z):return -d+x*r['si'][i]-z*r['co'][i],H+x*r['co'][i]+z*r['si'][i]
 for name,m,x,l,z,dx,dl,dz in boxes[:-1]:
    p.polygon([pt(*body(x+j*dx/2,z+k*dz/2)) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]],'#b6cfd9',navy)
 B,S,K,A,T=[r[k][i] for k in ('B','S','K','A','seat')]
 line(B,S,navy,17);line(B,T,'#936018',9);dot(T,7,gold)
 line(A,K,green,14);line(K,B,green,15)
 p.rectangle([pt(-1.55,.5),pt(1.55,0)],green,navy)
 for side,c in [(1,'#7b5096'),(0,orange)]:
    E,J=[q[i] for q in r['arms'][side]]
    line(S,E,c,10);line(E,J,c,8);line(J,J-[0,.48],c,7)
    line(J- [.13,.48],J+[.13,-.48],c,5);dot(E,5,'white');dot(J,4,c)
 for z in [A,K,S]:dot(z,6,'white')
 dot(B,9,gold)
 p.rectangle((542,69,943,526),'white')
 stage='Перенос кистей' if t<0 else 'Наклон с опорой на таз' if t<40 else 'Перенос веса на кисти' if t<50 else 'Подъём таза' if t<84 else 'Разгрузка рук' if t<92 else 'Подъём на ногах'
 txt(559,87,stage,green,21)
 for j,(k,v,c) in enumerate([('Высота таза',f'{H:.2f} м',navy),('Наклон от вертикали',f'{a-90:+.0f}°',navy),('Момент опоры таза',f'{y[19]:.1f} кН·м',navy)]):
    txt(559,143+j*38,k,c);txt(806,143+j*38,v,c)
 txt(559,276,'Вертикальные реакции',navy,17)
 for j,(k,v,c) in enumerate([('Таз',U,'#a16d17'),('Обе руки',2*F,orange),('Обе стопы',y[7]+y[8],green)]):
    z=318+j*60;txt(559,z,k,c);txt(817,z,f'{v:.1f} кН',c)
    p.rectangle((559,z+26,916,z+36),'#e3ebed');p.rectangle((559,z+26,559+max(0,v)*357/320,z+36),c)
 txt(20,549,'Жёлтый узел — поворот опоры таза     •     Руки и ноги в боковой проекции совпадают     •     Ровная площадка',navy,14)
 return im
if __name__=='__main__':
 r=calc(.1);ims=[frame(r,i) for i in range(0,1881,10)]
 pal=ims[40].quantize(colors=100)
 ims=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in ims]
 ims[64].save('view.png')
 ims[0].save('ONAR31.gif',save_all=True,append_images=ims[1:],duration=[90]*188+[1500],loop=0)
