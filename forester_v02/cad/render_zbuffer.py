#!/usr/bin/env python3
"""Render the tessellated, exported CAD with an orthographic depth buffer.
No generated concept art; each visible surface is an actual CAD component.
"""
from pathlib import Path
import json, math, argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFont

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n,bold=False):return ImageFont.truetype(BOLD if bold else FONT,n)
def fit_font(text,width,size,bold=False):
    f=font(size,bold)
    while f.getlength(text)>width and size>14:size-=1;f=font(size,bold)
    return f
def norm(a):a=np.asarray(a,dtype=float);return a/np.linalg.norm(a)

def render(key='neutral',stage=2,tree=False,view='iso',filename=None,detail=False):
    mesh=json.loads((OUT/f'mesh_{key}.json').read_text())
    pose=next(p for p in json.loads((ROOT/'results/cad_poses.json').read_text())['poses'] if p['key']==key)
    ps=[p for p in mesh['parts'] if p['stage']<=stage and (tree or p['mass_group']!='tree')]
    W,H=(1700,1800) if not tree else (1800,1450)
    az,el=((-50,18) if view=='iso' else (0,0) if view=='front' else (-90,0))
    if key in ['horizontal','crown_contact','placement','release'] and tree:az,el=-34,21
    a,e=math.radians(az),math.radians(el)
    cam=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])
    right=np.array([-math.sin(a),math.cos(a),0]);up=np.cross(cam,right);mat=np.column_stack([right,up,cam])
    allv=np.concatenate([np.asarray(p['vertices']) for p in ps if not(detail and p['mass_group']=='tree')]);proj=allv@mat
    lo,hi=proj[:,:2].min(0),proj[:,:2].max(0);center=(lo+hi)/2
    top,bottom=180,H-210
    scale=min((W-380)/(hi[0]-lo[0]),(bottom-top-50)/(hi[1]-lo[1]))
    def project(v):
        pp=np.asarray(v)@mat
        return np.column_stack([(pp[:,0]-center[0])*scale+W/2,-(pp[:,1]-center[1])*scale+(top+bottom)/2,pp[:,2]])
    rgb=np.empty((H,W,3),dtype=np.uint8);rgb[:]=[244,247,248]
    zbuf=np.full((H,W),-np.inf,dtype=np.float32)
    # Background ground guide is graphic context, never a support component.
    im=Image.fromarray(rgb);d=ImageDraw.Draw(im)
    if view=='iso':
        for xx in np.arange(-2,4.01,.5):
            q=project([[xx,-2,0],[xx,2,0]])
            d.line([tuple(q[0,:2]),tuple(q[1,:2])],fill='#dde5e8',width=1)
        for yy in np.arange(-2,2.01,.5):
            q=project([[-2,yy,0],[4,yy,0]])
            d.line([tuple(q[0,:2]),tuple(q[1,:2])],fill='#dde5e8',width=1)
    rgb=np.array(im)
    light=norm([.9,-1.4,2.4])
    for p in ps:
        vs=np.asarray(p['vertices']);vv=project(vs)
        for face in p['triangles']:
            f=list(face);tri=vv[f];x,y,z=tri[:,0],tri[:,1],tri[:,2]
            den=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(den)<1e-8:continue
            xmin=max(140 if detail else 30,int(math.floor(x.min())));xmax=min(W-30,int(math.ceil(x.max())))
            ymin=max(top-10,int(math.floor(y.min())));ymax=min(bottom+12,int(math.ceil(y.max())))
            if xmax<xmin or ymax<ymin:continue
            yy,xx=np.ogrid[ymin:ymax+1,xmin:xmax+1]
            b0=((y[1]-y[2])*(xx-x[2])+(x[2]-x[1])*(yy-y[2]))/den
            b1=((y[2]-y[0])*(xx-x[2])+(x[0]-x[2])*(yy-y[2]))/den
            b2=1-b0-b1;depth=b0*z[0]+b1*z[1]+b2*z[2]
            sl=zbuf[ymin:ymax+1,xmin:xmax+1];mask=(b0>=-1e-6)&(b1>=-1e-6)&(b2>=-1e-6)&(depth>sl)
            if not np.any(mask):continue
            vp=vs[f];nn=np.cross(vp[1]-vp[0],vp[2]-vp[0]);ln=np.linalg.norm(nn)
            shade=.56+.44*max(0,float(np.dot(nn/ln,light))) if ln else .8
            color=np.asarray(p['color'])*255*shade
            rgb[ymin:ymax+1,xmin:xmax+1][mask]=color.astype(np.uint8);sl[mask]=depth[mask]
    im=Image.fromarray(rgb);d=ImageDraw.Draw(im)
    d.text((72,36),'FORESTER / 10 m',font=font(53,True),fill='#18323f')
    subtitle='АНТРОПОМОРФНАЯ КОМПОНОВКА  /  v0.2  /  БЕЗ АУТРИГГЕРОВ'
    if stage==1:subtitle='СИЛОВАЯ КОМПОНОВКА  /  ПРЕДВАРИТЕЛЬНЫЙ БЮДЖЕТ МАССЫ'
    elif tree:
        titles={'capture':'ЗАХВАТ СТОЯЩЕГО ДЕРЕВА','tilt45':'НАКЛОН 45°','horizontal':'ГОРИЗОНТАЛЬНОЕ УДЕРЖАНИЕ',
                'crown_contact':'КАСАНИЕ КРОНОЙ ГРУНТА','placement':'КОМЕЛЬ И КРОНА НА ГРУНТЕ',
                'release':'РАЗМЫКАНИЕ ЗАХВАТОВ','felling':'КРУПНОЕ ДЕРЕВО: БЕЗ УДЕРЖАНИЯ',
                'small_capture':'МАЛОЕ ДЕРЕВО: ЗАХВАТ','small_placement':'МАЛОЕ ДЕРЕВО: УКЛАДКА'}
        subtitle=titles.get(key,key.upper())
    d.text((75,108),subtitle,font=font(23),fill='#586e7a')
    if key=='neutral' and stage==2:
        # Vertical dimension is a projected 10 m world-Z segment.
        q=project([[0,0,0],[0,0,10]])
        y0,y1=float(q[0,1]),float(q[1,1]);x=110
        d.line([(x,y0),(x,y1)],fill='#8fa3ae',width=2)
        for yy in [y0,y1]:d.line([(x-10,yy),(x+10,yy)],fill='#8fa3ae',width=2)
        label=Image.new('RGBA',(290,44),(0,0,0,0));ld=ImageDraw.Draw(label)
        ld.text((0,2),'ВЫСОТА  10,00 м',font=font(23,True),fill='#466170')
        label=label.rotate(90,expand=True);im.paste(label,(57,int((y0+y1)/2-label.height/2)),label);d=ImageDraw.Draw(im)
    d.rounded_rectangle((64,H-171,W-64,H-40),radius=18,fill='#e4ecef')
    if tree:
        tr=pose['tree'];line=f"Сосна {tr['height_m']:.1f} м / диаметр {100*tr['dbh_m']:.1f} см на высоте 1,3 м    |    Наклон корпуса {pose['torso_pitch_deg']:.1f}°"
        if not tr.get('held',True) and key=='felling':line+='    |    Вес дерева не удерживается'
        d.text((88,H-149),line,font=fit_font(line,W-176,23,True),fill='#213d4c')
        s='Условно жёсткое дерево. Проверена отдельная поза; гибкость ветвей и весь путь движения не подтверждены.'
        if detail:s='Крупный план машины; часть дерева за границами кадра. Полный габарит показан на общем виде позы.'
    else:
        line='Бюджет массы 20,0 т    |    Опорный контур 2,4 × 3,1 м    |    Площадь двух подошв 5,28 м²'
        d.text((88,H-149),line,font=fit_font(line,W-176,23,True),fill='#213d4c')
        s='Правая нога: пила Ø1,80 м  /  Левая нога: пила Ø1,00 м  /  Кабина оператора в груди'
    d.text((88,H-108),s,font=fit_font(s,W-176,20),fill='#516a78')
    note='Поверхности реальной CAD-модели. Компоновочный этап: изготовление и рабочая грузоподъёмность не подтверждены.'
    d.text((88,H-76),note,font=fit_font(note,W-176,18),fill='#687d88')
    filename=filename or ('forester_10m_isometric.png' if key=='neutral' and view=='iso' and stage==2 else f'pose_{key}.png')
    im.save(OUT/filename)
    if key=='neutral' and view=='iso' and stage==2:im.save(OUT/'pose_neutral.png')
    print('Rendered',filename,flush=True)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--keys',nargs='*');args=ap.parse_args()
    if args.keys:
        for key in args.keys:render(key,stage=3,tree=(key!='neutral'))
    else:
        render();render(view='front',filename='forester_10m_front.png');render(view='side',filename='forester_10m_side.png')
        render(stage=1,filename='stage_A_skeleton.png')
        for key in ['capture','tilt45','horizontal','crown_contact','placement','release','felling','small_capture','small_placement']:
            render(key,stage=3,tree=True)
        render('placement',stage=3,tree=True,detail=True,filename='pose_placement_detail.png')
if __name__=='__main__':main()
