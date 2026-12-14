"""Exact-data plots for the terrain supplement; does not change analysis JSON."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'report/figures'

def load(name):return json.loads((ROOT/'results'/name).read_text(encoding='utf-8'))

def make_all():
    OUT.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    compare=load('flat_model_and_stance_comparison.json')
    labels=['v0.2: прежняя поза и контакт','Та же поза, новая модель контакта','Поиск приседа, стопы без разножки',
            'Присед и сдвиг таза −0,30 м','Присед, сдвиг таза и разножка']
    vals=[compare['v02_original_pressure_model_peak_kPa'],compare['unchanged_v02_pose_new_foundation']['max_peak_pressure_kPa'],
          compare['crouch_search_only']['best']['max_peak_pressure_kPa'],compare['crouch_and_hip_shift_no_stagger']['best']['max_peak_pressure_kPa'],
          compare['full_stagger_search']['max_peak_pressure_kPa']]
    fig,ax=plt.subplots(figsize=(10.1,3.3),dpi=180)
    ax.barh(range(len(labels)),vals,color=['#86949d','#9eb4ba','#7fafa4','#438b79','#1b6d5b'],height=.64)
    ax.set_yticks(range(len(labels)),labels);ax.invert_yaxis();ax.set_xlim(0,90)
    for i,v in enumerate(vals):ax.text(v+1.1,i,f'{v:.2f}'.replace('.',','),va='center',fontsize=10,color='#17313e')
    ax.axvline(80,color='#ad3445',ls='--',lw=1.2)
    ax.set_xlabel('Наибольшее давление за выбранный цикл и нагрузки, кПа')
    ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True);fig.tight_layout()
    fig.savefig(OUT/'pressure_comparison.png',facecolor='white');plt.close(fig)

    choices=[('Та же поза v0.2, новая эпюра',compare['unchanged_v02_pose_new_foundation']),
             ('Выбранная поза v0.3',compare['full_stagger_search'])]
    fig,axes=plt.subplots(1,2,figsize=(9.6,3.8),dpi=180,layout='constrained')
    for ax,(title,case) in zip(axes,choices):
        s=case['foot_half_stagger_m'];c=case['worst_contact'];a,b,k=c['pressure_coefficients_Pa']
        for cx,cy in [(s,-1),(-s,1)]:
            x=np.linspace(cx-1.2,cx+1.2,140);y=np.linspace(cy-.55,cy+.55,100)
            xx,yy=np.meshgrid(x,y);z=np.maximum(0,a+b*xx+k*yy)/1000
            im=ax.pcolormesh(xx,yy,z,cmap='YlGnBu',shading='auto',vmin=0,vmax=80,rasterized=True)
            ax.add_patch(Rectangle((cx-1.2,cy-.55),2.4,1.1,fill=False,ec='#17313e',lw=1.1))
        ax.add_patch(Polygon(c['hull_xy_m'],closed=True,fill=False,ec='#6d7d85',ls='--',lw=.9))
        ax.plot(*c['cop_xy_m'],'o',color='#ad3445',ms=5,label='Общий центр давления')
        ax.set_aspect('equal');ax.set_xlim(-2,2);ax.set_ylim(-1.8,1.8)
        ax.set_xlabel('X, м');ax.set_ylabel('Y, м')
        ax.set_title(title+'\n'+f'pmax = {case["max_peak_pressure_kPa"]:.2f} кПа'.replace('.',','),fontsize=10)
        ax.grid(alpha=.13)
    axes[0].legend(loc='lower left',fontsize=7,framealpha=.9)
    fig.colorbar(im,ax=axes,shrink=.87,label='Давление, кПа')
    fig.savefig(OUT/'pressure_footprints.png',facecolor='white');plt.close(fig)

    base=load('baseline_summary.json');cases=base['cases'];zero=next(c for c in cases if c['slope_deg']==0)
    fig,ax=plt.subplots(figsize=(10.1,3.2),dpi=180)
    for axis,color,marker in [('X','#1b6d5b','o'),('Y','#276b97','s')]:
        rows=[c for c in cases if c['slope_axis']==axis]
        if axis=='Y':rows.append(zero)
        rows=sorted(rows,key=lambda c:c['slope_deg'])
        ax.plot([c['slope_deg'] for c in rows],[c['best']['max_peak_pressure_kPa'] for c in rows],
                marker=marker,color=color,lw=1.7,label='Уклон '+axis)
    ax.axhline(80,color='#ad3445',ls='--',label='Назначенный предел 80 кПа')
    bad=next(c for c in cases if c['scenario_id']=='X_+10')
    ax.scatter([10],[bad['best']['max_peak_pressure_kPa']],s=115,facecolors='none',edgecolors='#ad3445',linewidths=2,zorder=5)
    ax.set_xticks([-10,-5,-3,0,3,5,10]);ax.set_xlabel('Угол: положительный знак означает составляющую g в +X или +Y, °')
    ax.set_ylabel('Наибольшее давление, кПа');ax.set_ylim(35,95);ax.grid(alpha=.18)
    ax.legend(loc='upper left',ncol=3,frameon=False,fontsize=9);fig.tight_layout()
    fig.savefig(OUT/'slope_pressure.png',facecolor='white');plt.close(fig)

    mass=load('mass_envelope.json')
    fig,ax=plt.subplots(figsize=(10.1,3.4),dpi=180)
    colors=['#8b5e34','#287f75','#286b98','#8c4c92']
    for i,height in enumerate(mass['heights']):
        h=height['height_m'];rows=sorted([r for r in mass['samples'] if r['height_m']==h],key=lambda r:r['upper_mass_kg'])
        for j,saw in enumerate(['small_left','large_right']):
            branch=[r for r in rows if r['selected_saw']==saw]
            ax.plot([r['upper_mass_kg'] for r in branch],[r['best']['max_peak_pressure_kPa'] for r in branch],
                    color=colors[i],marker='o',ms=2.6,lw=1.4,ls='-' if j==0 else '--',label=f'H = {h:.0f} м' if j==0 else None)
    ax.axhline(80,color='#ad3445',ls=':',lw=1.5,label='Предел 80 кПа')
    ax.axvline(800,color='#576a76',ls=':',lw=1.3)
    ax.text(810,77,'Фильтр массы 800 кг',color='#576a76',fontsize=8,va='top')
    ax.set_xlim(35,1015);ax.set_ylim(35,83);ax.grid(alpha=.18)
    ax.set_xlabel('Верхняя оценка массы дерева, кг');ax.set_ylabel('Наибольшее давление, кПа')
    ax.legend(loc='lower right',ncol=5,frameon=False,fontsize=8)
    fig.tight_layout();fig.savefig(OUT/'mass_pressure_branches.png',facecolor='white');plt.close(fig)
    return [p.name for p in OUT.glob('*.png')]

if __name__=='__main__':print('\n'.join(make_all()))
