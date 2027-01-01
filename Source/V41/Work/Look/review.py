from pathlib import Path
from html import escape
import json,csv,base64,hashlib,re,sys
p=Path(__file__).resolve().parent
L=p.parents[1]/'Project/Assets/Keystone/Look'
S=L.parent/'Source'
V=json.loads((p/'views.json').read_text())
SLOTS=json.loads((p/'SlotProbe.json').read_text())
for n,d in V.pop('source').items():
 assert hashlib.sha256((L/n).read_bytes()).hexdigest()==d
assert SLOTS['Full']['renderers']==SLOTS['Keystone']['renderers']
profiles=json.loads((L/'Profiles.json').read_text('utf8'))['entries']
M=list(csv.DictReader((S/'Materials.csv').read_text('utf-8-sig').splitlines()))
assert len(M)==len(profiles)==64
assert all(len(s.split(','))==8 for s in (S/'Materials.csv').read_text('utf-8-sig').splitlines())
assert {n for _,(mat,v,loc) in SLOTS['Full']['renderers'].items()for j,n in enumerate(mat)if j in loc}==set(r['slot']for r in M)
def guid(q):
 return re.search('guid: ([0-9a-f]{32})',Path(str(q)+'.meta').read_text()).group(1)
for img in (S/'Textures').glob('*.png'):
 f=Path(str(img)+'.meta').read_text()
 assert 'sRGBTexture: '+str(int(img.name!='FaceSDF.png'))in f and 'textureCompression: 0'in f and 'maxTextureSize: '+str(int.from_bytes(img.read_bytes()[16:20],'big')) in f
for m,r in zip(M,profiles):
 assert r['slot']==m['slot']
 for i,layer in enumerate(['Basic','Toon']):
  a=L/layer/(m['slot']+'.mat');s=a.read_text()
  assert 'm_Name: '+r['slot']+'\n'in s and guid(L/'Keystone41.shader')in s
  for k,n in [('_Slot',r['id']),('_Family',r['family']),('_Style',i),('m_CustomRenderQueue',r['queue'])]:
   assert k+': '+str(n)+'\n'in s,(k,n,m)
  if m['sRGB_RGB']:assert guid(S/'Textures'/m['sRGB_RGB'])in s
  if m['layer']=='Face':assert guid(S/'Textures'/'FaceSDF.png')in s
used=set()
def pic(n,caption):
 a=V[n];w,h=a['size'];b=(p/'frames'/(n+'.png')).read_bytes()
 assert hashlib.sha256(b).hexdigest()==a['sha256']
 assert n not in used
 used.add(n)
 return f'<figure><button title="点击放大" aria-label="{caption}"><img src="data:image/png;base64,{base64.b64encode(b).decode()}" loading="lazy" width="{w}" height="{h}" alt="{caption}"></button><figcaption>{caption}</figcaption></figure>'
