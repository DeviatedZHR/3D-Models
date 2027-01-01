"""Create a reusable self-contained offline clip report, with no Unity performance claims."""
from pathlib import Path
import json, math
p=Path(__file__).resolve().parent
def read(name):return json.loads((p/(name+'.json')).read_text('utf-8-sig'))
m=read('clips');cap=read('summary');src=read('raw');att=read('Attributes');hold=read('HoldCompare')
roundtrip=read('BlenderRoundtrip/MeshAudit');fault=read('FaultInjected/MeshAudit')
allclips=m['samples'];clips={k:v for k,v in allclips.items()if 'after'in v}
labels={'Wave':'挥手','Bow':'鞠躬','Sit':'坐下','Seated':'坐稳','Rise':'起身','Walk':'行走','HoldShuffle':'独立转身','HoldCloth':'衣物变体'}
n=sum(v['frames']for v in clips.values())
rms=math.sqrt(sum(v['frames']*v['after'][0]**2 for v in clips.values())/n)
def peak(key):return max(v[key]for v in clips.values())
def peak2(key):return max(max(v[key])for v in clips.values())
def pair(X,d=1):return ' / '.join(f'{x:.{d}f}'if x!=None else '—' for x in X)
def text(s):out.append(s)
def table(head,rows):
 text('<div class="cliprows"><table><thead><tr>'+''.join('<th>'+k+'</th>'for k in head)+'</tr></thead><tbody>')
 for row in rows:text('<tr>'+''.join('<td>'+str(v)+'</td>'for v in row)+'</tr>')
 text('</tbody></table></div>')
out=[]
text('''<section id="clips41" lang="zh-CN" aria-label="独立动作离线复验">
<style>
#clips41{color-scheme:dark;background:#101825;border:1px solid #2d4055;border-radius:14px;max-width:1440px;margin:1.5em auto;color:#eef3fa;font:16px/1.74 "Segoe UI","Microsoft YaHei",sans-serif;padding:clamp(16px,3vw,40px);font-variant-numeric:tabular-nums}
#clips41 *{box-sizing:border-box}#clips41 p{color:#c1cfe2;margin:.6em 0 1.1em}#clips41 b,#clips41 .cy{color:#89e7dc}#clips41 .amber{color:#ffd699}
#clips41 .pill{font-size:13px;color:#84e5dc;letter-spacing:.1em}#clips41 .cliprows{overflow:auto;margin:.8em 0 1.2em}#clips41 table{border-spacing:0;background:#172334;border:1px solid #314459;width:100%;border-collapse:collapse;font-size:14px}
#clips41 th,#clips41 td{padding:.5em .78em;text-align:right;border:0;border-bottom:1px solid #2a3b4d;white-space:nowrap;color:#dde7f6}
#clips41 th{background:#22354b;color:#b7cae4;font-weight:500}#clips41 th:first-child,#clips41 td:first-child{text-align:left;color:#fff}
#clips41 h2{font-size:clamp(24px,3vw,36px);color:white;line-height:1.3;margin:12px 0 16px}#clips41 h3{font-size:22px;color:white;line-height:1.5;border-top:1px solid #35485f;margin:1.4em 0 .8em;padding-top:.8em}
#clips41 .cliptiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(164px,1fr));gap:12px;margin:1em 0}#clips41 .cliptiles div{border-radius:8px;background:#1a2a40;padding:13px 16px;font-size:13px;color:#a9bed6}#clips41 strong{display:block;font-size:22px;line-height:1.45;color:#e5faff}
#clips41 details{border-top:1px solid #35485f;padding:14px 0 0;margin:20px 0 0}#clips41 summary{color:#94e9df;cursor:pointer;font-weight:bold}
#clips41 .bar{display:inline-block;vertical-align:middle;height:7px;min-width:1px;border-radius:10px;background:#d3aa77;margin-right:10px}#clips41 .foot{font-size:13px}
#clips41 .cplot{display:block;background:#142235;border-radius:9px;width:100%;height:auto;margin-top:16px}
</style><div class="pill">V41　/　BLENDER · FBX　/　24 FPS</div><h2>独立动作能否复现 Full？</h2>''')
text(f'''<p>在 Blender {m["blender"]} 清空场景后导入 Full.fbx，逐帧保存骨骼、形态系数与蒙皮后世界坐标。每段测试都重新导入 Keystone.fbx，挂接对应 FBX 的骨架 Action，先只播放骨骼，再将 MorphCurves.json 的 378 条曲线按原始帧号与正负值恢复，逐帧线性插值。<span class="amber">本节是 Blender 回读实测。Unity 的动画导入、C# 曲线接入、BakeMesh 和实际播放仍需在 Editor 复验。</span></p>
<div class="cliptiles"><div>六段主动作<strong>{n} 帧</strong>{n*m["vertices"]:,} 个逐顶点比较</div><div>只播骨骼 · 最大偏差<strong>{max(v["before"][1]for v in clips.values()):.3f} mm</strong>缺失局部形态与表情</div><div>恢复曲线 · 最大偏差<strong class="cy">{max(v["after"][1]for v in clips.values()):.6f} mm</strong>全样本 RMS {rms:.6f} mm</div><div>Full 水平净位移<strong>{m["fullRootNetMetres"]:.6f} m</strong>Walk {clips["Walk"]["rootNetMetres"]:.6f} m</div></div>''')
rows=[]
for k,d in clips.items():
 b,a=d['before'],d['after']
 rows.append([labels[k]+' · '+k,str(d['first'])+'–'+str(d['last']),d['frames'],f'{d["rootNetMetres"]:.5f}',f'<span class="bar" style="width:{b[1]/3:.1f}px"></span>{b[1]:.2f}',f'{a[0]:.6f}',f'<b>{a[1]:.6f}</b>',f'{d["activeNegativeSamples"]:,}'])
