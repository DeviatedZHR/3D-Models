"""V48 hand trial. Reads independent final-mesh detections, never the solver diagnostics."""
import json, hashlib, csv, itertools
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
Q=P.parent
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def span(mask):
 return max((len(list(g)) for k,g in itertools.groupby(mask) if k),default=0)
sources=json.loads((P/'hand-inputs.json').read_bytes())
for f,h in sources.items():
 if sha(Q/f)!=h: raise ValueError(f+' changed, rerun hands.py first')
rows=list(csv.DictReader((P/'hands.csv').open(encoding='utf-8-sig')))
hands={(r['clip'],r['side'],int(r['frame'])):r for r in rows}
gmap={'hand_leg':'手×腿','hand_shorts':'手×裤','hand_main':'手×主衣','cuff_main':'袖口×主衣','sleeve_main':'袖身×主衣','body_sleeves':'身体×袖部','hand_scarf':'手×领巾','hand_metal':'手×金属'}
records=[]; tables=[]; obs={}
for k,n in [('seat',125),('wrist',125),('rise',181)]:
 fn=k+'.npz'
 root=Q/'Quality/Final'
 with np.load(root/'Auto'/fn) as a,np.load(root/'Layers'/fn) as l:
  src=json.loads(str(l['source']))
  expected=json.loads(str(a['source']))
  assert src[fn]==sources['Anatomy/Delta/'+fn]==expected['delta']
  assert src[k+'.bin']==expected['motion']==sources[{'seat':'Motion','wrist':'Blind','rise':'Check'}[k]+'/'+k+'.bin']
  for f in (k+'-pose.gz',k+'-collision.gz'):assert sha(Q/'SolverOutput'/f)==src[f]
  assert all(sha(Q/'Anatomy'/f)==src[f] for f in ['body.npz','shorts.npz'])
  assert sha(Q/'Site/assets/character.glb.gz')==src['character.glb.gz']
  assert len(l['frames'])==n and list(l['frames'])==list(range(1,n+1))
  assert len(a['totals'])==n and str(l['mode'])=='auto'
  for name,label in gmap.items():
   i=list(l['groups']).index(name);g=l['geometry'][:,i,0]
   v=l['visibility'][:,i,:,0];mm=v.max(1)
   obs[k,name]=mm
   branch='—' if name!='hand_leg' else str(int((a['totals'][:,list(a['zones']).index(name),0]>0).sum()))
   tables.append(f'|{k}|{label}|{(g>0).sum()}|{branch}|{g.sum():.0f}|{(mm>=12).sum()}|{(mm>=40).sum()}|{np.percentile(mm,95):.2f}|{mm.max():.2f} @ F{mm.argmax()+1:03d}|{span(mm>=12)} / {span(mm>=12)/24:.3f}|')
   for j in range(n):
    records.append(dict(clip=k,frame=j+1,group=name,pairs=int(g[j]),worst_mm=mm[j],flag12=int(mm[j]>=12),flag40=int(mm[j]>=40),**{f'view{idx}_mm':u for idx,u in enumerate(v[j])}))
