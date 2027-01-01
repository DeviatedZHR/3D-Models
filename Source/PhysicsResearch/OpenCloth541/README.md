# 基石少女 V54.1 开源布料试验

本目录为独立试验，不能当作正式母版。定档原件、游戏网格、网页、接缝数据和冻结物理缓存都没有修改。打开随附的独立 .blend 即可回放，无需安装插件。使用 Blender 5.3.1，在 B1 场景选中 K2 / 0940.001，开关末尾“实验 · 叠裙净空”修改器并对比 F145、F158、F161、F163。请保留隐藏的“采样表”点云，其向量按焊接后顶点索引读取。

## 本轮范围

- 本版 V54.1 B1 原件 SHA-256 为 a49042451d397c69163b17d47b7404322108ee8a2443cafb876eb9e635326fb1。
- 试验副本 SHA-256 为 c2b66bbaa37b944a2dae03daf07d6bef2ef804baa4b2bc02a04bbb71f665cae4。新建副本时 Blender 可能写入不同的内部元数据。
- 只试验裙摆。两层自由衣片由站姿衣片的厚度中间面拟合，第三层沿原动作作为碰撞体。测得的成衣结果受简化、厚度、边界及位移传递共同影响，不能当作插件能力上界。评估物体的 body 由原场景中可见的人体网格提供，未单独还原身体遮罩。
- 修正只作用在已形变的蓝色外衣上。用两个点沿 Z 的相对高度平滑驱动四组局部位移，不依赖动作帧号。四组中心、半径和方向参考 B1 接触区域人工选定，幅度与渐变范围经过本段动作标定。不是新动作通用防穿保证。改焊接、重拓扑、改变单位或更换比例后需重新标定。大幅俯仰时也应复查。
- 坐姿检测采用同一段动作标定与回查。子帧来自 Blender 实际求值，未用于逐帧拟合。不能替代独立未见动作、全身遮挡、艺术轮廓、实时端与导出测试。M 仅验证外衣几何变化，C 仅验证指定采样和配对，R 未验证。暂不切换基准。

## 文件

- Results/comparison.csv 为主要试算汇总。除 nedoFull 行外均按 F130–171 统计相交帧数。引导参数数值跨求解器没有可比性。other 列包括中层叠裙，勿与 blue_middle 相加。
- Results/subframes.csv 按每 1/8 帧排序。base 与 pose 是原版和修改器版，后缀 in、body、short、side、turn、mid、flap、out_self 是蓝外衣与对应对象相交的三角面对数。vf 为白蓝下摆双向顶点到三角面最小距离，单位毫米。fit_error_mm 是重新打开的副本与数学表达式的最大差距。其他对象使用同一时刻原件提取值。
- Results/near_edges.csv 在站姿限定裙摆的原三角连接上补查内部边对。为找出全局最低点，距离按 1.62 毫米截顶。主报告使用实际三角网格的双向顶点到面采样口径。
- 同名逐帧 CSV 中 p_ 开头列为代理检测，layer 是白蓝层间，out_middle 是蓝外衣与中层，body 包括安全裤，decor 检测四个附加衣片，self_in 和 self_out 是不共享顶点的自交三角面对。out_edge 是原版同姿态相比的最大相对边长变化。四个拟合区域的尺度均以毫米计。
- Temp/fit.npz 为定位和幅度拟合记录。Temp/pose.npz 为推导的整帧变形备查。Actual/ 提供各运行的原始代理点坐标和计时，可在不重算物理的条件下独立复核。未打包第三方程序、原始工程或大体积逐时刻缓存。

## 快速重建副本

在 D:\model\PhysicsResearch 下创建空的独立试验子目录，将本包内容解压到该目录，保证 build.py 所在目录上两级为模型根目录。勿解压到现有在制或冻结目录。源工程路径是根目录下的“基石少女-V54.1-定档”。程序读取时会先验证哈希，build.py 拒绝覆盖同名试验副本。

本机工具为 Blender 5.3.1、Python 3.12.7、NumPy 1.26.4、SciPy 1.13.1 和 Numba 0.60.0。下列 PowerShell 命令在新目录运行，Blender 用独立后台进程。若原路径不同，可修改 $bl。

~~~powershell
$bl='E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
$opt=@('-b','--factory-startup','--disable-autoexec','--offline-mode','-t','5','--python-exit-code','1','-P')
& $bl @opt extract.py
& $bl @opt build.py
& $bl @opt reopen.py
~~~

## 重新生成代理与质量报告

~~~powershell
python -B mid.py
& $bl @opt inspect_proxy.py
& $bl @opt third.py
& $bl @opt make_guard.py
python -B smooth.py
python -B pose.py
& $bl @opt verify.py -- baseline pose
~~~

如要不重新解算就复核第三方结果，在未部署官方包的全新测试目录里，把 Actual 中的 nedo*.npz 复制到 Temp 下，把 ppf*.npz 复制到 Temp/ppf 下。请勿在这个目录运行 prepare.py，官方求解器重跑需另用全新试验目录。

## 重新运行两个开源求解器

从官方发行页下载下列包放入 Downloads，prepare.py 校验 SHA-256 后只解压到本分支的 Temp。用独立 PowerShell 进程启动 ppf-run.ps1，不写入用户 Blender 配置。

- [NeDO Blender v1.7.0](https://github.com/Ni-zav/nedo-blender/releases/tag/v1.7.0) 使用 nedo_sim-1.7.0-windows-x64.zip，GPL-3.0-or-later，权重与第三方许可见发行包。
- [ZOZO 2026-12-30-09-48](https://github.com/st-tech/ppf-contact-solver/releases/tag/2026-12-30-09-48) 使用 ppf-contact-solver-2026-12-30-09-48-win64.zip，Apache-2.0，本机使用 CUDA。
- 最初在 ZOZO 测试 0.12 拉伸上限时求解在白裙三角面 107-97-108 处停止。完成的试算全部关闭该硬限制。NeDO 使用 C99 原生 CPU 和 2026-12-28 权重。默认试算在 F130 热身四帧，另一组全段从 F0 开始。

~~~powershell
python -B prepare.py
& $bl @opt register.py
python -B nedo.py nedoFree
python -B nedo.py nedoG 130 171 4 30
python -B nedo.py nedoH 130 171 4 200
python -B nedo.py nedoThird 130 171 4 200 4 third
python -B nedo.py nedoFull 0 171 4 200
foreach ($job in 'ppfFree','ppfG','ppfH','ppfS','ppfThird') { pwsh -NoProfile -File .\ppf-run.ps1 -Trial $job }
~~~

## 加密采样与重新汇总

先完成快速重建、代理制作和试算或读取 Actual。sub.py 将产生约 1.4 GiB 临时原始数据。分两次遍历奇偶采样，均从保存的试验 .blend 独立读取。报告包含针对本次实测结果撰写的说明，换场景要重新分析并改写。

~~~powershell
& $bl @opt verify.py -- baseline pose nedoFree nedoG nedoH nedoFull ppfFree ppfG ppfH ppfS ppfThird nedoThird
& $bl @opt sub.py -- 0 1
& $bl @opt dense.py -- 0 2
& $bl @opt dense.py -- 1 2
& $bl @opt timing.py
python -B edgecheck.py
python -B summarize.py
python -B report.py
~~~