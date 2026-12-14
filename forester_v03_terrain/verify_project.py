#!/usr/bin/env python3
"""Check release consistency without repeating the search or the CAD kernel.

The engineering audits are saved separately. This script ensures their input
hashes match the delivered files, verifies mesh topology, assigned masses,
Java bytecode target, and the distinction between numeric and CAD outcomes.
"""
from pathlib import Path
import json, math, hashlib, zipfile, struct

ROOT = Path(__file__).resolve().parent
def read(name): return json.loads((ROOT / name).read_text())
def sha(name): return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
def check(condition, message):
    if not condition:
        raise AssertionError(message)

base_hash = sha('base_machine_spec.json')
terrain_hash = sha('terrain_spec.json')
pose_hash = sha('results/selected_poses.json')
check(read('terrain_spec.json')['base_spec_sha256'] == base_hash, 'Base specification changed')
checked_stamps = []
for name in ['results/baseline_summary.json', 'results/mass_envelope.json',
             'results/numeric_checks.json', 'results/independent_terrain_review.json',
             'cad/validation.json', 'cad/selected_geometry_review.json']:
    data = read(name)
    check(data.get('base_spec_sha256', data.get('input_sha256')) == base_hash,
          'Base hash mismatch: ' + name)
    check(data['terrain_spec_sha256'] == terrain_hash, 'Terrain hash mismatch: ' + name)
    if 'pose_source_sha256' in data:
        check(data['pose_source_sha256'] == pose_hash, 'Pose hash mismatch: ' + name)
    checked_stamps.append(name)

audit = read('results/independent_terrain_review.json')
check(audit['numerical_equations_agree'], 'Independent numerical audit did not pass')
for name, expected in audit['input_files_sha256'].items():
    check(sha(name) == expected, 'Independent audit refers to another file: ' + name)
contact = read('results/independent_contact_review.json')
check(contact['normal_and_hull_checks_passed'], 'Independent contact audit did not pass')
check(contact['production_source_sha256'] == sha('analysis/src/ContactFoundation.java'),
      'Contact source differs from the independent audit')
check(read('results/numeric_checks.json')['checks_pass'], 'Equation consistency checks did not pass')
joint = read('results/selected_joint_demands.json')
check(joint['source_sha256'] == sha(joint['source_file']), 'Joint summary refers to another path snapshot')

baseline = read('results/baseline_summary.json')
check(len(baseline['cases']) == 13, 'Incomplete slope set')
mass = read('results/mass_envelope.json')
check(len(mass['samples']) == 92 and len(mass['heights']) == 4, 'Incomplete mass scan')
check(not mass['cad_collision_validation_included'], 'Mass scan must not claim CAD coverage')
check(not mass['ground_release_validated'], 'Slope ground release must remain unvalidated')
for h in mass['heights']:
    check(h['passes_at_scan_ceiling'] and h['limit_is_lower_bound'],
          'Mass range reached a boundary; update release interpretation')

poses = read('results/selected_poses.json')['poses']
check(len(poses) == 78, 'Incomplete selected coordinate snapshots')
max_mass_error = max_cg_error = 0.0
for pose in poses:
    points = pose['mass_points']
    total = sum(x['mass_kg'] for x in points)
    max_mass_error = max(max_mass_error, abs(total - 20000.0))
    center = [sum(x['mass_kg'] * x['center_m'][i] for x in points) / total for i in range(3)]
    max_cg_error = max(max_cg_error, max(abs(a-b) for a,b in zip(center,pose['robot_cg_m'])))
    check(pose['ground_release_validated'] is False, 'Unexpected validated release claim')
check(max_mass_error < 1e-8 and max_cg_error < 1e-10, 'Assigned mass points are inconsistent')