table(['独立片段','源帧','样本','根净移 m','仅骨骼峰值 mm','恢复 RMS mm','恢复峰值 mm','负值样本'],rows)
text(f'''<p>比较同名同序网格的 {m["vertices"]:,} 个顶点，覆盖 {m["geometry"]} 件网格。未按每帧重新居中。156 根骨骼的最大位置差为 {peak("boneMax_mm"):.6f} mm，Root 最大偏差 {peak("rootDiff_mm"):.6f} mm。404 个形态通道逐一核对，表情及其他非 Fit 通道相对 Full 的峰值差为 {peak("facePctPeak"):.7f} 个百分点。手指区域以指骨累计权重 ≥ 50% 划分，左右各 3,297 与 3,295 点。</p>''')
rows=[]
for k,d in clips.items():rows.append([k,*[pair([v*1000 for v in d[key]],2)for key in ('fingerPeak_mm','cuffPeak_mm','solePeak_mm')],f'{max(d["cuffMaxStep_mm"]):.1f} · F{d["cuffMaxFrame"]}'])
table(['部位峰差 · 左 / 右','手指 μm','阔袖 μm','鞋底 μm','袖口最大单步 mm'],rows)
text('''<p>最后一列取去除根平移后的袖口顶点最大单帧位移，包含正常摆动。判断跳变须结合相邻帧的轨迹，优先观察 F725 挥手和 F940 落座。前三列对照 Full 同帧，衡量迁移时是否引入额外偏差。</p>''')
text('<h3>支撑脚和双手分别检查</h3>')
w=list(read('samples_Walk').values());N=len(w)
text('<svg role="img" aria-label="行走双足逐帧贴地平移及手部交线" class="cplot" viewBox="0 0 960 250">')
def x(i):return 106+812*i/(N-1)
for y in [0,5,10,15,20]:
 py=146-y*5.5;text(f'<path stroke="#3a4b60" stroke-width="1" d="M104 {py}H919"/><text fill="#aebfda" x="85" y="{py+4}" text-anchor="end" font-size="13">{y}</text>')
