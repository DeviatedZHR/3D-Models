# 基石少女 V40 · Unity URP 迁移说明

**当前状态**　本机仅确认 Unity Hub，未启动 Unity Editor。以下是按本次 FBX、贴图、蒙皮矩阵及导出脚本设计的导入流程。材质在 URP 的外观、动画曲线回读、动态布料和设备帧率仍待实测。已有 Blender 回读图若注明恢复材质，表示重新接回了 Blender 的着色节点与自定义属性。

优先用 `Full.fbx` 在干净的 3D URP 场景验证完整片段。待同机位姿态、位移和形态一致，再切换到 `Keystone.fbx` 加独立动作的组合。先保留 Generic 和完整层级，之后在独立副本试验 Humanoid、弹簧与材质优化。

## 1　导入和根运动

1. 建立线性色彩空间的 3D URP 测试项目。记录 Editor、URP 和所选包版本，保留 `Packages/manifest.json`、`packages-lock.json`。将导出包里的 FBX 与同级 `Textures` 保持相对路径。主模型和整片分别测试，场景内只启用一份人物。
2. **Model** 先用 Scale Factor 1、Convert Units 开启、Mesh Compression 关闭。保留层级、UV、顶点颜色及 BlendShapes，优先导入原法线，切线先试 MikkTSpace。为保留分离的睫毛、布片边缘和微小法线差，先禁用额外焊接和激进顶点优化。印证中性脸后再比较形态法线的导入与重算。不要在此阶段重新展开 UV。检查 FBX 转换产生的拆点时，按位置、UV、法线、材质和权重联合配对，避免误用源顶点序号。
3. **Rig** 选 Generic，角色使用 Create From This Model。Root Node 指向实际运动骨 `Root`，区分上层骨架对象 `Keystone`。独立骨架动作在路径一致后 Copy From Other Avatar。Skin Weights 取 4，复核项目质量设置和每个 SkinnedMeshRenderer 没有降到 1 或 2。初查关掉 Optimize Game Objects，保留所有父级、外部挂点和动态骨。
4. **Animation** 在完整片和动作文件上导入动画，关闭关键帧压缩、循环、镜像和额外重定时。按 24 fps 测试，骨骼旋转与位移都要保留，尤其注意非根骨的平移。打开 Animator 的 Apply Root Motion 验证路径，暂不叠加脚本位移。若改用控制器接管根位移，只消费一次 Animator 增量。
5. **Materials** 用 `Materials.csv` 的 `slot` 建立外部材质并按同名槽重映射。`Materials.json` 是相同字段顺序的数组，读取时显式使用列次序。不要依据导入后材质枚举顺序分配纹理。场景光照先限定单主光与中性环境，关闭自动曝光、景深、运动模糊、色差和 Bloom。
6. **检查变换**。导出轴为 Forward −Z、Up Y，按 FBX 单位写出，未附加末端叶骨。模型与所有动作使用同一轴转换策略。以一米标尺和实际鞋底到头顶的世界尺寸核对比例。若角色倒转或缩放 100 倍，先检查模型和动画的单位、预旋转与根节点路径。不要给单件衣服、手或头另加补偿旋转。

`build.py` 将 `DEF-Spine` 相对绑定姿态的 Blender 水平 XY 位移写入 `Root`。根不承担完整髋部朝向和高低起伏，其余变换保留在身体链。Unity 水平面为 XZ。用首末点水平距离核对，`Full` 约 **5.510 m**，`Walk` 约 **5.475 m**。这是源矩阵中的净位移，非累计路程。脚部 IK、导航和 Root Motion 同时开会掩盖路径问题，先单独验收原片。

### 动作索引

| 文件 | Blender 源帧，含首尾 | 整片内样本序号，从 0 开始 | 首末样本时间差 |
| --- | --- | --- | --- |
| Keystone.fbx | 1，A 站姿绑定 | — | 静态 |
| Full.fbx | 701–1276 | 0–575 | 23.958 s |
| Wave.fbx | 719–784 | 18–83 | 2.708 s |
| Bow.fbx | 813–883 | 112–182 | 2.917 s |
| Sit.fbx | 900–958 | 199–257 | 2.417 s |
| Seated.fbx | 965–1021 | 264–320 | 2.333 s |
| Rise.fbx | 1029–1075 | 328–374 | 1.917 s |
| Walk.fbx | 1092–1246 | 391–545 | 6.417 s |
| HoldShuffle.fbx | 1301–1397 | 独立 0–96 | 4.000 s |

