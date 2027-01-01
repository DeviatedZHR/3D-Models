"""Create the offline motion report without modifying the evidence."""
from pathlib import Path
import json,html,csv,hashlib,gzip
p=Path(__file__).resolve().parent
r=p.parent/'Review'
j=lambda f:json.loads(f.read_text('utf-8-sig'))
m=j(r/'motion.json'); c=j(r/'contacts.json'); turn=c['turn']; w=c['web']
assert m['vertexPeakMM']==m['rootPeakMM']==m['fitDeltaPeak']==m['rawMatrixPeak']==m['rawDeltaPeakM']==m['fitCommonPeak']==m['commonVsFullMatrixPeak']==m['commonVsFullDeltaPeakM']==0
for version in ['42','43']:
 path=p.parents[1]/('V'+version)
 for k,f in [('controller','src/AnimationController.js'),('decoder','src/CharacterLoader.js'),('glb','assets/character.glb.gz')]:
  d=(path/'Site'/f).read_bytes()
  assert hashlib.sha256(gzip.decompress(d)if k=='glb'else d).hexdigest()==m['hashes']['v'+version][k],(version,k)
 assert hashlib.sha256((path/('基石少女-V'+version+'-游戏运行版.blend')).read_bytes()).hexdigest()==turn['projects'][version],version
def table(labels,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>'for k in labels)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>'for row in rows)+'</tbody></table></div>'
types=[('handSkirt','手与衣裙'),('cuffSkirt','阔袖与衣裙'),('sleeveWaist','长袖与外套'),('sleeveSkirt','长袖与内裙、侧裙')]
def vals(d,field):
 return [' / '.join(str(d[t+a][field] if field else d[t+a])for a in 'LR')for t,label in types]
intervals=[('full','全部',701,1276),('wave','挥手',719,784),('bow','鞠躬',813,883),('sit','坐下',900,958),('seated','坐稳',965,1021),('rise','起身',1029,1075),('transition','衔接',1076,1091),('walk','行走',1092,1246)]
seg=table(['动作','总帧数',*[n for t,n in types]],[[label+' '+str(x)+'–'+str(y),w[key]['frames'],*vals(w[key],'hitFrames')]for key,label,x,y in intervals])
key=table(['帧',*[n for t,n in types]],[[f'F{f}',*vals(d,None)]for f,d in c['markers'].items()])
fit=table(['帧','局部修正','有符号权重'],[[f'F{f}',d['name'],f"{d['percent']:.4f}%"]for f,d in m['checkFit'].items()])
views=[
 ('844-front','行礼','手指可辨，手与前襟未检出交线。画面右侧白色领巾与拇指附近仍有投影重合。'),
 ('893-front','动作衔接','画面右侧的左手被蓝前襟截断，拇指端局部露出。左手与衣裙的相交三角对计数达到主片峰值。'),
 ('915-front','坐下','双手被展开的外套遮挡，裙面出现不规则色块。单一正视图难以区分衣片遮挡与手部穿入。'),
 ('1000-front','坐稳','指尖落在裙面前方，右手附近有明显投影。此帧手与裙面无交线，不能据此判定掌心已经压实。'),
 ('1058-front','起身','白裙前片有明显折面，左手被领巾部分遮挡。两只手与衣料均有几何交线。'),
 ('1058-detail','起身侧视','左手指与领巾、前襟重叠，外衣和白裙交接处可见不连续的蓝白色块。'),
 ('1065-front','膝上折面','前裙横向翘起，腰际出现尖折。左手与衣裙相交三角对已减少到 18，右手归零。'),
 ('1065-detail','前片侧视','前裙受压后形成明显硬折。侧视下指端仍靠近白裙外沿。'),
 ('1082-front','起身转行走','白裙外侧与蓝前襟在画面左侧形成缺口，右手交线局部仍在。'),
 ('1192-front','行走','前襟挡住部分右腕，手指轮廓基本完整，两手均未检出与三片衣裙的交线。'),
 ('1192-detail','右袖近景','袖口与腰侧为 68 对相交三角，手掌边缘仍清楚。此数值不能解释为 68 处可见穿模。'),
 ('1344-front','独立转身','左右腕部与大衣侧襟交叠，画面左侧可见手掌被蓝布截断。'),
 ('1344-detail','独立转身侧视','近侧手掌、部分袖口陷入侧裙，指尖从下缘露出。侧裙下缘另有尖齿状轮廓。')]
shots=''
for n,title,desc in views:
 src='Contact/'+n+'.png';assert (r/src).is_file()
 shots+=f'<figure><a href="{src}"><img width="900" height="690" src="{src}" loading="lazy" alt="{title}"></a><figcaption><b>F{n.split("-")[0]} · {title}</b><p>{desc}</p></figcaption></figure>'
