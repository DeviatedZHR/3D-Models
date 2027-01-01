"""Build the independent V47 review. Narrative observations are for this frozen build only."""
from pathlib import Path
import hashlib,csv,json
import numpy as np
P=Path(__file__).resolve().parent
Q=P.parent
meta=json.loads((P/'summary.json').read_bytes())
s=meta['clips']
for k,g in meta['ledger'].items():assert hashlib.sha256((P/k).read_bytes()).hexdigest()==g
def rows(k):
    with (P/(k+'.csv')).open('r',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
body=rows('frames')
hand=rows('palms')
assert len(s)==18 and len(body)==len(hand)==2372
for a,b in zip(body,hand):
    assert a['id']==b['id'] and a['F']==b['F']
    assert float(a['Auto_hand_peakDelta'])==0
def fmt(x,n=1):return f'{float(x):.{n}f}'
def norm(tag,k,keys):return sum(s[n][tag][k]for n in keys)
def fold(tag,k,g,keys):return sum(s[n][tag][k][g]for n in keys)
def delta(tag,k,keys):return str(norm(tag,k,keys))
def after(k,keys):return ' → '.join(delta(t,k,keys)for t in ('LBS','Auto'))
def pair(k,keys,f='frames'):
    return ' → '.join(str(fold(t,k,f,keys))for t in ('LBS','Auto'))
def count(labels,j):return sum(int(x[j])>0 for x in body if x['id'] in labels)
def plc(keys):return [h for h in hand if h['id'] in keys]
def foot(keys):
    return max(max(float(z['Auto'+a+'_mm']) for a in ['L','R'])for z in plc(keys))
def pivot(t):return t['Auto']
def sev(k,keys,g='major'):return fold('dressed',k,g,keys)
def prior(k,keys):return fold('prior',k,'major',keys)
def exposure(keys):
    return 100*sev('coverage',keys,'visible_px')/sev('coverage',keys,'target_px')
def val(key):return [q for q in body if q['id']==key]
main=list(s)[:13]
stress=['reach','squat','twist']
units=[('既有 13 轨',main),('关节压力',stress),('独立小步转体',['pivot']),('V44 历史',['legacy']),('全部',list(s))]
seat=s['seat'];legacy=s['legacy'];clip=s['pivot']
assert all('prior'in s[k]for k in main)
top=json.loads((P/'Results/Auto/topology.json').read_bytes())
assert top['body']['raw']==top['body']['welded']
assert top['body']['raw']['boundary']==0 and top['body']['raw']['components']==1
r=[]
def text(v):r.append(v.strip()+'\n')
def table(headers,entries):
    def row(x):
        assert len(x)==len(headers)
        return '| '+' | '.join(map(str,x))+' |'
    text('\n'.join([row(headers),row(['---']+['---']*(len(headers)-1)),*[row(x)for x in entries]]))
text("""
# 基石少女 V47　独立几何与动作验收

**结论　身体的拓扑连续性通过，深屈髋的体积保持、手与大腿接触、服装配合未通过完整验收。** 在原有 13 轨的 1,311 帧中，五组关节自交从 1,084 帧降到 162 帧。保留手部、同一肢体内部和全部其他自交后，仍有 629 帧命中。坐姿后方遮挡改善，低前方的安全裤可见面积增加。旧动作中，小腿外侧还会穿出袜筒。

[离线逐帧检查](关节与分层检查.html)　[主片重点帧](keyframes.csv)　[全部帧](frames.csv)　[八向覆盖](views.csv)　[手部深度](palms.csv)　[分类与输入校验](summary.json)　[测量规则](口径.md)

本次从动作骨骼和运行网格重新计算。未调用制作端形变函数给结果打分。每一帧都单独查身体、身体与安全裤、完整衣着。V47 线性蒙皮与自动驱动采用同一套拓扑和同一帧的 156 骨矩阵。V46 旧内衬的诊断与 V47 全身统计分别保留。独立动作只在算法冻结后进入统计。表内均按整数帧计，帧号从 1 开始，24 帧每秒。

## 1　连接、环线与权重

[完整拓扑与权重表](Results/Auto/topology.json)　[参考模型与 V46 结构复核](../Research/技术结构与复算.md)

| 表面 | 顶点 | 编辑四边面 | 编辑三角面 | 运行三角面 | 连通分量 | 开边 / 环组 | 非流形边 / 绕向冲突 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 颈根至简化足部 | 18,319 | 9,808 | 17,018 | 36,634 | 1 | 0 / 0 | 0 / 0 |
| 独立安全裤 | 1,287 | 1,216 | 0 | 2,432 | 1 | 144 / 3 | 0 / 0 |

直接以原始索引构图即可得到以上结果。用 0.0001 mm 栅格焊接后结果相同，重合拆点为零。身体欧拉数 2，静置最小三角面积 0.1106 mm²，静置身体和安全裤均无非相邻自交或互交。安全裤的三个边界分别用于腰口和两个腿口。身体编辑面中四边面占 36.56%，三角区包含保留下来的手指。双手 8,471 个映射点在静置时与原模型的最大位置差为 0 mm，最大单骨权重差为 2.99 × 10⁻⁸ 以内。身体实际使用 56 根骨骼，最大权重和误差 4.48 × 10⁻⁸ 以内，动作接口仍为 156 骨。

静置时以关节枢轴为球心抽取邻域。表中每条分数为至少两根骨权重各大于 1% 的顶点数除以邻域总点数。邻域可重合。平均权重按邻域所有点计算，列出左侧最重两骨的接口编号。
""")
def jointrow(t,g):
    d=top['joints'];v=d.get(t+'L',d.get(t));w=d.get(t+'R')
    def rate(k):return f"{k['mixed']}/{k['n']}"if k else '共用'
    names='、'.join(f"{i} 号 {100*z:.1f}%"for i,z in list(v['top'].items())[:2])
    return g,v['radius_mm'],rate(v),rate(w),names
table(['区域','半径 mm','左侧或中线','右侧','最高平均权重'],[jointrow(t,g) for t,g in zip(
    ['clavicle','shoulder','elbow','wrist','waist','hip','knee','ankle'],['锁骨','肩','肘','腕','腰','髋','膝','踝'])])
text("""
坐稳 F064 的膝部中心环投影面积相对静置左侧从 58.3% 恢复到 94.5%，右侧从 59.9% 恢复到 96.0%。肘部左侧 76.6% → 91.1%，右侧 69.5% → 82.7%。深蹲中两膝最低为 82.0%、81.6%。[离线逐帧检查](关节与分层检查.html)显示同一材料环在自身法线平面上的投影。CSV 的 cross 列取中心环及相邻两圈中的最小比值，二者使用的环数不同。

## 2　身体自交与运动保持

下表箭头均为同一 V47 身体的线性蒙皮 → 自动修正。五组是肩胸与上臂、肩胸与前臂、腰胯、同侧跨肘、同侧跨膝。腰胯包括躯干或骨盆对大腿，以及骨盆区域内部。自交排除共享角点的三角形，交线长度超过 0.001 mm 才计入。全部自交使用所有身体三角对，未删掉手指间接触、同一肢体内部或起止帧。
""")
table(['轨道','帧','五组并集','全身并集','全身剔除手区用于定位','安全裤自身','身体与裤不含手','手与裤'],[
    (g,sum(s[i]['clip']['frames']for i in x),after('jointUnion',x),after('self',x),after('allButHand',x),
    pair('shorts',x),pair('body_shorts',x),pair('hand_shorts',x))for g,x in units])
table(['区域','原有 13 轨','其中矮凳 125 帧','全部 2,372 帧'],[(label,*[pair(name,keys)for keys in (main,['seat'],list(s))]) for name,label in
    zip(['shoulder','forearm','hip','elbow','knee','hand_leg','hand_other','leg_pair','other'],
    ['肩胸 × 上臂','肩胸 × 前臂','腰胯','跨肘','跨膝','手 × 腿足','其余涉及手部','左右腿间','其余人体'])])
text("""
全身自交累计线长从 886,260 mm 降至 204,955 mm。这个值是所有相交面片对在所有帧的线段长度之和。全量 162 帧五组残留集中在另一段坐起 83 帧、右转 26 帧、后退 25 帧、左转 15 帧及矮凳 13 帧。安全裤自身 14 帧命中，分布于 soft F073–076、right F033–038、rise F039、legacy F488–490。身体与裤含手共 201 帧几何相交。两者存在全包含或切触时，三角交线法可能漏报。

**体积与面片仍需改进。** 静置有向体积 26.512 L，坐稳 F064 为 22.577 L，矮凳最低 21.777 L 在 F106，另一段坐起最低 21.698 L。体积由有向面片积分，自交时会抵消，不能当作绝对物理体积。全片相邻样本体积差不超过 0.379 L。面积低于静置值 10% 的身体面片至少出现一次的帧数从 1,689 降至 689，低于 1% 从 165 降至 5。剩余在 left F023、051，rise F165，bend F110，twist F030。最低比值 0.336%。静置夹角小于 15° 的相邻面在 628 帧出现超过 150° 的折角。相对加权蒙皮法线反向警报涉及 1,414 帧，需结合关节转动和真实形状判断。

**手部接触仍是主要问题。** 没有新增人体末端 IK。原始与自动使用相同的手腕和手指骨骼矩阵，手区顶点增量实测全程为 0 mm。对每只手沿腕至中指超过 15 mm 的顶点，用六条轴向射线至少四票判内，再取内部顶点距最近三角面的最大距离。只在测量副本用静置高度 1.110 m 的腰环封闭下身，闭合面不参与模型、渲染或动画。该测量涵盖腰以下表面。CSV 的 handInside 列沿用旧高度裁切，实际深度优先看 [palms.csv](palms.csv)。

矮凳右手 F019 峰值约 60.06 mm。F064 从 20.47 mm 增至 25.62 mm，F117 从 38.04 mm 变成 38.00 mm。矮凳自动模式有 79 帧任一手超过 25 mm。另一段坐起峰值 69.77 mm。局部手掌与大腿仍能明显互穿。后续应先核对源动作的手腿接触语义，再评估可接受的局部 IK 位移预算。

## 3　矮凳坐起 125 帧

[前后视角原生画面](../Show/基石少女-V47-坐起前后视角.mp4)　[身体与服装分层](../Show/基石少女-V47-坐起分层环绕.mp4)　[原始与自动](../Show/基石少女-V47-坐起原始与自动.mp4)

旧内衬列仅测 Game_0971 自身，V47 已移除该重复体积。旧内衬和完整身体覆盖不同，二者数值不能直接相减。自交列为交线总长，手入体列为双手较大深度，身体与衣物两列为相对线性蒙皮的最大顶点修正，单位均为 mm。衣物取服饰增量中全部对象的最大值。
""")
selected=[5,16,64,87,106,107,117,125]
def frame(i):
    u=val('seat')[i-1]
    h=plc(['seat'])[i-1]
    return (f'F{i:03}',*[fmt(u[k]) for k in ['Old_body_mm','LBS_body_mm','Auto_body_mm']],
        fmt(max(float(h['AutoL_mm']),float(h['AutoR_mm']))),fmt(u['Auto_body_peakDelta']),fmt(u['peakDelta']),fmt(u['shown2'],2),fmt(u['shown7'],2))
table(['帧','旧内衬','全身 LBS','全身自动','手入体','身体修正','衣物修正','前下直见 %','后斜下直见 %'],[frame(i)for i in selected])
text("""
- F005 后斜下安全裤直见比例从 37.46% 降至 15.76%。前上白裙对新上前区完全覆盖，对固定旧靶面只覆盖 91.19%。
- F016 白裙最小三角面积约为静置值的 5.98%，蓝衣约为 3.91%。后侧蓝色衣片下垂，肩袖近腋下仍有一小块肤色可见。
- F064、F087 旧内衬交线分别为 741.9 和 827.5 mm。旧内衬在 F087 有 437 对相交三角面。两帧 V47 身体残留交线均来自手腿，腰胯、肘、膝三组为零。分层回放可见腰臀相连，后侧衣片盖住原先显露的深蓝色区域。F087 蓝衣仍有一片三角面面积缩至静置的约 0.074%。
- F106、107 大修正集中于 Game_0944，最大 268.10、267.39 mm。两相邻原生回放帧均保有前白后蓝裙面。F107 白裙最小三角面积只有静置的 0.826%。峰值位移与两帧之间的突跳应分开判断。
- F117 手区仍穿入大腿。分层环绕可见手指末端被腿部表面截断，后斜向可见小块肩袖肤色。F125 衣片重新下垂，袖部和手部仍有相交线。

### 八向覆盖

固定观察方向与骨盆平面转向同步，每像素 3 mm。比例按所有帧的有效靶面像素合计。直见指该位置的安全裤没有被更近的其他表面遮住。正常开口也会计入。为排除裤型变化，另把 V46 的安全裤作为不参与求解和显示的虚拟靶面，比较三件主衣遮住同一靶面的比例。全部检测均未发生靶面裁切。
""")
old=seat['prior']['coverage'];new=seat['dressed']['coverage']
views=['正前 0°','前上 +35°','前下 −25°','斜前 +45°','斜前 −45°','侧面 90°','正后 180°','后斜下 −140° / −20°']
table(['方向','旧裤直见 %','新裤直见 %','旧主衣覆盖旧靶 %','新主衣覆盖旧靶 %'],[
    [label,fmt(old['angles'][i],3),fmt(new['angles'][i],3),fmt(old['fixedAnglesMain'][i],3),fmt(new['fixedAnglesMain'][i],3)]for i,label in enumerate(views)]+[
    ['合计',fmt(old['shown'],3),fmt(new['shown'],3),fmt(old['fixedMain'],3),fmt(new['fixedMain'],3)]])
text("""
正后直见降到零，后斜下改善。前下直见由 9.49% 增至 20.25%，F064、087 单帧超过 30%。前上白裙覆盖各自安全裤上前区为 99.999% → 99.997%，覆盖各自整裤为 85.53% → 88.32%。将旧靶面固定，前上局部为 99.999% → 99.085%，整裤为 85.53% → 87.88%。可保留前上总体改善的判断，不能宣称所有前侧视角改善。

## 4　完整着装与可见性

本节把几何相交、八方向无遮挡交线和实际渲染抽查分开。射线方向为世界八方、俯仰交替 ±8°。任一组任一方向累计投影交线达到 12 mm 计风险帧，达到 40 mm 单列。装配线、设计开口、金属挂接都可能命中。保留这些数据用于回归，**没有把它们等同于肉眼可辨的穿模帧数**。详见 [原始检测规约](../QA/Protocol.md)。新身体会改变遮挡与接触面。
""")
cross=['primary','hand_main','hand_scarf','hand_metal','hand_body','cuff_main','sleeve_main','sleeve_scarf','body_main','overlap','sleeve_metal','hair_shoulder','upper_main','arm_main','body_sleeves','body_shoes','body_shorts','hand_leg','hand_shorts','lower_white','shorts_white','distal_main']
cn=['主八组并集','手 × 主衣','手 × 领巾','手 × 金属','手 × 旧腿范围或裤','袖口 × 主衣','袖身 × 主衣','袖和袖口 × 领巾','旧腿范围或裤 × 主衣','主衣之间','袖 × 金属','发 × 肩衣','肩胸 × 主衣','手臂 × 主衣','身体含手 × 袖及内袖','腿足 × 鞋袜','身体含手 × 裤','手 × 旧腿范围','手 × 裤','旧腿范围 × 白裙','裤 × 白裙','其余下身 × 主衣']
table(['13 轨检测对','V46 ≥12','V47 相交','无遮挡 >0','≥12','≥40','矮凳 ≥12','独立 ≥12'],[
    [g,prior(k,main)if k in s['seat']['prior']else '—',*[sev(k,main,v)for v in ['geo','minorOrWorse','major','severe']],sev(k,['seat']),sev(k,['pivot'])]for k,g in zip(cross,cn)])
text("""
同一 V46 检测组下，13 轨袖身与主衣风险从 232 帧增至 1,110 帧，主组并集从 599 增至 1,160。手与主衣从 495 降至 470，矮凳从 120 降至 85。袖身和躯干安装交界会贡献大量交线，但正后和斜后实渲同样存在肤色小楔，不能以装配为由全部排除。腿部与白裙的交线需要在低机位复核。

完整着装下，将与安全裤相配的身体区域沿裤口向内收两圈，统计仍处于最前面的采样点。全部 18,976 幅正交投影合计 371 个像素，分布在 238 帧。这个口径包括斜向开口的透视，不据此逐像素推断实体穿透。每幅结果保留在 views.csv。

### 各片段

五组与全身列比较 V47 线性蒙皮和自动结果。衣物主组按原八组并集计，最后一列为全着装下各自安全裤的八向合计直见率。
""")
table(['动作','帧','五组自交','全身自交','手入体峰 mm','主组相交','主组 ≥12','直见 %'],[
    [t['clip']['label'],t['clip']['frames'],after('jointUnion',[k]),after('self',[k]),fmt(foot([k]),2),sev('primary',[k],'geo'),sev('primary',[k]),fmt(exposure([k]),3)]for k,t in s.items()])
text("""
**独立验证。** [小步转体与碰撞代理](../Show/基石少女-V47-独立动作与代理.mp4) 的 121 帧中，线性蒙皮的肩与上臂每帧有相交，自动模式身体自交、身体与安全裤、裤自身都为零。有向体积 26.144–26.203 L，手与主衣无交线。袖身与主衣仍有 121 帧，身体与袖部有 41 帧达到 12 mm。F061、092 的正侧材质画面未见明显肢体断面，衣袖边线仍可见。此段以站立小步转向为主，不能外推为从未调参的深蹲或坐起通过。

**历史验证。** [366 路逐通道检查](Results/Layers/legacy-fit.json)重新解码 576 帧主段和去除重叠的 97 帧转向段，与 673 × 156 × 7 骨流逐值比对。旧序列沿原始物件索引计算，已替换表面不参与绘制或遮挡。原 82 路属于被替换对象，4 路原本没有非零顶点，剩余 280 路保留旧网格作用范围，所有旧曲线都不写入新身体。历史服装接触与新版后置增量叠加。本项证明输入链路可重放，不代表画面逐像素相同。

历史段身体与鞋袜达到 12 mm 的有 475 帧。旧时间线 [1174 侧视](../Show/Socks/httpsocks1174_90.png)、[1193 侧视](../Show/Socks/httpsocks1193_-90.png) 的材质画面可见小腿皮肤沿袜筒纵向穿出。[1174 正面](../Show/Socks/httpsocks1174_0.png) 很难察觉。优先修复旧 Fit 对新小腿表面的间距，其次检查肩腋袖筒和手腿接触。没有把两个峰值画面的目测扩展成全段实际可见帧数。

## 5　复算

在 V47 目录运行。依赖 Python 3.11 或更高、NumPy、SciPy、Numba。全量复算会更新 Validation 中的输出，不写回动画资产。诊断脚本需要已冻结的身体、服装和动作文件。交付版 HTML 已包含完整数据，可离线打开。

```powershell
foreach ($kind in 'Old','LBS','Auto') {
    python -B Validation/rig.py $kind main stress pivot legacy --workers 5
}
python -B Validation/rings.py main pivot
python -B Validation/layers.py main stress pivot legacy --workers 5
python -B Validation/palms.py
python -B Validation/ledger.py
python -B Validation/dashboard.py
python -B Validation/report.py
```

报告叙述对应本次冻结版。换用其他网格或算法后，请先复核指标、截图和基准，再改写结论。这里没有重测实时性能或制作母版外观，相关证据在工程级实测和母版对照中另列。
""")
target=P/'独立验收报告.md'
target.write_text('\n'.join(r),'utf8')
print(target,target.stat().st_size)

