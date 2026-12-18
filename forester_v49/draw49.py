from PIL import Image, ImageFont, ImageDraw
import numpy as np
a=np.loadtxt('path.csv',skiprows=1,delimiter=',')
v=np.loadtxt('points.csv',skiprows=1,delimiter=',').reshape(-1,3,4,3)
ink='#143650';teal='#00786b';red='#bd4b20';gray='#8096a5'
b=np.loadtxt('balance.csv',skiprows=1,delimiter=',')
def frame(i):
 im=Image.new('RGB',(1000,560),'#f6f9fc');g=ImageDraw.Draw(im)
 def text(x,y,t,n=16,col=ink,bold=False):
    g.text((x,y),t,font=ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n),fill=col)
 p,h,e=a[i,:3];J,K,D=v[i]
 text(24,15,'ОНАР 49    /    Подтягивание ног и перенос кистей',24,ink,True)
 text(24,62,{2:'Шаг первой ногой',3:'Шаг второй ногой',9:'На четырёх опорах',6:'Опора на таз',7:'Перенос первой кисти',8:'Перенос второй кисти'}[p],19,red,True)
 text(355,62,f'Наклон   {h:.2f}°',18);text(705,62,f'Боковой наклон   {a[i,-1]:.2f}°',18)
 def pt(z,y):return (round(555+54*z),round(372-54*y))
 def xy(q):return pt(q[2],q[1])
 def loc(x,z):
    c=np.cos(np.radians(h));s=np.sin(np.radians(h))
    return pt(J[2,2]-x*s+z*c,J[2,1]+x*c+z*s)
 g.line((25,373,975,373),fill=ink,width=2)
 def arc(t):
    b=np.radians(5);u=np.radians(max(5,t))
    return loc(-2.045+1.5*(np.cos(b)-np.cos(u)),.9+1.5*(np.sin(b)-np.sin(u)))
 g.line([arc(t) for t in np.linspace(36,5,41)]+[loc(-2.045,4.97)],fill=teal,width=6)
 g.polygon([loc(x,z) for x,z in [(-1.41556,-.33085),(-1.13556,-.33085),(-1.13556,-.05085),(-1.41556,-.05085)]],fill=red)
 g.line([loc(-1.275,-.19),loc(0,0),loc(-.35,2.8),loc(-1.98,3.7)],fill=gray,width=12)
 for j in [2,3,1,0]:
    col=red if (p==7+j and j<2) or (p==j and j>=2) else (ink if j in (0,3) else gray)
    if j>=2:
        x,y=xy(D[j]);g.rectangle((x-85,y,x+85,y+28),fill='#bed0dd',outline=col)
    g.line([xy(q) for q in [J[j],K[j],D[j]]],fill=col,width=13)
    for q in (J[j],K[j],D[j]):
        x,y=xy(q);g.ellipse((x-7,y-7,x+7,y+7),'white',col,3)
 for j in ([1,0] if p!=8 else [0,1]):
    x,y=xy(D[j]);g.ellipse((x-26,y-26,x+26,y+26),outline=red if p==7+j else ink,width=3)
 x,y=loc(-1.41556,-.33085) ;g.ellipse((x-5,y-5,x+5,y+5),fill=red)
 x=pt(b[i,2],0)[0];edge=pt(b[i,3],0)[0]
 for y in range(123,370,10):g.line((x,y,x,y+5),fill='#c88c0a',width=3)
 g.line((edge,380,x,380),fill=red,width=3)
 text(670,175,'До края подошвы',17)
 text(670,202,f'{b[i,4]*1000:.0f} мм',25,red,True)
 for x,t,f in [(25,'Первая кисть',a[i,13]),(267,'Вторая кисть',a[i,14]),(510,'Обе стопы',a[i,15:17].sum()),(750,'Тазовая опора',a[i,17])]:
    text(x,398,t,16);text(x,425,f'{f:.1f} кН',22,teal,True)
 text(25,488,f'Максимальная загрузка суставов   {a[i,10]*100:.1f} %',18,ink,True)
 text(25,517,'Вид сбоку. Золотая линия — проекция центра масс. Вертикальные реакции при μ = 0,51.',15)
 return im.quantize(colors=48)
ids=sorted(set([*range(0,len(a),3),13,26,36,52,227]))
pics=[frame(i) for i in ids]
pics[0].save('rise49.gif',save_all=True,append_images=pics[1:],loop=0,duration=[1600 if i==227 else 650 if i in [0,26,52] else 105 for i in ids])
