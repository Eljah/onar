from study import *
from PIL import Image,ImageDraw,ImageFont
def font(n,b=False):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
r=calc(.1)
def frame(i):
 im=Image.new('RGB',(840,540),'#f3f6f6');d=ImageDraw.Draw(im)
 def xy(v):return (round(454+63*v[0]),round(456-63*v[1]))
 def circle(p,rad,col):
    x,y=xy(p);d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=col)
 def line(a,b,c,w):d.line((xy(a),xy(b)),fill=c,width=w)
 def txt(x,y,s,n=16,c='#193449',b=False):d.text((x,y),s,font=font(n,b),fill=c)
 col='#193449';green='#008774';orange='#c05126'
 t=r['clock'][i];B,S,C=[r[k][i] for k in ('B','S','seat')]
 E,J=[p[i] for p in r['arms'][0]];K,A=[p[i] for p in r['legs'][0][:2]]
 txt(30,20,'ОНАР 38    /    Подъём за счёт рук и ног',24,col,True)
 txt(30,58,'Вид сбоку   •   Схема осей суставов   •   Один борт',15)
 for h in range(6):
    y=xy((0,h))[1];d.line((30,y,552,y),fill='#d7dfdf',width=1 if h else 3);txt(5,y-10,str(h),13)
 D=(S-B)/2.8
 line(B,B+4.5*D,col,25);line(B,C,'#9cabb2',11)
 for p,q,c in [(B,K,col),(K,A,col),(S,E,green),(E,J,green)]:
    line(p,q,c,16);circle(p,11,c);circle(p,5,'white')
 for p,force,c,rad in [(C,r['U'][i],'#7c8f98',.14),(J,r['F'][i],green,.48),(A,r['Z1'][i],col,.50)]:
    base=p-[0,rad];line(p,base,c,10);line(base-[.18,0],base+[.18,0],c,9);circle(p,7,c)
    if force>5:
        x,y=xy(base);l=int(16+force*.28)
        d.line((x,y,x,y-l),fill=orange,width=4);d.polygon([(x-6,y-l),(x+6,y-l),(x,y-l-10)],fill=orange)
 txt(565,103,f"{t+184:.0f} с    /    {r['a'][i]:.1f}°",23,col,True)
 stage='Перестановка кистей' if t<0 or 32<=t<=44 or 76<=t<=84 else ('Подъём корпуса' if 6<=t<=26 or 50<=t<=70 or t>=94 else 'Передача веса')
 txt(565,145,stage,18,green,True)
 for j,(title,key) in enumerate([('Кисть','F'),('Стопа','Z1'),('Опора таза','U')]):
    y=203+69*j;f=r[key][i]
    txt(565,y,title);txt(708,y,f'{f:.1f} кН',16,col,True)
    d.rectangle((565,y+28,800,y+37),fill='#dce5e6');d.rectangle((565,y+28,565+max(0,f)*.69,y+37),fill=orange)
 txt(565,424,'Момент в шарнире таза',15);txt(565,450,f"{r['torque'][i]:.1f} кН·м",20,col,True)
 txt(30,500,'Стрелки показывают вертикальные реакции. Контуры оборудования опущены.',15)
 return im
if __name__=='__main__':
 frames=[frame(i).quantize(colors=32) for i in range(1600,2841,16)]
 frames[0].save('lift38.gif',save_all=True,append_images=frames[1:],duration=170,loop=0,optimize=True)
 frames[25].save('phase.png')
