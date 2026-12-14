#!/usr/bin/env python3
"""FORESTER-10 v0.3 selected terrain CAD: millimetres in BREP and STEP, metres in JSON.

Working coordinates come from the Java quasi-static calculation, not a second
independent inverse-kinematics implementation. Enclosures, actuators and guards
are packaging envelopes with assigned mass budgets. Only the labelled RHS
members have reconciled steel volume masses. No manufacturing feature tree,
whole-motion collision proof or rated lifting capacity is implied.
"""
from pathlib import Path
import argparse, json, math, hashlib, csv
import numpy as np
import cadquery as cq
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
SPEC=json.loads((ROOT/'base_machine_spec.json').read_text())
SCALE=1000.0
COL={'frame':(0.19,0.27,0.32),'body':(0.95,0.61,0.10),'dark':(0.10,0.14,0.18),
     'steel':(0.69,0.75,0.78),'rod':(0.86,0.90,0.92),'accent':(0.93,0.31,0.11),
     'glass':(0.09,0.40,0.51),'tree':(0.48,0.30,0.15),'crown':(0.15,0.42,0.27),
     'lamp':(0.94,0.96,0.89)}

def arr(x): return np.asarray(x,dtype=float)
def norm(x):
    x=arr(x); n=np.linalg.norm(x)
    if n<1e-12: raise ValueError('Zero length direction')
    return x/n
def v(x): return cq.Vector(*[float(a*SCALE) for a in x])
def ry(deg):
    a=math.radians(deg);c,s=math.cos(a),math.sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def transform_point(p,pose): return arr(pose['hip_center_m'])+ry(pose['torso_pitch_deg'])@arr(p)
def body(shape,pose):
    return shape.rotate((0,0,0),(0,1,0),pose['torso_pitch_deg']).translate(tuple(v(pose['hip_center_m']).toTuple()))
def plane_at(p,d):
    d=norm(d); a=arr([1,0,0]) if abs(d[0])<.8 else arr([0,1,0]);x=norm(a-np.dot(a,d)*d)
    return cq.Plane(origin=v(p),xDir=cq.Vector(*x),normal=cq.Vector(*d))
def box(c,size): return cq.Workplane('XY').box(*[s*SCALE for s in size]).translate(tuple(v(c).toTuple())).val()
def beam(p,q,w,d,t=None):
    p,q=arr(p),arr(q);wp=cq.Workplane(plane_at(p,q-p)).rect(w*SCALE,d*SCALE)
    if t: wp=wp.rect((w-2*t)*SCALE,(d-2*t)*SCALE)
    return wp.extrude(float(np.linalg.norm(q-p)*SCALE)).val()
def wall_for_mass(p,q,w,d,mass):
    area=mass/(7850*np.linalg.norm(arr(q)-arr(p)))
    rad=(w+d)**2-4*area
    if rad<=0 or area>=w*d:raise ValueError('RHS mass exceeds outer envelope')
    return ((w+d)-math.sqrt(rad))/4
def cyl(p,q,r):
    p,q=arr(p),arr(q)
    return cq.Solid.makeCylinder(r*SCALE,float(np.linalg.norm(q-p)*SCALE),v(p),cq.Vector(*norm(q-p)))
def cone(p,q,r1,r2):
    p,q=arr(p),arr(q)
    return cq.Solid.makeCone(r1*SCALE,r2*SCALE,float(np.linalg.norm(q-p)*SCALE),v(p),cq.Vector(*norm(q-p)))
def orient(shape,origin,u):
    u=norm(u);axis=np.cross([0,0,1],u);angle=math.degrees(math.acos(np.clip(u[2],-1,1)))
    if np.linalg.norm(axis)>1e-10:shape=shape.rotate((0,0,0),tuple(axis),angle)
    elif u[2]<0:shape=shape.rotate((0,0,0),(1,0,0),180)
    return shape.translate(tuple(v(origin).toTuple()))
def octagon(depth,width,corner=.12):
    a,b=depth/2,width/2;c=min(corner,a*.45,b*.45)
    return [(x*SCALE,y*SCALE) for x,y in [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]]
