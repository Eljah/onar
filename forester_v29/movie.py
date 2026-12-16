from steps import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def draw(row):
 t,x,l,y,r,L,R,U,*_=row
 im=Image.new('RGB',(920,490),'#f4f6f4');p=ImageDraw.Draw(im)
 navy='#153344';colors=['#007c77','#bc5422']
 def label(x,y,s,c=navy,n=16):p.text((x,y),s,c,font(n))
 p.rectangle((0,0,920,58),navy);label(20,14,'ОНАР   /   29      Перестановка стоп при опоре на таз','white',21);label(780,16,f'{t:.0f} / 60 с','#ffc056',19)
 label(18,79,'Вид сбоку');label(539,79,'Следы стоп сверху')
 def pt(a,b):return (round(235+60*a),round(388-60*b))
 def line(a,b,c,w):p.line([pt(*a),pt(*b)],c,w)
 for b in boxes:
    n,m,X,Y,Z,dx,dy,dz=b
    if n=='seat':continue
    p.polygon([pt((X+i*dx/2)*p0-(Z+j*dz/2)*q0,H+(X+i*dx/2)*q0+(Z+j*dz/2)*p0) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],'#b5cbd1',navy)
 line((0,H),(-1.04,.14),navy,12);line((0,H),(p1['sx'],p1['sz']),navy,17)
 line((p1['sx'],p1['sz']),(p1['ex'],p1['ez']),navy,10);line((p1['ex'],p1['ez']),(p1['wx'],.48),navy,10)
 line((p1['wx'],.48),(p1['wx'],0),navy,18)
 p.ellipse((164,371,181,388),'#d99628');p.line((10,389,480,389),navy,2)
 for j,(a,b,N) in enumerate([(x,l,L),(y,r,R)]):
    c=colors[j];v=pose(a,0,11,b)
    line((0,H),(v['k'],v['z']),c,13-6*j);line((v['k'],v['z']),(a,.5+b),c,13-6*j)
    line((a,.5+b),(a,.12+b),c,14-6*j)
    line((a-1.55,.15+b),(a+1.55,.15+b),c,16-7*j)
    yy=129+j*127;xx=588+round((a-D)*95)
    p.rectangle((588,yy,883,yy+102),outline='#879fa3',width=2)
    p.rectangle((xx,yy,xx+295,yy+102),c)
    label(xx+10,yy+10,('Левая' if not j else 'Правая')+f'   ·   {N:.1f} кН','white')
    label(xx+10,yy+50,f'Подъём {b*1000:.0f} мм    Сдвиг {(D-a)*100:.0f} см','white',14)
 label(18,411,f'На опоре таза   {U:.1f} кН',navy,20)
 label(540,411,'Контур — исходное положение')
 label(18,454,'Ускоренный показ. Расчёт на горизонтальной жёсткой площадке.',navy,15)
 return im
from feet import p as p1;p0=sin(radians(70));q0=cos(radians(70))
frames=[draw(row) for row in np.loadtxt('feet.csv',delimiter=',',skiprows=1)[::5]]
frames[30].save('/tmp/frame29.png')
frames[0].save('ONAR29.gif',save_all=True,append_images=frames[1:],duration=[700]+[75]*119+[1700],loop=0)