geometry = read('cad/validation.json')
review = read('cad/selected_geometry_review.json')
mesh_counts = {}
for key, info in geometry['poses'].items():
    check(info['valid'], 'Invalid exported BREP in ' + key)
    mesh = read('cad/mesh_' + key + '.json')
    check(mesh['input_sha256'] == base_hash and mesh['pose_source_sha256'] == pose_hash,
          'Mesh provenance mismatch: ' + key)
    vertices = triangles = 0
    for part in mesh['parts']:
        vs, fs = part['vertices'], part['triangles']
        check(all(len(v) == 3 and all(math.isfinite(c) for c in v) for v in vs),
              'Invalid mesh coordinate: ' + part['id'])
        check(all(len(f) == 3 and all(isinstance(i,int) and 0 <= i < len(vs) for i in f) for f in fs),
              'Invalid mesh topology: ' + part['id'])
        vertices += len(vs); triangles += len(fs)
    check(triangles == info['triangles'], 'Triangle count mismatch: ' + key)
    check((ROOT / ('cad/pose_' + key + '.step')).stat().st_size > 1000,
          'Missing STEP: ' + key)
    mesh_counts[key] = {'vertices': vertices, 'triangles': triangles}
expected_clear = {f'X_+{s}__{phase}' for s in [0,3,5] for phase in ['capture','placement']}
check(set(review['selected_poses']) == expected_clear | {'X_+10__capture'}, 'Unexpected CAD pose coverage')
for key in expected_clear:
    check(review['selected_poses'][key]['selected_overlap_count'] == 0, 'Expected clear selection changed: ' + key)
rejected = review['selected_poses']['X_+10__capture']
check(rejected['selected_overlap_count'] == 2, 'Rejected pose no longer matches report')
check(all(x['part_2'] == 'sensor_head_shell' for x in rejected['arm_vs_body_overlaps']),
      'Wrong reported collision pair')

jar_path = ROOT / 'analysis/target/forester-terrain-0.3.0.jar'
class_versions = {}
with zipfile.ZipFile(jar_path) as jar:
    check('Main-Class: TerrainAnalysis' in jar.read('META-INF/MANIFEST.MF').decode(), 'Wrong JAR entry point')
    for name in jar.namelist():
        if name.endswith('.class'):
            data = jar.read(name)
            check(data[:4] == b'\xca\xfe\xba\xbe', 'Invalid class header')
            major = struct.unpack('>H', data[6:8])[0]
            check(major == 61, 'Not Java 17 bytecode: ' + name)
            class_versions[name] = major
check(class_versions, 'JAR contains no class files')

pdf_name = 'report/forester_10m_v03_terrain_report.pdf'
check((ROOT / pdf_name).exists(), 'Missing final report')
pdf_review = read('report/report_validation.json')
check(pdf_review['report_sha256'] == sha(pdf_name), 'Report changed after visual review')
for name, expected in {**pdf_review['inputs_sha256'], **pdf_review['figures_sha256']}.items():
    check(sha(name) == expected, 'Report refers to another input or figure: ' + name)
result = {
    'all_release_checks_passed': True,
    'base_spec_sha256': base_hash,
    'terrain_spec_sha256': terrain_hash,
    'selected_poses_sha256': pose_hash,
    'checked_input_stamps': checked_stamps,
    'baseline_cases': len(baseline['cases']),
    'mass_samples': len(mass['samples']),
    'mass_coordinate_snapshots': len(poses),
    'maximum_mass_error_kg': max_mass_error,
    'maximum_cg_error_m': max_cg_error,
    'CAD_meshes': mesh_counts,
    'CAD_clear_selected_poses': sorted(expected_clear),
    'CAD_rejected_selected_poses': ['X_+10__capture'],
    'jar_sha256': hashlib.sha256(jar_path.read_bytes()).hexdigest(),
    'jar_class_count': len(class_versions),
    'jar_class_major_version': 61,
    'report_sha256': sha(pdf_name),
    'report_reviewed_page_count': pdf_review['pages'],
    'scope': 'Delivered-file consistency. Existing independent mathematical and selected CAD audits retained; no new physical certification or continuous-motion claim.'
}
(ROOT / 'verification_summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
