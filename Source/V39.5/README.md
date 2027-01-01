# 基石少女 · V39.5 动作保真与接触专项

本地个人研究包。工程采用 Blender 5.3.1。解压后可以直接打开根目录的 .blend，建议禁用自动脚本。01 场景，帧 701–1276，24 fps。无需重建即可查看。默认灯光下沿动作标记逐帧检查，走路含根位移。若视口跟不上，复核请以根目录三列连续视频及报告为准。

## 文件与身份

- 根目录工程为最终待复核 D。文件名 approved.blend 只用于构建输出，并不表示通过验收。
- _work/v385/B.blend 是 V38.5 初转。_work/v385/studio2.blend 是 V39 C。两者保留原始动作源、校准信息和历史控制器。_work/v385/data 中有 BVH、引用与许可。clips 保留动作段映射。
- _work/v395/auditB.json、auditC.json、auditA.json 对应 B、C、最终 D。A 是最后一次重开检查的内部文件代号。measures.json 与 perframe.csv 使用最终 D。字段为毫米、角度和交线数。各原始报告包含对象名、检查对及映射。
- _work/v395/arm/hold/final.md 是额外动作首次留出复测，guard.md 是固定空间限压回归。两组不能合并为同一次盲测。hand/auditA_summary.json 是最终领巾复检，comparable 的参照为挂件接触层之前的同姿态工程。hand/flatcheck.json 是单项旋掌试验。接触与穿深结果是检查候选，不等于图像中可见的穿模面积。
- 根目录另有三列原速 MP4、关键帧 JPEG、独立 HTML 复核页。HTML 内嵌了同一视频和 40 张多角度板，完整解压后可离线打开。索引 manifest.sha256 列出包内文件哈希，不包含它本身。

## 从基准重建

打开全新 PowerShell，切到归档解压根目录。系统 Python 3.12 需 NumPy、SciPy。重做媒体复核还需 OpenCV。为避免覆盖，输出位置必须是一个新的、独立的目录，路径建议尽量短。将下列示例的 Blender 路径和工作路径换成本机实际路径。

```powershell
python .\_work\v395\replay.py --blender "D:\Blender\blender.exe" --out "D:\Keystone_replay"
```

默认复用归档中的接触与积分数据，重新建立全部分层、动画、形态键和服装。输出位于新目录 _work/v395/approved.blend。复测使用这一方式，见 replay_verify.json。不要在已经应用过接触的 D 上再次运行适配模块。

- 另起空目录加入 --simulate 可从本片的动作及已有接触标定重新采样，重新计算 V39 发裙、缎带、翼片、袖片、侧面投影和肘极解。该模式仍使用本片手腕增量、旋掌标定、屈髋形态、脚底补偿和释放形态。重新标定这些量的记录见 hand/CONTACT.md 和 lap/METHOD.md。切换 BVH 不能直接套用本片时间域缓存。
- 加 --audit 逐个重新打开 B、C、D，生成主审计和挂件专项。加 --film 重新渲染完整 B、C、D 和细节，并调用 Blender VSE 合成 24 fps 连续片。默认 CUDA，--cpu 可改用 CPU。Windows 图板使用系统字体 Microsoft YaHei UI 和 System.Drawing。交付时复用同模型、同机位、同光照的未变区间，另补足衔接和变更片段。重跑按统一基准完整出帧，GPU 型号、降噪和亚像素跟随差异可能引起小量像素变化。
- 如要核对姿态复现，从原归档 _work/v395 执行 Blender 后台命令。用原始主工程和新生成的 approved.blend 作为参数。
```powershell
& "D:\Blender\blender.exe" -b --factory-startup --offline-mode --disable-autoexec --python-exit-code 1 -P .\parity.py -- "D:\V395\基石少女-V39.5-动作保真.blend" "D:\Keystone_replay\_work\v395\approved.blend"
```

## 制作分层

1. assemble.py 从 B 复制动作，取 C 中足部与腿部极向通道。lap/adapt、hip、garments、arm/adapt、compress 依次适配座高、腿裙、肩与袖山。hand/controls.npy 是手腕的测量校正量。B 的人物身体没有和 C 做全局混合。
2. sample、solver、clearance、build、sk、trim、wing、bake 负责 V39 二次运动。wind 的额外风为零。部分校正属于局部姿态控制或缓存，均非实时碰撞求解。
3. hand/satin、release 分离胸饰附近的白领巾两叶和蓝缎。samplecloth、pressure 使用 22 × 24 代理控制截面和受压蒙皮场，模拟额外柔度。elbow 调肘极，master 生成中间 D.blend。refine 给侧片增加手部压力测试。finish 限制腰胯上缘受压，回退落座时无益的额外侧移，并加上掌面旋转。最终版本由这一阶段输出。
4. 卷积滤波限制突变，但未实现全局约束优化。硬件保持相同的刚性基底或整件平移，肩胛位移仍有代价。主要风险在袖口、外套内侧、屈髋和蓝缎。详细剩余问题、留出退步与可见证据见复核页。本次不进入 V40。

## 素材说明

衣装原作《白毛少女》宁嗲我叫那路多，保留原始 PMX 拓扑、UV、贴图和材质分区。作者原始条款见 credits。动捕数据保留原文件和协议，来源为 Bandai Namco Research、CMU 与 HOLD。角色和动捕素材均只在本地个人学习研究范围使用，禁止将原始资产对外分发、商用或用于训练。未附带佩丽卡角色资产或展示站动作数据。
