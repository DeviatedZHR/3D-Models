# V48 使用说明

下文原样保留 V45 取样记录。V48 中全部 9 条为历史回归，不作为本轮盲测。独立导入用 new_take.py，默认读取 Motion 上级目录中唯一的 V48 制作母版，校验绑定后在独立目录写入目标骨架。命令和网页重算流程见 [接入与复测](../WebDev/接入与复测.md)。

# 基石少女 V45　动捕、坐标与重定向

本轮从本地 15 份 BVH 中选出 **9 个动作、857 个输出样本**。每个动作从自己的源文件开始，不拼接旧片，播放速率统一为 24 Hz。相同姿态轨道供原始、自动、专项模式复用。旧版单手挥手、普通鞠躬、CMU 14_31、HOLD 起步及小步旋转仍留在历史播放器。没有把这些表演重命名作为新测试。

## 固定样本

| 片段 | 分组 | 原始 BVH | 原帧（含两端） | Blender 帧 | 样本 |
|---|---|---|---:|---:|---:|
| both 双手招呼 | 开发 | dataset-2_wave-both-hands_normal_001 | 0–200 | 1501–1661 | 161 |
| happy 开心鞠躬 | 开发 | dataset-1_bow_happy_001 | 0–137 | 1672–1782 | 111 |
| soft 轻柔步行 | 开发 | dataset-2_walk_feminine_001 | 45–149 | 1793–1876 | 84 |
| left 左转行进 | 开发 | dataset-2_walk-turn-left_normal_001 | 0–101 | 1887–1968 | 82 |
| back 后退一步 | 开发 | dataset-1_walk-back_normal_001 | 0–30 | 1979–2003 | 25 |
| speed 变速步行 | 开发 | Walk_Random_Speed_Transitions_Take_001 | 450–910 | 2014–2106 | 93 |
| seat 矮凳坐下与起身 | 独立 | 14_32 | 190–810 | 2117–2241 | 125 |
| young 青春步行 | 独立 | dataset-2_walk_youthful_001 | 37–156 | 2252–2347 | 96 |
| right 右转行进 | 独立 | dataset-2_walk-turn-right_normal_001 | 0–99 | 2358–2437 | 80 |

- 原帧从 0 开始。BVH 原帧按原时间间隔采样到 24 Hz，终点取最近整数样本并限制在原时段内，未按动作难度调速。表内片段之间的 10 帧为剪辑间隔，不属于录制，也不计入两组统计。Blender 逐段使用时间标记和预览区间。
- 开发集 556 帧，独立集 301 帧。划分文件 [split.lock.json](split.lock.json) 在形变开发前写定，SHA-256 为 b53b0343058a3272f2be37695042ad04ba2da7c2647901eb3ea1749b6d06158c。九个片段源文件相异。独立指未参与本轮衣物算法调参，也不属于 V44 的 673 帧接触解。历史工程对同批原始资源有过选段和试转，因此不能说此前没有人见过这些录制。左右转向来自同一采集系列，独立测试并不等同于跨演员、跨服装或跨骨架保证。
- 风险最高的独立项是低凳坐起，其中有明显屈髋、前倾和手臂靠近躯干。测试未加座椅碰撞。其余两个独立项检查步幅、摆臂、转向与裙片响应。另列三个未启用的备用区间，plain 为独立文件，seat2 和 speed2 是其他时段，不能当作两个全新的采集来源。若再次以留出结果调参，应重新冻结足量的新录制。
- 双手招呼覆盖回应手势。没有单独的指向引导或告别。happy、feminine、youthful 为来源标签，未添加情绪曲线。对缺乏逐指采样的来源，保留角色静态指姿。手指在世界中随腕部运动，不能将其理解成真人手指捕捉。

## 来源与使用范围

全部 15 份原始 BVH 和许可文本保存在 [sources](sources/SOURCES.md)，复制前后逐一校验 SHA-256。[sources.json](sources/sources.json) 给出逐文件网址、校验值、通道、父子层级、帧数和帧率。4 个许可文件校验值见其中的 licenses_sha256。各片段的 control/同名 JSON 另含实际读取时间步、转换矩阵、骨长比例及映射。授权范围分别适用于相应数据，角色、美术资源及包含这些资源的网页和工程仍遵循自身限制。本包只供个人本地研究。

