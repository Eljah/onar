#!/usr/bin/env python3
"""Build the Russian FORESTER-10 v0.2 concept report from the shared snapshot.

This file owns report layout only. It never changes the CAD or mechanics inputs.
Run after the final mechanics and CAD outputs have the same input SHA-256.
Dependencies: Python 3, ReportLab, Pillow, Matplotlib; DejaVu fonts.
"""
from pathlib import Path
import hashlib
import json
import math
import subprocess
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    Image, Flowable,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PDF = OUT / 'forester_10m_v02_report.pdf'
SPEC = json.loads((ROOT / 'design_spec.json').read_text(encoding='utf-8'))
DATA = json.loads((ROOT / 'results/summary.json').read_text(encoding='utf-8'))
CADPOSES = json.loads((ROOT / 'results/cad_poses.json').read_text(encoding='utf-8'))
VALID = json.loads((ROOT / 'cad/validation.json').read_text(encoding='utf-8'))
REVIEW = json.loads((ROOT / 'cad/selected_geometry_review.json').read_text(encoding='utf-8'))
SOURCES = json.loads((ROOT / 'sources.json').read_text(encoding='utf-8'))
FC_PATH = ROOT / 'cad/freecad_validation.json'
FCVALID = json.loads(FC_PATH.read_text(encoding='utf-8')) if FC_PATH.exists() else {}
POSES = json.loads((ROOT / 'results/pose_sweep.json').read_text(encoding='utf-8'))
INPUT_HASH = hashlib.sha256((ROOT / 'design_spec.json').read_bytes()).hexdigest()
for label, artifact in [('mechanics', DATA), ('CAD poses', CADPOSES), ('CAD', VALID)]:
    if artifact.get('input_sha256') != INPUT_HASH:
        raise RuntimeError(f'{label} output belongs to a different input snapshot')

BASE = next(x for x in DATA['tree_cases'] if x['case_id'] == 'design_20_25')
LIMIT = next(x for x in DATA['tree_cases'] if x['case_id'] == 'design_22_30')
BASE_POSES = {p['key']: p for p in DATA['baseline_poses']}
CAD = {p['key']: p for p in CADPOSES['poses']}
YOUNG = [p for p in DATA['tree_cases'] if 'max_arm_utilization' in p]
UPPER = [p for p in DATA['stress_cases'] if p['environment'].startswith('upper_mass')]
UPPER_P = max(p['max_design_foot_pressure_kPa'] for p in UPPER)
UPPER_K = min(p['min_feet_stability_ratio'] for p in UPPER)
CUT_P = BASE['max_upper_capture_cut_pressure_kPa']
DIAG = next(p for p in DATA['posture_diagnostics'] if p['height_m'] == 20)
BUDGET = SPEC['screening']


def fontfile(pattern):
    result = subprocess.check_output(['fc-match', '-f', '%{file}', pattern], text=True).strip()
    if not result:
        raise RuntimeError('DejaVu font not found')
    return result


for name, pattern in [('DV', 'DejaVu Sans'), ('DV-Bold', 'DejaVu Sans:style=Bold'),
                      ('DV-Oblique', 'DejaVu Sans:style=Oblique'), ('DV-Mono', 'DejaVu Sans Mono')]:
    pdfmetrics.registerFont(TTFont(name, fontfile(pattern)))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DV-Bold', italic='DV-Oblique', boldItalic='DV-Bold')

INK = colors.HexColor('#17313e')
MUTED = colors.HexColor('#526775')
ORANGE = colors.HexColor('#d78213')
TEAL = colors.HexColor('#1b6d5b')
RED = colors.HexColor('#ad3445')
LIGHT = colors.HexColor('#edf3f5')
LINE = colors.HexColor('#d5dfe4')
W, H = A4
MARGIN = 43
CW = W - 2 * MARGIN
ST = {
    'body': ParagraphStyle('body', fontName='DV', fontSize=9.4, leading=13.5, textColor=INK, spaceAfter=7),
    'small': ParagraphStyle('small', fontName='DV', fontSize=8.3, leading=11.6, textColor=MUTED, spaceAfter=6),
    'tiny': ParagraphStyle('tiny', fontName='DV', fontSize=7.6, leading=10.4, textColor=MUTED, spaceAfter=4),
    'title': ParagraphStyle('title', fontName='DV-Bold', fontSize=24.5, leading=29.5, textColor=INK, spaceAfter=9),
    'subtitle': ParagraphStyle('subtitle', fontName='DV', fontSize=12.3, leading=17.3, textColor=MUTED, spaceAfter=9),
    'h1': ParagraphStyle('h1', fontName='DV-Bold', fontSize=18, leading=23, textColor=INK, spaceAfter=10),
    'h2': ParagraphStyle('h2', fontName='DV-Bold', fontSize=11.4, leading=15.5, textColor=INK, spaceBefore=6, spaceAfter=5),
    'table': ParagraphStyle('table', fontName='DV', fontSize=8.3, leading=11.1, textColor=INK, spaceAfter=0),
    'thead': ParagraphStyle('thead', fontName='DV-Bold', fontSize=8.1, leading=10.8, textColor=colors.white, spaceAfter=0),
    'eq': ParagraphStyle('eq', fontName='DV', fontSize=9.7, leading=14.5, textColor=INK, spaceAfter=7, leftIndent=9),
    'callout': ParagraphStyle('callout', fontName='DV-Bold', fontSize=9.6, leading=14, textColor=INK, spaceAfter=0),
    'caption': ParagraphStyle('caption', fontName='DV', fontSize=7.9, leading=11, textColor=MUTED, spaceBefore=4, spaceAfter=7),
    'code': ParagraphStyle('code', fontName='DV-Mono', fontSize=7.8, leading=12, textColor=INK, spaceAfter=6, leftIndent=8),
}


