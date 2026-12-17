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
 text(24,15,'ОНАР 45    /    Перенос веса на кисти и раму',24,ink,True)
 text(24,62,['Шаг первой ноги','Шаг второй ноги','Подвод рамы','Отрыв локтей'][int(p)-2],19,red,True)
 text(425,62,f'Наклон   {h:.2f}°        Зазор под локтями   {e*1000:.0f} мм',18)
 def pt(z,y):return (round(410+87*z),round(372-87*y))
 def xy(q):return pt(q[2],q[1])
 def loc(x,z):
    c=np.cos(np.radians(h));s=np.sin(np.radians(h))
    return pt(J[2,2]-x*s+z*c,J[2,1]+x*c+z*s)
 g.line((25,373,975,373),fill=ink,width=2)
 g.polygon([loc(-1.925,.39),loc(-1.96,.39),loc(-2.045,.9),loc(-2.045,4.97),loc(-1.925,4.97)],fill=teal)
 g.polygon([loc(-1.87,-.3),loc(-1.63,-.3),loc(-1.63,.1),loc(-1.87,.1)],fill=red)
 g.line([loc(-1.8,0),loc(0,0),loc(-.35,2.8),loc(-1.98,3.7)],fill=gray,width=13)
 for j in [2,3,0]:
    col=red if p==j and j in (2,3) else (ink if j!=2 else gray)
    if j>=2:
        x,y=xy(D[j]);g.rectangle((x-135,y,x+135,y+43),fill='#bed0dd',outline=col)
    g.line([xy(q) for q in [J[j],K[j],D[j]]],fill=col,width=13)
    for q in (J[j],K[j],D[j]):
        x,y=xy(q);g.ellipse((x-7,y-7,x+7,y+7),'white',col,3)
 x,y=xy(D[0]);g.ellipse((x-42,y-42,x+42,y+42),outline=ink,width=3)
 x,y=xy(K[0]);g.ellipse((x-12,y-12,x+12,y+12),outline=teal,width=3)
 x,y=loc(-2.045,.9);g.ellipse((x-4,y-4,x+4,y+4),fill=teal)
 for x,t,f in [(25,'Оба локтя',a[i,11:13].sum()),(267,'Обе кисти',a[i,13:15].sum()),(510,'Обе стопы',a[i,15:17].sum()),(750,'Спинная рама',a[i,17])]:
    text(x,398,t,16);text(x,425,f'{f:.1f} кН',22,teal,True)
 text(25,488,'Вид сбоку. Зелёным показана рама со скосом, оранжевым — нижняя накладка.',16)
 text(25,517,'Нагрузки вертикальные. Движение показано в условном темпе.',15)
 return im.quantize(colors=48)
ids=sorted(set([*range(0,len(a),3),142,143,263]))
pics=[frame(i) for i in ids]
pics[0].save('rise45.gif',save_all=True,append_images=pics[1:],loop=0,duration=[1600 if i==263 else 650 if i in [0,142,143] else 90 for i in ids])
