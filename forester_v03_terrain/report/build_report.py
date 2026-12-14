#!/usr/bin/env python3
"""Build a six-page Russian supplement from frozen terrain/CAD result files."""
from pathlib import Path
import hashlib
import json
from xml.sax.saxutils import escape
from reportlab.platypus import PageBreak,Spacer,Table,TableStyle
from report_style import paragraph as p,table,callout,image,number as n,document,footer,CW
from static_sections import contact_method,audit_and_limits
from plot_supplement import make_all

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
PDF=OUT/'forester_10m_v03_terrain_report.pdf'
read=lambda name:json.loads((ROOT/name).read_text(encoding='utf-8'))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
terrain=read('terrain_spec.json');base=read('base_machine_spec.json')
data=read('results/baseline_summary.json');mass=read('results/mass_envelope.json')
cad=read('cad/selected_geometry_review.json');contact_review=read('results/independent_contact_review.json')
audit=read('results/independent_terrain_review.json');clamp=read('results/gripper_clamp_requirement.json')
joints=read('results/selected_joint_demands.json');sawcheck=read('results/saw_foot_slope_precheck.json')
geometry=read('results/mass_geometry_thresholds.json')
thash=sha(ROOT/'terrain_spec.json');bhash=sha(ROOT/'base_machine_spec.json')
for tag,obj in [('baseline',data),('mass',mass),('CAD review',cad),('independent review',audit)]:
    assert obj['terrain_spec_sha256']==thash,(tag,'terrain snapshot mismatch')
assert cad['pose_source_sha256']==sha(ROOT/'results/selected_poses.json'),'CAD pose snapshot mismatch'
assert joints['source_sha256']==sha(ROOT/'results/selected_trajectories.json'),'Joint extrema snapshot mismatch'
assert all(sha(ROOT/name)==value for name,value in audit['input_files_sha256'].items()),'Independent review must match final result files'
cases={row['scenario_id']:row for row in data['cases']}
flat=cases['X_+0'];best=flat['best'];secondary=flat['least_capture_crouch_at_64kPa']
cmp=read('results/flat_model_and_stance_comparison.json')
joint_map={r['scenario_id']:r['maxima'] for r in joints['cases']}
make_all()
story=[]
add=story.append

def pair(left,right,cap_left,cap_right,height=205):
    obj=Table([[image(ROOT/left,(CW-14)/2,height),image(ROOT/right,(CW-14)/2,height)],
               [p(cap_left,'caption'),p(cap_right,'caption')]],colWidths=[CW/2,CW/2])
    obj.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),3),
                            ('RIGHTPADDING',(0,0),(-1,-1),3),('TOPPADDING',(0,0),(-1,-1),0),
                            ('BOTTOMPADDING',(0,0),(-1,-1),0)]))
    return obj

# 1 — outcome, comparison controls, and actual joint loads.
add(p('Уклоны и разножка','title'))
add(p('FORESTER-10 · дополнение v0.3 к компоновке без аутриггеров','subtitle'))
add(p('Масса машины 20 т и две стопы 2,4 × 1,1 м сохранены. Для базовой сосны 20 м / DBH 25 см использована верхняя масса 638,14 кг, расчётный множитель силы 1,3, оба крайних положения центра массы, протяжка ±16 кН и четыре направления реакции резания 5 кН.'))
add(callout(f'На ровной площадке лучший проверенный вариант снизил максимум давления до {n(best["max_peak_pressure_kPa"],2)} кПа при назначенном пределе 80 кПа. Это результат принятой квазистатической модели. Для него отдельно проверены две CAD-позы; непрерывный путь движения не подтверждён.',True))
add(Spacer(1,8));add(image(OUT/'figures/pressure_comparison.png',maxheight=183))
add(p('Изменение модели контакта отделено от изменения позы. Все столбцы относятся к верхней массе базового дерева и проверенным нагрузкам, а не к номинальной массе 457 кг.','caption'))
add(p('Какая поза дала этот результат','h2'))
add(p('В захвате c = 1,00; таз дополнительно смещён на −0,30 м по X. Центры стоп имеют X = +0,60 и −0,60 м при Y = −1 и +1 м: продольная разножка составляет 1,20 м. Увеличилась длина опорной оболочки, площадь подошв осталась 5,28 м². Поиск охватывает 315 комбинаций на каждый уклон; далее проверяются ведущие кандидаты по полной выборочной траектории.'))
add(p(f'Менее глубокий захват найден при c = {n(secondary["capture_crouch"],2)} и максимуме {n(secondary["max_peak_pressure_kPa"],2)} кПа. В последующей части этого цикла присед увеличивается до c = {n(secondary["maximum_crouch"],3)}; это не весь цикл на одной высоте.'))
jm=joint_map['X_+0']
rows=[['Сустав','Максимум, кН·м','Назначенная цель, кН·м']]
for key,title in [('hip','Тазобедренный'),('knee','Колено'),('wrist','Запястье')]:
    rows.append([title,n(jm[key+'_moment_Nm']['value']/1000,1),n(joints['moment_budgets_Nm'][key]/1000)])