def clean(s):
    return str(s).replace('\u2011', '-').replace('\u2013', '-').replace('\u2014', '-')


def p(s, kind='body'):
    return Paragraph(clean(s), ST[kind])


def n(x, decimals=0):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return 'вне модели'
    return f'{x:,.{decimals}f}'.replace(',', ' ').replace('.', ',')


def v3(v, decimals=2):
    return '; '.join(n(x, decimals) for x in v)


def table(rows, widths, compact=False, header=True):
    cooked = [[x if isinstance(x, Flowable) else p(x, 'thead' if header and i == 0 else 'table')
               for x in row] for i, row in enumerate(rows)]
    t = Table(cooked, colWidths=widths, hAlign='LEFT', repeatRows=1 if header else 0)
    style = [('VALIGN', (0, 0), (-1, -1), 'TOP'),
             ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6),
             ('TOPPADDING', (0, 0), (-1, -1), 4.5 if compact else 6),
             ('BOTTOMPADDING', (0, 0), (-1, -1), 4.5 if compact else 6)]
    if header:
        style.append(('BACKGROUND', (0, 0), (-1, 0), INK))
    for i in range(1 if header else 0, len(rows)):
        if i % 2:
            style.append(('BACKGROUND', (0, i), (-1, i), LIGHT))
        style.append(('LINEBELOW', (0, i), (-1, i), .3, LINE))
    t.setStyle(TableStyle(style))
    return t


def callout(text, good=False):
    t = Table([[p(text, 'callout')]], colWidths=[CW])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#e9f3ef' if good else '#fff1db')),
        ('LINEBEFORE', (0, 0), (0, 0), 3, TEAL if good else ORANGE),
        ('LEFTPADDING', (0, 0), (-1, -1), 11), ('RIGHTPADDING', (0, 0), (-1, -1), 11),
        ('TOPPADDING', (0, 0), (-1, -1), 9), ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
    ]))
    return t


def img(rel, width=CW, maxheight=None):
    path = ROOT / rel
    iw, ih = PILImage.open(path).size
    height = width * ih / iw
    if maxheight is not None and height > maxheight:
        width *= maxheight / height
        height = maxheight
    im = Image(str(path), width=width, height=height)
    im.hAlign = 'CENTER'
    return im


def pair_images(left, right, captions, height=210):
    t = Table([[img(left, (CW - 12) / 2, height), img(right, (CW - 12) / 2, height)],
               [p(captions[0], 'caption'), p(captions[1], 'caption')]],
              colWidths=[CW / 2, CW / 2])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'),
                          ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3),
                          ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
    return t


def title(number, text):
    return p(f'{number:02d}  {text}', 'h1')


class ForceSketch(Flowable):
    """Vector diagram using the exact baseline grip stations and horizontal forces."""
    def __init__(self):
        super().__init__()
        self.width = CW
        self.height = 145

    def draw(self):
        c = self.canv
        c.setFillColor(LIGHT)
        c.roundRect(0, 0, CW, self.height, 6, fill=1, stroke=0)
        c.setFillColor(MUTED)
        c.setFont('DV', 8.1)
        c.drawString(12, 132, 'Горизонтальный ствол: координаты от комля и силы, приложенные к дереву')
        s1, s2 = BASE['grip_lower_s_m'], BASE['grip_upper_s_m']
        sg = BASE['height_m'] * BASE['cg_fraction_H']
        end = max(11.5, sg + 2)
        x0, scale, y = 22, (CW - 50) / end, 73
        c.setStrokeColor(colors.HexColor('#93623b'))
        c.setLineWidth(6)
        c.line(x0, y, x0 + end * scale, y)

        def arrow(x, start, finish, color):
            c.setStrokeColor(color)
            c.setFillColor(color)
            c.setLineWidth(1.7)
            c.line(x, start, x, finish)
            direction = 1 if finish > start else -1
            path = c.beginPath()
            path.moveTo(x, finish)
            path.lineTo(x - 3.5, finish - direction * 6)
            path.lineTo(x + 3.5, finish - direction * 6)
            path.close()
            c.drawPath(path, stroke=0, fill=1)

        r1, r2 = [arm['reaction_on_tree_N'][2] for arm in BASE_POSES['horizontal']['arms']]
        for station, label in [(0, 'Комель'), (s1, n(s1, 1) + ' м'), (s2, n(s2, 1) + ' м'), (sg, n(sg, 1) + ' м')]:
            x = x0 + station * scale
            c.setFont('DV', 8.2)
            c.setFillColor(INK)
            c.drawCentredString(x, 36, label)
        arrow(x0 + s1 * scale, y - 3, 47, RED)
        arrow(x0 + s2 * scale, y + 3, 110, TEAL)
        arrow(x0 + sg * scale, y - 3, 47, RED)
        c.setFont('DV-Bold', 8.8)
        c.setFillColor(RED)
        c.drawCentredString(x0 + s1 * scale, 17, n(abs(r1) / 1000, 2) + ' кН вниз')
        c.drawCentredString(x0 + sg * scale, 17, n((r1 + r2) / 1000, 2) + ' кН веса × 1,3')
        c.setFillColor(TEAL)
        c.drawCentredString(x0 + s2 * scale, 116, n(r2 / 1000, 2) + ' кН вверх')


