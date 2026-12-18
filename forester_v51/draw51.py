import numpy as np
from PIL import Image,ImageDraw,ImageFont
a=np.loadtxt('path.csv',delimiter=',',skiprows=1)
v=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
ink='#16364e';teal='#007366';red='#b9431c';gray='#678094'
def frame(i):
 im=Image.new('RGB',(1000,680),'#f5f8fa');g=ImageDraw.Draw(im)
 def txt(x,y,s,n=17,c=ink,b=False):
    g.text((x,y),s,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n),fill=c)
 def pt(z,y):return (round(315+57*z),round(603-57*y))
 def xy(q):return pt(q[2],q[1])
 _,p,yaw,d,r,off,f0,f1,l0,l1,peak=a[i,:11]
 txt(24,16,'ОНАР 51    /    Перенос руки через верх',25,ink,True)
 txt(25,58,['Начальная поза · четыре опоры','Перенос первой руки · три опоры','Поворот корпуса · три опоры'][int(p)],18,teal,True)
 g.line((25,604,590,604),ink,2)
 h=np.radians(74.92+d);s,c=np.sin(h),np.cos(h)
 O=v[i,0,2]
 def local(x,z):
    return pt(O[2]-x*s*np.cos(np.radians(yaw))+z*c,O[1]+x*c*np.cos(np.radians(yaw))+z*s)
 g.line([local(-1.76,.15),local(-2.045,.9),local(-2.045,4.97)],gray,6)
 g.line([xy(O),local(-.35,2.8),local(-1.98,3.7)],gray,13)
 for j in [2,1,0]:
    col=ink if j else teal
    x,y=xy(v[i,2,j])
    if j==2:g.rectangle((x-88,y,x+88,603),'#c4d6e2',ink,2)
    else:g.ellipse((x-27,y-27,x+27,y+27),'#d8eee7',col,3)
    g.line([xy(q) for q in v[i,:,j]],col,11)
    for q in v[i,:,j]:
        x,y=xy(q);g.ellipse((x-6,y-6,x+6,y+6),'white',col,3)
 x,y=pt(-1.36+off,0)
 for t in range(120,604,10):g.line((x,t,x,t+5),'#c28c0b',2)
 g.line((pt(-1.36,0)[0],611,x,611),red,4)
 for j,(title,val) in enumerate([('За краем подошв',f'{off*1000:.0f} мм'),('Нагрузка на вторую кисть',f'{f1:.1f} кН'),('Поворот корпуса',f'{yaw:.1f}°'),('Сгибание в пояснице',f'{d:.2f}°'),('Загрузка суставов',f'{peak*100:.1f} %')]):
    txt(632,128+92*j,title,17,gray);txt(632,154+92*j,val,25,teal,True)
 txt(25,635,'Пунктир показывает проекцию центра масс. Вид сбоку, условный темп.',16)
 return im.quantize(colors=48)
ids=sorted(set([*range(0,len(a),2),1,65,len(a)-1]))
pics=[frame(i) for i in ids]
pics[0].save('swing51.gif',save_all=True,append_images=pics[1:],loop=0,duration=[1500 if i in (0,len(a)-1) else 95 for i in ids])
