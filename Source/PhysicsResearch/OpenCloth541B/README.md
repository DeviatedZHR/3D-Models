# 基石少女 V54.1-B1 衣料动态试验 T3

本包来自 2026-12-30 的头颈修正版。仅供服装分支验收，不能作为新母版、网页源或游戏运行版。打开单独交付的 T3.blend 无需安装插件。B1 是展示场景，A1 保留原始对照。为准确比较，请在正式头颈修正 B1 和 T3 的 B1 间切换，或看配套的同帧对比页。

## 身份和使用

- 正式母版 SHA-256 为 be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7。
- T3 试验 SHA-256 为 e6c3a96141965de1e5348cd9157dbeec9fcc4d6c9148555e256d985732a11894。重新保存的二进制指纹可能不同，实测对照保存在 Results 目录。
- F023–051 看后臂和肘部，F056–080 看胸前缎带，F123–171 看迈步和坐下时的衣摆。打开副本后如需看真实材质，请使用渲染模式。上版旧叠裙试验仅用于参考方法，所有本次服装输入、接触区域、求解与验收均由新副本重取。
- 只在当前动作中开启名称以 ZOZO 或 NeDO 开头的随动修改器。它们使用 Blender 内置动画曲线和隐藏采样表，单位为米，0–171 帧，24 fps。更换动作需关闭它们，重新作物理求解和传递。切换动作时局部肩袖权重与姿态驱动的中层避让仍可计算，适用性需复测。不得随意删去影响区点云或改变焊接后顶点顺序。

## 实际试验

- Robust Weight Transfer v1.2.0 从 0972 临时供体提取权重，供体仅保留上身所用的主骨架修改器。原人体两套骨架和腿部权重均未编辑。12、28、50 毫米三档均调用了插件原生算子，完整替换会改变焊接后顶点数量。选择 12 毫米、6 次平滑、每点最多 4 个提议组。只在现有 DEF 骨骼总权重内混合，保持袖部专用组、焊合点和邻域。两侧分别调整 415、414 个点，最高 16%。0940 整件转权重未采用。25% 在 F032 和 F042 自交，19% 在 F031.75 和 F042.25 自交，本次复测采用 16%。
- ZOZO 的 Windows CUDA 版测试了三种引导强度。两层模拟网格有 792、583 点，第三层按原动作作为碰撞体。使用引导 0.8 的结果，取两层下缘共同运动，滤去漂移，增益 4 后平滑限幅到 7 毫米以内。约束影响范围在站姿高度 910 毫米以下，坐姿按相对高度淡出，另用局部几何节点维护净空。直接照搬每个代理点会使折边、厚度和间隙失真，因此只传递共同摆动。
- NeDO v1.7.0 使用原生 CPU、2026-12-28 权重，4 子步、6 轮迭代。两片缎带用 14×4 的代理网格，以外衣和白裙胸前裁片为碰撞体。0948 取引导 0.22，0950 取引导 1.8。用末端四行的平滑响应，增益 1.8 并对最末端运动做 6.5 毫米软限幅，固定上端。0949 与链饰邻近，保持原样。该方案保留了原有厚度和折边。
- 项目脚本负责不同网格的映射、接缝保护、平滑、位移限制与检查。物理运动来自原版插件。修改器开关可用于查看单项影响。副本保留真实动作关键帧及新增的衣片随动曲线。

## 验收范围

