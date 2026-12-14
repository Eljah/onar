"""Independently reconstruct baseline terrain equilibrium and reported extrema.

Reads the production JSON only, never edits the production analysis.  Normal
pressure is reintegrated with contact_quadrature.py, which uses x intervals
instead of clipped-polygon moments.  Full-machine wrench is rebuilt from mass,
centres of mass, gravity, payload and the external cut reaction.  Selected CAD
pose mass points independently check the reported machine mass and CG.
"""
from pathlib import Path
import hashlib
import json
import math
import numpy as np
from contact_quadrature import integrate_support

ROOT=Path(__file__).resolve().parents[1]
read=lambda name:json.loads((ROOT/name).read_text(encoding='utf-8'))
spec=read('base_machine_spec.json')
terrain=read('terrain_spec.json')
summary=read('results/baseline_summary.json')
traces=read('results/selected_trajectories.json')
cad=read('results/selected_poses.json')
candidates=read('results/search_candidates.json')
terrain_hash=hashlib.sha256((ROOT/'terrain_spec.json').read_bytes()).hexdigest()
base_hash=hashlib.sha256((ROOT/'base_machine_spec.json').read_bytes()).hexdigest()
assert summary['terrain_spec_sha256']==terrain_hash==cad['terrain_spec_sha256']
assert summary['base_spec_sha256']==base_hash==cad['base_spec_sha256']
g0=spec['g']
payload_factor=spec['screening']['payload_factor']
case_map={c['scenario_id']:c for c in summary['cases']}
cad_map={(p['scenario_id'],p['phase_key']):p for p in cad['poses']}
maxima={k:0.0 for k in ['machine_mass_kg','machine_cg_m','limb_length_m','normal_force_N',
    'normal_first_moment_Nm','ground_force_N','ground_moment_Nm','contact_peak_Pa',
    'contact_area_m2','hand_force_N','hand_moment_Nm','slope_capture_axis',
    'slope_capture_gravity_moment_Nm','feed_net_force_N','feed_net_moment_Nm',
    'selected_stability_ratio','reported_pressure_kPa','reported_arm_utilization',
    'reported_leg_utilization']}
def update(k,x):maxima[k]=max(maxima[k],float(x))
def gravity(case):
    a=math.radians(case['slope_deg'])
    g=np.array([0.,0.,-g0*math.cos(a)])
    g[0 if case['slope_axis']=='X' else 1]=g0*math.sin(a)
    return g

# Recompute selected-pose mass accounting and rigid link lengths.
for p in cad['poses']:
    masses=p['mass_points'];total=sum(m['mass_kg'] for m in masses)
    center=sum(m['mass_kg']*np.array(m['center_m']) for m in masses)/total
    update('machine_mass_kg',abs(total-p['robot_mass_kg']))
    update('machine_cg_m',np.linalg.norm(center-p['robot_cg_m']))
    for limb in p['legs']:
        hip=np.array(limb['hip_m']);knee=np.array(limb['knee_m']);ankle=np.array(limb['ankle_m'])
        update('limb_length_m',abs(np.linalg.norm(hip-knee)-spec['geometry']['leg_upper_length']))
        update('limb_length_m',abs(np.linalg.norm(knee-ankle)-spec['geometry']['leg_lower_length']))
    for limb in p['arms']:
        sh=np.array(limb['shoulder_m']);el=np.array(limb['elbow_m']);gr=np.array(limb['grip_m'])
        update('limb_length_m',abs(np.linalg.norm(sh-el)-spec['geometry']['arm_upper_length']))
        update('limb_length_m',abs(np.linalg.norm(el-gr)-spec['geometry']['arm_lower_length']))

