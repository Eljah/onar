from soil import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
ink='#153649';green='#037c74';orange='#c65320';gold='#ffc55c'
def frame(r,i):
 t,a,H,bx,U,F,Q,L,R,cy,M=r['y'][i,:11]
 im=Image.new('RGB',(960,570),'#f3f6f5');p=ImageDraw.Draw(im)
 def txt(x,y,s,c=ink,n=16):p.text((x,y),s,c,font(n))
 def pt(x,z):return round(381+x*40),round(490-z*40)
 def line(A,B,c,w):p.line([pt(*A),pt(*B)],c,w)
 def dot(A,rad,c):
    x,y=pt(*A);p.ellipse((x-rad,y-rad,x+rad,y+rad),c,ink,2)
 p.rectangle((0,0,960,56),ink);txt(20,12,'ОНАР   /   32      Со спины до стойки','white',22);txt(785,15,f'{t:.0f} / 348 с',gold,18)
 for u in range(0,11,2):
    line((-8.5,u),(4,u),'#d6e2e4',1);txt(5,pt(0,u)[1]-8,str(u)+' м',ink,12)
 line((-8.5,0),(4,0),ink,3)
 def body(x,z):return bx+x*r['si'][i]-z*r['co'][i],H+x*r['co'][i]+z*r['si'][i]
 for name,m,x,l,z,dx,dl,dz in boxes[:-1]:
    p.polygon([pt(*body(x+j*dx/2,z+k*dz/2)) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]],'#b5cfd8',ink)
 B,S,T=[r[k][i] for k in ['B','S','seat']]
 line(B,S,ink,14);line(B,T,'#926220',8);dot(T,6,gold)
 dot(B,20,'#e6bf72')
 line(body(.5,-.76+.50*radians(r['y'][i,19])),body(.5,1.5),'#9c6c26',5)
 line(body(.5,1.50),body(.5,2.90),ink,14)
 for side,c in [(1,'#62488d'),(0,green)]:
    K,A,_=r['legs'][side];K=K[i];A=A[i]
    line(B,K,c,13-5*side);line(K,A,c,12-4*side)
    line(A,A-[0,.33],c,8);line(A-[1.55,.38],A+[1.55,-.38],c,9 if side else 6)
    dot(K,5,'white');dot(A,5,'white')
 E,J=[v[i] for v in r['arms'][0]]
 line(S,E,orange,10);line(E,J,orange,9);line(J,J-[0,.48],orange,7)
 line(J-[.15,.48],J+[.15,-.48],orange,4)
 for z in [E,J,S]:dot(z,5,'white')
 dot(B,8,gold)
 p.rectangle((564,70,945,510),'white')
 stage=['Подъём корпуса','Опора на таз','Перенос левой стопы','Перенос правой стопы','Перенос кистей','Наклон вперёд','Перенос веса на руки','Подъём таза','Разгрузка рук','Выход в стойку'][np.searchsorted([90,100,130,160,184,224,234,268,276],t,side='right')]
 txt(579,88,stage,green,19)
 for j,(k,v) in enumerate([('Высота таза',f'{H:.2f} м'),('Корпус к горизонту',f'{a:.1f}°'),('Момент опоры таза',f'{M:.1f} кН·м')]):
    txt(580,135+j*34,k);txt(813,135+j*34,v)
 txt(580,250,'Вертикальные реакции',ink,17)
 for j,(k,v,c) in enumerate([('Таз',U,'#9e6c19'),('Обе руки',2*F,orange),('Левая стопа',L,green),('Правая стопа',R,'#62488d')]):
    z=291+j*52;txt(580,z,k,c);txt(813,z,f'{v:.1f} кН',c)
    p.rectangle((580,z+24,917,z+33),'#dfeaed');p.rectangle((580,z+24,580+max(0,v),z+33),c)
 txt(24,530,'33 186 кг    /    Твёрдое ровное основание    /    Проекция сбоку    /    Начальная поза задана',ink,16)
 return im
if __name__=='__main__':
 r=cycle(.1);ims=[frame(r,i) for i in range(0,3481,20)]
 pal=ims[0].quantize(colors=112)
 ims=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in ims]
 ims[0].save('first.png');ims[116].save('example.png')
 ims[0].save('ONAR32.gif',save_all=True,append_images=ims[1:],duration=[900]+[110]*173+[1400],loop=0)
