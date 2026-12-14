#!/usr/bin/env python3
"""Build an offline viewer from actual v02 CAD meshes and Java calculations."""
from pathlib import Path
import base64, json, hashlib

ROOT=Path(__file__).resolve().parents[1]
OUT=Path(__file__).resolve().parent
spec=json.loads((ROOT/'design_spec.json').read_text())
results=json.loads((ROOT/'results/summary.json').read_text())
poses=json.loads((ROOT/'results/cad_poses.json').read_text())
assert results['input_sha256']==poses['input_sha256']==hashlib.sha256((ROOT/'design_spec.json').read_bytes()).hexdigest()
labels={'neutral':'Полная стойка','capture':'Захват и рез','tilt45':'Наклон 45°','horizontal':'Горизонтальное дерево','crown_contact':'Касание кроной','placement':'Комель и крона на земле','release':'Передача веса','small_capture':'Малое дерево: захват','small_placement':'Малое дерево: укладка','felling':'Крупное дерево'}
mesh={}
for key in labels:
    mesh[key]=json.loads((ROOT/f'cad/mesh_{key}.json').read_text())
neutral=ROOT/'cad/forester_10m_isometric.png'
fallback='data:image/png;base64,'+base64.b64encode(neutral.read_bytes()).decode()
calculated=list(results['baseline_poses'])
all_results=json.loads((ROOT/'results/pose_sweep.json').read_text())
for key,original in [('small_capture','capture'),('small_placement','placement')]:
    selected=next((p for p in all_results if p['case_id']=='mari_30_lichen' and p['key']==original),None)
    if selected:
        cp=dict(selected); cp['key']=key; calculated.append(cp)
fallbacks={}
for key in labels:
    fp=ROOT/f'cad/pose_{key}.png'
    if fp.exists():
        fallbacks[key]='data:image/png;base64,'+base64.b64encode(fp.read_bytes()).decode()
data={'spec':spec,'results':results,'poses':poses['poses'],'meshes':mesh,'labels':labels,'calculated_poses':calculated,'fallbacks':fallbacks}

