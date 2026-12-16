import numpy as np
import matplotlib.pyplot as plt
def read(name):return np.loadtxt(name+'.csv',delimiter=',',skiprows=1)
a,b,l,h,w,_,y,g=read('path').T
x=90-(a+b)/2
shift=((l+y).min()+(h+y).max())/2
fig,(p,q)=plt.subplots(2,1,figsize=(10,6.6),layout='constrained')
fig.suptitle('ОНАР 34    /    Перекат с бока на спину без проскальзывания',fontsize=16,weight='bold')
p.plot(x,w,color='#087d79',lw=2.6)
p.axhline(3,color='#bf512a',ls='--')
p.set(ylim=(2.45,3.065),ylabel='Ширина корпуса, м',title='Максимум в одной позе  %.3f м'%max(w))
q.fill_between(x,l+y-shift,h+y-shift,color='#a1d9d8')
for s in [-1,1]:
 q.axhline(1.5*s,color='#bf512a',ls='--')
 q.fill_between(x,1.5*s,s*np.maximum(1.5,s*((h if s==1 else l)+y-shift)),color='#e8976a')
q.plot(x,y-shift,color='#096666',label='Ось шарнира')
q.legend(loc='upper right')
q.set(ylabel='Поперечная координата, м',title='Полная полоса движения  %.3f м   •   оранжевым показан выход за 3 м'%np.ptp(np.r_[l+y,h+y]),xlabel='Среднее изменение угла двух секций, °     •     конечности исключены')
for ax in (p,q):
 ax.set_xlim(0,90);ax.grid(alpha=.18);ax.spines[['top','right']].set_visible(False)
fig.savefig('roll.png',dpi=135)
assert 2.98<max(w)<3 and 5.2<np.ptp(np.r_[l+y,h+y])<5.23
assert read('rise')[2,1]<1<read('rise')[3,1]
assert min(read('collar')[1,[1,3]])>.03
assert read('mass')[2,-1]<111.666
f=read('flex');assert np.all(f[f[:,0]==2000,4:7]<[1,.02,1.5]) and min(f[:,5])>0
