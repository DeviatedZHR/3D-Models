# V46 交叉动作

本目录含六段 24 Hz、合计 645 帧的同骨架轨道。主坐起测试另取 ../Motion/seat.bin 的 125 帧，两者合计 770 帧。每帧 156 根骨，按小端 Float32 排列 XYZW 旋转和世界 XYZ 骨轴原点，Z 朝上，单位米。clips.json 为读取清单，manifest.json 记录输入出处、文件摘要、骨骼实测幅度。check 数据只负责交叉复核，不能称为全新盲测。

| 轨道 | 帧 | 来源与范围 | 实测 |
|---|---:|---|---|
| rise | 181 | CMU 14_31.bvh，源帧 1100–2000，120 Hz。与主片 14_32 文件分离。原库含历史使用记录 | 髋中心最低 480 mm，左膝峰值 113.6° |
| bend | 111 | Bandai Namco Research dataset 1 bow_normal_001，源帧 0–137，30 Hz 的前屈行礼 | 肩带到双髋中点连线偏离竖直最大 29.2°，不代表深弯腰拾物 |
| chair | 97 | 取 both 的初始控制器位姿。用 Blender 角色 IK、固定足目标、骨盆下降及前倾生成常规椅高压力姿态 | 髋中心 886→553 mm，左膝最大 96.3°。未实测椅面接触 |
| lift | 65 | 同初始控制器，向右腿移重，左足 IK 抬起 | 左踝抬升 319 mm，左膝最大 96.6° |
| happy | 111 | 沿用 ../Motion/happy.bin | 最大前倾约 44.8° |
| right | 80 | 沿用 ../Motion/right.bin | 右转行进，左膝最大 69.2° |

IK 两段为合成的动作品质检查，不作真人采集或自然度样本。两段 BVH 使用与主片一致的骨架映射及接触重定向。已有轨道按字节复用。没有通过接触修正改变骨骼，在求解服装前已存档输入摘要。

原始文件、使用条件、确切数据集归属见 [来源与授权](../Motion/sources/SOURCES.md)。Bandai Namco Research 动作及相应派生数据遵循 CC BY-NC 4.0，仅作个人非商业研究。CMU 资料按原库说明使用，禁止独立转售数据。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

从 V46 目录运行以下命令可重生六份轨道。命令会更新本目录下对应轨道、控制缓存、清单与摘要，建议在解压副本执行。Blender 路径按本机安装位置替换。主片与交叉测试之间没有服装帧表复用。
 
~~~powershell
python Check/generate.py 'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
~~~