整片有 576 个采样值。若播放器将片段首帧重置到 0，主片源帧 F 对应时间为 `(F−701)/24` 秒。若导入器保留原始起点则按源帧取样，不能再减一次偏移。独立片段之间刻意留有过渡，不要把六段首尾硬连后用来复核原片时序。

**独立动作文件只写骨架。** 完整的蒙皮、形态几何和主片形态曲线以 Full 为准。单独播放 Wave、Walk 等需要另外将整片相应时间窗中的形态曲线映射到角色网格路径，或者在 Full 的导入设置中按表切段。复制曲线时保留前后边界的插值样本、局部骨位置、负权重及采样偏移。独立 HOLD 录制没有对应的主片形态曲线，不要挪用。

## 2　单骨架、表情与回读风险

| 目标 | 实际结构与迁移建议 |
| --- | --- |
| 全身 | `Root → DEF-Spine → DEF-RibCage → DEF-Chest → DEF-Neck → DEF-Head`。头和身体已按运行需求统一，无需重建 Blender 双架约束。 |
| 肩至手 | `DEF-Shoulder → UpperArm_1 → UpperArm_2 → Forearm_1 → Forearm_2 → Wrist`。表中省略重复的 DEF- 和侧别。手指各三段，根接同侧腕。第二段承担分配变形，不能全部映到同一个 Humanoid 槽。 |
| 髋至脚 | `DEF-Spine → Thigh_1 → Thigh_2 → Knee_1 → Knee_2 → Foot → Toes`。优先检查足跟、前掌和屈膝时的鞋袜。 |
| 额外挂点 | `V36-Rigid-*`、`V36-Scarf.*`、`V36-Ribbon`、`V36-Wing-*` 以及服装辅助链接受实际变换。初测不折叠这些节点。 |

人体没有单独命名为 Hips 的变形骨。若另开 Humanoid 分支，先检查双腿共同父级 `DEF-Spine` 作为 Hips 的可行性，`DEF-RibCage` 与 `DEF-Chest` 分别作为上方躯干候选。手臂与腿的第一段是主要关节候选，第二段留作扭转。先验证 Avatar 映射、T 姿校准及完整中间骨平移，再决定是否采用。对当前角色直接套 Humanoid 有丢失动捕平移、胸肩修正和布片运动的风险。

### 面部通道

| 网格 | 需联动的非 Fit 通道 |
| --- | --- |
| `Game_0010` 主脸 | LookRight、LookLeft、LookUp、LookDown、Blink、LidArc、Smile、Joy、Surprise、Doubt、Focus、Aa、Ee、Oh、HappyLid |
| `Game_0012` 下颌描边 | Joy、Surprise、Aa、Ee、Oh |
| `Game_0422` 右睫毛与 `Game_0423` 左睫毛 | LookUp、LookDown、Blink、Smile、Joy、Surprise、Doubt、Focus、HappyLid |

按实际网格枚举 BlendShape 名称并缓存本地索引。若导入器带前缀，用完整路径加形态名消歧。不要在多个网格上使用同一个整数下标。设水平与竖直目标 x、y 在 [−1,1]，闭合度 b 和开心程度 j 在 [0,1]，按下列关系同步。表情动作已带动画曲线时仅回放原值，交互替代时才使用这组计算。

```text
LookRight = max(0, x)        LookLeft = max(0, -x)
LookUp    = max(0, y)        LookDown = max(0, -y)
Blink     = b                LidArc   = 1 - abs(2*b - 1)
HappyLid  = b*j
```

LidArc 是半闭相对线性眨眼的差值，HappyLid 是闭眼与开心共同出现时的差值。两者都不能单独常开。按导入目标帧满幅权重折算，常见满幅为 100。用 `GetBlendShapeFrameWeight` 核实后再传给 `SetBlendShapeWeight`。进场先清空被手动写入的测试权重，防止残留。

`Fit_对象号_模式号` 是从主片残差压缩而来的有符号修正。与表情通道分开，切勿统一 Clamp01 或取绝对值。抽查 `Game_0946` 和 `Game_0538` 的正负峰值，实际烘出蒙皮顶点与 Blender 对比。若导入器或运行平台丢负值，可在独立导出分支将每个受影响模式拆成 +Δ 与 −Δ 两个形态，分别驱动 max(c,0) 和 max(−c,0)，同时迁移动画。此法会增加存储和运行开销，需重新检查帧耗。

