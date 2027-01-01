"""Write a standalone report. All source textures are embedded without re-encoding."""
from pathlib import Path
import base64,hashlib,json,html
p=Path(__file__).resolve().parent
site=p.parent/'Site/assets'
names=['FaceOriginal.png','FaceTemp.png','FaceNeutral.png']
def read(n):return json.loads((p/(n+'.json')).read_text('utf8'))
q=read('audit');r=read('replay');b=read('FaceNeutral');uv=q['coverage']
for n in names:
 assert hashlib.sha256((site/n).read_bytes()).hexdigest()==q['maps'][n]['sha']
assert q['maps'][names[2]]['sha']==r['sha256_output']==b['sha256_output']==r['export_node']['sha256']
assert not r['cast_or_camera_nodes'] and r['active_meshes']==['V42_SKIN_ONLY']
def tex(n):return 'data:image/png;base64,'+base64.b64encode((site/n).read_bytes()).decode()
def row(*a):
 return '<tr>'+''.join('<td>'+html.escape(str(i))+'</td>'for i in a)+'</tr>'
def header(*a):
 return '<tr>'+''.join('<th>'+html.escape(i)+'</th>'for i in a)+'</tr>'
def code(x):return '<code>'+html.escape(str(x))+'</code>'
labels=['V40 运行版原图','V41 互动页临时修正','V42 正式重烘焙']
zones=[('face','主脸内区'),('smooth_cheek','双颊'),('nose','鼻尖'),('lip','嘴唇'),('chin','下巴'),('ear','双耳重用区')]
def compact(a,k='step_mean'):return format(a[k],'.3f')
def metric(name,key):return q['maps'][name]['regions'][key]
def slot(k,title,note):
 a=uv[k]
 return row(title,format(a['triangles'],','),a['size'],format(a['hit'],','),format(a['multi'],','),a['degenerate'],note)
