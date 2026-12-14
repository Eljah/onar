#!/usr/bin/env python3
"""Cross-check the delivered CAD, solver and viewer data. No structural certification."""
from pathlib import Path
import json, hashlib, math, re, subprocess, sys

ROOT=Path(__file__).resolve().parent
def read(p): return json.loads((ROOT/p).read_text())
def diff(a,b): return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
spec=read('design_spec.json')
sha=hashlib.sha256((ROOT/'design_spec.json').read_bytes()).hexdigest()
results=read('results/summary.json')
pose_doc=read('results/cad_poses.json')
cad=read('cad/validation.json')
review=read('cad/selected_geometry_review.json')
checks={}
checks['same_specification_sha256']=all(d.get('input_sha256')==sha for d in [results,pose_doc,cad])
checks['no_outriggers']=spec['outriggers'] is False and cad['outriggers'] is False
checks['solver_numerical_consistency']=results['numerical_checks']['numeric_checks_pass']
checks['cad_all_selected_solids_valid']=all(p['valid'] for p in cad['poses'].values())
checks['standing_height_10m']=abs(cad['poses']['neutral']['robot_bounds_m']['zmax']-10)<1e-7
checks['selected_brep_overlaps_zero']=all(p['selected_overlap_count']==0 for p in review['selected_poses'].values())
checks['cad_pose_keys_match']=set(cad['poses'])=={p['key'] for p in pose_doc['poses']}

link_errors=[];cg_errors=[];head_errors=[];triangle_count=0;vertex_count=0
all_meshes_ok=True;all_no_outrigger_parts=True
for p in pose_doc['poses']:
    mass=sum(m['mass_kg'] for m in p['mass_points'])
    center=[sum(m['mass_kg']*m['center_m'][i] for m in p['mass_points'])/mass for i in range(3)]
    cg_errors.append(diff(center,p['robot_cg_m']))
    assert abs(mass-20000)<1e-8, (p['key'],mass)
    for a in p['arms']:
        link_errors.extend([abs(diff(a['shoulder_m'],a['elbow_m'])-spec['geometry']['arm_upper_length']),abs(diff(a['elbow_m'],a['grip_m'])-spec['geometry']['arm_lower_length'])])
    for l in p['legs']:
        link_errors.extend([abs(diff(l['hip_m'],l['knee_m'])-spec['geometry']['leg_upper_length']),abs(diff(l['knee_m'],l['ankle_m'])-spec['geometry']['leg_lower_length'])])
    angle=math.radians(p['torso_pitch_deg']);off=spec['geometry']['neck_base_offset']
    hc=[p['hip_center_m'][0]+math.cos(angle)*off[0]+math.sin(angle)*off[2],p['hip_center_m'][1]+off[1],p['hip_center_m'][2]-math.sin(angle)*off[0]+math.cos(angle)*off[2]+spec['geometry']['head_center_above_neck']]
    mp=next(m['center_m'] for m in p['mass_points'] if m['id']=='sensor_head')
    head_errors.append(diff(hc,mp))
    mesh=read('cad/mesh_'+p['key']+'.json')
    for part in mesh['parts']:
        vs=part['vertices'];ts=part['triangles'];vertex_count+=len(vs);triangle_count+=len(ts)
        all_no_outrigger_parts &= 'outrigger' not in part['id'].lower()
        all_meshes_ok &= all(len(v)==3 and all(math.isfinite(x) for x in v) for v in vs)
        all_meshes_ok &= all(len(t)==3 and all(isinstance(i,int) and 0<=i<len(vs) for i in t) for t in ts)
checks['link_coordinates_consistent']=max(link_errors)<1e-8
checks['mass_centers_consistent']=max(cg_errors)<1e-10
checks['neck_and_head_mass_consistent']=max(head_errors)<1e-10
checks['mesh_indices_and_coordinates_valid']=all_meshes_ok
checks['no_outrigger_mesh_parts']=all_no_outrigger_parts

viewer=ROOT/'viewer/forester_10m_v02_viewer.html'
if viewer.exists():
    html=viewer.read_text()
    script=re.findall(r'<script>(.*?)</script>',html,re.S)[-1]
    temp=ROOT/'viewer/viewer_syntax_check.js';temp.write_text(script)
    node=subprocess.run(['node','--check',str(temp)],capture_output=True,text=True)
    checks['viewer_javascript_syntax']=node.returncode==0
    temp.unlink()
    match=re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S)
    embedded=json.loads(match.group(1))
    checks['viewer_matches_specification']=embedded['results']['input_sha256']==sha and embedded['spec']==spec
    checks['viewer_has_all_cad_poses']=set(embedded['meshes'])==set(cad['poses'])
    checks['viewer_has_static_table']=html.count('<tr><td>')>=len(results['tree_cases'])
    fallback_test=r"""
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const h=fs.readFileSync(process.argv[1],'utf8');
const payload=h.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const script=[...h.matchAll(/<script>([\s\S]*?)<\/script>/g)].at(-1)[1];
const data=JSON.parse(payload),els={};
function el(id){return els[id]||(els[id]={id,style:{},textContent:id==='data'?payload:'',innerHTML:'',checked:true,dataset:{},classList:{toggle(){}}});}
el('scene').getContext=()=>null;
const buttons=Object.keys(data.labels).map(key=>({dataset:{mode:key},classList:{toggle(){}}}));
const document={getElementById:el,querySelectorAll:()=>buttons,querySelector:()=>el('hint')},window={};
vm.runInNewContext(script,{document,window,devicePixelRatio:1,console,Error,Number,Math,JSON,Float32Array},{timeout:15000});
for(const key of Object.keys(data.labels)){
 window.foresterViewer.setMode(key);
 assert.equal(window.foresterViewer.getState().mode,key);
 assert(!el('stats').innerHTML.includes('NaN'));
 assert(el('fallback').src.startsWith('data:image/png;base64,'));
}
console.log(JSON.stringify({modes:Object.keys(data.labels).length,fallback_ok:true}));
"""
    fb=subprocess.run(['node','-e',fallback_test,str(viewer)],capture_output=True,text=True)
    checks['viewer_no_webgl_modes_execute']=fb.returncode==0
    if fb.returncode:print(fb.stderr,file=sys.stderr)
else:
    checks['viewer_exists']=False

record={'input_sha256':sha,'checks':checks,'all_pass':all(checks.values()),
        'max_link_error_m':max(link_errors),'max_mass_cg_error_m':max(cg_errors),'max_head_cg_error_m':max(head_errors),
        'mesh_triangles_total':triangle_count,'mesh_vertices_total':vertex_count,
        'scope':'Consistency of delivered inputs, solver outputs, selected CAD checks, viewer syntax and all 10 no-WebGL fallback modes in a DOM stub. Real browser graphics, manufacturing, gait, continuous collision and field operation are not validated.'}
(ROOT/'verification_summary.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(record,ensure_ascii=False,indent=2))
if not record['all_pass']:sys.exit(1)
