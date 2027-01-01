# V43　/　母版与网页对照、动作复核

## 同机位对照

A 取自 V42/基石少女-V42-制作母版.blend，SHA-256 为 28da9d88fc94057e1a7f39f340b0ebafefbfb6b03e71c888c89c8105e33229fb。文件内部 01 场景保留 V40 命名，实际读取的文件路径可在 master.log 与 added.log 复查。Blender 5.3.1 禁用自动执行，仅在内存中移开场景座椅，将光照控制及摄像机匹配至网页参考参数，未保存源文件。Cycles CUDA，20 样本，OpenImageDenoise，Standard，透底无合成。前 16 组和后 11 组分两次实渲，第二批对预设参数逐项核对后合并收据。

B 直接使用 V42/Site 原版离线入口、启动程序及资源。临时 HTML 只加资源基地址和定帧采集程序，Edge WebGL 2 启动后调用原版角色采样、相机设置与渲染流程。默认 2048 像素上下装贴图，Intel UHD Graphics、ANGLE D3D11。固定机位采样时暂停额外待机姿态。B_receipt.json 里的读数来自自动定帧采集，含虚拟时间推进，不用作性能测试。

共同取景由 Work/views43.json 控制。采用纵向画幅，光源方位与高度在 Blender 世界空间匹配网页，统一角色朝向。两套渲染器的着色、环境光和透明度计算保留各自实现。Review/A 与 Review/B 保存透明 PNG 原图，报告展示可另加统一背景。

audit.py 检查输入哈希、每个机位、输出图像哈希、尺寸和 alpha 轮廓。27 组 A、B 的 alpha≥128 交并比中位值 0.993648，最小 0.989710。主光方向角度误差在 Blender 精度下读作 0°。交并比只用于发现镜头或构图错位，面部等填满画面的特写不能靠这个指标判断相似度。

## 动作和接触复核

Review/Motion.html 汇总主片、独立转身、数值检查和 13 张关节局部图。Review/motion.csv 和 motion.json 是两版网页 CPU 端蒙皮对比，Review/contacts.csv 是主片网格交线，Review/hold_turn.csv 是两版 Blender 独立转身的 V43 明细，Review/contacts.json 是分段统计。网页回归数据与 Blender 独立片段采样没有混用。

动作从实际站点脚本读取。V43 与 V42 均有 120,851 个拆点。V43 只从索引中剔除 Game_0560 和 Game_0561 的 104 个三角面，未删除顶点，剩余索引严格一致。由此可复用同一对象区间和检测口径。主片所有衣层网格沿用 576 帧配对检查通过的 V43 数据。转身 F1301–1397 在两个游戏运行版文件中分别求值，读取的是播放区间之后的独立动作轨。

Review/Contact 是 V43 游戏运行版的 Cycles 接触特写，拍摄参数见 risk-views.json。F844 手部与前襟无相交，F893 可见左手被蓝前襟截断。F1058 与 F1065 仍有白裙尖折、衣片交叠。F1192 右腕邻近袖口有交线，手掌轮廓完整。F1344 独立转身在两侧袖口和裙侧暴露持续的接触问题，尤其近侧手指从下缘露出。建议下一阶段优先处理侧裙的局部分区及袖口受压恢复。

## 复测

在含 V42 和 V43 两个同级目录的项目根目录运行。对照图、报告、收据和 CSV 可独立阅读。重新生成 V42 原始对照与动作测量需同时保留 V42 制作母版、游戏运行版及 Site 原件。Windows 需可用的 Edge、Python 3 与 NumPy、OpenCV，Node.js 24 和 Blender 5.3。下列命令把 blender 视作已加入 PATH 的 Blender 可执行文件。所有写入限定到 V43。若已有 Contact 原图，risk.py 会保留它们，需重渲时先另存备份，再在新的归档副本内复测。

~~~powershell
blender --factory-startup --offline-mode --disable-autoexec -b -t 5 --python-exit-code 1 -P V43/AB/master.py
python -X utf8 V43/AB/web.py
python -X utf8 V43/AB/audit.py
node V43/AB/motion.mjs --contacts
blender --factory-startup --offline-mode --disable-autoexec -b -t 4 --python-exit-code 1 -P V43/AB/contacts.py
blender --factory-startup --offline-mode --disable-autoexec -b -t 3 --python-exit-code 1 -P V43/AB/risk.py
python -X utf8 V43/AB/report.py
~~~

motion.mjs 单独运行可复核主片骨轨和形变。加 --contacts 会在当前 AB 目录创建约 296 MB 的四个 .tmp 文件，供 contacts.py 检测。它们可从网页源资产完整重建，交付包不含这四份重复数据。