def make_pressure_plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = [r for r in POSES if r['case_id'] == 'design_20_25']
    fig, ax = plt.subplots(figsize=(10, 3.2), dpi=180)
    ax.plot(range(len(rows)), [r['design_ground_contact']['peak_pressure_kPa'] for r in rows],
            color='#1b6d5b', lw=2, label='Максимум давления, номинальная масса дерева')
    ax.axhline(BUDGET['soil_pressure_limit_kpa'], color='#ad3445', linestyle='--', label='Назначенный предел 80 кПа')
    keys = [('capture', 'Захват'), ('horizontal', 'Горизонтально'),
            ('crown_contact', 'Крона'), ('placement', 'Комель'), ('release', '\nПередача')]
    ticks, labels = [], []
    for key, label in keys:
        for i, row in enumerate(rows):
            if row['key'] == key:
                ticks.append(i)
                labels.append(label)
                ax.scatter(i, row['design_ground_contact']['peak_pressure_kPa'], color='#d78213', zorder=3, s=22)
                break
    ax.set_xticks(ticks, labels)
    ax.set_ylabel('Давление, кПа')
    ax.set_ylim(0, max(90, max(r['design_ground_contact']['peak_pressure_kPa'] for r in rows) + 8))
    ax.grid(axis='y', alpha=.22)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(loc='lower left', frameon=False, fontsize=8)
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    path = OUT / 'figures' / 'pressure_cycle.png'
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, facecolor='white')
    plt.close(fig)
    return path


make_pressure_plot()


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(.6)
    canvas.line(MARGIN, H - 31, W - MARGIN, H - 31)
    canvas.setFont('DV', 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, H - 23, 'FORESTER / 10 м  |  инженерная компоновка 0.2')
    canvas.drawRightString(W - MARGIN, H - 23, '14 декабря 2026')
    canvas.line(MARGIN, 34, W - MARGIN, 34)
    canvas.setFont('DV', 7.1)
    canvas.drawString(MARGIN, 22, 'Предварительный расчёт. Рабочая грузовая характеристика и динамический цикл не установлены.')
    canvas.drawRightString(W - MARGIN, 22, f'{doc.page} / 12')
    canvas.restoreState()


story = []
add = story.append
br = lambda: add(PageBreak())

# PAGE 1: visible result and bounded claim.
add(p('FORESTER-10<br/>Без выносных опор', 'title'))
add(p('Антропоморфная компоновка для молодых сосен Марий Эл.<br/>CAD, развесовка и проверка обращения с деревом - версия 0.2.', 'subtitle'))
add(img('cad/forester_10m_isometric.png', width=400, maxheight=355))
add(p('Рис. 1. Рендер действительной CAD-сборки: две ноги, две руки с захватами, две ножные пилы. Высота 10 м относится к нейтральной стойке; рабочая поза значительно ниже.', 'caption'))
add(table([['Высота в стойке', 'Массовый бюджет', 'Контакт с грунтом', 'Порог отбора'],
           ['10,0 м', '20,0 т', 'Две стопы, 5,28 м²', 'm<sub>верх</sub> ≤ 0,8 т']],
          [117, 125, 140, CW - 382], compact=True))
add(Spacer(1, 9))
add(callout(f'Выполнена новая компоновка без аутриггеров. Для дерева 20 м / 25 см расчетная поза снижает максимум давления до {n(BASE["max_design_foot_pressure_kPa"], 2)} кПа; верхняя масса вместе с заданной реакцией резания дает {n(CUT_P, 2)} кПа при выбранном пределе 80 кПа.', good=True))
add(Spacer(1, 7))
add(p('Это концептуальная модель с назначенными массами и целями приводов. Удержание и идеальная укладка проверены квазистатически; реальные ветви, грунт, прочность, ходьба и динамика валки требуют следующих расчетов. У крупного дерева его вес не передается роботу.'))
br()

# PAGE 2: user's four changes, operator interface, mode separation.
add(title(2, 'Решения по новой специализации'))
add(p('Версия 0.2 сохраняет заданные 10 м в стойке и переносит основную задачу на выборочное обращение с молодыми соснами. В модели полностью удалены выносные опоры. Принятые изменения имеют разные уровни готовности: геометрия, расчет сил и технология валки оцениваются отдельно.'))
add(table([
    ['Запрос', 'Принято в модели и предел утверждения'],
    ['Молодые деревья до 30-40 лет', 'Возраст задает лесохозяйственную группу. Для каждого дерева дополнительно проверяются высота, DBH, верхняя масса, диаметр у среза, положение центра массы и грунт.'],
    ['Крупные деревья без удержания', 'Отдельный режим: вес дерева не включается в нагрузку машины; отдельно приложены реакции резания и направляющего усилия. Направленная валка всей системой еще не доказана.'],
    ['Две пилы в ногах, без аутриггеров', 'Правая нога: диск R = 0,90 м; левая: R = 0,50 м. Рабочие и убранные состояния представлены в CAD; проверяется конечная геометрия.'],
    ['Более антропоморфная форма', 'Двуногая рама, таз, корпус, голова и двухзвенные руки. Управление движениями оператора рассматривается как интерфейс; устойчивую позу должен обеспечивать отдельный контроллер.'],
], [137, CW - 137]))
add(p('Управление экзоскелетом', 'h2'))
add(p('Оператор задает направление рук, выбор дерева и намерение движения. Контроллер преобразует эти команды в допустимые положения шарниров, распределяет усилия между захватами и ограничивает скорость. Встроенный расчет положения масс и контактов должен блокировать команды, выходящие за область опоры, захвата и геометрии. Такого регулятора в этой версии нет: его требования сформированы на основе расчета.'))
add(p('Антропоморфная схема может быть понятна оператору, однако ее механическое преимущество перед стрелой, колесной или гусеничной лесной машиной не доказано. Масштабирование человеческих пропорций не дает автоматически допустимых нагрузок, экономичности или проходимости.'))
add(p('Два рабочих режима', 'h2'))
add(table([
    ['С удержанием', 'Без удержания'],
    ['Молодое дерево удерживается двумя головками, поворачивается и передает вес на идеальные контакты с грунтом.', 'Робот оценивает возможность направленной валки и работает режущим модулем. Ловля падающего ствола в расчет не входит.'],
], [CW / 2, CW / 2]))
neutral_bounds = VALID['poses']['neutral']['robot_bounds_m']
horizontal_bounds = VALID['poses']['horizontal']['robot_bounds_m']
add(p(f'По окончательной оболочке CAD ширина нейтральной машины составляет {n(neutral_bounds["ymax"]-neutral_bounds["ymin"],2)} м; в горизонтальной позе деревообработки руки занимают по ширине {n(horizontal_bounds["ymax"]-horizontal_bounds["ymin"],2)} м. Габарит опоры 3,10 м по стопам не является шириной прохода. Движение между деревьями и сохранение соседних стволов не проверены.', 'small'))
br()

