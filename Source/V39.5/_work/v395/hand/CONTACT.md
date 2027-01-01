# V39.5 手部接触与领巾回折

所有数据仅供授权的本地项目。保留原始 PMX《白毛少女》宁嗲我叫那路多的署名和使用限制。需要 Blender 5.3 与工程中使用的相同动作和对象名称。正式片段为 24 fps、701–1276 帧。接触求解内部单位为毫米。

## 人体层

在 B 动作的座高和髋部修正后，用当帧腿、内裙、侧裙、外套和下摆的实际三角形射线检测，分别沿身体局部侧向、合掌前向和腿面法向估算接触余量。合掌时用两掌点云与 KDTree 算顺着原本交叠方向的分离距离。对采样点的修正向量做时间域高斯滤波，σ 为 1.5 帧，前后各 6 帧。只在 IK-Wrist.L/R 的原位置曲线上加局部坐标增量。动作源没有与 C 全身混合，肘极轴、腕旋转和手指曲线在这个步骤保留。

使用 `assemble.py` 调用 `hand/adapt.py` 的 `apply(s)`，默认读 `controls.npy`，它是 576×2×3 的带符号世界坐标增量，索引顺序为帧、左/右、XYZ。单位毫米。必须在未应用手部增量的源场景上单次调用，重复执行会叠加。只把这些值视作控制器修正，最终腕骨位移需在依赖图里测量。

若需从原始 B 重新计算主时间轴缓存，在新读入 B.blend 的场景中执行下列代码。p 是包含 hand、lap 目录的 v395 绝对路径。应先另存重算结果检查差异，不覆盖原数据。

```python
import bpy, runpy, numpy as np
from pathlib import Path
p = Path(bpy.data.filepath).parent.parent / 'v395'
s = min(bpy.data.scenes, key=lambda c: c.name)
bpy.context.window.scene = s
runpy.run_path(str(p / 'lap/adapt.py'))['apply'](s)
hand = runpy.run_path(str(p / 'hand/adapt.py'))
d = hand['recalc_from_body'](s,701,1276,stride=1,reference_sample=True)
np.save(p / 'hand/recomputed.npy', d)
print(np.abs(d - np.load(p / 'hand/controls.npy')).max())
```

另一个动作片段使用 `apply(s,first,last,recalc=True,stride=1)`。此时按腕部距离采样，允许首帧不是 A 姿态。默认主片段缓存按原工程第一帧的侧向范围采样。腿裙修正、动作、脚锁和采样范围发生变化，重求结果也会不同。

修正有局限。离开座位、入座、双掌在衣服前相叠处改动较大，左右腕控制器峰值约 106、123 mm。坐姿接触包括畸变较大的宽袖在大腿上释放所需要的空间。滤波会将修正延伸至接触前后。手到裙面近距离不等同于整掌受力贴合，夹层和袖口残差需结合最终服装层复核。

## 领巾与蓝缎

在原有 V39 二次运动已经应用后的 live.blend 上独立计算。固定胸针上缘，以胸腔随动坐标下的侧滑、受压、回折、弧顶四个弯曲模式组成候选。逐帧计算实际网格与四块躯干裁片、手臂、袖口和蓝缎相对白色两叶的三角形交线代价。时间动态规划同时限制变形幅度及帧间跳变，最后短核滤波。每片只增加可编辑的纠正形态键与曲线，无拓扑和材质替换。它是离线接触修正，原有惯性缓存仍然生效。

在 v395 目录中执行

```
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/satin.py -- live produce
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/satincheck.py -- all
```

首条命令生成 satin.blend 与 hand/satin.json，第二条重新打开该中间工程并生成 hand/sat_review.json。satin.json 的 before 和 predicted 是离散候选评分，mm 是滤波后模式系数。sat_review.json 的 original 和 after 是实际重开对照。每帧中的三行依次为领巾右叶、左叶、蓝缎。三列为躯干布片、手和袖口、蓝缎对白叶。pairs 键的编号 0–3 依次为挂颈内裙、侧裙、钴蓝衣片、下摆，4–5 为左/右手臂，6–7 为左/右阔口袖，8–10 为此次三块处理对象。顺序索引均自 0 起。数值是三角形相交对数，不等同于穿透毫米数，也无法表征包含关系、接触压强或是否可见。后续袖筒、裙侧压缩会再次改变交线，以最终版的实测及实渲为准。

## 起身时的二次接触校正

袖部经过胸前的短暂时段在初次领巾校正后仍有实质性交叠。第二次仅处理这三片衣物的胸腔局部坐标增量，胸针一侧平滑衰减到零，以小旋转、横向折叠和受压模式为候选。带固定种子的候选姿态仅用于试算，不直接添加随机扰动。按实际网格相交代价、形变与相邻修正差共同选解，再针对第一轮选中的模式局部搜索。SVD 分解后存成右叶 7、左叶 6、蓝缎 8 个独立形态基。仅 1041–1074 之间可能非零，1039、1040、1075、1076 均为零。最大额外顶点位移分别约 27.7、24.9、87.8 mm。F1056、1060 仍有手部交线，F1059 两白叶有局部接触，不能宣称整段无穿透。