- M。B1 F000–171 对比 0009、0010、0943、0941、0942 和其他保护项。见 Results/extrasT3.csv 和 checks.json。检查了重新打开的副本中网格、外链库和贴图打包状态。0009 保持 220 点，头颈及脸部顺序没有编辑。未逐个重跑全部表情。
- C。原版和副本独立逐 1/8 帧求值，分别 1,369 个时刻。统计蓝外衣与中层、白裙与蓝外衣、身体与衣片、袖身非邻接自交等组合。vf 表示原站姿最高点低于 965 毫米的白蓝裙摆双向顶点到面最小距离。hi 统计 F171 边长超过 3 毫米、边中点高度高于 1,100 毫米的袖边中拉伸超过 20% 的边数。p99 是相对 F171 边长比的第 99 百分位，汇总值对各袖各时刻等权平均。
- 0948、0950 的原始自交统计会把位置重合、索引分开的边界接触计入。另查 unconnected 和 joint，两片随动缎带在候选版未检出无共同位置的相交面。白裙与折边的原始相交面对数有变化，白裙下缘折边的顶点到裙面距离变化上限约 0.252 毫米。外衣与链饰、缝份、袖口等原有交叠未消除。不能解释为全身连续时间零穿模。
- R。复核当前 172 个整帧，另有 103 组成对动态实渲、7 组成对静帧，全部同机位。未将当前标定动作视为独立验证集。未复测历史动捕、不同速度混合、实时网页或游戏导出。正式冻结母版、旧缓存、原网页版本均未替换。
- 本次只改 B1 的 Blender 试验副本。0943 单列保护，无新增衣片。受影响项为 0938、0939 权重，以及 0940、Dress、白裙折边、Cascade、Middle、0948、0950 的求值运动。原版网页、游戏网格及动画缓存不含本试验效果，不能充当 T3 验收数据。如正式采用，需按三个终端重导、确认索引映射、重算缓存并做独立动作回归。

## 最短复建路径

在新建的独立空目录解压。保留随附 Temp 内的局部权重、向量与已提取的曲线。请在该目录用 PowerShell 执行以下命令。脚本不会改写原件。Blender 版本 5.3.1，主机 Python 3.12.7，NumPy 1.26.4、SciPy 1.13.1、pandas。相对工程路径仅针对本次工作站。

~~~powershell
$bl='E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
$opt=@('-b','--factory-startup','--disable-autoexec','--offline-mode','-t','5','--python-exit-code','1','-P')
Copy-Item -LiteralPath 'D:\model\基石少女-V54.1-定档\基石少女-V54.1-B1-定档.blend' -Destination '.\B1-source.blend' -ErrorAction Stop
& $bl @opt extract.py
& $bl @opt candidate.py -- T3
& $bl @opt extra.py -- T3
~~~

## 从插件重新计算

另用空目录解压和复制同一份 B1-source.blend，先执行 extract.py。三个 Windows 官方 ZIP 放入当前用户的 Downloads 文件夹，prepare.py 校验 SHA-256 后解压到试验分支的 Temp。无需在日用 Blender 里安装。使用独立进程运行 ppf-run.ps1。三个官方发行页如下。

- [Robust Weight Transfer](https://github.com/sentfromspacevr/robust-weight-transfer/releases/tag/v1.2.0)
- [NeDO Blender](https://github.com/Ni-zav/nedo-blender/releases/tag/v1.7.0)
- [ZOZO Contact Solver](https://github.com/st-tech/ppf-contact-solver/releases/tag/2026-12-30-09-48)

~~~powershell
python -B prepare.py
& $bl @opt transfer.py
& $bl @opt weldmask.py
python -B mid.py
& $bl @opt third.py
& $bl @opt make_guard.py
python -B pose.py
pwsh -NoProfile -File .\ppf-run.ps1 -Trial ppfFlow
python -B bands.py
python -B nedoRibbon.py silk1 0 171 4 1.8 9 chest
python -B nedoRibbon.py silk2 0 171 4 0.22 10 chest
python -B motion.py
& $bl @opt candidate.py -- T3
~~~

## 复测与实渲

请在新的复建目录执行，先将包内 Results 的记录留作外部对照，避免不同批次混用。脚本从副本重新获取三角剖分。单分片与多分片选择其一。本次 B1 用 3 片，T3 用 4 片，可按下列方式顺序重跑。

~~~powershell
foreach($i in 0..2){ & $bl @opt metrics.py -- B1 $i 3 1 }
foreach($i in 0..3){ & $bl @opt metrics.py -- T3 $i 4 1 }
& $bl @opt extra.py -- T3
python -B analyse.py T3 1
foreach($name in 'B1','T3'){ & $bl @opt studio.py -- $name portrait arm silk skirt seat rise gesture sequence arms ribbons }
& $bl @opt film.py
python -B gallery.py
~~~

Results 目录中的 B1-full.csv、T3-full.csv 为合并明细，按 fr 对齐。checks.json 是原始运行记录，不会因某个脚本重跑而自动更新。改动参数后需重做统计并相应改写说明。对比页和视频文字针对这一次运行。对比视频中的慢放使用同一批整帧，每帧展示三次。