text('<text x="18" y="22" font-size="14" fill="#cadaef">毫米 / 帧</text>')
for i,(name,c) in enumerate([('左','#72e5d3'),('右','#e9b077')]):
 text(f'<text x="{659+131*i}" y="22" font-size="14" fill="{c}">{name}脚接地平移</text><text x="15" y="{179+22*i}" font-size="13" fill="{c}">{name}手交线</text>')
 code='';active=False
 for j,r in enumerate(w):
  val=r['foot'][i][2]
  if val is None:active=False
  else:
   code+=('L'if active else 'M')+f'{x(j):.2f} {146-val*5.5:.2f}'
   active=True
  if r['intersections'][i][0]>0:text(f'<rect x="{x(j)-2.6:.1f}" y="{168+22*i}" width="5.4" height="13" rx="1" fill="{c}"><title>F{1092+j}</title></rect>')
 text(f'<path d="{code}" stroke="{c}" stroke-width="2" fill="none"/>')
for f in [1092,1118,1144,1170,1192,1222,1246]:text(f'<text x="{x(f-1092):.2f}" y="231" text-anchor="middle" fill="#b6ccea" font-size="13">F{f}</text>')
text('</svg>')
text('''<p>上图仅绘制 Walk 片段。相邻两帧同侧鞋底有至少四个对应点的世界高度均低于 5 mm 时，取这些点水平位移长度的中位数。断线为不满足支撑判据。足底滚动及换脚会增加该值，实际足滑需对照画面复核。下方色条标记手部与外衣或裙面的几何交线。</p>''')
rows=[]
for k,d in allclips.items():
 rows.append([k,d['frames'],pair(d['minSole_mm'],3),pair([q[1]for q in d['stanceMotion']],2),pair([q[2]for q in d['stanceMotion']],2),pair(d['handsIntersectionFrames'],0),pair(d['bodyIntersectionFrames'],0)])
table(['左 / 右','帧数','鞋底最低 mm','支撑 P50','支撑 P95','手与裙襟 帧','手臂与腿或内层 帧'],rows)
text('''<p>手部区域采用腕关节局部 +X 方向 15 mm 以远的三角形，任一角超过阈值即计入。每侧独立检查 Game_0940、0944、0946。最后一列额外使用完整手及前臂网格对双腿和安全内层作三角形交线检测，不含袜子。交线统计不区分覆盖、遮挡、深度和穿入方向，也无法排除完整包埋。<span class="amber">两段独立转身的双手在所有帧都有裙襟交线，须从正侧两向单独复审。</span></p>''')
text('<h3>角色连续播放与动作选择</h3>')
text('''<p>原始六段各自截取了 Full 的一部分。表中以「直接切换 / Full 原过渡最大单步」比较同一段间隔。腕和袖口已扣除 Root 平移，左右取较大值。表情为所有非 Fit 通道中的最大变化，单位为百分点。</p>''')
rows=[]
for k,d in m['handoffs'].items():
 rows.append([k.replace('-',' → '),d['omittedFrames'],pair([d['horizontal_mm'],d['sourceMaxRoot_mm']]),pair([max(d['wristLocalStep_mm']),d['sourceMaxWrist_mm']]),pair([max(d['cuffLocalPeak_mm']),d['sourceMaxCuff_mm']]),pair([d['faceJump_pct'],d['sourceMaxFace_pct']])])
table(['片段边界','略过帧数','根 mm','腕 mm','袖口 mm','表情变化'],rows)
text('''<p>若直接从 Bow 尾帧切到 Sit 开头，手腕局部位置最多跳变 313.6 mm。Wave 转 Bow 时 LidArc 也会变化 100 个百分点。连贯展示应播放 Full。单段切换前需重置未绑定的形态，循环 Walk 需单独处理累计根位移。上表针对硬切情形，Unity 的切换和过渡仍待实测。</p>''')
text('<h3>独立转身不加载主片形态</h3>')
rows=[]
for k in ('HoldShuffle','HoldCloth'):
 d=hold[k];r=d['samples']['1344']
 rows.append([k,f'{d["rms_mm"]:.6f}',f'{d["peak_mm"]:.6f}',*[f'{r["parts_mm"][u]:.5f}'for u in ('hands','cuff','front','hair')]])
