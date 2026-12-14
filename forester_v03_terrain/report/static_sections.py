"""Reusable methodology sections of the v0.3 supplement; no production writes."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
from reportlab.platypus import Spacer
from report_style import paragraph as p, table, callout, image, number as n, CW

ROOT=Path(__file__).resolve().parents[1]

def contact_method(pressure_figure=None):
    lower=json.loads((ROOT/'results/contact_area_lower_bound.json').read_text(encoding='utf-8'))
    story=[p('Как распределяется давление','h1')]
    story.append(p('Две подошвы остаются прямоугольниками 2,4 × 1,1 м. В отличие от расчёта 0.2, давление меняется по обеим координатам. Отрицательное давление заменяется отсутствием контакта: грунт в этой модели не тянет стопу вниз.'))
    story.append(p('p(x,y) = max(0, a + bx + cy);  ∫p dA = N;  ∫xp dA = M<sub>y,внеш</sub>;  ∫yp dA = −M<sub>x,внеш</sub>.','eq'))
    if pressure_figure is not None:
        story.append(image(pressure_figure,maxheight=220))
        story.append(p('Карта принятой эпюры под двумя стопами; белая зона не участвует в передаче нормальной нагрузки. Это расчётное распределение, а не измерение грунта.','caption'))
    story.append(p('Положительные части прямоугольников отсекаются прямой p = 0 и интегрируются точно. Общая аффинная функция соответствует одинаковой линейной нормальной податливости под условно жёстко связанной системой стоп. Без заданной жёсткости осадки и повороты основания не определены.'))
    story.append(p('Общий принцип линейной эпюры и частично сжатой зоны приведён в USACE EM 1110-2-2502, §3-9 [S6]. Для робота двумерные уравнения выведены отдельно. Нормативы стен, их коэффициенты и свойства основания на машину не переносятся.','small'))
    story.append(p('Сдвиг и рыскание','h2'))
    story.append(p('Нормальная эпюра не передаёт момент вокруг Z. Поэтому отдельно уравновешиваются две горизонтальные силы и M<sub>z</sub>; для каждой стопы проверяется |T<sub>i</sub>| ≤ μN<sub>i</sub>. В принятом достаточном распределении тяга пропорциональна N<sub>i</sub>, а остаточный момент передаётся парой сил между центрами давления. Собственное кручение внутри пятна и поиск наилучшего распределения трения не используются.'))
    story.append(callout(f'Абсолютный нижний предел максимального давления — среднее N/A. Для верхней массы дерева {n(lower["tree_upper_mass_kg"],1)} кг оно равно {n(lower["mean_pressure_kpa_level"],2)} кПа. При назначенном пределе 40 кПа подошвы превышают минимальную площадь идеально равномерного контакта лишь на {n((lower["minimum_area_at_uniform_pressure"][0]["available_area_ratio"]-1)*100,2)}%. Разножка не увеличивает площадь 5,28 м².'))
    return story

def saw_switch_method():
    data=json.loads((ROOT/'results/mass_geometry_thresholds.json').read_text(encoding='utf-8'))
    story=[p('Высота, масса и переключение пилы','h1')]
    story.append(p('Масса в поиске — верхняя оценка физической массы дерева. Множитель 1,3 для расчётной силы применяется отдельно. По мере изменения массы восстанавливается соответствующий DBH; назначенный диаметр среза равен 1,20 DBH.'))
    story.append(image(ROOT/'results/mass_geometry_thresholds.png',maxheight=250))
    story.append(p('На этом графике показаны только выбор пилы и совместные фильтры задания. Он не является грузовой характеристикой машины. Механические результаты приводятся отдельно.','caption'))
    rows=[['Высота, м','Масса при смене пилы, кг','Совместный фильтр DBH / массы, кг']]
    for row in data['rows']:
        rows.append([n(row['height_m']),n(row['small_saw_upper_tree_mass_threshold_kg'],1),n(row['mission_size_mass_filter_kg'],1)])
    story.append(table(rows,[CW*.19,CW*.35,CW*.46]))
    story.append(p('При DBH = 26,667 см целевой срез достигает 32 см. Сразу за этой точкой требуется большая пила, и развесовка меняется скачком. Поэтому две ветви расчёта проверяются отдельно; гладкая линия или двоичный поиск единственной границы могут скрыть промежуток отказа.'))
    story.append(callout('Для дерева высотой 22 м переключение приходится на 798,7 кг — всего примерно на 1,3 кг ниже заданного фильтра 800 кг. Эти значения нужно различать даже при обычном шаге сканирования 5 кг.'))
    return story

def audit_and_limits(extra_files=None):
    review=json.loads((ROOT/'results/independent_contact_review.json').read_text(encoding='utf-8'))
    global_review=json.loads((ROOT/'results/independent_terrain_review.json').read_text(encoding='utf-8'))
    sources=json.loads((ROOT/'sources.json').read_text(encoding='utf-8'))
    source=next(s for s in sources if s['id']=='S6')
    story=[p('Проверка и границы результата','h1')]
    story.append(p(f'Контактный решатель проверен независимо на {review["cases_checked"]} заданных полях давления: полный и частичный контакт, диагональное отсечение, разножка обоих знаков и одна нагруженная стопа. Вместо многоугольных моментов использовано интегрирование положительных интервалов с квадратурой Гаусса; выпуклая оболочка отдельно сверена с QHull.'))
    story.append(table([
        ['Независимая проверка','Максимальное расхождение'],
        ['Нормальная сила',f'{review["max_force_residual_N"]:.2e} Н'],
        ['Первые моменты нормального давления',f'{review["max_first_moment_residual_Nm"]:.2e} Н·м'],
        ['Площадь сжатой зоны',f'{review["max_contact_area_difference_m2"]:.2e} м²'],
        ['Нормальная реакция отдельной стопы',f'{review["max_foot_normal_difference_N"]:.2e} Н'],
    ],[CW*.59,CW*.41]))
    story.append(p(f'Вся машина проверена дополнительно: {global_review["scenario_count"]} сценариев и {global_review["all_load_cases_rechecked_including_ideal_unload"]} нагрузочных случаев. Максимальная невязка внешних сил — {global_review["max_residuals"]["ground_force_N"]:.2e} Н, моментов — {global_review["max_residuals"]["ground_moment_Nm"]:.2e} Н·м. Отдельно сверены масса 20 т, центры массы, звенья, руки, отмена внутренней протяжки и сохранение момента исходно вертикального ствола.','small'))
    story.append(p('Такая сходимость подтверждает реализацию выбранных уравнений. Она не подтверждает назначенные массы, реальные приводы, свойства основания или способность машины пройти между деревьями.'))
    story.append(p('Отпускание дерева на склоне','h2'))
    story.append(p('Проверка машины доводится до геометрии касания сохранённой жёсткой кроны и комля, пока дерево удерживают руки. Полностью разгруженная машина рассматривается отдельно. Равновесие отпущенного дерева, трение его контактов, податливость ветвей и возможное скатывание не установлены. После полного удаления ветвей контактная схема меняется.'))
    story.append(p('Что означает результат поиска','h2'))
    story.append(p('Это лучший найденный вариант в конечной сетке положений. Проверяются выбранные нагрузки и дискретные позы; глобальный оптимум и непрерывная траектория не доказаны. Переход в разножку, шаг на одной ноге, реальные пределы шарниров и шлангов, прочность, гидравлические переходные процессы и динамика падения требуют отдельной работы.'))
    if extra_files:
        rows=[['Файл','Назначение'],*extra_files]
        story.append(table(rows,[CW*.49,CW*.51]))
    story.append(p('Источник нового допущения','h2'))
    story.append(p('<b>[S6]</b> USACE. EM 1110-2-2502. Retaining and Flood Walls. 29 September 1989, §3-9, рис. 3-5.','small'))
    url_attr=escape(source['url'],{'"':'&quot;'})
    story.append(p(f'<link href="{url_attr}" color="#1b6d5b">{escape(source["url"])}</link>','tiny'))
    return story
