from stage import *
from PIL import Image,ImageDraw,ImageFont
a=np.loadtxt('audit.csv',delimiter=',',skiprows=1)
v=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
old=np.loadtxt(root/'forester_v41/audit.csv',delimiter=',',skiprows=1)
n=sum(old[:,0]<=40)
u=np.loadtxt(root/'forester_v41/points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)[:n]
assert np.max(abs(u[-1]-v[0]))<1e-6
v=np.vstack([u,v]);a=np.vstack([np.pad(old[:n,:10],((0,0),(0,8)),constant_values=1),a])
blue='#173651';teal='#007e77';red='#c24a20';gray='#92a9b7'
def frame(i):
 im=Image.new('RGB',(940,638),'#f7f9fc');g=ImageDraw.Draw(im)
 def txt(x,y,t,n=16,c=blue,b=False):
    g.text((x,y),t,font=ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',n),fill=c)
 ang,j=a[i,:2];P=at(a0 if abs(ang-a0)<.0001 else float(ang)) if i<n else pose42(switch if abs(ang-switch)<1e-5 else ang,a[i,10]);J,K,D=v[i]
 pad=contact(P)
 txt(25,16,'ОНАР 42    /    Переворот с бока',24,blue,True)
 txt(25,58,{-1:'Опора на плечо',1:'Перенос нижней кисти',3:'Шаг нижней ноги',2:'Шаг верхней ноги',0:'На накладке' if ang<switch else 'На спинной раме',4:'Выравнивание спины',5:'Опускание второй кисти'}[j],19,red,True)
 txt(442,59,f'Грудь   {ang:.1f}°       Таз   {P.b:.1f}°       Полоса   3 м',18)
 for plan in (False,True):
    base=476 if plan else 339
    def pt(u):return (int(400+66*u[2]),int(base-66*u[0 if plan else 1]))
    def line(u,w,c,r):g.line([pt(u),pt(w)],fill=c,width=r)
    if plan:
        g.rectangle((20,base-99,920,base+99),fill='#e4ecf2')
        for y in (base-99,base+99):g.line((20,y,920,y),fill=gray,width=2)
        txt(25,352,'Вид сверху',15)
    else:
        g.line((20,base,920,base),fill=blue,width=2);txt(25,99,'Вид сбоку',15)
    for l in (2,3):
        x,y=pt(D[l]);g.rectangle((x-102,y-24 if plan else y,x+102,y+24 if plan else y+33),fill='#becdd7',outline=blue)
    s=J[:2].mean(0);h=J[2:].mean(0)
    for u,w in [(s,h),(J[0],J[1]),(J[2],J[3]),(s,pad)]:line(u,w,gray,15)
    for l in [0,2,1,3]:
        c=red if (l==j and j>0) or (l==0 and j==5) else (teal if l%2 else blue)
        for u,w in [(J[l],K[l]),(K[l],D[l])]:line(u,w,c,12 if l<2 else 18)
        for u in [J[l],K[l],D[l]]:
            x,y=pt(u);g.ellipse((x-6,y-6,x+6,y+6),'white',c,3)
    x,y=pt(pad);g.rectangle((x-6,y-6,x+6,y+1),fill=red)
    if not plan:line(D[1],D[1]-[0,.48,0],teal,10)
 txt(25,597,'Оранжевым показаны точка опоры рамы и переносимая конечность. Темп условный.',16)
 return im.quantize(colors=48)
pics=[frame(i) for i in list(range(0,len(a)-1,11))+[len(a)-1]]
pics[0].save('roll42.gif',save_all=True,append_images=pics[1:],duration=[850]+[82]*(len(pics)-2)+[1900],loop=0)
