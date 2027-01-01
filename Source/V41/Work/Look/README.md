# V41 材质验证与复算

## 可交付内容

- Unity 工程内的 `Assets/Keystone/Look` 存放 ShaderLab、HLSL、头部朝向组件、编辑器重建器和两套各 64 种材质。纹理和原始映射表保留在 `Assets/Keystone/Source`。
- `Review/looks.html` 内嵌 41 张实际渲染图，可离线打开。图源和镜头参数记录在 `Work/Look/views.json`。全片离线预览的每帧校验值、前景包围框和帧率记录在 `film.json`。
- `SlotProbe.json` 为两份 FBX 独立回读结果。131 个网格使用 64 种材质，含重复和空闲槽的引用总数为 168。Game_0970 有两处未分配三角面的槽。校准轴来自 DEF-Head、DEF-Spine、左右 DEF-UpperArm_1 的绑定矩阵。
- `LookProbe.json` 是对本地佩丽卡、女管理员和基石少女 V40 运行版的抽样。原作者署名和使用限制沿用 V40，仅限个人学习和本地研究。归档不含参考人物工程。

## Unity 入口

优先执行编辑器主工程的 Build。只需重建两套材质时，可选 Tools > Keystone 41 > Rebuild material banks。此操作会恢复预设参数，需要保留自定义材质时先保存独立副本。

编辑器对导入的角色对象调用 `LookBuilder.Bind(root)`。按 Game_ 网格实际的材质名匹配，不依赖 FBX 导入顺序。材质切换调用 `LookSwitch.SetStyle(true/false)`，不会替换人物。默认由 LateUpdate 刷新头部参数，手动采样动作后也可显式调用 `RefreshHead()`。

仅用到头部方向的脸、主发和内衬网格接收 MaterialPropertyBlock。需要在 Unity Profiler 和 Frame Debugger 中复查实际批处理、纹理驻留、MSAA 成本和半透明排序。线性色彩工作流，主光为一个方向光，面部阴影场为线性 RG，服饰与虹膜使用 sRGB 图。贴图按原尺寸导入，未压缩，保留 mipmap。当前没有反射探针、附加光、影图投射、景深或后期发光。

## Windows 离线复算

下列命令在完整 V41 目录执行。保留 `Project/Assets/Keystone/Source`、`Work/anchorB.json` 和 `Work/Look` 下源码与 JSON。依赖 Blender 5.3.1、系统 Python 3.12、NumPy、OpenCV、系统 D3DCompiler 47 及 D3D11 WARP。确认本地 Blender 命令指向正确版本。

```powershell
$Blender = (Get-Command blender.exe).Source
python .\Work\Look\probe_d3d.py
& $Blender -b --factory-startup --disable-autoexec --offline-mode -t 4 --python-exit-code 1 -P .\Work\Look\slotprobe.py
& $Blender -b --factory-startup --disable-autoexec --offline-mode -t 4 --python-exit-code 1 -P .\Work\Look\triangles.py -- 1 710 712 713 714 715 717 744 750 844 915 928 935 1000 1057 1058 1065 1082 1090 1192
python .\Work\Look\gallery.py
python .\Work\Look\review.py
python .\Work\Look\film.py $Blender --all
python .\Work\Look\verify_film.py
```

`film.py` 按 24 fps 原始时刻 F701 至 F1276 输出 576 张 816 × 954 PNG，无新增动画或逐帧修图。锁文件和临时中间数组仅用于单进程组，避免同时开启两个序列任务。中断后若已确认现有输出来自同版着色器，可去掉 --all 只补未完成帧。验证脚本检查实际解码、画幅、背景和角色前景边界，哈希不同不能单独证明动作正确。

`prepare_materials.py` 可在 Unity 编辑器关闭时用原表重建预制材质、Profiles.json 和 GUID。原 .meta 发生 GUID 冲突会主动停止。原始测量脚本 `lookprobe.py` 只在本机另有 References/Perlica.blend、References/Endministrator-F.blend 及 V40 游戏运行版时使用，常规复算直接读取原有 LookProbe.json 即可。

## 证据范围

离线预览以 D3D11 WARP 将真实 FBX 回读后的三角面提交到项目 Radiance.hlsl 的 KVertex 和 KFragment。由测试程序提供相机、主光、坐标变换与采样接口，采用正交镜头、4× MSAA、三线性 mipmap 与 4 倍各向异性过滤。透明物在主要几何之后提交。结果仅覆盖该替代输入路径，Unity 的 ShaderLab 导入、URP 主光、实际 FBX 蒙皮、负形态、透明物件排序和帧时间均须独立实测。对照视频中材质、色彩管理及光照模型与 Blender 原场景有差异。

