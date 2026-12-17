from PIL import Image,ImageDraw,ImageFont
import numpy as np
a=np.loadtxt('path.csv',delimiter=',',skiprows=1)
v=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
blue='#173651';teal='#007e77';red='#c24a20';gray='#91a6b4'
def frame(i):
 im=Image.new('RGB',(950,530),'#f7f9fc');g=ImageDraw.Draw(im)
 def txt(x,y,t,n=16,c=blue,b=False):
    g.text((x,y),t,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n),fill=c)
 txt(24,16,'ОНАР 44    /    Перенос веса с локтя на кисть',24,blue,True)
 txt(24,60,f'Крен   {a[i,0]:.1f}°      Наклон   {a[i,1]:.2f}°      Зазор под локтем   {a[i,2]*1000:.0f} мм',18,red,True)
 J,K,D=v[i]
 for side in (0,1):
    def pt(u):return (int(210+94*u[0] if not side else 619+46*u[2]),int((438 if not side else 360)-(94 if not side else 46)*u[1]))
    def line(x,y,c,w):g.line((pt(x),pt(y)),fill=c,width=w)
    if not side:
        txt(26,105,'Вид со стороны головы',15)
        g.rectangle((69,139,351,438),fill='#e7eff4')
        g.line((69,438,351,438),fill=blue,width=2)
    else:
        txt(466,105,'Вид сбоку',15)
        g.line((459,360,932,360),fill=blue,width=2)
    for j in (2,3):
        x,y=pt(D[j]);w=71 if side else 35
        g.rectangle((x-w,y,x+w,360 if side else 438),fill='#afbfcd',outline=blue)
    for x,y in [(J[0],J[1]),(J[2],J[3]),(J[:2].mean(0),J[2:].mean(0))]:line(x,y,gray,13)
    for j in (2,3,0,1):
        c=[teal,red,blue,blue][j]
        for x,y in [(J[j],K[j]),(K[j],D[j])]:line(x,y,c,11 if j<2 else 17)
        for u in (J[j],K[j],D[j]):
            x,y=pt(u);g.ellipse((x-6,y-6,x+6,y+6),'white',c,3)
        if j<2:
            x,y=pt(D[j]);g.line((x,y,x,360 if side else 438),fill=c,width=5)
    if not side:
        x,y=pt(K[1]);g.line((x,y+18,x,438),fill=red,width=2)
 txt(465,395,f'Опорный локоть   {a[i,11]:.1f} кН',17,teal,True)
 txt(465,428,f'Противоположная кисть   {a[i,14]:.1f} кН',17,red,True)
 txt(25,487,'Схема осей звеньев. Красным выделена разгружаемая рука. Темп условный.',16)
 return im.quantize(colors=48)
pics=[frame(i) for i in range(0,181,3)]
pics[0].save('shift44.gif',save_all=True,append_images=pics[1:],duration=[800]+[100]*59+[1750],loop=0)
