# 基石少女 V70 · 澄星

本版更新动作重定向和网页运行时。V62-X2 角色源和 V69 静态网格已核对，头发轮廓、V34 眼型及 Blender 母版保持原样。工程保存在 D 盘 model 的 V70 目录。

## 先看成片

| Review 目录中的文件 | 时长 | 画面 |
|---|---:|---|
| 基石少女-V69与V70-摆臂与俯身对照.mp4 | 15.17 秒 | 左侧 V69，右侧 V70。轻柔步行、深俯身、鞠躬 |
| 基石少女-V70-澄星-双机位.mp4 | 31 秒 | 连续表演，含走近、致意、交谈、取物、坐起与倾听 |
| 基石少女-V70-V45全动作复测.mp4 | 63.67 秒 | V45 全部 11 组正式回放，第 7 组为矮凳坐起，第 8 组为青春步行，第 10 组为历史主片 |
| 基石少女-V70-三段日常动捕.mp4 | 23 秒 | 购物递接、整理外衣、饮水手势。未添加手持道具 |
| 基石少女-V70-互动.html | 离线 | 用支持 WebGL 的桌面浏览器直接打开。9 组动作，文件约 309 MB |

MP4 为网页画面，1440 × 900，30 帧每秒，无声。连续表演后半段由同一套解算器预先计算状态再渲染，交叠帧已核对。网页按每秒 60 步推进物理，实际播放帧率取决于设备性能。

## 改动与测量

- 取消步态中额外的肩外展和手腕最小外移目标。沿动捕的上臂、前臂方向适配骨长，掌指随手腕放松，坐下时平滑过渡到支撑状态。人体自接触单独处理，衣服接触只移动衣料。
- 让蓝外衣和袖子随手臂贴近而让位。腰部按肋骨至骨盆的弧长保留折叠空间，在网格上限制过度拉伸，允许衣料缩短。上背的内外层依据内裙的局部朝向分离。未按动作帧号补形。
- 网页轻步时，腕部间距沿肩线投影的一半从 33.17 降至 24.44 厘米。CMU 111_17 深俯身时，髋颈连线最大倾角从 54.71° 恢复到 88.56°，源动捕为 86.48°，全段平均绝对误差 0.84°。
- 物理复测让两套网页解算器读取相同的 V70 姿态。V45 正式组 3,811 步，衣层交线长度对时间的积分下降 67.44%，35 毫米窗口的蓝外衣局部最大伸长从 88.37% 降至 36.11%。另验 3 段备用动作 1,038 步。新增 3 段 CMU 动捕使用统一站姿上身重定向，完整区间共测 1,379 步，未复现整理开衫时的小挪步。
- 仍有局部穿插。正式组中有衣层相交的采样步由 2,982 降至 2,831，同片自交由 107 增至 201 步，含人体的跨部件相交由 3,074 增至 3,633 步。三项交线积分均下降。几何相交可能被遮挡，采样步数不能直接当作画面破损的帧数。青春步行白裙局部伸长峰值 83.88%，低凳坐起仍需留意袖口和前臂。

## 复查

详见 [双臂和俯身](Motion/README.md)、[V45 逐片明细](V45/README.md) 和 [独立样本](Trials/README.md)。运行模块为 Tools/layers70.js、body70.js、wrist70.js，打包入口为 Tools/pack70.py 和 Tools/web70.py。Cloth 目录留存研发试验。旧版辅助脚本用于历史对照。

在 D 盘 model 根目录执行以下命令。第一行逐帧解码四段成片，第二行检查输入、模型、网页、交互测试、解算记录和输出指纹，写入 Audit/index70.json。

```powershell
python -B -X utf8 V70/Tools/filmcheck70.py archive70 duo70 scene70 proof70
python -B -X utf8 V70/Tools/release70.py
```

V45 回放准备期间，同名模块曾误触发 V65 的 93 个临时缓存重建。已修正模块查找顺序，逐字节核对缓存与旧版正式页面嵌入内容一致，文件修改时间有变化。记录见 V45/Audit/cache-identity.json。

## 参考与动捕署名

约束和材料方向参考 [PositionBasedDynamics](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics) 与 [Strain Based Dynamics](https://matthias-research.github.io/pages/publications/strainBasedDynamics.pdf)。本工程在现有网页运行时实现局部约束。

[Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) © 2022 Bandai Namco Research Inc. CC BY-NC 4.0。[HOLD](https://github.com/rai-opensource/hold) 由 RAI Institute 与 Boston Dynamics 合作，CC BY 4.0。动捕经选段、重采样、坐标和骨长适配，仅供个人本地非商业预览。

The data used in this project was obtained from [mocap.cs.cmu.edu](https://mocap.cs.cmu.edu/). The database was created with funding from NSF EIA-0196217. CMU MotionBuilder BVH conversion by Bruce Hahne.
