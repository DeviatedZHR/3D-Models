"""Standalone real-frame comparisons. Images are unmodified Edge/Blender captures."""
import base64,json
from pathlib import Path
p=Path(__file__).resolve().parents[1];r=p/'Review'
def uri(path):
 return 'data:image/'+('png' if path.suffix=='.png' else 'jpeg')+';base64,'+base64.b64encode(path.read_bytes()).decode('ascii')
frames=[16,64,107,117,125]
photos={'poses':[[uri(p/'Scratch/Poses_seat'/('frame%04d.jpg'%(j*5+i))) for i in range(5)] for j in range(8)],
 'raw':[uri(p/'Scratch/Raw_seat'/('frame%04d.jpg'%(i-1))) for i in frames],
 'render':[[uri(r/'Cycles'/(role+'-%03d.png'%k)) for role in ['master','game','web']] for k in frames]}
html="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>基石少女 V46　坐姿与覆盖复核</title><style>
*{box-sizing:border-box}html{color-scheme:dark}body{margin:auto;max-width:1410px;padding:22px 3.1% 36px;background:#0b1524;color:#e6edfc;font:15px/1.72 "Segoe UI","Microsoft YaHei",sans-serif}header,nav,section,.tabs,.foot,.series{display:flex;gap:10px;align-items:center;flex-wrap:wrap}header,.foot{justify-content:space-between}header{padding-bottom:15px;border-bottom:1px solid #2d435b}header b,.small{color:#7fe3d6;font-weight:600;letter-spacing:2px}h1{font-size:clamp(24px,2.45vw,38px);font-weight:610;letter-spacing:1px;line-height:1.36;margin:22px 0 8px}h2{font-size:22px;margin:5px 0 13px;line-height:1.45}p{margin:4px 0 17px;color:#c1d1e2}a{color:#95dfef;text-decoration:none}header nav{gap:22px;font-size:14px}button,select{font:inherit;line-height:1.5;background:#182a41;border:1px solid #354d6b;color:#ccdbef;padding:7px 13px;cursor:pointer;border-radius:6px}button:hover,select:hover{border-color:#70e0df;color:white}button.on{color:#0d2d34;background:#8ae4d4;border-color:#8ae4d4;font-weight:650}
main{display:grid;grid-template-columns:minmax(0,1fr) 316px;gap:25px;align-items:start}section{justify-content:space-between;margin:12px 0 15px}.stage{position:relative;overflow:hidden;border-radius:11px;background:#1f324b;aspect-ratio:1.5;display:grid;align-items:center;justify-items:center}.stage img{width:100%;display:block}#three{width:100%;height:100%;display:grid;grid-template-columns:repeat(3,1fr);background:radial-gradient(ellipse,#384c68,#182639);align-items:center}figure{margin:0;display:grid;align-items:center;position:relative;height:100%;border-right:1px solid #45617e}figcaption{font-weight:600;position:absolute;inset:5% 0 auto;text-align:center;color:#9de5dc;font-size:clamp(12px,1.12vw,18px)}figure img{width:100%}.foot{margin:10px 0;color:#93adc9;font-size:13px}.foot .tabs{gap:5px}.foot button{padding:3px 10px}
aside{border-radius:10px;background:#152437;border:1px solid #273e56;padding:19px 20px}.small{font-size:13px}aside p{margin:10px 0 15px}aside strong{color:#ffd4ac}.facts{display:grid;grid-template-columns:1fr 1fr;gap:10px 20px;margin:14px 0 19px;border-top:1px solid #324b62;border-bottom:1px solid #324b62;padding:14px 0}.facts b{display:block;font-size:23px;line-height:1.35;color:#e4f2ff}.facts span,small{font-size:13px;color:#a7bdd2}.sub{font-size:14px;padding-top:16px;border-top:1px solid #33485f}footer{border-top:1px solid #2b425b;margin-top:14px;padding:18px 0 0;color:#98b2c9;font-size:13px}.series button{flex:1 0 auto}#note{font-size:14px}details{margin:15px 0}summary{cursor:pointer;color:#abe0ef}[hidden]{display:none!important}
@media(max-width:1060px){main{grid-template-columns:1fr 260px;gap:16px}aside{padding:14px}button,select{font-size:14px;padding:7px 9px}.facts b{font-size:20px}}
@media(max-width:850px){main{display:block}aside{margin-top:14px}header nav{gap:13px}body{padding-inline:3%}figcaption{font-size:12px}#note{margin-top:14px}.series{gap:6px}}
</style><header><b>KEYSTONE　 /　 V46</b><nav><a href="Site/lab.html?clip=seat&frame=63" id=lab>动作实验室 ↗</a><a href="Body/内部结构核查.html">线框与剖面</a><a href="Site/lab.html?cross&clip=chair">交叉动作</a></nav></header>
<h1>前裙重新覆盖大腿，手与袖口仍有穿插</h1>
<p>同一条矮凳坐起动作，125 帧。八视角合计的安全裤直接可见像素占比从 14.11% 降到 5.04%。低机位仍有薄弱处，F064 后斜下视角从 11.26% 升至 26.69%。</p>
<main><article>
<div class=series id=frames></div>
<section><div class=tabs id=modes></div><select id=cam aria-label="相机角度"></select></section>
<div class=stage><img id=pair alt="实际渲染同帧对照"><div id=three hidden></div></div>
<div class=foot><div class=tabs><button id=prev title="上一帧样本">←</button><button id=next title="下一帧样本">→</button><span>切换关键帧</span></div><span id=ident></span></div><div id=note></div>
</article><aside><div id=mark class=small></div><h2 id=title></h2><p id=comment></p><div id=facts class=facts></div><p id=limit></p><div class=sub>测量采用独立的前上 35° 投影。上前区指安全裤前上部，薄面指面积小于绑定时 10% 的三角形。切换画面角度不会改变这组固定读数。</div></aside></main>
<footer>左、右键切换关键帧。全部对照图内嵌，可离线查看。实验室与线框入口需在完整目录中打开。帧标按 24 Hz 从 1 计数。制作母版、游戏版和网页未为了匹配画面更换原有的材质或灯光。<details><summary>样本与限制</summary>同一段 CMU 14_32 保持关节与根部轨迹一致。V45 自动使用原归档数据，V46 原始仅含重定向与新内衬，自动增加通用姿态层和接触层。原始模式的局部覆盖率可能很高，同时存在大腿穿过白裙的情况。全片仍有 125 帧达到主组中重交线门槛，原历史自动修正为 124 帧。另有一段来自 CMU 14_31 的不同录制；标准椅高和抬膝使用程序构造姿态。未启动实时布料或发丝动力学。</details></footer>
<script>
const imgs=__IMAGES__,F=[16,64,107,117,125],names=['压缩','坐稳','峰值附近','手腿接触','起身末段'],$=id=>document.getElementById(id),label=i=>'F'+String(F[i]).padStart(3,'0')
const desc=[
['屈髋阶段的局部压缩','白裙和蓝衣的严重压缩面合计由 356 个降到 35 个。后裙随骨盆倾角向下展开，背面更容易看出覆盖差别。','991 / 991','82.69%','15 / 20','219.25','白裙仍有 34 条边伸长超过两倍。'],
['双腿间的桥接与内部连续性','前上区由 V45 的 89 / 718 提升到 718 / 718。膝间白裙向下垂落，深蓝内衬填补了原先可见的部分空隙。','718 / 718','78.74%','6 / 21','211.02','切到低机位仍能看见深蓝内层。正前方直接看到的安全裤投影约占 6.07%。'],
['髋部前倾与裙摆位移','前上方整裤的白裙覆盖从 53.09% 提升到 90.57%。白裙和蓝衣的薄面从 97 / 67 降到 14 / 6。','1288 / 1288','90.57%','14 / 6','267.37','V45 本帧最大位移为 200.34 mm。V46 全段峰值出现在 F106，达到 268.09 mm。'],
['右手与大腿仍然相交','原始人体轨迹未改。右手和大腿的几何交线约 641 mm，部分手指仍陷入大腿，衣料调整只能改变可见程度。','985 / 985','95.49%','11 / 2','158.03','右手在腿内的最大估深约 38 mm。需要重定向阶段处理自接触。'],
['衣摆回落与残余位移','此帧白裙和蓝衣均无超过两倍的长边，也无超过 150° 的共边折角。白裙位移的第 95 百分位降至约 28 mm。','1904 / 1904','100.00%','2 / 6','150.85','最大偏移仍在袖口。动作片段此处结束，不能推断其后完全静止。']]
let f=1,mode=0
function buttons(id,items,fn){items.forEach((s,i)=>{let b=document.createElement('button');b.textContent=s;b.onclick=()=>{fn(i);draw()};$(id).appendChild(b)})}
buttons('frames',F.map((x,i)=>label(i)+'　'+names[i]),n=>f=n)
buttons('modes',['V45 与 V46','原始与自动','三端实渲'],n=>mode=n)
const views=['正面','左前 45°','右前 45°','右侧','左侧','背面','前上方','前下方']
views.forEach((t,i)=>$('cam').add(new Option(t,i)))
function draw(){
 for(const [key,num]of [['modes',mode],['frames',f]])Array.from($(key).children).forEach((b,j)=>b.classList.toggle('on',j===num))
 $('cam').hidden=mode!==0;$('pair').hidden=mode===2;$('three').hidden=mode!==2
 if(mode===2)$('three').innerHTML=imgs.render[f].map((u,j)=>'<figure><figcaption>'+['制作母版 · Cycles','游戏版 · Cycles','网页 · Three.js'][j]+'</figcaption><img alt="角色同帧" src="'+u+'"></figure>').join('')
 else $('pair').src=mode===0?imgs.poses[+$('cam').value][f]:imgs.raw[f]
 $('ident').textContent=label(f)+'  /  125　 ·　BLENDER '+(2116+F[f])
 $('note').textContent=['八个固定视角来自 Three.js 实际画布。选择侧面检查裙摆前伸，选择背面和低机位检查覆盖。','左右使用同一份骨骼轨道和贴身内衬，右侧叠加离线求解的姿态和接触位移。','同帧正面，相同垂直视野与根部跟随。Blender 两版保留场景原有凳子，网页不画凳子。渲染器的阴影、方向光和轮廓有差异。'][mode]
 const d=desc[f];$('title').textContent=d[0];$('comment').textContent=d[1];$('mark').textContent=label(f)+'　/　V46 自动'
 $('facts').innerHTML=['上前区遮挡像素','整裤白裙覆盖','白裙 / 蓝衣薄面','位移峰值 mm'].map((t,i)=>'<div><b>'+d[i+2]+'</b><span>'+t+'</span></div>').join('')
 $('limit').innerHTML='<strong>仍需关注</strong>　'+d[6]
 $('lab').href='Site/lab.html?clip=seat&mode=auto&frame='+(F[f]-1)
}
$('cam').onchange=draw;$('prev').onclick=()=>{f=(f+4)%5;draw()};$('next').onclick=()=>{f=(f+1)%5;draw()};onkeydown=e=>{if(e.target.tagName==='SELECT')return;if(e.key==='ArrowLeft')$('prev').click();if(e.key==='ArrowRight')$('next').click()}
draw()
</script></html>"""
(p/'基石少女-V46-同帧验收.html').write_text(html.replace('__IMAGES__',json.dumps(photos,separators=(',',':'))),'utf8')
