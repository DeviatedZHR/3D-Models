# V50 网页预览

从 V50 根目录启动。需要本地 Python 3 和支持 WebGL 2、DecompressionStream 的浏览器。预览只从本机加载，直接双击 HTML 无法装入模型。

```powershell
python -B -X utf8 Runtime/serve.py --check
python -B -X utf8 Runtime/serve.py
```

默认只监听本机 8769 端口。若与旧版冲突，可在末尾加 `--port 0` 自动选择可用端口。关闭窗口或按 Ctrl+C 停止服务。下列链接适用于默认端口。

| 页面 | 检查方式 |
| --- | --- |
| [动作回放](http://127.0.0.1:8769/lab.html) | 20 条轨道，1,938 帧。拖动旋转，滚轮缩放，Shift 拖动平移，空格播放暂停。2 为基础蒙皮、3 为完整修正、6 为坐起对应的腕部试验。 |
| [F749](http://127.0.0.1:8769/index.html?frame=749&seam=side) | 直接进入左腋下侧视。可从调整面板切到正面。按左右方向键单帧检查。 |
| [双腕过头](http://127.0.0.1:8769/lab.html?clip=overhead&frame=28) | 地址使用零起算序号，示例为 F029。检查双袖腋下与徽记。 |
| [白色内搭](http://127.0.0.1:8769/lab.html?clip=seat&frame=63&layer=lining) | 只保留立领、内裙、新里布、头发与完整人体和安全裤。转动相机检查胸口、侧腰与后背。 |
| [结构检查](http://127.0.0.1:8769/body.html) | 查看身体、贴身衣物、白色内搭、完整着装，检查原有权重与线框。 |
| [角色展厅](http://127.0.0.1:8769/index.html) | 神态、互动及展示。右上调整面板的着色选项可切换外衣无光基础色，并可选择标准或高清。 |
| [网页伙伴](http://127.0.0.1:8769/mascot.html) | 原交互短片及实时表情。 |

## 运行结构

`routes.json` 将网页地址映射到本版 Model、Motion、Cache。GLB 继续承载原衣装、骨骼和顶点，`Model/Web/garments50.json` 单独承载 0974 贴边、0975 贴身里布和袖根映射。`src/Garments.js` 在各层修正后同步缝边，装配独立补片。锚点同步前置 Fit 和后置位移，非锚点按标定权重接收身体与领口形变，实时重算法线。新增面使用正面剔背。旧材质的双面设置保持原值。K19 高光项、K54 纯色在 `src/CharacterMaterial.js`，局部图集由 Fabric 提供。

姿态与服装接触由离线求解产生，网页装入选中动作对应的位移包，实时插值和蒙皮。历史主片使用 701–1276，转身使用 1301–1397，交互子集为 719–883。基础蒙皮模式保留新衣片与缝边结构。

## 复测

```powershell
python -B -X utf8 Review/render.py ui new detail
python -B -X utf8 Review/render.py ref sweep priorA priorB mask proof wave plus
```

复拍两版需同级 V49。建议在副本中执行，以免改动冻结记录。渲染后执行 python Review/report.py，再执行 python Review/render.py peak ，最后再生成一次报告，可刷新峰值对照。所有渲染在 Microsoft Edge 本地无头模式执行，需 PowerShell 7，可通过环境变量 `EDGE_EXE` 指定路径。录像由 Blender VSE 的 `Review/encode.py` 读取浏览器导出的画帧，命令行在 `--` 后传入 `wave plus`。视频不含插补帧。上述步骤重写 V50/Review 的对应测试输出。原 `Validation/Runtime` 中的 V48 与 V49 比较仅供历史参考，本版结果见 `Review`。
