#!/usr/bin/env python3
"""Forester v0.1: executable conceptual CAD, millimetres in BREP/STEP.

Run: python cad/build_cad.py  (needs cadquery>=2.7,numpy,matplotlib).
All input dimensions are read in metres from design_spec.json. The equipment
solids are packaging envelopes. Assigned group masses, not filled envelopes,
are used for the independent mechanical calculation.
"""
from pathlib import Path
import json, math, argparse
import numpy as np
import cadquery as cq

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
SPEC=json.loads((ROOT/'design_spec.json').read_text())
SCALE=1000.0
COL={'frame':(0.25,0.33,0.40),'body':(0.94,0.61,0.08),'dark':(0.12,0.17,0.21),
     'steel':(0.64,0.70,0.75),'rod':(0.82,0.87,0.90),'accent':(0.96,0.32,0.10),
     'glass':(0.12,0.49,0.61),'tree':(0.48,0.30,0.15),'crown':(0.14,0.42,0.26)}

def v(p):return cq.Vector(*[float(x*SCALE) for x in p])
def norm(a):
    a=np.array(a,dtype=float);return a/np.linalg.norm(a)
def rhs_wall_for_mass(p,q,w,d,target_kg):
    area=target_kg/(7850*np.linalg.norm(np.array(q)-np.array(p)))
    return ((w+d)-math.sqrt((w+d)**2-4*area))/4
def plane_at(p,d):
    d=norm(d); a=np.array([1.,0,0]) if abs(d[0])<.8 else np.array([0.,1,0])
    x=norm(a-np.dot(a,d)*d)
    return cq.Plane(origin=v(p),xDir=cq.Vector(*x),normal=cq.Vector(*d))
def box(c,size):
    return cq.Workplane('XY').box(*[s*SCALE for s in size]).translate(tuple(v(c).toTuple())).val()
def beam(p,q,w,d,t=None):
    p=np.array(p);q=np.array(q);length=np.linalg.norm(q-p)
    wpl=cq.Workplane(plane_at(p,q-p)).rect(w*SCALE,d*SCALE)
    if t: wpl=wpl.rect((w-2*t)*SCALE,(d-2*t)*SCALE)
    return wpl.extrude(length*SCALE).val()
def cyl(p,q,r):
    p=np.array(p);q=np.array(q)
    return cq.Solid.makeCylinder(r*SCALE,np.linalg.norm(q-p)*SCALE,v(p),cq.Vector(*norm(q-p)))
def cone(p,q,r1,r2):
    p=np.array(p);q=np.array(q)
    return cq.Solid.makeCone(r1*SCALE,r2*SCALE,np.linalg.norm(q-p)*SCALE,v(p),cq.Vector(*norm(q-p)))
def orient(shape,origin,u):
    u=norm(u);z=np.array([0.,0,1]);axis=np.cross(z,u);angle=math.degrees(math.acos(np.clip(u[2],-1,1)))
    if np.linalg.norm(axis)>1e-9:shape=shape.rotate((0,0,0),tuple(axis),angle)
    elif u[2]<0:shape=shape.rotate((0,0,0),(1,0,0),180)
    return shape.translate(tuple(v(origin).toTuple()))
def arm_points(i,angle):
    t=math.radians(angle);u=np.array([math.sin(t),0.,math.cos(t)])
    mid=np.array(SPEC['grip_midpoint_m']);s=np.array(SPEC['grip_s_m']);W=mid+(s[i]-s.mean())*u
    S=np.array(SPEC['shoulders'][i]);d=np.linalg.norm(W-S);e=(W-S)/d
    l1=SPEC['upper_arm_length_m'];l2=SPEC['forearm_length_m']
    a=(l1*l1-l2*l2+d*d)/(2*d);h=math.sqrt(max(0,l1*l1-a*a))
    n=np.array([0.,1 if S[1]>0 else -1.,0]);n=norm(n-np.dot(n,e)*e)
    E=S+a*e+h*n
    return S,E,W,u

