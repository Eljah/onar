#!/usr/bin/env python3
"""Geometric/mission thresholds only, before mechanical capacity screening."""
from pathlib import Path
import json, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
S=json.loads((ROOT/'base_machine_spec.json').read_text())
t=S['tree_mass']; g=S['screening']
factor=math.pi/4*t['form_factor_range'][1]*t['density_range'][1]*(1+t['crown_mass_fraction_range'][1])
switch_dbh=S['saws'][1]['target_cut_diameter']/t['cut_to_dbh_ratio']
rows=[]
for h in [12,16,20,22]:
    rows.append({'height_m':h,'small_saw_dbh_threshold_m':switch_dbh,
                 'small_saw_upper_tree_mass_threshold_kg':factor*h*switch_dbh**2,
                 'upper_mass_at_dbh_0p30_kg':factor*h*.30**2,
                 'mission_size_mass_filter_kg':min(g['hold_max_upper_mass'],factor*h*g['hold_max_dbh']**2)})
(ROOT/'results/mass_geometry_thresholds.json').write_text(json.dumps({'rows':rows,'note':'Upper tree mass model; this is a saw-selection and mission-filter boundary, not a mechanical load rating.'},ensure_ascii=False,indent=2)+'\n')
hh=np.linspace(8,22,200);small=factor*hh*switch_dbh**2;mission=np.minimum(g['hold_max_upper_mass'],factor*hh*g['hold_max_dbh']**2)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(10.5,5.4),layout='constrained')
ax.fill_between(hh,0,np.minimum(small,mission),color='#dcece4',label='Малая пила: диаметр среза ≤32 см')
ax.fill_between(hh,small,mission,where=mission>small,color='#f1dac0',label='Требуется большая пила')
ax.plot(hh,small,c='#a76120',lw=2,label='Порог переключения пилы')
ax.plot(hh,mission,c='#203e4c',lw=2,label='Совместный фильтр DBH≤30 см и mверх≤800 кг')
baseline=factor*20*.25**2
ax.scatter([20],[baseline],s=70,c='#245f87',edgecolor='white',zorder=5)
ax.annotate('20 м / 25 см\n638 кг — верхний сценарий',(20,baseline),xytext=(15,330),arrowprops={'arrowstyle':'-','color':'#245f87'},color='#245f87',fontsize=10)
ax.set(xlabel='Высота дерева, м',ylabel='Верхняя расчётная масса дерева, кг',xlim=(8,22),ylim=(0,1050),title='Переключение пилы меняет развесовку машины')
ax.grid(alpha=.15);ax.legend(loc='upper left',fontsize=9)
fig.text(.01,-.065,'На рисунке показаны только геометрия реза и назначенные фильтры. Силы, грунт, кинематика и столкновения проверяются отдельно.',fontsize=9,color='#526775')
fig.savefig(ROOT/'results/mass_geometry_thresholds.png',dpi=190,bbox_inches='tight')
plt.close(fig)
print(json.dumps(rows,ensure_ascii=False))
