# V41 · 衣物关键帧对照复测

仅以只读方式打开项目根目录的两份 V40 正式工程，分别为 `基石少女-V40-制作母版.blend` 和 `基石少女-V40-游戏运行版.blend`。依赖 Blender 5.3.1、Cycles、Python 3 和 NumPy。A 身体动作范围 F701–1276，B 身体动作范围 F700–1397。F1 读取两工程实际初始状态；F1344 只有 B 有独立动作。两者主场景为 24 fps。此处不修改动作或装配，不产生新的角色工程。

## 文件

- `V41/Review/garment.html` 为独立的 UTF-8 片段，含完整原始 PNG 和内嵌几何交线图层。可用 UTF-8-SIG 读取并插入汇总页面。
- `V41/Review/garment-links.html` 为图像采用相对路径的轻量版，须保持与同级 `garment/` 文件夹的关系。
- `garment/` 下含 A 10 张和 B 11 张常规图，2 组 A/B 同轴特写，`camera.json` 和 `camera_extra.json`，逐物件及分组检测结果 `metrics.json`、`metrics.csv`。JSON 中 `objects` 数组从 0 开始，`raw` 键表示两个物件序号。世界单位仅用于几何实测，报告中的长度统一为毫米。
- `camera.json` 使用 Blender 右手坐标系和米制。相机位置 position，目标点 target，屏幕向上世界向量 up，正交视野高 height_m，正方形 832 像素。特写沿同一光轴平移，正交视野高 0.477 m，1024 像素。标量 orthographicSize 在 Unity 中取 height_m / 2，坐标再参考导入模型的轴变换。C 的具体截帧和对齐由主流程完成。
- `V41/Work/Garment` 内保留各 A/B 的 `*_stats.json`、`*_tight.json`、`*_1058.npy` 和 `*_1065.npy` 可重建页面。两步后处理只需 `review.py`、`validate.py` 和上述数据及 PNG、相机文件。完整复测使用本目录 8 份脚本和两份原始 V40 工程。临时 qa 图和运行日志不作为交付图。

## 从项目根目录复测

推荐在独立副本的空输出目录执行，保持文件相对层级。渲染器会跳过已有且大小超过 6000 字节的 PNG。如需全量重渲，请用新的空输出目录。请勿把新旧输出混用。Blender 运行时禁止工程自启脚本，未依赖交互界面或插件。

```powershell
Set-Location V41/Work/Garment
$blender = 'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
New-Item -ItemType Directory -Force -Path '../../Review/garment'
python -X utf8 camera.py
foreach ($step in @('frames', 'zoom', 'contact', 'tight', 'patch')) {
    & $blender -b --factory-startup --offline-mode --disable-autoexec -t 5 --python-exit-code 1 -P ($step+'.py') -- BA
    if ($LASTEXITCODE -ne 0) { throw "Blender failed at $step" }
}
python -X utf8 review.py
python -X utf8 validate.py
```

## 诊断边界

`contact.py` 在双面不透明几何模型上估计投影交线，`tight.py` 重算 F1058 和 F1065 较严的遮挡容差，`patch.py` 统计两个特写机位首命中白裙时的几何朝向。表内原始相交对数会随三角面密度变化，正式判断还需结合未标注渲染和局部镜头。穿透深度、主观可见程度和实时引擎前后面剔除不能由这些数字推出。重复渲染的去噪和设备浮点差异可能影响 PNG 哈希，清单用于验证当前出图的文件一致性。
