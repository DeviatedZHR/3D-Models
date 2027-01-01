# 物理模块与缓存复核

V50 沿用 V49 的分离架构。袖缝、截面支撑与边长松弛仅在本副本适配。具体标定见根目录 README。求解使用移除 165 帧内嵌兼容动画后的静态游戏网格，动作来自独立骨流。无须 Blender、旧版目录或网络。工作副本中请保留 [素材与动作声明](../Runtime/Credits/Readme.txt) 和原授权。本模块用于本地个人研究。

## 常用操作

在 V50 根目录运行。验证环境为 Python 3.12.7、NumPy 1.26.4、SciPy 1.15.1、Numba 0.63.1。使用标准解释器，保留拓扑断言。首次运行会编译数值内核。

```powershell
# 只读核查所有已验证的物理缓存
python -B Physics/status.py

# 单独重算坐下，与冻结缓存按内容对照
python -B Physics/solve.py --clip seat --verify

# 重算两个动作，在全新的目录中写出结果
python -B Physics/solve.py --clip back soft --output Temp/Physics/replay

# 对照全部 20 条独立轨道和一组历史轨道
python -B Physics/solve.py --all --jobs 2 --verify
```

未指定输出目录时，每次在 `Temp/Physics/` 新建带时间戳的目录。已存在的目标目录会被拒绝。并行默认值为 1，可选 1 至 4。验证模式首先核验 `Cache/` 与 V50 的 SHA-256 清单，随后用新求解结果比较每个包。GZIP 逐项比较解压载荷，包含顶点编号、采样帧、位移和增量法线。NPZ 比较每个数组的名称、类型、形状和数值字节。压缩文件本身的字节一致性另列。退出码 0 为完成，1 表示不一致或运行异常，2 表示调用或基准有误。

## 接入新动作

```powershell
python -B Physics/solve.py --motion Motion/Clips/my_take.bin
python -B Physics/solve.py --clip seat --plane 0.425
```

新动作输入为已适配骨架的骨流，每秒 24 帧，每帧 156 骨。每骨按世界空间旋转四元数 XYZW、轴心 XYZ（米）排列，使用小端 float32，共 4,368 字节每帧。骨序和枢轴沿用 `Rig/rig156.json`。原始 BVH 先要重定向和采样，未指定方向和顺序的骨流不能直接替代。新动作或主动调整的参数没有同一份冻结参考，可省略 `--verify`。外部文件名不得为 legacy.bin。

`--plane` 单位为米，0.425 是支撑高度敏感性试验，不能替代 V48 原版的自动估测。默认沿用 [场景参数](props.json)，其中 squat 的 -2 表示无座具。若更新 props.json 中某一片段，只需重解对应轨道。历史片段保留已编写的原片 Fit 和接触轨迹，不能直接用另一条动作代替历史片段。

## 模块边界

| 数据 | 作用 |
|---|---|
| `Model/Web/character-static.glb.gz`、`static-full.json` | 原服饰几何、权重、分段和骨架标定，求解前检查相互匹配 |
| `Physics/Anatomy/` | 连续人体、贴身层、分区权重及手臂截面索引 |
| `Motion/Clips/*.bin` | 各自独立的骨骼轨道 |
| `Physics/engine/` | 蒙皮、姿态响应、接触与支撑、关节和袖口、袜筒随动与打包 |
| 输出的 `Anatomy/Delta/<id>.npz` | 身体与贴身层形变及稀疏索引 |
| 输出的 `SolverOutput/<id>-*.gz` | 20 轨各有姿态、接触、碰撞代理三个包，历史轨道只输出叠加包 |
| 输出的 `report.json` | 输入与输出指纹、帧数、支撑条件、耗时和可选验证结果 |

历史轨道还读取 `Motion/Clips/{full,turn}.gz`、`Model/Web/turn.json` 和 `Cache/Web/{full,turn}-contact.gz`，用于还原原片 576 帧与转身 97 帧。旧的主体索引不会转用于新的连续身体。仅在核验模式下读取 `Cache/Anatomy/Delta` 和 `Cache/SolverOutput` 中的冻结结果。求解不会改写模型、发布缓存、站点或动作文件。

[来源清单](source.json) 保存原算法文件指纹。[基准清单](reference.json) 保存原始 82 个物理输出及骨架指纹。数字后缀 47、48 标识算法来源，不涉及跨目录调用。

## 微调后的判断

`python -B Physics/status.py --clip seat back --json` 使用 [全量实测记录](../Validation/Physics/recompute.json) 检查当前输入。它只读检查物理模块依赖和缓存，退出码 0 为与已验证指纹一致、1 为出现变化、2 为找不到参考或参数有误。单动作骨流、参数或输出变化只影响相应轨道。模型与标定变化会保守地标记全部轨道。历史输入变化只标记历史轨道。

- 更换颜色贴图或材质参数后，通常只需复核外观。外部 PNG 等图像不参与物理求解。
- 若改变身体体积、贴身层、服装顶点、权重或骨架，先更新与新角色一致的游戏几何、骨架接口和人体标定。身体拓扑变化还须重建环线、分区、锚点与映射。应先检查高屈髋、跨臂和过头动作，再扩大回归范围。
- Blender 编辑尚未导出时，物理模块无法看到新几何。状态为通过只代表已导出的输入仍与旧基准一致。另行核对 Blender 修改、网页专用身体包和最终渲染。
- 新结果先留在独立工作目录内。接入展示前还需更新 Blender 的时间轴或形变表，以及网页身体包与相关动作清单。不要把单个结果直接覆盖到冻结缓存。

拆分验证确认的是对原数值行为的复现。原本的衣物相交、座面匹配和腕部接触问题仍需后续单独验证。
