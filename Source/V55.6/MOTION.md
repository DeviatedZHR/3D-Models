# 基石少女 V55.6 · P1 动作来源与使用范围

角色、场景与动作各有对应的使用范围。下列动捕经重定向和剪辑，未附原始 BVH。成片含仅限非商业使用的挥手数据，个人学习、展示时请保留署名。

## 转身 · 第 540 至 635 帧

[HOLD](https://github.com/rai-opensource/hold) 由 RAI Institute 与 Boston Dynamics 合作采集。[shuffle_turn_in_place.bvh](https://github.com/rai-opensource/hold/blob/main/data/bvh/100_percent_scale/shuffle_turn_in_place.bvh) 取 100% 原始人体尺寸版本中第 11350 至 11940 帧。遵循 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，原协议见 HOLD-LICENSE.txt。按 24 fps 重采样，调整为四步转过 90°。用角色鞋底和腿长校准支撑段、足部方向、落点、摆臂和视线，腰后羽饰按转动速度作阻尼跟随。

## 坐下与起身 · 第 636 至 771 帧

[CMU Graphics Lab](https://mocap.cs.cmu.edu/) 的 [14_31.bvh](https://github.com/una-dinosauria/cmu-mocap/blob/master/data/014/14_31.bvh) 取第 1200 至 1920 帧内的一次坐起。使用 Bruce Hahne 2010 年的 MotionBuilder BVH 转换版，说明见 READMEFIRST.txt。禁止单独出售动作数据。依角色腿长、鞋底和坐垫高度重新计算髋、膝和足部，保留动捕时序与前倾变化，调整手臂落点、头部、手指和裙摆。

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

## 问候 · 第 772 至 863 帧

取 N1 末段右臂挥手，重新衔接上身和表情并锁定双脚。原始数据 © 2022 Bandai Namco Research Inc. All Rights Reserved. [Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) 的 Dataset 2，dataset-2_wave-both-hands_normal_001.bvh，遵循 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)，仅限非商业使用。保留旧动作的改编说明和署名，见工程内 N1 动捕来源文本与 LICENSE_1.txt、LICENSE_2.txt。