class Model:
    def __init__(self,name):self.name=name;self.parts=[]
    def add(self,id,shape,color='frame',stage=1,group='',visual_only=False):
        self.parts.append({'id':id,'shape':shape,'color':COL.get(color,color),'stage':stage,
                           'mass_group':group,'visual_only':visual_only})
    def assembly(self,stage=3,tree=True):
        a=cq.Assembly(name=self.name)
        for p in self.parts:
            if p['stage']<=stage and (tree or p['mass_group']!='tree'):
                a.add(p['shape'],name=p['id'],color=cq.Color(*p['color']))
        return a
    def mesh(self):
        parts=[]
        for p in self.parts:
            vs,fs=p['shape'].tessellate(25,0.35)
            parts.append({k:p[k] for k in ['id','color','stage','mass_group','visual_only']} |
                {'vertices':[[round(q.x/SCALE,5),round(q.y/SCALE,5),round(q.z/SCALE,5)] for q in vs],
                 'triangles':fs})
        return {'name':self.name,'units':'metres','parts':parts}

def build(angle=0,include_tree=True):
    m=Model(f'Forester_v01_pose_{angle:02d}')
    for i,sgn in enumerate([1,-1]):
        tag='L' if sgn>0 else 'R'
        foot=np.array(SPEC['foot_centers_m'][i])
        m.add(f'{tag}_foot',box(foot,SPEC['foot_size_m']),'dark',group='feet')
        for n,x in enumerate([-1.25,-.65,0,.65,1.25]):
            m.add(f'{tag}_tread_{n}',box((x,sgn*1.8,.42),(.12,1.7,.04)),'steel',group='feet')
        A=np.array([0,sgn*1.8,.65]);K=np.array([.3,sgn*1.65,3.1]);H=np.array([0,sgn*1.25,5.15])
        m.add(f'{tag}_shin_RHS',beam(A,K,.65,.75,rhs_wall_for_mass(A,K,.65,.75,1225)),'frame',group='shins')
        m.add(f'{tag}_thigh_RHS',beam(K,H,.75,.85,rhs_wall_for_mass(K,H,.75,.85,1225)),'frame',group='thighs')
        for name,P,r,grp in [('ankle',A,.35,'shins'),('knee',K,.43,'shins'),('hip',H,.46,'thighs')]:
            m.add(f'{tag}_{name}_joint',cyl(P+[0,-.48,0],P+[0,.48,0],r),'body',group=grp)
            m.add(f'{tag}_{name}_pin',cyl(P+[0,-.53,0],P+[0,.53,0],.12),'steel',group=grp)
        m.add(f'{tag}_shin_guard',beam(A+[.38,0,.15],K+[.38,0,-.12],.12,.70),'body',2,'shins')
        m.add(f'{tag}_knee_cylinder',cyl(A+[-.3,0,.35],K+[-.3,0,-.3],.16),'dark',2,'hydraulics_reserve')
        m.add(f'{tag}_thigh_cylinder',cyl(K+[-.25,0,.3],H+[-.25,0,-.2],.17),'dark',2,'hydraulics_reserve')
    # Open load-bearing pelvis; rear powerpack is clear of horizontal trunk.
    m.add('pelvis_box',box((0,0,5.15),(1.65,3.3,.7)),'body',group='pelvis')
    for y in [-1.05,1.05]:
        P,Q=(0,y,5.5),(0,y,8.2)
        m.add(f'torso_rail_RHS_{y}',beam(P,Q,.36,.4,rhs_wall_for_mass(P,Q,.36,.4,250)),'frame',group='torso')
    for z in [5.65,7.1,8.1]:
        P,Q=(0,-1.2,z),(0,1.2,z)
        m.add(f'torso_cross_RHS_{z}',beam(P,Q,.35,.35,rhs_wall_for_mass(P,Q,.35,.35,150)),'frame',group='torso')
    P,Q=(-.32,-1.05,5.65),(-.32,1.05,8.1)
    m.add('torso_rear_RHS',beam(P,Q,.22,.22,rhs_wall_for_mass(P,Q,.22,.22,100)),'frame',group='torso')
    m.add('powerpack',box((-.8,0,4.7),(.7,2.3,2.0)),'dark',2,'powerpack')
    m.add('reservoir',box((-.2,0,6.1),(.9,1.4,.8)),'dark',2,'hydraulics_reserve')
    m.add('torso_guard',box((.42,0,7.0),(.012,1.85,1.45)),'body',2,'torso')
    m.add('cab_envelope',box((0,0,9.0),(1.75,2.0,2.0)),'body',2,'head_cab')
    m.add('front_glazing',box((.885,0,9.08),(.035,1.68,1.18)),'glass',2,'head_cab')
    for y in [-1.015,1.015]:
        m.add(f'side_glazing_{y}',box((.17,y,9.08),(1.12,.025,1.18)),'glass',2,'head_cab')
    m.add('camera_bar',box((.88,0,9.82),(.2,1.1,.18)),'dark',2,'head_cab')
    # Four stabilizers; support footprint is derived from pad outer edges.
    for j,P in enumerate(SPEC['outrigger_pad_centers_m']):
        P=np.array(P);Q=np.array([0,1.8 if P[1]>0 else -1.8,1.5]);T=np.array([P[0],P[1],.65])
        m.add(f'outrigger_{j}_pad',box(P,SPEC['outrigger_pad_size_m']),'dark',2,'outriggers')
        m.add(f'outrigger_{j}_RHS',beam(Q,T,.25,.3,rhs_wall_for_mass(Q,T,.25,.3,250)),'body',2,'outriggers')
        m.add(f'outrigger_{j}_jack',cyl(P+[0,0,.1],P+[0,0,.95],.14),'rod',2,'outriggers')
        m.add(f'outrigger_{j}_cyl',cyl(Q+[0,0,-.35],T+[0,0,.10],.10),'dark',2,'outriggers')
    # The forearm axis ends at the virtual tool centre; the physical beam
    # stops before the trunk, then attaches to the outside of the C-frame.
    pose=[]
    for i in range(2):
        tag='L' if i==0 else 'R';S,E,W,u=arm_points(i,angle);pose.append({'S':S.tolist(),'E':E.tolist(),'W':W.tolist()})
        Q=W+.68*norm(E-W)
        r=E-W-np.dot(E-W,u)*u;r=norm(r)
        attach=W+.58*r
        m.add(f'{tag}_upper_RHS',beam(S,E,.55,.65,rhs_wall_for_mass(S,E,.55,.65,490)),'body',group=f'arm_{tag}_upper')
        m.add(f'{tag}_fore_RHS',beam(E,Q,.50,.58,rhs_wall_for_mass(E,Q,.50,.58,420)),'body',group=f'arm_{tag}_fore')
        for name,P,rad in [('shoulder',S,.47),('elbow',E,.36)]:
            m.add(f'{tag}_{name}_drive',cyl(P+[0,-.32,0],P+[0,.32,0],rad),'dark',group=f'arm_{tag}_{name}')
            m.add(f'{tag}_{name}_hub',cyl(P+[0,-.36,0],P+[0,.36,0],.18),'steel',group=f'arm_{tag}_{name}')
        m.add(f'{tag}_wrist_mount',beam(Q,attach,.24,.24),'dark',2,f'arm_{tag}_head')
        # C-rings assembled around axis u. Opening faces the machine for vertical capture.
        H=SPEC['baseline_tree']['height_m'];D=SPEC['baseline_tree']['dbh_m']
        levels=[0,1.3,.30*H,.60*H,.90*H,H];rs=[.6*D,.5*D,.42*D,.30*D,.12*D,.012]
        rtree=float(np.interp(SPEC['grip_s_m'][i],levels,rs))
        for name,ro,ri,z0,thick,color in [('frame1',.67,.31,-.30,.08,'accent'),('frame2',.67,.31,.22,.08,'accent'),('knife1',.40,rtree+.006,-.38,.06,'steel'),('knife2',.40,rtree+.006,.32,.06,'steel')]:
            sh=cq.Workplane('XY').circle(ro*SCALE).circle(ri*SCALE).extrude(thick*SCALE).translate((0,0,z0*SCALE))
            cut=cq.Workplane('XY').box(.56*SCALE,1.1*SCALE,1.5*SCALE).translate((0,.60*SCALE,0))
            sh=sh.cut(cut).val().rotate((0,0,0),(0,0,1),90)
            m.add(f'{tag}_grip_{name}',orient(sh,W,u),color,2,f'arm_{tag}_head')
        # Roller axes lie transverse to the tree; schematic actuator envelopes.
        for k,a in enumerate([0,2*math.pi/3,-2*math.pi/3]):
            x,y=(rtree+.155)*math.cos(a),(rtree+.155)*math.sin(a)
            rp=np.array([x,y,-.20]);rq=np.array([x,y,.20])
            # Tangential cylinder about local transverse direction.
            tangent=norm([-y,x,0]);mid=np.array([x,y,0.])
            roller=cyl(mid-.20*tangent,mid+.20*tangent,.155)
            m.add(f'{tag}_feed_roller_{k}',orient(roller,W,u),'dark',2,f'arm_{tag}_head')
        # Separate closing-jaw envelopes complete the machine-facing side.
        # Actuation, hinge stiffness and opening path remain to be detailed.
        for j,z0 in enumerate([-.30,.22]):
            aa=np.linspace(math.radians(135),math.radians(225),13)
            pts=[(.67*math.cos(a)*SCALE,.67*math.sin(a)*SCALE) for a in aa]+[(.31*math.cos(a)*SCALE,.31*math.sin(a)*SCALE) for a in aa[::-1]]
            jaw=cq.Workplane('XY').polyline(pts).close().extrude(.08*SCALE).translate((0,0,z0*SCALE)).val()
            m.add(f'{tag}_closing_jaw_{j}',orient(jaw,W,u),'body',2,f'arm_{tag}_head')
        for j,a in enumerate([0,math.pi/2,-math.pi/2]):
            xy=np.array([.60*math.cos(a),.60*math.sin(a),0])
            brace=beam(xy+[0,0,-.23],xy+[0,0,.23],.08,.08)
            m.add(f'{tag}_head_bridge_{j}',orient(brace,W,u),'accent',2,f'arm_{tag}_head')
        m.add(f'{tag}_arm_cylinder',cyl(S+[-.12,0,-.35],E+[-.12,0,-.1],.12),'dark',2,'hydraulics_reserve')
    # Retractable saw carriage attached to the right lower leg.
    C=np.array(SPEC['saw']['center_deployed_m'] if angle==0 else SPEC['saw']['center_stowed_m'])
    root=np.array([.22,-1.8,1.0]);mid=(root+C)/2+np.array([0,0,.15]);end=C+np.array([0,0,.25])
    m.add('saw_carriage_inner',beam(root,mid,.32,.35,.03),'dark',2,'saw')
    m.add('saw_carriage_outer',beam(mid,end,.26,.29,.025),'body',2,'saw')
    m.add('saw_motor',cyl(C+[0,0,.05],C+[0,0,.60],.16),'dark',2,'saw')
    m.add('saw_disc',cyl(C+[0,0,-.022],C+[0,0,.022],SPEC['saw']['blade_diameter_m']/2),'steel',2,'saw')
    r=SPEC['saw']['blade_diameter_m']/2
    for k in range(18):
        a=k*2*math.pi/18;P=C+np.array([r*math.cos(a),r*math.sin(a),0])
        sh=box((0,0,0),(.10,.055,.057)).rotate((0,0,0),(0,0,1),math.degrees(a)).translate(tuple(v(P).toTuple()))
        m.add(f'saw_tooth_{k:02d}',sh,'accent',2,'saw')
    guard=cq.Workplane('XY').circle(.84*SCALE).circle(.765*SCALE).extrude(.18*SCALE)
    guard=guard.cut(cq.Workplane('XY').box(2*SCALE,2*SCALE,1*SCALE).translate((1.05*SCALE,0,0))).val()
    m.add('saw_guard_rear',guard.translate(tuple(v(C+[0,0,-.06]).toTuple())),'body',2,'saw')
    if include_tree:
        H=SPEC['baseline_tree']['height_m'];D=SPEC['baseline_tree']['dbh_m'];u=arm_points(0,angle)[3]
        bottom=np.array(SPEC['grip_midpoint_m'])-np.mean(SPEC['grip_s_m'])*u
        levels=[0,1.3,.30*H,.60*H,.90*H,H];rs=[.6*D,.5*D,.42*D,.30*D,.12*D,.012]
        for k in range(len(levels)-1):
            m.add(f'tree_stem_{k}',cone(bottom+levels[k]*u,bottom+levels[k+1]*u,rs[k],rs[k+1]),'tree',3,'tree',True)
        for k,(z0,z1,rad) in enumerate([(.58*H,.79*H,2.5),(.72*H,.90*H,2.0),(.83*H,H,1.45)]):
            m.add(f'tree_crown_{k}',cone(bottom+z0*u,bottom+z1*u,rad,.03),'crown',3,'tree',True)
    return m,pose

