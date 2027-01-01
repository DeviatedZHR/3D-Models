"""Publish the numerical inspection with separate raw and corrected modes."""
from pathlib import Path
import json,csv,itertools,hashlib
folder=Path(__file__).resolve().parent
r=json.loads((folder/'summary.json').read_bytes())
q=list(csv.DictReader((folder/'all.csv').open('r')))
def number(track,i):return i+(700 if i<=576 else 724) if track=='legacy' else i
def frame(k,j):return f'{k} F{number(k,j):03d}'
def ranges(series):
    s=[]
    for _,g in itertools.groupby(enumerate(series),key=lambda iv:iv[1]-iv[0]):
        x=[v for i,v in g]
        s.append(f'F{x[0]:03d}' if len(x)==1 else f'F{x[0]:03d}–{x[-1]:03d}')
    return '、'.join(s)
mapping={'self':'内搭自交','torso':'内搭 × 躯干','limbs':'内搭 × 上臂及前臂','hands':'内搭 × 手','legs':'内搭 × 腿脚','shorts':'内搭 × 安全裤','dress':'内搭 × 白裙 0946','yoke':'内搭 × 立领 0947','coat':'内搭 × 外套 0940','bib_front_vs_body':'0947 前片 × 躯干','bib_back_vs_body':'0947 后片 × 躯干','neck_vs_body':'0947 高领 × 躯干','bib_vs_limbs':'0947 × 四肢'}
A=r['auto']['all'];R=r['raw']['all']
lines=['# V50 · 内搭裁片与变形复测','',
'新增 0975 为独立单层贴身衣物。沿胸廓和腰部安排 64 条纵向线，袖窿向腋下内收，前中部收成两条省道。衣片本身单连通，包含 1,652 个四边面和 12 个三角面，运行时 1,722 点、3,316 三角面。上口、下口各有 64 条边，无其他开边、无非流形边、无逆向共边。保持原露肩线和前胸镂空。','',
'前后分别沿 0947 现有边界缝合各 11 点，另在胸前与 0946 顶部 2009、2011 两点及两者之间的整条边连接。其余部位分层滑动。下缘收在 0973 高腰裤口内，外裙仍可摆动。0975 继承局部身体骨骼权重，经 0972 体表三角插值得到压缩量。另有 120 点继承随距离衰减的胸前和后背历史形态键。旧前片至立领间的空隙由连续面覆盖。','',
'0947 的肩侧游离斜边由裁剪脚本处理，背面补入局部三角 [11,10,12] 和 [48,47,49]。在保持领下缝线处权重及位置不变的前提下，沿锁骨、后领增加局部余量，并衰减上领历史扭转。镂空的八个边界点施加同一平移及同一形态增量倍率，未改变静置孔形。0946 后腰及 0946、0940 腰侧局部增加活动量。','',
'## 逐帧结果','',
f'原始蒙皮与完整回放分别复算 20 条独立轨及历史合辑，共 {A["n"]:,} 个时间点。两条路径的 24 对缝点最大距离分别为 {R["seam_mm"]:.6f} mm、{A["seam_mm"]:.6f} mm。按骨盆纵轴测量裤口外缘相对内搭下摆的最小搭量，分别为 {R["overlap_mm"]:.2f} mm、{A["overlap_mm"]:.2f} mm。该值只反映 64 对同列点的轴向搭量，仍需结合层间相交和实渲画面判断覆盖。','',
'| 检查组 | 原始命中帧 | 完整命中帧 | 完整历史 673 | 完整挥手 66 | 完整独立 1938 | 完整最大交线总长所在帧 |',
'|---|---:|---:|---:|---:|---:|---|']
for k,v in mapping.items():
    w=A[k]['worst']
    lines.append('| '+' | '.join([v,str(R[k]['hit']),str(A[k]['hit']),*[str(r['auto'][clip][k]['hit']) for clip in ('legacy','wave','independent')],frame(*w) if w else '—'])+' |')
lines+=['',f'按三角面法线与绑定躯干参考法线夹角超过 90° 报警，完整回放有 {A["opposed"]} 帧命中。面积比低于静置值 10% 的有 {A["small"]} 帧，最小面积比 {A["min_area_ratio"]:.4f}。陡折也会触发法线报警，不能直接等同于拓扑翻面。原始蒙皮对应值为 {R["opposed"]} 帧、{R["small"]} 帧和 {R["min_area_ratio"]:.4f}。','',
'| 完整模式 | 内搭 × 躯干区间 | 领片 × 躯干区间 | 法线报警区间 |',
'|---|---|---|---|']
for clip in sorted(set(v['track']for v in q)):
    sub=[s for s in q if s['mode']=='auto' and s['track']==clip]
    groups=[ranges([number(clip,int(s['sample']))for s in sub if max(float(s[k])for k in names)>0])for names in (['torso_pairs'],['bib_front_vs_body_pairs','bib_back_vs_body_pairs','neck_vs_body_pairs'],['opposed'])]
    if any(groups):lines.append('| '+' | '.join([clip,*[x or '—'for x in groups]])+' |')
