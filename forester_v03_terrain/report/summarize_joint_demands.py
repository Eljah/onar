#!/usr/bin/env python3
"""Summarize the already calculated full baseline paths; no new simulation."""
from pathlib import Path
import json, hashlib

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'results/selected_trajectories.json'
paths = json.loads(source.read_text())
spec = json.loads((ROOT / 'base_machine_spec.json').read_text())
budget = spec['screening']
fields = {
    'arms': ['shoulder_moment_Nm', 'elbow_moment_Nm', 'wrist_moment_Nm',
             'reaction_norm_N', 'minimum_clamp_normal_for_mu_N'],
    'legs': ['hip_moment_Nm', 'knee_moment_Nm', 'ankle_moment_Nm']
}
cases = []
for path in paths:
    maxima = {}
    for pose in path['poses']:
        if pose['ideal_unload_only']:
            continue
        for load in pose['load_cases']:
            for group, names in fields.items():
                for part in load[group]:
                    for name in names:
                        old = maxima.get(name, {}).get('value', float('-inf'))
                        if part[name] > old:
                            maxima[name] = {'value': part[name], 'side': part['side'],
                                            'pose': pose['key'], 'load_case': load['load_case']}
    cases.append({'scenario_id': path['scenario_id'], 'maxima': maxima})
result = {
    'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'source_file': 'results/selected_trajectories.json',
    'scope': 'Extrema of saved selected full sampled paths; ideal unloaded illustration excluded.',
    'moment_budgets_Nm': {joint: budget[joint + '_moment_budget']
                          for joint in ['shoulder', 'elbow', 'wrist', 'hip', 'knee', 'ankle']},
    'transmitted_grip_resultant_budget_N': budget['grip_force_budget'],
    'normal_clamp_actuator_limit_N': None,
    'cases': cases
}
(ROOT / 'results/selected_joint_demands.json').write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + '\n')
for case in cases:
    if case['scenario_id'] in ['X_+0', 'X_+3', 'X_+5']:
        print(case['scenario_id'], {k: round(v['value'] / 1000, 3) for k, v in case['maxima'].items()})
