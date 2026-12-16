import matplotlib.pyplot as plt
import numpy as np
x=np.loadtxt('width.csv',delimiter=',',skiprows=1)
fig,ax=plt.subplots(figsize=(10,4.6),layout='constrained')
ax.fill_between(x[:,0],3,x[:,4],where=x[:,4]>3,color='#ffe1ca')
for i,c,title in [(1,'#16756b','Корпус'),(2,'#63749b','Корпус и плечи'),(4,'#b14418','Корпус, плечи и привод таза')]:
 ax.plot(x[:,0],x[:,i],lw=2.6,label=title,color=c)
ax.axhline(3,color='#25364a',ls='--')
ax.text(84,3.03,'3 м',color='#25364a')
ax.annotate('3,375 м',xy=(48.7,3.375),xytext=(53,3.435),color='#b14418',weight='bold')
ax.set(xlim=(0,90),ylim=(1.97,3.51),xticks=range(0,91,10),xlabel='Угол от положения на спине, °',ylabel='Ширина проекции, м')
ax.set_title('ОНАР   /   33     Минимальная ширина при повороте без учёта конечностей',loc='left',pad=15,fontweight='bold')
ax.grid(alpha=.15);ax.spines[['top','right']].set_visible(False);ax.legend(loc='lower center',ncol=3,frameon=False)
fig.savefig('width.png',dpi=135)
