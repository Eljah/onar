from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import *
import numpy as np
@lru_cache(None)
def font(size):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size*2)
navy='#18384a';teal='#087f7c';white='#ffffff';gold='#ec9b2d';light='#d6e4e8'
def render(row,title):
 im=Image.new('RGB',(2000,1440),'#eff4f4');d=ImageDraw.Draw(im)
 def label(x,y,s,size=18,c=navy):d.text((2*x,2*y),s,font=font(size),fill=c,anchor='lm')
 def rect(x,y,w,h,c):d.rectangle((2*x,2*y,2*(x+w),2*(y+h)),fill=c)
 rect(0,0,1000,74,navy);label(26,37,'ОНАР  /  20',23,'#ffc05e');label(238,37,'Привод колена   •   разрез в плоскости сгиба',23,white)
 t,deg,M,L,h,F,p,vel,Q=row[:9]
 a=radians(deg)
 def v(a):return np.array([-sin(a),-cos(a)])
 K=np.zeros(2);P=np.array([0.,2.28]);R=.53*v(a+radians(26));J=.89*v(a);U=(R-P)/L
 def xy(p):return tuple(np.round((np.array([412,390])+p*[118,-118])*2).astype(int))
 def rod(x,y,w,c):d.line([xy(x),xy(y)],fill=c,width=round(w*236))
 def disc(x,r,c):
    u,b=xy(x);l=r*236;d.ellipse((u-l,b-l,u+l,b+l),fill=c)
 for i in range(-5,3):rod(np.array([i*.5,-2.53]),np.array([i*.5,2.48]),.006,'#dce7e7')
 rod(K,P,.36,'#9fb4bf');rod(K+.32*P,P*.86,.205,'#eff4f4')
 rod(K,2.43*v(a),.31,teal);rod(K+.25*v(a),2.4*v(a),.18,'#5caaa6')
 rod(R,J,.26,navy);disc(K,.18,navy);disc(K,.09,white);disc(K,.06,gold)
 rod(K,R,.018,'#6b8792')
 rod(P,P+1.37*U,.27,gold);rod(P+.205*U,P+1.305*U,.22,'#ffe1a8')
 rod(P+(L-1.465)*U,R,.13,'#627988');rod(P+(L-1.555)*U,P+(L-1.465)*U,.22,navy)
 for pt in [P,R]:disc(pt,.138,'#c4572a');disc(pt,.09,white);disc(pt,.06,navy)
 label(443,120,'P',17);label(442,389,'K',17)
 x,y=xy(R);label(x/2-38,y/2,'R',17)
 label(20,105,'Бедро зафиксировано',15,teal)
 label(20,682,'K — ось колена      P, R — пальцы цилиндра',15)
 rect(518,98,457,590,white);label(545,134,title,23,teal);label(545,175,'Время в модели   %.2f с'%t,16)
 for i,(k,s) in enumerate([('Сгиб колена','%.1f°'%deg),('Ход штока','%.0f / 970 мм'%((L-1.78)*1000)),('Плечо усилия','%.0f мм'%(h*1000)),('Момент по модулю','%.1f кН·м'%abs(M)),('Сила с запасом','%+.0f кН'%F),('Расход на входе','%.0f л/мин'%Q),('Давление','%.1f МПа'%p)]):
    y=228+54*i;label(545,y,k,17);label(772,y,s,19,teal);rect(546,y+26,396,1,light)
 rect(546,594,396,12,light);rect(546,594,396*p/32,12,gold)
 label(546,640,'Предел цилиндра по заданию  32 МПа',16)
 return im.resize((1000,720),Image.Resampling.LANCZOS)
frames=[]
for name,title,sub in [('step0','Правая нога  /  через пень',slice(20,181,2)),('balance1','Левая нога  /  переноска',slice(730,770,1)),('rise0','Правая нога  /  подъём',slice(0,241,3))]:
 data=np.loadtxt('results/'+name+'.csv',delimiter=',',skiprows=1)
 if name=='balance1':render(data[data[:,6].argmax()],title).save('results/knee.png')
 for row in data[sub]:frames.append(render(row,title).quantize(112))
frames[0].save('results/knee.gif',save_all=True,append_images=frames[1:],duration=70,loop=0)
