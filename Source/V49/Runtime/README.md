# V49 本地预览

在 V49 工程根目录运行。常规预览只依赖 Python 标准库、工程自带的 Three.js，以及支持 WebGL 2 和 DecompressionStream 的浏览器。按 Ctrl+C 关闭服务。

```powershell
python -B -X utf8 Runtime/serve.py --check
python -B -X utf8 Runtime/serve.py
```

服务仅绑定 127.0.0.1，默认端口 8769。可加 `--port 8771` 改用其他端口，或加 `--no-browser` 后手动打开浏览器。直接双击 HTML 无法读取跨目录资源。

| 页面 | 用途 |
| --- | --- |
| [动作库](http://127.0.0.1:8769/lab.html) | 20 段动作共 1,938 帧。切换动作时只加载所选轨道及其修正层 |
| [坐姿 F064](http://127.0.0.1:8769/lab.html?clip=seat&frame=63) | 固定相机检查坐姿。网址中的帧号从 0 起算，界面从 1 起算 |
| [身体检查](http://127.0.0.1:8769/body.html) | 检查线框、法线朝向和骨骼权重。可切回完整着装 |
| [角色交互](http://127.0.0.1:8769/index.html) | 表情与动作交互。附加 [完整历史片段](http://127.0.0.1:8769/index.html?turn=1) 包含转身 |
| [桌面挂件预览](http://127.0.0.1:8769/mascot.html) | 查看挂件交互 |

动作库中按空格播放或暂停，左右方向键逐帧查看，数字 2 和 3 切换基础蒙皮与自动修正。在坐姿动作中按 6 可同帧切换腕部 IK。V46 与 V47 历史对照可在保留的 V48 工程查看。

## 单独查看一次重算

以下命令需要物理解算环境。每次使用新的输出目录。先以现有动作 back 为例。

```powershell
python -B -X utf8 Physics/solve.py --clip back --output Temp/Physics/back-demo
python -B -X utf8 Runtime/preview_solve.py Temp/Physics/back-demo --clip back
```

另行制作的动作可用 `--motion` 指定同一个文件。文件名的主干即动作 ID。以下示例假定已有 `Temp/MyMove.bin`，内容为每秒 24 帧、每帧 156 根骨骼、每骨 7 个小端 float32 的轨迹。若动作涉及椅面，请按解算说明指定支撑高度。

```powershell
python -B -X utf8 Physics/solve.py --motion Temp/MyMove.bin --output Temp/Physics/my-demo
python -B -X utf8 Runtime/preview_solve.py Temp/Physics/my-demo --clip MyMove --motion Temp/MyMove.bin
```

预览端口默认 8770。程序读取结果目录下的 `report.json`，校验静态网格、身体绑定、支撑配置、动作及输出文件，随后在内存中将身体增量打包为网页格式。动作列表临时增加“重算”项，原动作和正式缓存保持不变。可加 `--check` 只做校验。独立预览适用于单段普通动作，历史合辑 legacy 使用专用回放路径。

## 资源和核对

`routes.json` 将网址映射到静态模型、动作和计算缓存。浏览器请求的 `character.glb.gz` 指向 `Model/Web/character-static.glb.gz`。编辑 Blender 母版后，应先更新对应导出物和受影响的绑定、缓存，再做回放检查。随项目保留的署名和使用条件在 `Credits` 及 `vendor` 中。

```powershell
python -B -X utf8 Validation/Runtime/check.py
```

此对照测试需要相邻的 V48/Site、PowerShell 7 与 Microsoft Edge，可通过环境变量 `EDGE_EXE` 指定浏览器。它逐帧比较 1,938 帧动作及 673 帧历史片段的骨矩阵、形变、身体和安全裤顶点及法线，并从中抽取 74 组画面比对 WebGL 像素。报告、同帧对照图和界面检查保存在 `Validation/Runtime` 的 `compare.json`、`compare.png` 和 `ui.json`。常规预览无需 V48。

`check_solve.py` 是 back 的独立重算回归测试。参数依次为新的解算结果目录和重定向后的 .bin 文件。该测试比较五份解压后的数据及全部 25 帧画面，验证错配的轨迹会被拒绝，结果见 `solve.json`。