add(table(rows,[CW*.43,CW*.26,CW*.31]))
add(p('Снижение давления не отменяет нагрузок на шарниры. В таблице — разные максимумы цикла; приводы и прочность по этим целям ещё не подобраны.','small'))

# 2 — pressure distribution and model limits.
add(PageBreak());story.extend(contact_method(OUT/'figures/pressure_footprints.png'))

# 3 — slopes and separate numerical/CAD status.
add(PageBreak());add(p('Ствол на уклоне остаётся вертикальным','h1'))
add(p('Ось Z направлена по нормали к площадке. Исходная ось дерева u₀ = −g/|g|, поэтому в местных координатах она отклоняется от Z. При +X верх дерева смещается к корпусу. Плоскость активного диска перпендикулярна исходной оси дерева.'))
add(p('Для исходно вертикального дерева r<sub>c</sub> = r<sub>b</sub> + l<sub>c</sub>u₀ и r<sub>c</sub> × mg = r<sub>b</sub> × mg. Центр массы вдоль ствола не меняет этот момент в захвате; после поворота ствола он вновь влияет на нагрузки.','small'))
add(image(OUT/'figures/slope_pressure.png',maxheight=175))
add(p('Точки — отдельные расчёты с выбором позы. Линии не устанавливают разрешённый диапазон промежуточных уклонов. Направления X и Y проверены отдельно; составные уклоны не рассчитывались.','caption'))
rows=[['Угол','p<sub>max</sub> при X, кПа','CAD для X','p<sub>max</sub> при Y, кПа','CAD для Y']]
for angle in [-10,-5,-3,0,3,5,10]:
    x=cases[f'X_{angle:+d}'];y=flat if angle==0 else cases[f'Y_{angle:+d}']
    status='2 позы: выбранные пары без пересечений' if angle in (0,3,5) else 'захват отклонён' if angle==10 else 'не проверено'
    rows.append([f'{angle:+d}°' if angle else '0°',n(x['best']['max_peak_pressure_kPa'],2),status,
                 n(y['best']['max_peak_pressure_kPa'],2),'общая строка 0°' if angle==0 else 'не проверено'])
add(table(rows,[CW*.10,CW*.19,CW*.27,CW*.19,CW*.25]))
add(callout('Вариант +X 10° не принят: давление 88,13 кПа превышает 80 кПа, а точная CAD-проверка обнаружила пересечение правого захвата с головой машины. Численный проход остальных направлений не означает, что их геометрия проверена.'))

# 4 — mass scan and the discontinuous saw change, without a fabricated capacity.
add(PageBreak());add(p('Массовая ветвь: предел ещё не найден','h1'))
add(p(f'На ровной площадке проверены {len(mass["samples"])} точки для высот 12, 16, 20 и 22 м, включая обе стороны переключения пилы. Во всех выбранных численных случаях до 1000 кг выполнены принятые ограничения сил и 80 кПа. Верхняя механическая граница не найдена внутри диапазона; 1000 кг — его конец, а не установленная грузоподъёмность.'))
add(image(OUT/'figures/mass_pressure_branches.png',maxheight=175))
add(p('Сплошные участки — малая пила, штриховые — большая. Между ветвями линия разорвана. График относится только к ровной площадке; CAD и раскрытие головок для новой массовой ветви не проверены.','caption'))
rows=[['Высота,<br/>м','Смена пилы,<br/>кг','DBH при 1000 кг,<br/>см','p<sub>max</sub> при 1000 кг,<br/>кПа','Фильтр DBH / массы,<br/>кг']]
for geo in geometry['rows']:
    h=geo['height_m'];sample=next(r for r in mass['samples'] if r['height_m']==h and r['upper_mass_kg']==1000)
    rows.append([n(h),n(geo['small_saw_upper_tree_mass_threshold_kg'],1),n(100*sample['dbh_m'],2),
                 n(sample['best']['max_peak_pressure_kPa'],2),n(geo['mission_size_mass_filter_kg'],1)])
