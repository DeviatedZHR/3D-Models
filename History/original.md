# 基石少女 V69 「听澜」

D:\model\V69 是从 V68 派生的网页预览分支。保留 V62-X2 的静态网格、发型和 V34 眼型。未改写 Blender 母版。V68 的 Unseen/Temp 中 takes-reach.npy、takes-reach.json 和 Unseen/Audit 中 joints68-reach.json 在排查时被重算，核对文件指纹未变，时间戳有变化。

## 观看

Review 中有三个 1440 × 900、30 fps 的无声实录和一个可离线打开的网页。均为同一角色的真实 WebGL 网格。主片为固定时间步录制，播放流畅度不代表本机交互帧率。

| 文件 | 内容 |
| --- | --- |
| 基石少女-V69-听澜-双机位.mp4 | 31 秒，轻步、致意、交谈、探手取光、落座起身、倾听。同步正面与侧面 |
| 基石少女-V68与V69-同动作对照.mp4 | 11.4 秒，左旧右新，0 秒俯身拾取，5.7 秒饮水手势。两版采用相同原片区间，分别重定向和解算 |
| 基石少女-V69-独立动捕实测.mp4 | 25.67 秒，俯身拾物、轻抿咖啡、缝纫。画面标出同片自交和跨部件相交。一个视频帧涵盖最多两个 60 Hz 采样步，其中任一步检出即标记 |
| 基石少女-V69-互动.html | 用 Edge 或 Chrome 本机打开，可选 9 个动作。拖动环视，滚轮缩放，双击复位。点选下一动作会排队衔接 |

主片沿用 V45 轻步、开心鞠躬的原始动捕选择，分别采用 Bandai Namco Research 的 dataset-2_walk_feminine_001 和 dataset-1_bow_happy_001。取物的光点用于提示目标。饮水和缝纫演示手势，未加入杯子或针线。网页授权记录中提到的抱臂、探手等历史条目不代表本版菜单。可播放的动作以 Temp/web.json 为准。

## 变更

- 用两侧髋关节的中点到颈根估计躯干方向，近脸手腕按手臂长度与肩宽作软 IK。未使用衣料结果反向压低动作幅度。仍保留既有站姿重定向中的支撑和大角度过渡。
- 将给裙片用的座面承托限定在蓝外衣合适的绑定高度。深弯腰时前襟不再跟随裙摆被拉向座面。薄壳同片的两面用绑定关系配对，按邻域旋转和多轴分离检测局部推开重叠，缝边保持相连。通用解算不按片名或时间码修补姿态。
- 依据 Motion/Audit 的 24 Hz 无过渡主姿态，饮水躯干峰值从 16.62° 回到 9.74°，原始动捕为 10.16°。俯身拾取从 43.50° 变为 47.05°，原始动捕为 47.59°。采用整体相对竖直方向的三维倾角。近脸腕距误差改进不能证明手与嘴唇或道具接触。

## 两种对照

下表为同步左右画面各自的完整解算。每段 341 步，几何相交计数不等同于可见破面次数。检查 6 个衣片内部和 1,013 组跨部件组合，扣除原有的白裙折边重合。局部伸长取 35 mm 材料线窗口的最大值。

| 动作 | 同片自交步数 | 跨部件相交步数 | 局部最大伸长 |
| --- | ---: | ---: | ---: |
| CMU 111_18 俯身拾取 | 177 → 0 | 186 → 155 | 27.64% → 27.94% |
| CMU 79_38 饮水手势 | 85 → 15 | 0 → 25 | 18.59% → 17.39% |

另取完整的 CMU 111_17、79_41 和 79_05，未逐段调整。左右实验都读取相同的 V69 新姿态和相同的衣片输入，单独比较 V68 与 V69 网页物理。1,539 步内，同片自交由 155 步降至 6 步，自交三角形对累计由 15,881 降至 15。跨部件相交仍为 328 步。局部峰值由 55.07% 降至 44.31%，整条材料线的最大伸长由 15.54% 降至 15.17%。165 个缝点的偏差为零。独立拾物原片倾角 86.48°，角色只有 54.71°，极限俯身的还原仍有明显差距。遮挡抽查不能证明所有相交都不可见。

连续连播回归共 1,906 步，覆盖主片并延长检查尾段。其中 123 步同片自交，113 步涉及蓝色外衣。250 步有跨部件相交，包含鞠躬时的双手。单独落座回归 404 步中同片自交 5 步，跨部件相交 0 步。尚未达到通用动作免检，保留原始失败标记。

## 复核和来源

从 D:\model 运行 Python 的 -B -X utf8 模式，按顺序执行 V69/Tools/verify-proof.py、V69/Tools/verify69.py 和 V69/Tools/check69.py。Audit/index69.json 记录四份成品的指纹。零相交检查与成品完整性分开保存。Motion、Folds、Unseen 三个目录中的 README.md 各自说明重定向、固定旧姿态试验和留出验证。固定旧姿态的数值不作为左右对照影片的结果。

- [Bandai Namco Research Motiondataset](https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset) © 2022 Bandai Namco Research Inc. All Rights Reserved. [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。已选段、重采样并重定向，仅供个人非商业学习与预览。
- [CMU Graphics Lab Motion Capture Database](https://mocap.cs.cmu.edu/)。The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. BVH 转换由 Bruce Hahne 完成。各片段与来源指纹见 Motion 与 Unseen 的 Audit 目录。
- 物理参考 [PositionBasedDynamics 布料碰撞示例](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/master/pyPBD/examples/cloth_collision.py)、XPBD 与 [three-vrm](https://github.com/pixiv/three-vrm)。网页薄壳和折叠处理为本工程实现，未直接移植完整布料引擎。
