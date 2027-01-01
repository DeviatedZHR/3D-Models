# 基石少女 V42 · 中性面部烘焙与原帧核验

本目录限原项目个人本地学习，保留角色、PMX、源贴图与工程内各自原有署名和授权限制。网页展示与本地复查无需联网。下列命令均从 V42 根目录运行。请在副本上操作，避免覆盖验收数据。

## 复核正式面部贴图

实测 Blender 5.3.1 与 Cycles CPU。用本机 Blender 可执行文件替换示例命令的 blender。使用后台工厂启动、关闭工程内自动脚本。不保存原工程。

```powershell
blender -b --factory-startup --offline-mode --disable-autoexec -t 5 --python-exit-code 1 -P Bake/bake_face.py -- "基石少女-V42-游戏运行版.blend" mycheck --challenged
Get-FileHash -Algorithm SHA256 -LiteralPath Bake/mycheck.png,Site/assets/FaceNeutral.png
```

- mycheck 生成 Bake/mycheck.png 和对应 JSON。--challenged 在临时会话中改动相机、灯具和世界色，测试颜色与观察角度的独立性。审核输出需结合节点可达性检查，亮度和方向均不应写进底色。
- 省略第二个位置参数和 --challenged 会重新写入 Site/assets/FaceNeutral.png 与 Bake/FaceNeutral.json。FaceOriginal.png 为正式旧图，FaceTemp.png 为 V41 网页单耳试验图，不由本次脚本覆盖。
- 正式导出节点 V42_FaceNeutral 保持 sRGB、内嵌且不连入 Blender 原着色链，以免同一底色重复着色。若批准更新嵌入图，在副本中执行 `blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P Eyes/build42.py -- pack`，此步骤会保存副本。网页打包需沿主工程流程重新运行。
- FaceNeutral.json 对应嵌图前输入，replay.json 对应嵌图后的最终工程。二者的源工程摘要不同属预期，输出摘要应相同。其他 Blender 版本需另行核对颜色与采样误差。
- 游戏运行版按 F1 中性姿态求值，仅取 Game_0010 第 0 材质槽，保留负 X 耳镜像复用。只允许独立皮肤参加计算。维持原耳 UV，拒绝与预期拓扑不符的来源。烘焙不修改下颌描边和两只耳的运行时几何。
- 图像配色链截止于原工程「唇峰肤色过渡」，剔除环境遮蔽、定向明暗和视角相关分支。以 EMIT 通道代表无光照底色写入，不表明角色皮肤在实时场景中自发光。

## UV 与来源复查

使用系统 Python 3.12.7、NumPy 1.26.4、Pillow 11.1.0。OpenCV 4.12.0 供余边覆盖率核验，主烘焙不依赖 OpenCV。

```powershell
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P Bake/read_uv.py
python -X utf8 Bake/audit.py
python -X utf8 Bake/report.py
```

read_uv.py 从游戏运行版读取 UV 与共用顶点对应位置，按 Materials.csv 中原有材质标签归组。audit.py 计算像素中心落入三角形内部的覆盖数和相邻颜色差。纹理复用造成的 UV 多重覆盖不直接等于外观损坏。默认复用 audit.json 中不可随包分发的旧版控制对照摘要。若持有原完整项目，可用 --check-sources 额外核验相邻目录中的 V41 工程贴图、References 原 PMX 贴图和 3D角色网页/_work/stone41/diagnosis 归因试验。未附带这些外部工程时，不宣称重新计算了历史控制组。

inspect_models.py 只在持有原工程时运行，读取 V40 制作母版、V40 游戏版和 References 中的 Perlica、Endministrator-F。对应本地检测快照为 master.json、run.json、pelica.json、admin.json。对工程节点的观察仅针对本地 Blender 改造版本。

## 同机位对照

Review/Triptych.html 直接从相邻 A、B、C 三个目录读取实渲图，不依赖服务器。Bake/views.json 是固定观察参数快照。用 `python -X utf8 Bake/trip.py` 可重建该查看器。只改参数不会重渲 PNG。

持有 V40 制作母版时，可将其放在 V42 上一级，用 `blender -b --factory-startup --offline-mode --disable-autoexec -t 5 --python-exit-code 1 -P Bake/viewsA.py` 重新生成 A 组和 A_receipt.json。脚本优先读 Work/views.json，若不存在则读 Bake/views.json。每张图单独记录镜头、主光实际方向与 SHA-256。V40 母版原动作和材质保持不变，仅在未保存的渲染会话内分离座椅测试道具，统一主光并使用透明底、透视相机、16 采样 Cycles、OpenImageDenoise、Standard 视图变换，禁用运动模糊及合成。网页 B、C 使用主工程浏览器验证流程生成。环境光、阴影和透明混合方法存在固有差异。

