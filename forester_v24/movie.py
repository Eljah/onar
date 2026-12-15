from rise import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
a,p,_=run(dx=.26);old=run()[0];frames=[]
for i in range(0,241,2):
 o=p[i];H,D,N=o[:3]
 im=Image.new('RGB',(860,570),'#f5f7f3');d=ImageDraw.Draw(im)
 ink='#153643';gold='#ffb138';green='#007e78';red='#b53d30'
 def txt(x,y,s,c=ink,n=15):d.text((x,y),s,c,font(n))
 def pt(v):return (round(195+45*v[0]),round(515-45*v[2]))
 def line(P,Q,c,w):d.line((pt(P),pt(Q)),c,w)
 def panel(P,l,h,c,U=X,V=Z):
    d.polygon([pt(P+s*l*U/2+t*h*V/2) for s,t in [(-1,-1),(1,-1),(1,1),(-1,1)]],fill=c,outline=ink)
 def joint(P):
    x,y=pt(P);d.ellipse((x-8,y-8,x+8,y+8),gold,ink,2)
 for j in range(0,11,2):
    y=515-45*j;d.line((26,y,490,y),'#dae4df',1);txt(6,y-8,str(j),n=11)
 d.line((25,516,495,516),ink,2)
 d.rectangle((0,0,860,43),ink);txt(16,10,'ОНАР   /   24',gold,18);txt(180,11,'Подъём с опорой на обе стопы и кисти','white',16);txt(747,10,f'{i*.05:4.1f} c','white',18)
 line(H-1.25*N+.79*D,H+.79*D,ink,12);line(H-3*N+2*D,H+2*D,ink,12);line(H-3*N+3.5*D,H+3.5*D,ink,11)
 panel(H+2.2*D,.67,4.4,ink,N,D);panel(H+4.175*D,1.21,1.55,green,N,D)
 for j,b in enumerate(boxes):
    panel(H+b[2]*N+b[4]*D,b[5],b[7],['#337292','#63aea4','#789298','#819fa5'][j] if j<4 else (gold if j<13 else '#b06c3b'),N,D)
 B,K,A,S,E,_,_,W=o[3][0][:8]
 line(A,A-.39*Z,ink,23)
 panel(A-.39*Z,3.10,.22,ink)
 for P,Q in [(B,K),(K,A),(S,E),(E,W)]:
    line(P,Q,ink,16);line(P*.75+Q*.25,P*.22+Q*.78,green,10)
 for P in [B,K,A,S,E,W]:joint(P)
 panel(W-.24*Z,.60,.48,green if a[i,3]>.01 else '#7a8b8d')
 if a[i,3]>.01:
    x,y=pt(W-.48*Z);d.line((x-14,y,x+14,y),gold,5)
 txt(30,536,'Вид сбоку   •   отметки в метрах   •   темп 1×',n=13)
 d.rounded_rectangle((508,64,842,534),16,'#e6eeeb')
 txt(530,83,'Опора на одну кисть');txt(530,109,f'{a[i,3]:.1f} кН',green,24)
 txt(530,159,'Давление в голеностопе');txt(530,185,f'{a[i,12]:.1f} МПа',green,24)
 def xy(k,v):return (539+k*1.13,408-3.9*v)
 for val in (0,20,40):
    x,y=xy(0,val);d.line((x,y,810,y),'#bccfcb');txt(514,y-7,str(val),n=11)
 for data,col in [(old,red),(a,green)]:
    d.line([xy(k,row[12]) for k,row in enumerate(data)],col,3)
 x,y=xy(i,a[i,12]);d.line((x,242,x,408),ink);d.ellipse((x-5,y-5,x+5,y+5),gold,ink)
 txt(535,417,'0 с',n=12);txt(779,417,'12 с',n=12)
 txt(530,455,'Прежняя траектория  39,9 МПа',red,14)
 txt(530,484,'Новая траектория       27,1 МПа',green,14)
 frames.append(im)
frames[0].save('results/ONAR24.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=False)
frames[30].save('results/ONAR24.png')
