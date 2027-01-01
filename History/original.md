# 基石少女 V64 · 听见你

在桌面 Edge 中直接打开 Review/基石少女-V64-互动.html。模型、纹理、动作、Three.js 和解算器都在单一页面内。文件约 166 MB，加载时需要解压，建议打开硬件加速。Review/基石少女-V64-听见你-双机位.mp4 为同一网页 29 秒的双机位无声演示，全身和近景取自同一物理步，1440 × 900，30 fps。

## 体验

- 「陪伴」默认开启。招手后进入倾听，目光对准指针，头部稍迟跟随。在倾听时重新移入指针，可见轻微点头回应。只处理指针输入，页面不调用麦克风或相机。
- 「连播」展示招手、引导、举臂、蹲起、鞠躬和短暂倾听。点动作可安排下一段，收势时自动衔接。滚轮缩放，拖动环视，空格暂停主动作。暂停时风、实时物理和指针视线仍在更新。
- 「物理」可切换原始绑定与实时动态。速度控制只改变主动作播放速度。大幅抬臂不靠扭转手腕避让衣物。

## 本版工作

基于 V63 网页与 V62-X2 母版。保持头发静态轮廓、V34 眼型和原有表情形态键。修正原动作起停过快、下肢固定和转场冻结的问题。按肢体角位移调整时间，腿部使用固定脚底的双脚支撑，躯干随重心和呼吸略动。鞠躬保留录制的躯干节奏，手臂随俯仰和重力方向摆动。新增 12 秒倾听循环。转场中前后两段同时采样，浏览器的视线和二次运动不中断。

重用 Bandai Namco Research 与 HOLD 动捕。已有片段用于改进及回归，未将这些结果算作独立盲测。姿态与意图可以区分动作，碰撞模块没有按片段帧号修补。独立实现参考 AIRI 的空闲眼跳、TalkingHead 对目光与头部运动的分开控制。来源和授权见 Tools/credits.txt 与网页内署名，仅供本机非商业预览。

## 验证范围

| 项目 | 本轮检查 |
|---|---|
| M 模型结构 | 核对 X2 源文件指纹与既有外观身份检查，网格拓扑不变。未改正式母版或重签结构验收。 |
| C 动态接触 | 以网页量化数据和同一套 JS 跑连播、变速风与视线、陪伴与中途排队三组测试。每组 2,000 步，每步 1/60 秒，检查 872 组几何配对和 165 个缝点。白裙折边与裙身存在原有结构相交。 |
| R 回归 | Edge 载入正式单页并验证 14 项交互与渲染行为。比较 6 个自动衔接和倾听循环，逐帧核对成片与网页采集画面。未跑全部历史动作、所有浏览器或任意新动捕。 |

几何检测仅统计所列配对内有长度的非共面三角相交，无法覆盖任意时刻、共面接触和所有视角。网页使用预导出的主姿态，需经过重定向和导出才可增加新动捕。新版本独立归档，未替换定档。

## 复建与记录

在 D 盘 model 根目录运行。运行环境为 Blender 5.3.1、Python、Node 与 Edge。保留 V62、V63 的导出工具和 V63/Temp/greet.npy。V64/Temp/greet.npy 为该文件的独立副本。网页本身无需安装这些工具。

1. Python 运行 V64/Tools/motion64_prepare.py。用 Blender 后台运行 V64/Tools/takes_export.py -- raise guide squat bow，再运行 V64/Tools/bow64_courtesy.py -- courtesy2、V64/Tools/idle.py -- poise。母版只读。
2. Python 运行 V64/Tools/pack.py --courtesy2 --poise 和 V64/Tools/web64.py。六个实际输入写入 Temp/web.json 的 clips[].input。视频模式用 web64.py --test --film，仅增加拍摄代码。Node 运行 capture.js sceneV64 870，以 Edge 打开生成的本机回环地址，采集完成后用 Blender 运行 reel.py -- sceneV64。
3. Node 运行 V64/Tools/trial.js 后依次传入 release、testMix 或 partner 之一。按组产生四对可复建临时缓冲。对每对用 audit63.py 传入位置文件、组名加分块序号和 --reference 对应原始位置文件，结果保存在 Audit/audit-*.json。临时缓冲的摘要见 Audit/trial-buffers.json。
4. 量测见 Audit/compare64.json、compare64-seams.json 和 contact-final-stats.json。Edge 用 #qa-events 打开成品，控制台记录在 Temp/endQA.log。Tools/verify64.py 校验身份、打包数据、网页测试、碰撞结果、录制与成片，输出 Audit/release.json。
