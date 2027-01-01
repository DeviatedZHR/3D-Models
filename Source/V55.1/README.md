# 基石少女　V55.1 · F1

打开 Blender/基石少女-V55.1-F1.blend，在 B1 场景的第 171 帧按 F12 渲染默认近景。初始工作视图使用实体模式，银发的高光和脸部材质以 Cycles 渲染为准。工程保留 V55-H2 原有动作和对照场景，26 张图像均内嵌。没有覆盖 H2 或 V54.1-B1。

## 看成片

- Review/基石少女-V55.1-挥手与笑眼.mp4　6 秒。由全身推近，原动作第 73 至 109 帧按 24 帧每秒播放，首尾保留姿势。镜头、视线与笑眼由 Tools/show.py 调用原有控制生成，仅用于演示，没有写入原动作。
- Review/基石少女-V55.1-动态对照.mp4　4 秒。左 H2，右 F1，同一镜头、灯光和表情轨迹。
- Review/基石少女-V55.1-看图.html　离线查看 19 组同机位静帧。按 B 切版本，方向键换镜头。三栏模式含原片，眼位和眼距近似对齐，光线与姿态有差异。移动时请一起保留 Review 下的 Sources 和媒体文件。

## 可编辑的改动

- 脸部保留 H2 的 V34 眼型、睫毛和表情几何。调整睫毛与眼睑阴影、虹膜金色、鼻尖和两颊明暗。半闭与笑眼配方记录在场景属性 V551_半闭、V551_笑眼。它们是参数记录，可在 0010、0012、0422、0423 对应的同名形态键上设置。
- 0538 的附加形态键调整耳侧回弯和发梢收束。K2 / F1.SideLocks 包含五束独立建模的侧发，跟随原头骨和鬓发骨。发根嵌入主发层。复查旧轮廓时请同时隐藏新增侧发并把新增形态键设为零。
- 用现有发片的走向控制银发高光、分束线和发梢明暗。参考 [lilToon 的高光遮罩](https://github.com/lilxyzw/lilToon/blob/master/Assets/lilToon/Shader/Includes/lil_common_frag.hlsl)、[MToon 明暗过渡](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_materials_mtoon-1.0/README.md) 和 [three-vrm 的轮廓宽度调制](https://github.com/pixiv/three-vrm/blob/dev/packages/three-vrm-materials-mtoon/src/shaders/mtoon.vert)，在 Blender 节点中实现。沿用项目的近景相机标定、动作、骨架和原有材质组，不依赖安装这些插件。

## 复核范围

V34 原始眼部与运行版的细分方式有差异。按原版尺度测得，中性双眼眼裂高度均约 23.73 mm。F1 对 H2 的脸部和双侧睫毛顶点及所有形态键逐点一致。原片发缘逆光更强，侧后发尾更加成束。

原 79 个动作数据未变。逐帧检查现有 172 帧，另测 16 组表情组合。仅统计本次调整的主发三角面，172 帧中与袖饰、袖根的相交三角形对累计由 25、214 降至 0、0。新增侧发与衣服、皮肤及饰物未检出相交。主发内部仍有原有发片重叠。范围限于此次实际采样和 Blender 渲染，未覆盖新的动捕或网页实时端。

Audit/accept-F1.json 汇总文件校验、静帧和影片解码结果。可在项目根目录运行 python -B V55.1/Tools/accept.py 与 node V55.1/Tools/gallery.cjs 复核。若重建工程，先复制原始 H2 为 V55.1/Temp/H2.blend。Tools/shoot55.py 会检查其指纹并拒绝覆盖已有输出。
