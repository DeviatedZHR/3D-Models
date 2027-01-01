# E3.1 完整动作独立回读

脚本只读冻结 V49 接口和独立实验包，借用 V48 的几何与投影评价函数，不导入生产求解器。依赖本机 Python 3.12、NumPy、SciPy、Numba。单数值线程，JIT 写入 check/jit。工作目录为本文件所在目录。

```powershell
python -B -X utf8 audit.py seat A --out seat_A_repeat
python -B -X utf8 audit.py rise A --out rise_A_repeat
python -B -X utf8 audit.py seat C --out seat_C_repeat
python -B -X utf8 audit.py rise C --out rise_C_repeat
python -B -X utf8 audit.py seat C1 --out seat_C1_repeat
python -B -X utf8 audit.py rise C1 --out rise_C1_repeat
```

默认输出目录为动作名加下划线和版本名，已有同名目录会终止。保留初算和错误记录。A 由冻结 V49 动作与已存衣物和人体增量包独立回读，只有当同一动作的 baseline/动作名.json 中全量核对通过时，A 才等价于关闭修正的重算结果。C、C1 逐帧从各自 pack/动作名_版本名.npz 读取 anim 与 B_ 前缀的稀疏净位移。只有第二槽保存候选量，原骨流必须逐字节等价。全部以毫米统计，时间线从 1 开始，24 Hz。

## 读表

- hands.csv 每帧左右两行。depth_mm 沿用 V48/Blind 原定义，取手部顶点深入临时封闭的骨盆、腿和足部的最大距离。六方向射线至少四票在内，求到最近三角面的距离。无内陷时 clearance_mm 记录最小正净距，内陷时记负的峰值深度。lower_self_pairs 为下半身非邻接自交对数，closure_crossings 记录碰到诊断封口的情况。自交或接近腰环封口时，不能简单将符号解释为真实人体内外。腰环取人体静态高度 1110 mm，诊断封口不参与渲染。
- 旧手部掩膜为区域 8/9 内沿腕至中指方向投影超过 15 mm 的点。前臂为真实人体 6/7 区，每侧 352 点，独立输出 forearm_depth_mm 等。手部掩膜未包含的 8/9 区点另记为 wrist_band。近端代理 unsigned_wrist_weight_min_mm 为手部掩膜内以腕骨权重最大点至下半身三角面的无符号最近距。出现穿透时必须先看 depth_mm，距离近不能推断有承重力。
- pairs_strict 要求被检面三点皆属手部掩膜，pairs_majority 至少两点。forearm_pairs_strict 与 forearm_pairs_majority 同样针对前臂，distal_pairs 另查完整前臂和手区域，包含跨腕分界的面。上述各项对临时闭合下半身查非共面交线。forearm_trunk_pairs 另查前臂与人体 1/2 区的严格面几何交线，不在开口躯干上估计有符号深度。交线统计独立于手部顶点测深，不能替代连续碰撞检测。
- relativeStep_mm 与 tangentStep_mm 用腕和食指近指骨的骨心中点作代理，在同侧大腿和骨盆表面取最近三角形，跟踪重心坐标到下一帧，扣除材料点的运动。两列分别是相对步长与切向步长，均从当前帧计到下一帧，最后一帧不计。pairMask 固定用原骨流中当前和随后一帧均有同侧手部内陷的区间。该掩膜不保证接触意图。滑动或支撑分段时，可按区间取全部步长，记得排除每个分析区间末帧到下一段的跨段步长。
- trajectory.csv 以各自冻结骨流为参照，列全段及原 E3 重点窗口，腕与肘的速度峰值时刻均为相邻两帧差分的前一帧。corr 为标量速率序列的皮尔逊相关系数，velocity_error_rms_mm_s 则使用三维速度向量。短窗峰值由两个端点竞争时不能将结果等同于全动作的时间平移。
- risk.csv 保留原 33 组八视角无遮挡交线投影风险与几何交线。risk_ 取各视角交线投影长度累计量中最大值，不是穿透深度。seams.csv 重新从实际网格匹配静置共边，统计 0938/0939 到 0943 的 33/35 点、0943 到 0940 的 92 点及到 0937 的 42 点。均为真实配对点间距离。
- summary.json 归纳手腿和前臂深度、最长连续超限帧数、衣层投影量与缝距，并记录输入指纹、对旧表的核对及用时。contact.any 按每帧两侧取最大值后计帧，若需发生总次数应将 L 与 R 的 sum 相加。最长时间按帧数除以 24 折算。仅 A 做旧手部及衣层表逐项对照，C 和 C1 的对照项数为零。

## 复现说明与汇总

首次直接运行 run.py 处理 C 时，原表对比函数对空的 A 行集合求最大值报错，first_seat_C 记录该错误。audit.py 对 A 保留原始核对过程，对 C、C1 先核验各自输出包哈希，再跳过只适用于 A 的对照表检查。它未更改几何读取和指标计算。首次 A 数据产生时少了 audit.py 这一条输入指纹，结果计算不受影响。

完整重放时在新的实验分支执行上面的 6 条命令并去掉 --out 参数及其取值，生成 seat_A、rise_A 等默认目录。按以下顺序生成合并表及人体精度记录。

```powershell
python -B -X utf8 compare.py
python -B -X utf8 phases.py
python -B -X utf8 quant.py seat
python -B -X utf8 quant.py rise
```

- summary/totals.csv 的 hand、forearm、band 与 union 分别为旧手区、前臂、腕带和三区并集，两侧取帧内最大后再计超限并集、峰值、最长段及帧号区间。slip_sum 按两手固定 pairMask 相加。summary/groups.csv 为每一组风险的相交帧及 ≥12 和 ≥40 帧数，added、lost 均相对同条 A 计算。summary/trajectory.csv 与各动作目录的同名表同义。
- summary/sliding.csv 统计全片或短窗中不跨窗的所有相邻步长和固定 pairMask 步长。summary/phases.csv 另读取 seeds 下由原始运动自动生成的每侧逐帧相位，按连续区间记录，从当前阶段末帧到下一阶段的差分另列 next_transition_step。support 表示疑似支撑，release 可能含靠近或离开，具体方向结合 source_dr 及原拍摄意图判断。掌部代理有可能悬在空气中，滑移总量不等同于物理摩擦或承重。scope=E3_window 是上轮固定窗口，仅用于同口径回归。首次仅 A 汇总时遗漏 Path 导入，生成阶段表后未写入其输入清单，已修复并按字节核对阶段表相同。初态保存在 baseline_summary。
- quant.py 检查 C 包原始槽 A_ 中的身体和短裤索引及 0.01 mm 格点是否与冻结增量完全一致，另统计 float32 转换尾差，结果存入动作名_precision.json。该检查不重跑人体和服装。
- 生成 summary 后执行 `python -B -X utf8 profile_arm.py`，输出 speeds.csv 与 speed_summary.csv。采用目标骨轨的世界坐标，肘速与腕速为位移模长乘 24。elbow_minus_shoulder 和 wrist_minus_shoulder 先逐帧减去同侧肩关节中心的位置再作差分，只去除肩平移，没有旋转到肩骨局部轴。F009–017 区间用 F009 到 F016 出发的 8 个差分，F001–025 用前 24 个差分。delta_peak 为相对本条 A 的窗口峰值时刻偏移，rms_error_mm_s 为标量速率误差均方根。
