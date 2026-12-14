"""Orthographic, depth-buffered raster renders of exact exported CAD triangles.
No generated imagery. Pixel depth avoids painter-order artifacts on overlapping
enclosure faces in Matplotlib's 3D painter algorithm.
"""
import json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from build_cad import OUT,SPEC,norm

W,H=1600,1600
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(size,bold=False):return ImageFont.truetype(BOLD if bold else FONT,size)

def render(angle=0,stage=2,tree=False,view='iso',filename='forester_10m_isometric.png'):
    mesh=json.loads((OUT/f'mesh_{angle:02d}.json').read_text())
    ps=[p for p in mesh['parts'] if p['stage']<=stage and (tree or p['mass_group']!='tree')]
    az,el=((-54,22) if view=='iso' else (0,0) if view=='front' else (-90,0))
    a,e=math.radians(az),math.radians(el)
    cam=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])
    right=np.array([-math.sin(a),math.cos(a),0]);up=np.cross(cam,right)
    mat=np.column_stack([right,up,cam])
    allv=np.concatenate([np.array(p['vertices']) for p in ps]);proj=allv@mat
    lo=proj[:,:2].min(0);hi=proj[:,:2].max(0);center=(lo+hi)/2
    scale=min((W-180)/(hi[0]-lo[0]),(H-360)/(hi[1]-lo[1]))
    def project(v):
        pp=np.asarray(v)@mat
        return np.column_stack([(pp[:,0]-center[0])*scale+W/2, -(pp[:,1]-center[1])*scale+(H-100)/2+20,pp[:,2]])
    rgb=np.empty((H,W,3),dtype=np.uint8);rgb[:]=[242,245,246]
    zbuf=np.full((H,W),-np.inf,dtype=np.float32)
    light=norm([.7,-1.2,2.2])
    for p in ps:
        vertices=np.array(p['vertices']);vv=project(vertices)
        for face in p['triangles']:
            f=list(face);tri=vv[f];x=tri[:,0];y=tri[:,1];z=tri[:,2]
            den=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(den)<1e-7:continue
            xmin=max(0,int(np.floor(x.min())));xmax=min(W-1,int(np.ceil(x.max())))
            ymin=max(140,int(np.floor(y.min())));ymax=min(H-170,int(np.ceil(y.max())))
            if xmax<xmin or ymax<ymin:continue
            yy,xx=np.ogrid[ymin:ymax+1,xmin:xmax+1]
            b0=((y[1]-y[2])*(xx-x[2])+(x[2]-x[1])*(yy-y[2]))/den
            b1=((y[2]-y[0])*(xx-x[2])+(x[0]-x[2])*(yy-y[2]))/den
            b2=1-b0-b1;depth=b0*z[0]+b1*z[1]+b2*z[2]
            sl=zbuf[ymin:ymax+1,xmin:xmax+1]
            mask=(b0>=-1e-6)&(b1>=-1e-6)&(b2>=-1e-6)&(depth>sl)
            if not np.any(mask):continue
            v=vertices[f];nn=np.cross(v[1]-v[0],v[2]-v[0]);ln=np.linalg.norm(nn)
            shade=.58+.42*max(0,float(np.dot(nn/ln,light))) if ln else .8
            color=np.array(p['color'])*255*shade
            rgb[ymin:ymax+1,xmin:xmax+1][mask]=color.astype(np.uint8)
            sl[mask]=depth[mask]
    im=Image.fromarray(rgb);d=ImageDraw.Draw(im)
    title='FORESTER / 10 m'
    sub= 'STAGE A - STRUCTURAL LAYOUT' if stage==1 else f'TREE HANDLING / {angle:02d} DEG' if tree else 'PARAMETRIC CAD / CONCEPT v0.1'
    d.text((70,38),title,font=font(48,True),fill='#18313f');d.text((72,105),sub,font=font(23),fill='#65747c')
    d.rounded_rectangle((65,H-142,W-65,H-38),radius=17,fill='#e2e9ed')
    count=len(ps)
    line=f'{count} CAD solids    |    10.00 m body height    |    7.8 x 7.4 m support footprint'
    if tree:line=f'25 m pine / 0.40 m DBH    |    Grasp midpoint at 4.05 m    |    Tilt {angle} deg'
    d.text((88,H-125),line,font=font(23,True),fill='#213b4a')
    d.text((88,H-83),'Assigned equipment mass budgets. Concept geometry; no manufacturing or dynamic validation.',font=font(19),fill='#556570')
    im.save(OUT/filename)
    print('Rendered',filename,flush=True)

render(stage=1,filename='stage_A_skeleton.png')
render()
render(view='front',filename='forester_10m_front.png')
render(view='side',filename='forester_10m_side.png')
for angle in [0,45,90]:render(angle=angle,stage=3,tree=True,filename=f'pose_{angle:02d}.png')
