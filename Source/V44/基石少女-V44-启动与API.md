# 基石少女 44　|　本地操作与集成

本包仅供个人在本机学习。请完整解压，保留目录关系。无需 Unity、Node、npm、API 密钥或模型下载。V42 和早期正式文件保留。

## 看角色

1. 双击 `Site/index.html`。默认半身、2K、色彩贴图按 sRGB 解码、动态光照。上方可切浅色背景。拖动旋转、滚轮缩放。下方切换全身、半身、面部和眼部。复位键恢复该档视角。
2. 轻触额发、脸颊、耳侧、领口或躯干分别看不同反馈。挥手与鞠躬互相排队，避免从一个姿态跳到另一个姿态。待机按钮取消排队，正在进行的礼节动作会先正常收手。左眨眼和右眨眼是保持式测试，点自然复位。表情、呼吸、口型及眼神可组合。
3. 「调整」里拖动 F719–883 滑条或用左右方向键逐帧检查。原速按钮按 24 fps 采样。该模式直接读取原动作，不加互动待机。回到互动后再触摸。灯光、材质、面部底色、高清衣纹可独立切换。默认档即可看全眼睛、银发和光羽效果。高清档只换两张上下装图。设备慢时选省电或静态。抗锯齿切换会重新加载 WebGL 上下文。
4. 「用 V41 资产对照」切到旧网格和临时脸图，由同一个 Three.js 查看器展示，便于排查。这个模式不重建旧版的待机轻合。右侧「原版」直接打开 `Site/Classic/index.html`，它是原生 V41 文件的逐字节副本。旧版不接受新 API。
5. `Site/mascot.html` 是独立的本地模拟主页。直接拖动角色，按住 Shift 滚轮或按加减号缩放。悬停、点额发或脸颊进行互动。可隐藏、召回。页面正文链接和折叠项可以操作，正常滚轮滚动页面。角色命中范围内优先响应角色操作，若与页面按钮重叠可拖开或隐藏。窄屏可左右滑动神态栏。

## 这一版的操作

- 先拖到 F844，再在画布内拖动或滚轮缩放。动作保持定帧。手动点回到互动或选动作、表情才离开定帧。空白区可旋转，不触发角色反应。
- 正常互动时，点脸颊会单侧眨眼，另一只眼继续看向指针。按住发顶短距离轻抚可摸头，想旋转时可以在身体或背景拖动。
- 展示页的浅色开关可用来检查光羽；大幅旋转和大俯仰时请注意半透明束之间仍可能交换顺序。角落伙伴使用同一材质与控制器。
- 自定义资源 `surface.gz` 提供头发场和局部接触系数，`wings.bin` 提供光羽分束与纹理坐标。必须与本包 GLB 一同部署在本机，不可单独替换成旧版。

## 集成方式

本地双击会加载 `offline/` 下从同一套源码生成的脚本和对应资源分块，解决浏览器对 file 协议模块和 fetch 的限制。本地静态服务器下直接使用 `src/` ES 模块，按需读取 assets。保持 vendor、src、assets 相对位置和文件名大小写，JS 的 MIME 类型应为 text/javascript。服务器不要重复添加 gzip 压缩头。解码器可以识别已解压的数据流。静态服务器如有需要可在 Site 下运行 `python -m http.server 8643 --bind 127.0.0.1`。两种入口均以桌面 Edge 实测。不要将目录部署到公网。

两个示例都暴露 `window.character`。等候一次 `keystoneready` 事件，或主动等待同一实例的 load。切勿在同一画布上创建两套控制器。

```js
// 在 Site 下自己的本地页面中使用。canvas 应具备非零 CSS 宽高。
import {CharacterAPI} from './src/CharacterAPI.js'
const character = new CharacterAPI(document.querySelector('canvas'), {quality:'normal'})
await character.load()
character.play('wave').setExpression('smile')
character.lookAt(0.32, 0.16)
character.setSpeaking(true)
await character.setQuality('high')
```

