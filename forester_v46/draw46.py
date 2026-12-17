from PIL import Image, ImageFont, ImageDraw
import numpy as np
a=np.loadtxt('path.csv',skiprows=1,delimiter=',')
v=np.loadtxt('points.csv',skiprows=1,delimiter=',').reshape(-1,3,4,3)
ink='#143650';teal='#00786b';red='#bd4b20';gray='#8096a5'
def frame(i):
 im=Image.new('RGB',(1000,560),'#f6f9fc');g=ImageDraw.Draw(im)
 def text(x,y,t,n=16,col=ink,bold=False):
    g.text((x,y),t,font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n),fill=col)
 p,h,e=a[i,:3];J,K,D=v[i]
 text(24,15,'ОНАР 46    /    Перекат и перестановка кистей',24,ink,True)
 text(24,62,{5:'Подъём на двух руках',6:'Продолжение подъёма',7:'Перенос первой кисти',8:'Перенос второй кисти'}[p],19,red,True)
 text(425,62,f'Наклон   {h:.2f}°        Зазор под локтями   {e*1000:.0f} мм',18)
 def pt(z,y):return (round(410+87*z),round(372-87*y))
 def xy(q):return pt(q[2],q[1])
 def loc(x,z):
    c=np.cos(np.radians(h));s=np.sin(np.radians(h))
    return pt(J[2,2]-x*s+z*c,J[2,1]+x*c+z*s)
 g.line((25,373,975,373),fill=ink,width=2)
 def arc(t):
    b=np.radians(5);u=np.radians(max(5,t))
    return loc(-2.045+1.5*(np.cos(b)-np.cos(u)),.9+1.5*(np.sin(b)-np.sin(u)))
 g.polygon([loc(-1.925,.49)]+[arc(t) for t in np.linspace(21,5,41)]+[loc(-2.045,4.97),loc(-1.925,4.97)],fill=teal)
 g.polygon([loc(-1.62,-.3),loc(-1.38,-.3),loc(-1.38,.1),loc(-1.62,.1)],fill=red)
 g.line([loc(-1.8,0),loc(0,0),loc(-.35,2.8),loc(-1.98,3.7)],fill=gray,width=13)
 for j in [2,3,1,0]:
    col=red if p==7+j and j<2 else (ink if j in (0,3) else gray)
    if j>=2:
        x,y=xy(D[j]);g.rectangle((x-135,y,x+135,y+43),fill='#bed0dd',outline=col)
    g.line([xy(q) for q in [J[j],K[j],D[j]]],fill=col,width=13)
    for q in (J[j],K[j],D[j]):
        x,y=xy(q);g.ellipse((x-7,y-7,x+7,y+7),'white',col,3)
 for j in ([1,0] if p!=8 else [0,1]):
    x,y=xy(D[j]);g.ellipse((x-42,y-42,x+42,y+42),outline=red if p==7+j else ink,width=3)
 x,y=arc(h);g.ellipse((x-5,y-5,x+5,y+5),fill=red)
 for x,t,f in [(25,'Первая кисть',a[i,13]),(267,'Вторая кисть',a[i,14]),(510,'Обе стопы',a[i,15:17].sum()),(750,'Спинная рама',a[i,17])]:
    text(x,398,t,16);text(x,425,f'{f:.1f} кН',22,teal,True)
 text(25,488,f'Максимальная загрузка суставов   {a[i,10]*100:.1f} %',18,ink,True)
 text(25,517,'Вертикальные реакции. Вид сбоку, условный темп. Красная точка показывает контакт рамы.',15)
 return im.quantize(colors=48)
ids=sorted(set([*range(0,len(a),3),80,81,121,122,162,163,213]))
pics=[frame(i) for i in ids]
pics[0].save('rise46.gif',save_all=True,append_images=pics[1:],loop=0,duration=[1600 if i==213 else 650 if i in [0,80,81,122,163] else 105 for i in ids])
