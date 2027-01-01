# 基石少女 V55.5 · N1 动作来源

## 走近

[HOLD · Humanoid Omniskill Loco-manipulation Dataset](https://github.com/rai-opensource/hold) · RAI Institute 与 Boston Dynamics。采用 [S0_normal_walk_0.bvh](https://github.com/rai-opensource/hold/blob/main/data/bvh/100_percent_scale/S0_normal_walk_0.bvh) 原始人体尺寸版本。授权为 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，附 HOLD-LICENSE.txt。

从原始动捕中保留起步和结束两段。以第 0 帧为起点计算，选取 180–405 和 758–1000 两段。按步态相位将 375–405 与 758–788 重叠，合为五步。源采样约 120 Hz，工程采用 24 fps。依据角色腿长、鞋底轮廓、接触位置和肩宽调整步幅、足部滚动、屈膝、手臂摆动和收步。起步与收步都源于同一条记录。

## 挥手

沿用 M1 中改编的右手问候动作。将右肩和手腕的过渡与步行末段混合，放缓收手。保留 M1 原动作和欠身。原始数据署名和修改记录如下。

© 2022 Bandai Namco Research Inc. All Rights Reserved.

[Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) 的两段 BVH 使用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，仅限非商业使用。原许可文本见随附的 LICENSE_1.txt 和 LICENSE_2.txt。模型与动作的授权范围分别适用。

- Dataset 2，dataset-2_wave-both-hands_normal_001.bvh。取右臂、掌面方向、肩线与头颈变化。原帧 0 至 50 与 160 至 200 交叠，按角度重定向，缓入起手并控制肘弯、旋腕和袖口间距，左臂保持放松。
- Dataset 1，dataset-1_bow_normal_001.bvh。提取躯干前倾、颈部俯仰和肩线变化，缩小动作幅度，双臂自然下落。没有移植原始交叠手势和足部平移。
- 以本地 V49 的 BVH 读取器和 V53.7 的小刻骨架映射为基础，转换为每秒 24 帧。手指、视线、眨眼、笑容、衣摆阻尼和接续动作经过角色适配。新动作在 B1 场景的 180 至 354 帧。

## 本版

新片段在 B1 场景的第 360 至 531 帧。保留前述素材各自的许可条件。成片中的挥手包含仅限非商业使用的动作数据。未附原始 BVH。角色与动作素材各自适用对应授权。
