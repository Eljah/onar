from loads import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
dark='#163449';teal='#00796c';orange='#c44c1c';gold='#ffcb63'
m=work(.05,offset=-.35,lean=.10,twist=.42);z=loads(m)
def frame(i):
 t=m['t'][i]
 im=Image.new('RGB',(932,598),'#f4f7f5');p=ImageDraw.Draw(im)
 def pt(v):return round(264+30*v[0]),round(538-30*v[2])
 def txt(x,y,s,c=dark,n=16):p.text((x,y),s,c,font(n))
 def line(a,b,c,w):p.line([pt(a),pt(b)],c,w)
 def dot(a,n,c):
    x,y=pt(a);p.ellipse((x-n,y-n,x+n,y+n),c,dark,1)
 p.rectangle((0,0,932,55),dark);txt(16,12,'ОНАР   /   33      Срез и укладка сосны', 'white',22);txt(764,15,f'{t:04.1f} / 73 с',gold,18)
 for h in range(0,16,3):
    line(V(-8,0,h),V(9.7,0,h),'#d8e3e5',1);txt(4,531-30*h,str(h),dark,12)
 line(-8*X,9.7*X,dark,3)
 H,D,N,T,U,F=[m[k][i] for k in ('H','D','N','tree','U','F')]
 line(H,H+boxes[-1][2]*N+boxes[-1][4]*D,dark,5)
 for n,kg,x,y,h,w,b,l in boxes:
    p.polygon([pt(H+(x+a*w/2)*N+(h+q*l/2)*D) for a,q in [(-1,-1),(1,-1),(1,1),(-1,1)]],'#b5cfd8',dark)
 for j in (1,0):
    B,K,A=[v[i] for v in m['legs'][j]]
    c=['#05826f','#695691'][j]
    line(B,K,c,12-4*j);line(K,A,c,12-4*j)
    line(A,A-.3*Z,c,8)
    line(A-1.55*X-.3*Z,A+1.55*X-.3*Z,c,9-3*j)
    dot(K,5,'white')
 line(H,H+2.8*D,dark,14);dot(H,13,gold)
 line(H+.5*N+1.5*D,H+.5*N+2.9*D,dark,12)
 if t<23:
    line(T+U*length,T+U*14.81,'#986634',3)
    for s in [10.6,11.7,12.8]:
        p.polygon([pt(T+s*U-1.07*X),pt(T+s*U+1.07*X),pt(T+(s+2.05)*U)],'#518467')
 line(T,T+U*length,'#905522',5)
 line(2.06*X,2.06*X+.19*Z,'#905522',6)
 pivot,axis=bar(t,m['legs'][0][2][i]);line(pivot,pivot+.65*axis,orange,4)
 for j in [1,0]:
    S,E,W,C=[v[i] for v in m['arms'][j]]
    c=['#bd481d','#7b618f'][j];line(S,E,c,8);line(E,W,c,7);line(W,C,c,5)
    dot(C,5,gold);dot(E,4,'white')
 p.rectangle((579,68,918,541),'white')
 stage=['Подход','Захват','Срез у комля','Подъём и поворот','Обработка вершины','Перехват','Отход','Подготовка к укладке','Наклон ствола','Опускание','Освобождение','Возврат'][np.searchsorted([6,11,14,19,29,32,43,48,60,63,65],t,side='right')]
 txt(593,85,stage,teal,19)
 txt(593,130,"Вид сверху  /  срез на 190 мм" if t<=17 else "Параметры заготовки",dark,15)
 def xy(v):return round(739+(v[0]-2.06)*146),round(220-v[1]*146)
 if t<=17:
    p.ellipse((726,207,752,233),'#c89556',dark)
    p.line([xy(pivot),xy(pivot+.65*axis)],orange,13)
    x,y=xy(pivot);p.ellipse((x-6,y-6,x+6,y+6),dark)
 else:
    txt(609,184,'Длина заготовки   10,45 м');txt(609,222,'Масса по модели   110 кг')
 txt(593,310,'Голеностоп  /  кН·м',dark,17)
 if 11<=t<=31.5 or t>=43:
    val=z[i,-1];txt(599,350,f'{val:.1f}  /  111,7',teal,24)
    p.rectangle((599,394,895,406),'#dae6ea');p.rectangle((599,394,599+val/111.666*296,406),teal)
 else:txt(599,350,'Шаг отдельно не оценён',dark,15)
 txt(593,445,'Сосна    15 м   /   Ø 180 мм')
 txt(593,482,'Высота комля    %.2f м'%T[2])
 txt(14,562,'Расчётная кинематика    •    Боковая проекция    •    Падение вершины и сопротивление резу не моделируются',dark,14)
 return im
if __name__=='__main__':
 frames=[frame(i) for i in range(0,1461,10)]
 pal=frames[23].quantize(colors=112);frames=[f.quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
 frames[26].save('cut.png');frames[124].save('lay.png')
 frames[0].save('ONAR33.gif',save_all=True,append_images=frames[1:],duration=[110]*146+[1250],loop=0)
