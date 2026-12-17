import numpy as np
from PIL import Image,ImageDraw,ImageFont
a=np.loadtxt('path.csv',delimiter=',',skiprows=1)
p=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
blue='#193854';teal='#057e76';orange='#c34b1a'
def frame(i):
 im=Image.new('RGB',(990,704),'#f7f9fa');d=ImageDraw.Draw(im)
 def text(x,y,s,n=16,c=blue,b=False):
    d.text((x,y),s,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n),fill=c)
 text(28,16,'ОНАР 39    /    Подъём таза из положения на боку',25,blue,True)
 text(28,56,f'Угол корпуса   {a[i,0]:.1f}°       Подъём центра таза   {100*(a[i,1:3]-a[0,1:3]).mean():.1f} см       Реакция плеча   {a[i,6]:.1f} кН',18)
 J,K,D=p[i];H=J[2:].mean(0);S=J[:2].mean(0)
 for plan in [False,True]:
    base=542 if plan else 347
    text(28,398 if plan else 98,'Вид сверху   •   Полоса 3 м' if plan else 'Вид вдоль поперечной оси   •   Реакции опор',16,blue,True)
    def pt(q):return (round(424+71*q[2]),round(base-71*q[0 if plan else 1]))
    def line(u,v,w,c):d.line((pt(u),pt(v)),fill=c,width=w)
    if plan:
        d.rectangle((25,base-107,963,base+107),fill='#e5edf2')
        for y in [base-107,base+107]:d.line((25,y,963,y),fill=blue,width=2)
    else:d.line((25,base,963,base),fill='#849bac',width=2)
    for j in [2,3]:
        x,y=pt(D[j]);d.rectangle((x-110,y-26 if plan else y,x+110,y+26 if plan else base),fill='#b3c2cf',outline=blue)
    for u,v in [(H,S),(J[0],J[1]),(J[2],J[3])]:line(u,v,15,'#849bac')
    for j in [0,2,1,3]:
        col=blue if j%2==0 else teal
        for u,v in [(J[j],K[j]),(K[j],D[j])]:line(u,v,12 if j<2 else 18,col)
        for u in [J[j],K[j],D[j]]:
            x,y=pt(u);d.ellipse((x-6,y-6,x+6,y+6),fill='white',outline=col,width=3)
    if not plan:
        line(D[1],D[1]-[0,.48,0],10,teal)
        for u,f in [(J[1],a[i,6]),(D[1],a[i,8]),(D[2]+[0,0,1.49913],a[i,9]),(D[3]+[0,0,.85117],a[i,10])]:
            x,y=pt(u);top=base-12-int(f*.52)
            d.line((x,base,x,top),fill=orange,width=4);d.polygon([(x,top-8),(x-6,top+2),(x+6,top+2)],fill=orange)
            text(x-20,base+4,f'{f:.1f}',14,orange,True)
 text(28,666,'Схема осей. Оранжевые стрелки показывают силы в кН. Нижнее плечо остаётся на земле.',16)
 return im.quantize(colors=48)
frames=[frame(i) for i in range(0,241,4)]
frames[0].save('pelvis39.gif',save_all=True,append_images=frames[1:],loop=0,duration=[700]+[85]*59+[1800])
frames[-1].save('end.png')
