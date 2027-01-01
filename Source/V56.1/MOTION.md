# 基石少女 V56.1 · R1 动捕与许可

本版从本地 Q1 另存，保留了原有动作及署名。主镜头合成了转身步行和左手问候。请遵守挥手数据的非商业许可。仅工程和预览使用了重定向后的动画，原始 BVH 留在本地动作库。

| 工程帧 | 原始文件 | 原始采样（从零计） |
|---|---|---|
| 1900–2105 | S0_normal_walk_0.bvh | 9440–10465 |
| 2002–2159 | dataset-2_wave-left-hand_normal_001.bvh | Q1 的 158 帧挥手，上肢混合 |
| 2160–2255 | Walk_Random_Speed_Transitions_Take_001.bvh | 3700–4175 |
| 2256–2351 | Walk_Random_Speed_Transitions_Take_001.bvh | 10700–11175 |
| 2352–2447 | S0_normal_walk_0.bvh | 5100–5575 |

步行数据来自 [HOLD](https://github.com/rai-opensource/hold)，由 RAI Institute 与 Boston Dynamics 合作采集，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，见 HOLD-LICENSE.txt。原始 100% 身高数据按每 5 个采样取一个映射到 24 fps。按目标腿长、鞋底接触、膝向与躯干活动范围统一重定向。问候段末尾 54 帧延续停步姿势并叠加呼吸。附加三段各自独立，没有首尾过渡。

挥手采用 [Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset)，© 2022 Bandai Namco Research Inc. All Rights Reserved. [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，见 LICENSE_1.txt 和 LICENSE_2.txt。以原上肢动作重采样、映射后提取左臂和手指，使用四元数插值叠加。眨眼与微笑独立驱动。

保留的旧片段详见工程内 Q1 及前版署名。CMU 落座起身数据见 READMEFIRST.txt。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
