#!/usr/bin/env python3
"""Exact planar geometry of the selected end positions, not a cutting simulation."""
from pathlib import Path
import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Wedge

OUT=Path(__file__).resolve().parent
spec=json.loads((OUT.parent/'design_spec.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(1,2,figsize=(14,7.4),facecolor='#f4f7f8')
for ax,s in zip(axs,spec['saws']):
    R=s['radius'];r=s['hub_radius'];D=s['target_cut_diameter'];q=spec['geometry']['tree_x']-s['deployed_center'][0]
    ax.set_aspect('equal');ax.set_facecolor('#f4f7f8')
    ax.add_patch(Circle((0,0),R,facecolor='#c9d3d9',edgecolor='#526875',linewidth=1.5))
    ax.add_patch(Wedge((0,0),R+.08,90,270,width=.06,facecolor='#e6a122',edgecolor='#bc7c16',linewidth=1.2))
    ax.add_patch(Circle((0,0),r,facecolor='#203b49',edgecolor='#203b49'))
    ax.add_patch(Circle((q,0),D/2,facecolor='#c99860',edgecolor='#805d35',alpha=.90,linewidth=1.7))
    ax.plot([0,q],[0,0],color='#728a97',linestyle='--',linewidth=1)
    ax.scatter([0,q],[0,0],s=18,color=['#ffffff','#69492b'],zorder=3)
    ax.annotate('',xy=(q,-D/2),xytext=(q,D/2),arrowprops={'arrowstyle':'<->','color':'#593b20','lw':1.5})
    ax.text(q+.025,0,f'D среза\n{D*1000:.0f} мм',ha='left',va='center',fontsize=11,color='#523b29',weight='bold')
    name='Правая нога — большая пила' if s['side']=='right' else 'Левая нога — малая пила'
    ax.set_title(name+'\n'+f'Диск Ø{2*R*1000:.0f} мм; ступица Ø{2*r*1000:.0f} мм',loc='left',fontsize=14,fontweight='bold',color='#193441',pad=14)
    gap_in=q-D/2-r;gap_out=R-(q+D/2)
    text=f'Радиальный запас у ступицы: {1000*gap_in:.0f} мм\nЗапас у обода диска: {1000*gap_out:.0f} мм\nСмещение центра ствола: {1000*q:.0f} мм'
    lim=R+.20
    ax.text(-lim,-R-.22,text,ha='left',va='top',fontsize=11,color='#314e5f',linespacing=1.5)
    ax.set_xlim(-lim,R+.27);ax.set_ylim(-R-.68,R+.14)
    ax.set_xlabel('X относительно центра диска, м',color='#536e7c');ax.set_ylabel('Y, м',color='#536e7c')
    ax.grid(alpha=.18)
fig.suptitle('Две ножные пилы: геометрия рабочего окна',x=.065,ha='left',fontsize=20,fontweight='bold',color='#193441')
fig.text(.065,.075,'Жёлтым — задний кожух. Его наружный радиус больше радиуса диска на 80 мм; это не зазор вокруг ствола.',fontsize=11,color='#4d6675')
fig.text(.065,.035,'Показано конечное положение. Путь выдвижения, наклон пилы и геометрия резов для направленной валки ещё не подтверждены.',fontsize=10.5,color='#687e89')
fig.subplots_adjust(left=.065,right=.96,top=.84,bottom=.22,wspace=.26)
fig.savefig(OUT/'dual_saws_layout.png',dpi=170);plt.close(fig)
print('Rendered dual_saws_layout.png')