with (P/'risk.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
stats=[]
for k in ['seat','wrist','rise']:
 for s in ['L','R','LR']:
  cur=[r for r in rows if r['clip']==k and r['side'] in s]
  field=lambda key:np.array([float(r[key])for r in cur])
  d=field('deviation_mm');y=field('depth_mm')
  shift=field('tangentStep_mm')[field('pairMask')==1];idx=cur[int(y.argmax())]
  stats.append(f"|{k} {s}|{y.max():.2f} @ {idx['side']}{int(idx['frame']):03d}|{d.max():.3f} / {np.sqrt(np.mean(d*d)):.3f}|{field('stepChange_mm').max():.2f}|{field('speed_mm_s').max():.1f} / {field('accel_mm_s2').max():.1f}|{len(shift)}|{shift.mean():.2f} / {np.percentile(shift,95):.2f} / {shift.max():.2f}|{shift.sum():.2f}|")
critical=[]
for key,frames in [('seat',[19,64,117]),('rise',[13,140])]:
 for j in frames:
  for s in 'LR':
   for k in (['seat','wrist']if key=='seat'else['rise']):
    r=hands[k,s,j];u=lambda a:float(r[a])
    critical.append(f"|{k} F{j:03d} {s}|{r['source_idx']}|{u('sourceWristToAxis_mm'):.2f} → {u('targetWristToAxis_mm'):.2f}|{u('sourcePalmToAxis_mm'):.2f} → {u('targetPalmToAxis_mm'):.2f}|{u('depth_mm'):.2f}|{u('deviation_mm'):.2f}|{obs[k,'hand_main'][j-1]:.2f} / {obs[k,'cuff_main'][j-1]:.2f}|")
text="""# V48 · 手腿接触与腕部 IK 对照

**主线保留原重定向，腕部 IK 仅供切换对照。** 在两个方案各自全层重算后，手腿几何交帧从 121 降到 83。手与主衣的交帧从 97 降到 90，但 ≥12 mm 风险从 83 升到 86，≥40 mm 从 43 升到 51。袖口与主衣的 ≥12 mm 风险同为 117 帧，袖身与主衣从 111 升到 113。右手内陷改善，左手最大内陷和双掌相对滑移反而增加。该方案未通过整体接触验收。

## 轨道与边界

- seat 为 CMU 14_32 的零起点样本 190–810，wrist 复用同一录制的 V47 隔离试验骨流。rise 为 CMU 14_31 样本 1100–2000。原始约 120 Hz，按 24 Hz 播放。源文件哈希、动作和身体增量见 hand-inputs.json。wrist 的 156 骨原始流与历史试验逐字节相同，根与第一脊柱轨道和 seat 一致。随附 control/wrist.npz 仅保留未改动的母版控制器输入，精确 IK 对应 wrist.bin。
- V47 隔离试验沿用主线外衣增量，历史报告的手衣 85 → 90，袖口衣 119 → 122 仅作对照。这里以各自骨流驱动 V48 皮肤、裤、衣物与挂接增量，独立读回骨流、身体和 pose、collision 包，按哈希核对。没有把主线服装缓存移给试验。
- 以下风险统计均为几何排查。真实材质中的可见性另行复核，不从几何风险折算缺陷数。

## 全段测量

|流|区域|几何帧|身体分区几何帧|交对累计|≥12 帧|≥40 帧|P95 mm|峰值 mm|最长 ≥12 帧 / 秒|
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
"""+'\n'.join(tables)+"""

八向射线逐方向累加无遮挡交线投影，取各帧方向最大值。阈值按未取整值。几何帧与交对来自 Quality/Final/Layers 的完整衣身分层测试，身体分区几何帧来自 Auto 关节自交检测。两套分区边界不同，rise 的 113 与 114 分列保留。逐方向数据见 risk.csv。视线按 QA/model.py 的 0° 至 315° 排列，间隔 45°，俯仰从 +8° 起正负交替。安全裤覆盖使用另外八个机位。seat、wrist 各 125 帧，rise 181 帧。

## 人体深度、腕轨迹与掌滑

|流与侧|最大内陷 mm|腕偏移峰值 / RMS mm|偏移帧差峰值 mm|腕速 / 加速度峰值 mm/s、mm/s²|样本对|掌滑均值 / P95 / 峰值 mm|掌滑累计 mm|
|---|---|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(stats)+"""

- 深度采用完整下半身。以静置高 1110 mm 的腰环做仅供诊断的临时封口，渲染和碰撞求解不使用该面。手样本需沿腕至中指方向超过 15 mm，六向射线至少四票判内。内点到最近下半身三角面的最大距离为内陷估计。它包含骨盆和双腿。V47 试验基于开放腿部截面，43.60 mm 的试验峰值不可代替这里的 53.31 mm。
- 以腕和食指第一指骨的中点近似掌心。在当帧同侧大腿和骨盆表面取最近点，保留其三角形与重心坐标跟踪至下一帧，扣除该物质点运动，取掌心相对位移的切向长度。只对主线同一只手在相邻两帧均有内陷的区间统计，试验沿用完全相同的样本对。两侧共 149 对，不能解读为 149 个独立时刻。此指标用于比较掌滑风险，不能证明实际摩擦状态。
- 所有腕偏差以本次原重定向为基准。速度用前向差分，加速度用二阶差分。hands.csv 中无后帧的步长、无完整邻域的加速度填 0，统计峰值不受影响。

## 原始接触意图与映射

|流、帧与侧|源样本|腕到腿轴，源 → 角色 mm|掌到腿轴，源 → 角色 mm|本手深度 mm|腕改变量 mm|双手中全组手衣 / 袖口衣风险 mm|
|---|---:|---:|---:|---:|---:|---:|
"""+'\n'.join(critical)+"""

源端按 BVH 层级正向运动学求位置，以角色双腿平均骨长作统一尺度，再计算同侧髋膝线段的最近距离。该距离不等于演员皮肤间距。服装风险列为全组，不能归到单手。

- seat F019 左右掌都在映射后向腿轴靠近。试验右手内陷变浅，左手却由 35.34 升至 52.87 mm。单纯沿轴线径向推出难以同时照顾骨盆与两腿。
- seat F064、F117 的右腕原本就接近同侧腿轴，可能存在搭腿或支撑意图。F117 的 38.00 mm 是角色上的几何内陷。试验后仍有 14.39 mm，无法由原骨架推断演员的实际手腿接触力或穿透。
- rise F013 左腕距离从 135.51 降到 28.15 mm，角色左手内陷 69.77 mm，优先排查重定向后的相对定位与体型比例。衣料避让不能单独解决这类人体自交。

复算顺序为先完成 seat、wrist、rise 的 Engine/bake48.py --body 与 Quality/check.py，再在 V48 根运行 python -B Blind/hands.py 和 python -B Blind/report.py。后者先核对输入与检测记录，再覆盖本页和 risk.csv。
"""
(P/'腕部接触复核.md').write_text(text,'utf8')
print('\n'.join(stats))

