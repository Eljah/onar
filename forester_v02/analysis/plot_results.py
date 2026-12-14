"""Render existing Java JSON results; no physical calculation is performed here."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
S = json.loads((OUT / "summary.json").read_text())
P = json.loads((OUT / "pose_sweep.json").read_text())
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "#f7f9fb",
    "axes.edgecolor": "#a5b1bd", "grid.color": "#d9e0e6",
})
blue, orange, red = "#226b9c", "#d18420", "#b94242"
cases = [x for x in S["tree_cases"] if "max_arm_utilization" in x]
labels = [f'{x["height_m"]:g} м\n{x["dbh_m"]*100:g} см' for x in cases]
x = np.arange(len(cases))
fig, ax = plt.subplots(3, 1, figsize=(11, 10.8), constrained_layout=True)
fig.suptitle("FORESTER-10 v02 · Молодые сосны, две стопы без аутриггеров", fontsize=15, weight="bold")
nom = np.array([c["mass_kg"] for c in cases])
lo = np.array([c["mass_low_kg"] for c in cases])
hi = np.array([c["mass_high_kg"] for c in cases])
ax[0].errorbar(x, nom, yerr=np.array([nom-lo, hi-nom]), fmt="o", color=blue,
               capsize=5, markersize=7, lw=2, label="Номинал и заданные границы чувствительности")
ax[0].axhline(800, color=red, ls="--", lw=1.4, label="800 кг — фильтр по верхней массе")
for i, c in enumerate(cases):
    ax[0].annotate(f'{c["mass_kg"]:.0f} / {c["mass_high_kg"]:.0f}', (i, hi[i]), xytext=(0, 8),
                   textcoords="offset points", ha="center", fontsize=9)
ax[0].set_ylim(0, max(hi)*1.18)
ax[0].set_ylabel("Масса дерева, кг")
ax[0].set_xticks(x, labels)
ax[0].legend(loc="upper left", fontsize=9)
ax[0].grid(axis="y", alpha=.8)

upper_util = []
for c in cases:
    subset = [v for v in S["sensitivity_cases"]
              if v["case_id"] == c["case_id"] and str(v["bound_scenario"]).startswith("high_mass")]
    upper_util.append(max(v["max_arm_utilization"] for v in subset)*100)
ax[1].bar(x-.17, [c["max_arm_utilization"]*100 for c in cases], .34,
          color=blue, label="Номинальная масса, без протяжки")
ax[1].bar(x+.17, upper_util, .34, color=orange,
          label="Верхняя масса, края ЦМ и ±16 кН")
ax[1].axhline(100, color=red, ls="--", lw=1.4)
ax[1].set_ylim(0, max(110, max(upper_util)*1.1))
ax[1].set_ylabel("Макс. использование\nбюджетов рук, %")
ax[1].set_xticks(x, labels)
ax[1].legend(loc="upper left", fontsize=9)
ax[1].grid(axis="y", alpha=.8)
ax[1].text(.99,.91, "Плечо 200 / локоть 120 / запястье 40 кНм\nРезультирующая сила захвата 60 кН",
           transform=ax[1].transAxes, ha="right", va="top", fontsize=9,
           bbox=dict(facecolor="white", alpha=.9, edgecolor="none", pad=3))

ax[2].bar(x-.17, [c["max_design_foot_pressure_kPa"] for c in cases], .34,
          color=blue, label="Номинал, весь цикл")
ax[2].bar(x+.17, [c["max_upper_capture_cut_pressure_kPa"] for c in cases], .34,
          color=[orange if c["screened_envelope_pass"] else red for c in cases],
          label="Верхняя масса + рез 5 кН при захвате")
ax[2].axhline(80, color=red, ls="--", lw=1.4, label="Назначенный предел 80 кПа")
ax[2].set_ylim(0, 110)
ax[2].set_ylabel("Пиковое давление\nна стопе, кПа")
ax[2].set_xticks(x, labels)
ax[2].grid(axis="y", alpha=.8)
ax[2].legend(loc="upper left", fontsize=8)
fig.text(.5, -.015, "Прохождение — только в заданной модели на горизонтальном грунте. "
         "Крона сохранена; нагрузки приводов и грунта не сертифицированы.",
         ha="center", fontsize=9, color="#505b66")
fig.savefig(OUT/"young_tree_screening.png", dpi=170, bbox_inches="tight")
plt.close(fig)

poses = [p for p in P if p["case_id"] == "design_20_25"]
ix = np.arange(len(poses))
keys = ["capture", "horizontal", "crown_contact", "placement", "release"]
ticklabels = ["1", "2", "3", "4", "5"]
phase_caption = "1 — захват; 2 — горизонтально; 3 — касание кроны; 4 — комель на грунте; 5 — передача веса"
ticks = [next(i for i,p in enumerate(poses) if p["key"] == k) for k in keys]
fig, ax = plt.subplots(3, 1, figsize=(11, 10.8), constrained_layout=True)
fig.suptitle("Рабочая поза и ограничения грунта · Сосна 20 м / 25 см", fontsize=15, weight="bold")
ax[0].plot(ix, [p["robot_cg_m"][0] for p in poses], color=orange, lw=2, label="X центра масс робота")
ax[0].plot(ix, [p["robot_cg_m"][2] for p in poses], color=blue, lw=2, label="Z центра масс робота")
ax[0].set_ylabel("Координата центра масс, м")
ax[0].set_xticks(ticks, ticklabels)
ax[0].set_xlabel(phase_caption, fontsize=8)
ax[0].grid(alpha=.8)
ax[0].legend(loc="center right", fontsize=9)
ax[0].text(.02,.77, "10 м — нейтральная стойка; рабочий присед c = 0,959\n"
           "Таз 2,42 м; стопы не переставляются", transform=ax[0].transAxes, fontsize=9)

ax[1].plot(ix, [p["design_ground_contact"]["peak_pressure_kPa"] for p in poses],
           color=blue, lw=2, label="Пик давления, номинальная масса")
ax[1].axhline(80, color=red, ls="--", lw=1.4, label="Предел 80 кПа")
base = next(c for c in cases if c["case_id"] == "design_20_25")
ax[1].scatter([0], [base["max_upper_capture_cut_pressure_kPa"]], marker="D", color=orange,
              s=60, zorder=5, label="Верхняя масса + рез: 79,91 кПа")
ax[1].set_ylim(35, 90)
ax[1].set_ylabel("Давление на стопе, кПа")
ax[1].set_xticks(ticks, ticklabels)
ax[1].set_xlabel(phase_caption, fontsize=8)
ax[1].grid(alpha=.8)
ax[1].legend(loc="lower left", fontsize=9)

for axis, color, name in [("X", blue, "Наклон вдоль X (вперёд / назад)"),
                          ("Y", orange, "Наклон вдоль Y (влево / вправо)")]:
    values = [v for v in S["stress_cases"] if v["environment"].startswith(f"slope_{axis}_")]
    points = sorted((float(v["environment"].split("_")[-1]), v["max_design_foot_pressure_kPa"])
                    for v in values)
    if axis == "Y":
        zero = next(v for v in S["stress_cases"] if v["environment"] == "slope_X_0.0")
        points.append((0, zero["max_design_foot_pressure_kPa"])); points.sort()
    ax[2].plot([p[0] for p in points], [p[1] for p in points], "o-", color=color, lw=2, label=name)
ax[2].axhline(80, color=red, ls="--", lw=1.4, label="Предел 80 кПа")
ax[2].set_xticks([-10,-5,-3,0,3,5,10])
ax[2].set_xlabel("Уклон, градусы; исходная рабочая траектория не переоптимизируется")
ax[2].set_ylabel("Макс. давление за цикл, кПа")
ax[2].set_ylim(35, 180)
ax[2].grid(alpha=.8)
ax[2].legend(loc="upper left", fontsize=9)
fig.text(.5, -.015, "Шаги верхних графиков — положения модели, не секунды. "
         "Устойчивость лежащего дерева на склоне этим расчётом не подтверждается.",
         ha="center", fontsize=9, color="#505b66")
fig.savefig(OUT/"stability_and_ground.png", dpi=170, bbox_inches="tight")
plt.close(fig)
print("Rendered young_tree_screening.png and stability_and_ground.png")
