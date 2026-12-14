"""Shared visual style for the short Russian terrain-study supplement."""
from pathlib import Path
import shutil
import subprocess
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, Flowable

PAGE_W,PAGE_H=A4
MARGIN=43
CW=PAGE_W-2*MARGIN
INK=colors.HexColor('#17313e')
MUTED=colors.HexColor('#526775')
TEAL=colors.HexColor('#1b6d5b')
ORANGE=colors.HexColor('#d78213')
RED=colors.HexColor('#ad3445')
LIGHT=colors.HexColor('#edf3f5')
LINE=colors.HexColor('#d5dfe4')

def locate_font(query,filename,windows_fallback):
    if shutil.which('fc-match'):
        found=subprocess.check_output(['fc-match','-f','%{file}',query],text=True).strip()
        if found:return found
    for directory in [Path('/usr/share/fonts/truetype/dejavu'),Path('C:/Windows/Fonts')]:
        for candidate in [directory/filename,directory/windows_fallback]:
            if candidate.exists():return str(candidate)
    raise RuntimeError(f'A Cyrillic font is required: {filename}')

for name,query,filename,win in [
    ('DV','DejaVu Sans','DejaVuSans.ttf','arial.ttf'),
    ('DV-Bold','DejaVu Sans:style=Bold','DejaVuSans-Bold.ttf','arialbd.ttf'),
    ('DV-Mono','DejaVu Sans Mono','DejaVuSansMono.ttf','cour.ttf'),
]:
    pdfmetrics.registerFont(TTFont(name,locate_font(query,filename,win)))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DV-Bold',italic='DV',boldItalic='DV-Bold')
ST={
    'body':ParagraphStyle('body',fontName='DV',fontSize=9.2,leading=13,textColor=INK,spaceAfter=7),
    'small':ParagraphStyle('small',fontName='DV',fontSize=8.1,leading=11.2,textColor=MUTED,spaceAfter=6),
    'tiny':ParagraphStyle('tiny',fontName='DV',fontSize=7.4,leading=10.2,textColor=MUTED,spaceAfter=4),
    'title':ParagraphStyle('title',fontName='DV-Bold',fontSize=25,leading=30,textColor=INK,spaceAfter=9),
    'subtitle':ParagraphStyle('subtitle',fontName='DV',fontSize=12,leading=16.5,textColor=MUTED,spaceAfter=9),
    'h1':ParagraphStyle('h1',fontName='DV-Bold',fontSize=18,leading=23,textColor=INK,spaceAfter=10),
    'h2':ParagraphStyle('h2',fontName='DV-Bold',fontSize=11.2,leading=15,textColor=INK,spaceBefore=6,spaceAfter=5),
    'table':ParagraphStyle('table',fontName='DV',fontSize=8,leading=10.7,textColor=INK,spaceAfter=0),
    'thead':ParagraphStyle('thead',fontName='DV-Bold',fontSize=7.8,leading=10.5,textColor=colors.white,spaceAfter=0),
    'eq':ParagraphStyle('eq',fontName='DV',fontSize=9.5,leading=14.5,textColor=INK,spaceAfter=7,leftIndent=8),
    'callout':ParagraphStyle('callout',fontName='DV-Bold',fontSize=9.4,leading=13.8,textColor=INK,spaceAfter=0),
    'caption':ParagraphStyle('caption',fontName='DV',fontSize=7.8,leading=10.8,textColor=MUTED,spaceBefore=4,spaceAfter=7),
    'code':ParagraphStyle('code',fontName='DV-Mono',fontSize=7.5,leading=11.5,textColor=INK,spaceAfter=6,leftIndent=8),
}

def paragraph(text,kind='body'):
    return Paragraph(str(text).replace('\u2011','-'),ST[kind])

def number(value,places=0):
    return f'{value:,.{places}f}'.replace(',',' ').replace('.',',')

def table(rows,widths,compact=True):
    cooked=[[cell if isinstance(cell,Flowable) else paragraph(cell,'thead' if i==0 else 'table')
             for cell in row] for i,row in enumerate(rows)]
    obj=Table(cooked,colWidths=widths,hAlign='LEFT',repeatRows=1)
    styles=[('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),
            ('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),4.5 if compact else 6),
            ('BOTTOMPADDING',(0,0),(-1,-1),4.5 if compact else 6),('BACKGROUND',(0,0),(-1,0),INK)]
    for i in range(1,len(rows)):
        if i%2:styles.append(('BACKGROUND',(0,i),(-1,i),LIGHT))
        styles.append(('LINEBELOW',(0,i),(-1,i),.3,LINE))
    obj.setStyle(TableStyle(styles))
    return obj

def callout(text,positive=False):
    obj=Table([[paragraph(text,'callout')]],colWidths=[CW])
    obj.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#e9f3ef' if positive else '#fff1db')),
        ('LINEBEFORE',(0,0),(0,0),3,TEAL if positive else ORANGE),
        ('LEFTPADDING',(0,0),(-1,-1),11),('RIGHTPADDING',(0,0),(-1,-1),11),
        ('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9),
    ]))
    return obj

def image(path,width=CW,maxheight=None):
    iw,ih=PILImage.open(path).size
    height=width*ih/iw
    if maxheight is not None and height>maxheight:
        width*=maxheight/height;height=maxheight
    obj=Image(str(path),width=width,height=height);obj.hAlign='CENTER'
    return obj

def footer(canvas,doc):
    canvas.saveState();canvas.setStrokeColor(LINE);canvas.setLineWidth(.6)
    canvas.line(MARGIN,PAGE_H-31,PAGE_W-MARGIN,PAGE_H-31)
    canvas.setFont('DV',8);canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN,PAGE_H-23,'FORESTER / 10 м  |  расчёт на уклоне 0.3')
    canvas.drawRightString(PAGE_W-MARGIN,PAGE_H-23,'14 декабря 2026')
    canvas.line(MARGIN,34,PAGE_W-MARGIN,34);canvas.setFont('DV',7.0)
    canvas.drawString(MARGIN,22,'Предварительный расчёт. Свойства грунта, ходьба и безопасное отпускание на уклоне не установлены.')
    canvas.drawRightString(PAGE_W-MARGIN,22,str(doc.page));canvas.restoreState()

def document(path):
    return SimpleDocTemplate(str(path),pagesize=A4,leftMargin=MARGIN,rightMargin=MARGIN,
                             topMargin=51,bottomMargin=47,
                             title='FORESTER-10 v0.3 — разножка, уклоны и давление под стопами',
                             author='Инженерное концептуальное моделирование',
                             subject='Дополнение к v0.2: квазистатика на плоских уклонах')