def loft(sections):
    """z, depth in X, width in Y, optional centre X."""
    wp=cq.Workplane('XY');last=0
    for s in sections:
        z,d,w=s[:3];xc=s[3] if len(s)>3 else 0
        pts=[(x+xc*SCALE,y) for x,y in octagon(d,w)]
        wp=wp.workplane(offset=(z-last)*SCALE).polyline(pts).close();last=z
    return wp.loft(combine=True,ruled=True).val()
def cover_between(p,q,width1,depth1,width2,depth2):
    p,q=arr(p),arr(q);L=np.linalg.norm(q-p)
    shape=loft([(0,width1,depth1),(L*.28,width1,depth1),(L,width2,depth2)])
    return orient(shape,p,q-p)
def rotor_disk(center,axis,radius,thickness):
    c,u=arr(center),norm(axis)
    return cyl(c-u*thickness/2,c+u*thickness/2,radius)
def exact_bounds(shape):
    b=Bnd_Box();BRepBndLib.AddOptimal_s(shape.wrapped,b,False,False)
    return np.array(b.Get()).reshape(2,3)/SCALE

class Model:
    def __init__(self,name,pose): self.name=name;self.pose=pose;self.parts=[]
    def add(self,id,shape,color='frame',stage=2,group='',visual_only=False,rhs_mass=None,kind='envelope'):
        self.parts.append({'id':id,'shape':shape,'color':COL.get(color,color),'stage':stage,
                           'mass_group':group,'visual_only':visual_only,'kind':kind,'rhs_target_kg':rhs_mass})
    def rhs(self,id,p,q,w,d,mass,color='frame',group=''):
        self.add(id,beam(p,q,w,d,wall_for_mass(p,q,w,d,mass)),color,1,group,rhs_mass=mass,kind='steel_RHS')
    def assembly(self,stage=3,tree=True):
        a=cq.Assembly(name=self.name)
        for p in self.parts:
            if p['stage']<=stage and (tree or p['mass_group']!='tree'):
                a.add(p['shape'],name=p['id'],color=cq.Color(*p['color']))
        return a
    def mesh(self):
        parts=[]
        for p in self.parts:
            vs,fs=p['shape'].tessellate(16,0.35)
            parts.append({k:p[k] for k in ['id','color','stage','mass_group','visual_only','kind']} |
                         {'vertices':[[round(q.x/SCALE,6),round(q.y/SCALE,6),round(q.z/SCALE,6)] for q in vs],
                          'triangles':fs})
        return {'name':self.name,'units':'metres','pose_key':self.pose['key'],
                'input_sha256':hashlib.sha256((ROOT/'base_machine_spec.json').read_bytes()).hexdigest(),
                'pose_source_sha256':hashlib.sha256((ROOT/'results/selected_poses.json').read_bytes()).hexdigest(),
                'parts':parts}

def pose_by_key(key):
    data=json.loads((ROOT/'results/selected_poses.json').read_text())
    return next(p for p in data['poses'] if p['key']==key)

