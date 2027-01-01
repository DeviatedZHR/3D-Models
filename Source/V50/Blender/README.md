# 基石少女 V50 · 建模与动作回装

在 V50 根目录执行。使用 Blender 5.3。若未自动识别安装位置，将环境变量 BLENDER_EXE 指向本机 blender.exe。模型、动作、接触缓存彼此独立，建议先用工作副本。

```powershell
python -B keystone.py edit --name coat --open
python -B keystone.py inspect master --file Edits/coat/master.blend
python -B keystone.py replay game --clip seat --stream --name seatReview
python -B keystone.py replay game --clip legacy --name waveReview
python -B keystone.py replay master --name masterReview --check
python -B keystone.py replay game --name gameReview --check
```

- 首行从 Model/Blender/master.blend 另建可编辑副本。成品母版和游戏版保留静态绑定，活动动作已卸载。inspect 对比骨架、网格与权重，UV、材质、约束和形态内容另核。
- 最后两行从 Motion/Blender 和 Cache 组装全时间轴并保存、重开、验缝。结果在 Temp/Blender。--name 需用尚未占用的英文名。先看历史 F719、F749，再按 Motion/catalog.json 的 timeline 选择独立片段。--raw 跳过动态修正，历史动作库原有 Fit 并不会因此被删除。
- sew50.py 为补片装配和缝线跟随提供几何节点。静态资产已完成绑定，避免重复叠加迁移步骤。历史 Fit、独立骨流与网页插值须分别复核。母版原生控制与运行对齐有不同用途，改动基体后须重新导出运行网格与受影响的标定。
- verify50.py 核对回放状态。终版数据见 Validation/V50/master-finished.json 与 game-finished.json。两版 9 个对象在 9 个抽检时刻的坐标保存在同名 NPZ 中。完整动态回放工程供查验，不用作下一轮静态母版。

