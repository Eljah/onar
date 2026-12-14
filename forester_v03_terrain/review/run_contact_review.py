"""Run an independent contact audit against the isolated Java review harness."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import numpy as np
from scipy.spatial import ConvexHull

from contact_quadrature import integrate_support, tangential_balance

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent

cases=[]
known_coefficients=[
    [40000.,0.,0.],
    [38000.,22000.,-5000.],
    [20000.,45000.,32000.],
    [-15000.,60000.,-40000.],
    [-50000.,0.,80000.],
    [-40000.,-75000.,25000.],
]
for s in [-.6,-.3,0.,.3,.6]:
    feet=[{'cx':s,'cy':-1.,'L':2.4,'W':1.1},{'cx':-s,'cy':1.,'L':2.4,'W':1.1}]
    for coeff in known_coefficients:
        expected=integrate_support(feet,coeff)
        assert expected['normal_N']>0
        cases.append({'stagger':s,'feet':feet,'known_coefficients':coeff,'expected':expected,
                      'tangent_target':[25000.,-12000.,30000.]})
lines=[]
for case in cases:
    e=case['expected']
    values=[case['stagger'],e['normal_N'],*e['cop_m'],*case['tangent_target']]
    lines.append(' '.join(format(v,'.17g') for v in values))
run=subprocess.run(['java','-cp',str(HERE/'classes'),'ContactAudit'],input='\n'.join(lines)+'\n',
                   text=True,capture_output=True,check=True)
outputs=[json.loads(line) for line in run.stdout.splitlines() if line.strip()]
assert len(outputs)==len(cases)
details=[]
for case,got in zip(cases,outputs):
    assert got['converged'],got['status']
    e=case['expected']
    # Integrate the solved field via independent one-dimensional intervals.
    actual=integrate_support(case['feet'],got['coefficients'])
    coeff_err=float(np.max(np.abs(np.asarray(got['coefficients'])-case['known_coefficients'])))
    force_err=abs(actual['normal_N']-e['normal_N'])
    moment_err=max(abs(actual['first_moment_x_Nm']-e['first_moment_x_Nm']),
                   abs(actual['first_moment_y_Nm']-e['first_moment_y_Nm']))
    pressure_err=abs(got['peak_Pa']-actual['peak_pressure_Pa'])
    area_err=abs(got['area_m2']-actual['contact_area_m2'])
    foot_force_err=max(abs(g['normal_N']-a['normal_N']) for g,a in zip(got['feet'],actual['feet']))
    # Check hull independently against scipy/qhull on all eight original corners.
    points=np.array([[f['cx']+dx*f['L']/2,f['cy']+dy*f['W']/2]
                     for f in case['feet'] for dx in (-1,1) for dy in (-1,1)])
    hull=ConvexHull(points)
    independent_vertices=sorted(tuple(v) for v in points[hull.vertices])
    java_vertices=sorted(tuple(v) for v in got['hull'])
    assert independent_vertices==java_vertices
    tangent=None
    if got['tangent_valid']:
        tangent=tangential_balance([f['cop_m'] for f in got['feet']],
                                  [f['normal_N'] for f in got['feet']],got['tangent_forces'],
                                  case['tangent_target'][:2],case['tangent_target'][2],.45)
        assert tangent['force_residual_N']<1e-7
        assert tangent['yaw_residual_Nm']<1e-7
        assert abs(max(tangent['mu_required_per_foot'])-got['tangent_mu'])<1e-10
        assert tangent['friction_ok']==got['tangent_within_mu']
    assert force_err<1e-3 and moment_err<1e-3
    assert pressure_err<1e-6 and area_err<1e-9 and foot_force_err<1e-4
    assert coeff_err<.05
    details.append({'half_stagger_m':case['stagger'],'known_coefficients':case['known_coefficients'],
                    'status':got['status'],'coefficient_max_error_Pa_or_Pa_per_m':coeff_err,
                    'force_error_N':force_err,'first_moment_max_error_Nm':moment_err,
                    'peak_pressure_error_Pa':pressure_err,'contact_area_error_m2':area_err,
                    'foot_normal_max_error_N':foot_force_err,'hull_vertices_match':True,
                    'tangential':tangent,'tangential_status_valid':got['tangent_valid']})
report={
    'production_source_sha256':hashlib.sha256((ROOT/'analysis/src/ContactFoundation.java').read_bytes()).hexdigest(),
    'method':'Known affine fields independently integrated by x intervals and 4-point Gauss quadrature; solved fields reintegrated. Hull checked with QHull. Traction force/yaw checked directly.',
    'cases_checked':len(details),
    'max_force_residual_N':max(r['force_error_N'] for r in details),
    'max_first_moment_residual_Nm':max(r['first_moment_max_error_Nm'] for r in details),
    'max_contact_area_difference_m2':max(r['contact_area_error_m2'] for r in details),
    'max_foot_normal_difference_N':max(r['foot_normal_max_error_N'] for r in details),
    'known_coefficients_recovered_max_error':max(r['coefficient_max_error_Pa_or_Pa_per_m'] for r in details),
    'normal_and_hull_checks_passed':True,
    'interpretation':'Numerical implementation agrees with the selected mathematical model. This does not validate soil response, load assumptions, gait or collision freedom.',
    'details':details,
}
target=ROOT/'results/independent_contact_review.json'
target.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='details'},ensure_ascii=False,indent=2))