def group(l,num=2):return f'<div class="cards c{num}">'+''.join(pic(*k)for k in l)+'</div>'
def row(l,cols='td'):return '<tr>'+''.join('<'+cols+'>'+escape(str(c))+'</'+cols+'>'for c in l)+'</tr>'
page="""<!doctype html><html lang=zh-Hans><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>基石少女 V41 · 材质复核</title>
<style>
:root{color-scheme:dark;--fg:#f1f3fb;--hint:#b8c5d7;--ice:#79ded7;--line:#29425a}
*{box-sizing:border-box}body{margin:0;background:#0c1522;color:var(--fg);font:16px/1.7 "Segoe UI","Microsoft YaHei",sans-serif}
main{width:min(95%,1320px);padding:44px 0 100px;margin:auto}h1,h2{font-weight:630;letter-spacing:.03em;line-height:1.25}h1{font-size:clamp(29px,4vw,48px);margin:11px 0 18px}h2{font-size:clamp(21px,2.3vw,31px);margin:0 0 12px}section{border-top:1px solid var(--line);padding-top:30px;margin-top:36px}
p{color:var(--hint);max-width:80ch;margin:10px 0 20px}b{font-weight:600;color:#edf2ff}header small,section small{font:600 13px/2.5 Consolas,monospace;letter-spacing:.13em;color:var(--ice)}aside{color:#ffe6b0;border-left:3px solid #ebc583;background:#222536;padding:12px 20px;margin:18px 0}
nav{display:flex;gap:10px 24px;flex-wrap:wrap}a,summary{color:var(--ice);text-decoration-thickness:1px;text-underline-offset:.32em}summary{cursor:pointer;padding:12px 0}
.cards{display:grid;gap:14px;margin:17px 0;grid-template-columns:repeat(2,minmax(0,1fr))}.c3{grid-template-columns:repeat(3,minmax(0,1fr))}.c4{grid-template-columns:repeat(4,minmax(0,1fr))}
figure{margin:0;background:#152333;border:1px solid var(--line);border-radius:10px;overflow:hidden}figure button{padding:0;cursor:zoom-in;display:block;width:100%;border:0;background:#27374a}img{display:block;width:100%;height:auto}figcaption{padding:9px 14px;color:#d8e6f4;font-size:15px}
dialog{padding:0;max-width:96vw;max-height:96vh;margin:auto;border:1px solid #5a849a;border-radius:9px;cursor:zoom-out;background:#101c2b}dialog img{width:auto;max-width:95vw;max-height:87vh;object-fit:contain}dialog div{padding:10px 16px}dialog::backdrop{background:#040b14df}
table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:14px;text-align:left}th,td{padding:8px 13px;border-bottom:1px solid var(--line)}td{color:#cad6e4}th{color:var(--ice)}.scroll{overflow:auto}code{color:#c8edf2;font:14px Consolas,monospace}footer{color:#8c9eb4;font-size:13px;margin-top:20px}
@media(max-width:850px){.c3,.c4{grid-template-columns:repeat(2,minmax(0,1fr))}main{padding-top:20px}}@media(max-width:560px){.cards{grid-template-columns:1fr}figcaption{font-size:14px}}
</style><main>
<header><small>KEYSTONE　/　41　　 LOOK DEVELOPMENT</small><h1>基石少女 · 着色与动作复核</h1>
<aside>以下画面由 Windows D3D11 WARP 软件光栅器实际绘制。Unity Editor、URP 管线、Unity 蒙皮和真机性能仍待实测。</aside>
<p>在空白 Blender 场景回读 V40 的 Keystone.fbx 与 Full.fbx，按每帧实际蒙皮和形态求值，把三角面、角法线、UV 与头部基向量送入 V41 的着色代码。各组保持几何和取景一致，点击任意图可查看原始尺寸。</p>
<nav><a href="#base">全身</a><a href="#light">面部与光向</a><a href="#blink">眼睛与视线</a><a href="#hair">银发</a><a href="#coat">衣装</a><a href="#motion">动作局部</a><a href="#trace">材质清单</a></nav></header>
"""
page+=group([('hero0','F1　基础材质 · 同一主光'),('hero1','F1　风格化材质 · 同一主光')])
page+="""
<section id="base"><small>01　/　SILHOUETTE</small><h2>先看整体轮廓与明暗</h2>
<p>固定白色方向光，方位 −27°、仰角 31°。只绕角色旋转正交相机，无后期、运动模糊、额外轮廓板或景深。侧视与背面可检查发束厚度、饰品和光羽的遮挡。</p>"""
page+=group([('body'+str(i),c)for i,c in enumerate(['正面　0°','斜侧　45°','侧面　90°','背面　180°'])],4)
page+="""</section><section id="light"><small>02　/　HEAD-SPACE SHADOW</small><h2>侧光落到哪边，由头部朝向决定</h2>
<p>以头、脊柱与左右上臂的绑定矩阵校准头部方向。将主光投到头部水平面，按光向选择原 UV 与镜像 UV 的面部阴影场。鼻梁中轴保留柔和的法线包裹。先固定左侧光，仅切换阴影场混合量，再保持相机和头部不动，转动主光。</p>"""
page+=group([('sdf0','左侧光 −82°　法线基线 · 混合 0'),('light0','左侧光 −82°　RG 面部阴影场 · 混合 0.67')])
page+=group([('light1','近正光　−12°'),('light2','右侧光　+82°'),('light3','近逆光　+171°')],3)
page+="""<p>左右侧光时，脸颊阴影分区与发束明暗随光向交换。暗部保留虹膜色彩。鼻翼和面颊近看仍有中性底图的颗粒，主光统一分区不能代替逐束刘海投影。当前没有额外灯、屏幕空间环境遮蔽或阴影贴图。</p>
</section><section id="blink"><small>03　/　EYE RESPONSE</small><h2>虹膜层次与眨眼过程</h2>
<p>虹膜保留原色图的金色中心、外缘、渐变和小亮点，额外反射受半角向量影响。睫线、眉毛、眼白和颏缘保留各自材质。近看金色瞳芯与烘焙反光仍有部分重叠。</p>"""
page+=group([('eye0','基础材质　F1'),('eye1','风格化材质　F1')])
page+=group([('face'+str(f),str(f)+'　'+t)for f,t in zip([710,712,713,714,715,717,744,935,1090],['眨眼前','下合','闭合','复睁开始','复睁中段','复睁后','向左看','垂视','向右看'])],3)
page+="""<p>各图取自 Full.fbx 的真实时间点，特写相机跟踪头部平移，保留实际朝向。上排和中排是同一次眨眼的六个时刻，时间间隔不完全相等。下排的眼神还受到低头、刘海和眼睑遮挡影响。</p>
</section><section id="hair"><small>04　/　SILVER HAIR</small><h2>分区发流与侧后层次</h2>
<p>银发主束与前发保留原几何和光滑法线。以 UV 的 V 向导数及头部向下方向估计发流，用半角向量控制双瓣高光。没有有效 UV 的内衬回退到曲面下行方向，降低高光强度。此组保持方位 43°、仰角 30° 的同一盏光。</p>"""
page+=group([('hair0','−47°　贴脸发束'),('hair1','+35°　银星与分缝'),('hair2','+135°　后脑与后颈')],3)
page+="""<p>可见暗侧大束的反光仍较整齐，局部发梢间的窄缝和背面叠片需在 Unity 的实际取样、阴影和抗锯齿条件下复查。此次没有额外叠加发片。</p>
</section><section id="coat"><small>05　/　CLOTH & HARDWARE</small><h2>把纹理细节和反光分开</h2>
<p>上下装使用 PMX 原 4096² 色图，保持 UV、缝线、肩袖标、镶边和褶皱底色。蓝布、轻缎、皮革和金属分别调节反射宽度、方向与亮暗层次。金属反射目前使用解析明暗带，光羽采用三层透明排序。</p>"""
for n,note in [('neck','领巾、肩标与金属扣'),('pmx','前襟、裙面与包边'),('boots','袜口以下与鞋面')]:
 page+=group([(n+'0','基础材质　'+note),(n+'1','风格化材质　'+note)])
