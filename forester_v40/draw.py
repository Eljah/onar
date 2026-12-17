import numpy as np
import matplotlib.pyplot as plt
p=np.loadtxt('arc.csv',skiprows=1,delimiter=',')
p=p[p[:,0]==1];a=p[:,1];lo,hi,dx=p[:,5:8].T
shift=dx+np.maximum.accumulate(np.maximum(0,lo+.01-dx))
print(min(hi-lo),min(hi-shift),a[np.argmin(hi-shift)])
assert min(hi-shift)>.00999 and min(p[:,2])>.022
np.savetxt('corridor.csv',np.c_[a,lo,hi,dx,shift,shift-dx],header='angle,minDx,maxDx,rollDx,targetDx,slip',comments='',delimiter=',')
print('shift',shift[-1],shift[-1]-dx[-1],min(hi-shift))
fig,(ax,b)=plt.subplots(1,2,figsize=(12,4.6),layout='constrained')
fig.suptitle('ОНАР 40    /    Переход с бока на спину',fontsize=17,weight='bold')
t=np.loadtxt('transfer.csv',skiprows=1,delimiter=',')
for i,label,color in [(2,'Плечо','#be4629'),(3,'Локоть','#008174'),(4,'Кисть','#38579e')]:
 ax.plot(t[:,i],label=label,color=color,lw=3)
 ax.text(223,t[-1,i],f'{t[-1,i]:.1f}',va='center',color=color)
ax.set(xticks=[0,120,220],xticklabels=['Старт','Касание локтем','Перенос веса'],xlim=(-4,252),ylim=(-10,245),ylabel='Вертикальная реакция, кН',title='Наклон 12°   ·   нагрузка на опоры')
ax.axvline(120,ls=':',color='gray');ax.legend(loc='center left',frameon=False)
b.fill_between(a,lo,hi,color='#d3e4ee',label='Границы для корпуса')
b.plot(a,dx,c='#be4629',lw=2,label='Без скольжения')
b.plot(a,shift,c='#008174',lw=2.5,label='С запасом 10 мм')
b.set(xlabel='Поворот к спине, °',ylabel='Поперечный сдвиг, м',title='Наклон 1°   ·   полоса шириной 3 м',xlim=(0,90))
b.legend(loc='lower left',frameon=False)
for v in (ax,b):
 v.spines[['top','right']].set_visible(False);v.grid(axis='y',alpha=.2)
fig.savefig('study.png',dpi=150)
