# 基石少女 V61 · 动作来源与使用范围

## 《引路》

引导手势使用 [Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) 数据集 1 中的 dataset-1_guide_normal_001.bvh，共 86 个源采样，约 30 fps。镜像、重新定时并重定向到角色上半身，调整肩部方向、前臂扭转分配、手指和掌向。角色的注意、回望、点头、呼吸、神态与镜头为本项目的编排。素材记录见 Audit/moveguide.json。

© 2022 Bandai Namco Research Inc. All Rights Reserved. 采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，限非商业使用。

## 三段变速动作

沿用 V58-T1 的身体、位移和表情，在 Blender 内改变播放速度，按新动作计算衣裙、银发、腰羽和丝带。没有复制原来的附属动态曲线。原始来源和许可详见 [V58 的动捕记录](../V58/MOTION.md)。

| 片段 | 来源与源区间 | 新播放速度 |
|---|---|---|
| 行进中急转 | CMU 69_11，281–696 | 约 1.22 倍 |
| 双脚蹲起 | HOLD squatting_001，490–965 | 1.25 倍 |
| 双臂过头 | Bandai dataset-2_raise-up-both-hands_masculine_050，全长 | 0.80 倍 |

[CMU Graphics Lab](https://mocap.cs.cmu.edu/) 的 69_11 使用 Bruce Hahne 转换版。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. 源动捕不得单独转售。

[HOLD](https://github.com/rai-opensource/hold/tree/main/data/bvh/100_percent_scale) 由 RAI Institute 与 Boston Dynamics 提供，使用原身高版，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

Bandai Namco Research Motiondataset 数据集 2 的动作署名同上，采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。工程还保留旧动作及其署名，沿用各自的使用条件。