## 3　材质传递与 URP 替代

主映射表字段顺序为 `slot, source, layer, sRGB_RGB, tint_sRGB, metallic, roughness, alpha`。颜色用 sRGB 十六进制，数值遮罩、粗糙度和金属度按线性读取。导出原型中有底图时图像直接接 Base Color，先用白色乘色，避免把备用肤色再次叠乘。没有图像的槽使用表内颜色。URP/Lit 首轮可用 `Smoothness = 1 − roughness` 作为近似初值。UTS 的高光宽度须另调。

| 资源 | 贴图解释 | Unity 侧处理 |
| --- | --- | --- |
| Material_upper_body.png、Material_lower_body.png | 原 PMX 各 4096²，RGB，含画好的纹饰和局部明暗 | sRGB 开，最大尺寸先设 4096。上装 K10–19，下装 K20–25。先无损检查领巾、徽记、袜纹、腰扣。避免从颜色反推强法线或重复施加 AO。 |
| FaceNeutral.png | 1024²，K40_Face，Cycles 的 EMIT 分支烘焙 | sRGB 开。含既有分区和色彩，先作为外观基准。正式动态照明需另烘无方向的底色或拆出明暗分量。 |
| FaceSDF.png | 1024²，保留原 RGBA 字节，独立试验图 | Default，sRGB 关，不作为 Normal Map，先禁压缩，保留通道和线性插值。实际实验读取 (R+G)/2。保留同目录署名文件。 |
| Iris.png | 512²，K45_Iris，单侧 UV 的 EMIT 烘焙 | sRGB 开。检查两眼的镜像、反射方向、眨眼遮挡。现有亮点已烘进样本，增加实时反射前需分离固定高光。 |
| HairSample.png | 512²，仅银发主体首个材质的外观样本 | sRGB 开。只作视觉核对，不给所有发束共用，也不要当方向图。K47–49 目前以常量色为起点。 |
| T_actor_endminf_face_01_D.png | 1024²，原参考 RGBA 底图 | 只供追溯，不自动覆写 K40 或虹膜。 |

**人工校正。** K44 为肩章银白绣线，使用非金属底。K55、K56 两排牙釉色均为 fcebe0。K36 指环的深蓝底需检查金属边。K46 为下颌背面描边材质，原生 FBX 的低 Alpha 只作降级占位。Unity 内用正面剔除和背面专色恢复轮廓，禁止作不透明肤色覆盖。

### 先建立可比较的八类材质

- **Face SDF**。从绑定姿态标定头部右、前、上向量，在 `DEF-Head` 上建立局部基准。每帧将指向主光的单位向量投影为 r 和 f，分别为点乘右向和前向。角度阈值取 `atan2(abs(r),f)/π`。以 `saturate(0.5+11r)` 在原 U 与 1−U 两次 RG 均值采样间混合得 q。亮区为 `1−1/(1+exp(21*(q−阈值)))`。以 `0.67*smoothstep(0.012,0.11,abs(U−0.5))` 将原动态亮区向此结果插值。近垂直主光单独降低侧向分区，避免左右跳变。检查 FBX 轴变换、镜像 U、主光方向符号，复现技术报告的正光和左右 67°。候选插值应发生在光照分区，直接乘已烘脸图会造成鼻翼双暗。
- **Eye / Iris**。K35 眼白和 K45 虹膜分开。保留金心、深色瞳芯和下半部浅紫，动态高光采用眼局部法线、视向、光向共同计算。眼线、眼睑及睫梢继续单独深度测试，避免穿过刘海。
- **Hair Toon**。沿发流 UV 检查切线朝向与镜像，生成单独的流向和遮罩数据。合成宽弱主带与细窄副带，冠顶与内层分开调节。参考材质的 HN.A 还影响第二方向，常规双通道法线图不包含这项信息。
- **Skin Toon**。K41–43 保持身体、手和腿主色一致。用浅暖半影、受控边缘反光和柔和接触阴影，在肩颈侧光下与脸色对齐。
- **Cloth Toon**。以 UTS 的基色和两级明暗为初测，阴影只补足原图未画出的空间关系。普通布料、丝缎与皮革粗糙度初值分别为 0.64、0.45、0.34。
- **Metal**。K16、K23 使用原彩色贴图和独立高光，金属度初值 0.80，粗糙度 0.28。小星饰和扣件保留硬法线。先校验反射探针，再评估是否需要弱 MatCap。
- **Outline**。已有实体下颌线与眼部墨线保留。身体、头发可试 UTS 描边或单独的反壳通道，对现成线条、眼球和光羽禁用重复描边。检查轮廓断边、距离衰减及额外绘制开销。
- **Transparent / Emission**。K30 薄膜为 0.75，K32 刃口和 K38 羽脉为 0.98。分开测试透明排序、深度和正反面。主色、视角依赖偏光和发光都须在引擎侧实现。

