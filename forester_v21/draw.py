from gearing import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',2*n)
navy='#133546';grey='#617c88';teal='#128a85';pale='#cee1e0';gold='#ffb33e';white='white'
def paint(a,b,name):
 im=Image.new('RGB',(2080,1480),'#edf4f3');d=ImageDraw.Draw(im)
 def label(x,y,s,k=17,c=navy):d.text((2*x,2*y),s,font=font(k),fill=c,anchor='lm')
 def rect(x,y,w,h,c):d.rectangle((2*x,2*y,2*(x+w),2*(y+h)),fill=c)
 rect(0,0,1040,70,navy);label(25,35,'ОНАР  /  21',23,gold);label(219,35,'Тазобедренный сустав',23,white);label(730,35,name,19,white)
 rect(20,88,1000,342,white);label(39,111,'Две рейки  •  привод сгибания',17);label(802,111,'Ход  %+.0f мм'%(a[12]*1000))
 q=a[12]/.25
 def xy(x,z):return (round(1040+x*.70),round(535-z*.70))
 def poly(v,c):d.polygon([xy(*p) for p in v],fill=c)
 def circ(o,r,c):d.ellipse([o[0]-r,o[1]-r,o[0]+r,o[1]+r],fill=c)
 for s in [-1,1]:
    for j in [-1,1]:
        def bar(x,y,h,c):poly([(j*xx,s*(286+zz)) for xx,zz in [(x,-h),(x,h),(y,h),(y,-h)]],c)
        bar(250,1320,120,navy);bar(250,1285,95,pale)
        end=742+j*s*q*250
        bar(end,end+75,95,gold)
    poly(rack(s,q),teal)
 poly(gear(q),gold);circ(xy(0,0),77,navy);circ(xy(75*sin(q),75*cos(q)),10,white)
 rect(20,446,480,274,white);label(38,468,'Нога в системе таза',15)
 P=np.array([256.,555.]);ang=radians(a[3]);flex=radians(b[1])
 K=P+31*2.5*np.array([-sin(ang),cos(ang)])
 A=K+31*2.5*np.array([-sin(ang+flex),cos(ang+flex)])
 rect(236,497,15,58,pale);rect(215,542,82,26,navy)
 for u,v in [(P,K),(K,A)]:d.line([tuple(2*u),tuple(2*v)],fill=teal,width=24)
 for o in [P,K,A]:circ(o*2,14,gold)
 rect(514,446,506,274,white)
 for i,(k,v) in enumerate([('Время','%.2f с'%a[0]),('Угол сгибания','%+.1f°'%(-a[3])),('Момент бедра','%.1f кН·м'%abs(a[6])),('Давление','%.1f МПа'%a[15]),('Подача на сгибание','%.0f л/мин'%a[18]),('Угол колена','%.1f°'%b[1])]):
    label(540,475+i*43,k);label(813,475+i*43,v,18,teal)
 return im.resize((1040,740),Image.Resampling.LANCZOS)
frames=[]
for key,name,sl in [('rise1','Подъём  /  левая нога',slice(0,241,3)),('step0','Пень  /  правая нога',slice(0,201,3)),('balance1','Переноска  /  левая',slice(730,777)),('balance1','Укладка  /  левая',slice(860,1261,5))]:
 a,b=[np.loadtxt('results/'+key+k+'.csv',delimiter=',',skiprows=1) for k in ['_hip','']]
 if key=='balance1' and sl.start==730:
    j=abs(a[:,6]).argmax();paint(a[j],b[j],name).save('results/hip.png')
 frames.extend(paint(x,y,name).quantize(100) for x,y in zip(a[sl],b[sl]))
frames[0].save('results/hip.gif',save_all=True,append_images=frames[1:],duration=65,loop=0)
