from PIL import Image,ImageDraw,ImageFont
import numpy as np
def load(n):return np.loadtxt(n+'.csv',skiprows=1,delimiter=',')
a=load('motion');b=load('steps')
pts=np.vstack([load('points'),load('step_points')]).reshape(-1,3,4,3)
loads=np.vstack([a[:,5:7],b[:,4:6]])
assert np.max(abs(pts[221]-pts[222]))<1e-7
blue='#173651';green='#007e77';red='#c24a20';gray='#849aaa'
def frame(i):
 im=Image.new('RGB',(1000,670),'#f7f9fc');d=ImageDraw.Draw(im)
 def txt(x,y,s,n=16,c=blue,b=False):
    d.text((x,y),s,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n),fill=c)
 txt(25,17,'ОНАР 43    /    Отрыв спины с опорой на локти',25,blue,True)
 j=0 if i<121 else 1 if i<222 else 2 if i<283 else 3
 txt(25,65,['Подвод локтей','Отрыв рамы','Перенос первой стопы','Перенос второй стопы'][j],18,red,True)
 J,K,D=pts[i];x,y,z=J[2];h=y-2.045
 txt(360,66,f'Рама над землёй    {h*1000:.0f} мм       Локти    {loads[i,0]:.0f}  /  {loads[i,1]:.0f} кН',17)
 for top in [False,True]:
    base=485 if top else 318
    def xy(q):return (round(440+74*q[2]),round(base-74*q[0 if top else 1]))
    def line(u,v,r,c):d.line([xy(u),xy(v)],fill=c,width=r)
    if top:
        d.rectangle((25,374,975,596),fill='#e3edf3')
        txt(25,346,'Вид сверху   ·   Ширина 3 м',15)
    else:
        d.line((25,318,975,318),fill=gray,width=2);txt(25,102,'Вид сбоку',15)
    for s in [-1,1]:
        line([s*.5,h+.06,z+.39],[s*.5,h+.06,z+4.97],8,gray)
    for u,v in [(J[0],J[1]),(J[2],J[3]),(J[:2].mean(0),J[2:].mean(0))]:line(u,v,14,gray)
    for l in (2,3):
        u,v=xy(D[l]);d.rectangle((u-115,v-27 if top else v,u+115,v+27 if top else v+37),fill='#ebaf91' if j==l else '#b7c8d2',outline=blue)
    for l in [1,3,0,2]:
        col=red if l==j and j>1 else (green if l%2 else blue)
        for u,v in [(J[l],K[l]),(K[l],D[l])]:line(u,v,11 if l<2 else 16,col)
        for q in [J[l],K[l],D[l]]:
            u,v=xy(q);r=7
            d.ellipse((u-r,v-r,u+r,v+r),'white',col,3)
        if l<2:
            u,v=xy(D[l]);d.ellipse((u-35,v-35,u+35,v+35),outline=col,width=2)
            u,v=xy(K[l])
            if not top and j:d.ellipse((u-10,v-10,u+10,v+10),outline=red,width=3)
 txt(25,622,'Круги на концах рук показывают габариты захватов. Темп движения условный.',16)
 return im.quantize(colors=64)
pics=[frame(i) for i in [*range(0,343,4),343]]
pics[0].save('elbows43.gif',save_all=True,append_images=pics[1:],duration=[700]+[90]*(len(pics)-2)+[1600],loop=0)