# PAGE 3: local growth evidence, model and limitations of age.
add(title(3, 'Сосна Марий Эл и расчетная масса'))
add(p('В региональном исследовании приведены модельные средние высоты и диаметры сосновых древостоев Марийского Заволжья [S1, табл. 3, с. 24]. Разделение дано по типам леса; это не максимальные размеры отдельных деревьев.'))
add(table([
    ['Тип леса', '30 лет: H, м', '30 лет: D, см', '40 лет: H, м', '40 лет: D, см'],
    ['Лишайниковый', '8,8', '9,4', '12,1', '13,1'],
    ['Брусничниковый', '10,7', '10,6', '14,5', '14,5'],
    ['Зеленомошниковый', '10,8', '10,4', '14,9', '14,4'],
    ['Черничниковый', '10,6', '10,7', '14,8', '14,7'],
    ['Кисличниковый', '12,2', '11,6', '16,4', '15,8'],
], [151, 88, 89, 88, CW - 416], compact=True))
add(p('Возрастной отбор дополняется инструментальным измерением. Сценарии 20 м / 25 см и 22 м / 30 см ниже являются проектными проверками крупных деревьев; возраст им не присвоен.', 'small'))
add(p('Собственная модель массы', 'h2'))
add(p('m = (π/4) D<sub>1,3</sub>² H f ρ (1 + k<sub>кроны</sub>);  s<sub>G</sub> = c<sub>G</sub> H.', 'eq'))
add(p('<b>DBH = D<sub>1,3</sub></b> - диаметр на высоте 1,3 м. Номинально f = 0,45; ρ = 900 кг/м³; k<sub>кроны</sub> = 0,15; c<sub>G</sub> = 0,38. Для чувствительности назначены f = 0,40-0,50; ρ = 800-1000; k = 0,10-0,30; c<sub>G</sub> = 0,32-0,45. Корни не учитываются. Это сценарии, а не измеренные доверительные интервалы.'))
rows = [['Проверочный случай', 'H / DBH', 'Номинал, кг', 'Верхний, кг']]
labels = ['30 лет, лишайниковый', '30 лет, кисличниковый', '40 лет, лишайниковый', '40 лет, кисличниковый', 'Проектный базовый', 'Проверка верхней границы']
for t, label in zip(YOUNG, labels):
    rows.append([label, f'{n(t["height_m"],1)} м / {n(t["dbh_m"]*100,1)} см', n(t['mass_kg']), n(t['mass_high_kg'])])
add(table(rows, [176, 140, 96, CW - 412], compact=True))
add(Spacer(1, 7))
add(callout('Пределы H ≤ 22 м, DBH ≤ 30 см и m<sub>верх</sub> ≤ 800 кг применяются совместно. Дерево 22 м / 30 см имеет m<sub>верх</sub> = 1 011 кг и отклоняется. На высоте 22 м условию массы соответствует DBH примерно до 26,7 см.'))
add(p('Объемная модель учитывает квадрат диаметра: увеличение DBH на 20% при той же высоте повышает массу на 44%. Публикация о плотности сосновых балансов после хранения [S4] подтверждает лишь порядок плотности; 900 кг/м³ не является измерением конкретного стоящего дерева.', 'small'))
br()

# PAGE 4: actual mass accounting and CG for stages.
add(title(4, 'Развесовка и этапы сборки'))
add(p('Все массы заданы бюджетом агрегатов в design_spec.json. Масса вычисляется суммированием, а центры звеньев рук и ног обновляются по кинематике. Объем внешних оболочек CAD не умножается на плотность сплошной стали.'))
add(table([
    ['Группа агрегатов', 'Масса, кг', 'Назначение и учет'],
    ['Стопы, голени, бедра', '6 400', 'Два комплекта, центры масс звеньев изменяются при приседании'],
    ['Таз и корпус', '2 700', 'Несущая часть; положение связано с тазом и наклоном корпуса'],
    ['Силовой блок и гидравлический резерв', '4 220', 'Условные агрегаты в области таза и корпуса'],
    ['Кабина оператора и сенсорная голова', '700', 'Голова установлена через шею; ее центр учитывается отдельно'],
    ['Звенья и приводы двух рук', '2 180', 'Плечи, предплечья, плечевые и локтевые приводы'],
    ['Две рабочие головки', '1 200', 'По 600 кг; внешний силовой момент учитывается и на запястье'],
    ['Большая и малая пилы', '2 600', '1 800 и 800 кг; масса учитывается и без удерживаемого дерева'],
    ['ИТОГО', '20 000', 'Назначенный бюджет, требующий конструктивной детализации'],
], [177, 73, CW - 250], compact=True))
add(p('Последовательное оснащение в нейтральной стойке', 'h2'))
rows = [['Этап', 'Масса, т', 'Центр массы X / Y / Z, м', 'p<sub>ср</sub> / p<sub>max</sub>, кПа']]
for s in DATA['stage_summaries']:
    rows.append([s['stage'], n(s['mass_kg'] / 1000, 2),
                 v3([s['cg_x_m'], s['cg_y_m'], s['cg_z_m']]),
                 n(s['foot_average_pressure_kPa'], 1) + ' / ' + n(s['foot_peak_pressure_kPa'], 1)])