table(['相对 V40 运行版','97 帧 RMS','97 帧峰值','F1344 手臂','阔袖','裙襟','银发'],rows)
text('''<p>以上单位均为 mm。对照 V40 游戏运行版原工程 F1301–1397 的全部蒙皮结果。HoldShuffle 与原片段同源，HoldCloth 是衣物驱动变体。两段形态都保持中性，未加主片缓存。两者在 F1344 的手臂和银发与基准接近，衣料存在明显差别。不能据此认定新动作已解决穿模。</p>''')
text('<details open><summary>纹理坐标、顶点色与银发法线</summary>')
x=att['Full.fbx']['summary'];assert x==att['Keystone.fbx']['summary']
text(f'''<p>F1 静态 Keystone 与 V40 游戏运行版最大顶点差 {hold["F1"]["peak_mm"]:.6f} mm。分别回读 Full 和 Keystone，再按面片顶点集合与角点索引匹配源网格。两份结果均对应 {x["checked"]:,} / {x["sourceCorners"]:,} 个面角。100 个 UV 层最大坐标差为 0，21 个顶点色层线性分量峰值差 {x["colorPeak"]:.6f}。{x["normalValid"]:,} 个方向有效的面角法线平均偏差 {x["normDegrees"][0]:.5f}°，最大 {x["normDegrees"][2]:.4f}°。</p>
<p>21 个色层分布在 18 件网格上。Game_0009、0010、0012 各自的两套色层均为恒定白色，RGBA 分量全为 1。两件睫毛网格 0422、0423 的 V24_lashflow 各含 421 种值。Unity 中仍须核对颜色层和色彩空间。0009、0844、0848、0849 的两套 UV 应分别检查，当前 Unity 空间匹配器仅使用第一套。</p>
<p>Game_0538 的原始 FBX 均有 82,929 个角。两片三角面 24269 和 24270 共用顶点 2164、2219、2220，单片面积约 0.01678 mm²。Blender 回读后这对面只保留一片，另有三处面角法线长度为零。直接检查两个 FBX 的二进制法线缓冲区未发现零向量。需在 Unity 检查该区法线、焊接和面片清理。</p></details>''')
text('<details><summary>离线比对代码的回归测试与原始证据</summary>')
text(f'''<p>运行版生成的坐标参照包含主片 576 帧，其中 13 帧全顶点，其余每帧 {cap["sparse"]:,} 点。外加 F1、F1344 两个全密度样本。量化峰值 {cap["maxQuantizedMM"]:.5f} mm。对 Blender 回读结果做 UV 拆点、随机打乱顶点顺序及统一换轴，将其送入离线 C# 测试替身。比对算法找回 {roundtrip["covered"]:,} / {roundtrip["sampled"]:,} 个样本。RMS {roundtrip["vertexRMSmm"]:.6f} mm，峰值 {roundtrip["peakVertexMM"]:.6f} mm。{roundtrip["negativeChecks"]:,} 个负系数采样全部匹配。人为在 F1058 注入 3 mm 偏移与负值截断后，检测到 {fault["badFrames"]} 帧失败。该测试验证数据读取、顶点对应及误差判定，不含 Unity 引擎实现。</p>''')
table(['原帧','部件','形态','原始百分值'],[[f'F{f}',k,n,f'{a:.6f}']for f,k,n,a in cap['checks']])
text('''<p class="foot">复现与证据见 Work/Truth 下的 README.md、clips.json、samples_*.json、HoldCompare.json、Attributes.json、raw.json、BlenderRoundtrip、FaultInjected。Unity 环境实测输出应另存，避免与本节离线记录混用。</p></details></section>''')
f=p.parents[1]/'Review/clips.html';f.parent.mkdir(exist_ok=True)
f.write_text('\n'.join(out),'utf8')
print(f,len(''.join(out)),n,n*m['vertices'],rms)

