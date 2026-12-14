"""Plot Java outputs only. No mechanical solver is implemented in this file."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
S = json.loads((OUT/"baseline_summary.json").read_text())
M = json.loads((OUT/"mass_envelope.json").read_text())
T = json.loads((OUT/"selected_trajectories.json").read_text())
G = json.loads((OUT/"selected_poses.json").read_text())
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,
    "figure.facecolor":"white","axes.facecolor":"#f5f8fb",
    "axes.spines.top":False,"axes.spines.right":False,"grid.color":"#d9e1e8"})
blue,orange,red,gray="#246e9e","#cf8424","#b94040","#697788"
C = S["flat_comparison"]
vals = [C["v02_original_pressure_model_peak_kPa"],
        C["unchanged_v02_pose_new_foundation"]["max_peak_pressure_kPa"],
        C["crouch_search_only"]["best"]["max_peak_pressure_kPa"],
        C["crouch_and_hip_shift_no_stagger"]["best"]["max_peak_pressure_kPa"],
        C["full_stagger_search"]["max_peak_pressure_kPa"]]
fig, ax = plt.subplots(2,1,figsize=(11,8.5),constrained_layout=True)
fig.suptitle("FORESTER-10 v03 · Эффект позы и обычной разножки",fontsize=15,weight="bold")
labels=["v02: прежняя\nмодель давления","Та же поза,\nновая модель","Подбор\nприседа","Присед +\nсдвиг таза","Дополнительно\nразножка ног"]
ax[0].bar(np.arange(5),vals,color=[gray,gray,blue,blue,orange],width=.64)
for i,v in enumerate(vals):ax[0].text(i,v+1.2,f"{v:.2f}",ha="center",fontsize=10)
ax[0].axhline(80,color=red,ls="--",lw=1.3)
ax[0].set_ylim(0,94);ax[0].set_ylabel("Пик давления, кПа");ax[0].set_xticks(range(5),labels)
ax[0].grid(axis="y",alpha=.7)
for axis,color,label in [("X",blue,"Уклон вперёд / назад, X"),("Y",orange,"Уклон влево / вправо, Y")]:
    rows=[x for x in S["cases"] if x["slope_axis"]==axis]
    if axis=="Y":rows.append(next(x for x in S["cases"] if x["scenario_id"]=="X_+0"))
    rows.sort(key=lambda v:v["slope_deg"])
    ax[1].plot([v["slope_deg"] for v in rows],[v["best"]["max_peak_pressure_kPa"] for v in rows],"o-",color=color,lw=2,label=label)
ax[1].axhline(80,color=red,ls="--",lw=1.4,label="Назначенный предел 80 кПа")
ax[1].axhline(64,color=gray,ls=":",lw=1.3,label="Дополнительная цель 64 кПа")
ax[1].scatter([10],[next(x for x in S["cases"] if x["scenario_id"]=="X_+10")["best"]["max_peak_pressure_kPa"]],
               color=red,marker="x",s=110,zorder=10)
ax[1].set_xticks([-10,-5,-3,0,3,5,10]);ax[1].set_xlabel("Уклон, градусы; для каждого уклона поза подобрана заново")
ax[1].set_ylabel("Минимум пикового давления, кПа");ax[1].set_ylim(40,100)
ax[1].grid(alpha=.7);ax[1].legend(loc="upper left",fontsize=9,ncol=2)
fig.text(.5,-.017,"Сосна 20 м / 25 см; верхняя масса 638,14 кг. Условия: центр масс 0,32H…0,45H, ±16 кН протяжки, ±5 кН реза.\n"
         "Расчёт на плоском склоне; +X10° не проходит давление и выбранную CAD-проверку. Остальные углы требуют проверки геометрии.",ha="center",fontsize=9)
fig.savefig(OUT/"posture_and_slopes.png",dpi=170,bbox_inches="tight");plt.close(fig)

fig, ax = plt.subplots(1,3,figsize=(12,4.8),constrained_layout=True)
fig.suptitle("Распределение давления в захвате: те же стопы, разножка 1,2 м",fontsize=14,weight="bold")
xx=np.linspace(-2,2,230);yy=np.linspace(-1.8,1.8,200);X,Y=np.meshgrid(xx,yy);im=None
for axis,scenario in zip(ax,["X_+0","X_+3","X_+5"]):
    tr=next(x for x in T if x["scenario_id"]==scenario)
    capture=next(x for x in tr["poses"] if x["key"]=="capture")
    co=capture["worst_pressure_load"]["contact"]
    gp=next(x for x in G["cases"] if x["scenario_id"]==scenario)
    pose=next(x for x in gp["poses"] if x["key"]=="capture")
    a,b,c=co["pressure_coefficients_Pa"];P=np.maximum(0,a+b*X+c*Y)/1000;inside=np.zeros_like(X,dtype=bool)
    for foot in pose["foot_centers_m"]:
        inside|=(abs(X-foot[0])<=1.2)&(abs(Y-foot[1])<=.55)
        axis.add_patch(Rectangle((foot[0]-1.2,foot[1]-.55),2.4,1.1,fill=False,edgecolor="#172936",lw=1.2,zorder=4))
    im=axis.pcolormesh(X,Y,np.ma.masked_where(~inside,P),vmin=0,vmax=80,cmap="viridis",shading="auto")
    hull=np.array(co["hull_xy_m"]);hull=np.vstack([hull,hull[0]])
    axis.plot(hull[:,0],hull[:,1],"--",color=gray,lw=1.1,zorder=5)
    cop=co["cop_xy_m"];axis.plot(cop[0],cop[1],"D",color="white",mec="black",ms=7,zorder=6)
    axis.set_aspect("equal");axis.set_xlim(-2,2);axis.set_ylim(-1.8,1.8)
    axis.set_xlabel("X вперёд, м");axis.set_ylabel("Y влево, м")
    axis.set_title(f'{scenario.replace("X_+","X +")}° · {co["peak_pressure_kPa"]:.2f} кПа')
    axis.grid(alpha=.25)
fig.colorbar(im,ax=ax,label="Давление, кПа",shrink=.8,pad=.02)
fig.text(.5,-.035,"Ромб — центр давления полной внешней нагрузки; пунктир — выпуклый опорный контур.\n"
         "Цвета показывают принятую модель p=max(0,a+bx+cy), а не измеренную лесную почву. Площадь подошв неизменна: 5,28 м².",ha="center",fontsize=9)
fig.savefig(OUT/"foot_pressure_maps.png",dpi=170,bbox_inches="tight");plt.close(fig)

fig,ax=plt.subplots(2,2,figsize=(11,8.5),constrained_layout=True)
fig.suptitle("Проверка масс на ровной площадке · Подбор позы для каждой точки",fontsize=15,weight="bold")
for axis,summary in zip(ax.ravel(),M["heights"]):
    H=summary["height_m"];rows=sorted([r for r in M["samples"] if r["height_m"]==H],key=lambda r:r["upper_mass_kg"])
    for saw,color,label in [("small_left",blue,"Малая пила"),("large_right",orange,"Большая пила")]:
        part=[r for r in rows if r["selected_saw"]==saw]
        axis.plot([r["upper_mass_kg"] for r in part],[r["minimum_pressure_kPa"] for r in part],"o-",color=color,lw=1.8,ms=3,label=label)
    axis.axhline(80,color=red,ls="--",lw=1.2);axis.axvline(800,color=gray,ls=":",lw=1.2)
    axis.set_title(f'H = {H:g} м · Смена пилы при {summary["saw_switch_mass_kg"]:.2f} кг')
    axis.set_xlim(0,1050);axis.set_ylim(40,85);axis.set_xlabel("Верхняя расчётная масса дерева, кг")
    axis.set_ylabel("Минимум пикового давления, кПа");axis.grid(alpha=.7)
    axis.legend(loc="upper left",fontsize=9)
fig.text(.5,-.022,"Красная линия — условные 80 кПа; вертикальная серая — отдельный фильтр режима 800 кг.\n"
         "Верхняя граница не найдена до 1000 кг. Это проверка уравнений: зажим, апертура головок, динамика и CAD для каждой массы не подтверждены.",ha="center",fontsize=9)
fig.savefig(OUT/"flat_mass_envelope.png",dpi=170,bbox_inches="tight");plt.close(fig)
print("Rendered posture_and_slopes.png, foot_pressure_maps.png, flat_mass_envelope.png")
