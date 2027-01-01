# V40 独立动捕及两项附加接触诊断

本包中的模型数据与派生动作限本项目个人学习、本地研究。角色及 PMX 的署名与限制沿用母版。数据集的来源与使用说明见 _work/v385/data/SOURCES.md 和各目录的许可原文。HOLD 由 RAI Institute 与 Boston Dynamics 制作，CC BY 4.0。本次做重采样、坐标变换、人体比例适配及接触修正。CMU 14_32 独立试验及 Bandai Namco Research 左转仅保留项目派生数据，不另行发布原始资产。

## 复核

从独立目录解压。进入 _work/v40/extra，运行 `python verify.py` 核查 BVH 的 SHA-256、三段矩阵完整性，复算接触、角度、间隙和鞋底结果。`section.html` 是离线 HTML 片段，包含高模诊断实渲。7 张 PNG 由 Blender 5.3.1 Cycles CPU 出图，不代表运行版。

hold.npz、left.npz、sit.npz 的 names 为 RIG_FEMEND 骨名，mat 为求值骨世界 4×4 变换，轴顺序为时间、骨号、行、列。位置以米为单位。times 为各测试场局部帧号，fps 为 24。三组矩阵可直接使用，无需找回任何旧工作目录。运行版使用骨骼时仍需依绑定矩阵做差，不能把这些数据当作本地旋转或衣物形态键。

## HOLD 全量重算

以独立副本操作。把正式 V39.6 E 原件放在与本包的 _work 文件夹同级，保持文件名“基石少女-V39.6-分层接触.blend”。要求系统 Python、NumPy、SciPy、Numba 和 Blender。以下用 blender 指代已加入 PATH 的 Blender 5.3.1。命令均在 _work/v40/extra 内执行。重新计算会更新本包内同名中间结果。

```
python ../../v385/retarget.py ../../v385/data/hold/shuffle_turn_in_place.bvh shuffle40 --start 10920 --end 11400 --out .
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P drive.py -- hold
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P holdtest.py -- sample
python ../../v396/cloth.py fresh.npz xpbd.npz
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P holdtest.py -- test
```

HOLD 原录制共 23168 帧。本次使用 10920 至 11400 帧，按零基、两端包含读取。清除主片缓存后取测量动作的 B 身体通道，足部单独取足底约束通道，再根据鞋底几何进行竖向补偿。手部约束及服装代理 XPBD 全部重算，发束未重算。held.blend 是临时测试场，服装代理在 test 进程内重新装载，单独打开此场景时没有 XPBD。固定低凳系原场景道具。源数据、运行版及母版的测试范围以验收报告为准。鞋底补偿不会主动校正平面脚滑。

## 其他两项诊断

附加测试沿用历史留出动作，未用作正式制作基准。左转为 F701–782，坐下为 F911–964。左转仅补偿足 IK 沿地面法向的不足量。坐下只对腕部做加性平移和旋转，H.npz 为解算初值，J.npz 是二次投影，score_J.json 为高模全顶点评估。Wrist.L/R 的原始与复测旋转另存于 wrist.npz。前后接触数据可直接用 verify.py 审核。对接触的结论仅限被测片段、被测网格。

如果同时获得附加测试几何包，将其解压到相同目录后运行以下命令。此包只用来重放数学测量，测试场移除了材质，不能用作角色生产工程。已出示的对照图取自有完整材质的原始独立测试场。历史数据溯源脚本 load_seat.py 和 fixtures.py 是参考源码，已提取其结果，重放无需运行它们。

```
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P replay.py --
```

如需重新求解坐下的腕姿，先运行 replay.py 生成表面样本文件，再顺序运行 surface.py（Blender）、align.py（系统 Python）、recheck.py -- H（Blender）、project_final.py（Blender）以及 replay.py。附加包使用独立场景库，打开时 Blender 会自动创建空场景。脚本选择 01 场景以便验证。