| 调用 | 约定 |
| --- | --- |
| play(name) | idle / lookat / wave / bow / happy / thinking / surprised。动捕使用录制的关节曲线，身体动作不通过提前截断来打断 |
| lookAt(x, y) | 横纵目标均在 −1 到 1，向右、向上为正。lookAt(null) 恢复指针跟随 |
| setExpression(name) | neutral / smile / happy / thinking / surprised / serious / left / right / closed |
| setSpeaking(true) | 口型节奏演示，无声音、无联网。false 平滑退回静息 |
| setViseme({aa,ee,oh}) | 各权重 0–1，建议总和不大于 1。调用 setViseme(null) 解除外部口型 |
| touch(name, sign) | head / pat / side / ear / point，符号为 ±1 |
| setView(name) / zoom(factor) | full / half / face / eye / pet，factor 小于 1 放大 |
| sample(frame) | 固定动作帧，允许小数。sample(null) 回到互动。创建时指定 full:true 可读 701–1276，长距离动画相机跟随 Root 水平位置，根运动仍留在世界坐标。调整菜单里可直接开启完整动捕，cam.trackRoot=false 可关闭跟拍 |
| setVisible(false) | 暂停并隐藏，true 恢复。也会监听页面可见性和离开视口 |
| setQuality(level) | low / normal / high，返回 Promise。高清载入 4K 上下装，SDF 和脸图保持无损 |
| stats() / dispose() | 帧率、提交耗时及资源快照，卸载时注销控制器事件、断开观察器并释放 GPU 资源。重建请新建实例 |

## 动作复核与修正开关

点击右上角「调整」，在底部选完整动捕或独立转身。双击模式用页内链接进入，HTTP 也可在 index.html 后加 ?full=1 或 ?turn=1。标尺分别为 701–1276 与 1301–1397。播放时由时间采样，拖曳滑条可逐帧定位。光照和镜头不会取消选帧。

- 「袖筒」「前襟」「裙片」「立领」分别控制局部位移与法线差值。对照时可全部取消勾选。只切换衣片补偿，保留原始正负 Fit、镜头和关节矩阵。金属件随前襟组。
- 在控制台可用 `Object.assign(character.k.settings,{sleeve:false,lapel:false,skirt:false,neck:false})` 全关，反向改为 true 恢复。网页控制台更改不会同步勾选状态。普通播放的下一帧立即生效。手动模式再调用 `character.step(1/24)`。
- 接触包按当前片段及顶点拆点索引分发，存的是蒙皮后局部差值，限定该角色和当前动捕。修改动作或换网格需要重算。现有单独转身采用独立解，未复用主片 Fit。角色的速度、表情和交互仍由浏览器实时更新。
- 「惯性」默认仅在互动待机与动作接管间过渡，可改为单侧发梢实验或关闭。原始帧对照不加任何待机惯性，实验不在动作主体叠加额外物理。
- 伙伴用角色透明度建立交互边界。移动中边界会随渲染更新，细小半透明发丝和羽尖不保证逐像素命中。拖动从实心处开始，透明处留给底层网页。

## 资产维护

- 修改 ES 源码、GLSL 或贴图后，在 V44 目录运行 `python -X utf8 Work/release.py` 重建离线副本。该步只需 Python 标准库。Three.js 的 MIT 许可文件随 `Site/vendor/LICENSE` 保留。Three.js r187 使用本地固定依赖。
- 本轮复核方法见完整包中的归档索引。V42 底色不变。运行网页不需要历史工作目录。GLB 和增量包是同一版拆点结果，必须一起替换。变更模型之后先复测中性眼弧、九档闭合与 576 帧，再刷新页面副本。
- 正式浏览器运行不请求 Classic、旧资产、原始大图或完整动作。仅本地演示，未接入 AI、远程日志或广告。角色、PMX、项目特有网格与动捕不随 Three.js 的 MIT 许可开放。使用限制与来源见 `Site/Credits/`。上线前须逐项核实授权，尤其是女管理员 SDF、面部及动作、PMX 和服装图案。
