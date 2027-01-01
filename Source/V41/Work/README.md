# V41 离线复测

本目录不在 Unity Assets 下。归档根目录保留原名的两份 V40 只读 Blender 基准和 V41 文件夹。只运行 Unity 时用 V41/Project 即可，打开 V41 中的启动说明和迁移验收。保留 Source/Credits 和贴图署名。仅限私人学习研究。

- V41/Work/Truth/README.md 说明实际 Blender 冷回读、数值基准、双独立动作、测试替身及故障注入。Blender 5.3.1 使用 --factory-startup --disable-autoexec，不需载入旧工作目录。
- V41/Work/Garment/README.md 说明服装同机位特写和交线测量，逐帧结果与 PNG 在 Review/garment。
- V41/Work/Look/README.md 说明参考工程抽样、WARP 软件渲染与 HLSL 复现。复现不必重新读取佩丽卡与女管理员，已有记录在 LookProbe.json。原始参考工程未附。
- 从解压后的 V41 目录运行 pwsh -File Work/TestClips.ps1 检查 V40 与 V41 适配器。pwsh -File Work/VerifyOffline.ps1 单测形态切片。如测试替身与 Unity 结果不一，以实际应用程序为准。两者都不需要安装 Unity。
- 影片复建使用 PowerShell 7、Blender 5.3.1、Python 3.12、NumPy 和 OpenCV。先在副本中运行下列命令。基准相机跟踪锚点为 anchorB.json。渲染器会跳过已有帧，替换资源后应另建空输出。不要用旧文件冒充重算结果。

```powershell
pwsh -File Work/cards.ps1
blender -b --factory-startup --disable-autoexec -P Work/baseline.py -- Master 制作母版 701 1276
blender -b --factory-startup --disable-autoexec -P Work/baseline.py -- Game 游戏运行版 701 1276
# 先按 Look/README.md 的要求在 Work/Look 中渲染 W 列全片，再回到 V41
blender -b --factory-startup --disable-autoexec -P Work/compose.py -- 576
python -X utf8 Work/checkmovie.py
python -X utf8 Work/overview.py
```

附带的 package.py 属于原制作目录的封装审计工具。它需要原 V40-Unity导出包.zip 验证逐件资产哈希。独立归档已经完整收纳运行工程、两份基准、离线复测及影片，运行和复测不需要再次封装或查找原 V40 压缩包。SHA256SUMS.txt 提供全包独立复核。
