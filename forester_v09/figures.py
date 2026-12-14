import numpy as np, csv, matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'text.color':'#18364a','axes.labelcolor':'#18364a','axes.spines.left':False})
v=np.linspace(0,1,20001)
def ease(x):
 x=np.clip(x,0,1);return x**3*(10-15*x+6*x*x)
x=5*ease(v)-2.5
profiles=[.12*(4*v*(1-v))**3,.35*ease(np.minimum(v,1-v)/.28),.55*ease(np.minimum(v,1-v)/.28)]
with open('results/stump.csv','w') as out:
 w=csv.writer(out,lineterminator='\n');w.writerow('diameter_m dx_m lift_m min_height_m allowable_with_50mm'.split())
 for d in [.2,.4,.6]:
    for dx in [0,.05,.1,.2,.3,.5,.75]:
        for p in profiles:
            val=np.min(p[abs(x-dx)<=1.55+d/2])
            w.writerow([d,dx,max(p),round(val,5),round(max(0,val-.05),5)])
fig,(a,b)=plt.subplots(1,2,figsize=(13.7,4.8),layout='constrained',gridspec_kw={'width_ratios':[1.25,1]})
a.set_title('Когда подошва проходит над пнём',loc='left',fontweight='bold',pad=18)
a.axvspan(-1.75,1.75,color='#edf3f6')
for p,c,t in zip(profiles,['#bc562e','#00776b','#2c5a95'],['Обычный шаг','Подъём 35 см','Подъём 55 см']):
 a.plot(x,p*100,lw=2.8,color=c,label=t)
a.plot([-1.75,1.75],[30,30],'--',color='#846240')
a.text(0,26,'Пень 30 см',ha='center',color='#846240')
a.set(xlabel='Центр стопы относительно пня, м',ylabel='Высота подошвы, см',ylim=(0,78),xlim=(-2.5,2.5))
a.text(0,61,'Зона перекрытия подошвы и пня Ø40 см',ha='center',fontsize=10)
a.legend(ncol=3,loc='upper center',fontsize=9,frameon=False)
b.set_title('Поперечный уклон +5° • отход',loc='left',fontweight='bold',pad=18)
rows={(int(r['id']),int(r['carry'])):r for r in csv.DictReader(open('results/summary.csv'))}
for j,(i,txt) in enumerate([(12,'Оба следуют уклону'),(14,'Выровнен корпус'),(13,'Выровнено дерево'),(35,'Выровнены оба¹')]):
    r=rows[i,1];lo,hi=float(r['yMin']),float(r['yMax'])
    b.plot([lo,hi],[3-j]*2,color='#ba5128' if lo<-1.49 else '#00776b',linewidth=9,solid_capstyle='butt')
    b.text(-2.1,3.23-j,txt,fontsize=10);b.text(1.6,3.23-j,'%+.0f мм'%(float(r['centeredMargin'])*1000),ha='right',fontweight='bold',fontsize=10)
b.set(yticks=[],xlim=(-2.2,1.72),ylim=(-.42,3.8),xlabel='Границы прохода по горизонтали, м')
for h in (-1,1):b.axvline(h*1.5*np.cos(np.radians(5)),ls='--',color='#ba5128',alpha=.55)
b.text(-2.1,-.37,'¹ Комель поднят до 1,04 м, локоть отведён.',fontsize=9)
fig.savefig('results/terrain.png',dpi=155)
