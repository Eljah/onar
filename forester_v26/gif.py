from recover import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
ink='#173747';paper='#f4f6f4';teal='#047e7b';bad='#b64022';gold='#f2ad36'
P=parts([4,16,80]);z=widths(P);start=-1.5-z[0,1]
def pic(i):
 im=Image.new('RGB',(960,510),paper);d=ImageDraw.Draw(im)
 def label(x,y,s,c=ink,n=16):d.text((x,y),s,c,font(n))
 a,lo,hi,span,H,S,*_=z[i];q=radians(a)
 rot=np.array([[sin(q),cos(q)],[cos(q),-sin(q)]])
 d.rectangle((0,0,960,54),ink);label(20,14,'ОНАР   /   26',gold,20);label(225,14,'Поворот со спины на бок   •   проекция вдоль корпуса','white',18)
 label(857,11,f'{a:.0f}°',gold,23)
 for center,title,shift in [(225,'Центрирование в каждой позе',-(hi+lo)/2),(660,'Перекат без скольжения',start+S)]:
    label(center-181,72,title)
    k=84;origin=np.array([center+k*shift,379-H*k])
    d.rectangle((center-126,107,center+126,379),'#dfeae9')
    for x in [center-126,center+126]:d.line((x,107,x,379),'#709994',2)
    for b in core:
        pts=rect(b[2],b[3],b[5]/2,b[6]/2)@rot.T*[k,-k]+origin
        c=gold if b[0].startswith('vessel') else (bad if b[0].startswith('pad') else ('#668899' if b[0].startswith(('ASA','engine_cooling')) else teal))
        order=[0,1,2,3]
        d.polygon([tuple(pts[j]) for j in order],fill=c,outline=paper)
    pts=hull(P)@rot.T*[k,-k]+origin
    d.line([tuple(t) for t in pts]+[tuple(pts[0])],ink,2)
    d.line((center-186,380,center+182,380),ink,2)
    extra=max(0,shift+hi-1.5,-1.5-shift-lo)
    label(center-151,396,f'Выход за край   {extra:.2f} м' if extra else f'Габарит   {span:.2f} м',bad if extra else teal,18)
    if extra:d.line((center+126,386,center+int(k*(shift+hi)),386),bad,5)
 label(26,451,'Светлая полоса — дорога 3 м. Контур включает сложенные ноги и вытянутые руки.',ink,15)
 label(26,477,'Голеностоп 80° — расчётный вариант. Слева требуется боковое смещение относительно грунта.',ink,14)
 return im
frames=[pic(i) for i in range(0,901,10)]
frames[-1].save('results/ONAR26.png')
frames[0].save('results/ONAR26.gif',save_all=True,append_images=frames[1:],duration=[800]+[80]*89+[1800],loop=0,optimize=False)
