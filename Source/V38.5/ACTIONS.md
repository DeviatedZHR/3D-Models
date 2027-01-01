# 基石少女 · V38.5 真人动捕动作库

**快速预览**　打开未烘焙的 V38.5 角色工程，选择身体骨架 `RIG_FEMEND`。在「动画摄影表 → 动作编辑器」中选 `38.5 C · 连续体态 / 24fps`，播放 **701–1276 帧**。这条 24 秒的连续动作串起挥手、鞠躬、坐下、坐稳、起身和起步到停稳。想比较接触修正前的身体运动，可换成 `38.5 B · 连续体态 / 24fps`。旧 V38 手工动作仍作关节验证基准。

**单独取用**　每个独立动作都从 Blender **701 帧**起写入。可按下表动作名搜索，将预览范围设到表中末帧，播放速度保持 24 fps。通过非线性动画编辑器组合时先对齐支撑脚、髋部位置和朝向。站立段与行走段具有不同的根位移，直接首尾拼接可能跳步。

**版本边界**　表中 23 个片段各有 B、C 两个可编辑身体 Action，共 46 个。B 保留真人运动的方向与节奏，已适配角色骨长、控制器和坐标系。C 在 B 的基础上加入角色动作幅度、足部支撑、手腕轨迹、袖筒余量和手指放松等调整。连续体态、视线和 V39 物理烘焙另计。切换独立 Action 不会自动切换表情、座椅或生成新的物理缓存。

## 五段主线与坐姿衔接

源帧从 0 起算、两端均计入。工程帧按 Blender 时间轴标注。三组对比中的 A 为 V38 原手工动作，B 与 C 共享同一动捕片段和采样时刻。A 与真人表演时长不同，不宜把相同屏幕帧号当作相同动作相位。

| 片段 | A 原动作帧 | B/C 连续体态帧 | 选用动作 | 源 BVH | 源帧 | 原始帧率 |
|---|---:|---:|---|---|---:|---:|
| 左手挥手 | 819–852 | 719–784 | `waveclose` | `dataset-2_wave-left-hand_normal_001.bvh` | 0–37.5、145–196 | 30 Hz |
| 鞠躬 | 853–876 | 813–883 | `bow` | `dataset-1_bow_normal_001.bvh` | 24–112 | 30 Hz |
| 坐下 | 918–941 | 900–958 | `sit` | `14_31.bvh` | 136–424 | 120 Hz |
| 坐姿衔接 | — | 965–1021 | `sitidle` | `14_31.bvh` | 427–709 | 120 Hz |
| 起身 | 950–971 | 1029–1075 | `rise` | `14_31.bvh` | 714–946 | 120 Hz |
| 起步、行走、停稳 | 776–818 | 1092–1246 | `startstop` | `S0_normal_walk_0.bvh` | 180–950 | 120 Hz |

- **为什么主线行走选用 HOLD**　`startstop` 取自 100% 人体尺寸的原始记录，包含加速、稳定步态和减速。Bandai 的 `walk`、`walkfeminine` 和 `walkyouthful` 是单独的 61 帧常速片段，便于只比较气质。
- **挥手保留了什么**　`waveclose` 从 197 帧原始左手挥手中截取开头与收手，先按 24 fps 采样，再将 0–30 与 116–157 两段通过 7 个样本的同相位交叉过渡合成 66 帧。源帧 37.5 是相邻两帧的插值位置。中间重复挥动已剪掉，保留的部分按原速播放。看完整表演请选 `wavefull`。
- **坐下与起身**　两段 CMU 数据原本拍摄于矮踏凳。主线使用 14_31 的第一次坐起，`sitidle` 保留坐稳过程。14_32 是另一组候选。C 按角色座椅和衣物范围限制过度前倾并重新安置掌腕，保留真人下沉、坐稳、前倾和抬髋的时序。
- **连接区间**　F701 从 A-Pose进入首段，相邻动作之间使用平滑位置过渡和同半球四元数归一化插值。C 在衔接鞠躬与落座时另给左手腕绕开衣物的余量。F1247–1276 延续末姿给二次运动衰减。连接段不属于原 BVH 逐帧采样。