def strip(text):return text.replace('::','')
s="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>基石少女 V42 · 面部底色与 UV 审计</title>
<style>
:root{color-scheme:dark;--ink:#ecf3ff;--muted:#b8c5d9;--line:#344457;--accent:#88e1d4;--warn:#efc590}
*{box-sizing:border-box}body{margin:0;background:#0c1522;color:var(--ink);font:16px/1.76 "Segoe UI","Microsoft YaHei UI",sans-serif}main{width:min(94%,1340px);margin:auto;padding:36px 0 65px}h1,h2{font-weight:620;line-height:1.35;letter-spacing:.015em}h1{font-size:clamp(29px,4vw,43px);margin:7px 0 14px}h2{font-size:clamp(22px,2.4vw,29px);margin:3px 0 12px}p{color:var(--muted);max-width:84ch;margin:8px 0 16px}header{margin:0 0 26px}small{color:var(--accent);font:600 13px/1.8 Consolas,monospace;letter-spacing:.12em}section{margin:26px 0;padding-top:22px;border-top:1px solid var(--line)}strong{color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:16px 0}figure{margin:0;background:#17263a;border:1px solid var(--line);overflow:hidden;border-radius:8px}figcaption{padding:10px 14px}img,canvas{display:block;width:100%;height:auto;background:#101724}figure button{display:block;width:100%;border:0;padding:0;cursor:zoom-in}
.highlight{margin:20px 0;background:#20283a;border-left:3px solid var(--warn);padding:14px 18px;color:#ffe4c2}button,summary{cursor:pointer}
.controls{display:flex;gap:10px;align-items:center;flex-wrap:wrap}button{color:var(--ink);background:#1b2a3d;border-radius:5px;border:1px solid #415873;padding:7px 13px;font:inherit}button.on{background:#98e2d6;color:#111a27;border-color:#98e2d6}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);overflow:hidden;border-radius:9px}
.stats span{background:#122033;padding:13px 20px;color:var(--muted)}.stats b{display:block;color:var(--accent);font:600 clamp(20px,2.85vw,33px)/1.5 Consolas,monospace}
.hint{color:var(--muted);font-size:14px}.scroll{overflow-x:auto;margin:12px 0}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:15px;text-align:right;font-variant-numeric:tabular-nums}td,th{padding:9px 12px;border-bottom:1px solid var(--line)}th{color:var(--accent);font-size:14px}td:first-child,th:first-child{text-align:left}pre,code{white-space:pre-wrap;overflow-wrap:anywhere;color:#e1e6fc;font:14px/1.6 Consolas,monospace}pre{background:#152339;border-radius:8px;padding:18px}a,summary{color:var(--accent);text-underline-offset:4px}dialog{background:#101a2a;border:1px solid #40536a;padding:8px;cursor:zoom-out;border-radius:8px}dialog img{max-height:88vh;max-width:94vw;width:auto}dialog::backdrop{background:#030913dc}
@media(max-width:660px){.grid,.stats{grid-template-columns:1fr}main{padding-top:18px}td,th{padding:8px}}
</style></head><body><main>
<header><small>KEYSTONE　/　V42　　FACE BASE COLOR</small>
<h1>把面部底色与动态阴影分开</h1><p>正式贴图取自恢复 V34 睑弧的 V42 运行版。保留原有面部 UV、五官颜色和下颌描边，烘焙阶段只让单份皮肤写入。下方三张均为未重编码的原始 PNG。请在主验收页查看同机位浏览器实渲。</p></header>
<div class="stats"><span><b>11,706</b>实际参与写入的皮肤三角面</span><span><b>99.923%</b>左右耳 UV 覆盖交并比</span><span><b>0</b>复烘与内嵌贴图的不同字节</span></div>
<section id="texture"><small>01　/　TEXTURE</small><h2>在同一 UV 坐标下观察</h2>
<p>点击整图可查看原始尺寸。使用区域按钮逐项检查。下方局部按最近邻放大，便于辨认像素间的真实变化。</p><div class="grid">"""
for j,n in enumerate(names):
 s+=f'<figure><button type="button" aria-label="查看{labels[j]}"><img id="map{j}" src="{tex(n)}" width="1024" height="1024" alt="{labels[j]}"></button><figcaption>{labels[j]}<br><span class="hint">1024 × 1024　·　RGB　·　{(site/n).stat().st_size/1024:.1f} KiB</span></figcaption></figure>'
s+='</div><div class="controls" id="tabs">'+''.join(f'<button type="button" data-i="{i}">{n}</button>'for i,n in enumerate(['耳部','双颊','鼻口','下颌','眼缘']))+'</div><div class="grid">'
for i,k in enumerate(labels):
 s+=f'<figure><canvas width="450" height="360" id="tile{i}"></canvas><figcaption>{k}</figcaption></figure>'
s+='''</div><span class="hint" id="coords"></span>
<div class="highlight">正式图仍保留眼眶、耳轮和唇线的美术明暗。皮肤着色由中性底色配合实时 SDF，避免固定高光跟着相机或转头滑动。不要把脸图当成 AO 再乘一次。</div></section>
<section><small>02　/　DIAGNOSIS</small><h2>把三个成因拆开</h2>
<p>重新读取 V41 排查时保存的四组烘焙控制结果，按 V42 运行版的 UV 有效像素取样。原图与本机 V41 源纹理、临时图与最新互动网页内嵌的 PNG 均逐字节吻合。以下列出每个控制实验的平均 RGB 绝对差，单位是 8 位 sRGB 码值。</p>
<div class="scroll"><table>'''
s+=header('控制组','面颊','鼻尖','嘴唇','下巴','耳部')
for label,k in [('原图 → 排除描边壳','jaw_effect'),('排除描边后 → 同时排除原脸','duplicate_effect'),('排除两者后 → 仅负 X 耳写入','double_ear'),('负 X 单耳 → 正 X 单耳','ear_sides')]:
 s+=row(label,*[compact(q['v41_controls'][k][j],'mae')for j in ('smooth_cheek','nose','lip','chin','ear')])
s+='''</table></div>
<p><strong>下颌描边。</strong> 原图去掉壳层，面颊和下巴的变化最明显，鼻尖变化很小。V42 保存并继续使用 Game_0012，仅在独立的后台烘焙进程排除整件，避免把实时轮廓误写到皮肤。</p>
<p><strong>重合脸。</strong> 旧烘焙脚本从 Game_0010 复制一个写入面，原对象仍参与光线计算。V42 只允许 V42_SKIN_ONLY 一个可渲染网格，原脸、发束、眼球与衣领均不参与底色烘焙。固定使用 F1 的中性造型。</p>
<p><strong>左右耳。</strong> 两耳各 976 个三角面。正 X 耳覆盖 24,723 个像素，负 X 耳覆盖 24,704 个，交集 24,704 个。保留临时版本的负 X 单侧写入，12 像素边缘扩展足以覆盖另外 19 个边缘采样点。无需重排 UV 或改变 SDF 对位。若未来需要单侧妆饰，应新增独立遮罩或单独拆分耳岛。</p>
<p><strong>光照解耦。</strong> 在 V40 运行版的两级着色路径中分别找到 21 mm 和 6.6 mm 范围的 AO。正式导出从唇峰肤色过渡节点直接取得颜色，用独立材质副本绕过 AO、法线与视线点积、法线与灯光点积、逆光和环境着色，再由 Cycles EMIT 写入。原立体描边和母版着色网络不变。</p>
</section><section>
<small>03　/　LOCAL MEASUREMENTS</small><h2>颗粒与不连续色块</h2>
<p>对每组区域取同一遮罩内水平与垂直相邻的像素对，求 RGB 绝对差的通道均值。此值也会响应有意的唇线和耳轮边缘。保留三张原图供目视判断，未对输出图进行锐化或模糊。</p><div class="scroll"><table>'''
s+=header('区域','采样像素','原图均值','临时均值','正式均值','原图 P95','临时 P95','正式 P95')
for k,l in zones:
 s+=row(l,format(metric(names[2],k)['count'],','),*[compact(metric(n,k),a)for a in ('step_mean','p95') for n in names])
s+='''</table></div><p>耳区 48,858 对相邻像素中，跨越 20 码值的样本对从原来的 7,398 对减少到临时版 847 对、正式版 729 对。双颊色阶中位数从临时版 RGB (233, 199, 201) 到正式版 (234, 199, 202)，保留原有柔和血色。</p><details><summary>区域范围与统计口径</summary><p>1024² 图，左上角为原点，实际使用三角形内部像素中心。耳区只统计两耳共同覆盖。主脸剔除耳岛。双颊为 505 &lt; y &lt; 653 且 95 &lt; |x−512| &lt; 260。鼻尖为 492 &lt; y &lt; 604 且 |x−512| &lt; 38。嘴唇为 625 &lt; y &lt; 674 且 |x−512| &lt; 62。下巴为 691 &lt; y &lt; 806 且 |x−512| &lt; 116。相邻值统计与窗口边界的详细实现见 Bake/audit.py。</p></details></section>
<section><small>04　/　UV & COLOR</small><h2>其他材质的重叠与颜色空间</h2><p>以各面角的活动 UV 做纹理空间三角形栅格检查。排除共边像素与退化面，按像素中心计算。多次覆盖可能源于镜像复用，只有多个写入结果不同时才会出现烘焙冲突。</p><div class="scroll"><table>'''
s+=header('区域','三角面','检查边长','覆盖像素','多重覆盖','UV 退化面','作用')
for a in [('FaceNeutral','皮肤，双耳原布局','sRGB'),('Iris','虹膜','sRGB'),('K48_Hair','主发','发流 UV'),('K47_Hair','刘海','发流 UV'),('K49_Hair','额角内衬','无 UV'),('Material_upper_body','PMX 上装','sRGB'),('Material_lower_body','PMX 下装','sRGB')]:s+=slot(*a)
s+='''</table></div>
<p><strong>面部。</strong> 单侧写入后，仍有两处像素中心被同侧或主脸微小重叠三角形重复覆盖。两次烘焙 PNG 完全一致，当前证据没有显示可见跳变。未更改原有 UV 和拓扑。</p>
<p><strong>虹膜。</strong> 两侧重叠 200,774 / 200,776，原 V40 脚本只烘焙正 X 一侧。沿用其金色中心与蓝紫渐变，动态反光交由实时着色器计算。高光叠加强度仍需在不同光向下复核。</p>
<p><strong>银发。</strong> 发流 UV 用于在顶点与片元着色阶段推断方向，未把左右发束同时烘入同一张明暗贴图。主发 UV 存在少量重叠与退化，额角内衬没有 UV。使用基于头部方向和法线的备用发向，避免内衬出现错误的发丝纹。HairSample.png 沿用为诊断资料。</p>
<p><strong>服装。</strong> 两张 4096² PMX 纹理与原始压缩包解出文件的 SHA-256 相同。服装已有的图案和绘制明暗只读取一次，不做双边烘焙。网页压缩版的清晰度以浏览器实际对比为准。</p>
<p><strong>参考工程。</strong> 已在 Blender 中检查佩丽卡与女管理员原文件。两者主脸都将 sRGB 彩色图接入 PBRToonBaseFace.001，内部公共女性面部 SDF 按非颜色数据读取。发色图用 sRGB，发向与参数图按非颜色读取。V42 同样把 FaceSDF 的 RG 通道留在线性数据域。没有将参考工程的节点视为游戏官方实现。</p>
<p>佩丽卡脸与发主网格分别为 2,413、11,584 个顶点，女管理员为 2,537、5,897 个，均包含自定义法线。V40 制作母版脸部拓扑的顶点数为 2,537，运行版 Game_0010 为 10,791 且有自定义法线。运行版主发采用发流 UV 与曲面法线。</p>
</section>
<section><small>05　/　REPRODUCTION</small><h2>如何复烘与核验</h2>
<p>正式图为 1024² RGB sRGB PNG，Cycles CPU 4 样本，固定种子 42，12 像素延边。运行版 Game_0010 第一个材质槽保留 V42_FaceNeutral 备选贴图节点，已打包且不连接到 Blender 原着色输出。正式图与下述重放、内嵌三者哈希相同。</p>
<pre>'''+q['maps'][names[2]]['sha']+'''</pre>
<p>复烘在重新打开的打包工程上改变相机、灯光与环境颜色。没有修改源工程。以下命令从 V42 目录运行，生成新的复核图到 Bake/recheck.png。正式重建命令及首次烘焙顺序见 Bake/README.md。</p>
<pre>blender -b --factory-startup --offline-mode --disable-autoexec -t 5 --python-exit-code 1 -P Bake/bake_face.py -- "基石少女-V42-游戏运行版.blend" recheck --challenged</pre>
<details><summary>输入与输出记录</summary><pre>'''
s+='\n'.join(n+'\n'+q['maps'][n]['sha'] for n in names)
s+='\nV41 网页 SHA-256\n'+q['old_web']['sha']+'\nV42 初次烘焙源副本\n'+b['sha256']+'\nV42 嵌图后复测工程\n'+r['sha256']
s+='''</pre></details><p class="hint">当前结论针对正式资产和烘焙过程。实时光影、抗锯齿、表情、移动中的变化需与实际浏览器画面合并验收。仅限个人学习研究，角色相关素材沿用原始权利人与许可。PMX 原作者宁嗲我叫那路多。</p></section>
</main><dialog><img alt="原始贴图"><span class="hint">点击关闭</span></dialog>
<script>
const images=Array.from(document.querySelectorAll('figure button img')),tiles=Array.from(document.querySelectorAll('canvas'));
const regions=[[0,760,330,264],[165,390,690,300],[322,452,380,285],[300,595,428,337],[205,282,320,240]];
const modes=Array.from(document.querySelectorAll('#tabs button'));let current=0;
function view(n){
 current=n;modes.forEach((b,i)=>b.classList.toggle('on',n===i));
 const [x,y,w,h]=regions[n];
 tiles.forEach((c,i)=>{const ctx=c.getContext('2d');c.width=450;c.height=Math.round(450*h/w);ctx.imageSmoothingEnabled=false;if(images[i].complete)ctx.drawImage(images[i],x,y,w,h,0,0,c.width,c.height)});
 document.getElementById('coords').textContent='原图取样　x '+x+'　y '+y+'　宽 '+w+'　高 '+h;
}
const modal=document.querySelector('dialog');
images.forEach((im,j)=>{im.onload=()=>view(current);im.parentElement.onclick=()=>{modal.firstElementChild.src=im.src;modal.showModal()}});
modal.onclick=()=>modal.close();modes.forEach((b,i)=>b.onclick=()=>view(i));view(0);
</script></body></html>'''
dest=p.parent/'Review/bake.html'
dest.parent.mkdir(exist_ok=True)
dest.write_text(s,encoding='utf-8')
print(dest,dest.stat().st_size)

