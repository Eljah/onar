#!/usr/bin/env python3
"""Build the Russian engineering concept report from frozen v0.1 results.

Report layout only: this script does not replace or alter the mechanical solver.
Run from any directory with Python, ReportLab and Pillow installed.
"""
from pathlib import Path
import csv
import hashlib
import json
import math
import subprocess

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    Image, KeepTogether, Flowable,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PDF = OUT / 'forester_10m_report.pdf'
SPEC = json.loads((ROOT / 'design_spec.json').read_text())
DATA = json.loads((ROOT / 'results/summary.json').read_text())
VALID = json.loads((ROOT / 'cad/validation.json').read_text())
FCVALID = json.loads((ROOT / 'cad/freecad_validation.json').read_text())
REVIEW = json.loads((ROOT / 'cad/selected_geometry_review.json').read_text())
SOURCES = json.loads((ROOT / 'sources.json').read_text())
with (ROOT / 'cad/rhs_steel_mass.csv').open(newline='') as f:
    RHS = list(csv.DictReader(f))

assert hashlib.sha256((ROOT / 'design_spec.json').read_bytes()).hexdigest() == DATA['input_sha256']

def fontfile(pattern):
    return subprocess.check_output(['fc-match', '-f', '%{file}', pattern], text=True).strip()

pdfmetrics.registerFont(TTFont('DV', fontfile('DejaVu Sans')))
pdfmetrics.registerFont(TTFont('DV-Bold', fontfile('DejaVu Sans:style=Bold')))
pdfmetrics.registerFont(TTFont('DV-Oblique', fontfile('DejaVu Sans:style=Oblique')))
pdfmetrics.registerFont(TTFont('DV-Mono', fontfile('DejaVu Sans Mono')))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DV-Bold', italic='DV-Oblique', boldItalic='DV-Bold')

INK = colors.HexColor('#17313e')
MUTED = colors.HexColor('#526775')
ORANGE = colors.HexColor('#d78213')
TEAL = colors.HexColor('#1b6d5b')
RED = colors.HexColor('#ad3445')
LIGHT = colors.HexColor('#edf3f5')
LINE = colors.HexColor('#d5dfe4')
PAPER = colors.HexColor('#ffffff')
W, H = A4
MARGIN = 43
CW = W - 2*MARGIN

ST = {
    'body': ParagraphStyle('body', fontName='DV', fontSize=9.8, leading=14.1,
                           textColor=INK, spaceAfter=7),
    'small': ParagraphStyle('small', fontName='DV', fontSize=8.5, leading=12.0,
                            textColor=MUTED, spaceAfter=6),
    'tiny': ParagraphStyle('tiny', fontName='DV', fontSize=7.8, leading=10.8,
                           textColor=MUTED, spaceAfter=4),
    'title': ParagraphStyle('title', fontName='DV-Bold', fontSize=25, leading=30,
                            textColor=INK, spaceAfter=10),
    'subtitle': ParagraphStyle('subtitle', fontName='DV', fontSize=13.2, leading=18,
                               textColor=MUTED, spaceAfter=10),
    'h1': ParagraphStyle('h1', fontName='DV-Bold', fontSize=18.2, leading=23,
                         textColor=INK, spaceAfter=11),
    'h2': ParagraphStyle('h2', fontName='DV-Bold', fontSize=11.7, leading=16,
                         textColor=INK, spaceBefore=7, spaceAfter=6),
    'table': ParagraphStyle('table', fontName='DV', fontSize=8.7, leading=11.7,
                            textColor=INK, spaceAfter=0),
    'thead': ParagraphStyle('thead', fontName='DV-Bold', fontSize=8.5, leading=11.3,
                            textColor=colors.white, spaceAfter=0),
    'eq': ParagraphStyle('eq', fontName='DV', fontSize=10.0, leading=15.8,
                         textColor=INK, spaceAfter=7, leftIndent=10),
    'callout': ParagraphStyle('callout', fontName='DV-Bold', fontSize=10.2, leading=14.7,
                              textColor=INK, spaceAfter=0),
    'caption': ParagraphStyle('caption', fontName='DV', fontSize=8.0, leading=11.3,
                              textColor=MUTED, spaceBefore=4, spaceAfter=8),
}

