#!/usr/bin/env python3
"""Disambiguate transmitted gripper load from the normal jaw-clamping force.

This is a sizing note under the assigned Coulomb coefficient and the existing
equal axial sharing + opposing feed-force model. It does not add a new rated
actuator or change the frozen machine specification.
"""
from pathlib import Path
import json, math, hashlib

ROOT = Path(__file__).resolve().parents[1]
spec_path = ROOT / 'base_machine_spec.json'
spec = json.loads(spec_path.read_text())
b = spec['screening']
g = spec['g']
kd = b['payload_factor']
mu = b['grip_friction_coefficient_assumed']
feed = b['feed_force']
baseline_mass = math.pi / 4 * .25**2 * 20 * .50 * 1000 * 1.30

def requirement(mass):
    axial = feed + kd * mass * g / 2
    return {
        'tree_mass_kg': mass,
        'largest_axial_force_on_one_grip_N': axial,
        'minimum_total_jaw_normal_force_N': axial / mu,
        'meaning': 'Sum of normal contact forces entering a Coulomb friction limit; not force in each individual jaw.'
    }

clamp_cap_hypothesis = 60000.0
ceiling = 2 * (mu * clamp_cap_hypothesis - feed) / (kd * g)
result = {
    'base_spec_sha256': hashlib.sha256(spec_path.read_bytes()).hexdigest(),
    'model': 'Vertical captured trunk, equal axial gravity sharing between two grips, opposing internal feed force.',
    'formula': 'N_clamp_min = (F_feed + k_d*m*g/2)/mu_grip',
    'grip_transmitted_resultant_load_budget_N': b['grip_force_budget'],
    'rated_jaw_normal_force_in_base_spec_N': None,
    'assumed_mu_grip': mu,
    'feed_force_N': feed,
    'payload_force_factor': kd,
    'cases': [requirement(m) for m in [baseline_mass, 800.0, 1000.0]],
    'conditional_alternative_interpretation': {
        'hypothetical_jaw_normal_force_limit_N': clamp_cap_hypothesis,
        'tree_mass_ceiling_with_16kN_feed_kg': ceiling,
        'applied_in_terrain_optimization': False,
        'note': 'If 60 kN is chosen as the jaw-normal actuator limit, instead of the current transmitted-load budget, this additional constraint must be imposed and would reject the combined 800 kg + 16 kN feed case.'
    },
    'limitations': [
        'No clamp actuator has been selected or rated.',
        'The assumed friction coefficient is not measured for these rollers, bark, moisture and damage conditions.',
        'This friction estimate does not establish jaw, bearing or tree-tissue strength.',
        'The machine mass and posture are unchanged.'
    ]
}
(ROOT / 'results/gripper_clamp_requirement.json').write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(result, ensure_ascii=False, indent=2))
