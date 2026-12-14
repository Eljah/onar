#!/usr/bin/env python3
"""Selected static-pose exact BREP checks; this is not a swept-volume proof.

Intentional attachments within an assembly are excluded from interference
checks. Tree/rollers and tree/saw teeth are intended contacts. Separate rows
report the selection and exclusions so zero findings cannot be read as proof
of all-part clearance. Ground check uses the actual shape extremum.
"""
import json, argparse, hashlib
import numpy as np
from build_selected_geometry import build,OUT,ROOT,exact_bounds

def overlap(a,b):
    ba,bb=exact_bounds(a['shape']),exact_bounds(b['shape'])
    if np.any(ba[1]<bb[0]-1e-8) or np.any(bb[1]<ba[0]-1e-8):return 0.
    return a['shape'].intersect(b['shape']).Volume()/1e9

def row(a,b,vol):return {'part_1':a['id'],'part_2':b['id'],'overlap_m3':vol}

def review(key):
    m=build(key);ps=m.parts
    report={'unintended_trunk_overlaps':[],'saw_vs_legs_overlaps':[],
            'arm_vs_body_overlaps':[],'left_vs_right_arm_overlaps':[],'robot_ground_penetrations':[],
            'tree_min_z_m':None,'tested_pairs':{}}
    stem=[p for p in ps if p['id'].startswith('tree_stem')]
    robot=[p for p in ps if p['mass_group']!='tree']
    nr=0
    for p in robot:
        if p['kind']=='cutter' or '_feed_roller_' in p['id']:continue
        for s in stem:
            nr+=1;vv=overlap(p,s)
            if vv>1e-8:report['unintended_trunk_overlaps'].append(row(p,s,vv))
    report['tested_pairs']['trunk_vs_robot']=nr
    cutters=[p for p in ps if '_saw_' in p['id'] and not any(x in p['id'] for x in ['carriage','calf_mount','pivot'])]
    legs=[p for p in ps if (p['id'].startswith(('R_','L_')) and any(x in p['id'] for x in ['foot_','ankle_','shin_','calf_','knee_','thigh_','hip_'])) and '_saw_' not in p['id']]
    nr=0
    for a in cutters:
        for b in legs:
            nr+=1;vv=overlap(a,b)
            if vv>1e-8:report['saw_vs_legs_overlaps'].append(row(a,b,vv))
    report['tested_pairs']['saw_vs_legs']=nr
    arm_token=['upper_RHS','fore_RHS','upper_guard','fore_guard','elbow_','wrist_','grip_','feed_']
    arms=[p for p in ps if p['id'].startswith(('R_','L_')) and any(x in p['id'] for x in arm_token)]
    torso=[p for p in robot if not p['id'].startswith(('R_','L_'))]+legs
    nr=0
    for a in arms:
        for b in torso:
            nr+=1;vv=overlap(a,b)
            if vv>1e-8:report['arm_vs_body_overlaps'].append(row(a,b,vv))
    report['tested_pairs']['arm_vs_body']=nr
    nr=0
    for a in [p for p in arms if p['id'].startswith('L_')]:
        for b in [p for p in arms if p['id'].startswith('R_')]:
            nr+=1;vv=overlap(a,b)
            if vv>1e-8:report['left_vs_right_arm_overlaps'].append(row(a,b,vv))
    report['tested_pairs']['left_vs_right_arm']=nr
    for a in robot:
        low=float(exact_bounds(a['shape'])[0,2])
        if low< -1e-5:report['robot_ground_penetrations'].append({'part':a['id'],'min_z_m':low})
    if stem:
        report['tree_min_z_m']=min(float(exact_bounds(p['shape'])[0,2]) for p in ps if p['mass_group']=='tree')
    tools=[p for p in robot if '_grip_' in p['id'] or '_feed_' in p['id']]
    report['gripper_min_z_m']=min(float(exact_bounds(p['shape'])[0,2]) for p in tools)
    report['selected_overlap_count']=sum(len(report[k]) for k in ['unintended_trunk_overlaps','saw_vs_legs_overlaps','arm_vs_body_overlaps','left_vs_right_arm_overlaps','robot_ground_penetrations'])
    print(key,'selected overlaps',report['selected_overlap_count'],flush=True)
    return report

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--keys',nargs='*');args=ap.parse_args()
    keys=args.keys or [p['key'] for p in json.loads((ROOT/'results/selected_poses.json').read_text())['poses']]
    r={'terrain_spec_sha256':hashlib.sha256((ROOT/'terrain_spec.json').read_bytes()).hexdigest(), 'input_sha256':hashlib.sha256((ROOT/'base_machine_spec.json').read_bytes()).hexdigest(),
       'pose_source_sha256':hashlib.sha256((ROOT/'results/selected_poses.json').read_bytes()).hexdigest(),
       'scope':'Selected exact-BREP intersections at listed poses only; not all pairs or full continuous motion. Same-assembly attachments, saw carriage into calf mount, tree contact with feed rollers and saw teeth are excluded.',
       'not_validated':['saw deployment sweep','joint range and hose sweep','full self-collision matrix','closed jaw actuation','cutting process and directional felling','deformable soil and crown'],
       'selected_poses':{k:review(k) for k in keys}}
    if hashlib.sha256((ROOT/'base_machine_spec.json').read_bytes()).hexdigest()!=r['input_sha256'] or hashlib.sha256((ROOT/'results/selected_poses.json').read_bytes()).hexdigest()!=r['pose_source_sha256']:
        raise RuntimeError('Inputs changed during selected geometry review; rerun')
    (OUT/'selected_geometry_review.json').write_text(json.dumps(r,indent=2))
    print(json.dumps({k:v['selected_overlap_count'] for k,v in r['selected_poses'].items()}))

if __name__=='__main__':main()
