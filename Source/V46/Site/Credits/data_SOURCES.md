# 基石少女 | V38.5 动捕输入资料

本库收录 15 份原始 BVH，共 54,501 行帧数据（含两行 CMU 校准姿势）。全部通过 HIERARCHY、层级配对、通道数、实际帧数、有限值与正向运动学复核。均为原始数据，非 Git LFS 指针。仅供当前个人学习与本地研究。

## 来源及授权

- [Bandai Namco Research Inc.](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) 两套数据为 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。保留署名、授权链接与改动说明，限非商业使用。原始协议见 [数据集 1](bandai/LICENSE_1.txt)、[数据集 2](bandai/LICENSE_2.txt)。
- [CMU Graphics Lab](https://mocap.cs.cmu.edu/) 研究数据经 Bruce Hahne 于 2010 年转换为 MotionBuilder BVH，由 [una-dinosauria](https://github.com/una-dinosauria/cmu-mocap) 镜像。不得将动作数据独立转售，转换后同样适用。详见 [READMEFIRST](cmu/READMEFIRST.txt)。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- [HOLD](https://github.com/rai-opensource/hold) 由 RAI Institute 与 Boston Dynamics 合作采集。使用原人体 100% 尺寸版本，遵循 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，须保留署名与修改说明。附[原协议](hold/LICENSE.txt)。
- 本目录 BVH 未改动。角色工程使用关节重定向、比例适配、时序重采样和接触修正等派生处理。动作许可并不覆盖角色资产本身。下列段落供选段参考，最终实际启用段落与重定向结果以动作工程记录为准。

## 实测输入

| 来源 | 文件与出处 | 帧数 | Hz | 旋转顺序 | 关节数 | 通道数 |
|---|---|---:|---:|---|---:|---:|
|bandai|[dataset-1_bow_happy_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-1/data/dataset-1_bow_happy_001.bvh)|138|30|ZXY|22|132|
|bandai|[dataset-1_bow_normal_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-1/data/dataset-1_bow_normal_001.bvh)|138|30|ZXY|22|132|
|bandai|[dataset-1_walk-back_normal_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-1/data/dataset-1_walk-back_normal_001.bvh)|31|30|ZXY|22|132|
|bandai|[dataset-2_walk-turn-left_normal_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/dataset-2_walk-turn-left_normal_001.bvh)|102|30|ZXY|22|132|
|bandai|[dataset-2_walk-turn-right_normal_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/dataset-2_walk-turn-right_normal_001.bvh)|100|30|ZXY|22|132|
|bandai|[dataset-2_walk_feminine_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/dataset-2_walk_feminine_001.bvh)|250|30|ZXY|22|132|
|bandai|[dataset-2_walk_normal_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/dataset-2_walk_normal_001.bvh)|273|30|ZXY|22|132|
|bandai|[dataset-2_walk_youthful_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/dataset-2_walk_youthful_001.bvh)|210|30|ZXY|22|132|
|bandai|[dataset-2_wave-both-hands_normal_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/dataset-2_wave-both-hands_normal_001.bvh)|201|30|ZXY|22|132|
|bandai|[dataset-2_wave-left-hand_normal_001.bvh](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/blob/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/dataset-2_wave-left-hand_normal_001.bvh)|197|30|ZXY|22|132|
|cmu|[14_31.bvh](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/014/14_31.bvh)|2095|120|ZYX|31|96|
|cmu|[14_32.bvh](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/014/14_32.bvh)|2638|120|ZYX|31|96|
|hold|[S0_normal_walk_0.bvh](https://github.com/rai-opensource/hold/blob/main/data/bvh/100_percent_scale/S0_normal_walk_0.bvh)|10472|120|XYZ,XZY,YZX,ZYX|29|90|
|hold|[shuffle_turn_in_place.bvh](https://github.com/rai-opensource/hold/blob/main/data/bvh/100_percent_scale/shuffle_turn_in_place.bvh)|23168|120|XYZ,XZY,YZX,ZYX|29|90|
|hold|[Walk_Random_Speed_Transitions_Take_001.bvh](https://github.com/rai-opensource/hold/blob/main/data/bvh/100_percent_scale/Walk_Random_Speed_Transitions_Take_001.bvh)|14488|120|XYZ,XZY,YZX,ZYX|29|90|

## 坐标、时间与骨架

以下帧号从 0 开始，包含端点。BVH 头未声明单位。以骨长与骨盆高度校核比例，并以每条层级实际 CHANNELS 声明读取平移和欧拉角。sources.json 记录时间步原值、每个关节的父节点、通道起点、静态偏移、文件 SHA-256 和校准测量。名义帧率用于排除文本末位舍入造成的漂移。

- Bandai 为 Y 向上，按厘米估算。每个关节都有平移通道，平移已包含基准局部位移，再叠加 OFFSET 会令长度翻倍。后退文件的 joint_Root 沿 Z 从 0 移至 −120 cm，Hips 为相对运动。其余九份样本 joint_Root 无位移，主要平移来自 Hips。统一按父子矩阵合成后提取世界骨盆轨迹。
- CMU 为 Y 向上，Hips 在层级顶端。参照 [CMU ASF 的源比例](https://mocap.cs.cmu.edu/info.php)，初估每单位为 0.0254/0.45 米。实测站姿骨盆约 1 米。F0 为转换者添加的面向 +Z 的 T 校准姿势，正式动作自 F1 开始。手指与拇指仅作骨架占位，勿当作逐指实测。
- HOLD 为 Z 向上，按米估算。世界根仅三个旋转通道，Hips 有平移。手部存在同名 End Site，无动画通道，按独立末端读取。SoleToe_Estimated 和 SoleHeel_Estimated 是足底估计点。正常行走样本的跟部最低点距世界零平面约 −25 mm 与 −21 mm，应按局部接触段估计地面。

## 选段依据

- 正常行走沿 +Z 约 10.08 米，前约 45 帧包含加速。feminine 与 youthful 的主要方向为 −Z。需先统一朝向，不能按左脚或右脚简单镜像。正常、轻柔、年轻三个片段的全段髋高变化范围约 52、51、86 mm。年轻版本两手最高约 1.20 与 1.11 米，摆幅更大。
- 单手挥手 F9–179 左腕越过 1.3 米高，右腕全程较低。双手打招呼 F11–185 左腕较高，双腕峰值约 1.49 与 1.53 米。正常鞠躬的髋至头部方向相对垂直轴的夹角在 F37–101 超过 10°，F58 达到 41.9°。happy 版本 F43–79 超过 10°，F61 达到 56.8°，节奏更快。
- [CMU 动作索引](https://github.com/una-dinosauria/cmu-mocap/blob/master/cmu-mocap-index-text.txt) 将 14_31 和 14_32 均标为在矮踏凳上坐下及起身。原始动作并非标准高靠背座椅，适配时须校准座高与髋位。14_31 首次坐下可检 F120–360，坐稳 F360–775，起身 F775–980。落座 F208 的髋头连线倾角达 87.5°，转移时应注意衣料穿插。14_32 首次坐下建议 F205–390，坐稳 F390–640，起身 F640–800。F185 仍在挪步，F790 已开始下一步。
- HOLD 正常行走前 150 帧适合检查自然静止，F150–1030 涵盖完整起步至停止。变速行走 F200–1340 涵盖加减速，F1340–1620 接近半周转身。小步转体 F360–1510 约 60°。航向按两髋连线估算。

运行 Python + NumPy + SciPy 的 source_check.py 可重新生成 sources.json。该脚本只读取本地数据，不执行下载仓库中的代码。
