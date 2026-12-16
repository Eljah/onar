from check import *
import matplotlib.pyplot as plt
fig,(p,q)=plt.subplots(2,1,figsize=(10,5.6),layout='constrained')
a=read('angles');x=(180-a[:,0]-a[:,1])/2
for i,(f,label) in enumerate([('original','Исходные опоры'),('pads45','Дополнительные площадки'),('screen81','Новые опоры и проверка привода')]):
 ok=np.isfinite(read(f)[:,7])
 p.fill_between(x,2-i-.31,2-i+.31,color='#ce653e')
 p.fill_between(x,2-i-.31,2-i+.31,where=ok,color='#07857f')
 p.text(91,2-i,f'{sum(ok)} / 913',va='center')
p.set_yticks([2,1,0],['Исходные опоры','Первая пара площадок','Две пары и проверка привода'])
p.set_title('ОНАР 35    •    Зелёным отмечены позы с найденным равновесием',weight='bold')
q.plot(x,a[:,5],color='#224e79',lw=2)
q.set(ylabel='Минимальное боковое\nотклонение бедра, °',xlabel='Средний поворот двух секций от положения на боку, °')
for ax in [p,q]:
 ax.set_xlim(0,90);ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='x',alpha=.2)
fig.savefig('balance.png',dpi=130)
