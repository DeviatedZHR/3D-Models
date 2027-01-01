# V60 · V2　相逢

本版保留 U1 的原表演和来源。新增发梢、衣摆、丝带、后腰固定件和腰羽响应，修改皮肤、虹膜、银发及服饰着色。下面保留上版的许可、使用范围与编排说明。

## V59 · U1　相逢

Blender 的 B1 场景，4350–4877，24 fps。两台相机拍摄同一段连续动作，默认全身。打开工程可直接按空格播放，查看角色时建议保持预览范围开启。动作与控制曲线已保存在工程中，无须安装插件或开启 Python 自动运行。预览采用实体模式，视频另用摄影棚背景、阴影及柔光。

## 来源及改编

- HOLD，RAI Institute 与 Boston Dynamics。S0_normal_walk_0.bvh 原始 100% 版，120 Hz，按 0 起算的 6150–6895 采样。CC BY 4.0。https://github.com/rai-opensource/hold/tree/main/data/bvh/100_percent_scale 和 https://creativecommons.org/licenses/by/4.0/ 。重定向腿长和步态，鞋底约束，统一旋转路径，以终点为原点。
- Bandai Namco Research Motiondataset。© 2022 Bandai Namco Research Inc. All Rights Reserved. CC BY-NC 4.0，含此动捕的表演限非商业用途。https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset 和 https://creativecommons.org/licenses/by-nc/4.0/ 。利用已有 Q1 上身重定向结果，取 dataset-2_wave-left-hand_normal_001.bvh 的左臂和手指，与行走分层混合。取 dataset-1_bow_happy_001.bvh 的上身动作，减至较轻的欠身幅度，头颈随注视和身体共同调整。旧片段署名随 T1 保留。
- 被注视的人在相机侧。角色入镜时先看向画外，约第 2 秒注意到对方，随后动身。末段侧望，再回头微笑。此段为预设目标的无声演出。
- 表演借鉴的公开实现包括 TalkingHead 的注视状态、ChatVRM 的闭眼协调、three.ws 的目标跟随和 XRBlocks 的走停混合。重新编写动作控制，没有导入示例角色或贴图。
  - https://github.com/met4citizen/TalkingHead/blob/main/modules/talkinghead.mjs
  - https://github.com/pixiv/ChatVRM/blob/main/src/features/emoteController/autoBlink.ts
  - https://github.com/threews/three.ws/blob/main/docs/procedural-animation.md
  - https://github.com/google/xrblocks/tree/main/demos/vrm-avatar