page+="""</section><section id="motion"><small>06　/　CONTACT</small><h2>在动作里检查材质和接触</h2>
<p>局部镜头按手腕位置取景。F1057 与 F1058 用同一方位连续观察，F1065 转到另一侧看白裙。后裙边和腰侧仍有细尖轮廓，F1065 前片存在明显的硬折，额外的着色明暗会让折面更加可见。这些图没有给出碰撞深度，也不能据此断定穿入人体。</p>"""
page+=group([('zone'+str(f),'F'+str(f)+'　'+n)for f,n in zip([750,844,915,928,1000,1057,1058,1065,1082,1192],['挥手 · 肩袖','鞠躬 · 腕部','坐下 · 内外袖','坐下 · 另一侧','坐稳 · 双手','起身 · 前襟','起身 · 腕部','起身 · 白裙硬折','过渡 · 腰侧','行走 · 后摆和袖口'])])
assert set(V)==used
page+="""</section><section id="trace"><small>07　/　MATERIAL AUDIT</small><h2>64 种材质 · 两套预设</h2>
<p>两份 FBX 各有 131 个网格，Blender 回读均得到 168 个槽位引用，包含 Game_0970 的 2 个空闲槽。去重后实际参与三角面输出的材质为 64 种。两套共 128 个 Unity 材质文件，已离线核查名称、预设编号、渲染队列、Shader 与纹理引用。Unity 中的重建器会再核对导入结果。</p>
<details><summary>逐项查看材质、纹理与参数</summary><div class=scroll><table>"""
page+=row(['槽位','来源','色图或 sRGB 色值','粗糙度','金属度','反射强度','队列'],'th')
for m,r in zip(M,profiles):
 page+=row([m['slot'],m['source'],(m['sRGB_RGB'] or '#'+m['tint_sRGB'])+(' + FaceSDF.png'if r['family']==2 else ''),m['roughness'],m['metallic'],r['sheen'],r['queue']])
