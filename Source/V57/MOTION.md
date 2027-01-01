# 基石少女 V57 · S1 动作与署名

R1 工程原有动作与署名全部保留。新镜头按 24 fps 输出，切点为独立动作之间的切换。挥手和 Bandai 行走数据使用非商业许可。原始 BVH 均保存在本机动作库，没有打入工程。

| 工程帧 | 动作 | 输入 |
|---|---|---|
| 2460–2541 | 行进中左转 | Bandai · dataset-2_walk-turn-left_normal_001.bvh |
| 2542–2690 | 落座再起身 | CMU · 14_32.bvh，原始采样 135–875 |
| 2691–2851 | 原地换向、双手招呼 | HOLD · shuffle_turn_in_place.bvh 7770–8570，叠加 Bandai · dataset-2_wave-both-hands_normal_001.bvh 双臂 |
| 2852–2876 | 后退 | Bandai · dataset-1_walk-back_normal_001.bvh |
| 2877–2956 | 行进中右转 | Bandai · dataset-2_walk-turn-right_normal_001.bvh |
| 2957–3124 | 轻快步行 | Bandai · dataset-2_walk_youthful_001.bvh |
| 3125–3320 | 第二次落座再起身 | CMU · 14_32.bvh，原始采样 1210–2185 |
| 3321–3520 | 舒缓步行 | Bandai · dataset-2_walk_feminine_001.bvh |
| 3521–3739 | 自然步行 | Bandai · dataset-2_walk_normal_001.bvh |

[Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) · © 2022 Bandai Namco Research Inc. All Rights Reserved. [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。原协议在 LICENSE_1.txt、LICENSE_2.txt 中。步行数据按全长重采样、转换坐标，利用鞋底支撑、步幅、肩肘可动范围和衣袖空间统一重定向。招呼沿用 Q1 重定向的双臂和手指，叠加到新的下肢路径上。

[HOLD](https://github.com/rai-opensource/hold) · RAI Institute 与 Boston Dynamics，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，见 HOLD-LICENSE.txt。100% 身高版本，重采样并按角色腿长和靴形重新求解接触。与 P1 选取的源区间不同。

[CMU Graphics Lab](https://mocap.cs.cmu.edu/) · Bruce Hahne 的 MotionBuilder BVH 转换版，见 READMEFIRST.txt，禁止单独出售源数据。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

两次坐起按同一规则从髋高、大腿角度、前倾、手肘屈伸和头部姿态重建，原始采样下标从零算。采用固定椅高、足底锚定、双腿逆运动学及角色已有的屈髋裙褶库。保留两段各自的节奏，进出椅子的平移与朝向按正对坐垫的站姿归一。使用角色已有眼型、表情和程序化眨眼。