old=list(csv.DictReader((folder/'baseline_yoke.csv').open()))
new=[v for v in q if v['mode']=='auto']
assert [(v['track'],v['sample'])for v in old]==[(v['track'],v['sample'])for v in new]
cols=['bib_front_vs_body_sum_mm','bib_back_vs_body_sum_mm','neck_vs_body_sum_mm']
hits=lambda table,keys:sum(any(float(r[k])>0 for k in keys) for r in table)
lines+=['','### 立领回归对照','',f'0947 与 0972 躯干在 V49 完整回放有 {hits(old,cols):,} 帧相交，本版有 {hits(new,cols)} 帧。后领单独统计为 {hits(old,cols[1:2])} 帧和 {hits(new,cols[1:2])} 帧。两版按各自完整 0947 网格复算，旧版包含后来裁去的肩侧斜片。数值反映整件衣物与人体的几何接触，无法归因于单一改动，也不代表每帧可见。baseline_yoke.csv 为 V49 逐帧原始交线，旧版解压静态 GLB 的 SHA-256 为 37ec32f8833039e36819e3ae04197ab1f439697000fc3371e5fd1708b1cd391e。可选对照脚本 compare_yoke.py 接受原版 V49 路径，现版预览和复测无需访问旧工程。','']
lines+=['','## 统计边界与交接','',
'这是三角形几何复测。新内搭与外部衣层互交、手臂进入躯干的风险仍然存在，不能按服装无穿插验收。交线可能被其他衣片遮挡，表中不计为可见缺陷。交线长于 0.001 mm 计入，完全共面的重叠不在该检测范围。自交跳过共顶点邻面。跨件共享缝点的相交对另存 shared_pairs，不计入独立交线。peak_plane_mm 是相交三角对的平面距离估计，不能作为实体穿深引用。身体组按三角面顶点所属区段归类，立领前后按静置面心 Y=10 mm 分侧，高领按 Z>1384 mm 单列。','',
'原始路径只做 156 骨线性蒙皮。完整路径读取最终网页几何、体表修正、动作包和对应缓存，历史合辑另外读取 Fit 和历史接触。几何检测不读取解算器的通过标记。all.csv 中 sample 从 1 起算，历史合辑 1–576 对应 F701–1276，577–673 对应 F1301–1397。最差帧取各组非共边交线长度之和最大处。','',
'在 V50 目录运行 Python 命令 python -B Lining/test_lining.py 复算两种模式，再运行 python -B Lining/report.py 更新此表。summary.json 保留各轨独立结果，inputs.sha256 记录本次复测输入。模型重算时，由 make_lining.py 导出裁片，fit50.py 转换历史形态。ease.py 只在未施加余量的输入上运行一次，须配合 Tailor/finish.py，不能在已完成的角色上重复叠加。','',
'物理侧后续应优先检查跨身引导的腋前压缩、弯腰时手臂与腰腹的协同接触及外衣腰侧压力，并同步考虑 0946、0940 的占用空间。请保留上口缝线和前中接边的约束。']
reference=folder/'Probes/pre_relax.json'
if reference.is_file():
    old=json.loads(reference.read_bytes())
    now={q:h for h,q in [line.split('  ',1) for line in (folder/'inputs.sha256').read_text('utf8').splitlines()]}
    changed=[q for q,h in old['inputs'].items() if h!=now[q]]
    match=all(old[name]==hashlib.sha256((folder/name).read_bytes()).hexdigest()for name in ('all.csv','summary.json'))
    note='两轮的 all.csv 与 summary.json 的 SHA-256 分别完全一致，逐帧数值及统计没有变化。' if match else '逐帧结果有变化，详见本次输出。'
    lines+=['','### 袖身边长松弛后的复跑','',f'再次读取 20 条独立轨与完整历史合辑。相较松弛前，原校验范围内有 {len(changed)} 个输入文件变更，其中 {sum(s.endswith("-collision.gz")for s in changed)} 个为接触包。新增核对历史附加修正包和网页副本，两份字节一致。历史附加修正只涉及 0938、0939、0959、0960。{note}此项复测涵盖本表各组，袖身本身的舒展和接缝另行判断。松弛前校验值留存在 Probes/pre_relax.json。']
(folder/'README.md').write_text('\n'.join(lines)+'\n','utf8')

