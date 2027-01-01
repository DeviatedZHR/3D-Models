# 基石少女 V58 · T1 动捕记录

沿用 V57-S1 的完整角色、眼型、发束、动作和许可记录。新动作以 24 fps 播放，按原速重采样。不同动捕之间直接切换镜头。区间从 0 起算，保留首尾帧。

| 工程帧 | 片段 | 来源 |
|---|---|---|
| 3750–3833 | 行进中迅速转身 | CMU 69_11.bvh，281–696 |
| 3834–3929 | 双脚支撑下蹲起身 | HOLD squatting_001.bvh，490–965 |
| 3930–4014 | 双臂过头 | Bandai dataset-2_raise-up-both-hands_masculine_050.bvh，全长 |
| 4015–4096 | 走步回身 | HOLD S0_normal_walk_0.bvh，9030–9435 |
| 4097–4278 | 慢速深蹲 | HOLD squating_000.bvh，895–1800 |
| 4279–4321 | 右臂快速高举 | Bandai dataset-2_raise-up-right-hand_youthful_001.bvh，全长 |

另取反向转步 S0_normal_walk_0.bvh 8070–8545、蹲起 squating_000.bvh 160–635、双手上举 dataset-2_raise-up-both-hands_normal_001.bvh 和左手上举 dataset-2_raise-up-left-hand_active_001.bvh 全长，在工程外单独重定向验证。以上均使用同一套衣层规则。动作按角色比例、鞋底、躯干前倾和肩肘活动范围重定向，表情由原有形态键驱动。

- [CMU Graphics Lab](https://mocap.cs.cmu.edu/) 的 [69_11](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/069/69_11.bvh)，Bruce Hahne 转换版。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. 详见 Motion/CMU-READMEFIRST.txt，源动捕不得单独转售。
- [HOLD](https://github.com/rai-opensource/hold/tree/main/data/bvh/100_percent_scale)，RAI Institute 与 Boston Dynamics，100% 身高版，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。详见 Motion/HOLD-LICENSE.txt。
- [Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) 数据集 2，© 2022 Bandai Namco Research Inc. All Rights Reserved. 采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，限非商业使用。保留 Motion/LICENSE_2.txt。