## 独立动作索引

下表列出 **C 版完整动作名**。查 B 版时，将开头的 `38.5 C` 换成 `38.5 B`，其余字符相同。独立动作的帧号与上面连续体态中的出现位置分开计算。候选均已重定向，仍需在新镜头或组合动作中检查接触与层间关系。

| 用途 | Blender Action | 源 BVH | 源帧 | 独立动作帧 | 样本数 |
|---|---|---|---:|---:|---:|
| 主线 · 挥手 | `38.5 C · waveclose / waveclose` | `dataset-2_wave-left-hand_normal_001.bvh` | 两段，见上表 | 701–766 | 66 |
| 主线 · 鞠躬 | `38.5 C · 鞠躬 / bow` | `dataset-1_bow_normal_001.bvh` | 24–112 | 701–771 | 71 |
| 主线 · 落座 | `38.5 C · 坐下 / sit` | `14_31.bvh` | 136–424 | 701–759 | 59 |
| 衔接 · 坐稳 | `38.5 C · 坐姿待机 / sitidle` | `14_31.bvh` | 427–709 | 701–757 | 57 |
| 主线 · 起身 | `38.5 C · 起身 / rise` | `14_31.bvh` | 714–946 | 701–747 | 47 |
| 主线 · 走停 | `38.5 C · startstop / startstop` | `S0_normal_walk_0.bvh` | 180–950 | 701–855 | 155 |
| 自然待机 | `38.5 C · 待机 / idle` | `S0_normal_walk_0.bvh` | 0–180 | 701–737 | 37 |
| 正常行走 | `38.5 C · 行走 / walk` | `dataset-2_walk_normal_001.bvh` | 46–121 | 701–761 | 61 |
| 轻柔行走 | `38.5 C · walkfeminine / walkfeminine` | `dataset-2_walk_feminine_001.bvh` | 52–127 | 701–761 | 61 |
| 活泼行走 | `38.5 C · walkyouthful / walkyouthful` | `dataset-2_walk_youthful_001.bvh` | 40–115 | 701–761 | 61 |
| 稳定步态 | `38.5 C · holdwalk / holdwalk` | `S0_normal_walk_0.bvh` | 355–655 | 701–761 | 61 |
| 收步 | `38.5 C · walk_end / walk_end` | `S0_normal_walk_0.bvh` | 650–950 | 701–761 | 61 |
| 变速行走 | `38.5 C · speedchange / speedchange` | `Walk_Random_Speed_Transitions_Take_001.bvh` | 315–1135 | 701–865 | 165 |
| 后退 | `38.5 C · back / back` | `dataset-1_walk-back_normal_001.bvh` | 0–30 | 701–725 | 25 |
| 行走左转 | `38.5 C · turnleft / turnleft` | `dataset-2_walk-turn-left_normal_001.bvh` | 0–101 | 701–782 | 82 |
| 行走右转 | `38.5 C · turnright / turnright` | `dataset-2_walk-turn-right_normal_001.bvh` | 0–99 | 701–780 | 80 |
| 小步转身 | `38.5 C · shuffle / shuffle` | `shuffle_turn_in_place.bvh` | 13700–14580 | 701–877 | 177 |
| 左手挥手前段 | `38.5 C · 左手挥手 / wave` | `dataset-2_wave-left-hand_normal_001.bvh` | 0–80 | 701–765 | 65 |
| 左手挥手全段 | `38.5 C · wavefull / wavefull` | `dataset-2_wave-left-hand_normal_001.bvh` | 0–196 | 701–858 | 158 |
| 双手打招呼 | `38.5 C · waveboth / waveboth` | `dataset-2_wave-both-hands_normal_001.bvh` | 0–200 | 701–861 | 161 |
| 轻快鞠躬 | `38.5 C · bowhappy / bowhappy` | `dataset-1_bow_happy_001.bvh` | 15–106 | 701–774 | 74 |
| 备选落座 | `38.5 C · sit32 / sit32` | `14_32.bvh` | 190–454 | 701–754 | 54 |
| 备选起身 | `38.5 C · rise32 / rise32` | `14_32.bvh` | 560–811 | 701–751 | 51 |

