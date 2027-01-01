# V41 · 世界空间基准与独立动作复验

## 先看什么

- `../../Review/clips.html` 汇总实际 Blender 回读与离线比对结果。此页为可内嵌的 UTF-8 HTML 片段。
- `clips.json` 记录本次输入的 SHA-256、片段区间、误差和硬切风险。`samples_*.json` 保留逐帧结果。数值以源帧 F 编号，坐标为 Blender 世界空间，距离按字段后缀取米或毫米。
- `summary.json` 记录 V40 正式游戏运行版原工程的静态边界、参考二进制摘要、逐部件取点数量及四项负系数。`RootShoes.csv` 保留原工程逐帧根坐标与两只鞋底的最低点。
- `BindMatrices156.json` 仅为补充对照。原 Skeleton.csv 有 156 个关节，原 BindMatrices.json 有 155 条，缺 Root。对照原工程静置骨架后，补入根节点的单位变换，保留其余条目及原文件。原表与骨架非根矩阵分量最大差约 0.00002953。该文件是静置世界变换记录，不可直接替代 Unity 的 mesh.bindposes。
- `Attributes.json` 分别核对 Full 与 Keystone 的基础面角法线、全部 UV、颜色，记录未匹配面和无有效法线的面角。`raw.json` 来自导入前原始 FBX 的层数据。两份记录有助于区分文件内容与回读后的网格整理。
- `HoldCompare.json` 比较 F1 及独立动作 F1301–1397。HoldShuffle 与 V40 原工程在该时段同源。HoldCloth 是不同衣物姿态，保留其偏差用于观察。两段均未加载主片形态修正。
- `BlenderRoundtrip` 和 `FaultInjected` 只存 C# 离线夹具测试。数据源为 Blender 导入结果。替身负责回放、换序和模拟 UV 拆点，不含 Unity 引擎实现。Unity 验收应查看实际工程的 K41_Results，切勿合并两套数据。

## Unity 内运行

项目打开后使用 Tools → Keystone 41 → 1 Build，然后选择 2 Verify。工程调用 `MeshAudit.Run`、`RunBind`、`RunHold`，分别检查未经移动的 Full 实例、Keystone 基础站姿、Keystone 搭配 HoldShuffle 独立片段 F1344。应在三个新实例上依次测试。因为采样会改变实例状态，测试结束由调用者销毁。

- 保证蒙皮网格可读，采用 Generic 和不压缩的源帧率。禁用 Animator 的额外根运动。Full 本地第零秒对应 F701，最后一帧位于 575 / 24 秒。独立转身的零秒对应 F1301。采样前不能对实例做缩放、移动或额外姿势补偿。
- 完整主片共 576 帧，逐帧读取 156 根骨骼、404 个形态权重和全部 131 个 SkinnedMeshRenderer 的 BakeMesh 结果。CPU 蒙皮顶点通过局部到世界矩阵换算，含 Root 的原始轨迹。XYZ 方向仅允许在绑定姿态中统一选一次轴排列，无逐帧中心配准、尺度拟合或最佳姿态搜索。检查所选基底及角色朝向。意外镜像应复查。
- 空间对应在绑定态完成。Unity 若因 UV 缝或法线拆点，使用位置、主 UV 及骨重建立对应。距离桶宽 20 微米。数字舍入下的同点候选取最差形变。缺件、未匹配顶点和缺失形态会标记异常。UV 误差上限 0.0001，权重分量误差上限 0.0003。UV 二层、色彩值及着色器仍需另行检查。离线属性检查不能代替 Unity 导入后的检查。
- F701、736、750、758、915、928、1000、1057、1058、1065、1082、1192、1276 使用完整 83,118 点。其余 563 帧每帧固定 8,537 点，含部件坐标极值、各形态最大位移点及固定种子的分层抽样。稀疏点以 Root 为基准压缩，解码后恢复世界坐标，实测量化峰值低于 0.053 mm。另含 F1、F1344 两个独立全密度样本。
- 主片累计 5,886,865 个参考点。每帧均方根偏差阈值 0.25 mm，单点及骨骼峰值 1 mm，根误差 0.5 mm，形态权重 0.05 个百分点。四个重点负值必写入 MeshNegative.csv，其他负值计入总数，超差项另行逐条写入。未匹配、非有限数值、曲线缺失、负值意外归零及参考摘要不一致均不能视为通过。
- `MeshAudit.json` 查看 status 与 findings，`MeshFrames.csv` 定位异常帧，`MeshParts.csv` 定位最差网格及源顶点，`MeshNegative.csv` 追查有符号系数。基本站姿与独立转身文件名分别增加 Bind、Hold 前缀。输出中空段或不适用的位移字段保持零值。P95 为 0.01 mm 直方图上界，超过 100 mm 记作 −1。
- 此检查只反映该次采样的数据一致性。不能据此判断实时运行速度、纹理质量、衣物穿插能见度或独立动作之间的过渡观感。

## 复现离线结果

Blender 5.3.1、Python 3 与 PowerShell 7。以下命令从本目录运行，使用 Blender 可执行文件的实际路径。保持 Work、Review 和 Project 的相对层级。临时文件位于本目录的 Transient，需约 1.4 GB，可在测试结束后清理。离线动作复测直接读取 V41 工程 Source。原始母版检查还需要把对应的正式 V40 游戏运行版 blend 与 Unity 导出 ZIP 保存在 V41 的上一级目录，文件名与摘要见 summary.json 和 extract.py。原始参考数据已随 V41 归档，执行 Unity 比对无需另行重建。

```powershell
$blender = (Get-Command blender.exe).Source
$batch = @('-b','--factory-startup','--offline-mode','--disable-autoexec','-t','3','--python-exit-code','1')
& $blender @batch -P clips.py
& $blender @batch -P holdcompare.py
& $blender @batch -P attributes.py
& $blender @batch -P raw.py
& $blender @batch -P fbxtest.py
pwsh -NoProfile -File TestOffline.ps1
python report.py
```

`clips.py` 先冷读 Full，再重新创建每个片段的独立场景。只在原始 Full 与导入设置均完全未变化且暂存阵列完整时，才可追加 `-- reuse` 跳过 Full 重算。首次运行请保留默认参数。

`extract.py` 重新生成世界空间参考，仅在独立副本内执行，可使用 `& $blender @batch -P extract.py`。此程序会写入 Project/Assets/Keystone/Truth/Editor/V40Truth.bytes，读取器按 SHA-256 锁定该文件。不同 Blender 版本或采样数据如导致摘要改变，先检查来源、取样点、形态和矩阵，再更新测试副本内读取器。禁止用重新生成的文件覆盖已归档基准。

### 重要局限

- 六个片段共 455 帧。独立段间跳过原过渡，V40 主片的其余 121 帧还包含片头和片尾。硬切比较只测前一段末帧到下一段首帧的位置差。
- 手部几何交线的条件为相应腕骨局部 +X 超过 15 mm 的任意角点。双侧均以腕至中指骨方向核对。腿与贴身内层另行使用整件手掌与前臂网格。检测未做屏幕遮挡判定。
- 支撑脚筛查使用同一鞋底的顶点在相邻两帧均低于 5 mm 的条件。足底有效点至少四个时记录对应点水平位移中位数。该指标包含滚动与支撑转移。
- 本地个人学习研究使用。角色、美术、动作及来源模型沿用 V40 的署名和限制。