def p(s, kind='body'):
    return Paragraph(str(s), ST[kind])

def n(x, decimals=0):
    return f'{x:,.{decimals}f}'.replace(',', ' ').replace('.', ',')

def spacer(h=5):
    return Spacer(1, h)

def table(rows, widths, header=True, small=False):
    cooked=[]
    for i,row in enumerate(rows):
        cooked.append([x if isinstance(x, Flowable) else p(x, 'thead' if header and i==0 else 'table') for x in row])
    t=Table(cooked, colWidths=widths, hAlign='LEFT', repeatRows=1 if header else 0)
    commands=[('VALIGN',(0,0),(-1,-1),'TOP'),
              ('LEFTPADDING',(0,0),(-1,-1),7), ('RIGHTPADDING',(0,0),(-1,-1),7),
              ('TOPPADDING',(0,0),(-1,-1),5.0 if small else 6.5),
              ('BOTTOMPADDING',(0,0),(-1,-1),5.0 if small else 6.5),
              ('LINEBELOW',(0,-1),(-1,-1),.55,LINE)]
    if header:
        commands += [('BACKGROUND',(0,0),(-1,0),INK), ('LINEBELOW',(0,0),(-1,0),0.6,INK)]
    start=1 if header else 0
    for i in range(start,len(rows)):
        if (i-start)%2==0:commands.append(('BACKGROUND',(0,i),(-1,i),LIGHT))
        commands.append(('LINEBELOW',(0,i),(-1,i),.25,LINE))
    t.setStyle(TableStyle(commands))
    return t

