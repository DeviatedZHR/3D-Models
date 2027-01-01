from pathlib import Path
import numpy as np,json,base64,shutil,html,re
p=Path(__file__).resolve().parent;r=p.parents[1]
names=["基石少女-V40-制作母版.blend","基石少女-V40-游戏运行版.blend","基石少女-V40-Unity导出包.zip","基石少女-V40-参考模型技术分析.html","基石少女-V40-游戏化改造验收.html","基石少女-V40-连续动作对照.mp4","基石少女-V40-Unity迁移说明.md","基石少女-V40-独立归档.zip"]
def j(n):return json.loads((p/(n+'.json')).read_text('utf8'))
def frag(n):return (p/n).read_text('utf8')
def table(keys,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+str(s)+'</th>'for s in keys.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>'for c in row)+'</tr>'for row in rows)+'</tbody></table></div>'
refs={}
def shot(tag,n):
 key=tag+'-'+n
 refs[key]='data:image/png;base64,'+base64.b64encode((p/'stills'/tag/(n+'.png')).read_bytes()).decode('ascii')
 return key
Round=j('round');stats=Round['mesh'];frames=Round['frames'];source=j('source')
sel='face 正脸|eyes 双眼|front 正面|profile 侧面|angle 四分之三|back 背面|hair 后发|light 换光|wave 挥手|bow 鞠躬|lap 落座|seated 坐稳|rise 起身|hand 释手|walk 行走|look 视线|half 半眨|shut 闭眼|smile 微笑|doubt 疑惑|aa Aa|ee Ee|oh Oh'
cams={n:label for n,label in (v.split()for v in sel.split('|'))}
for n in cams:
 for v in ['A','B40','C40']:shot(v,n)
for v in ['Pure','Mid']:
 for n in ['front','face','angle']:shot(v,n)
for v in ['B40','Flex']:shot(v,'hold')
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>基石少女 · V40 游戏化改造验收</title>
<style>
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#0e1724;color:#deebf5;font:16px/1.78 "Microsoft YaHei UI",system-ui}main{max-width:1330px;margin:auto;padding:2% 3.5% 6%}h1,h2,h3,p{margin:0 0 14px}h1{font-size:clamp(34px,5vw,64px);line-height:1.3}h2{font-size:clamp(23px,3vw,32px);line-height:1.45;margin-top:40px;border-top:1px solid #3c5269;padding-top:21px}h3{margin-top:22px;font-size:19px;color:#abbeff}.sub,th,b,a{color:#89dfcd}a{text-underline-offset:4px}strong{color:#ffdaa6}.sub{font:600 13px/2.5 Consolas;letter-spacing:2px}.lede{max-width:930px;color:#bccde2;font-size:17px}nav,.row{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}nav a{padding-right:18px}button{border-radius:6px;border:1px solid #42536f;color:#d4e2fc;font:14px/1.7 inherit;font-size:14px;padding:7px 12px;background:#192637;cursor:pointer}button:hover,.on{background:#92e3d4;color:#101f32}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.grid figure{margin:0;background:#29384d;align-self:start}.grid figcaption{padding:8px 12px;background:#172336;border-top:2px solid #7ce3c7;font-size:14px}.grid figure:first-child figcaption{border-color:#ebc397}.grid figure:last-child figcaption{border-color:#a7baff}img,video{display:block;max-width:100%;height:auto}.grid img{width:100%;cursor:zoom-in}.info{padding:18px 22px;border-left:3px solid #f1c889;background:#1a283a;margin:16px 0}table{border-collapse:collapse;width:100%;font-size:14px;margin-bottom:12px;background:#142133}td,th{text-align:left;padding:9px 11px;border-bottom:1px solid #283d54}tr:hover{background:#203149}.scroll{overflow:auto}code{color:#b4d0fc;overflow-wrap:anywhere}summary{cursor:pointer;color:#89dfcd;margin:18px 0}small,footer{color:#98aec6}dialog{padding:8px;background:#25344b;border:1px solid #465c77;max-width:98vw;max-height:98vh}dialog img{max-height:93vh;cursor:zoom-out}dialog::backdrop{background:#07111bdd}#v{background:#111b2a;width:100%}video{max-height:80vh}#lab{scroll-margin-top:8px}#extra40 img{background:#2b3b52} @media(max-width:680px){body{font-size:14px}.grid{gap:4px}.grid figcaption{padding:4px;font-size:11px}th,td{padding:5px}section{overflow:auto}}
</style><main><div class=sub>KEYSTONE　/　40　　　BLENDER → FBX　　　24 FPS</div>
<h1>基石少女 · 游戏化改造验收</h1>
<p class=lede>高精母版和可回读的游戏模型已分离。主片动作、五官和手腿防穿通过本轮检查。转向时的衣料接触仍有明显缺口，进入引擎前还需要处理材质、渲染批次和独立动作的动态衣片。</p>
<nav><a href="#lab">三组实渲</a><a href="#film">动作</a><a href="#scale">资产</a><a href="#release-scan">碰撞</a><a href="#fix40">母版修正</a><a href="#extra40">独立录制</a><a href="#files">复测</a></nav>
<div id="lab"><div class=row id="tabs"></div><div class=grid id="stage"></div><p id="note"></p><small>点图查看原始尺寸。方向键切换视角。A 为未经 V40 局部修正的 V39.6 最终 E。B 和 C 继承了衣片修正。</small></div>
<div class=info><strong>先看眼睛和手。</strong> 眼睑、金瞳及脸型在三组里相近。银发高光边缘和薄发片的细度仍有区别。落座时原前襟穿手减少，F1058 胸前开襟和右掌仍相交。独立转步两手仍会切入裙侧。以上限制不能从小于 0.006 mm 的 FBX 回读误差推断出来。</div>
<h2 id="film">连续动作　/　F701–1276</h2><video id=v controls playsinline preload="metadata" src="基石少女-V40-连续动作对照.mp4"></video><div class=row id=seek></div>
<p>24 秒，24 fps，原速，无音频。视频与本页放在同一文件夹，可直接拖动时间轴或用上方按钮定位。A 取同一 E 版原有全段渲染，B 与 C 在相同正交机位、灯光与色彩管理下重新渲染。三列每帧都和源 PNG 对位检查。长凳为测试道具，不导入角色 FBX。</p>
<p>静态 C 从 Keystone.fbx、动态 C 从 Full.fbx 在新空场景导入。保持读回的网格、法线、UV、权重、形态和骨骼动画，重新接入 B 的 Blender 材质、非标准属性及头部光照坐标。比较主要检验几何与运动。下方另外展示直接导入的基础材质。</p>
<h3>中景与材质降级</h3><div id=budget class=grid></div><div class=row id=smalltabs></div>
<p>中景模型保留骨架、UV 和四权重，减面后饰品边缘及眼周锐度降低，未移植表情和姿态修正。原始 FBX 基础材质的银发偏白，脸颊更暗，反光方式不同。原始贴图可以保留，Blender 光影节点不会随 FBX 一同迁移。原图直出只作为导入诊断。</p>
<h2 id=scale>从两个控制骨架到一个导出骨架</h2>"""
page+=table('口径|V39.6 E|V40 制作母版|V40 LOD0|LOD0 回读|LOD1 试制',[
['角色网格三角面','521,265','521,265','142,455','142,454','72,090'],
['含曲线求值','778,697','778,697','同上','同上','同上'],
['骨骼','1,343','1,343','156','156','156'],['非基础形态','2,686','3,517','404','404','0'],['角色材质 / 槽名映射','66','66','64','64','64'],['文件 MB',round(source['39.6']['mb']/1e6,2),188.37,60.08,round((p/'unity/Keystone.fbx').stat().st_size/1e6,2),round((p/'unity/Keystone_LOD1.fbx').stat().st_size/1e6,2)]])
page+='<p>按 01 场景可渲染角色统计。高模 75 件非空网格，另有 236 件曲线参与求值。2,687 口径中的座垫形态已单列排除。母版新增 831 个离线衣压模式。角色运行版保留 131 件网格，83,118 顶点。材质数字按不同名称计，含未用槽，不等于实际绘制调用数。文件大小按十进制，前两列及 B 为 Blender 文件，后两列为 FBX。</p>'
a=j('survey');m=j('mesh');post=j('fit')
page+=table('部位|E 求值三角面|B 三角面|拟合 P95 · mm|局部峰值 · mm',[[a[i]['n'],a[i]['t'],m[str(i)][2],*post[str(i)].get('post',['—']*3)[1:]] for i in [10,12,538,539,559,844,848,849,938,940,941,944,946,951]])
page+='<p>拟合误差在降采样后的共同顶点上度量蒙皮前局部残差，不能当作高模到低模的表面距离。保留 PMX 衣物的原裁片和 UV。指定部位降低细分，映射到原面重心坐标。额角、手臂、下颌描边以及睫缘均需结合上方渲染判断。</p>'
page+='<p>V39.5 D 只用作动作量测参照。在 14 帧的腕、肩、躯干、足部 8 个标志点上，D 与 E 最大差 31.26 mm。V40 母版与 E 为 0。导出版使用 Root 水平位移、原骨盆垂直起伏和 83 根承接现有骨架功能的骨骼，头部并入身体层级。其余 72 根辅助骨包括银发 10 链 30 根、裙衣 14 链 28 根、袖和领巾 7 链 14 根。辅助骨先继承父级，主片以局部平移拟合，不具备自动弹簧求解。</p>'
page+='<details><summary>四权重单独试验与形态分类</summary><p>固定关节矩阵和初始顶点。仅在原有效权重超过四个的点上，将保留最大四权重并归一化的线性蒙皮与原权重比较。尚未引入分区骨或形态补偿。</p>'+table('网格|受影响点|均值 mm|P95 mm|峰值 mm',[[i,k,*[round(v,4)for v in vals]]for i,k,*vals in j('weights')])+'<p>来源键按首帧激活值、动作通道、驱动和部件初分。'+ '、'.join(k+' '+str(v)for k,v in source['39.6']['categories'].items())+'。候选未使用项保留在母版。运行版 38 条面部分件控制通道，含重复联动，另有 366 条带符号的主片残差。脸部可测试 15 项主控，LidArc 与 HappyLid 属于中间修正。完整清单见 SourceShapes.csv 与 Shapes.csv。</p></details>'
page+='<h2>空工程回读与导出风险</h2><p>全段 576 × 83,118 个顶点按世界坐标对位。位置峰值 %.6f mm，Root 峰值 %.6f mm。静态绑定峰值 %.6f mm。权重最大差为 %.6g，404 个形态名称与数量一致。银发回读时少了一片约 0.0168 mm² 的微小三角区域，少了三个 UV 角点，其他网格逐角 UV 最大差为 0。此处不能称拓扑逐面完全一致。</p>'%(max(x[1]for x in frames.values()),max(x[3]for x in frames.values()),max(x[3]for x in stats.values()),max(x[5]for x in stats.values()))
page+=table('单独回读|源帧|骨数|fps|骨点峰值 mm|水平净位移 m',[[k,str(a['start'])+'–'+str(a['end']),a['bones'],a['rate'],round(a['motion_mm'],6),round(float(np.linalg.norm(a['root_xyz_m'][:2])),3)]for k,a in j('clips').items()])
page+='<p>单段文件只传骨架。其配套的主片修正曲线另存 MorphCurves.json。Full.fbx 同时含全身、形态与根位移。已修复预三角化导致的曲线冻结、首姿误作绑定和自动连骨丢位移。正式版本用 X / −Y 骨轴。</p>'
page+='<h3>HOLD　/　F1344 独立转步</h3><div class=grid id=hold></div><p>两种方案使用同一独立动捕。第一种只继承父级，第二种重新模拟衣物，再基于分区权重求解辅助骨位移。没有载入主片修正曲线。右侧改善有限，左侧仍有较多交线，未用该试验替换正式方案。</p>'
page+=frag('extra/runtime.html')+frag('fix/section.html')+frag('extra/section.html')
page+='<h2 id=files>交接与下一次复核</h2><p>Blender 5.3.1，工程默认从 A 姿态检查。切到 701 播放主片，1301–1397 是运行版独立试验。原 PMX 上下装两张 4096 贴图与虹膜、面部底图已从 FBX 相对路径重新加载。着色通道和 SDF 候选见同目录的技术分析和 Unity 迁移说明。优先在 Generic 骨架上确认有符号修正与材质，再评估 Humanoid。暂未启动 Unity Editor，没有实时帧率数据。</p><footer>基石少女　/　宁嗲我叫那路多 · 白毛少女 PMX　/　参考素材与动捕权利归原作者。当前个人非商业学习使用，禁止再分发。V40 到此暂停。</footer></main><dialog id="viewer"><img id="big" alt="局部放大"></dialog>'
page+='''<script>
const bank='''+json.dumps(refs)+''',cams='''+json.dumps(cams,ensure_ascii=False)+''',q=x=>document.getElementById(x);
function paint(id,items){q(id).replaceChildren();for(const [key,txt] of items){const f=document.createElement('figure'),cap=document.createElement('figcaption'),im=new Image();im.src=bank[key];im.alt=txt;cap.textContent=txt;im.onclick=()=>{q('big').src=im.src;q('viewer').showModal()};f.append(cap,im);q(id).append(f)}}
function button(id,l,fn){const b=document.createElement('button');b.textContent=l;b.onclick=()=>{for(const s of q(id).children)s.className='';b.className='on';fn()};q(id).append(b)}
q('viewer').onclick=()=>q('viewer').close();
for(const [k,l]of Object.entries(cams))button('tabs',l,()=>paint('stage',[['A-'+k,'A　V39.6 E'],['B40-'+k,'B　V40 LOD0'],['C40-'+k,'C　FBX ＋ 恢复着色']]));
for(const k of ['angle','front','face'])button('smalltabs',cams[k],()=>paint('budget',[['B40-'+k,'近景模型'],['Mid-'+k,'中景试制'],['Pure-'+k,'FBX 原始基础材质']]));
paint('hold',[['B40-hold','仅骨架跟随'],['Flex-hold','独立求解衣片']]);q('tabs').firstChild.click();q('smalltabs').firstChild.click();
for(const f of [701,740,844,915,928,1000,1058,1065,1084,1192])button('seek','F'+f,()=>{q('v').pause();q('v').currentTime=(f-701+.12)/24});
for(const speed of [0.25,0.5,1])button('seek',speed+'×',()=>{q('v').playbackRate=speed;q('v').play()});
document.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight'].includes(e.key)||document.activeElement===q('v'))return;let a=Array.from(q('tabs').children),i=a.findIndex(b=>b.className==='on');a[(i+(e.key==='ArrowLeft'?-1:1)+a.length)%a.length].click()});
</script></html>'''
(p/'index.html').write_text(page,'utf8');print(len(page),len(refs),flush=True)