在已经调用 satin.py 的场景中，执行一次

```python
import runpy
print(runpy.run_path(str(p / 'hand/release.py'))['apply'](s))
```

这里的 p 是 v395 目录，s 是当前正式场景。此步骤需要 hand/satin.py 和 hand/release.npz。不能在已经有这些形态键的成品上再次叠加。

重建 release.npz 时，以原始 satin.blend 为输入，顺序执行以下四条命令。中间数据为 support.npz、sup1040.npz 至 sup1075.npz、response.npz。

```
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/support.py --
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/second.py --
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/fourth.py --
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/releasecheck.py --
```

releasecheck.py 重开 satin.blend，在内存应用增量，测量 1039–1076，并写 release_check.json。该文件 after 还包括右叶对白叶的交线（编号 9-8），before 仍沿用原始范围。统一统计需剔除该对。原始 V39.5 物理中间工程 live.blend 在 576 帧中领巾两片、蓝缎与四躯干布片、双手、两阔口袖及蓝缎对白叶共 38,837 个三角形对相交，涉及 228 帧。应用 satin 后为 8,732 对、68 帧，进一步叠加 release 后为 3,597 对、61 帧。手与领巾根部交线仍是主要残差。该对照使用同一中间工程；最终集成的袖口和裙片另有变化，不能替代最终工程验证。

## 旋掌前 D.blend 的独立复测

```
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/auditD.py -- all
python hand/report.py
```

这两条命令读取 D.blend 和 hand/satin.json，输出 hand/auditD.json 及 hand/audit_summary.json，不保存或更改工程。以 objects 的零起编号查阅 pairs。comparable 包含 3 件软挂件对四片躯干布料、双手和两阔口袖，以及蓝缎对双白叶。all 进一步纳入双白叶互交、连肩长袖、白色内袖、肩颈挂领、肩翻领、立领及腿部。新增检测项没有原始对照，单列作复核。三角形交线计数无法判断裁片是否可见，也可能包含预期接缝。局部法向深度在相交的挂件三角形及相邻一环顶点上，对手臂或阔袖最近三角形法线测量负向投影最大值。该方法受开口、薄壳、法向反转影响，不代表整体穿透深度或最短脱离距离。逐帧检测并不覆盖子帧。实际效果须结合连续渲染。

## 坐稳时的掌面转向试验

在已经整合袖身压缩、领巾和肘部的 D 场景上单次调用 hand/flat.py 的 apply(s)。只调整 945–1037 的双手 IK 旋转，不改首尾腕位和袖身控制。以腕骨局部长轴转向 90° 为坐稳时的名义旋前角，采用平滑入座和离座包络。用手面采样到腿裙实际三角形的向下射线估计支撑高度，借腕部俯仰使掌侧接近裙面，横向角度根据原始双手的中轴余量分别调整。保留动捕的骨盆、腕位、肘部和各指骨动画。该层属于姿态编辑，未实现刚体接触或手压衣物的力学求解。不能据此判断掌面每一点都与裙面接触。

在 v395 目录下，以下脚本依次重新采样旧 D、计算 flat.npy、生成独立试验工程及记录逐帧相交对。flat.py 作为导入模块时只应用姿态，不另存工程。重算必须使用手掌层叠加前的原始 D.blend。

```
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/palmscan.py --
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/flatfit.py --
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/flat.py --
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 4 -P hand/flattest.py --
```

flatcheck.json 按帧列出两手与四块躯干衣片的相交三角对数，以及阔袖与三块领巾飘带的相交三角对数。手与躯干衣片的总相交对从 5014 降至 3305，命中帧从 29 降至 8。阔袖与挂件的每帧计数保持不变。F945–948 仍有原有残差，F949 原无相交，试验版出现 28 对，F972 有 96 对，F1037 有 40 对。仅代表这个局部试验，不代表与其他后加修正同时作用时的整片表现。

## approved.blend 最终验收

正式整合脚本 finish.py 默认已将旋掌控制写入对应曲线。不得在 approved.blend 上第二次运行 flat.py。以同一工程原本的 v395 中间目录运行下式，自动执行 reportA.py，不保存 Blender 工程。

```
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -t 3 -P hand/auditA.py -- all
```

auditA.json 为最终工程的逐帧记录，auditA_summary.json 为连续区间和峰值统计。D.blend 是整合旋掌与后续补正前的试验工程。前文各步的诊断记录用于定位问题，最终版本以此处为准。comparable 的参照为本阶段套用领巾接触层之前的 live.blend，没有与动作来源 B 或 C 混为一谈。

palmar_patch 检查选取 11 帧。左右顺序均指角色自身。采用手腕骨局部坐标系，纵向距腕心约 24–70 mm、掌侧横向偏离骨轴至少 4 mm 的手部网格顶点，测量到挂颈裙、侧裙、钴蓝前襟的最近表面距离。palm_z 是腕局部掌向轴的世界竖直分量，接近 -1 为朝下。最近点、P10 和中位数是无符号距离毫米值，包含姿势与曲面弯曲的影响。掌侧采样带不是完整的手部解剖分区，不能用最近点直接推断掌心贴服或受力大小。
