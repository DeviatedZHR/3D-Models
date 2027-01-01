# 基石少女 V53.7 复核包

本包提供六个可单独导入的静态场景、实测数据及该版的增量制作脚本。完整可编辑场景与离线审阅页另附。使用 Blender 5.3.1 复开验证。未推进 V53.8。

## 查看

- 母版中场景 00 为 V53.6-U1 对照，01 为 V2 与 K0，02 为 V1，03 为 V3，04 为 K1，05 为 K2。10 至 13 分别显示 V0 至 V3 的人体灰模。动画区间为 F000 至 F171，F171 为自然站姿。
- 04 与 05 的源骨架默认隐藏。在大纲中打开小刻源骨架并显示叠加。源骨共 777 根，另有 56 根校准骨。角色本地保留 156 根变形骨。K1 关掉了角色专属动画通道以分离观察主体动作的影响，K2 恢复了这些通道。测试为项目已有动作重定向，腿部 IK 目标跟随已解算的 FK，不含游戏原生动画与发丝动力学。
- Mapping 下的 GLB 文件是静态分色网格，可用 Blender 的 glTF 2.0 导入器打开。try537、gray537、up537 和 side537 从左到右为 V0、V1、V2、V3，分别对应 F171 站姿、F000 灰模、F037 举臂与 F171 斜前。seat537 和 walk537 从左到右为 K0、K1、K2，对应 F160 坐姿与 F140 迈步。材质与动作请以母版为准。
- V2 保留 U1 人体与 V1 内搭。蓝色前片新增 31 个顶点，重排前中至侧缝的曲率。V3 在 V2 基础上收小人体局部。K2 在 K0 保持相近外观的条件下试验小刻的源骨架，后续加入新动作时仍需重检衣物。

## 实测数据

Audit/structure537.json 记录本次母版与原始工程的 SHA-256、场景、骨数、形态键、源左肘转动与复位测试。各版本 JSON 中 frames 为逐帧数值，stats 每行依次为正值帧数、总和、峰值、首个峰值帧。issues 中保存检出的三角面配对及近似位置。0972 为人体、Dress 为白色内搭连衣裙、0940 为蓝外衣、0973 为安全裤。自交排除了共端点和近重合端点。测试覆盖七项自交与二十一组配对。安全裤 shortmax 与 p99 为边长相对初始态的倍数。计数不等同于可见穿模面积。未检查所有可能的部件组合或帧间运动。

gaps 行顺序为 X、Z、人体正面深度、白裙正面深度、外衣正面深度、白裙前表面至人体最近距离、蓝色前表面至白裙最近距离，深度取 -Y，单位 mm。剖面工具使用沿线交点差，和最近距离的计算方向不同。cut537.json 由各姿态评估网格切出 10 个纵剖面和 12 个横剖面，在审阅页内切换 6 个场景与 6 个姿态。K0 对应 V2。

## 制作脚本

Tools 为本地工程增量，运行依赖上级目录中 V53.6 等历史工具、缓存和原始 PMX。单独预览无需执行脚本。重建时请使用工程副本，避免覆盖母版。以下为主要入口，在 V53.7 目录运行，blender 指向 Blender 5.3.1。Review 中 V0 的八向材质图沿用 U1 同光位渲染。

```powershell
blender -b --factory-startup --disable-autoexec -P Tools/master537.py
blender -b --factory-startup --disable-autoexec -P Tools/verify537.py
blender -b --factory-startup --disable-autoexec -P Tools/eval537.py -- disk V0 V1 V2 V3 K1 K2
python -B Tools/cut537.py
python -B Tools/vis537.py V0 V1 V2 V3 K1 K2 D X --workers 2
blender -b --factory-startup --disable-autoexec -P Tools/reviewrender537.py -- V0 V1 V2 V3 K1 K2
python -B Tools/mcp537.py
python -B Tools/review537.py
```