参考服装 P 图的 R 参与金属度，B 参与遮蔽，A 参与光滑度。参考发材质的同名通道则服务于方向、亮部和遮蔽。当前 PMX 两张彩色底图没有这套打包数据。需要独立制作遮罩，不能因文件名相似复用。自定义节点、光向属性、MatCap 坐标、发丝方向基、几何节点描边和动态反射未随标准 FBX 自动迁移。

## 4　骨链与接触的两种工作模式

**主片保真回放**　保持烘焙的局部位移与旋转，播放对应 Fit 曲线。关闭额外物理及接触 IK，避免二次施力。拟合辅助骨使用平移分配表面位移，不能视作固定骨长弹簧的现成结果。

**新动作与实时试验**　从不含主片辅助平移和 Fit 曲线的副本起步。HOLD 的独立片段源为 `shuffle_turn_in_place.bvh`，运行版新增辅助骨在这段仅继承父级。它能检验迁移动作和基础蒙皮，尚不能证明二次运动泛化。不要把主片系数重采样到新片段。

| 分区 | 当前辅助结构 | 物理接入建议 |
| --- | --- | --- |
| Hair | Fringe、TempleL/R、BackL/R 五区，每区两链、每链三节 | 头顶固定，刘海窄摆角，耳侧与后颈分设阻尼。以面、颈、肩的球和胶囊碰撞进行限制。 |
| Drape | 940 钴蓝外衣六链，944 侧裙两链，946 内裙六链，每链两节 | 腰头锚定。大腿与座椅先处理姿态修正，裙尾再响应惯性。 |
| Sleeve | 938、939 长袖，941、942 阔袖，各两节 | 肩腋与肘先随身体，袖口小范围响应，刚性星扣单独校验。 |
| Silk | 948 右叶、949 左叶、950 蓝缎，各两节 | 根部固定于连接件，末端分开测试胸前接触与回弹。 |

实时试验按 Animator、接触与关节修正、弹簧或局部布片求解、光照参数更新的顺序执行。辅助节点的末端先检查真实子节点方向和长度，必要时另建端点。保留现有绑定位姿和骨逆矩阵，不直接把主片每帧平移解释为弹簧长度。

建议先用 Animation Rigging 在 Animator 同层的独立控制树设置脚底及手部目标。分段上臂和前臂可借助简化的两段控制链，Hint 保持肘膝弯曲方向，再向变形链分配扭转。按接触距离和相对速度渐入渐出，保留无接触时的原腕轨迹。VRM Spring Bone 适合发束与带尾，参数包括刚度、重力、阻尼、碰撞半径和碰撞分组。手掌支撑裙面、坐姿折裙与袖口受压仍需接触约束或局部代理布料。

## 5　验收次序与参考资料

1. 记录 Generic 的 F1 身高、骨数、蒙皮影响、表情名、材质槽、纹理尺寸，验证双手、眼睫、银发和领巾没有错位。
2. 同机位检查主片 F740、F750、F844、F915、F928、F1058、F1065、F1079–1088、F1192。分左右手检查裙襟与贴身层，分开记录可见穿透和内部衣片交线。比较挥手高度、前倾角和鞋底滑移。
3. 独立测试九档眨眼、四向视线、开心闭眼、Aa/Ee/Oh 与下颌描边同步。检查时间窗首尾和有符号修正峰值，再复测 HOLD 新动作。
4. `Keystone_LOD1.fbx` 为仅蒙皮试制，移除了表情和 Fit 修正。先用固定站姿与转头验证轮廓、UV 和权重。当前不能让近景面部在说话或眨眼时直接切换到此级。后续应共享头部或重建低模表情投影。
5. 用目标设备的 Player 与 Profiler、Frame Debugger 记录实际 CPU/GPU 毫秒、渲染批次、描边额外 Pass、透明过绘、蒙皮与形态开销、纹理占用和峰值内存。记录分辨率、图形 API、质量档和测试设备后再报告性能。

