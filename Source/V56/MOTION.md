# 基石少女 V56 · Q1 动捕与许可

Q1 从本地 P1 另存。新段按 24 fps 重定向，剪辑点为独立拍摄片段的切换，角色动作没有逐帧手工更改。工程保留 P1、N1 及更早版本的署名和改编说明。附带的挥手及鞠躬动作仅限非商业使用。原始 BVH 留在本地动作库。

## 步行

[HOLD](https://github.com/rai-opensource/hold) · RAI Institute 与 Boston Dynamics 合作采集，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，见 HOLD-LICENSE.txt。三段均取自原始 100% 人体尺寸版本，源索引自零算起。按腿长映射路径，使用同一套鞋底接触约束、双腿逆运动学、骨盆和躯干方向分解及摆臂规则。

| 工程帧 | 动捕文件 | 原始采样区间 |
|---|---|---|
| 870–965 | Walk_Random_Speed_Transitions_Take_001.bvh | 450–925 |
| 966–1061 | S0_normal_walk_0.bvh | 2610–3085 |
| 1062–1157 | Walk_Random_Speed_Transitions_Take_001.bvh | 13300–13775 |

## 上身

[Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) · © 2022 Bandai Namco Research Inc. All Rights Reserved. [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，见 LICENSE_1.txt 与 LICENSE_2.txt。下列两个 BVH 均使用全段上身动作，双脚固定。统一进行局部关节映射、重采样、摆幅限制、扭转分配和首尾缓入缓出。眨眼与微笑由独立节律驱动。

| 工程帧 | 动捕文件 |
|---|---|
| 1158–1315 | dataset-2_wave-left-hand_normal_001.bvh |
| 1316–1426 | dataset-1_bow_happy_001.bvh |

P1 保留的落座起身数据来源于 CMU，见 READMEFIRST.txt。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

## 补充四段

工程内关掉预览范围后可以播放。与前五段共用重定向和动力学参数，曾用于修正通用范围。宽侧步保留时间，将横向幅度缩短以适应人体和衣摆。急转向中根据两脚间距自动调整摆动轨迹。双臂合拢或同时前探时按肩肘相对位置修正姿态。

| 工程帧 | 原始数据及改编 |
|---|---|
| 1427–1522 | HOLD · Walk_Random_Speed_Transitions_Take_001.bvh 的 5770–6245，侧步 |
| 1523–1618 | HOLD · S0_normal_walk_0.bvh 的 7410–7885，转向 |
| 1619–1729 | Bandai Namco Research · dataset-1_bow_normal_001.bvh，完整上身 |
| 1730–1890 | Bandai Namco Research · dataset-2_wave-both-hands_normal_001.bvh，完整上身 |

两套数据的授权和署名同上。仅用于测试的步行片段未放入母版。