def build(key='neutral'):
    pose=pose_by_key(key);m=Model('Forester_v03_terrain_'+key,pose)
    G=SPEC['geometry'];M=SPEC['masses'];hip=arr(pose['hip_center_m'])
    # Fixed ground patches: exactly 2.4 x 1.1 m per foot. No deployable pads.
    for leg in pose['legs']:
        side=leg['side'];tag='R' if side=='right' else 'L';sgn=-1 if side=='right' else 1
        A,K,H=[arr(leg[x]) for x in ['ankle_m','knee_m','hip_m']]
        fc=[float(A[0]),float(A[1]),0.07]
        m.add(tag+'_foot_sole',box(fc,[2.4,1.1,.14]),'dark',1,'feet_pair',kind='contact_envelope')
        foot=loft([(.14,2.4,1.1),(.34,2.16,.96),(.40,1.56,.84)]).translate((float(A[0])*SCALE,float(A[1])*SCALE,0))
        m.add(tag+'_foot_upper',foot,'frame',1,'feet_pair')
        for n,x in enumerate([-.88,-.54,.54,.88]):
            m.add(tag+f'_foot_rib_{n}',box((float(A[0])+x,float(A[1]),.36),(.09,.96,.05)),'steel',2,'feet_pair')
        m.rhs(tag+'_shin_RHS',A,K,.45,.50,.70*M['shins_pair']/2,group='shins_pair')
        m.rhs(tag+'_thigh_RHS',K,H,.50,.56,.70*M['thighs_pair']/2,group='thighs_pair')
        for name,P,r,w,group in [('ankle',A,.26,.67,'shins_pair'),('knee',K,.33,.68,'shins_pair'),('hip',H,.34,.70,'thighs_pair')]:
            m.add(tag+'_'+name+'_drive',cyl(P+[0,-w/2,0],P+[0,w/2,0],r),'dark',1,group)
            m.add(tag+'_'+name+'_hub',cyl(P+[0,-w/2-.02,0],P+[0,w/2+.02,0],r*.48),'steel',2,group)
            cap=P+[0,sgn*(w/2+.035),0]
            m.add(tag+'_'+name+'_cap',rotor_disk(cap,[0,1,0],r*.82,.035),'body',2,group)
        # Separate external covers give a thigh/calf silhouette and leave pins visible.
        us=norm(K-A);ut=norm(H-K)
        m.add(tag+'_calf_guard',cover_between(A+.27*us+[.13,0,0],K-.38*us+[.13,0,0],.50,.56,.57,.61),'body',2,'shins_pair')
        m.add(tag+'_thigh_guard',cover_between(K+.40*ut+[.10,0,0],H-.35*ut+[.10,0,0],.52,.60,.66,.66),'body',2,'thighs_pair')
        # Simplified hydraulic cylinder packaging, not the final linkage geometry.
        cp=A+.45*us+[-.27,0,0];cq_=K-.42*us+[-.27,0,0]
        mid=cp+.62*(cq_-cp)
        m.add(tag+'_shin_cylinder',cyl(cp,mid,.105),'dark',2,'hydraulic_reserve')
        m.add(tag+'_shin_rod',cyl(mid,cq_,.060),'rod',2,'hydraulic_reserve')
        cp=K+.38*ut+[-.29,0,0];cq_=H-.40*ut+[-.29,0,0];mid=cp+.60*(cq_-cp)
        m.add(tag+'_thigh_cylinder',cyl(cp,mid,.115),'dark',2,'hydraulic_reserve')
        m.add(tag+'_thigh_rod',cyl(mid,cq_,.065),'rod',2,'hydraulic_reserve')
    # All torso parts use exactly the calculated waist pitch and hip translation.
    def local_add(id,shape,color='body',stage=2,group='torso'):
        m.add(id,body(shape,pose),color,stage,group)
    P,Q=transform_point([0,-.7,0],pose),transform_point([0,.7,0],pose)
    m.rhs('pelvis_RHS',P,Q,.50,.55,.70*M['pelvis'],'frame','pelvis')
    local_add('pelvis_shell',loft([(-.32,.76,1.45),(.24,.98,1.80),(.42,.78,1.40)]),'body',2,'pelvis')
    for y in [-.65,.65]:
        p,q=transform_point([0,y,.4],pose),transform_point([0,y,2.85],pose)
        m.rhs('torso_rail_RHS_'+('R' if y<0 else 'L'),p,q,.22,.25,210,group='torso')
    for i,z in enumerate([.6,1.55,2.75]):
        p,q=transform_point([0,-.7,z],pose),transform_point([0,.7,z],pose)
        m.rhs(f'torso_cross_RHS_{i}',p,q,.24,.28,120,group='torso')
    p,q=transform_point([-.28,-.65,.6],pose),transform_point([-.28,.65,2.65],pose)
    m.rhs('torso_rear_RHS',p,q,.16,.20,60,group='torso')
    local_add('waist_articulation',cyl([0,0,.35],[0,0,1.2],.39),'dark',1,'torso')
    for i,z in enumerate([.50,.73,.96]):
        local_add(f'waist_band_{i}',cyl([0,0,z],[0,0,z+.07],.46),'frame',2,'torso')
    local_add('chest_cab_envelope',loft([(1.17,.77,1.24),(2.20,1.06,2.18),(2.90,.84,1.90)]),'body',2,'torso')
    # The operator sits in the chest; the small head contains sensors.
    glass=cq.Workplane('YZ').polyline([(-.57,1.75),(.57,1.75),(.76,2.51),(-.76,2.51)]).close()
    # Coordinates above are metres: scale before extrusion.
    glass=cq.Workplane('YZ').polyline([(y*SCALE,z*SCALE) for y,z in [(-.57,1.75),(.57,1.75),(.76,2.51),(-.76,2.51)]]).close().extrude(32).translate((535,0,0)).val()
    local_add('cab_front_glazing',glass,'glass',2,'operator_cab')
    local_add('cab_glazing_centre_bar',box([.573,0,2.15],[.035,.055,.78]),'dark',2,'operator_cab')
    for sign in [-1,1]:
        local_add('chest_lamp_'+str(sign),box([.50,sign*.77,2.72],[.08,.22,.10]),'lamp',2,'torso')
    local_add('powerpack_envelope',loft([(-1.0,.80,1.10,-.35),(-.72,.95,1.42,-.35),(.1,.72,1.24,-.35)]),'dark',2,'powerpack')
    local_add('hydraulic_pack_envelope',box([-.2,0,.6],[.82,.96,.62]),'dark',2,'hydraulic_reserve')
    local_add('neck',cyl([0,0,2.92],[0,0,3.58],.20),'steel',1,'sensor_head')
    def head_add(id,shape,color):
        if G.get('head_level_during_crouch',False):
            if G.get('head_level_about_neck_base',False):
                centre=arr(pose.get('head_center_m',transform_point(G['neck_base_offset'],pose)+arr([0,0,G['head_center_above_neck']])))
            else:centre=transform_point(G['head_offset'],pose)
            shape=orient(shape.translate(tuple(v(-arr(G['head_offset'])).toTuple())),centre,pose.get('head_axis',[0,0,1]))
            m.add(id,shape,color,2,'sensor_head')
        else:local_add(id,shape,color,2,'sensor_head')
    head_add('sensor_head_shell',loft([(3.50,.60,.68),(3.79,.83,.96),(4.43,.83,.96),(4.70,.66,.76)]),'body')
    head_add('sensor_visor',box([.43,0,4.12],[.035,.78,.30]),'glass')
    for i,y in enumerate([-.24,0,.24]):
        head_add(f'sensor_camera_{i}',cyl([.45,y,4.13],[.49,y,4.13],.065),'dark')
    head_add('head_rear_vent',box([-.43,0,4.08],[.025,.65,.36]),'dark')
    # Tool centres and elbows are calculated by the analysis.
    tr=pose.get('tree');held=bool(tr and (tr.get('held',True) or pose.get('phase')=='handoff'));u=norm(tr['axis']) if held else arr([0,0,1])
    for arm in pose['arms']:
        side=arm['side'];tag='R' if side=='right' else 'L';sgn=-1 if side=='right' else 1;u=norm(arm.get('gripper_axis',u))
        S,E,W=[arr(arm[x]) for x in ['shoulder_m','elbow_m','grip_m']]
        # Tool-centre endpoint W includes wrist + head. The steel forearm stops
        # 0.80 m before W, avoiding the trunk when its axis is nearly parallel
        # to the forearm in the horizontal handling pose.
        uw=norm(W-E);Q=W-G.get('forearm_tool_setback_m',.80)*uw
        radial=E-W-np.dot(E-W,u)*u
        if np.linalg.norm(radial)<1e-8:radial=arr([-1,0,0])
        radial=norm(radial);attach=W+.37*radial
        m.rhs(tag+'_upper_RHS',S,E,.32,.40,.70*M['upper_arm_each'],'frame','upper_arm_each')
        m.rhs(tag+'_fore_RHS',E,Q,.30,.36,.70*M['forearm_each'],'frame','forearm_each')
        for name,P,r,w,group in [('shoulder',S,.35,.55,'shoulder_drive_each'),('elbow',E,.27,.50,'elbow_drive_each')]:
            m.add(tag+'_'+name+'_drive',cyl(P+[0,-w/2,0],P+[0,w/2,0],r),'dark',1,group)
            m.add(tag+'_'+name+'_hub',cyl(P+[0,-w/2-.02,0],P+[0,w/2+.02,0],r*.48),'steel',2,group)
            m.add(tag+'_'+name+'_cap',rotor_disk(P+[0,sgn*(w/2+.035),0],[0,1,0],r*.83,.03),'body',2,group)
        uu=norm(E-S)
        m.add(tag+'_upper_guard',cover_between(S+.38*uu,E-.31*uu,.48,.42,.38,.38),'body',2,'upper_arm_each')
        uf=norm(Q-E)
        m.add(tag+'_fore_guard',cover_between(E+.29*uf,Q-.10*uf,.43,.48,.34,.40),'body',2,'forearm_each')
        m.add(tag+'_wrist_mount',beam(Q,attach,.17,.19),'dark',2,'gripper_each')
        m.add(tag+'_wrist_rotator',cyl(Q-.10*uw,Q+.10*uw,.15),'steel',2,'gripper_each')
        cp=S+.38*uu+[-.16,0,0];cq_=E-.3*uu+[-.16,0,0];md=cp+.6*(cq_-cp)
        m.add(tag+'_arm_cylinder',cyl(cp,md,.08),'dark',2,'hydraulic_reserve')
        m.add(tag+'_arm_rod',cyl(md,cq_,.045),'rod',2,'hydraulic_reserve')
        rtree=.10
        if held:
            s=tr['grip_s_m'][0 if side=='right' else 1]
            H,D=tr['height_m'],tr['dbh_m']
            rtree=float(np.interp(s,[0,1.3,.3*H,.6*H,.9*H,H],[.6*D,.5*D,.42*D,.30*D,.12*D,.012]))
        for name,ro,ri,z0,t,col in [('frame_lower',.40,.23,-.24,.065,'accent'),('frame_upper',.40,.23,.175,.065,'accent'),
                                    ('knife_lower',.26,rtree+.006,-.31,.045,'steel'),('knife_upper',.26,rtree+.006,.265,.045,'steel')]:
            sh=cq.Workplane('XY').circle(ro*SCALE).circle(ri*SCALE).extrude(t*SCALE).translate((0,0,z0*SCALE))
            cutter=cq.Workplane('XY').box(.60*SCALE,.34*SCALE,1.2*SCALE).translate((-.36*SCALE,0,0))
            sh=sh.cut(cutter).val()
            m.add(tag+'_grip_'+name,orient(sh,W,u),col,2,'gripper_each')
        # Movable jaws are explicit envelopes. Release drawing shows radial opening;
        # pin geometry and swept actuation path are outside this concept model.
        for j,z0 in enumerate([-.24,.175]):
            aa=np.linspace(math.radians(145),math.radians(215),13)
            pts=[(.4*math.cos(a)*SCALE,.4*math.sin(a)*SCALE) for a in aa]+[(.23*math.cos(a)*SCALE,.23*math.sin(a)*SCALE) for a in aa[::-1]]
            jaw=cq.Workplane('XY').polyline(pts).close().extrude(.065*SCALE).translate((0,0,z0*SCALE)).val()
            if key=='release':jaw=jaw.translate((-.30*SCALE,0,0))
            m.add(tag+f'_grip_jaw_{j}',orient(jaw,W,u),'body',2,'gripper_each')
        for j,a in enumerate([0,math.pi/2,-math.pi/2]):
            p=np.array([.35*math.cos(a),.35*math.sin(a),0])
            m.add(tag+f'_grip_bridge_{j}',orient(beam(p+[0,0,-.17],p+[0,0,.17],.065,.065),W,u),'accent',2,'gripper_each')
        for j,a in enumerate([0,2*math.pi/3,-2*math.pi/3]):
            r=.08;mid=np.array([(rtree+r)*math.cos(a),(rtree+r)*math.sin(a),0]);tangent=norm([-math.sin(a),math.cos(a),0])
            roller=cyl(mid-.12*tangent,mid+.12*tangent,r)
            m.add(tag+f'_feed_roller_{j}',orient(roller,W,u),'dark',2,'gripper_each')
    # Each calf carries one independently folding/telescoping saw cartridge.
    for saw in pose['saws']:
        name=saw['name'];tag='R' if saw['side']=='right' else 'L';sgn=-1 if saw['side']=='right' else 1
        C,u=arr(saw['center_m']),norm(saw['axis']);R=saw['radius_m'];hub=saw['hub_radius_m'];deployed=saw['deployed']
        group='saw_large' if tag=='R' else 'saw_small'
        leg=next(x for x in pose['legs'] if x['side']==saw['side']);A,K=arr(leg['ankle_m']),arr(leg['knee_m'])
        us=norm(K-A)
        root=A+.55*us+[0,sgn*.38,0]
        end=C+(.27*u if deployed else sgn*.05*u)
        if deployed:
            md=root+.54*(end-root)+np.array([0,0,.10])
            m.add(tag+'_saw_carriage_outer',beam(root,md,.23,.28,.022),'dark',2,group)
            m.add(tag+'_saw_carriage_inner',beam(md,end,.18,.22,.018),'body',2,group)
            m.add(tag+'_saw_pivot',rotor_disk(root,[0,1,0],.19,.20),'steel',2,group)
        else:
            m.add(tag+'_saw_calf_mount',beam(root,end,.22,.25,.022),'dark',2,group)
        m.add(tag+'_saw_disc',orient(cyl([0,0,-.018],[0,0,.018],R-.025),C,u),'steel',2,group,kind='cutter')
        n=32 if R>.7 else 24
        for j in range(n):
            a=j*2*math.pi/n;P=[(R-.017)*math.cos(a),(R-.017)*math.sin(a),0]
            tooth=box([0,0,0],[.034,.034,.045]).rotate((0,0,0),(0,0,1),math.degrees(a)).translate(tuple(v(P).toTuple()))
            m.add(tag+f'_saw_tooth_{j:02d}',orient(tooth,C,u),'steel',2,group,kind='cutter')
        motor_sign=1 if deployed else sgn
        m.add(tag+'_saw_hub',orient(cyl([0,0,-.04],[0,0,.055],hub),C,u),'dark',2,group)
        m.add(tag+'_saw_motor',orient(cyl([0,0,.045*motor_sign],[0,0,.37*motor_sign],hub*.83),C,u),'dark',2,group)
        # 80 mm is external guard growth, not clearance around the trunk.
        # Deployed rear guard stands above the blade: its minimum z=.45 m.
        z0=.03 if deployed else -.07
        guard=cq.Workplane('XY').circle((R+.08)*SCALE).circle((R+.02)*SCALE).extrude(.14*SCALE).translate((0,0,z0*SCALE))
        if deployed:
            guard=guard.cut(cq.Workplane('XY').box(3*SCALE,3*SCALE,1*SCALE).translate((1.5*SCALE,0,0)))
        m.add(tag+'_saw_guard',orient(guard.val(),C,u),'body',2,group)
        if not deployed:
            plate=cyl([0,0,sgn*.065],[0,0,sgn*.10],R*.65)
            m.add(tag+'_saw_stowed_cover',orient(plate,C,u),'frame',2,group)
    if tr and key!='neutral':
        H,D=tr['height_m'],tr['dbh_m'];u=norm(tr['axis']);B=arr(tr['butt_m'])
        levels=[0,1.3,.3*H,.6*H,.9*H,H];rs=[.6*D,.5*D,.42*D,.30*D,.12*D,.012]
        for k in range(len(levels)-1):
            m.add(f'tree_stem_{k}',cone(B+levels[k]*u,B+levels[k+1]*u,rs[k],rs[k+1]),'tree',3,'tree',True,kind='context')
        Rc=G['crown_radius_fraction']*H
        for k,(a,b,r) in enumerate([(.58,.79,Rc),(.72,.90,.8*Rc),(.83,1,.58*Rc)]):
            m.add(f'tree_crown_{k}',cone(B+a*H*u,B+b*H*u,r,.015),'crown',3,'tree',True,kind='context')
    return m

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--keys',nargs='*');ap.add_argument('--mesh-only',action='store_true');args=ap.parse_args()
    data=json.loads((ROOT/'results/selected_poses.json').read_text());keys=args.keys or [p['key'] for p in data['poses']]
    validation={'terrain_spec_sha256':hashlib.sha256((ROOT/'terrain_spec.json').read_bytes()).hexdigest(), 'input_sha256':hashlib.sha256((ROOT/'base_machine_spec.json').read_bytes()).hexdigest(),
                'pose_source_sha256':hashlib.sha256((ROOT/'results/selected_poses.json').read_bytes()).hexdigest(),
                'coordinates_source':'results/selected_poses.json','units':'STEP and BREP: mm; mesh JSON: m',
                'outriggers':False,'poses':{}}
    for key in keys:
        model=build(key);mesh=model.mesh();invalid=[p['id'] for p in model.parts if not p['shape'].isValid()]
        if invalid:raise RuntimeError(f'{key}: invalid shapes {invalid}')
        (OUT/f'mesh_{key}.json').write_text(json.dumps(mesh,separators=(',',':')))
        if not args.mesh_only:model.assembly().export(str(OUT/f'pose_{key}.step'))
        rb=np.array([exact_bounds(p['shape']) for p in model.parts if p['mass_group']!='tree'])
        lo=rb[:,0,:].min(0);hi=rb[:,1,:].max(0)
        validation['poses'][key]={'valid':True,'components':len(model.parts),'solids':sum(len(p['shape'].Solids()) for p in model.parts),
            'triangles':sum(len(p['triangles']) for p in mesh['parts']),
            'robot_bounds_m':{'xmin':float(lo[0]),'xmax':float(hi[0]),'ymin':float(lo[1]),'ymax':float(hi[1]),'zmin':float(lo[2]),'zmax':float(hi[2])}}
        if key=='neutral':
            model.assembly(stage=1,tree=False).export(str(OUT/'stage_A_skeleton.step'))
            model.assembly(stage=2,tree=False).export(str(OUT/'forester_10m_v03_terrain.step'))
            model.assembly(stage=2,tree=False).export(str(OUT/'forester_10m_v03_terrain.glb'),tolerance=15,angularTolerance=.30)
            comp=cq.Compound.makeCompound([p['shape'] for p in model.parts if p['stage']<=2])
            cq.exporters.export(comp,str(OUT/'forester_10m_v03_terrain.stl'),tolerance=15,angularTolerance=.3)
            records=[]
            for p in model.parts:
                if p['rhs_target_kg'] is not None:
                    mass=p['shape'].Volume()/1e9*7850
                    records.append({'part':p['id'],'mass_group':p['mass_group'],'volume_m3':p['shape'].Volume()/1e9,
                                    'steel_density_kg_m3':7850,'steel_mass_kg':mass,'target_kg':p['rhs_target_kg'],
                                    'difference_kg':mass-p['rhs_target_kg']})
            with (OUT/'rhs_steel_mass.csv').open('w') as f:
                w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
            validation['RHS_steel_total_kg']=sum(r['steel_mass_kg'] for r in records)
        print(key,validation['poses'][key],flush=True)
    if hashlib.sha256((ROOT/'base_machine_spec.json').read_bytes()).hexdigest()!=validation['input_sha256'] or hashlib.sha256((ROOT/'results/selected_poses.json').read_bytes()).hexdigest()!=validation['pose_source_sha256']:
        raise RuntimeError('Inputs changed during CAD export; rerun after the specification and pose file are frozen')
    (OUT/'validation.json').write_text(json.dumps(validation,indent=2))

if __name__=='__main__':main()
