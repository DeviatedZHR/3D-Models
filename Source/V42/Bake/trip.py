"""Regenerate the local viewer from the 16-camera capture manifest. All files stay relative."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
html='''<!doctype html><html lang="zh-CN"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>基石少女 / V42 同机位观察台</title>
<style>
:root{color-scheme:dark;--paper:#0a1421;--ink:#edf6ff;--mute:#afc1d6;--accent:#86ecd7;--surface:#142237;--line:#2a4157;--plate:#243449;--max:1740px}
*{box-sizing:border-box}body{margin:0;padding:24px 3vw 40px;font:15px/1.6 system-ui,"Microsoft Yahei",sans-serif;background:var(--paper);color:var(--ink)}main{max-width:var(--max);margin:auto}
header,.ctrl,.idx,.tools,footer,figcaption{display:flex;align-items:center;gap:8px;flex-wrap:wrap}header,footer{justify-content:space-between}
small,.meta,.tag{font:600 12px/1.5 Consolas,monospace;letter-spacing:.08em;color:var(--accent)}
h1{margin:2px 0 0;font-size:clamp(23px,2.2vw,36px);letter-spacing:.01em;font-weight:650}
a{color:var(--accent);text-underline-offset:4px}
button,input,select{font:inherit;cursor:pointer;accent-color:var(--accent)}
button,select{padding:6px 11px;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:7px}
button:hover,select:hover,button:focus-visible{border-color:var(--accent)}button[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:#0b2932}
.idx{margin-top:16px;gap:6px}.idx button{font-size:14px;padding:5px 10px}.idx i{width:1px;height:16px;background:var(--line);margin-inline:4px}
.ctrl{margin:14px 0 10px;justify-content:space-between;border-top:1px solid var(--line);padding-top:12px}.tools{font-size:14px}.tools button{padding:4px 10px}
#range{width:110px}#zoom{font:14px monospace;color:var(--accent);min-width:38px}
.gallery{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(4px,1vw,16px)}
figure{padding:0;margin:0;overflow:hidden;border-radius:10px;border:1px solid var(--line);background:var(--surface)}
figcaption{justify-content:space-between;padding:10px 14px;font-size:14px}figcaption b{font-weight:600}figcaption span{font:bold 13px monospace;color:var(--accent);padding-right:8px}figcaption a{font-size:13px}
.plate{width:100%;overflow:hidden;position:relative;aspect-ratio:var(--ratio,768/930);touch-action:none;background:var(--plate);cursor:zoom-in;user-select:none}
.plate img{position:absolute;inset:0;width:100%;height:100%;transform-origin:0 0;pointer-events:none}.plate:after{position:absolute;inset:0;content:"";background:repeating-linear-gradient(to right,#b6edf733 0 1px,transparent 1px 10%),repeating-linear-gradient(to bottom,#b6edf733 0 1px,transparent 1px 10%);display:none}
.grids .plate:after{display:block}.zooming .plate{cursor:grab}.zooming .plate:active{cursor:grabbing}
footer{margin:10px 0;color:var(--mute);font-size:13px}.note{font-size:14px;color:var(--mute);max-width:1000px;margin-top:17px}#focus{color:var(--ink);font-size:16px;margin:0 0 5px}#note{margin:0}
#warning{color:#ffaf9e}.meta{color:var(--mute);letter-spacing:.02em}
@media(max-width:760px){body{padding:14px 12px}figcaption{font-size:11px;padding:7px 4px}figcaption span{font-size:11px;padding-right:3px}figcaption a{font-size:11px}.idx i{display:none}.idx button{font-size:13px;padding:4px 6px}.plate{border-radius:0}.tools{gap:5px}#range{width:92px}.tools button{padding:5px 8px}.meta{font-size:11px}}
</style>
<main>
<header><div><small>KEYSTONE　/　V42　·　VISUAL REVIEW</small><h1>基石少女　同机位对照</h1></div>
<div class="tools"><button id="prev" aria-label="上一视图">←</button><output id="count" class="tag"></output><button id="next" aria-label="下一视图">→</button></div></header>
<nav class="idx" aria-label="选择观察视图"></nav>
<div class="ctrl"><div id="meta" class="meta" aria-live="polite"></div><div class="tools">
<input id="range" type="range" min="1" max="7" step=".01" value="1" aria-label="联动放大"><output id="zoom"></output>
<button id="reset">复位</button><button id="grid" aria-pressed="false">网格</button>
<select id="bg" aria-label="统一衬底"><option value="#243449">蓝灰底</option><option value="#e4e8ed">浅色底</option><option value="#0c1018">深色底</option><option value="#777777">灰底</option></select></div></div>
<div class="gallery"></div><div id="warning" role="alert"></div>
<footer><span>三图联动　·　滚轮缩放，拖动查看局部，双击放大或复位。左右键切换视图。</span><a href="bake.html">查看三套面部底色 ↗</a></footer>
<section class="note"><p id="focus"></p><p id="note"></p><p>三列均使用原始透明 PNG，在同一背景上显示。相机目标、焦距换算、主光方向和动作帧统一，画面不再单独配准。A 为 V40 制作母版的 Cycles 离线实渲，B、C 为两个网页渲染器的实际输出。环境光、阴影算法和抗锯齿仍有差异，请分开评估材质与几何。A 保留 V40 原睑弧，C 使用 V34 中性睑弧。</p></section>
</main>
<script>
const plan=__VIEWS__,labels=['正面','左 45°','右 45°','侧面','背面','面部','双眼','耳侧','鼻口','后发','胸针','光羽','挥手','鞠躬','袖口','收势'];
const $=id=>document.getElementById(id),gallery=document.querySelector('.gallery'),nav=document.querySelector('nav');
let z=1,x=0,y=0,at=0,drag=null;
const parts=['V40 母版','V41 WebGL','V42 Three.js'].map((label,i)=>{
 let fig=document.createElement('figure'),k='ABC'[i];
 fig.innerHTML='<figcaption><b><span>'+k+'</span>'+label+'</b><a target="_blank" rel="noopener">原图 ↗</a></figcaption><div class="plate"><img draggable="false"></div>';
 gallery.append(fig);
 let plate=fig.querySelector('.plate'),img=fig.querySelector('img'),a=fig.querySelector('a');
 const pos=e=>{let r=plate.getBoundingClientRect();return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]};
 plate.onwheel=e=>{e.preventDefault();setZoom(z*Math.exp(-e.deltaY*.0018),...pos(e))};
 plate.ondblclick=e=>setZoom(z>1?1:2.8,...pos(e));
 plate.onpointerdown=e=>{if(!e.isPrimary)return;plate.setPointerCapture(e.pointerId);drag=pos(e)};
 plate.onpointermove=e=>{if(!drag||!e.isPrimary||!plate.hasPointerCapture(e.pointerId))return;let p=pos(e);x+=p[0]-drag[0];y+=p[1]-drag[1];drag=p;draw()};
 plate.onlostpointercapture=()=>{drag=null};
 return {k,a,img,label}
});
function draw(){
 x=Math.min(0,Math.max(1-z,x));y=Math.min(0,Math.max(1-z,y));
 gallery.classList.toggle('zooming',z>1);$('zoom').value=Math.round(z*100)+'%';$('range').value=z;
 for(let p of parts)p.img.style.transform='translate('+x*100+'%,'+y*100+'%) scale('+z+')'
}
function setZoom(n,u=.5,v=.5){n=Math.min(7,Math.max(1,n));x=u-(u-x)*n/z;y=v-(v-y)*n/z;z=n;draw()}
function show(i){
 at=(i+plan.length)%plan.length;let p=plan[at];$('warning').textContent='';
 $('count').value=String(at+1).padStart(2,'0')+' / '+plan.length;
 $('meta').textContent='F'+p.frame+'　·　'+p.w+' × '+p.h+' px　·　方位 '+Math.round(p.yaw*180/Math.PI)+'°　·　主光 '+Math.round(p.light*180/Math.PI)+'°';
 gallery.style.setProperty('--ratio',p.w+'/'+p.h);
 for(let t of parts){
 t.img.alt=t.label+' / '+labels[at];
 t.img.onerror=()=>$('warning').textContent+=' 缺少 '+t.k+'/'+p.id+'.png';
 t.img.onload=()=>{if(t.img.naturalWidth!==p.w||t.img.naturalHeight!==p.h)$('warning').textContent+=' '+t.k+' 尺寸异常'};
 t.img.src=t.a.href=t.k+'/'+p.id+'.png';
 }
 buttons.forEach((b,n)=>b.setAttribute('aria-pressed',n===at));setZoom(1);
 $('focus').textContent=['比对头身比例与静止轮廓','检查近侧袖口、裙边与光羽相接处','检查发尾和外套前襟的分离度','核对领口间隙、鼻尖和后颈轮廓','检查后发体积及光羽透明边缘','比较皮肤底色、鼻尖和下颌边界','以眼角为参照，比较上睑弧线和虹膜露出量','耳部有发束遮挡，UV 细节请另查底色报告','检查鼻尖至嘴角、下巴的明暗过渡','比较冠顶亮带和耳后发束的灰阶分离','核对胸饰反光与布料缝边','切换深浅背景，检查飘带透明度与边缘','核对挥手高度及头发和肩袖的遮挡关系','核对躯干前倾、衣片覆盖及发梢跟随','检查举臂时袖口、腕部及裙片的形变','核对收势时的双手位置和肩线'][at];
 try{history.replaceState(null,'','#'+p.id)}catch(e){}
}
const buttons=labels.map((s,i)=>{if([5,10,12].includes(i))nav.append(document.createElement('i'));let b=document.createElement('button');b.textContent=s;b.onclick=()=>show(i);nav.append(b);return b});
$('prev').onclick=()=>show(at-1);$('next').onclick=()=>show(at+1);
$('range').oninput=e=>setZoom(+e.target.value);$('reset').onclick=()=>setZoom(1);
$('grid').onclick=e=>e.target.setAttribute('aria-pressed',gallery.classList.toggle('grids'));
$('bg').onchange=e=>gallery.style.setProperty('--plate',e.target.value);
document.onkeydown=e=>{if(e.target.matches('select,input'))return;if(e.key==='ArrowLeft')show(at-1);if(e.key==='ArrowRight')show(at+1);if(e.key==='Escape')setZoom(1)};
show(Math.max(0,plan.findIndex(p=>p.id===location.hash.slice(1))));
</script></html>'''
views=json.loads((here/'views.json').read_text('utf-8-sig'))
assert [v['id']for v in views]=='front left right side back portrait eye ear nose hair coat ribbon wave bow cuff end'.split()
(here.parent/'Review/Triptych.html').write_text(html.replace('__VIEWS__',json.dumps(views,separators=(',',':'))),encoding='utf8')