add(table(rows, [43, 79, 211, CW - 333], compact=True))
add(p('<b>A:</b> силовая рама, звенья, приводы, кабина и сенсорная голова. <b>B:</b> добавлены силовой блок и гидравлический резерв. <b>C:</b> добавлены две головки и две пилы. Обе пилы убраны. Таблица относится к одной нейтральной позе; рабочая развесовка приведена дальше.', 'small'))
add(p('M = Σm<sub>i</sub>;  r<sub>G</sub> = Σ(m<sub>i</sub>r<sub>i</sub>) / M.', 'eq'))
add(p('Переход большой пилы из убранного положения к X = 2,06 м сам по себе переносит вперед массу 1,8 т. Для неподвижных остальных агрегатов перенос на 2,06 м сместил бы центр массы 20-тонной машины примерно на 0,185 м. Поэтому выдвинутый инструмент нельзя исключать из развесовки даже в режиме без удержания дерева.'))
add(callout('Дерево 20 м / 25 см имеет 457 кг номинально и 638 кг в верхнем сценарии. Множитель нагрузки 1,3 увеличивает расчетную силу, но не физическую массу CAD-сборки.'))
br()

# PAGE 5: kinematics and real selected pictures.
add(title(5, 'Захват, приседание и укладка'))
add(p('Дерево поворачивается в плоскости YZ перед корпусом, при X = 2,60 м. Оси: X вперед, Y влево, Z по нормали опор. Положение таза, наклон корпуса и точки захвата выбираются до среза. Длины плеча и предплечья равны 2,10 и 2,25 м; требуется 3% запаса до полного выпрямления.'))
add(pair_images('cad/pose_capture.png', 'cad/pose_placement.png',
    ['Рис. 2. Базовый захват в расчетной присевшей позе. Пила находится у комля.',
     'Рис. 3. Идеальная конечная геометрия: комель и сохраненная жесткая крона касаются грунта.'], height=220))
rows = [['Дерево', 's<sub>1</sub> / s<sub>2</sub>, м', 'Расстояние, м', 'Минимальный зазор, м']]
for ident in ['mari_30_lichen', 'mari_30_oxalis', 'design_20_25']:
    t = next(x for x in YOUNG if x['case_id'] == ident)
    rows.append([f'{n(t["height_m"],1)} м / {n(t["dbh_m"]*100,1)} см',
                 n(t['grip_lower_s_m'], 2) + ' / ' + n(t['grip_upper_s_m'], 2),
                 n(t['grip_spacing_m'], 2), n(t['min_tool_ground_clearance_m'], 3)])
add(table(rows, [133, 130, 101, CW - 364], compact=True))
add(p('Координаты s отсчитываются вдоль ствола от комля. Для коротких деревьев захваты заранее поднимаются, а их расстояние может уменьшаться: это обеспечивает выбранный зазор головок над грунтом и сохраняет точки ниже условной кроны. Перехват после среза в этом алгоритме не моделируется.', 'small'))
add(p(f'Для базового дерева выбран параметр приседания c = {n(BASE["capture_crouch"],3)} из диапазона 0-1. Таз опускается на {n(SPEC["geometry"]["crouch_hip_drop"]*BASE["capture_crouch"],2)} м; верхний габарит всей машины в захвате остается на высоте {n(VALID["poses"]["capture"]["robot_bounds_m"]["zmax"],2)} м из-за поднятых рук. Это расчетная поза конструкции, а не утверждение о реализованном механизме движения.'))
add(callout('Контакт кроны существует только при сохраненной кроне. После полного удаления ветвей схема опирания меняется; тот же цикл нельзя автоматически применять к очищенному стволу. Потребуется иной порядок обработки, перехват или другая схема опускания.'))
add(p('В конце расчет передает вес с головок на два идеальных контакта. Податливость ветвей, проскальзывание, вращение ствола после раскрытия и удар при посадке не рассчитаны. Геометрическая поза не означает подтвержденную физическую укладку.', 'small'))
br()

# PAGE 6: quantitative balance and ground pressure.
add(title(6, 'Устойчивость и давление под стопами'))
add(p('Положение с наименьшим приседанием, достаточным только для досягаемости, перегружало переднюю часть стоп. Поиск позы проверяет дискретный цикл при верхней массе, концах диапазона центра массы и протяжке обоих знаков. Отдельно проверяется захват с полной весовой нагрузкой и реакцией резания 5 кН четырех направлений.'))
add(img('report/figures/pressure_cycle.png', width=CW, maxheight=175))
add(p('Рис. 4. Максимальное расчетное давление в одной из стоп при базовом цикле. По горизонтали расположены расчетные позы; это не шкала времени.', 'caption'))
rows = [['Поза базового дерева', 'CG робота X / Y / Z, м', 'p<sub>max</sub>, кПа', 'K']]
for key, label in [('capture', 'Захват'), ('horizontal', 'Горизонтально'), ('crown_contact', 'Крона у грунта'), ('placement', 'Комель у грунта'), ('release', 'Вес передан')]:
    t = BASE_POSES[key]
    rows.append([label, v3(t['robot_cg_m']), n(t['design_ground_contact']['peak_pressure_kPa'], 2), n(t['feet_stability']['minimum_ratio'], 2)])
