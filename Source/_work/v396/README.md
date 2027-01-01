# 基石少女 V39.6 · 动作和衣料接触复核

以 V39.5 最终 D 为基准。仅供私人学习研究，保留 PMX《白毛少女》宁嗲我叫那路多及既有署名、使用条款，禁止公开分发原始资产。动作数据保留 Bandai Namco Research、CMU 和 HOLD 的来源和限制，参见 _work/v385/data。此版重算了肩袖、手部和衣料接触。上游动捕和已有二次运动来自 D。

## 先看结果

根目录的 Blender 5.3.1 工程可直接打开，无需自动执行脚本。01 场景是主片，F701–1276，24 fps，F1 为参考站姿。02 是静置代理拓扑分区，不播放衣料。控制曲线与局部形态键均可编辑。根目录 HTML 自含连续影片、技术视图、统计和 48 张对照。先在本地浏览器打开 HTML，或直接播放 MP4。V39.6 暂未定稿，尤其是长袖与腰侧的交线和第二组坐下的双手承托。请勿把指定网格组在整数帧内未检出交线理解为全身无碰撞。

## 可复核资料

- _work/v395/approved.blend 是只读用途的 D 基线副本，原始工程未覆盖。
- _work/v396/checkD.json 和 checkFinal.json 是两次重开工程逐帧检测结果，含对象编号、骨点和分层三角面对。measures.json 为各片段汇总。顺序为相交帧数、三角对数、三视角帧均外露长度、任一视角外露超过 12 mm 的帧数、局部法线投影估计、峰值帧。未测的数值以零占位，深度为零时末尾帧号无意义。rows.csv 含每帧运动与各组统计。曝光长度仅为局部网格射线可见度筛查，非真实照片像素缺陷。
- shoulder/endcheck_summary.json 是最终挥手复查，method.md 为早期独立测试。palm/Palm.md 是掌根、掌心与五指分区复核。held/结果.md、终版袖口复核.md、局部诊断.md 为复用和留出测试，追加的 palm/AfterBlind.md 和 Seat32.md 说明复验与限制。各轮结果不作混算。
- 体感与画面优先。F915 手与前襟相交，F1058 掌部切入，F1065 左手无名指和小指仍有服饰交线。F1079–1088 右手与腿/贴身层已分离，靠腰的袖口与前襟接触仍需复核。单独技术视图中橙色区域为相交三角面。仅作为诊断，主片保留所有衣片。
- 主片使用 V39.5 的指定镜头与基线实渲。framecheck.json 为逐帧解码与源图的对位复核，speed.json 是原速和半速计时解码记录。没有把解码计时当成人工逐帧审美评分。

## 重放与重算

请另外解压一份，在该副本的 _work/v396 运行。不要对原目录运行。Windows 11、PowerShell 7、Blender 5.3.1、Python 3.12。系统 Python 包版本见 requirements.txt。可用环境变量 BLENDER_EXE 指定 Blender。程序只使用后台模式并禁用文件脚本。根目录的 SHA256.json 为解压数据清单。重算产生临时缓存并改写解压副本中的同名测试结果，原始交付工程在根目录。

1. 直接复查交付工程可运行 python replay.py audit 。它会准备 final.blend 并重算 D 和 Final 逐帧指标。
2. 如需从 D 重建，另取一份全新解压，运行 python replay.py cached 通过经审核的 controls.npz、safe.npz、refine.npz、relief.npy、soft.npz 还原烘焙。也可改用 python replay.py xpbd 重新计算衣料代理和受压约束。两者择一。在这个目录再运行 audit 可复核重建结果。不同显卡、浮点库及 Blender 文件元数据可能造成细微差异。
3. python replay.py images 重渲两版四视图并排版。python replay.py film 重渲完整 D 和 E 再编码，同步复建分层技术视图、解码检查和 HTML。解压包保留排版好的对照图，可直接运行 film。渲染优先使用本机 CUDA。脚本不自动删除已存在的实渲帧。
4. pose.py 在原驱动上叠加肩部和手部。取消其第三参数可以重新求第一层手控制。主片用 V39.5 的固定动作和同步掌部解算缓存，改动作须重算手部和贴掌层，不要直接套用缓存。cloth.py 和 xpbd.py 为独立低模求解器。guard.py、tight.py、neck.py 负责边界、内衬与领巾压力修正。apply.py、complete.py 传回 PMX 并写入正式工程。代理拓扑与参数在工程 02 和 cloth.json 内。
5. 本包独立覆盖主片复现。泛化复测另含冻结代码、采样、统计与各动作图像，未重复打包旧库四个独立验证源工程及新片的临时骨架工程。完全重跑该扩展试验需本地 _work/v395/arm/hold/final_*.blend 和 _work/v396/held/final_speed396.blend，详见 held/README.md。它们均不参与主片的打开、重算或渲染。
