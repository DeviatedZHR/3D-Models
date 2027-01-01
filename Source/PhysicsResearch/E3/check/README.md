# E3 独立回读

所有程序只读同级实验 data 中的 A/B 蒙皮后位移和骨轨，不导入求解器。依赖共享工程中冻结 V48 的独立验证代码及 V49 的静态网格、骨流和原始缓存。本目录在 model/PhysicsResearch/E3/check 下运行。使用 Python 3.12，NumPy、SciPy 与 Numba。数值线程限为 1，JIT 只写 check/jit。以下示例将数据写入此前不存在的 check/new-audit。

```powershell
python -B -X utf8 readback.py --out new-audit
python -B -X utf8 aggregate.py --out new-audit
python -B -X utf8 crop.py --out new-audit
python -B -X utf8 detail.py --out new-audit
```

## 对照定义与文件

- E0 是完整缓存的独立读回。A 用原骨流做同窗重新解算，B 用候选骨流重算。若估计 IK 的局部效果，比较 A 与 B。E0 与 A 的偏差另见 crop.csv。三组用相同解码器和评价器，均在世界坐标按毫米计算。输入动画使用原项目 156 骨顺序。
- validation.json 记录输入指纹和 E0 对 V48/Blind/hands.csv、Quality/layerFrames.csv 旧表的交叉核对。腕偏差列 deviation_mm 以 seat 或 rise 为参照，wrist 延续旧表以 seat 为参照。input_offset_mm 对照各自的原始轨道，直接反映本次修正。
- hands.csv 的深度按原协议。以静置高度 1110 mm 的腰环临时封口，包括骨盆与双腿。手部每个采样点沿六向投射，至少四票在内时测其至最近下半身面的距离。峰值深度仅代表手部顶点。clearance_mm 在穿入时为负峰值，否则为手部顶点到下半身面的最小距离。lower_self_pairs 为临时封口体的非邻接自交筛查。
- 掌心以腕与食指第一指骨中点近似，跟随当前同侧大腿和骨盆最近三角形的重心坐标至下一帧，扣除该材料点位移，取切向长度。固定 pairMask 取原始 seat 或 rise 同侧连续两个采样均内陷的区间，wrist 与 seat 用同一掩膜。每个 9 帧窗口最后一帧无后续差分，跨窗不连。滑移描述相对轨迹，不能证明摩擦、受力或设计意图。hand_summary.csv 分窗分侧。longest_gt2_s 按超限采样帧数除以 24，边界外持续时间未知。
- fidelity.csv 给出腕、肘轨迹弧长、包围盒对角、前向速度峰值和时刻、速度相关、肘屈曲角、世界及父骨相对朝向变化。肩上臂与腕的相对角按骨架真实父级测量。速度峰帧指前向差分的起点，相关只含 8 个步长。短片统计只定位变化，不能替代全段自然度复核。
- risk.csv 逐帧保留原 33 组风险，groups.csv 按窗口和全样本汇总。原 QA 的手×腿使用截取的分区，几何相交对及八向累计无遮挡交线投影长度不能替代包含骨盆的有符号深度。seams.csv 独立根据静置焊接边界及真实对应边匹配，左袖到 0943 有 33 点，右袖 35 点，接条到主衣 92 点、翻领 42 点。均为固定配对顶点。totals.csv 汇总双侧、双侧并集、轨迹和缝距。
- detail.csv 对 A 与 B 另查完整下半身。pairs_majority 使用至少两个顶点被手部掩膜选中的三角形，pairs_strict 只用三个顶点均选中的面。非共面交线长大于 0.001 mm 才计，临时封口的交线另记。额外在严格手区的面心和边中点按同一六向规则测量。两种采样均未发现穿入时，也不能证明连续帧间无碰撞。wrist_weight_near2 是手部掩膜内以腕为最大蒙皮权重且距下半身表面 2 mm 以内的顶点数，其他手指与掌缘另计。它是近邻诊断，不能由此推断实际掌面支撑力。
- audit 是交付数据。original 是候选完成前的冻结读回及同窗初算偏差，保留用于对照。重复生成原片可执行 python -B -X utf8 readback.py --baseline --out new-original。
