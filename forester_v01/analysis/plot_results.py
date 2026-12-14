"""Render scientific plots from the Java output, without recomputing mechanics."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
s = json.loads((ROOT / "results/summary.json").read_text())
poses = json.loads((ROOT / "results/pose_sweep.json").read_text())
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.grid": True,
                     "grid.alpha": .18, "figure.facecolor": "white"})
green, orange, blue, red = "#1a6b56", "#d38425", "#346a91", "#b53743"

fig, ax = plt.subplots(1, 2, figsize=(13.6, 5.6), constrained_layout=True)
cap = s["capacity_vs_height"]
h = [c["height_m"] for c in cap]
ax[0].plot(h, [c["arm_mass_limit_kg"] / 1000 for c in cap], color=green,
           marker="o", label="Условный предел рук, CG = 0,38H")
cases = s["tree_cases"]
hc = np.array([c["height_m"] for c in cases])
mc = np.array([c["mass_kg"] / 1000 for c in cases])
ml = np.array([c["mass_low_kg"] / 1000 for c in cases])
mh = np.array([c["mass_high_kg"] / 1000 for c in cases])
ax[0].errorbar(hc, mc, yerr=[mc-ml, mh-mc], color=orange, marker="s", capsize=5,
               linewidth=2, label="Заданные сосны и сценарии массы")
for c in cases:
    ax[0].annotate(f"DBH {c['dbh_m']*100:.0f} см", (c["height_m"], c["mass_kg"] / 1000),
                   xytext=(0, 14), textcoords="offset points", ha="center", fontsize=8.5)
ax[0].set(xlabel="Высота дерева, м", ylabel="Масса дерева, т", ylim=(0, 9), xlim=(9, 36),
          title="Ограничение рук и масса деревьев")
ax[0].legend(loc="upper right", fontsize=8.5)

bp = [p for p in poses if p["height_m"] == 25]
angles = [p["theta_deg"] for p in bp]
for i, name, color in [(0, "Плечо нижнего захвата", blue), (1, "Плечо верхнего захвата", green)]:
    ax[1].plot(angles, [p["arms"][i]["shoulder_moment_Nm"] / 1000 for p in bp], color=color,
               linewidth=2.4, label=name)
ax[1].axhline(400, color=red, linestyle="--", linewidth=1.5, label="Заданная цель 400 кН·м")
ax[1].set(xlabel="Наклон от вертикали, °", ylabel="Модуль момента плеча, кН·м", xlim=(0, 90),
          ylim=(0, 445), title="Сосна 25 м / 40 см: 1,463 т")
ax[1].annotate("401 кН·м: граница цели превышена", xy=(90, 401), xytext=(40, 330),
               arrowprops={"arrowstyle": "->", "color": red}, color=red, fontsize=9)
ax[1].legend(loc="upper left", fontsize=8.5)
fig.suptitle("Предварительный расчёт нагрузки • версия 0.1", fontsize=16, fontweight="bold")
fig.supxlabel("Цели суставов условные; множитель нагрузки дерева 1,3. Это не паспорт грузоподъёмности.", fontsize=9)
fig.savefig(ROOT / "results/load_and_capacity.png", dpi=190)
plt.close(fig)

fig, ax = plt.subplots(1, 2, figsize=(13.6, 5.6), constrained_layout=True)
x = np.arange(len(cases))
ax[0].bar(x-.18, [c["initial_1m_pad_max_design_pressure_kPa"] for c in cases], .36,
          color=orange, label="Исходные площадки 1×1 м")
ax[0].bar(x+.18, [c["max_design_pad_pressure_kPa"] for c in cases], .36,
          color=green, label="Увеличенные площадки 1,4×1,4 м")
ax[0].axhline(80, color=red, linestyle="--", label="Условный грунт 80 кПа")
ax[0].set(xticks=x, xticklabels=[f"{c['height_m']:.0f} м\n{c['dbh_m']*100:.0f} см" for c in cases],
          ylabel="Максимум среднего давления площадки, кПа", title="Изменение опор по результатам расчёта")
ax[0].legend(fontsize=8.5)

env = {c["environment"]: c for c in s["stress_cases"] if c["feed_force_N"] == 0}
names = ["level_quasistatic", "slope5deg", "slope10deg", "combined_slope10_inertia0.5_wind5kN"]
labels = ["Горизонт", "Уклон 5°", "Уклон 10°", "10° + инерция\n+ ветер"]
xx = np.arange(len(names))
for off, key, col, name in [(-.18, "min_feet_stability_ratio", orange, "Только стопы"),
                             (.18, "min_outrigger_stability_ratio", green, "Выдвинутые опоры")]:
    vals = [env[k][key] for k in names]
    ax[1].bar(xx+off, vals, .36, color=col, label=name)
    for a, v in zip(xx+off, vals): ax[1].text(a, v+.12, f"{v:.2f}", ha="center", va="bottom", fontsize=8.5)
ax[1].axhline(1.5, color=red, linestyle="--", label="Выбранный порог K=1,5")
ax[1].set(xticks=xx, xticklabels=labels, ylabel="Минимальный коэффициент моментов K",
          ylim=(0, 11.8), title="Устойчивость: сосна 25 м / 40 см")
ax[1].legend(fontsize=8.5, loc="upper right")
fig.suptitle("Опорная схема и давление на грунт • версия 0.1", fontsize=16, fontweight="bold")
fig.supxlabel("Вся нагрузка на 4 площадках; одинаковая вертикальная жёсткость контактов. Грунт и контакт требуют уточнения.", fontsize=9)
fig.savefig(ROOT / "results/stability_and_ground.png", dpi=190)
plt.close(fig)
print("Rendered results/load_and_capacity.png and results/stability_and_ground.png")
