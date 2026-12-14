#!/usr/bin/env python3
"""Render the tessellated, exported CAD with an orthographic depth buffer.
No generated concept art; each visible surface is an actual CAD component.
"""
from pathlib import Path
import json, math, argparse, hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
POSES=None
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n,bold=False):return ImageFont.truetype(BOLD if bold else FONT,n)
def fit_font(text,width,size,bold=False):
    f=font(size,bold)
    while f.getlength(text)>width and size>14:size-=1;f=font(size,bold)
    return f
def norm(a):a=np.asarray(a,dtype=float);return a/np.linalg.norm(a)

def render(key,filename,view='iso',detail=True,collision=False):
    stage=3;tree=True
    mesh=json.loads((OUT/f'mesh_{key}.json').read_text())
    pose=next(p for p in POSES if p['key']==key)
    phase=pose.get('phase_key',key)
    review=json.loads((OUT/'selected_geometry_review.json').read_text())['selected_poses'].get(key,{})
    hit_names=set()
    if collision:
        for category in ['unintended_trunk_overlaps','saw_vs_legs_overlaps','arm_vs_body_overlaps','left_vs_right_arm_overlaps']:
            for pair in review.get(category,[]):hit_names.update([pair['part_1'],pair['part_2']])
        for p in mesh['parts']:
            if p['id'] in hit_names:p['color']=[.70,.76,.79] if p['id']=='sensor_head_shell' else [.92,.16,.20]
    ps=[p for p in mesh['parts'] if p['stage']<=stage and (tree or p['mass_group']!='tree')]
    if collision:
        # Visibility-only detail view: hiding arms makes the checked interference
        # readable. No component geometry or collision result is changed.
        ps=[p for p in ps if p['mass_group']=='tree' or p['id'] in hit_names or p['id'].startswith(('R_grip','R_feed','sensor','head_rear'))]
    W,H=1800,1600
    az,el=((-50,18) if view=='iso' else (0,0) if view=='front' else (-90,0))
    if phase in ['horizontal','crown_contact','placement','release'] and tree:az,el=-34,21
    a,e=math.radians(az),math.radians(el)
    cam=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])
    right=np.array([-math.sin(a),math.cos(a),0]);up=np.cross(cam,right);mat=np.column_stack([right,up,cam])
    bounded=[p for p in ps if not(detail and p['mass_group']=='tree')]
    if collision:bounded=[p for p in ps if p['mass_group']!='tree']
    allv=np.concatenate([np.asarray(p['vertices']) for p in bounded]);proj=allv@mat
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
    d.text((72,36),'FORESTER / v0.3',font=font(53,True),fill='#18323f')
    slope=pose['slope_deg'];axis=pose['slope_axis']
    phase_label={'capture':'ЗАХВАТ','placement':'УКЛАДКА'}.get(phase,phase.upper())
    subtitle=f'УКЛОН {axis} {slope:+.0f}°  /  {phase_label}  /  РАЗНОЖКА ПО X: 1,20 м'
    if collision:subtitle=f'ОТКЛОНЁННАЯ ПОЗА  /  УКЛОН {axis} {slope:+.0f}°  /  ЗАХВАТ ПЕРЕСЕКАЕТ ГОЛОВУ'
    d.text((75,108),subtitle,font=fit_font(subtitle,W-150,24,True),fill='#7e2831' if collision else '#586e7a')
    # Arrow direction is projected from the actual gravity vector in ground coordinates.
    gg=norm(pose['gravity_vector_m_s2'])@mat;direction=norm([gg[0],-gg[1]])
    origin=np.array([W-200,250]);end=origin+direction*160
    d.line([tuple(origin),tuple(end)],fill='#256da6',width=5)
    perp=np.array([-direction[1],direction[0]])
    d.polygon([tuple(end),tuple(end-direction*22+perp*10),tuple(end-direction*22-perp*10)],fill='#256da6')
    d.text((W-155,310),'g',font=font(30,True),fill='#256da6')
    # A small projected coordinate triad makes the ground-normal Z explicit.
    oo=np.array([145,H-300]);colors=['#b85445','#3e8a63','#376f9b']
    for i,label in enumerate(['X','Y','Z']):
        vv=np.eye(3)[i]@mat;dv=np.array([vv[0],-vv[1]])*75;ee=oo+dv
        d.line([tuple(oo),tuple(ee)],fill=colors[i],width=3)
        d.text(tuple(ee+np.array([4,-15])),label,font=font(22,True),fill=colors[i])
    d.rounded_rectangle((64,H-180,W-64,H-40),radius=18,fill='#e4ecef')
    line='Площадочная система: Z нормален к склону; плоскость опор — Z = 0.'
    d.text((88,H-158),line,font=fit_font(line,W-176,24,True),fill='#213d4c')
    note='Ствол вертикален по гравитации при захвате. Стрелка g показывает направление тяжести.'
    if phase=='placement':note='Положение укладки — геометрическая идеализация. Устойчивость дерева на уклоне после отпускания не подтверждена.'
    d.text((88,H-113),note,font=fit_font(note,W-176,20),fill='#516a78')
    last='Выбранная поза; непрерывный путь движения не проверен. Верх дерева за кадром в виде захвата.'
    if collision:last='Красным — пересекающиеся детали захвата; голова серая. Прочие детали машины скрыты для обзора.'
    d.text((88,H-78),last,font=fit_font(last,W-176,19),fill='#687d88')
    im.save(OUT/filename);print('Rendered',filename,flush=True)

def main():
    global POSES
    snapshot=(ROOT/'results/selected_poses.json').read_bytes()
    signature=hashlib.sha256(snapshot).hexdigest()
    validation=json.loads((OUT/'validation.json').read_text())
    review=json.loads((OUT/'selected_geometry_review.json').read_text())
    if signature!=validation['pose_source_sha256'] or signature!=review['pose_source_sha256']:
        raise RuntimeError('Selected pose snapshot differs from the checked CAD; wait for the complete frozen snapshot')
    POSES=json.loads(snapshot)['poses']
    render('X_+5__capture','terrain_X5_capture.png')
    render('X_+5__placement','terrain_X5_placement.png')
    render('X_+10__capture','terrain_X10_collision.png',view='side',collision=True)
    (OUT/'renderer_validation.json').write_text(json.dumps({'pose_source_sha256':signature,'source':'checked CAD triangle meshes','rendered':['terrain_X5_capture.png','terrain_X5_placement.png','terrain_X10_collision.png']},indent=2))

if __name__=='__main__':main()