以下为选型和设置依据。版本号用于追溯文档，安装时以目标 Editor 的兼容矩阵为准。

- [Unity Toon Shader 仓库](https://github.com/Unity-Technologies/com.unity.toonshader) · [UTS 着色概览](https://docs.unity3d.com/Packages/com.unity.toonshader@0.10/manual/index.html)。优先用 URP 3D 材质样例核对分层色和描边，面部 SDF 及发向高光保留独立实现。
- [模型导入](https://docs.unity3d.com/6000.0/Documentation/Manual/FBXImporter-Model.html) · [Rig 导入](https://docs.unity3d.com/6000.0/Documentation/Manual/FBXImporter-Rig.html) · [贴图色彩空间](https://docs.unity3d.com/6000.0/Documentation/Manual/texture-type-default.html)。
- [Animator](https://docs.unity3d.com/6000.0/Documentation/Manual/class-Animator.html) · [根运动](https://docs.unity3d.com/6000.0/Documentation/Manual/RootMotion.html) · [BlendShape 权重 API](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/SkinnedMeshRenderer.SetBlendShapeWeight.html)。
- [Animation Rigging 控制层顺序](https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.3/manual/RiggingWorkflow.html) · [Two Bone IK 与 Hint](https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.3/manual/constraints/TwoBoneIKConstraint.html)。
- [UniVRM 仓库](https://github.com/vrm-c/UniVRM) · [VRMC springBone 1.0 规范](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_springBone-1.0/README.md)。UniVRM 提供 VRM/glTF 工作流，首轮 FBX 复核无需格式转换。若选择其 VRM 1.0 组件，在单独试验项目按对应版本安装完整依赖，核对节点、碰撞单位和执行顺序。

**使用范围**　仅供本地个人非商业学习研究。基石少女服装源自宁嗲我叫那路多的原 PMX。保留各原模型、参考资产、动捕数据来源和全部使用条件，随包保留 `FaceSDF-Credit.txt`。开源实现许可不授予角色、动作或贴图的公开分发权。



## 6　随包工具与验证边界

- 导出工具使用 Blender 5.3.1。场景 Forward −Z、Up Y，骨主轴 X、副轴 −Y。回读用标准 FBX 导入器默认方向，禁用自动朝向、额外叶骨和强连子骨，动画偏移 0。回读手腕 +X 对应制作骨 +Y。不要在导出时预三角化形态网格，该选项在本次软件环境中曾冻结衣物曲线。
- 角色绑定与所有独立片段采用一致的 A 姿态参考。独立 FBX 仅含骨骼动画。选择包内 MorphCurves.json，测试 Tools → Keystone → Build clips from selected MorphCurves。Editor/KeystoneClips.cs 在 Assets 下生成独立 .anim，按模型路径和同名形态写入百分比。先关闭压缩与 Optimize Game Objects，保留一致层级。路径或时长不匹配会终止并提示。两个 HOLD 动作不加载主片修正。此工具尚未经 Unity 编译和验证。
- HoldShuffle 为无主片修正的纯骨架迁移。HoldCloth 在同段独立运动上重新求解衣片 XPBD 并拟合分区骨。后者改善部分右手和袖口区域，左手与裙襟仍有退步，只作实验分支。两条都不能证明实时接触已可用。
- Shaders/KeystoneFace.hlsl 为可选光照函数。线性采样、头部基向量和阴影分区由目标 Shader 传入，默认母版保留原光照。本包没有声称包含完整的 URP 材质或可直接发布的 Prefab。
- Validation/round.json 的 mesh 行依次为顶点、原三角面、导入三角面、静态最大偏差毫米、UV 最大差或异长时的角点集合差数、权重最大差、两版形态数、名称差集、最大影响数。frames 行依次为 RMS 毫米、最大毫米、最差网格、Root 毫米偏差。clips.json 为八段实读。weights.json 为四权重单因子试验。所有实测均在 Blender 内完成。
- 许可见 Credits 和 Textures/FaceSDF-Credit.txt。仅供个人非商业学习与本地研究，不得再分发。
