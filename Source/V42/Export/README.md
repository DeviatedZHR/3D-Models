# 基石少女 V42 · 网页资产重建与回归

本目录仅用于个人非商业学习，角色与动捕素材遵守项目所保留的署名、协议和使用限制。白毛少女 PMX 由宁嗲我叫那路多制作。女管理员与相关角色素材的权利属于鹰角网络及相应权利人。动作数据来源含 Bandai Namco Research Motion Dataset、CMU、HOLD。不得公开发布本包、再分发模型或用于训练。

## 资产关系

- 正式源为同级上层的游戏运行版 Blender 工程。默认读取已保存的中性眼型。V34 参考弧由制作阶段确定，导出器和网页加载器不追加任何眼型补偿。正式导出必须先完成 Eyes 下的基准修复与检查。
- Keystone42.glb 与 Site/assets/character.glb.gz 解压后的内容字节相同。GLB 采用 glTF 2.0，声明 KHR_mesh_quantization。它含有 156 骨、逆绑定矩阵、父级、64 个基础材质分区和 165 帧的平移与旋转轨。标准导入器可用作骨骼与网格检查。外置贴图、角色着色以及全部局部形态需使用完整站点。单独打开该 GLB 不显示专用三渲二效果与 Fit。
- Blender 原始顶点以米、Z 向上写入，父级 Keystone 承担一次坐标转换。游戏导出需要的 Root 仍位于原 156 骨的首位。网页选用 Blender 原始空间，已经采样到蒙皮调色板中的根平移不再叠加。原始局部平移、动作时间和方向均从骨架读取。glTF UV 的 V 在导出与网页取数时各翻转一次。
- model.json 记录原网格到顶点区间、绑定关节轴心、材料绘制次序、资源表、表情、修正通道和稀疏分区。motion.gz 含 165 帧世界旋转与关节位置、366 条有符号系数、共享稀疏修正索引和向量。保留预计算的世界轨以沿用 V41 对头颈与手臂附加旋转的计算顺序。GLB 的局部骨轨与网页世界轨来自同一次 Blender 取样。网页运行时只用一套世界轨，不重复应用 GLB 动画。局部修正在线性蒙皮前加入。
- full.json + full.gz 覆盖 F701–1276。仅在完整回归模式下替换 model.json + motion.gz；不要同时相加。legacy.json + mesh.gz 为 V41 对照数据，原网页未改。GLB 包含常规骨骼动作，完整 576 帧使用外部轨。角色表情和 Fit 均放在自定义稀疏包中，避免将数百条目标在每个渲染分区重复展开。
- 如用其他 JS 工程，请让 character.glb.gz、motion.gz 作为普通二进制返回。CharacterLoader.js 兼容已被 HTTP 层解压的响应。基础网格与所有外部包必须成套生成和部署。不要拿旧版稀疏索引修正新版拆点顺序。推荐更新时采用版本化路径。
- 运行入口为 Site/src/CharacterLoader.js 下的 loadCharacter()。默认调用取网页动作，full:true 取完整动作，legacy:true 仅取旧版模型作迁移基线。文件解码后保留 V41 的 V/I、metadata 和 rigData 形态。V 为 36 字节交错记录，含 XYZ、原 V 方向 UV、归一化有符号字节法线、四字节骨号和四个 16 位 UNORM 权重。GLB 另保留第二套 UV、线性颜色与带方向符号的重算切线供后续使用。当前着色器未访问所有备用属性。

## 复测次序

使用测试副本，在此 Export 目录运行。需要 Blender 5.3.1、Python 3.12、NumPy、SciPy、Node.js 24。命令中的 blender 指向本机 Blender 可执行文件。执行 pack42.py 会重新生成 GLB 及站点数据。先复制工程，避免替换正在展示的站点。

```powershell
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P extract42.py
python -X utf8 pack42.py
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P readglb.py
node probe.mjs
blender -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P validate.py
python -X utf8 report.py
```

extract42.py 只在显式加 -- test 时读取 V40 旧运行版。本次成品来自正式 V42。baseline 放置旧版顶点对应表和 64 槽名称映射。采用独立输出目录时，保留 Site/assets/legacy.json 和 mesh.gz 供对照、基准骨序和材质属性读取。intermediate 为可再生缓存。验证进程从 Node 管道分帧读取 JS 生成的调色板和形态差，再按实际权重重算各点，与 Blender 依赖图求值结果逐帧对照。网页能否稳定绘制、是否达到目标时延，要看实际浏览器测试。

## 结果

- validation.json 为主摘要，metrics.csv 为 576 帧逐帧误差，parts.csv 为 18 个重点时刻按 131 组件拆分的结果，glb_import.json 为标准 GLB 单独回读。
- 旧版与新版的共用顶点映射只统计双方都有可绘制角点的源编号。旧版 FBX 缺少的重叠三角面不补造配对。稀疏数据舍弃单分量绝对值均不超过 0.55 微米的记录，量化步长按键动态设定。每条系数保留 Float32 正负值。最小步长在 Fit 为 1.25 微米，在表情为 0.05 微米。
- 计时、可见性、设备和页面交互需另外查看浏览器实测记录。此处的毫米差只说明网格运动保真，不能证明所有衣片无穿插。