rows_checked=0;contact_states=set();scenario_results=[]
for trace in traces:
    cid=trace['scenario_id'];case=case_map[cid];g=gravity(case)
    post=trace['posture'];s=post['foot_half_stagger_m']
    feet=[{'cx':s,'cy':-1.,'L':2.4,'W':1.1},{'cx':-s,'cy':1.,'L':2.4,'W':1.1}]
    grip_stations=cad_map[(cid,'capture')]['tree']['grip_s_m']
    pressure_max=0.;arm_max=0.;leg_max=0.;checked=0
    for pose in trace['poses']:
        load_rows=pose['load_cases']
        for row in load_rows:
            rows_checked+=1
            weight_robot=row['robot_mass_kg']*g
            weight_tree=row['tree_mass_kg']*payload_factor*row['hand_load_fraction']*g
            extra=np.array(row['external_force_N'])
            robot_cg=np.array(row['robot_cg_m']);tree_cg=np.array(row['tree_cg_m'])
            cut_point=np.array(terrain['slopes']['initial_butt_m'])
            force=weight_robot+weight_tree+extra
            moment=np.cross(robot_cg,weight_robot)+np.cross(tree_cg,weight_tree)+np.cross(cut_point,extra)
            contact=row['contact'];contact_states.add(contact['solver_status'])
            assert contact['converged'] and contact['contact_model_valid']
            integ=integrate_support(feet,contact['pressure_coefficients_Pa'])
            update('normal_force_N',abs(integ['normal_N']+force[2]))
            update('normal_first_moment_Nm',max(abs(integ['first_moment_x_Nm']-moment[1]),abs(integ['first_moment_y_Nm']+moment[0])))
            update('contact_peak_Pa',abs(integ['peak_pressure_Pa']-1000*contact['peak_pressure_kPa']))
            update('contact_area_m2',abs(integ['contact_area_m2']-contact['active_area_m2']))
            foot_force=sum(np.array(f['reaction_N']) for f in contact['feet'])
            foot_moment=sum(np.cross(f['cop_m'],f['reaction_N']) for f in contact['feet'])
            update('ground_force_N',np.linalg.norm(foot_force+force))
            update('ground_moment_Nm',np.linalg.norm(foot_moment+moment))
            # Balance the held tree, including the equal/opposite axial feed pair.
            u=np.array(row['tree_axis']);butt=np.array(row['tree_butt_m'])
            hands=[butt+station*u for station in grip_stations]
            reactions=[np.array(a['reaction_on_tree_N']) for a in row['arms']]
            update('hand_force_N',np.linalg.norm(sum(reactions)+weight_tree))
            tree_moment=sum(np.cross(h-butt,r) for h,r in zip(hands,reactions))+np.cross(tree_cg-butt,weight_tree)
            update('hand_moment_Nm',np.linalg.norm(tree_moment))
            if row['key']=='capture':
                update('slope_capture_axis',np.linalg.norm(u+g/g0))
                update('slope_capture_gravity_moment_Nm',np.linalg.norm(np.cross(tree_cg,weight_tree)-np.cross(butt,weight_tree)))
            # Independently rebuild the edge moment ratio for available CAD snapshots.
            cp=cad_map.get((cid,row['key']))
            if cp is not None:
                forces=[(np.array(m['center_m']),m['mass_kg']*g) for m in cp['mass_points']]
                if row['hand_load_fraction']>0:forces.append((tree_cg,weight_tree))
                if np.linalg.norm(extra)>0:forces.append((cut_point,extra))
                h=contact['hull_xy_m'];ratios=[]
                for a,b in zip(h,h[1:]+h[:1]):
                    aa=np.array([*a,0.]);edge=np.array([b[0]-a[0],b[1]-a[1],0.]);edge/=np.linalg.norm(edge)
                    moments=[float(np.dot(np.cross(pos-aa,f),edge)) for pos,f in forces]
                    over=sum(max(0.,m) for m in moments);rest=-sum(min(0.,m) for m in moments)
                    ratios.append(rest/over if over>1e-10 else math.inf)
                update('selected_stability_ratio',abs(min(ratios)-row['stability']['minimum_ratio']))
            if not row['ideal_unload_only']:
                pressure_max=max(pressure_max,contact['peak_pressure_kPa'])
                arm_max=max(arm_max,row['max_arm_utilization']);leg_max=max(leg_max,row['max_leg_utilization']);checked+=1
        # Opposite feed cases at equal CG must have identical global force/pressure.
        for cg in (0,1):
            a=next((r for r in load_rows if r['load_case']==f'cg_{cg}_feed_-1'),None)
            b=next((r for r in load_rows if r['load_case']==f'cg_{cg}_feed_1'),None)
            if a is not None and b is not None:
                delta=[np.array(y['reaction_on_tree_N'])-x['reaction_on_tree_N'] for x,y in zip(a['arms'],b['arms'])]
                hands=[np.array(a['tree_butt_m'])+station*np.array(a['tree_axis']) for station in grip_stations]
                update('feed_net_force_N',np.linalg.norm(sum(delta)))
                update('feed_net_moment_Nm',np.linalg.norm(sum(np.cross(h,d) for h,d in zip(hands,delta))))
                assert abs(a['contact']['peak_pressure_kPa']-b['contact']['peak_pressure_kPa'])<1e-10
    selected=case['best']
    update('reported_pressure_kPa',abs(pressure_max-selected['max_peak_pressure_kPa']))
    update('reported_arm_utilization',abs(arm_max-selected['max_arm_utilization']))
    update('reported_leg_utilization',abs(leg_max-selected['max_leg_utilization']))
    assert checked==selected['evaluated_load_cases']
    coarse=[r for r in candidates if r['scenario_id']==cid and r['other_constraints_pass']]
    coarse_best=min(r['max_peak_pressure_kPa'] for r in coarse)
    selected_candidate=next(r for r in coarse if r['posture_id']==selected['posture_id'])
    assert selected['full_trajectory'] and selected['complete_evaluation']
    assert selected_candidate['max_peak_pressure_kPa']<=selected['max_peak_pressure_kPa']+1e-8
    scenario_results.append({'scenario_id':cid,'held_load_cases_rechecked':checked,
        'selected_posture_id':selected['posture_id'],'selected_full_pressure_kPa':pressure_max,
        'minimum_coarse_pressure_kPa':coarse_best,
        'selected_pressure_above_coarse_minimum_kPa':pressure_max-coarse_best,
        'numerical_constraints_pass':selected['other_constraints_pass'] and pressure_max<=80,
        'CAD_pass_not_inferred':True})

