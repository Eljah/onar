from frame import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
paper='#f2f6f6';ink='#153845';teal='#007e78';bad='#b74330';amber='#ffb63f'
parts=boxes+[('head',0,0,0,4.175,1.21,1.16,1.55)]
def pic(deg):
 im=Image.new('RGB',(860,540),paper);d=ImageDraw.Draw(im)
 def label(x,y,text,col=ink,size=16):d.text((x,y),text,col,font(size))
 d.rectangle((0,0,860,52),ink);label(20,13,'ОНАР   /   25',amber,20);label(201,15,'Поперечный габарит при перевороте','white',18)
 a=radians(deg)
 rot=np.array([[sin(a),cos(a)],[cos(a),-sin(a)]])
 polys=[(np.array(b[2:4])+np.array([[-1,-1],[-1,1],[1,1],[1,-1]])*np.array(b[5:7])/2)@rot.T for b in parts]
 pts=np.vstack(polys);l,h=pts[:,0].min(),pts[:,0].max();width=h-l
 k=78;offset=np.array([261-(l+h)*k/2,470+pts[:,1].min()*k])
 d.rectangle((144,77,378,470),'#dce6e6')
 for x in [144,378]:d.line((x,77,x,470),'#618087',2)
 for j,poly in enumerate(polys):
    xy=poly*[k,-k]+offset
    color=ink if j>=18 else ('#6399ab' if j<4 else amber if j<14 else '#64b6aa')
    if j==len(parts)-1:color=teal
    d.polygon([tuple(v) for v in xy],fill=color,outline='white')
 col=bad if width>3 else teal
 x1=261-width*k/2;x2=261+width*k/2
 d.line((x1,480,x2,480),col,3)
 for x in [x1,x2]:d.line((x,473,x,487),col,3)
 label(176,497,'Дорога  3,00 м',ink,18)
 label(510,88,'Поворот от спины',ink,17);label(510,116,f'{deg}°',ink,34)
 label(510,188,'Необходимая ширина');label(510,216,f'{width:.2f} м',col,34)
 label(510,281,('Выход за габарит' if width>3 else 'Запас по ширине'),ink)
 label(510,307,f'{abs(width-3):.2f} м',col,24)
 label(510,379,'Проекция корпуса без ног',ink,15);label(510,403,'и рук. Центрирование на',ink,15);label(510,427,'каждом угле. Движение',ink,15);label(510,451,'по грунту не задано.',ink,15)
 return im
frames=[pic(i) for i in range(0,181,2)]
frames[45].save('results/ONAR25.png')
frames[0].save('results/ONAR25.gif',save_all=True,append_images=frames[1:],duration=[900 if i in [0,34,45,90] else 75 for i in range(len(frames))],loop=0,optimize=False)
