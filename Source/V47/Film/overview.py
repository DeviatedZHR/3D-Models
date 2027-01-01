"""Small standalone evidence sheet. All stills are direct browser frames."""
from pathlib import Path
import json,base64
p=Path(__file__).resolve().parents[1]
src=p/'Scratch'/'Pair'
samples=[('轻柔步行',324,'右侧画面中，前伸手掌的轮廓重新出现。右腿与裙摆的交界也更完整。'),('开心鞠躬',216,'对比前裙与大腿的交界。袖口在高压力姿态下仍会挤压，胸前领巾也可能遮住手指。'),('双手招呼',80,'双臂上举的原始骨架已能完成主要动作。袖根、腋下和发梢仍需从侧后方检查。'),('坐起 · 风险',616,'坐下后双手与腿仍然相交，且前裙过度上提。此处看得到自动模式的局限，不能作为合格动作发布。'),('青春步行',704,'此动作主要命中由 88 帧降至 7 帧。该帧用于观察大腿覆盖和摆臂。'),('右转行进',812,'镜头只跟随根节点的水平位移。服装修正随着身体旋转，手臂与根运动没有被缩小。')]
manifest=json.loads((p/'Review/Pair.json').read_bytes())['frames']
def img(f):return 'data:image/jpeg;base64,'+base64.b64encode((src/('frame%04d.jpg'%f)).read_bytes()).decode()
cards=[[name,manifest[f][0],manifest[f][1],note,img(f)]for name,f,note in samples]
doc="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name=viewport content="width=device-width,initial-scale=1"><title>基石少女 V45 · 动作与衣物验收</title>
<style>*{box-sizing:border-box}body{margin:0;background:#101c2d;color:#e8eff7;font:16px/1.68 "Segoe UI","Microsoft YaHei",sans-serif}main{max-width:1200px;padding:25px 4vw 60px;margin:auto}header,nav,.tabs,.values,footer{display:flex;gap:14px;align-items:center;flex-wrap:wrap}header{justify-content:space-between;padding-bottom:16px;border-bottom:1px solid #405069}header b,small,h3{font-weight:600;color:#9be2d3;letter-spacing:1.8px}h1{font-size:clamp(26px,3vw,38px);line-height:1.3;margin:28px 0 14px}h2{font-size:24px;line-height:1.3;margin-top:32px}p{color:#c4d3e4;margin:9px 0 18px}a{color:#a9dedb;text-decoration:none}a:hover{text-decoration:underline}nav a{font-size:14px}section{margin:24px 0}article{display:grid;grid-template-columns:1fr 276px;gap:26px;align-items:start}aside{padding-top:10px}aside h2{margin-top:8px}.tabs{gap:7px;margin:14px 0}button{border:1px solid #48617c;border-radius:5px;background:#17293d;padding:8px 14px;color:#deebf9;cursor:pointer;font:inherit;font-size:15px}button[aria-selected=true],button:hover{background:#a1e4d6;border-color:#a1e4d6;color:#101c2d}figure{margin:0}img{display:block;width:100%;border-radius:7px;background:#26394f}.values{gap:0;background:#1b2d44;border-radius:6px}.values div{flex:1;min-width:142px;padding:14px 18px}.values strong{font-size:25px;display:block;line-height:1.3;font-weight:550}.values span,small,footer{font-size:13px}span,footer{color:#b1c5db}.bad{color:#ffc599}table{border-collapse:collapse;width:100%;font-size:15px;text-align:right}td,th{border-bottom:1px solid #30435d;padding:10px}th{color:#a3c2d5}td:first-child,th:first-child{text-align:left}section>div.scroll{overflow:auto}table{min-width:590px}.line{background:#efb385;height:6px;position:relative;display:block;min-width:70px;border-radius:3px}.line i{display:block;background:#78d6c4;height:100%;border-radius:3px}footer{border-top:1px solid #405069;padding-top:17px}.note{border-left:3px solid #efb385;background:#192b41;padding:14px 18px}.note b{color:#f6c299}.note p{margin:6px 0}.more{line-height:2.1;margin:26px 0} @media(max-width:780px){article{grid-template-columns:1fr;gap:0}h1{margin-top:15px}main{padding:16px}aside{padding-top:15px}.tabs button{font-size:14px;padding:7px 10px}.values strong{font-size:21px}}</style>
<main><header><b>KEYSTONE　 /　 V45</b><nav><a href="Site/lab.html">动作实验室 ↗</a><a href="Site/index.html">角色展厅</a><a href="Site/mascot.html">网页伙伴</a><a href="QA/index.html">逐帧数据</a></nav></header>
<h1>步行与转身已有改善，坐起仍需修正</h1>
<p>九段新动捕共 857 帧。衣料由姿态和接触自动求解，手腕、手指和根骨使用同一条重定向轨道。独立集主要可见交线减少一半，未达到 70% 的阶段目标。</p>
<div class=values><div><strong>410 → 91</strong><span>开发集主要帧 / 556</span></div><div><strong class=bad>292 → 146</strong><span>独立集主要帧 / 301</span></div><div><strong>673 / 673</strong><span>历史解码一致</span></div><div><strong>164.7 FPS</strong><span>本机原速插值回放</span></div></div>
<section><div class=tabs id=tabs></div><article><figure><img id=frame alt="同机位 WebGL 原始与自动同帧对照"></figure><aside><small id=caption></small><h2 id=title></h2><p id=note></p><a id=go>在验证页检查此帧 ↗</a><p style="font-size:13px">使用左右方向键可换图。图像已内嵌，打开网页、影片和原始数据需完整解压归档。</p></aside></article></section>
<h2>三个独立动作的结果</h2><section><div class=scroll><table><thead><tr><th>动作</th><th>总帧</th><th>原始 → 自动</th><th>降幅</th><th>自动重度</th><th>改善比例</th></tr></thead><tbody>
<tr><td>矮凳坐下与起身</td><td>125</td><td>125 → 124</td><td class=bad>0.8%</td><td>121</td><td><u class=line><i style="width:.8%"></i></u></td></tr>
<tr><td>青春步行</td><td>96</td><td>88 → 7</td><td>92.0%</td><td>1</td><td><u class=line><i style="width:92%"></i></u></td></tr>
<tr><td>右转行进</td><td>80</td><td>79 → 15</td><td>81.0%</td><td>7</td><td><u class=line><i style="width:81%"></i></u></td></tr></tbody></table></div></section>
<p>逐帧求真实网格交线，再从八个方向检查遮挡。同组在任一视角下无遮挡投影线达到 12 mm 记作主要，达到 40 mm 记作重度。该指标估计可见风险，不能直接当成人眼判定的穿模。独立集几何命中由 301 降至 164 帧，主组累计主要时长由 12.17 秒降至 6.08 秒，衣料进入手、腿与贴身层的估计深度峰值由 69.07 降至 57.09 mm。</p>
<div class=note><b>须保留的反例</b><p>坐起时手与腿在原始轨道上已经相交。独立集的主衣片之间出现 130 帧新的主要交线，局部位移达到 200.34 mm。首次验证后追加 417 帧，原始、正式 D 版和实验 E 版分别有 417、212、225 帧主要命中。E 降低了极端折角，仍增加了可见风险，未替换 D。</p></div>
<h2>哪些能力可以复用</h2>
<p>已支持的 BVH 可自动重定向、计算局部姿态、估计衣料压力、处理饰品安装关系并输出独立验证页。旧片 366 路 Fit 权重和领巾轨迹没有带入新动作。遇到新骨架、坐姿、手扶大腿、链条滑动或鞋底离地，仍需检查映射和接触。当前适合做受控的领巾或发梢二次运动实验。</p>
<p>在 Edge 159、Intel UHD、987 × 697 下按 24 Hz 源动作连续插值，CPU 提交平均 1.75 ms，GPU 3.28 ms，帧间隔 P95 / P99 为 16.80 / 23.50 ms。离线求解仍约需 118–158 ms/源帧。</p>
<h2>归档内复核入口</h2><nav class=more><a href="基石少女-V45-全动作同帧对照.mp4">全动作同帧对照</a><a href="基石少女-V45-独立验证回放.mp4">独立验证</a><a href="基石少女-V45-人体碰撞代理.mp4">碰撞代理</a><a href="基石少女-V45-连续切换.mp4">连续切换</a><a href="基石少女-V45-追加验证对照.mp4">追加试验</a><a href="QA/Peaks.png">交线峰值图</a><a href="QA/frames.csv">逐帧数据表</a></nav>
<footer>2026.12.28　/　仅限本地研究　/　保留原始素材与动作许可　/　详见归档索引</footer></main>
<script>const samples=DATA;let cur=0
const el=id=>document.getElementById(id)
samples.forEach((a,i)=>{const b=document.createElement('button');b.textContent=a[0];b.onclick=()=>show(i);el('tabs').appendChild(b)})
function show(i){cur=(i+samples.length)%samples.length;const [name,id,f,note,img]=samples[cur];el('frame').src=img;el('title').textContent=name;el('caption').textContent=id.toUpperCase()+'   /   F'+String(f+1).padStart(3,'0');el('note').textContent=note;el('go').href='Site/lab.html?clip='+id+'&mode=auto&frame='+f;Array.from(el('tabs').children).forEach((b,j)=>b.setAttribute('aria-selected',cur===j))}
document.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight')show(cur+(e.key==='ArrowLeft'?-1:1))});show(0)</script></html>"""
(p/'基石少女-V45-验收总览.html').write_text(doc.replace('=DATA;','='+json.dumps(cards,ensure_ascii=False)+';'),'utf8')
