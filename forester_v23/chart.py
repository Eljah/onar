from pack import boxes
import matplotlib.pyplot as plt
import matplotlib.patches as pat
import csv
fig,axs=plt.subplots(1,2,figsize=(12,5.8),gridspec_kw={'width_ratios':[1.03,1]})
fig.patch.set_facecolor('#f4f8f7')
a,b=axs
for ax in axs:
 ax.set_facecolor('#f4f8f7')
 ax.spines[['right','top','left']].set_visible(False)
 ax.tick_params(length=0,labelcolor='#35455a')
a.set_aspect('equal')
for i,(n,m,x,y,z,l,w,h) in enumerate(boxes):
 if i>=4 and abs(y)>.001:continue
 a.add_patch(pat.Rectangle((x-l/2,z-h/2),l,h,color=['#0b4954','#128980','#425572','#506a81','#edaa3b'][min(i,4)]))
 if i<4:a.text(x,z,['Дизель\nQSK19-G4','Насосы','Охлаждение','Баки и\nрама'][i],ha='center',va='center',rotation=90 if i==2 else 0,color='white',weight='bold')
a.text(.0,1.51,'9 баллонов',rotation=90,ha='center',va='center',color='#172e37',weight='bold')
a.set(xlim=(-2.85,.8),ylim=(0,3.9),xlabel='Продольная координата, м',ylabel='Высота от оси бедра, м')
a.set_title('Объёмы под оборудование',loc='left',weight='bold')
with open('results/sweep.csv') as f:rows=list(csv.DictReader(f))
for i,(d,color,label) in enumerate([(1,'#128980','Вперёд'),(-1,'#425572','Назад со стволом')]):
 r=sorted([(abs(float(t['v'])),float(t['mean_kW'])) for t in rows if t['case'] in ('speed','level') and d*float(t['v'])>0 and float(t['margin_MPa'])>0])
 b.plot(*zip(*r),'o-',color=color,label=label,lw=2)
b.axhline(390,ls='--',color='#ac5d20')
b.text(1.2,394,'Ограничение 390 кВт',color='#ac5d20')
b.set(xlabel='Заданная скорость, м/с',ylabel='Средняя мощность на валах, кВт',ylim=(230,420))
b.grid(axis='y',alpha=.25);b.legend(loc='lower right',frameon=False)
b.set_title('Ходьба по ровной дороге',loc='left',weight='bold')
fig.suptitle('ОНАР   /   23      Силовой модуль и потребление насосов',x=.06,ha='left',fontsize=17,weight='bold',color='#0b4954')
fig.tight_layout(pad=2);fig.savefig('results/ONAR23.png',dpi=150)