add(table(rows, [133, 209, 87, CW - 429], compact=True))
add(p('Коэффициент K - отношение сумм удерживающих и опрокидывающих моментов относительно каждой из четырех граней опорной оболочки. Принят порог K ≥ 1,5. Это выбранный критерий предварительной расчётной проверки; он не заменяет нормативную грузовую характеристику.'))
add(p('N = -ΣF<sub>z</sub>;  x<sub>R</sub> = M<sub>y</sub>/N;  y<sub>R</sub> = -M<sub>x</sub>/N.', 'eq'))
add(p('Нагрузка делится между центрами стоп по Y. Продольное давление линейно при полном контакте; при отрыве края используется треугольная сжатая зона. Давление грунта не может стать растягивающим. Модель не описывает боковой градиент, продавливание, податливость подошв, корни и местный рельеф.'))
add(callout(f'Исправление позой: p<sub>max</sub> базового захвата {n(DIAG["original_nominal_peak_pressure_kPa"],2)} → {n(DIAG["selected_nominal_peak_pressure_kPa"],2)} кПа; при верхней массе {n(DIAG["original_upper_peak_pressure_kPa"],2)} → {n(DIAG["selected_upper_peak_pressure_kPa"],2)} кПа. Стопы остались 2,4 × 1,1 м.'))
add(p(f'При верхней массе и реакции резания p<sub>max</sub> = {n(CUT_P,2)} кПа: до 80 кПа остается {n(80-CUT_P,3)} кПа. Результат чувствителен к ошибкам массы и грунта. Уклоны проверены отдельно без компенсации позой. Нейтральная стойка на одной стопе не является допустимым шагом; алгоритм ходьбы отсутствует.', 'small'))
br()

# PAGE 7: force split and actuator target budget.
add(title(7, 'Две руки и сучкорезная протяжка'))
add(p('При вертикальном дереве продольная нагрузка условно делится пополам. При горизонтальном стволе центр массы находится дальше верхнего захвата, поэтому нижний захват тянет дерево вниз, а верхний поддерживает больше полного расчетного веса.'))
add(ForceSketch())
add(Spacer(1, 7))
add(p('R<sub>2z</sub> = W (s<sub>G</sub> - s<sub>1</sub>) / (s<sub>2</sub> - s<sub>1</sub>);  R<sub>1z</sub> = W - R<sub>2z</sub>;  W = 1,3 mg.', 'eq'))
rows = [['Нагрузка / сустав', 'Номинал', 'Верхняя масса + протяжка', 'Назначенная цель']]
for label, key, budget_key in [
    ('Плечо, кН·м', 'max_shoulder_moment_Nm', 'shoulder_moment_budget'),
    ('Локоть, кН·м', 'max_elbow_moment_Nm', 'elbow_moment_budget'),
    ('Запястье, кН·м', 'max_wrist_moment_Nm', 'wrist_moment_budget'),
    ('Захват, кН', 'max_grip_force_N', 'grip_force_budget'),
    ('Тазобедренный, кН·м', 'max_hip_moment_Nm', 'hip_moment_budget'),
    ('Колено, кН·м', 'max_knee_moment_Nm', 'knee_moment_budget'),
    ('Голеностоп, кН·м', 'max_ankle_moment_Nm', 'ankle_moment_budget'),
]:
    rows.append([label, n(BASE[key] / 1000, 1), n(max(t[key] for t in UPPER) / 1000, 1), n(BUDGET[budget_key] / 1000)])
add(table(rows, [161, 81, 153, CW - 395], compact=True))
add(p('В таблице показаны отдельные максимумы по циклу и проверенным сценариям; они могут возникать в разных позах. Цели суставов сравниваются с нормой вектора момента и пока не соответствуют выбранным приводам по каждой оси.'))
add(p('Внутренняя протяжка', 'h2'))
add(p('К захватам добавлены +16 кН и -16 кН вдоль одной оси ствола. Их суммарные сила и момент равны нулю, поэтому глобальная нагрузка машины не меняется. Нагрузки плеч, локтей и запястий возрастают. Ориентир KESLA 16RH: 445 кг без ротатора и протяжка 16 кН [S2]. Наши 600 кг включают условный резерв запястья; конкретные ножи и ветви не моделируются.'))
add(p('Заданные 60 кН захвата - цель по результирующей внешней силе. Это не сила сжатия челюстей. Для продольного удержания отдельно выводится оценка N<sub>зажима</sub> ≥ |R·u| / μ<sub>захвата</sub>; принятый коэффициент трения указан в JSON. Срыв коры, зубья, смятие древесины и удерживающая способность гидрозамков не доказаны.', 'small'))
br()

# PAGE 8: geometrically grounded saw envelope.
add(title(8, 'Две ножные циркулярные пилы'))
add(img('cad/dual_saws_layout.png', width=CW, maxheight=230))
add(p('Рис. 5. Геометрия двух режущих модулей из CAD. Ступицы, кожухи и рабочие окна относятся к собственным концептуальным узлам.', 'caption'))
add(table([
    ['Параметр', 'Правая, большая', 'Левая, малая'],
    ['Радиус диска / ступицы, м', '0,90 / 0,18', '0,50 / 0,10'],
    ['Целевой диаметр среза, м', '0,65', '0,32'],
    ['Массовый бюджет, кг', '1 800', '800'],
    ['Идеальный радиальный предел D, м', '0,72', '0,40'],
    ['Запас в целевой конечной позе, мм', '35 до ступицы и 35 до обода', '40 до ступицы и 40 до обода'],
], [211, 149, CW - 360], compact=True))
add(p('Если q - расстояние от оси пилы до оси ствола, а r - радиус среза, идеальное положение требует:'))
add(p('q + r ≤ R;  q - r ≥ r<sub>ступицы</sub>;  D<sub>среза</sub> ≤ R - r<sub>ступицы</sub>.', 'eq'))
add(p('Эта проверка относится к голому диску в конечной позиции. Кожух, втулка большего диаметра, зубья, каретка, упругий прогиб и маршрут подачи могут уменьшить доступный срез. Параметр оболочки кожуха не является свободным зазором 80 мм вокруг ствола.'))
add(p('Диаметр у выбранного среза измеряется отдельно. В примерах назначено D<sub>среза</sub> = 1,20 DBH, поэтому базовые 25 см дают 30 см и проходят малую пилу, а 30 см дают 36 см и требуют большую. Корневые наплывы не описываются одной постоянной кратностью.', 'small'))
add(callout('Горизонтальный диск сам по себе не доказывает управляемую направленную валку. Геометрия направляющего подреза, доступные ориентации пилы и последовательность перемещений еще требуют разработки и проверки.'))
add(p('Для сравнения масштаба: серийная головка Tigercat 5702 имеет диск 1 450 мм и однопроходный срез 585 мм [S5]. Это характеристика целой головки, которую нельзя автоматически перенести на наши ножные модули.', 'small'))
br()

