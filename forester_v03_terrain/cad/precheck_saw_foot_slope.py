#!/usr/bin/env python3
"""Isolated exact-geometry check of a specified saw/foot risk.

This is NOT an optimized full robot pose. Feet and active cutter surfaces use the
same packaging geometry as the v02 CAD. Ground is Z=0; on a positive X slope the
gravity-up vector is (-sin(alpha),0,cos(alpha)). Saw centre and normal follow the
vertical tree's cross-cut plane. All other machine parts are outside this check.
"""
from pathlib import Path
import json, csv, math
import numpy as np
import cadquery as cq
from build_selected_geometry import SPEC,ROOT,OUT,box,loft,cyl,orient,v,exact_bounds,norm,SCALE

def feet(stagger):
    parts=[]
    for side,sgn in [('right',-1),('left',1)]:
        cx=-sgn*stagger;cy=sgn
        parts.append((side+'_foot_sole',box([cx,cy,.07],[2.4,1.1,.14])))
        upper=loft([(.14,2.4,1.1),(.34,2.16,.96),(.40,1.56,.84)]).translate((cx*SCALE,cy*SCALE,0))
        parts.append((side+'_foot_upper',upper))
        for i,x in enumerate([-.88,-.54,.54,.88]):parts.append((side+f'_foot_rib_{i}',box([cx+x,cy,.36],[.09,.96,.05])))
    return [(name,shape,exact_bounds(shape)) for name,shape in parts]

def saw_parts(spec,angle):
    a=math.radians(angle);up=np.array([-math.sin(a),0,math.cos(a)])
    ex=np.array([1.,0,0]);advance=norm(ex-up*np.dot(ex,up))
    butt=np.array([SPEC['geometry']['tree_x'],0,SPEC['geometry']['cut_height']])
    R,r=spec['radius'],spec['hub_radius'];C=butt-(R+r)/2*advance
    local=[('disc',cyl([0,0,-.018],[0,0,.018],R-.025)),('hub',cyl([0,0,-.04],[0,0,.055],r)),
           ('motor',cyl([0,0,.045],[0,0,.37],r*.83))]
    n=32 if R>.7 else 24
    for j in range(n):
        phi=j*2*math.pi/n;p=[(R-.017)*math.cos(phi),(R-.017)*math.sin(phi),0]
        sh=box([0,0,0],[.034,.034,.045]).rotate((0,0,0),(0,0,1),math.degrees(phi)).translate(tuple(v(p).toTuple()))
        local.append((f'tooth_{j:02d}',sh))
    guard=cq.Workplane('XY').circle((R+.08)*SCALE).circle((R+.02)*SCALE).extrude(.14*SCALE).translate((0,0,.03*SCALE))
    guard=guard.cut(cq.Workplane('XY').box(3*SCALE,3*SCALE,SCALE).translate((1.5*SCALE,0,0))).val()
    local.append(('guard',guard))
    out=[]
    for name,shape in local:
        world=orient(shape,C,up);out.append((name,world,exact_bounds(world)))
    return out,C,up

def main():
    results=[]
    for angle in [0,3,5]:
        for spec in SPEC['saws']:
            cutters,C,up=saw_parts(spec,angle)
            for s in [-.6,-.3,0,.3,.6]:
                overlaps=[]
                foot_parts=feet(s)
                for an,a,ba in cutters:
                    for bn,b,bb in foot_parts:
                        if np.any(ba[1]<bb[0]) or np.any(bb[1]<ba[0]):continue
                        volume=a.intersect(b).Volume()/1e9
                        if volume>1e-9:overlaps.append({'saw_part':an,'foot_part':bn,'overlap_m3':volume})
                row={'slope_X_deg':angle,'stagger_m':s,'saw':spec['name'],'saw_center_m':C.tolist(),'saw_axis':up.tolist(),
                     'overlap_pairs':overlaps,'overlap_pair_count':len(overlaps),'sum_pair_overlap_m3':sum(r['overlap_m3'] for r in overlaps),
                     'selected_pair_collision':bool(overlaps)}
                results.append(row)
                print(angle,s,spec['name'],len(overlaps),flush=True)
    report={'scope':'Isolated saw/foot component intersections, not a full optimized robot pose or motion sweep.',
            'coordinates':'Ground plane Z=0; gravity-up=(-sin(slope),0,cos(slope)); tree remains gravity-vertical.',
            'cut_point_ground_coordinates_m':[SPEC['geometry']['tree_x'],0,SPEC['geometry']['cut_height']],
            'stagger_definition':'right centre X=+s,Y=-1; left centre X=-s,Y=+1',
            'volume_note':'Sum is a sum over part pairs, not the Boolean-union volume of all interferences.',
            'cases':results}
    (ROOT/'results/saw_foot_slope_precheck.json').write_text(json.dumps(report,indent=2))
    columns=['slope_X_deg','stagger_m','saw','overlap_pair_count','sum_pair_overlap_m3','selected_pair_collision']
    with (ROOT/'results/saw_foot_slope_precheck.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows({k:r[k] for k in columns} for r in results)

if __name__=='__main__':main()