## 校准、根运动与骨骼映射

BVH 只给关节偏移、通道及时间步，未显式声明长度单位。下表分开列出源单位估计和按人物腿长求得的**有效缩放**。目标左右腿使用原骨架，校准参考腿长约 0.74786 m。实际缩放来自双侧髋至膝、膝至踝长的统计值，不能在导入后再乘一次源单位换算系数。

| 来源 | 名义频率 | 向上轴 | 欧拉通道顺序 | 源单位估计 | 有效缩放，米/源单位 |
|---|---:|---|---|---|---:|
|Bandai 1 / 2|30 Hz|Y|ZXY|厘米|0.0093405–0.0093426|
|CMU 014|120 Hz|Y|ZYX|0.0254 / 0.45 米|0.0498023|
|HOLD 100%|120 Hz|Z|XYZ, XZY, YZX, ZYX|米|0.8635200–0.8787196|

1. **读取。** 逐层读取每一行 CHANNELS，先求原始采样时刻的世界空间位置与旋转。Bandai 全关节带显式位置，读取到的位置替代相应轴的静态 OFFSET。后退片段的 `joint_Root` 沿 Z 移动 −120 cm，`Hips` 另有局部运动，两者只通过层级合成一次。其余九个 Bandai 记录使用静止世界根。HOLD 的 `Z_UP_WORLD_ORIGIN` 仅旋转，位置在子关节 `Hips` 上。
2. **朝向与比例。** 由头至双踝估计上轴，髋线、肩线确定左右方向，以首个样本的双踝中点作为共同原点。CMU 第 0 帧为转换时添加的 T 姿势，仅参与校准。沿用角色的第 25 帧控制器空间和第 1 帧 A 姿，按实际臂长与肩宽重建目标。左右肢体分别求解。
3. **时间。** 直接使用 BVH 的 Frame Time。世界位置做线性插值，关节旋转做球面插值，再以 24 fps 采样。末端按最接近的整帧取样。写入 Blender 的是控制器局部坐标和 WXYZ 四元数，连续帧统一四元数符号。

表中示例使用角色左侧，右侧按对应骨名映射。每个版本的身体片段对 46 个目标控制骨写入适用的位置或旋转通道。

| 部位 | Bandai 参考 | CMU / HOLD 参考 | 角色控制 |
|---|---|---|---|
| 骨盆与根位移 | `Hips`、双侧 `UpperLeg` | `Hips`、双侧 `UpLeg` | `TORSO-Spine`，补偿骨盆中心与控制骨枢轴的偏置 |
| 躯干、头颈 | 双髋线、肩线、`Neck`、`Head` | 双髋线、肩线、`Neck`、`Head` | `FK-Spine`、`FK-RibCage`、`FK-Chest` 分配躯干转动，`FK-Neck` 和 `FK-Head` 分别求解 |
| 肩臂、手腕 | `Shoulder_L`、`UpperArm_L`、`LowerArm_L`、`Hand_L` | `LeftShoulder`、`LeftArm`、`LeftForeArm`、`LeftHand` | `FK-Shoulder.L`、`IK-Wrist.L`、`POLE-UpperArm.L` |
| 腿、脚、脚尖 | `UpperLeg_L`、`LowerLeg_L`、`Foot_L`、`Toes_L` | `LeftUpLeg`、`LeftLeg`、`LeftFoot`、`LeftToeBase` | `IK-Foot.L`、`POLE-Thigh.L`，按支撑脚旋转反算膝极向 |
| 手掌、手指 | 手腕与末端方向 | CMU 指根方向、HOLD 手掌末端 | `IK-Wrist` 估算掌面，C 另用 `FK-Finger_*` 调整放松和张合。没有逐指实测 |
| 眼神与表情 | 无眼动通道 | 无眼动通道 | V37 的 `37 · 表情与视线` 单独控制眨眼、微笑与视线，沿用头部骨架 |

## 如何判断接触修正

