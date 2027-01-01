# 基石少女 · V49 工作工程

**V48 为原始基准。** V49 只调整工程结构，保留 V48 外观、动作和已知问题。V48 全部原件可独立回退。双击本目录的 **新建微调副本.cmd** 会新建带时间戳的 `Edits/…/master.blend`、记录来源 `origin.json` 并在 Blender 打开。每次双击都会另建一份，继续上次微调请直接打开原副本。双击 **打开动作预览.cmd** 查看当前已导出的运行版。关闭预览命令窗口即可结束本地服务。

## 本轮建议先定模型

1. 看制作母版第 1 帧的中性姿态。用同焦距、同光照、同头部尺寸的正面、四分之三侧面与侧面比较。以 V34 对照眼型，先确定眼睑弧线、瞳孔露出、脸颊与下颌轮廓、刘海遮挡。同步检查闭眼、微笑和低头。
2. 每次只调整一类属性。只改贴图和材质时，复看表情和光照，确认后同步到运行版并导出。动眼皮、头发或脸部网格时另查形态键、蒙皮和穿插。自动检查无法识别全部着色器和约束参数。
3. 衣袖、肩线、腰胯、裙长、身体体积和权重会影响接触。先导出新网格，检查骨架与顶点对应，更新碰撞标定后试算 `soft`、`overhead`、`guide`、`seat`。关注矮凳 F064 膝内缘、F107 裙片折叠、F117 手指与裙边。最后再做全库回归。原工程矮凳自动估高与场景座垫相差约 45 mm，要单独解决。
4. 微调时保持骨骼命名、父子关系、静置矩阵、单位和顶点顺序稳定。骨架或关节位置改变需重新映射和检查足底、手掌接触。优先保留原始动作，不要为适配尚未确定的外形逐帧改动作。

## 数据与责任范围

| 目录 | 内容 | 迭代方式 |
|---|---|---|
| Model | 静态制作母版和运行版、独立网页网格和贴图 | 先建工作副本。两个 Blender 底版各卸下 28 张动态表，网页网格不含动画 |
| Rig | 156 骨的通道、静置矩阵、编辑指纹、顶点对应 | 作为模型和动作之间的接口。变更后重新验证映射 |
| Motion | 原始动捕、授权说明、控制曲线、20 条逐动作轨道、历史合辑、两份 Blender Action 库 | 每条骨流独立存储。时间轴和原生绑定另存，源动作不携带求解结果 |
| Physics | 离线解算、人体分区标定、支撑面和数值参考 | 取静态运行网格与单个动作计算。默认写入 Temp，不回写角色和动作库 |
| Cache | 已验收的 V48 姿态、接触、身体增量、历史和网页包 | 冻结作基准。按需重算新动作，保留历史片段的原有输入 |
| Blender、Runtime | 装配回放、Three.js 预览与试算预览 | 日常使用不需要 V48。旧的跨版本对照仍在 V48 |
| Edits、Temp | 工作副本和临时预览 | 保留 Edits。确认无需保留的试算方可清理。不要用完整回放文件代替母版 |
| Validation | 原始参照、清理记录、逐帧数值、像素和临时改动试验 | 核对范围见各子目录。V48 原工程用于重新进行跨版对照 |

**边界。** 母版包含原生控制器、运行参考骨架及历史 V44 局部修正和 Fit 形态。历史合辑的 673 帧依赖旧片基础接触与 Fit，重算的是覆盖层。20 条独立动作合计 1,938 帧。新骨流可在运行版和网页单独试验，原生母版需要配套控制器映射。物理结果离线生成。编辑母版后不会自动修改游戏版、网页资源或物理输入。

## 常用命令

在当前目录运行 PowerShell。本次环境为 Python 3.12.7、Blender 5.3、NumPy 1.26.4、SciPy 1.15.1、Numba 0.63.1。预览只需 Python 和支持 WebGL 2 的浏览器，图片验证另需 OpenCV。可用 BLENDER_EXE 指向本机 blender.exe。

```powershell
python -B -X utf8 keystone.py check
python -B -X utf8 keystone.py list
python -B -X utf8 keystone.py preview --port 0

# 手工命名的微调副本与编辑检查。已经双击新建时使用实际目录名，跳过第一行
python -B -X utf8 keystone.py edit --name look01 --open
python -B -X utf8 keystone.py inspect master --file Edits/look01/master.blend --report Edits/look01/inspection.json
python -B -X utf8 keystone.py replay master --base Edits/look01/master.blend --clip seat --raw --name look01-native

# 仅在确认只改外观且网格与绑定兼容时装回冻结形变
python -B -X utf8 keystone.py replay master --base Edits/look01/master.blend --clip seat --appearance --name look01-seat

# 单独驱动运行版，或只重算一条动作并临时接入网页
python -B -X utf8 keystone.py replay game --clip seat --stream --name game-seat
python -B -X utf8 keystone.py solve --clip seat --verify --output Temp/Physics/seat01
python -B -X utf8 keystone.py trial Temp/Physics/seat01 --clip seat
```

`check` 检查冻结文件和已经导出的物理输入，不能判断尚未导出的 Blender 副本。用 `inspect` 查看具体变化，再人工核对材质、法线、约束和动作。生成预览在 `Temp/Blender/`，同名文件不会覆盖。重做同一项时请改名。新动作从受支持的 BVH 导入，示例使用已有后退素材。

```powershell
python -B -X utf8 keystone.py retarget Motion/sources/bandai/dataset-1_walk-back_normal_001.bvh Temp/back01 --id back01 --first 0 --last 30 --credit "V48 / Bandai / back"
python -B -X utf8 keystone.py solve --motion Temp/back01/back01.bin --output Temp/Physics/back01
python -B -X utf8 keystone.py trial Temp/Physics/back01 --clip back01 --motion Temp/back01/back01.bin
python -B -X utf8 keystone.py replay game --clip back01 --stream --binary Temp/back01/back01.bin --cache Temp/Physics/back01 --name back01
```

## 验收与保留

[Blender 回放](Blender/README.md) · [物理与缓存](Physics/README.md) · [试算记录](Validation/Physics/README.md) · [动作预览](Runtime/README.md) · [清理记录](Validation/cleanup.json) · [版本清单](VERSION.json)

两份 Blender 回放保存后重新打开，各核对 2,611 个有效整数帧和每帧 33 件受控网格。逐帧几何比对不覆盖所有材质或子帧。8 对 Cycles 与 74 对 WebGL 的抽帧像素一致。保持相同效果包含 V48 已有的衣物相交、腕部接触与座面问题。更多验收细节见 [V48 原报告](../V48/基石少女-V48-验收与复建.md)。

常规检查使用 `keystone.py check` 与 `python -B -X utf8 Tools/verify_assets.py`。如要重跑两个全量对照，用 `keystone.py replay master --check --name master-retest` 和 `keystone.py replay game --check --name game-retest`。按需生成回放，不常驻保存。发布前继续遵守 [原始素材与署名要求](Runtime/Credits/Readme.txt)，仅供个人本地研究。