page+="""</table></div><p>原始贴图以 sRGB 解码。FaceSDF 作为线性数据读取 RG 两通道。其余两张参考图 HairSample、T_actor_endminf_face_01_D 仅保留源文件，未覆盖当前银发和面部底色。轮廓材质只作用于原有下颌轮廓壳。</p></details>
<details><summary>本地参考工程与法线抽查</summary><div class=scroll><table>"""
page+=row(['工程','对象','顶点','自定义法线','夹角 P50','夹角 P95'],'th')
J=json.loads((p/'LookProbe.json').read_text())
for k,n,note in [('P','S_actor_pelica_','佩丽卡'),('F','S_actor_endminf_','女管理员'),('K','Game_','V40 运行版')]:
 for short in (['0010','0538','0539']if k=='K'else ['face_01_lod0','hair_01_lod0']):
  obj=J[k]['objs'][n+short]
  page+=row([note,n+short,obj['verts'],'有'if obj['cust']else '无',str(obj['direction'][1])+'°',str(obj['direction'][2])+'°'])
page+="""</table></div><p>统计对象数据中的角法线与多边形面法线夹角，不能作为美观程度评分。两个参考工程的主要脸部和头发材质都连接至 PBRToonBaseFace.001、PBRToonBaseHair 节点组。V40 主发和刘海 UV 三角形非退化占比为 99.67% 与 99.94%。没有移植参考角色的材质包或发型，也未将这些 Blender 节点认定为游戏官方实现。</p></details>
<details><summary>离线验证范围与复现条件</summary>
<p>图片由 <code>Work/Look/gallery.py</code> 调用系统 D3D11 WARP 渲染，<code>views.json</code> 记录相机、主光和文件摘要。原样读取 <code>Radiance.hlsl</code> 的顶点与片元入口，使用 D3DCompiler 47 编译至 Shader Model 5。以测试代码替代 Unity 的输入宏、空间变换、主光和相机查询，使用线性计算、sRGB 输出、4× MSAA。没有运行 Unity 的 ShaderLab、URP 光照循环、FBX 导入器、Animator、BakeMesh、透明排序或实际设备性能测试。</p>
<p>当前导入测试仍需重点检查角色负形态、法线、贴图导入、透明层和不启用抗锯齿时的细发。三个头部相关网格使用每对象参数块传入动态朝向，需要在 Unity 中实测批次影响。所有素材限本地个人学习研究。</p></details>
</section><footer>KEYSTONE　·　V41　　　PRIVATE STUDY　　　FBX / HLSL / D3D11 WARP</footer>
<dialog><img alt=""><div></div></dialog></main>
<script>
const modal=document.querySelector('dialog');
for(const b of document.querySelectorAll('figure button'))b.onclick=()=>{const x=b.firstElementChild;modal.firstElementChild.src=x.src;modal.lastElementChild.textContent=x.alt+'　·　点击关闭';modal.showModal()};
modal.onclick=()=>modal.close()
</script></html>"""
out=p.parents[1]/'Review/looks.html'
out.parent.mkdir(exist_ok=True)
out.write_text(page,'utf8');print('PASS',len(used),'PNG',out.stat().st_size)