assert maxima['machine_mass_kg']<1e-8 and maxima['machine_cg_m']<1e-12
assert maxima['limb_length_m']<1e-9
assert maxima['normal_force_N']<1e-3 and maxima['normal_first_moment_Nm']<1e-3
assert maxima['ground_force_N']<1e-3 and maxima['ground_moment_Nm']<1e-3
assert maxima['contact_peak_Pa']<1e-5 and maxima['contact_area_m2']<1e-9
assert maxima['hand_force_N']<1e-6 and maxima['hand_moment_Nm']<1e-5
assert maxima['slope_capture_axis']<1e-10 and maxima['slope_capture_gravity_moment_Nm']<1e-5
assert maxima['feed_net_force_N']<1e-7 and maxima['feed_net_moment_Nm']<1e-6
assert maxima['selected_stability_ratio']<1e-9
assert maxima['reported_pressure_kPa']<1e-9
result={
    'base_spec_sha256':base_hash,'terrain_spec_sha256':terrain_hash,
    'input_files_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in [
        'results/baseline_summary.json','results/selected_trajectories.json','results/selected_poses.json','results/search_candidates.json']},
    'scenario_count':len(traces),'all_load_cases_rechecked_including_ideal_unload':rows_checked,
    'selected_CAD_geometry_snapshots_mass_accounting_checked':len(cad['poses']),
    'contact_states_encountered':sorted(contact_states),'max_residuals':maxima,
    'numerical_equations_agree':True,
    'optimization_review':'Reported selected extrema match full sampled paths. Coarse grid minima and selected full values are recorded separately; no global or continuous optimum is claimed.',
    'CAD_review_scope':'This audit verifies coordinate/mass accounting. Actual intersections require the separate CAD selected_geometry_review.json.',
    'ground_release_validated':False,'scenarios':scenario_results,
}
target=ROOT/'results/independent_terrain_review.json'
target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('scenarios','input_files_sha256')},ensure_ascii=False,indent=2))
