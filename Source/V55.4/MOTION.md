# 基石少女　V55.4 · M1　动作来源

© 2022 Bandai Namco Research Inc. All Rights Reserved.

[Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) 的两段 BVH 使用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，仅限非商业使用。原许可文本见随附的 LICENSE_1.txt 和 LICENSE_2.txt。模型与动作的授权范围分别适用。

- Dataset 2，dataset-2_wave-both-hands_normal_001.bvh。取右臂、掌面方向、肩线与头颈变化。原帧 0 至 50 与 160 至 200 交叠，按角度重定向，缓入起手并控制肘弯、旋腕和袖口间距，左臂保持放松。
- Dataset 1，dataset-1_bow_normal_001.bvh。提取躯干前倾、颈部俯仰和肩线变化，缩小动作幅度，双臂自然下落。没有移植原始交叠手势和足部平移。
- 以本地 V49 的 BVH 读取器和 V53.7 的小刻骨架映射为基础，转换为每秒 24 帧。手指、视线、眨眼、笑容、衣摆阻尼和接续动作经过角色适配。新动作在 B1 场景的 180 至 354 帧。