html=r'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FORESTER-10 · v0.2 · Без аутриггеров</title>
<style>
:root{--ink:#1b3540;--muted:#526b77;--paper:#eef3f4;--line:#d6e0e3;--green:#216650;--orange:#ba6a24}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:15px/1.5 system-ui,"Segoe UI",Arial,sans-serif}
header{display:flex;justify-content:space-between;gap:20px;background:#16313c;color:#fff;padding:24px 28px}header h1{font-size:26px;letter-spacing:2px;margin:0}header p{margin:3px 0 0;color:#b9d0d8}.badge{align-self:center;padding:7px 12px;border:1px solid #667d85;border-radius:20px;color:#f6d5a5;font-size:13px}
.layout{display:grid;grid-template-columns:minmax(500px,1fr) 350px;gap:18px;padding:20px 24px}.box{border:1px solid var(--line);border-radius:12px;background:#fff;overflow:hidden}
.toolbar{padding:12px;display:flex;gap:6px;flex-wrap:wrap;border-bottom:1px solid var(--line)}button,select{font:inherit;font-size:13px;padding:8px 11px;border:1px solid #cbd7dc;border-radius:7px;background:#fff;color:var(--ink);cursor:pointer}button:hover{background:#e8f0f2}button.active{background:#234d5c;color:#fff;border-color:#234d5c}.stage{height:600px;position:relative;background:#eaf0f2}canvas{width:100%;height:100%;display:block;touch-action:none;cursor:grab}#fallback{width:100%;height:100%;object-fit:contain;display:none}.caption{position:absolute;top:14px;left:16px;max-width:78%;background:#ffffffdf;border-radius:7px;padding:9px 12px;pointer-events:none;font-size:13px}.hint{position:absolute;bottom:12px;left:16px;background:#ffffffdf;padding:4px 9px;border-radius:5px;font-size:12px;color:var(--muted);pointer-events:none}.controls{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:11px 13px;font-size:13px}.panel{padding:21px}h2{margin:0 0 13px;font-size:20px}h3{font-size:16px;margin:12px 0 7px}.stat{display:flex;justify-content:space-between;align-items:baseline;gap:10px;padding:10px 0;border-bottom:1px solid #e4ebee}.stat span{font-size:13px;color:var(--muted)}.stat strong{text-align:right;font-size:18px}.note{font-size:12px;color:var(--muted)}.callout{margin:17px 0 12px;padding:12px 14px;background:#fff3e1;border-left:4px solid var(--orange);font-size:13px}.callout strong{display:block;margin-bottom:5px}.legend{display:flex;flex-wrap:wrap;gap:10px;font-size:12px}.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px}.below{margin:0 24px 20px;padding:23px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;vertical-align:top;padding:10px 9px;border-bottom:1px solid var(--line)}th{background:#eaf1f3;font-weight:600}.num{text-align:right}.ok{color:var(--green)}.fail{color:#9b393f}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:28px}.equation{padding:12px;background:#edf3f4;border-radius:6px;font:13px/1.7 ui-monospace,monospace}.sub{font-size:13px;color:var(--muted)}footer{padding:0 27px 25px;font-size:12px;color:var(--muted)}
@media(max-width:1020px){.layout{grid-template-columns:1fr}.stage{height:560px}.grid2{grid-template-columns:1fr}}@media(max-width:600px){header{padding:18px}.badge{display:none}.layout{padding:12px;grid-template-columns:1fr}.stage{height:440px}.below{margin:0 12px 15px;padding:16px}.panel{padding:18px}}
</style></head><body>
<header><div><h1>FORESTER-10</h1><p>Антропоморфная компоновка · две ножные пилы · опора на стопы</p></div><div class="badge">v0.2 · 14 декабря 2026</div></header>
<div class="layout"><section class="box"><div class="toolbar" id="modes">__BUTTONS__</div>
<div class="stage"><img id="fallback" src="__FALLBACK__" alt="Нейтральная стойка CAD v0.2"><canvas id="scene" aria-label="Трёхмерная CAD-модель"></canvas><div id="caption" class="caption">Полная стойка · 10 м</div><div class="hint">Мышь: вращение · Колёсико: масштаб · Размеры в метрах</div></div>
<div class="controls"><button id="close">Машина крупно</button><button id="fit">Всё дерево</button><button id="front">Спереди</button><button id="side">Сбоку</button><label><input id="crown" type="checkbox" checked>Крона</label><label><input id="com" type="checkbox" checked>Центры масс</label></div></section>
<aside class="box panel"><h2 id="title">Полная стойка</h2><div id="stats">__INITIAL__</div><div class="callout" id="status"><strong>Расчётная компоновка</strong>Массы и возможности приводов назначены как проектные бюджеты.</div><p class="note">Модель показывает отдельные рассчитанные позы. Переключение поз не является симуляцией непрерывного движения.</p><div class="legend"><span><i class="dot" style="background:#287bc0"></i>ЦМ машины</span><span><i class="dot" style="background:#b93453"></i>ЦМ поддерживаемой системы</span><span><i class="dot" style="background:#b28713"></i>ЦМ дерева</span></div></aside></div>
<section class="box below"><h2>Предварительная проверка деревьев</h2><p class="sub">Размеры региональных примеров — модельные средние древостоев [S1]. Массы рассчитаны отдельно. «Проходит» означает только перечисленные расчётные проверки; рабочая грузовая характеристика ещё не установлена.</p><div class="scroll"><table><thead><tr><th>Дерево, H / DBH</th><th class="num">Масса, кг</th><th class="num">Нижний–верхний сценарий, кг</th><th class="num">Плечо, кН·м</th><th>Оценка</th></tr></thead><tbody id="cases">__ROWS__</tbody></table></div><p class="note">DBH — диаметр на высоте 1,3 м. Для реза пока принято Dсреза=1,2 DBH. Условный массовый фильтр требует одновременно H≤22 м, DBH≤30 см и верхней массы≤800 кг; это не прямоугольный паспортный диапазон.</p></section>
<section class="box below grid2"><div><h2>Две руки и приседание</h2><p>Удерживаемое дерево поворачивается вбок перед корпусом. Положение таза и наклон торса изменяют развесовку. Руки удерживают дерево в двух сечениях, поэтому нагрузка на них различается.</p><div class="equation">R₂ = W · (sG − s₁) / (s₂ − s₁)<br>R₁ = W − R₂</div><p class="sub">В расчёте используется полный вектор момента каждого сустава. Внутренняя пара протяжки ±16 кН нагружает руки, но не добавляется как внешняя сила к целому роботу.</p></div><div><h2>Граница модели</h2><p>Укладка заканчивается идеализированным контактом комля и условно жёсткой кроны с грунтом. Реальные ветви прогибаются; передача веса, отпускание и последующее скатывание дерева требуют отдельной динамической модели.</p><p>В режиме крупного дерева его вес не включён в нагрузку машины. Показанная поза пилы не доказывает технологию направленной валки: форма резов, направление падения и реакции на ногу разрабатываются отдельно.</p><p class="sub">Ходьба, непрерывные столкновения, конструкционная прочность и реальные свойства грунта не подтверждены этой моделью.</p></div></section>
<footer>Самодостаточный файл, без сетевых зависимостей. Геометрия получена из CAD; массы — из общей параметрической спецификации. [S1] Демаков и соавт., Лесной вестник 29(6), 2025, табл.3, DOI10.18698/2542-1468-2025-6-21-39. Полные источники и расчёты включены в проект.</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
'use strict';
const DATA=JSON.parse(document.getElementById('data').textContent),S=DATA.spec,R=DATA.results,$=id=>document.getElementById(id);
const fmt=(v,d=1)=>v==null?'—':Number(v).toLocaleString('ru-RU',{minimumFractionDigits:d,maximumFractionDigits:d});
const poses=Object.fromEntries(DATA.poses.map(p=>[p.key,p]));
let mode='neutral',az=-.86,el=.28,scale=6.4,target=[.5,0,4.8],groups=[],lines=[],points=[];
const canvas=$('scene'),gl=canvas.getContext('webgl',{antialias:true,alpha:false,preserveDrawingBuffer:true});
const sub=(a,b)=>a.map((x,i)=>x-b[i]),dot=(a,b)=>a.reduce((r,x,i)=>r+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>{let d=Math.hypot(...a)||1;return a.map(x=>x/d)};
function result(){return DATA.calculated_poses.find(p=>p.key===mode)}
function stat(label,value){return '<div class="stat"><span>'+label+'</span><strong>'+value+'</strong></div>'}
function updatePanel(){
 const p=poses[mode],r=result(),name=DATA.labels[mode];$('title').textContent=name;
 $('caption').innerHTML='<strong>'+name+'</strong><br>'+(mode==='neutral'?'Полная стойка 10 м · без аутриггеров':mode==='felling'?'Крупное дерево: вес не удерживается':'Дерево '+fmt(p.tree.height_m,1)+' м / '+fmt(p.tree.dbh_m*100,1)+' см · идеализированный цикл');
 if(!gl&&DATA.fallbacks[mode])$('fallback').src=DATA.fallbacks[mode];
 let s=stat('Массовый бюджет машины',fmt(p.robot_mass_kg/1000,1)+' т')+stat('Высота ЦМ машины',fmt(p.robot_cg_m[2],2)+' м')+stat('Приседание, параметр c',fmt(p.crouch,3));
 if(r){s+=stat('Макс. момент плеча',fmt(Math.max(...r.arms.map(a=>a.shoulder_moment_Nm))/1000,1)+' кН·м')+stat('Пиковое давление стопы',fmt(r.design_ground_contact.peak_pressure_kPa,1)+' кПа')+stat('Минимальный K против опрокид.',fmt(r.feet_stability.minimum_ratio,2));}
 else{s+=stat('Контакт стоп',fmt(2*S.geometry.foot_dimensions[0]*S.geometry.foot_dimensions[1],2)+' м²')+stat('Диаметры дисков','1,8 / 1,0 м');}
 $('stats').innerHTML=s;
 let notice=mode==='neutral'?'<strong>Полная стойка</strong>Рабочая поза выбирается по досягаемости и нагрузке на грунт. 10 м — высота выпрямленной машины.':mode==='felling'?'<strong>Без удержания дерева</strong>Показана компоновка резания. Геометрия направленного подреза, траектория падения и силовой путь направляющего усилия ещё не подтверждены.':mode==='placement'||mode==='release'||mode==='small_placement'?'<strong>Идеализированная укладка</strong>Контакт комля и условной кроны рассчитан для жёсткого дерева. Реальные ветви, отпускание захватов и скатывание не моделировались.':'<strong>Выбранная расчётная поза</strong>Это проверка квазистатики и досягаемости. Дополнительные сценарии массы, протяжки и уклона приведены в отчёте.';
 $('status').innerHTML=notice;document.querySelectorAll('[data-mode]').forEach(b=>b.classList.toggle('active',b.dataset.mode===mode));
}
let lp,ln,lm,lc;
function shader(t,src){let s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s}
function initGL(){let p=gl.createProgram();gl.attachShader(p,shader(gl.VERTEX_SHADER,'attribute vec3 p;attribute vec3 n;uniform mat4 m;varying float light;void main(){gl_Position=m*vec4(p,1.0);gl_PointSize=10.0;light=.52+.48*abs(dot(normalize(n+vec3(.0001)),normalize(vec3(.3,-.5,1.0))));}'));gl.attachShader(p,shader(gl.FRAGMENT_SHADER,'precision mediump float;uniform vec4 color;varying float light;void main(){gl_FragColor=vec4(color.rgb*light,color.a);}'));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));gl.useProgram(p);lp=gl.getAttribLocation(p,'p');ln=gl.getAttribLocation(p,'n');lm=gl.getUniformLocation(p,'m');lc=gl.getUniformLocation(p,'color');gl.enableVertexAttribArray(lp);gl.enableVertexAttribArray(ln);}
function mul(a,b){let c=new Float32Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)c[j*4+i]+=a[k*4+i]*b[j*4+k];return c}
function view(){let eye=target.map((v,i)=>v+80*[Math.cos(el)*Math.cos(az),Math.cos(el)*Math.sin(az),Math.sin(el)][i]),f=norm(sub(target,eye)),s=norm(cross(f,[0,0,1])),u=cross(s,f);return [s[0],u[0],-f[0],0,s[1],u[1],-f[1],0,s[2],u[2],-f[2],0,-dot(s,eye),-dot(u,eye),dot(f,eye),1]}
function buffer(raw,color,type,id){let b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(raw),gl.STATIC_DRAW);return {b,color,type,id,count:raw.length/6}}
function isCrown(id){return id.startsWith('tree_crown')||id.includes('crown_cone')}
function triPart(p){let raw=[];for(let t of p.triangles){let a=p.vertices[t[0]],b=p.vertices[t[1]],c=p.vertices[t[2]],n=norm(cross(sub(b,a),sub(c,a)));for(let v of [a,b,c])raw.push(...v,...n)}return buffer(raw,p.color.slice(0,3).concat(isCrown(p.id)?.22:1),gl.TRIANGLES,p.id)}
function primitive(v,color,type,id){let raw=[];for(let p of v)raw.push(...p,0,0,1);return buffer(raw,color,type,id)}
function rebuild(){
 updatePanel();if(!gl)return;for(let p of [...groups,...lines,...points])gl.deleteBuffer(p.b);groups=[];lines=[];points=[];
 for(let p of DATA.meshes[mode].parts){if(!$('crown').checked&&isCrown(p.id))continue;groups.push(triPart(p));}
 let grid=[];for(let x=-4;x<=7;x++)grid.push([x,-8,-.03],[x,20,-.03]);for(let y=-8;y<=20;y++)grid.push([-4,y,-.03],[7,y,-.03]);lines.push(primitive(grid,[.68,.75,.78,1],gl.LINES,'grid'));
 let l=S.geometry.foot_dimensions[0]/2,w=S.geometry.foot_dimensions[1]/2;
 for(let c of S.geometry.feet_centers)lines.push(primitive([[-l,c[1]-w,.015],[l,c[1]-w,.015],[l,c[1]+w,.015],[-l,c[1]+w,.015],[-l,c[1]-w,.015]],[.14,.39,.46,1],gl.LINE_STRIP,'foot'));
 if($('com').checked){let cs=[[poses[mode].robot_cg_m,[.16,.49,.76,1]]],r=result();if(r&&poses[mode].tree){cs.push([r.supported_actual_cg_m,[.77,.2,.35,1]],[r.tree_cg_m,[.73,.55,.08,1]])}for(let [v,c] of cs){points.push(primitive([v],c,gl.POINTS,'mass'));lines.push(primitive([v,[v[0],v[1],.02]],c,gl.LINES,'massline'));}}
 render();
}
function draw(p){gl.bindBuffer(gl.ARRAY_BUFFER,p.b);gl.vertexAttribPointer(lp,3,gl.FLOAT,false,24,0);gl.vertexAttribPointer(ln,3,gl.FLOAT,false,24,12);gl.uniform4fv(lc,p.color);gl.drawArrays(p.type,0,p.count)}
function render(){if(!gl)return;let d=Math.min(devicePixelRatio||1,2),w=Math.round(canvas.clientWidth*d),h=Math.round(canvas.clientHeight*d);if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}gl.viewport(0,0,w,h);gl.clearColor(.918,.941,.949,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);let sx=scale*w/h,pr=[1/sx,0,0,0,0,1/scale,0,0,0,0,-2/399.9,0,0,0,-400.1/399.9,1];gl.uniformMatrix4fv(lm,false,mul(pr,view()));gl.disable(gl.BLEND);gl.depthMask(true);for(let p of lines)draw(p);for(let p of groups.filter(x=>x.color[3]===1))draw(p);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);for(let p of groups.filter(x=>x.color[3]<1))draw(p);gl.depthMask(true);gl.disable(gl.DEPTH_TEST);for(let p of points)draw(p);gl.disable(gl.BLEND)}
function fitAll(){let lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];for(let p of DATA.meshes[mode].parts){if(!$('crown').checked&&isCrown(p.id))continue;for(let v of p.vertices)for(let i=0;i<3;i++){lo[i]=Math.min(lo[i],v[i]);hi[i]=Math.max(hi[i],v[i]);}}target=lo.map((v,i)=>(v+hi[i])/2);scale=Math.hypot(...sub(hi,lo))*.55;render();}
function closeView(){const p=poses[mode],z=Math.max(2.6,p.hip_center_m[2]);target=[.6,0,z];scale=mode==='neutral'?6.4:5.6;render();}
$('modes').onclick=e=>{if(e.target.dataset.mode){mode=e.target.dataset.mode;rebuild();closeView();}};$('fit').onclick=fitAll;$('close').onclick=closeView;$('front').onclick=()=>{az=0;el=.03;render();};$('side').onclick=()=>{az=-Math.PI/2;el=.03;render();};$('crown').onchange=rebuild;$('com').onchange=rebuild;
let drag=false,px=0,py=0;canvas.onpointerdown=e=>{drag=true;px=e.clientX;py=e.clientY;canvas.setPointerCapture(e.pointerId);};canvas.onpointerup=()=>drag=false;canvas.onpointercancel=()=>drag=false;canvas.onpointermove=e=>{if(!drag)return;az-=(e.clientX-px)*.007;el=Math.max(-1.3,Math.min(1.3,el+(e.clientY-py)*.006));px=e.clientX;py=e.clientY;render();};canvas.onwheel=e=>{e.preventDefault();scale=Math.max(1.3,Math.min(45,scale*Math.exp(e.deltaY*.001)));render();};window.onresize=render;
if(gl){initGL();rebuild();}else{canvas.style.display='none';$('fallback').style.display='block';updatePanel();document.querySelector('.hint').textContent='Статические CAD-виды. Для вращения модели нужен WebGL.';}
window.foresterViewer={setMode:m=>{if(!poses[m])throw Error('Unknown pose');mode=m;rebuild();},fitAll,getState:()=>({mode,meshCount:groups.length,webgl:!!gl,error:gl?gl.getError():null})};
</script></body></html>'''

def f(v,d=0):
    return '—' if v is None else f'{v:.{d}f}'.replace('.',',')
def case_status(c):
    if c['mode']=='felling_unheld':return 'Крупное: только режим валки, без удержания'
    if c['mode']=='outside_cut_target':return 'Вне выбранного диаметра среза'
    if not c.get('holding_policy_pass'):return 'Верхняя масса превышает 800 кг'
    if not c.get('tool_ground_clearance_pass',False):return 'Оболочка захвата касается земли'
    if not c.get('screened_cycle_pass_excluding_collision',False):return 'Часть расчётных ограничений превышена'
    if not c.get('upper_mass_cg_feed_scenarios_pass',c.get('screened_envelope_pass',False)):return 'Дополнительные сценарии не проходят'
    return 'Проходит выбранную квазистатическую проверку'
rows=[]
for c in results['tree_cases']:
    rows.append('<tr><td>'+f(c['height_m'],1)+' м / '+f(c['dbh_m']*100,1)+' см</td><td class="num">'+f(c['mass_kg'])+'</td><td class="num">'+f(c['mass_low_kg'])+'–'+f(c['mass_high_kg'])+'</td><td class="num">'+f(c.get('max_shoulder_moment_Nm',0)/1000,1)+'</td><td>'+case_status(c)+'</td></tr>')
buttons=''.join('<button data-mode="'+k+'"'+(' class="active"' if k=='neutral' else '')+'>'+v+'</button>' for k,v in labels.items())
initial='<div class="stat"><span>Массовый бюджет</span><strong>20,0 т</strong></div><div class="stat"><span>Аутриггеры</span><strong>Отсутствуют</strong></div>'
html=html.replace('__BUTTONS__',buttons).replace('__ROWS__',''.join(rows)).replace('__INITIAL__',initial).replace('__FALLBACK__',fallback).replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
path=OUT/'forester_10m_v02_viewer.html'
path.write_text(html,encoding='utf-8')
print(json.dumps({'file':str(path),'bytes':path.stat().st_size,'poses':len(mesh),'input_sha256':results['input_sha256']},ensure_ascii=False))