add(table(rows,[CW*.12,CW*.18,CW*.22,CW*.24,CW*.24]))
add(p('Фильтры задания остаются совместными: H ≤ 22 м, DBH ≤ 30 см и верхняя масса ≤ 800 кг, затем ограничения конкретной позы. При 1000 кг первые три высоты в таблице дополнительно выходят за DBH 30 см. Геометрический фильтр не заменяет проверку механики.','small'))
rows20=sorted([r for r in mass['samples'] if r['height_m']==20 and r['sample_label']!='coarse'],key=lambda r:r['upper_mass_kg'])
near20=sorted(mass['samples'],key=lambda r:abs(r['upper_mass_kg']-726.056968829641) if r['height_m']==20 else 1e9)[:3]
small=next(r for r in near20 if r['selected_saw']=='small_left');large=next(r for r in near20 if r['selected_saw']=='large_right')
add(p(f'Для H = 20 м переход около 726,06 кг меняет максимум давления примерно с {n(small["best"]["max_peak_pressure_kPa"],2)} до {n(large["best"]["max_peak_pressure_kPa"],2)} кПа. Это скачок развесовки. Базовое дерево 638 кг использует малую пилу; его результат на +5° нельзя переносить на дерево 800 кг с большой пилой.'))
add(callout('60 кН в коде — бюджет результирующей силы захвата, не усилие выбранного привода зажима. При μ = 0,35 и протяжке 16 кН сумма нормальных сил сжатия должна быть не менее 57,34 / 60,29 / 63,93 кН для 638 / 800 / 1000 кг соответственно. Челюсти и привод не подобраны.'))
add(p('Если отдельно назначить именно предел нормального сжатия 60 кН, условная граница при этой протяжке будет 784,13 кг. Такой дополнительный фильтр в выполненный поиск не включён.','small'))

# 5 — exact selected geometry checks, with the rejected pose and cutter limits.
add(PageBreak());add(p('CAD: что подтверждено в отдельных позах','h1'))
add(pair('cad/terrain_X5_capture.png','cad/terrain_X10_collision.png',
         'Захват на +X 5°: выбранные пары деталей не пересекаются. Площадочная система координат; стрелка показывает g.',
         'Отказ на +X 10°: правый захват пересекает голову. Красным выделены детали с точным BREP-пересечением.',height=215))
rows=[['Проверенный случай','Результат выбранных пар']]
for name in ['X_+0__capture','X_+0__placement','X_+3__capture','X_+3__placement','X_+5__capture','X_+5__placement','X_+10__capture']:
    code,phase=name.split('__');caption={'capture':'захват','placement':'геометрия укладки'}[phase]
    count=cad['selected_poses'][name]['selected_overlap_count']
    rows.append([code.replace('_',' ')+'° · '+caption,'0 найденных пересечений' if count==0 else f'{count} пересечения, поза отклонена'])
add(table(rows,[CW*.48,CW*.52]))
add(p('На +10° обнаружены пары R_grip_frame_upper ↔ sensor_head_shell и R_grip_jaw_1 ↔ sensor_head_shell. Это столкновение захвата с головой; предварительный индикатор «голова–ствол» не определял точную пару деталей.','small'))
add(p('Большая пила ограничивает разножку на уклоне','h2'))
rows=[['Уклон +X','s = 0','|s| = 0,30 м','|s| = 0,60 м']]
for angle in (0,3,5):
    states=[]
    for half in (0,.3,.6):
        subset=[r for r in sawcheck['cases'] if r['saw']=='large_right' and r['slope_X_deg']==angle and abs(r['stagger_m'])==half]
        states.append('пересечение' if any(r['selected_pair_collision'] for r in subset) else 'не найдено')
    rows.append([f'{angle}°',*states])
add(table(rows,[CW*.18,CW*.24,CW*.29,CW*.29]))
add(p('Это отдельная проверка компонентов «пила–стопа», всего 30 сочетаний двух пил, трёх уклонов и пяти разножек. Малая пила прошла 15 из 15 выбранных сочетаний; при большой на +5° возможен контакт кожуха уже при |s| = 0,30 м. Полный путь подачи и уборки пилы не проверен.','small'))

# 6 — independent audit, release limitation, files and source.
add(PageBreak());story.extend(audit_and_limits())
add(p('Воспроизводимые материалы','h2'))
add(p('Условия: terrain_spec.json и base_machine_spec.json. Результаты: results/baseline_summary.json, mass_envelope.json, selected_trajectories.json. Код: analysis/src/TerrainAnalysis.java и ContactFoundation.java. Независимые проверки: review/. Весь комплект, команды запуска и описание CAD — в основном README и README_CAD.md.','small'))
add(p('Снимок условий v0.3: '+thash+'<br/>Исходная машина v0.2: '+bhash,'tiny'))

document(PDF).build(story,onFirstPage=footer,onLaterPages=footer)
print(PDF)
