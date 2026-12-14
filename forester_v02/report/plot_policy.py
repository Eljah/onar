#!/usr/bin/env python3
"""Visualize the assigned mass screen, not a machine load chart."""
from pathlib import Path
import json, csv, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'design_spec.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(10.5,5.5),layout='constrained')
hh=np.linspace(6,26,300)
t=S['tree_mass']; gate=S['screening']
factor=math.pi/4*t['form_factor_range'][1]*t['density_range'][1]*(1+t['crown_mass_fraction_range'][1])
limit=100*np.sqrt(gate['hold_max_upper_mass']/(factor*hh))
ax.plot(hh,limit,color='#b25f23',lw=2,label='Верхний сценарий массы = 800 кг')
valid=np.minimum(limit,gate['hold_max_dbh']*100)
ax.fill_between(hh,0,valid,where=hh<=gate['hold_max_height'],color='#d8e9e1',alpha=.8,label='Проходит только фильтр размеров и массы')
ax.axvline(gate['hold_max_height'],color='#788c98',ls='--',lw=1)
ax.axhline(gate['hold_max_dbh']*100,color='#788c98',ls='--',lw=1)
reg=list(csv.DictReader((ROOT/'results/regional_pine_sizes.csv').open()))
for age,color in [(30,'#377b9f'),(40,'#173e51')]:
    rows=[r for r in reg if int(r['age_years'])==age]
    ax.scatter([float(r['mean_height_m']) for r in rows],[float(r['mean_dbh_cm']) for r in rows],s=55,c=color,edgecolors='white',linewidths=.7,zorder=5,label=f'Модельные средние древостоев, {age} лет [S1]')
for h,d,label,col in [(20,25,'20 м / 25 см\nверхняя масса 638 кг','#236a54'),(22,30,'22 м / 30 см\nверхняя масса 1011 кг','#a23840')]:
    ax.scatter([h],[d],marker='D',s=65,c=col,zorder=6)
    ax.annotate(label,(h,d),xytext=(h+.35,d-4.1),fontsize=10,color=col,arrowprops={'arrowstyle':'-','lw':.8,'color':col})
ax.set(xlim=(6,26),ylim=(0,40),xlabel='Высота дерева, м',ylabel='Диаметр на высоте 1,3 м, см',title='Возраст не заменяет измерение дерева')
ax.grid(alpha=.16)
ax.legend(loc='upper left',fontsize=9,frameon=True,framealpha=.95)
fig.text(.01,-.055,'Зелёная область не является допуском к работе: дополнительно проверяются кинематика, захват, грунт, устойчивость и рез.',fontsize=9,color='#526775')
fig.savefig(ROOT/'results/mass_policy.png',dpi=190,bbox_inches='tight')
plt.close(fig)