# PAGE 9: unheld felling, external reactions and no technological overclaim.
add(title(9, 'Крупное дерево: работа без удержания'))
add(p('Сценарий 30 м / DBH 50 см имеет назначенный срез 60 см и попадает в целевую геометрию большой пилы. Его масса не включается в опорную нагрузку робота. Сценарий 35 м / 60 см требует среза 72 см и выходит за принятый целевой диаметр 65 см.'))
add(img('cad/pose_felling.png', width=CW, maxheight=210))
add(p('Рис. 6. CAD-поза режима крупного дерева. Показанное касание диска не является доказательством технологии направленной валки.', 'caption'))
rows = [['Внешнее воздействие', 'Сила / высота', 'p<sub>max</sub>, кПа', 'K', 'Проверка опоры']]
for r in DATA['felling_cases']:
    env = r['environment']
    if env.startswith('push_') or env.startswith('cut_'):
        kind = 'Направляющее' if env.startswith('push') else 'Резание'
        direction = env.split('_')[-2] + ('+' if env.endswith('_1') else '-')
        rows.append([kind + ' ' + direction,
                     n(math.sqrt(sum(v * v for v in r['external_force_N'])) / 1000, 0) + ' кН / ' + n(r['application_height_m'], 2) + ' м',
                     n(r['design_ground_contact']['peak_pressure_kPa'], 1),
                     n(r['feet_stability']['minimum_ratio'], 2),
                     'в пределах' if r['design_ground_contact']['pressure_pass'] and r['feet_stability']['pass'] else 'не проходит'])
add(table(rows, [135, 128, 83, 56, CW - 402], compact=True))
add(p('Это отдельные направления заданных внешних сил. Их величины не вычислены из резания или сопротивления конкретного дерева и не образуют паспортный предел. Реакция резания включена в нагрузку правой голени/каретки и моментов колена и таза. Путь направляющего усилия через рабочий орган пока не подтвержден.'))
add(p('Робот должен оценивать ветер, наклон, асимметрию кроны, соседние деревья и состояние древесины [S3]. Направление, оцененное по наклону, не гарантирует траекторию после среза. Нужны критерии отказа и подтвержденный механизм направляющего воздействия.', 'small'))
br()

# PAGE 10: validation, accurate scope and numerical audits.
add(title(10, 'Что проверено в CAD и расчете'))
selected = REVIEW.get('selected_poses', {})
rows = [['Выбранная поза', 'Корректные тела', 'Непреднамеренные пересечения*']]
pose_labels = {'neutral': 'Нейтральная стойка', 'capture': 'Базовый захват', 'tilt45': 'Наклон 45°',
               'horizontal': 'Горизонтальный ствол', 'crown_contact': 'Крона у грунта',
               'placement': 'Комель у грунта', 'release': 'Передача веса', 'felling': 'Крупное дерево',
               'small_capture': 'Малое дерево: захват', 'small_placement': 'Малое дерево: укладка'}
for key, label in pose_labels.items():
    valid = VALID.get('poses', {}).get(key, {})
    review = selected.get(key, {})
    count = review.get('selected_overlap_count')
    rows.append([label, n(valid.get('solids')) if valid.get('valid') else 'нет подтверждения',
                 str(count) if count is not None else 'не проверено'])
add(table(rows, [185, 116, CW - 301], compact=True))
add(p('* Число относится только к проверенным парам деталей в перечисленных статических позах. Рабочие касания роликов и пилы, сопряжения внутри узлов исключены. Нулевое число не означает проверку всей машины по непрерывной траектории.', 'tiny'))
add(p('Геометрия уточнялась по обнаруженным пересечениям: положение транспортных головок перед бедрами, шея и положение головы, отступ предплечья от оси ствола. Механика использует соответствующие координаты головок и массы; результирующий момент запястья проверяется отдельно.'))
checks = DATA['numerical_checks']
add(table([
    ['Численная проверка', 'Максимальная невязка'],
    ['Силы на дереве', f'{checks["tree_force_balance_max_residual_N"]:.2e} Н'],
    ['Моменты на дереве', f'{checks["tree_moment_balance_max_residual_Nm"]:.2e} Н·м'],
    ['Силы / моменты опор', f'{checks["ground_force_balance_max_residual_N"]:.2e} Н / {checks["ground_moment_balance_max_residual_Nm"]:.2e} Н·м'],
    ['Длины звеньев', f'{checks["link_length_max_residual_m"]:.2e} м'],
], [CW - 213, 213], compact=True))
add(p('Дополнительно независимым расчетом сверялись силы двух захватов, центр давления и распределение контакта в основных позах. Численная невязка подтверждает исполнение выбранных уравнений, но не достоверность исходных физических допущений.', 'small'))
add(callout('Не подтверждены: полный ход подачи и уборки пил, непрерывные столкновения, реальные пределы суставов и шлангов, ходьба и переход на одну стопу, прочность и усталость, гидравлические переходные процессы, деформация грунта и кроны, динамическое падение дерева.'))
br()