links=''.join(f'<a href="{path}">{txt}</a>'for path,txt in [('motion.csv','逐帧动作'),('motion.json','解码与哈希'),('contacts.csv','逐帧衣层'),('contacts.json','分段统计'),('hold_turn.csv','独立转身')])
body=f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>基石少女 V43 · 动作与衣层复核</title><style>
*{{box-sizing:border-box}}body{{margin:0;color:#edf3ff;background:#101725;font:16px/1.75 "Segoe UI","Microsoft YaHei",sans-serif}}main{{max-width:1190px;margin:auto;padding:4%}} h1,h2,h3,p,figure{{margin:0}}header{{border-top:2px solid #93ddcf;padding:22px 0}} header small,b,a{{color:#95e0d2}} h1{{font-size:clamp(26px,4vw,45px);line-height:1.4;margin:.2em 0}} h2{{border-top:1px solid #405069;margin:2em 0 .7em;padding-top:.7em;font-size:24px}}h3{{font-size:18px;margin:1em 0 .35em}}p{{color:#c2cfe3;margin:.45em 0}}.warn{{color:#f7db98}}.grid,.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,415px),1fr));gap:20px}}.stats{{grid-template-columns:repeat(auto-fit,minmax(min(100%,205px),1fr))}}.stats div,figure{{background:#1b273c}}.stats div,figcaption{{padding:16px}}.stats strong{{font-size:25px;display:block}}img{{width:100%;height:auto;background:#344258;display:block}}.scroll{{overflow:auto;margin:.75em 0}}table{{width:100%;border-collapse:collapse;text-align:left;white-space:nowrap;font-variant-numeric:tabular-nums}}td,th{{padding:8px 13px;border-bottom:1px solid #384458}}thead{{background:#222f48}}nav{{display:flex;gap:22px;flex-wrap:wrap}}.note{{font-size:14px;color:#a4b7cf}}summary{{cursor:pointer}}summary:hover{{color:#95e0d2}}
</style><main><header><small>基石少女　/　V43　/　动作回归</small><h1>动作保持，衣层接触仍需修正</h1><p>对比 V42 与 V43 的完整网页动作数据。原有骨轨、根运动及有符号形变保持一致。独立转身仍能看到袖口与侧裙交叠。</p></header>
<div class="stats"><div>源动作 · 24 fps<strong>F701–1276</strong>576 帧</div><div>配对蒙皮顶点<strong>{m['vertexFramePairs']:,}</strong>最大坐标差 0 mm</div><div>负权重样本<strong>{m['negative']:,}</strong>共 {m['fitSamples']:,} 个系数</div><div>水平根位移<strong>{m['full']['xyM']:.4f} m</strong>行走段 {m['walk']['xyM']:.4f} m</div></div>
<h2>01　动作和修正保真</h2><p>用两版站点的 CharacterLoader、AnimationController 读取实际 GLB、full.gz 和 motion.gz，调用 raw、poseMatrices 与 deform，在 CPU 上按网页四权重蒙皮公式重建世界坐标。对每帧比较全部 {m['vertices']:,} 个拆点、156 根骨骼和 366 条 Fit，误差使用 Float32 输出。F719–883 常用包也与完整包逐帧交叉核对。</p>
<p>两版骨矩阵、根轨迹、形变偏移和蒙皮结果的最大差值均为零。GLB 仅从索引中移除 Game_0560 和 Game_0561 的 104 个悬空锁骨高光三角面，三角面数从 142,455 变为 142,351。移除这两项后的索引次序一致。F{m['waveHeightFrame']} 左腕比左肩关节高 {(100*m['waveHeightM']):.2f} cm。全片 Fit 正值 {m['positive']:,} 个、负值 {m['negative']:,} 个、零值 {m['zero']} 个。常用 165 帧中保留 {m['negativeCommon']:,} 个负值。</p>{fit}
<p class="note">本项测量针对预烘焙动作数据。浏览器的 GPU 精度、实时叠加的注视表情、UI 状态和光照效果需在运行页面另测。</p>
<h2>02　衣料和人体的独立检查</h2><p>下表按角色自身的左 / 右，统计每段至少有一对三角面相交的帧数。完整段包含动作之间的过渡。整段左右手对双腿、贴身内层均为 0 帧检出。衣裙、腰侧仍有交叠，其中包括被覆盖的内部接缝。</p>{seg}
<p class="warn">手与衣裙相交集中在坐下、起身和行走。手与衣裙、袖口与衣裙需要分开看。长袖与外套还包含肩缝附近的交线。这里的计数不表示穿透深度，也不等于屏幕上看得见的穿模点数。</p>
<details><summary>查看关键帧逐项相交三角对数</summary>{key}</details>
<p class="note">以腕关节指向中指根的静置方向，距腕 15 mm 以外的顶点占多数的三角面作为手区。对 0844、0848 手区分别与 0849 双腿、0850 内层和 0940、0944、0946 衣裙进行 BVH 检测。阔袖取 0941、0942，长袖取 0938、0939。坐姿看不到的夹层和擦边接触也可能计入。没有切线交会并不能排除完全包埋。</p>
<h2>03　独立转身</h2><p>网页主包止于 F1276。另从两版游戏运行版 Blender 工程直接求值 F1301–1397，共 97 帧。13 个局部网格的坐标最大差 {turn['maxVertexDeltaMM']:.4f} mm，左手与前臂相对首帧的最大位移 {turn['maxLeftHandTravelMM']:.1f} mm。两版交线计数一致。左右手与衣裙均有 97 帧相交，F1344 分别为 432 / 174 对。左右手对腿及贴身内层均未检出交线。</p>
<h2>04　局部实渲复核</h2><p>以下为 V43 游戏运行版的 Blender Cycles 实渲，按动作跟随双腕取景。镜头使用正交投影、8 样本并降噪，重点检查大块遮挡和接触关系。可点开原图。着色效果以 Three.js 运行页面为准。</p>
<div class="grid">{shots}</div>
<h2>05　复核数据</h2><nav>{links}</nav><p class="note">建议下一阶段优先处理转身的双侧袖口和侧裙，再处理坐起时前裙硬折、指端接触和抬手释放。保留现有根轨迹和手臂空间幅度。</p></main></html>"""
(r/'Motion.html').write_text(body,'utf8')
print(len(views),'views linked',len(body),'characters')