def save_render(mesh,path,stage=3,tree=False,view='iso',full_tree=False):
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig=plt.figure(figsize=(11,10),facecolor='#f3f6f7');ax=fig.add_subplot(111,projection='3d')
    ax.set_facecolor('#f3f6f7');points=[];allfaces=[];allcolors=[]
    for p in mesh['parts']:
        if p['stage']>stage or (p['mass_group']=='tree' and not tree):continue
        vs=np.array(p['vertices']);faces=[vs[list(f)] for f in p['triangles']]
        alpha=.28 if p['id'].startswith('tree_crown') else 1
        light=norm([-.5,-1,2])
        for face in faces:
            normal=np.cross(face[1]-face[0],face[2]-face[0]);nlen=np.linalg.norm(normal)
            shade=.65+.35*max(0,float(np.dot(normal/nlen,light))) if nlen else .8
            allcolors.append(tuple(float(c*shade) for c in p['color'])+(alpha,))
        allfaces.extend(faces);points.extend(vs)
    ax.add_collection3d(Poly3DCollection(allfaces,facecolors=allcolors,edgecolors='none',zsort='average'))
    lo=np.min(points,axis=0);hi=np.max(points,axis=0)
    if not full_tree:lo=np.array([-4.3,-4.0,0]);hi=np.array([5.0,4.0,10.5])
    ax.set_xlim(lo[0]-.3,hi[0]+.3);ax.set_ylim(lo[1]-.3,hi[1]+.3);ax.set_zlim(0,hi[2]+.3)
    ax.set_box_aspect((hi[0]-lo[0]+.6,hi[1]-lo[1]+.6,hi[2]+.3))
    if view=='iso':ax.view_init(22,-54)
    elif view=='front':ax.view_init(0,0)
    elif view=='side':ax.view_init(0,-90)
    ax.set_xlabel('X, m');ax.set_ylabel('Y, m');ax.set_zlabel('Z, m')
    ax.set_title('FORESTER 10 m | CONCEPT v0.1\nCAD geometry - assigned equipment mass budgets',fontweight='bold',fontsize=13,pad=20)
    hx,hy=SPEC['support_half_extents_m']['outriggers']
    fig.text(.06,.045,f'10 m body height | {2*hx:.1f} x {2*hy:.1f} m deployed support footprint\nConceptual packaging and kinematics; joints, hoses and cutting process are not detailed.',fontsize=10,color='#394852')
    fig.savefig(path,dpi=160,bbox_inches='tight');plt.close(fig)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--skip-render',action='store_true');args=parser.parse_args()
    validation={};poses={}
    for angle in [0,45,90]:
        model,pose=build(angle);mesh=model.mesh();poses[str(angle)]=pose
        (OUT/f'mesh_{angle:02d}.json').write_text(json.dumps(mesh,separators=(',',':')))
        invalid=[p['id'] for p in model.parts if not p['shape'].isValid()]
        if invalid:raise RuntimeError(f'Invalid solids: {invalid}')
        model.assembly(tree=True).export(str(OUT/f'pose_{angle:02d}.step'))
        validation[f'pose_{angle}']={'valid':not invalid,'components':len(model.parts),'solids':sum(len(p['shape'].Solids()) for p in model.parts),'triangles':sum(len(p['triangles']) for p in mesh['parts'])}
        if angle==0:
            model.assembly(stage=1,tree=False).export(str(OUT/'stage_A_skeleton.step'))
            model.assembly(stage=2,tree=False).export(str(OUT/'forester_10m_v01.step'))
            comp=cq.Compound.makeCompound([p['shape'] for p in model.parts if p['stage']<=2])
            cq.exporters.export(comp,str(OUT/'forester_10m_v01.stl'),tolerance=10,angularTolerance=.2)
            model.assembly(stage=2,tree=False).export(str(OUT/'forester_10m_v01.glb'),tolerance=10,angularTolerance=.2)
            if not args.skip_render:
                save_render(mesh,OUT/'stage_A_skeleton.png',stage=1)
                save_render(mesh,OUT/'forester_10m_isometric.png',stage=2)
                save_render(mesh,OUT/'forester_10m_front.png',stage=2,view='front')
                save_render(mesh,OUT/'forester_10m_side.png',stage=2,view='side')
        if not args.skip_render:
            save_render(mesh,OUT/f'pose_{angle:02d}.png',tree=True,full_tree=True)
        print('Saved pose',angle,'components',len(model.parts),flush=True)
    imported=cq.importers.importStep(str(OUT/'forester_10m_v01.step')).val()
    bb=imported.BoundingBox()
    validation['step_roundtrip']={'valid':imported.isValid(),'solids':len(imported.Solids()),'bbox_mm':{'xmin':bb.xmin,'xmax':bb.xmax,'ymin':bb.ymin,'ymax':bb.ymax,'zmin':bb.zmin,'zmax':bb.zmax},'height_m':bb.zlen/1000}
    (OUT/'validation.json').write_text(json.dumps(validation,indent=2))
    (OUT/'arm_pose_coordinates.json').write_text(json.dumps(poses,indent=2))
    print(json.dumps(validation,indent=2),flush=True)

if __name__=='__main__':main()
