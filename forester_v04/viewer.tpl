<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ОНАР · кинематика шага</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f3ee;color:#17332f;font:16px system-ui}main{max-width:1070px;margin:auto;padding:24px}small{font-weight:700;letter-spacing:2px;color:#326f61}h1{font-size:clamp(23px,4vw,38px);margin:8px 0 18px}section{background:white;border:1px solid #dae0d9;border-radius:14px;padding:16px}select,button{font:inherit;padding:9px 12px;border-radius:8px;border:1px solid #b5ccc4;max-width:100%}button{background:#165e53;color:white;cursor:pointer}header,footer{display:flex;gap:12px;align-items:center;flex-wrap:wrap}input{flex:1;accent-color:#165e53}canvas{width:100%;display:block}aside{display:flex;gap:12px;margin:14px 0;flex-wrap:wrap}article{flex:1;background:#e1ebe6;padding:14px;border-radius:8px;min-width:140px}b{display:block;font-size:22px}p{line-height:1.55}em{color:#ac401c;font-style:normal}#t{min-width:60px}details{margin-top:15px}summary{cursor:pointer;font-weight:bold}
</style><main><small>ОНАР &nbsp; / &nbsp; ИССЛЕДОВАНИЕ 04 &nbsp; • &nbsp; 14.12.2026</small>
<h1>Перенос веса и движение ствола</h1>
<section><header><select id="sel"><option value="partial">Назад · компенсация 50%</option><option value="control">Назад · компенсация 100%</option><option value="forward">Вперёд · без груза</option></select><strong id="phase"></strong></header>
<canvas id="view" width="1500" height="710"></canvas>
<footer><button id="play">Пуск</button><input aria-label="Время" id="time" type="range" min="0" max="200" value="50"><span id="t"></span></footer>
</section>
<aside><article>Давление в кадре<b id="p"></b></article><article>Макс. момент бедра<b id="hip"></b></article><article>Размах ствола по Y<b id="sway"></b></article></aside>
<p id="note"></p>
<p>Оранжевая точка обозначает центр давления, зелёный круг — проекцию кроны. Цвета правой и левой конечностей соответствуют цветам стоп. На плане пунктиром показан путь оси дерева за цикл.</p>
<details open><summary>Границы расчёта</summary><p>Показаны 20 секунд на горизонтальном основании. Подъём стопы 25 см, перемещение каждой ноги 80 см. Дерево 16,4 м, 149,8 кг. Принятые пределы проекта — 80 кПа и 300 кН·м. На схеме показаны центры суставов и звенья без кожухов, пил и гидроприводов. Распределение давления идеализировано. Контакт грунта, полный баланс моментов вокруг вертикали, столкновения и движение при пилении здесь не проверены.</p></details>
</main><script>
const data=DATASET, $=id=>document.getElementById(id), c=$('view').getContext('2d'), colors=['#125d70','#c08239'];
c.scale(1.5,1.5);
function line(a,b,col,w){c.beginPath();c.strokeStyle=col;c.lineWidth=w;c.moveTo(...a);c.lineTo(...b);c.stroke()}
function dot(p,r,color){c.fillStyle=color;c.beginPath();c.arc(...p,r,0,Math.PI*2);c.fill()}
function label(x,y,s){c.fillStyle='#22493f';c.font='bold 17px system-ui';c.fillText(s,x,y)}
function draw(){
let key=$('sel').value,A=data[key],r=A[+$('time').value],load=key!='forward',M=key=='partial'?288.59:load?310.26:232.48;
$('phase').textContent=['Перенос веса вправо','Шаг левой','Перенос веса влево','Шаг правой','Возврат к центру'][r[0]];
$('p').textContent=r[2].toFixed(1)+' кПа';$('t').textContent=r[1].toFixed(1)+' с';$('hip').textContent=M+' кН·м';$('hip').style.color=M>300?'#ad3916':'inherit';
$('sway').textContent=load?(key=='partial'?'1,53 м':'0 м'):'—';
$('note').textContent=key=='partial'?'Ствол перемещается относительно корпуса. С кроной ширина полосы, которую занимает дерево, достигает 3,82 м. Локти могут выходить за эту полосу.':load?'Ствол остаётся на одной линии. Бедро перегружено на 3,4% относительно расчётного бюджета.':'Движение вперёд показано отдельно от перехода в позу захвата.';
c.clearRect(0,0,1000,480);
for(let v=0;v<3;v++){
let X=165+v*333,Z=432,S=v==2?42:load?22:36;
let f=([x,y,z])=>v==2?[X-y*S,246-x*S]:[X+(v?x:-y)*S,Z-z*S];
label(X-145,36,['Спереди','Сбоку','Сверху  ↑ X'][v]);
c.save();c.beginPath();c.rect(X-163,50,326,411);c.clip();
for(let j=-12;j<=20;j++){line([X+j*S,50],[X+j*S,461],'#edf1ed',1);let y=(v==2?246:Z)-j*S;line([X-163,y],[X+163,y],j||v==2?'#edf1ed':'#8b9e96',1)}
if(load){let [x,y,z]=r[5],b=f(r[5]);if(v==2){dot(b,1.148*S,'#73ac853b');c.setLineDash([3,3]);for(let i=1;i<A.length;i++)line(f(A[i-1][5]),f(A[i][5]),'#238a52',2);c.setLineDash([]);dot(b,5,'#33784c')}else{
line(b,f([x,y,z+16.4]),'#765331',4);c.fillStyle='#428b60a0';c.beginPath();c.moveTo(...f([x,y,z+16.4]));for(let k of [-1,1])c.lineTo(...f([x+k*1.148,y+k*1.148,z+9.512]));c.fill()}}
line(f(r[9]),f(r[14]),'#324341',9);line(f(r[10]),f(r[15]),'#324341',8);
line(f(r[3]),f(r[10].map((u,i)=>(u+r[15][i])/2)),'#324341',14);
for(let i=0;i<2;i++){
let foot=r[6+i],a=f(foot),k=8+i*5,col=colors[i];c.fillStyle=col;c.globalAlpha=foot[2]>.001?.38:.85;
let w=(v==1?2.4:1.1)*S;c.fillRect(a[0]-w/2,a[1]-(v==2?1.2:.4)*S,w,(v==2?2.4:.4)*S);c.globalAlpha=1;
let pts=[f([foot[0],foot[1],foot[2]+.5]),...r.slice(k,k+5).map(f)];
for(let j of [0,1,3,4])line(pts[j],pts[j+1],col,j<2?8:6);
for(let p of pts)dot(p,4.5,col);
}dot(f(r[4]),6,'#fd5927');c.restore()
}}
let run=false,start=0;
function tick(t){if(!run)return;let n=Math.floor((t-start)/100);$('time').value=Math.min(n,200);draw();if(n>=200){stopAnim();return}requestAnimationFrame(tick)}
function stopAnim(){run=false;$('play').textContent='Пуск'}
$('play').onclick=()=>{if(run)return stopAnim();if(+$('time').value==200)$('time').value=0;start=performance.now()-100*$('time').value;run=true;$('play').textContent='Пауза';requestAnimationFrame(tick)};
$('sel').onchange=draw;$('time').oninput=()=>{stopAnim();draw()};draw();
</script></html>