def callout(text, kind='warning'):
    bg = colors.HexColor('#fff1db') if kind=='warning' else colors.HexColor('#e9f3ef')
    accent = ORANGE if kind=='warning' else TEAL
    t=Table([[p(text,'callout')]], colWidths=[CW])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),bg),
                          ('LINEBEFORE',(0,0),(0,0),3,accent),
                          ('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),
                          ('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10)]))
    return t

def img(rel, width=CW, maxheight=None):
    path=ROOT/rel
    iw,ih=PILImage.open(path).size
    height=width*ih/iw
    if maxheight is not None and height>maxheight:
        width*=maxheight/height; height=maxheight
    z=Image(str(path),width=width,height=height)
    z.hAlign='CENTER'
    return z

def title(number,text):
    return p(f'{number:02d}  {text}','h1')

class ForceSketch(Flowable):
    """Exact station positions on the first 12 m, with illustrative force arrows."""
    def __init__(self):
        super().__init__();self.width=CW;self.height=165
    def draw(self):
        c=self.canv
        c.setFillColor(LIGHT);c.roundRect(0,0,CW,165,7,stroke=0,fill=1)
        c.setFillColor(MUTED);c.setFont('DV',8.4)
        c.drawString(12,150,'Схема ближайших 12 м ствола; координаты захватов и центра массы от комля')
        x0=24; scale=(CW-52)/12; y=87
        c.setStrokeColor(colors.HexColor('#93623b'));c.setLineWidth(7)
        c.line(x0,y,x0+12*scale,y)
        c.setStrokeColor(INK);c.setLineWidth(.7)
        c.line(x0,38,x0+12*scale,38)
        def arrow(x,ya,yb,col):
            c.setStrokeColor(col);c.setFillColor(col);c.setLineWidth(2)
            c.line(x,ya,x,yb)
            s=1 if yb>ya else -1
            path=c.beginPath();path.moveTo(x,yb);path.lineTo(x-4,yb-7*s);path.lineTo(x+4,yb-7*s);path.close()
            c.drawPath(path,stroke=0,fill=1)
        x1=x0+2.6*scale;x2=x0+4.6*scale;xg=x0+9.5*scale
        for x,lab in [(x0,'0'),(x1,'2,6 м'),(x2,'4,6 м'),(xg,'9,5 м')]:
            c.setStrokeColor(MUTED);c.setLineWidth(.7);c.line(x,34,x,42)
            c.setFillColor(INK);c.setFont('DV',8.2);c.drawCentredString(x,23,lab)
        arrow(x1,y-3,48,RED);arrow(x2,y+3,128,TEAL);arrow(xg,y+3,52,RED)
        c.setFont('DV-Bold',9.4);c.setFillColor(RED);c.drawCentredString(x1,6,'45,72 кН вниз')
        c.setFillColor(TEAL);c.drawCentredString(x2,134,'64,38 кН вверх')
        c.setFillColor(INK);c.drawCentredString(xg,109,'Вес с множителем 1,3')
        c.drawCentredString(xg,6,'18,66 кН вниз')

def footer(canvas,doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE);canvas.setLineWidth(.6)
    canvas.line(MARGIN,H-31,W-MARGIN,H-31)
    canvas.setFont('DV',8);canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN,H-23,'FORESTER / 10 м  •  инженерная компоновка 0.1')
    canvas.drawRightString(W-MARGIN,H-23,'14 декабря 2026')
    canvas.line(MARGIN,34,W-MARGIN,34)
    canvas.setFont('DV',7.6)
    canvas.drawString(MARGIN,22,'Предварительный расчёт. Полный цикл укладки и прочность не подтверждены.')
    canvas.drawRightString(W-MARGIN,22,f'{doc.page} / 10')
    canvas.restoreState()

story=[]
add=story.append

# 1. Cover and conclusion.
add(p('Робот-лесоруб<br/>высотой 10 метров','title'))
add(p('Параметрическая CAD-компоновка, развесовка и проверка обращения с сосной','subtitle'))
add(img('cad/forester_10m_isometric.png',width=410,maxheight=410))
add(p('Рис. 1. Реальная визуализация построенной CAD-сборки. Пила закреплена на правой ноге; два захвата расположены на руках; при работе выдвигаются четыре дополнительные опоры.','caption'))
add(callout('Создана первая расчётная версия. Деревья 15 м / 20 см и 20 м / 30 см проходят выбранную проверку наклона. Для 25 м / 40 см цель по плечу уже превышена. Укладка на грунт с неподвижным корпусом пока невозможна.'))
add(spacer(8))
add(p('<b>Что означает результат.</b> В модели есть воспроизводимая геометрия, массовый бюджет 31,4 т, распределение нагрузок между руками и проверка опор. Это позволяет целенаправленно менять конструкцию. Предположенные моменты приводов, свойства грунта и массы агрегатов ещё не подтверждены конструкцией и испытаниями.'))
add(PageBreak())

# 2. Layout and stages.
add(title(2,'Компоновка и этапы расчёта'))
add(p('Принята двуногая силовая рама с кабиной/головой, двумя манипуляторами и выносными опорами. Оси расчёта: X вперёд, Y влево, Z по нормали к опорной плоскости. Наклон ствола рассматривается в плоскости XZ.'))
add(table([
    ['Параметр','Принято в версии 0.1'],
    ['Высота от грунта до верхней точки','10,00 м'],
    ['Плечевые шарниры','X = 0; Y = ±1,65; Z = 7,20 м'],
    ['Длины звеньев каждой руки','3,00 + 3,20 = 6,20 м'],
    ['Положения захватов на дереве','2,60 и 4,60 м от комля; разнос 2,00 м'],
    ['Средняя точка захватов','X = 3,50; Y = 0; Z = 4,05 м'],
    ['Стопа / опорная оболочка стоп','3,20 × 1,80 м каждая / 3,20 × 5,40 м'],
    ['Выдвинутые опоры','Центры (±3,20; ±3,00) м; четыре пяты 1,40 × 1,40 м'],
    ['Граница опор / габарит исходной сборки','7,80 × 7,40 м / 8,07 × 7,40 × 10,00 м'],
    ['Пила в ноге','Диск Ø1,45 м; целевой срез Ø0,50 м'],
], [208,CW-208],small=True))
add(spacer(8))
add(p('Одинаковая геометрия связывает CAD и расчёт. При повороте дерева обновляются положения звеньев и массовых центров рук; пила переходит из рабочего положения в убранное. Сам ход уборки пилы пока не решён непрерывно.'))
add(p('Развесовка по этапам','h2'))
stage_rows=[['Этап','Состав','Масса, т','Центр массы X; Y; Z, м']]
stage_labels={
    'A':'Рама, ноги, руки и приводы; без рабочего оборудования',
    'B':'Оснащённая машина; руки у вертикального ствола, пила выдвинута',
    'C':'Машина и сосна 25 м / 40 см; ствол горизонтален, пила убрана',
}
for s in DATA['stage_summaries']:
    stage_rows.append([s['stage'],stage_labels[s['stage']],n(s['mass_kg']/1000,3),'; '.join(n(x,3) for x in s['actual_cg_m'])])
add(table(stage_rows,[35,221,68,CW-324]))
add(p('Это центры фактических назначенных масс, без искусственного увеличения массы дерева коэффициентом нагрузки. Полные габариты при повороте рук могут выходить за опорную площадку. Ходьба и проходимость между соседними деревьями на этом этапе не исследовались.','small'))
add(PageBreak())

# 3. Mass budget and geometry-derived subset.
add(title(3,'Массовый бюджет: 31,4 т'))
add(p('Общий бюджет задан по функциональным узлам. Корпуса двигателя, кабины, шарниров и головок являются габаритными телами: их заполненный объём нельзя умножать на плотность стали. Отдельно посчитан действительный объём показанных полых балок.'))
names={'feet':'Две стопы','shins':'Две голени с узлами','thighs':'Два бедра с узлами','pelvis':'Тазовая рама','torso':'Торс','powerpack':'Силовой блок','head_cab':'Кабина / голова','outriggers':'Выносные опоры','hydraulics_reserve':'Гидравлика и резерв массы'}
rows=[['Узел','Масса, кг','Примечание']]
for g in SPEC['mass_groups']:
    rows.append([names[g['name']],n(g['mass_kg']),'Бюджет узла'])
rows += [
    ['Два плечевых звена',n(2*SPEC['arm_mass_each_kg']['upper']),'700 кг на сторону'],
    ['Два предплечья',n(2*SPEC['arm_mass_each_kg']['fore']),'600 кг на сторону'],
    ['Плечевые и локтевые приводы','1 000','2 × (350 + 150) кг'],
    ['Две рабочие головки','2 600','1 300 кг на сторону; ориентир [S1]'],
    ['Ножная пила, каретка, привод и кожух','2 500','Единый бюджет подсистемы; ориентир [S2]'],
    ['<b>Итого оснащённая машина</b>','<b>31 400</b>','Без дерева'],
]
add(table(rows,[232,75,CW-307],small=True))
add(p('Согласование с объёмом полых балок','h2'))
add(table([
    ['Группы балок','Масса стали по CAD, кг'],
    ['Голени / бёдра','2 450 / 2 450'],
    ['Торс / выносные опоры','1 050 / 1 000'],
    ['Два плеча / два предплечья','980 / 840'],
    ['<b>Сумма проверенной части</b>','<b>8 770</b>'],
], [CW-170,170],small=True))
add(p('Сечения подобраны под выделенную часть бюджета при ρ = 7 850 кг/м³: A = 2t(b + h) - 4t²; m = ρAL. Совпадение массы проверено по объёму CAD. Оно не доказывает прочность тонких стенок, устойчивость, ресурс сварных швов или достаточность оставшейся массы на соединения.','small'))
add(PageBreak())

# 4. Biological load assumptions.
add(title(4,'Как оценена масса дерева'))
add(p('Высота дерева не определяет его вес. Для каждого случая заданы высота H и диаметр D на высоте 1,3 м (DBH). Корни не поднимаются; кора включена в условный объём ствола, крона добавлена отдельно.'))
add(p('m = (π/4) D² H f ρ (1 + k<sub>кроны</sub>)','eq'))
add(table([
    ['Параметр','Номинальный сценарий','Проверенная чувствительность'],
    ['Коэффициент формы ствола f','0,45','0,40-0,50'],
    ['Плотность сырого материала ρ','900 кг/м³','800-1 000 кг/м³'],
    ['Крона / масса ствола','0,15','0,10-0,30'],
    ['Положение центра массы от комля','0,38H','0,32H-0,45H'],
], [205,125,CW-330],small=True))
add(p('Ориентир плотности [S3]: среднее 878,9 кг/м³ в 20 299 наблюдениях сосновых балансов. Среднее хранение составляло 70 дней, поэтому это подтверждает порядок величины, а не массу конкретной свежесрубленной сосны.'))
rows=[['H, м','DBH, см','Масса, кг','Сценарии массы, кг','Срез у пня, см']]
for t in DATA['tree_cases']:
    rows.append([n(t['height_m']),n(t['dbh_m']*100),n(t['mass_kg']),f"{n(t['mass_low_kg'])}-{n(t['mass_high_kg'])}",n(t['cut_diameter_m']*100)])
add(table(rows,[49,68,91,171,CW-379]))
add(p('Диапазоны получены одновременной заменой допущений на выбранные нижние и верхние значения. Это сценарии, а не статистические доверительные интервалы. Биомассовые уравнения [S5] здесь не экстраполируются на крупные деревья.','small'))
add(p('Почему выбран центр массы 0,38H','h2'))
add(p('В геометрическом приближении A(z) пропорциональна 1 - z/H, и центр массы ствола находится на H/3. Если 15% массы ствола приходится на крону с центром на 0,7H, то:'))
add(p('s<sub>G</sub>/H = (1/3 + 0,15 × 0,7) / 1,15 = 0,381 ≈ 0,38.','eq'))
add(p('Это собственная модель распределения массы. Параметр формы 0,45 при DBH и форма дерева в CAD заданы отдельно; объёмы изображённых конусов не используются в расчёте биомассы. Диаметр среза принят равным 1,2 DBH и должен уточняться измерением комля.'))
add(PageBreak())

# 5. Load sharing and moments.
add(title(5,'Две руки: силы и моменты'))
add(p('У горизонтального дерева центр массы находится дальше обоих захватов. Поэтому одна рука удерживает ствол вверх, а другая действует вниз. Деление веса пополам в этом положении ошибочно. Для базовой сосны 25 м / 40 см s<sub>G</sub> = 9,50 м.'))
add(ForceSketch())
add(spacer(7))
add(p('W = 1,3mg = 18,66 кН;<br/>R<sub>2</sub> = W(s<sub>G</sub> - s<sub>1</sub>)/(s<sub>2</sub> - s<sub>1</sub>) = 64,38 кН;<br/>R<sub>1</sub> = W - R<sub>2</sub> = -45,72 кН.','eq'))
add(p('Знаки относятся к силам рук на дерево. Коэффициент 1,3 принят для предварительного увеличения нагрузки от дерева. Он не является результатом моделирования движения и не объявляется нормативным коэффициентом безопасности.'))
add(table([
    ['Величина, максимум за наклон 0-90°','Расчёт','Предполагаемая цель'],
    ['Момент плечевого узла','400,99 кН·м','400 кН·м'],
    ['Момент локтевого узла','228,82 кН·м','250 кН·м'],
    ['Внешняя сила в точке захвата','64,38 кН','100 кН'],
], [270,119,CW-389]))
add(spacer(7))
add(callout('Цель по плечу превышена на 0,25%. Малость превышения не создаёт запаса: исходные массы, центр дерева и приводы ещё условные. Случай 25 м / 40 см помечен как не прошедший проверку.'))
add(p('Расчёт суставов','h2'))
add(p('В плече и локте суммируются векторные моменты внешней силы дерева и собственного веса звеньев, приводов и головки. Сравнивается норма полного вектора момента с одинаковой целью для всех осей. Конкретная схема осей, редукторов, цилиндров и тормозов пока не выбрана.'))
add(p('Продольная нагрузка делится между руками поровну как дополнительное допущение. Для трения выводится N<sub>min</sub> = |R·u|/μ при μ = 0,45. Цель 100 кН не является силой сжатия челюстей: контакт с корой, срыв коры, изгиб кисти и гидрозамки требуют отдельной проверки.','small'))
add(PageBreak())

# 6. Capabilities and feeding loads.
add(title(6,'Какие деревья проходят расчёт'))
add(p('Таблица относится к неподвижной машине на горизонтальной плоскости, выдвинутым опорам и номинальным массам деревьев. Проверен заданный поворот 0-90° с шагом 1°. Положительный статус означает только прохождение перечисленных предварительных критериев.'))
rows=[['H / DBH','Масса, т','Плечо, кН·м','Загрузка рук','Итог наклона']]
for t in DATA['tree_cases']:
    status='Проходит' if t['screened_rotation_pass'] else ('Нет: плечо на границе' if t['height_m']==25 else ('Нет: руки и диаметр' if t['height_m']==30 else 'Нет: руки, диаметр, грунт'))
    rows.append([f"{n(t['height_m'])} м / {n(t['dbh_m']*100)} см",n(t['mass_kg']/1000,3),n(t['max_shoulder_moment_Nm']/1000,1),n(t['max_arm_utilization']*100,1)+'%',status])
add(table(rows,[99,67,88,83,CW-337],small=True))
add(img('results/load_and_capacity.png',width=CW))
add(p('Рис. 2. Слева: условный предел по рукам при центре массы 0,38H и заданные деревья. Справа: моменты плеч при повороте базовой сосны. Эти кривые не включают доказательство полного цикла укладки, реального зажима и прочности.','caption'))
add(p('Сучкорезные захваты добавляют нагрузку','h2'))
add(p('Идеальная внутренняя пара протяжки ±30 кН проверена в обоих направлениях. Худшее направление для базового дерева даёт плечо <b>493,86 кН·м</b>, локоть <b>268,39 кН·м</b> и максимальную загрузку <b>123,5%</b>. Суммарная внешняя нагрузка машины от этой пары не меняется, но отдельные руки нагружаются сильнее.'))
add(p('30 кН взяты как ориентир масштаба подачи головки PONSSE H7 [S1]; это не подтверждение режущей силы наших ножей. При тяжёлом сценарии дерева 25 м / 40 см, 2,042 т и центре 0,45H плечо достигает 632,23 кН·м (158,1% цели).'))
add(callout('Для всех пяти случаев завершённая укладка на землю имеет статус «не подтверждена»: ограничение кинематики сохраняется даже у лёгкого дерева.'))
add(PageBreak())

# 7. Contact and stability.
add(title(7,'Опоры, уклон и грунт'))
add(p('Первоначальные пяты 1 × 1 м не прошли целевые 80 кПа. Для базовой сосны максимум среднего давления на наиболее нагруженной пяте за траекторию равен <b>109,72 кПа</b>. Пяты увеличены до 1,4 × 1,4 м, и расчётное значение снизилось до <b>55,98 кПа</b>.'))
add(img('results/stability_and_ground.png',width=CW))
add(p('Рис. 3. Изменение геометрии по результату расчёта. Площадь контакта четырёх пят равна 7,84 м²; площадь их выпуклой оболочки не используется как контактная площадь.','caption'))
add(table([
    ['Условия, базовая сосна','K: только стопы','K: выносные опоры'],
    ['Горизонтальная плоскость','1,971','9,656'],
    ['Уклон 5° вперёд','1,417','7,962'],
    ['Уклон 10° вперёд','0,957','6,393'],
    ['10° + заданная инерция + ветер','0,612','4,054'],
], [247,128,CW-375],small=True))
add(p('K = сумма удерживающих моментов / сумма опрокидывающих моментов. Выбран порог K ≥ 1,5 и проверены четыре стороны опорного многоугольника. При 5° только стопы уже не дают выбранного запаса, а при 10° расчёт выходит за равновесие.'))
add(p('Комбинированный сценарий: уклон 10°, заданная инерционная нагрузка, соответствующая 0,5 м/с² вдоль X, и сила ветра 5 кН на 0,75H. Скорость ветра из этой силы не выводилась. Реальная работа на таком уклоне этим расчётом не разрешается.','small'))
add(p('Как распределены реакции','h2'))
add(p('В грунтовом расчёте всю нагрузку несут четыре пяты, а стопы разгружены. Принята жёсткая рама и одинаковая вертикальная жёсткость контактов; при центрах (±a, ±b), a = 3,2 м, b = 3,0 м:'))
add(p('R<sub>ij</sub> = N/4 [1 + sign(x<sub>i</sub>)x<sub>R</sub>/a + sign(y<sub>j</sub>)y<sub>R</sub>/b]; p<sub>ij</sub> = R<sub>ij</sub>/A.','eq'))
add(p('Отрицательная реакция означает потерю контакта и непригодность прежнего распределения. 80 кПа - допущение о грунте, которое нужно заменить измерением. Местные пики давления, осадка, гибкость пят и распределение веса между шестью контактами не решены. Масса увеличенных пят пока остаётся внутри общего бюджета опор и требует конструктивной проверки.','small'))
add(PageBreak())

# 8. Ground laydown geometry.
add(title(8,'Почему укладка ещё невозможна'))
add(callout('Горизонтальная поза на высоте 4,05 м достижима по длинам звеньев. Силовой предел для сосны 25 м / 40 см при этом превышен. Опустить ствол к грунту при неподвижных плечах и нынешних длинах рук невозможно.'))
add(spacer(8))
add(img('cad/pose_90.png',width=280,maxheight=280))
add(p('Рис. 4. Проверенное конечное положение поворота: ствол остаётся на высоте 4,05 м. Показанная поза не является укладкой на грунт.','caption'))
add(p('У дальней руки плечо находится на Z = 7,20 м, захват - на X = 4,50 м и Y = 0, поперечное смещение от плеча 1,65 м. Полная длина звеньев 6,20 м. Теоретическая нижняя граница:'))
add(p('z<sub>min</sub> = 7,20 - √(6,20² - 4,50² - 1,65²) = <b>3,267 м</b>.','eq'))
add(table([
    ['Целевая высота оси ствола','Мин. опускание плеч','Или полная длина дальней руки'],
    ['1,50 м','1,767 м','7,447 м'],
    ['0,30 м','2,967 м','8,401 м'],
], [196,143,CW-339]))
add(p('На теоретической границе рука полностью выпрямлена и находится в сингулярном положении. Реальному механизму нужен дополнительный запас по вылету, углам и управляемости. Контакт ветвей и ствола с грунтом ещё не введён.','small'))
add(p('<b>Следующая кинематическая версия:</b> сравнить приседание/наклон корпуса, телескопическое звено и перехват дерева. Любой вариант меняет положение масс и нагрузки; сначала нужно построить непрерывную траекторию до грунта, затем повторить проверки суставов, контактов и устойчивости.'))
add(PageBreak())

# 9. CAD validation and saw.
add(title(9,'Что подтверждено в CAD'))
add(table([
    ['Проверка','Результат и предел утверждения'],
    ['Основная сборка','128 корректных твёрдых тел; повторный импорт STEP успешен'],
    ['Документ FreeCAD','128 отдельных тел, все корректны; высота 10 000 мм'],
    ['Позы с деревом','0°, 45°, 90°; по 136 тел в каждой'],
    ['Выбранные пересечения','В трёх статических позах не обнаружены непреднамеренные пересечения ствола с проверенными деталями; диск, зубья, двигатель и кожух пилы не пересекают проверенные ноги и опоры'],
    ['Форма захватов','Ролики касаются условного ствола; ножи имеют радиальный зазор 6 мм; замыкающие створки выделены отдельно'],
], [163,CW-163],small=True))
add(p('Рабочие контакты пилы и захватов исключались из проверки непреднамеренных пересечений. Это ограниченная проверка выбранных пар деталей, а не доказательство отсутствия столкновений всей машины по полной траектории.'))
add(p('Пила: геометрическое уточнение','h2'))
add(p('При радиусе диска 0,725 м, радиусе ступицы 0,160 м и смещении центра пилы от оси дерева 0,4425 м целевой срез Ø0,500 м имеет одинаковый идеальный запас до ступицы и внешнего края: <b>32,5 мм</b>. Положение убранной пилы перенесено вперёд, чтобы устранить найденное пересечение с голеностопом.'))
add(p('Заводской ориентир Tigercat 5702 [S2] использует диск 1,45 м при однопроходном срезе 585 мм. Это показывает важность компоновки ступицы и кожуха; паспорт заводского изделия не переносится на нашу пилу. Мощность резания, прочность диска, непрерывный ход каретки и реакция резания на ногу пока не рассчитаны.'))
add(p('Численная проверка уравнений','h2'))
add(table([
    ['Контроль','Максимальная невязка'],
    ['Равновесие сил на дереве','1,46 × 10<super>-11</super> Н'],
    ['Равновесие моментов','5,82 × 10<super>-10</super> Н·м'],
    ['Длины звеньев обратной кинематики','1,33 × 10<super>-15</super> м'],
], [CW-190,190],small=True))
add(p('Невязки подтверждают исполнение выбранных уравнений, но не правдоподобие всех допущений. Документ FreeCAD содержит импортированные BREP-компоненты; параметрическое построение находится в исходном скрипте и JSON, а не в полном дереве производственных операций.','small'))
add(callout('Не выполнены: расчёт прочности и потери устойчивости, усталость и сварные соединения, выбор реальных гидроприводов и тормозов, динамика резания, ходьба, моделирование реального грунта и непрерывные проверки столкновений.'))
add(PageBreak())

# 10. References, reproducibility and concrete next step.
add(title(10,'Источники и продолжение проекта'))
add(p('Внешние сведения используются для проверки масштаба оборудования и свойств древесины. Все размеры, массовые бюджеты, цели суставов и выводы о нашей компоновке принадлежат модели v0.1. Источники проверены 14 декабря 2026 года.'))
source_texts={
    'S1':('PONSSE New H7. Официальные технические характеристики.',
          'Головка от 1 270 кг без ротатора и опций, подача 30 кН, давление 28 МПа. Масса и подача дают ориентир, но не грузовую характеристику нашего захвата.'),
    'S2':('Tigercat 5702 Felling Saw. Официальные характеристики.',
          'Полная головка 2 690 кг, диск 1 450 мм, однопроходный срез 585 мм. Собственная ножная подсистема проектируется отдельно.'),
    'S3':('Repola J., Heikkinen J., Lindblad J. (2021). Pulpwood green density prediction models and sampling-based calibration. Silva Fennica 55(4), 10539.',
          'Таблица 2: плотность сосновых балансов после хранения; DOI 10.14214/sf.10539.'),
    'S4':('PONSSE Scorpion Giant. Официальные технические характеристики.',
          'Ориентир масштаба серийной техники: стандартная масса 24 т, двигатель 210 кВт, момент подъёма крана 280 кН·м. Это не выбранная силовая установка робота.'),
    'S5':('Repola J. (2009). Biomass equations for Scots pine and Norway spruce in Finland. Silva Fennica 43(4), 625-647.',
          'Первичные модели сухой биомассы сосны. В расчётах этой версии используется явно заданная геометрическая модель; DOI 10.14214/sf.184.'),
    'S6':('CadQuery. Документация импорта и экспорта.',
          'Форматы STEP и сеточные представления; источник параметрической геометрии сохранён отдельно.'),
}
for s in SOURCES:
    a,b=source_texts[s['id']]
    add(p(f"<b>[{s['id']}] {a}</b> {b}<br/><link href=\"{s['url']}\" color=\"#1b6d5b\">{s['url']}</link>",'small'))
add(p('Воспроизводимость','h2'))
add(p('Единый набор параметров: <b>design_spec.json</b>. Механика: <b>analysis/src/ForesterAnalysis.java</b>, проект Java 17 / Maven, методика <b>analysis/METHOD_RU.md</b>. Численные результаты находятся в JSON и CSV; построение CAD - <b>cad/build_cad.py</b>. Отчёт пересоздаётся этим скриптом без изменения расчёта.','small'))
add(p('SHA-256 исходного JSON:<br/>'+DATA['input_sha256'][:32]+'<br/>'+DATA['input_sha256'][32:],'tiny'))
add(p('Три задачи следующей версии','h2'))
add(p('<b>1.</b> Построить полный цикл захвата и укладки до грунта с приседанием, телескопированием или перехватом; проверять всю траекторию и реальные оси суставов.<br/><b>2.</b> Увязать силовые сечения, соединения, цилиндры/редукторы и удерживающие тормоза с нагрузками и бюджетом массы, затем выполнить расчёт прочности.<br/><b>3.</b> Проверить опоры на измеренном грунте, раскрытие захватов и режущий модуль; повторить развесовку и все случаи деревьев после каждого изменения.','body'))
add(p('Результат первого этапа - измеримая исходная конструкция и список конкретных непрошедших критериев. Следующее изменение должно закрыть их расчётом и геометрией, прежде чем расширять заявляемый диапазон деревьев.','small'))

doc=SimpleDocTemplate(str(PDF),pagesize=A4,rightMargin=MARGIN,leftMargin=MARGIN,
                      topMargin=48,bottomMargin=47,title='Робот-лесоруб 10 м - инженерная компоновка v0.1',
                      author='FORESTER concept study',subject='CAD, развесовка, устойчивость и обращение с сосной')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(PDF)

