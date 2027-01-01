# V49 · Blender 模型、动作与形变

## 先微调，再回放

建模打开 `Model/Blender/master.blend`，另存为工作副本。查看游戏网格使用 `Model/Blender/game.blend`。两版的主场景都停在第 1 帧。00 运行蒙皮对齐（仅母版）和 01–03 动态修正都关闭，活动动作已经卸下。母版保留原生控制器和对应运行参考骨架。若准备改轮廓，先检查多角度的静态外形，再看抬手、落座、转身。仅改母版不会更新运行版和网页。

回放前先用 `Tools/inspect_edit.py` 检查工作副本。只改颜色、贴图或外观材质时，可以用下方的 `--appearance` 重装参考动作。它会核对骨架父子关系、静置矩阵，以及 33 个受控物件的名称、顶点、面连接、局部矩阵和权重。它无法覆盖驱动器、形态键、UV、着色器、约束和碰撞语义的全部变化。若改变身体比例、衣物网格、权重或拓扑，先以 `--raw` 排查动作，再校准并重算。骨架改变需要重新映射，不可强行使用旧动作。原有的 00 对齐会用运行版网格驱动部分衣物，单改母版衣物请先看原生姿态。

## 操作示例

在 V49 目录使用 PowerShell。将 Blender 可执行文件设为本机实际路径。默认输出到 `Temp/Blender/`，已有预览不会覆盖。可用 `--name` 选择新的英文文件名，或用 `--in-memory` 完成不落盘的进程内测试。

```powershell
$bl = 'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
$opts = @('--background','--factory-startup','--offline-mode','--disable-autoexec','-t','4','--python-exit-code','1','-P','Blender/compose.py','--')

# 仅载入 seat 骨流和这段动作的形变，用于游戏版预览
& $bl @opts game --clip seat --stream --name seat-review

# 微调版先看原生动作，再看仅改外观的重组回放
& $bl @opts master --clip seat --base Edits/master-edit.blend --raw --name edit-native
& $bl @opts master --clip seat --base Edits/master-edit.blend --appearance --name edit-look

# 重组全部轨道，写出、重新打开并核对参考帧
& $bl @opts game --check
& $bl @opts master --check

# 复测独立骨流。每条轨道使用独立后台进程
python -B Blender/check_streams.py --blender $bl
```

`--clip seat` 使用原时间轴 2117–2241。其他轨道名和范围见 `Motion/catalog.json`。不指定 `--stream` 时，读取对应的外部 Blender Action 库，保留所有原曲线和时间标记，只为所选动作安装 V48 形变表并限定播放区间。此时越过所选范围不会得到完整解算。旧片 `legacy` 依赖历史表演、Fit 和两段时间轴，使用 Action 库模式。

`--stream` 支持游戏版的 20 条非历史动作，直接从单个 `.bin` 构造 156 骨的独立动作，不加载整库。对自行导出的 24 Hz 新骨流，也可给出以下参数。动作 ID 和文件名主干必须一致。应用形变时会读取本轮 `Physics/solve.py` 产生的 `report.json`，核对骨流、帧数、模型输入以及缓存校验值。新骨流支持 2–4998 帧，超长动作先分段。对新增轨道，仅运行版支持直接导入。母版的原生控制骨流和运行参考双轨还需单独制作校准。

```powershell
& $bl @opts game --stream --clip newTake --binary Temp/newTake/newTake.bin --raw --name new-native
python -B Physics/solve.py --motion Temp/newTake/newTake.bin --output Temp/Physics/newTake
& $bl @opts game --stream --clip newTake --binary Temp/newTake/newTake.bin --cache Temp/Physics/newTake --name new-solved
```

## 模块边界与验证范围

- `extract.py` 只在初次迁移从 V48 建立底版和动作库。常规重组使用 V49 内的数据和脚本，不需要旧工程。动作库位于 `Motion/Blender/`，包含时间线、灯光、表情、绑定与骨骼等活动通道。游戏版提取 29 个动作及 29 项绑定，母版 46 个动作及 49 项绑定。骨架、驱动和蒙皮仍在模型中。兼容旧片的 V44 局部表、原 Fit 形态和历史参考场景保留在底版。
- `Rig/Blender/` 保存静置骨架、顶点拆分对应、服装对象名和骨流通道映射。各底版卸下 28 张 V48 大型形变表。重组时从 `Cache/Anatomy/Delta/` 的关节层和 `Cache/SolverOutput/` 的姿态与接触增量安装所需节点。生成的预览可脱离脚本直接打开。不要反过来用预览替换静态底版。
- `Validation/Blender/summary.json` 为汇总。两个全量合成物均保存并重新打开。逐帧使用 V48 的 `sequence48.json`、`extension48.json` 作为参照，各自比较 2,611 个有效整数帧、33 个物件、合计 47,493 点的局部 float32 坐标 SHA-256，差异为零。另从 V48 原件直接采样 11 个时刻的可渲染网格坐标和世界变换，母版每帧 83 件，运行版 137 件，差异为零。结果见 `master-all.json`、`game-all.json`。这些是几何检查，未覆盖所有子帧或材质效果。
- 单个游戏版 seat 回放也已保存、重开并核对 125 帧。单独直读 20 个 `.bin` 的 1,938 帧全部与参考一致。开发时同一 Blender 进程多次循环载入发生过一次本地程序异常，剩余三条使用独立进程通过。随附的批量复测入口为每段启动独立 Blender 进程。
- 个人本地研究使用，沿用原角色、衣物、动捕和其他素材的授权与署名要求。