# PAGE 11: reproducibility, artifact inventory, Windows workflow.
add(title(11, 'Файлы проекта и воспроизводимость'))
add(p('Новая версия сохранена отдельно от 0.1. Единый исходный JSON задает геометрию, массы, набор деревьев и критерии. Механика экспортирует координаты выбранных поз, а CAD строится из этих координат; SHA-256 связывает результаты с одним снимком параметров.'))
add(table([
    ['Файл / каталог', 'Содержимое'],
    ['design_spec.json', 'Параметры и проектные допущения'],
    ['analysis/src/ForesterAnalysis.java', 'Расчет кинематики, масс, усилий, контакта и сценариев'],
    ['analysis/METHOD_RU.md', 'Формулы, выбор позы и границы расчетной модели'],
    ['analysis/pom.xml', 'Проект Java 17 / Maven'],
    ['results/*.json и *.csv', 'Полные результаты, массовый баланс и диагностика поз'],
    ['cad/build_cad.py', 'Параметрическая сборка CAD; внешний вид и условные сечения'],
    ['cad/*.step, *.FCStd, *.glb, *.stl', 'Тела CAD, документ FreeCAD и сеточные представления'],
    ['cad/validation.json; selected_geometry_review.json', 'Корректность тел и проверенные пересечения в позах'],
    ['viewer/', 'Локальный просмотр модели и выбранных поз'],
    ['report/build_report.py', 'Воспроизводимая сборка этого PDF из результатов'],
], [228, CW - 228], compact=True))
add(p('Запуск расчета в Windows', 'h2'))
add(p('При установленных JDK 17+ и Maven из каталога analysis:', 'small'))
add(p('mvn -q package<br/>java -jar target/forester-mechanics-0.2.0.jar<br/>&nbsp;&nbsp;../design_spec.json ../results', 'code'))
add(p('Две последние строки выше являются одной командой Java; перенос показан только для верстки. В комплекте предусмотрен запуск из корня проекта. Среда подготовки использовала отдельный Java-компилятор/runner; это не следует описывать как выполненный здесь Maven build. Python и CAD-зависимости нужны только для пересоздания геометрии, графиков и отчета.', 'small'))
add(p('Приоритет следующей конструктивной итерации', 'h2'))
add(p('<b>1.</b> Согласовать рабочие органы, реальные пределы осей и непрерывную траекторию со всем корпусом и шлангами.<br/><b>2.</b> По приведенным нагрузкам выбрать сечения, шарниры, тормоза и приводы; подтвердить массовый бюджет расчетом прочности и деталями.<br/><b>3.</b> Заменить идеальный грунт и крону измеренными свойствами; отдельно разработать цикл для очищенного ствола, направленную валку и ходьбу.'))
add(p('Все положительные результаты этого отчета относятся к назначенным сценариям неподвижной машины. Расширять их на другие высоты, массы, грунты и скорости без пересчета нельзя.', 'small'))
br()

# PAGE 12: primary references and traceability.
add(title(12, 'Источники и статус выводов'))
add(p('Внешние источники используются для региональных размеров сосны и проверки масштаба оборудования. Геометрия робота, бюджет 20 т, предел 800 кг, давление 80 кПа и моменты приводов являются собственными проектными допущениями этой версии. Источники проверены 14 декабря 2026 года.'))
descriptions = {
    'S1': 'Таблица 3, печатная с. 24: модельные средние высоты и диаметры сосняков Марийского Заволжья на 30 и 40 лет. Средние не являются верхними границами размеров отдельных деревьев.',
    'S2': 'Промышленный ориентир головки: 445 кг без ротатора, протяжка 16 кН, раскрытие роликов 350 мм, диаметр по концам ножей 330 мм, требуемая мощность 65-80 кВт. Характеристики не перенесены как паспорт нашего рабочего органа.',
    'S3': 'С. 13: на направление падения влияют ветер, наклон, асимметрия роста, соседние деревья и состояние ствола. Руководство по лесным работам не является стандартом сертификации робота.',
    'S4': 'Исследование плотности сосновых балансов с учетом сезона и хранения. Дает ориентир порядка плотности; назначенные 900 кг/м³ требуют проверки на конкретном дереве.',
    'S5': 'Заводской пример различия диска и доступного среза: диск 1450 мм, срез за один проход 585 мм, полная головка 2690 кг. Наши пилы имеют отдельные назначенные параметры.',
}
for s in SOURCES:
    doi = f' DOI: {escape(s["doi"])}.' if s.get('doi') else ''
    title_text = escape(clean(s['title']))
    url = escape(s['url'], {'"': '&quot;'})
    add(p(f'<b>[{s["id"]}] {title_text}</b>{doi}<br/>{descriptions[s["id"]]}<br/><link href="{url}" color="#1b6d5b">{url}</link>', 'small'))
add(p('Снимок исходных данных', 'h2'))
add(p('SHA-256 design_spec.json:<br/>' + INPUT_HASH[:32] + '<br/>' + INPUT_HASH[32:], 'tiny'))
add(p('Совпадение контрольной суммы проверяется при сборке PDF для mechanics summary, файла координат поз и CAD validation. Подробные допущения остаются в JSON и METHOD_RU.md; первичная численная информация находится в CSV/JSON, а не только в округленных таблицах отчета.', 'small'))
add(callout('Результат v0.2: специализированная компоновка без аутриггеров и воспроизводимый расчетный цикл для выбранных молодых деревьев. Утверждение о готовом к эксплуатации экзоскелете, гарантированной направленной валке или проверенной ходьбе из этих данных не следует.'))

doc = SimpleDocTemplate(str(PDF), pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=48, bottomMargin=47,
                        title='FORESTER-10 - без аутриггеров - инженерная компоновка v0.2',
                        author='FORESTER concept study',
                        subject='CAD, развесовка, молодые сосны Марий Эл, квазистатический расчет')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(PDF)
