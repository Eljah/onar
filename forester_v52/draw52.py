from assemble import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
s=assemble()
ink='#13354d';green='#00756a';gold='#cc632b';gray='#61798a';bg='#f6f9fc'
@lru_cache(None)
def font(n,b):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
titles=['Подтягивание стоп и отрыв локтей','Перекат на спинной раме','Перенос веса на таз','Подъём таза на руках и ногах','Шаги к корпусу','Перенос первой руки через верх','Возврат на тазовую опору','Перенос второй руки через верх','Наклон с вытянутыми руками','Отрыв таза на двух ногах','Разгибание до стойки']
def frame(i):
 p,j,h,b,k,seat=s[i,:6];p=int(p);v=s[i,6:].reshape(3,4,3)
 im=Image.new('RGB',(1060,700),bg);g=ImageDraw.Draw(im)
 def text(x,y,t,n=16,c=ink,bold=False):g.text((x,y),t,font=font(n,bold),fill=c)
 def pt(z,y):return round(385+49*z),round(605-49*y)
 def xy(q):return pt(q[2],q[1])
 def loc(x,z,t=h):
    a=np.radians(t)
    return pt(v[0,2,2]-x*np.sin(a)+z*np.cos(a),v[0,2,1]+x*np.cos(a)+z*np.sin(a))
 text(26,14,'ОНАР 52    /    Подъём со спины',26,ink,True)
 text(26,56,titles[p],19,green,True)
 g.line((24,605,713,605),ink,2)
 for j0 in range(2,11,2):
    y=pt(0,j0)[1];g.line((24,y,713,y),'#e1e9ef',1);text(26,y-18,str(j0)+' м',12,gray)
 g.line([loc(-1.76,.15),loc(-2.045,.9),loc(-2.045,4.97)],gray,6)
 g.line([loc(-1.28,-.19,b),loc(0,0),loc(-.35,2.8),loc(-1.98,3.7)],gray,13)
 g.polygon([loc(x,z,b) for x,z in [(-1.41556,-.33085),(-1.13556,-.33085),(-1.13556,-.05085),(-1.41556,-.05085)]],gold)
 for j0 in [2,3,1,0]:
    col=ink if j0>=2 else green
    x,y=xy(v[2,j0])
    if j0>=2:g.rectangle((x-76,y,x+76,y+24),'#bed0dd',ink,2)
    else:g.ellipse((x-23,y-23,x+23,y+23),'#d5efea',col,3)
    g.line([xy(q) for q in v[:,j0]],col,11)
    for q in v[:,j0]:
        x,y=xy(q);g.ellipse((x-6,y-6,x+6,y+6),'white',col,3)
 for m,(label,val) in enumerate([('Высота оси таза',f'{v[0,2,1]:.2f} м'),('Угол корпуса к горизонту',f'{h:.1f}°'),('Сгибание в пояснице',f'{h-b:.1f}°'),('Нагрузка на опору таза',f'{seat:.0f} кН'),('Загрузка конечностей',f'{k*100:.1f} %')]):
    text(745,132+m*93,label,16,gray);text(745,155+m*93,val,25,gold if m==3 and seat>1 else ink,True)
 for n in range(11):g.rectangle((28+92*n,630,112+92*n,635),green if n<=p else '#d1dfe7')
 text(27,655,'Схема сбоку. Темп условный. Загрузка показана по наиболее нагруженному суставу конечностей.',15,gray)
 return im.quantize(colors=48)
ids=[];dur=[]
for p,step in enumerate([9,10,10,13,10,3,3,3,3,3,5]):
 ii=np.flatnonzero(s[:,0]==p)
 for i in np.unique(np.r_[ii[::step],ii[-1]]):
    ids.append(i);dur.append(1900 if i==len(s)-1 else 600 if i==ii[0] else 95)
pics=[frame(i) for i in ids]
pics[0].save('rise52.gif',save_all=True,append_images=pics[1:],loop=0,duration=dur)
