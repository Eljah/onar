from rise import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
navy='#163449';green='#007972';orange='#c35320';grey='#d6e1e3'
def frame(r,v):
 t,a,h,d,x,wz,F,Q,Vx,Vz,cop=v[:11]
 im=Image.new('RGB',(880,550),'#f5f7f6');p=ImageDraw.Draw(im)
 def label(x,y,s,c=navy,n=16):p.text((x,y),s,c,font(n))
 def pt(x,z):return round(292+41*x),round(488-41*z)
 def line(A,B,c,w):p.line([pt(*A),pt(*B)],c,w)
 def dot(A,r,c,b=navy):
    x,y=pt(*A);p.ellipse((x-r,y-r,x+r,y+r),c,b,2)
 p.rectangle((0,0,880,54),navy);label(18,12,'ОНАР   /   30     Подъём с опорой на ролики','white',21)
 label(718,15,f'{t:.0f} / 150 с','#ffcc66',18)
 for i in range(0,10,2):
    line((-6,i),(5,i),grey,1);label(8,pt(0,i)[1]-9,str(i)+' м',navy,12)
 p.rectangle((34,488,515,495),navy)
 def body(b,z):return (-d+b*r['si']-z*r['co'],h+b*r['co']+z*r['si'])
 for name,m,b,l,z,db,dl,dz in boxes:
    if name=='seat':continue
    p.polygon([pt(*body(b+i*db/2,z+j*dz/2)) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],'#b0cbd5',navy)
 H=(-d,h);A=(0,.5);K=(r['k']-d,r['z']);S=(r['sx']-d,r['sz']);E=(r['ex']-d,r['ez']);J=(x,wz)
 line(H,body(ax,az),navy,8);dot(body(ax,az),6,navy)
 line(H,S,navy,16);line(A,K,green,13);line(K,H,green,15)
 p.rectangle([pt(-1.55,.5),pt(1.55,0)],green,navy)
 line(S,E,orange,10);line(E,J,orange,9)
 for z in [H,K,A,S,E]:dot(z,6,'white')
 dot(J,19,'#ffce88',orange)
 for u in range(3):
    ang=2*pi*u/3-(min(x,-1.2)+3.37)/.48
    line(J,(x+.43*cos(ang),wz+.43*sin(ang)),orange,2)
 dot(J,4,orange)
 X=v[-1]
 for i in np.arange(.55,2.95,.18):line((X,i),(X,i+.09),navy,1)
 dot((X,3),5,'white')
 dot((cop,.05),5,'#ffe17b')
 p.rectangle((525,68,865,490),'white')
 label(544,85,'Перекат на кистях' if t<70 else 'Разгрузка кистей' if t<78 else 'Подъём на ногах',green,21)
 for i,(k,val,c) in enumerate([('Высота таза',f'{h:.2f} м',navy),('Наклон от вертикали',f'{a-90:+.0f}°',navy),('На одну кисть',f'{F:.1f} кН',orange),('На одну стопу',f'{Vz:.1f} кН',green),('Давление колена',f'{v[15]:.1f} МПа',navy)]):
    label(544,140+i*44,k,navy,15);label(752,139+i*44,val,c,16)
 label(544,374,'Нагрузка на плечо',navy,15);label(766,374,f'{abs(v[12])/68.937:.0%}',orange)
 p.rectangle((544,403,838,414),grey);p.rectangle((544,403,544+294*abs(v[12])/68.937,414),orange)
 label(544,444,'Продольная модель  •  31 695 кг',navy,14)
 label(16,513,'Пунктир — проекция центра масс     •     Жёлтый — центр давления стоп     •     Ровное основание',navy,14)
 return im
if __name__=='__main__':
 rows,y=run(.05)
 ims=[frame(rows[i],y[i]) for i in range(0,len(y),25)]
 ims[56].save('preview.png')
 pal=ims[0].quantize(colors=96);ims=[im.quantize(palette=pal,dither=Image.Dither.NONE) for im in ims]
 ims[0].save('ONAR30.gif',save_all=True,append_images=ims[1:],duration=[110]*120+[1400],loop=0)
