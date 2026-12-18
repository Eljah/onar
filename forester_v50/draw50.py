import numpy as np
from PIL import Image,ImageDraw,ImageFont
a=np.loadtxt('rise.csv',delimiter=',',skiprows=1)
v=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
ink='#16364e';teal='#007366';red='#b9431c';gray='#678094'
def frame(i):
 im=Image.new('RGB',(1000,680),'#f5f8fa');g=ImageDraw.Draw(im)
 def txt(x,y,s,n=17,c=ink,b=False):
    g.text((x,y),s,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n),fill=c)
 def pt(z,y):return (round(458+48*z),round(603-48*y))
 def xy(q):return pt(q[2],q[1])
 Y,Z,h,b=a[i,:4]
 def loc(x,z,H=h):
    t=np.radians(H)
    return pt(Z-x*np.sin(t)+z*np.cos(t),Y+x*np.cos(t)+z*np.sin(t))
 txt(25,17,'ОНАР 50    /    Подъём из глубокого приседа',25,ink,True)
 txt(26,58,'Начальная поза задана отдельно. Переход из ОНАР 49 пока не найден.',17,red)
 g.line((24,604,576,604),ink,2)
 g.line([loc(-1.76,.15),loc(-2.045,.9),loc(-2.045,4.97)],teal,7)
 g.line([loc(-1.28,-.19,b),loc(0,0),loc(-.35,2.8),loc(-1.98,3.7)],gray,15)
 for j in [2,0]:
    col=ink if j==2 else teal
    x,y=xy(v[i,2,j])
    if j==2:g.rectangle((x-74,y,x+74,603),'#c4d6e2',ink,2)
    else:g.ellipse((x-23,y-23,x+23,y+23),'#d8eee7',teal,3)
    g.line([xy(q) for q in v[i,:,j]],col,12)
    for q in v[i,:,j]:
        x,y=xy(q);g.ellipse((x-7,y-7,x+7,y+7),'white',col,3)
 x,y=pt(a[i,7],0)
 for t in range(160,604,10):g.line((x,t,x,t+5),'#c28c0b',2)
 g.ellipse((x-5,y-5,x+5,y+5),fill='#c28c0b')
 for j,(title,val) in enumerate([('Высота оси таза',f'{Y:.2f} м'),('Сгибание в пояснице',f'{h-b:.1f}°'),('Момент в пояснице',f'{a[i,8]:+.1f} кН·м'),('Загрузка колена',f'{a[i,12]*100:.1f} %'),('Загрузка голеностопа',f'{a[i,13]*100:.1f} %')]):
    txt(630,135+91*j,title,17,gray);txt(630,159+91*j,val,25,teal,True)
 txt(25,632,'Пунктир показывает проекцию центра масс. Вид сбоку, условный темп.',16)
 return im.quantize(colors=48)
ids=range(0,len(a),2)
pics=[frame(i) for i in ids]
pics[0].save('rise50.gif',save_all=True,append_images=pics[1:],loop=0,duration=[1300 if i in (0,len(a)-1) else 90 for i in ids])
