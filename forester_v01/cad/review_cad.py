#!/usr/bin/env python3
"""Selected exact-BREP collision checks and RHS steel mass reconciliation.
This is deliberately not a comprehensive interference or clearance validation.
"""
import json,csv,math
import numpy as np
from build_cad import build,OUT,SPEC

records=[];collisions={}
for angle in [0,45,90]:
    model,poses=build(angle)
    stems=[p for p in model.parts if p['id'].startswith('tree_stem')]
    # Check trunk vs robot, except intentional cutters and closed grasp contacts.
    contacts=[]
    for p in model.parts:
        if p['mass_group']=='tree' or p['id'].startswith(('L_grip','R_grip','L_feed','R_feed')) or p['id'] in ['saw_disc'] or p['id'].startswith('saw_tooth'):continue
        vol=0
        for s in stems:
            b1=p['shape'].BoundingBox();b2=s['shape'].BoundingBox()
            if b1.xmax<b2.xmin or b2.xmax<b1.xmin or b1.ymax<b2.ymin or b2.ymax<b1.ymin or b1.zmax<b2.zmin or b2.zmax<b1.zmin:continue
            vol+=p['shape'].intersect(s['shape']).Volume()/1e9
        if vol>1e-8:contacts.append({'robot_part':p['id'],'overlap_m3':vol})
    pairs=[]
    cutters=[p for p in model.parts if p['id'] in ['saw_disc','saw_guard_rear','saw_motor'] or p['id'].startswith('saw_tooth')]
    obs=[p for p in model.parts if p['mass_group'] in ['feet','shins','thighs','outriggers']]
    for a in cutters:
        for b in obs:
            ba=a['shape'].BoundingBox();bb=b['shape'].BoundingBox()
            if ba.xmax<bb.xmin or bb.xmax<ba.xmin or ba.ymax<bb.ymin or bb.ymax<ba.ymin or ba.zmax<bb.zmin or bb.zmax<ba.zmin:continue
            vol=a['shape'].intersect(b['shape']).Volume()/1e9
            if vol>1e-8:pairs.append({'part_1':a['id'],'part_2':b['id'],'overlap_m3':vol})
    collisions[str(angle)]={'unintended_trunk_overlaps':contacts,'saw_vs_legs_supports_overlaps':pairs}
    if angle==0:
        for p in model.parts:
            if 'RHS' in p['id']:
                mass=p['shape'].Volume()/1e9*7850
                pid=p['id'];target=1225 if ('shin' in pid or 'thigh' in pid) else 490 if 'upper' in pid else 420 if 'fore' in pid else 250 if ('rail' in pid or 'outrigger' in pid) else 150 if 'cross' in pid else 100
                records.append({'part':p['id'],'group':p['mass_group'],'volume_m3':p['shape'].Volume()/1e9,'steel_density_kg_m3':7850,'actual_RHS_mass_kg':mass,'target_RHS_mass_kg':target,'difference_kg':mass-target})

with (OUT/'rhs_steel_mass.csv').open('w') as f:
    writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
summary={}
for r in records:summary[r['group']]=summary.get(r['group'],0)+r['actual_RHS_mass_kg']
summary['total_RHS_kg']=sum(r['actual_RHS_mass_kg'] for r in records)
report={'scope':'Only RHS material masses and selected static pose BREP collisions. Equipment envelopes are assigned mass. Manufacturing fit, closed-jaw mechanism, cutter sweep, moving hoses and full-body self-collisions are not validated.',
        'RHS_steel_masses_kg':summary,'selected_collisions':collisions,
        'target_RHS_budgets_kg':{'shins':2450,'thighs':2450,'torso':1050,'upper_each':490,'fore_each':420,'outriggers_total':1000},
        'grip_note':'Baseline rollers are tangent to the schematic tree at each grip. Knife radial clearance6mm. Closing jaws are separate envelopes; actual actuation and opening trajectory unresolved.'}
(OUT/'selected_geometry_review.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
