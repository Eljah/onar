from split import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
r=weighted(300)
q=pair(r,10000,40,.50,shoe=.56*.62,elbow=.24*.50)
fig=plt.figure(figsize=(11,6),layout='constrained')
gs=fig.add_gridspec(2,2,width_ratios=[.76,1.7]);p=fig.add_subplot(gs[:,0]);u=fig.add_subplot(gs[0,1]);v=fig.add_subplot(gs[1,1])
fig.suptitle('ОНАР 37    /    Опоры во время переката',fontsize=17,weight='bold')
i=np.argmin(abs(r['a']-53));x=r['xb'][i]
p.set(xlim=(-1.6,1.6),ylim=(-3,5.35),xlabel='Поперёк дороги, м',ylabel='Вдоль корпуса, м',title='Вид сверху при угле груди 53°')
p.set_aspect('equal')
p.axvspan(-1.5,1.5,color='#f0f4f5')
for h in [-1.5,1.5]:p.axvline(h,color='#536270',ls='--')
for t in [q['lo'][i],q['hi'][i]]:
 p.add_patch(Rectangle((x-.61,t-.25),1.22,.5,color='#8fcbc5'))
 p.add_patch(Rectangle((x-.39,t-.25),.78,.5,color='#09776f'))
 p.text(x,t,'Трак',ha='center',va='center',color='white')
for tag,w,l,name in [('k',.56,.62,'Колено'),('e',.24,.5,'Локоть')]:
 a,b=r['x'+tag][i],r['z'+tag][i]
 p.add_patch(Rectangle((a-w/2,b-l/2),w,l,color='#bb542c'))
 p.text(a-w/2-.06,b,name,va='center',ha='right')
d=np.loadtxt('size.csv',delimiter=',',skiprows=1)
for k,label,col in [(0,'Базовые опоры','#b74f25'),(1,'Увеличенные опоры','#057870')]:
 j=d[(d[:,0]==k)&(d[:,2]==0)]
 u.plot(j[:,1]/1000,j[:,3]*1000,'o-',label=label,color=col,lw=2)
u.axhline(50,color='#455064',ls='--');u.set(xlabel='Жёсткость основания, МН/м³',ylabel='Пиковая осадка, мм');u.legend(frameon=False)
s=np.loadtxt('step.csv',delimiter=',',skiprows=1);j=s[s[:,0]==2]
v.plot(j[:,1],100*j[:,2]/4561,color='#057870',lw=2.4)
v.axvline(46,color='#455064',ls='--');v.text(44,75,'46 мм',ha='right')
v.set(xlabel='Высота условного препятствия, мм',ylabel='Прошедшие проверку\nположения, %',ylim=(0,108),title='Две гусеницы на подъёме длиной 220 мм при 10 МН/м³')
for ax in (u,v):ax.grid(alpha=.17);ax.spines[['top','right']].set_visible(False)
fig.savefig('supports.png',dpi=145)
