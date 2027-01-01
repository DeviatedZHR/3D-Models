from pathlib import Path
import base64,json
p=Path(__file__).resolve().parent
root=p.parent
data={k:['data:image/png;base64,'+base64.b64encode((p/'Cycles'/f'{x}-{k}.png').read_bytes()).decode()for x in ('master','game','web')]for k in ['016','064','107','117','125']}
seq=json.loads((root/'Studio/sequence47.json').read_bytes())
a,b=[json.loads((root/f'Studio/verified_{key}.json').read_bytes())for key in ('master','game')]
assert a['cloth_mm']==0 and not seq['differences']
page="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>基石少女 V47 · 三端复核</title>
<style>*{box-sizing:border-box}body{margin:0;background:#0c1727;color:#eef4ff;font:15px/1.7 'Microsoft YaHei UI',sans-serif}main{margin:auto;max-width:1480px;padding:3vw 4vw}h1{font-weight:650;font-size:clamp(24px,3vw,38px);margin:0}p{color:#bac9d9;margin:8px 0 16px}.brand{color:#7ee6d5;letter-spacing:3px;font:600 13px/2 monospace}nav,header{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:12px 0}button{font:600 15px/2 monospace;padding:4px 16px;border:1px solid #45637b;border-radius:10px;background:#14263c;color:#e2edfb;cursor:pointer}button:hover{border-color:#88e2df}button.on{color:#13263c;background:#77e4d4}section{display:grid;gap:12px;grid-template-columns:repeat(3,minmax(0,1fr))}figure{margin:0;border:1px solid #304862;border-radius:16px;overflow:hidden;background:#233750;position:relative}figure img{display:block;width:100%;transition:transform .25s;transform-origin:50% 68%}figcaption{position:absolute;top:12px;left:16px;z-index:1;font-weight:600;color:white;background:#182c44e6;border-radius:6px;padding:4px 10px}small{font-weight:400;color:#b5c8df;display:block}strong{color:#86e2d2}.zoom img{transform:scale(2.1)}.light figure{background:#e1e6ee}aside{margin:20px 0;padding:16px 19px;border-left:3px solid #76e4d5;background:#162941;border-radius:0 12px 12px 0}footer{border-top:1px solid #3a4d63;padding-top:16px;color:#adbed4}#z{margin-left:auto}@media(max-width:730px){section{grid-template-columns:1fr}button{padding:2px 10px}#z{margin-left:0}} </style>
<main><div class=brand>KEYSTONE &nbsp; / &nbsp; 47 &nbsp; · &nbsp; 01—05</div>
<h1>矮凳坐起　同帧复核</h1>
<p>从同一组 156 骨数据出发，检查前裙、手腿接触与身体轮廓。点击帧号或使用方向键，双击画面放大局部。</p>
<nav id=bar><button id=z>放大膝手</button><button id=l>切换底色</button></nav>
<section><figure><figcaption>制作母版<small>Blender · Cycles</small></figcaption><img alt=母版></figure>
<figure><figcaption>游戏运行版<small>Blender · Cycles</small></figcaption><img alt=运行版></figure>
<figure><figcaption>网页实渲<small>Three.js · WebGL 2</small></figcaption><img alt=网页></figure></section>
<aside aria-live=polite id=note></aside>
<footer>三端采用 720 × 870、相同根位移与透视设置。Blender 保留座具，网页只绘角色。引擎间光照、描边、材质、四边面剖分与抗锯齿不同，不能按像素直接判定穿模。<p>
两份 Blender 文件在矮凳 125 帧和历史 673 帧中，对身体、安全裤和 31 件服装饰品逐帧检查 47,493 个顶点。%COUNT% 帧的局部坐标逐字节一致。另按网页的蒙皮算法抽查 %NUM% 帧，身体最大位置误差 %MM% mm。抽查结果只说明数据对齐情况。</p>
V34 与母版默认左眼上睑弓高均为 7.768 mm，运行版为 7.881 mm，三者眼裂高度均为 23.732 mm。坐姿关键帧可见的问题也保留在原图中。</footer></main>
<script>const data=%DATA%, keys=Object.keys(data).sort(), $=id=>document.getElementById(id);
const note={'016':'动作起始。白裙局部三角面积缩至静置时的 5.98%，蓝衣为 3.91%，手区进入腿部约 59.5 mm。','064':'坐稳。腰胯、肘和膝三组自交为零。手区入体约 25.6 mm，前下方仍能看见部分安全裤。','107':'起身。服装顶点相对线性蒙皮的最大修正约 267.4 mm。这项数值不表示帧间跳变。','117':'手指与大腿仍有相交。手部最大入体约 38.0 mm，本版保留原腕部轨迹。','125':'回到站姿。手部入体深度为零。检查袖口、肩部和裙边的恢复状态。'};
let idx=1;
function show(n){idx=(n+5)%5;let f=keys[idx];document.querySelectorAll('figure img').forEach((x,i)=>x.src=data[f][i]);document.querySelectorAll('button[data-i]').forEach(b=>b.classList.toggle('on',Number(b.dataset.i)===idx));$('note').innerHTML='<strong>F'+f+'　/　Blender '+(2116+Number(f))+'</strong>　'+note[f]}
keys.forEach((f,i)=>{let b=document.createElement('button');b.dataset.i=i;b.textContent='F'+f;b.onclick=()=>show(i);$('bar').insertBefore(b,$('z'))});
$('z').onclick=()=>$('z').textContent=document.body.classList.toggle('zoom')?'恢复全身':'放大膝手';$('l').onclick=()=>document.body.classList.toggle('light');document.querySelector('section').ondblclick=()=>$('z').click();
onkeydown=e=>{if(e.key=='ArrowLeft')show(idx-1);if(e.key=='ArrowRight')show(idx+1)};show(1)</script></html>"""
(root/'基石少女-V47-三端复核.html').write_text(page.replace('%COUNT%',str(len(seq['frames']))).replace('%NUM%',str(len(a['samples']))).replace('%MM%',f"{max(a['body_mm'],b['body_mm']):.4f}").replace('%DATA%',json.dumps(data)),'utf8')
print(len(a['samples']),len(seq['frames']))