- **支撑与脚滑。** C 先用鞋底凸包和低速支撑段识别地面，再将平稳接触区间的位置与方向收敛到局部中位值。连续体态和 C 的 `startstop` 另用已蒙皮的鞋底网格做残差修正。因此 `clips/*.json` 中控制器估计值与最终鞋底实测值口径不同。
- **坐姿与衣物。** C 的骨盆下沉目标约 0.336 m、后移约 0.34 m，按座椅与角色比例设定。接近坐稳时混入已有手腕接触朝向，结合角色双腿相对骨盆的抬升角修正四件裙片。更换座高或服装后应复查膝面、掌指、后摆和脚底。
- **动作与物理分开。** V39 真人动捕试验由 C 连续体态在无外加风条件下驱动，身体带动发束和服饰。改动作、位移或时间后须重新采样和积分。单独动作本身不携带这条 576 帧的二次运动。

下表为 F1092–1246 的行走实测。仅统计相邻两帧内同一组鞋底顶点均处于地面 ±3 mm 且纵向覆盖至少 90 mm 的平足支撑，逐帧取水平位移中位数。B/C 合格样本数量不同，分别列明。此指标不涵盖所有离地、脚跟滚动或起落相。

| 版本、侧别 | 平足相邻样本对 | 平均位移 mm/帧 | P95 mm/帧 | 最大 mm/帧 | 最低鞋底相对地面 mm |
|---|---:|---:|---:|---:|---:|
| B 左 | 82 | 2.083 | 6.834 | 13.674 | -26.368 |
| B 右 | 68 | 2.686 | 8.285 | 12.560 | -25.314 |
| C 左 | 70 | 0.379 | 0.956 | 3.372 | 0.043 |
| C 右 | 62 | 0.445 | 1.083 | 1.399 | 0.050 |

首轮平足修正后，左 F1152、右 F1165 的鞋跟仍提前擦地，单点水平位移峰值达 97.50 和 70.65 mm。终版用 HOLD 的 SoleHeel_Estimated 纵向高度、水平减速和落跟后局部地面恢复摆动足跟弧，按角色与原骨架腿长比 0.87742 换算。在两帧都进入地面 ±3 mm 的同一鞋底顶点中取单点水平位移最大值，终版左脚 10.71 mm，右脚 9.78 mm。此口径包含滚动，近地样本集合也随落跟时机变化，依然存在残余滑移。详见 shoe_B.json、shoe_studio.json（第一遍）、shoe_studio2.json（终版）及 heel.py、sole.py。

## 本地复核与使用范围

- `actions.json` 保存独立动作名和原帧范围。每个 `clips/<动作代号>.json` 记录实际采样数、原始时间步、SHA-256、校准矩阵、来源关节、控制骨及角度变化。挥手短版请同时查看 `source_ranges_zero_based` 与 `crossfade_samples`。
- `bvh385.py` 读取 BVH，`library385.py` 指定选段，`retarget.py` 计算 B/C，`compose.py` 创建独立 Action 与连续体态。原始 23 组位置和四元数经重新生成比对，`retarget_rebuild.json` 内最大绝对偏差均为 0。此检查在鞋底网格残差修正之前完成，仅说明输入与计算可复现。
- [Bandai Namco Research Inc.](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) 两套动捕按 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) 使用。[HOLD](https://github.com/rai-opensource/hold) 由 RAI Institute 与 Boston Dynamics 合作采集，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- [CMU Graphics Lab](https://mocap.cs.cmu.edu/) 原始数据由 Bruce Hahne 转换为 BVH，[una-dinosauria](https://github.com/una-dinosauria/cmu-mocap) 提供镜像。保留 NSF EIA-0196217 致谢，禁止单独转售原始或转换数据。
- 原始 BVH 在本项目中未经改写。派生动作经过上述重定向、截段、插值及接触调整。原 PMX 服装作者为宁嗲我叫那路多。整个角色工程仅供个人非商业学习与本地研究，不公开分发。原始链接、校验值及授权文件见 `data/SOURCES.md` 与 `data/sources.json`。