| 来源 | 输入与许可 | 本轮使用 |
|---|---|---|
| [Bandai Namco Research Inc.](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) | 数据集 1、2 均为 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。22 个有通道的节点，132 通道，Y 向上，30 Hz | 七段。保留署名、协议及修改说明，限非商业使用。[协议 1](sources/bandai/LICENSE_1.txt) · [协议 2](sources/bandai/LICENSE_2.txt) |
| [CMU Graphics Lab](https://mocap.cs.cmu.edu/) · [una-dinosauria 镜像](https://github.com/una-dinosauria/cmu-mocap) | Bruce Hahne 的 MotionBuilder BVH 转换版。31 关节，96 通道，Y 向上，120 Hz | 一段。转制者未添加额外限制，CMU 主页禁止直接转售数据，包括转换格式。[转换说明](sources/cmu/READMEFIRST.txt) |
| [HOLD](https://github.com/rai-opensource/hold) | RAI Institute 与 Boston Dynamics 合作。100% 尺寸，29 关节，90 通道，Z 向上，120 Hz | 一段。按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名并标明修改。[原协议](sources/hold/LICENSE.txt) |
| [pixiv VRoid Project 的 BOOTH 动作包](https://booth.pm/ja/items/5512385) | 页面提供 7 个 VRMA，含问候、转身与屈伸。条款限制未经许可、可以提取或重新绑定的再分发 | 仅查阅。未将文件或可提取的衍生轨道打入归档 |

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

**修改说明**　所有源 BVH 原字节未改。衍生输出经过选段、坐标变换、24 Hz 重采样、角色骨长与控制器空间适配、足底支撑处理及游戏骨架转换。衣物形变计算是独立后续步骤。

## 从 BVH 到 156 骨

1. bvh385.py 解析各关节自己的通道和旋转顺序。源层级先做正向运动学，再对世界关节位置线性插值、对旋转做球面插值。Bandai 的显式平移已包含静态偏移。CMU 的 F0 为校准 T 姿。HOLD 的世界根与 Hips 平移只合成一次。
2. retarget.py 使用角色校准过的腿长缩放。以髋、肩连线和竖直轴定向，保留源髋中心相对位移。胸廓、骨盆及头部分别求姿态，脊柱分段插值。按源上下臂方向和角色两段长度构造腕部 IK 目标，肩控制器跟随锁骨，肘极向量使用弯曲方向与连续偏置。手腕朝向通过整段拟合的一次固定局部基变换传递原始旋转。原有 V38.5 的 C 分支手臂让位、动作缩幅、跨段补偿及坐姿造型均未启用。
3. 从低速度、低高度踝部样本估计脚朝向和地面。按目标角色鞋底凸包估算脚底高度，支撑区间内平滑约束踝部目标。坐下、行走或招呼共用同一求解函数，函数不读片名和帧号。支撑误差见下文。
4. export.py 以 Blender 后台读取制作母版的 RIG_FEMEND。通过新动作曲线驱动控制器，不加载服装位移，屏蔽旧骨架动作和形态动作。control/同名 NPZ 内有 names、pos（局部米）和 quat（局部 WXYZ）。使用 83 根共同骨的世界矩阵，经奇异值分解排除尺度，再与绑定矩阵求差。添加水平 Root 和 72 根按父级刚体变换继承的 Hair、Sleeve、Silk、Drape 骨。无旧动作辅助骨时序。每个 .bin 为小端 float32，形状 [样本,156,7]，前四列表示蒙皮旋转 XYZW，后三列为已运动的世界骨轴原点，Blender Z 向上，单位米。点 x 经单骨作用后为 R(x − pivot) + head。骨序和绑定轴心见 [rig156.json](rig156.json)。
5. ../Studio/tracks.py 的 extend(s,game) 在原场景追加独立段。母版使用控制器，游戏版按父级世界姿态与绑定矩阵反解骨骼局部通道。旧 Fit 和表情轨道在新时段归零。Blender 的 V44 立领为独立的静态形态键，切换只影响 0947 的 15 个点。不要把它当作新动作的颈部动态求解。两版共 18 个时刻分别复核，15 个目标网格响应差均为零，见 ../Studio/base_game.json 与 base_master.json。

## 动作与脚底实测

下表源自 [body_qa.json](body_qa.json)。对网页实际 GLB 鞋底 Game_0962、0964 各 252 个点求世界高度，以 z=0 为水平面。任一鞋底低于 −1 mm 就计该帧一次。相邻两帧中，同一只鞋至少 3 个相同点都在 ±3 mm 内、水平包围框对角线达到 90 mm 时，记录这些点的水平位移中位数。滑移按左右脚分别统计。低凳座椅支撑、质心稳定域和地面反力未测，不能由髋轨迹或近地状态直接推断。

| 片段 | Root 水平累计路程 m | 最低鞋底 mm | 低于 −1 mm 帧 | 平脚单步漂移峰值 mm |
|---|---:|---:|---:|---:|
| both | 0.096 | −0.71 | 0 | 0.45 |
| happy | 0.404 | −13.44 | 111 | 1.73 |
| soft | 3.980 | −10.54 | 55 | 7.97 |
| left | 3.275 | −9.38 | 63 | 7.44 |
| back | 1.122 | −5.53 | 17 | 4.10 |
| speed | 3.177 | −4.46 | 52 | 5.38 |
| seat | 0.646 | −15.57 | 124 | 8.88 |
| young | 5.416 | −8.94 | 50 | 5.97 |
| right | 3.540 | −8.39 | 57 | 11.61 |

- 开发集低于 −1 mm 的样本 298/556，独立集 231/301。两组稳定接触候选分别为 754 与 332 个相邻脚帧对，水平漂移均值 0.635、1.490 mm，P95 为 3.013、4.880 mm。这是重定向残余误差，三种衣物模式共享。鞋底凸包估计量与最终落地状态有差异，座姿和快速转向应优先做最终鞋骨反馈校准。
- 相对首帧的双髋中心轨迹与经过比例、轴向换算的源轨迹最大差小于 0.0011 mm。腕骨轴心与按目标骨长构造的 IK 目标最大差小于 0.0008 mm。这两项只校验控制器传递精度。角色骨长、肩宽、静止指姿与真人不同，不能以此声称逐指或每个关节的世界轨迹与真人完全相同。
- 72 个辅助骨相对父骨刚性继承的位置峰值误差小于 0.00047 mm。追加轨道后，原 673 帧的旧游戏版 996 条和母版 3399 条控制、表情及形态曲线样本最大差为零。857 个新样本中，游戏版 156 骨与二进制轨道骨轴心差小于 0.00341 mm，母版 83 根共同骨小于 0.00050 mm。见 ../Studio/tracks_game.json、tracks_master.json。此项只测动画输入，不替代衣片网格与实际显示验收。

## 新动作与复测

在 V45 的工作副本执行。运行环境为 Python 3.12、NumPy、SciPy 和 Blender 5.3.1。以下示例假定 blender 已放入 PATH，也可在 --blender 后给可执行文件完整路径。

~~~powershell
python -B Motion/new_take.py Motion/sources/bandai/dataset-1_walk-back_normal_001.bvh Scratch/new-import --id replay --blender blender --credit "Bandai Namco Research Inc. CC BY-NC 4.0"
python -B Motion/body_qa.py
~~~

第一行在新的独立目录生成 BVH 副本、控制轨道、校验记录和 replay.bin，不改研究清单。同一后退片段更名重导的二进制与 back.bin 逐字节一致，见 [import_receipt.json](import_receipt.json)。使用 --first 和 --last 指定源帧，--family 可指定 bandai、cmu、hold。其他骨架、单位或不同的平移语义需要重新核对别名、轴向、足底与腕部校准。此入口只生成原始轨道，供通用衣物求解器读取。添加到新版本时另行生成衣物层、更新展示清单并验收，不把额外动作写入本轮固定研究集。

在副本中重新生成冻结的九条原始轨道，依次运行以下命令。重建全部控制器和原始二进制会覆盖副本中的同名文件。export.py 优先读取同级历史 V44 工程。仅保留独立包时自动读取本包母版。Studio/check_tracks.py 和 Studio/sample.py 用于原始 V44 的前后回归，复算这些历史对照才需要原 V44 工程。

~~~powershell
python -B Motion/retarget.py
blender --factory-startup -b -t 6 --disable-autoexec --python-exit-code 1 -P Motion/export.py
python -B Motion/body_qa.py
~~~
