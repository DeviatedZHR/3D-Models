# E3 手腿接触可切换回放

在模型工程的 PhysicsResearch/E3 目录中运行。使用 V49 冻结的 Three.js 运行端、静态 GLB、贴图和连续人体。A 为原骨流在局部窗口重算，B 为接触调整后同窗重算。动画、衣片、身体和短裤由 data 下 A、B 各自的数组重建。用新数组完整替换该帧位置增量，避免两套位移叠加。实渲参考图和交互查看器不加载原动作及旧接触包。

```powershell
python -B -X utf8 visual/render.py
```

使用浏览器打开终端输出的本机地址。数字键 0 / 1 切换 A / B，方向键左右逐个采样帧切换，拖拽旋转，滚轮缩放。seat、wrist 各有三个独立窗口，跨窗跳帧没有过渡插值。Ctrl+C 可停止服务。

命令行渲染需要原机的 Edge 和 pwsh。以下命令只在比对结果重新生成后按需执行。保留已有图片，若重渲数据不同则停止覆盖。

```powershell
python -B -X utf8 visual/render.py --capture rise 13
python -B -X utf8 visual/render.py --capture seat 64
python -B -X utf8 visual/render.py --check
```

图像左半展示 A，右半展示 B。机位、服装和光照统一。渲染用的服装法线增量取形变前后相邻三角形面积加权法线之差。人体与短裤在位移后重新计算法线。图片旁的 JSON 记录机位、显卡、输入指纹、A/B 的像素差及回切 A 的误差。按每 23 点取 1 点，用离线蒙皮结果复核各类顶点的位置。回切检查与抽点复核用于验证显示链路，不能判定穿透、手掌支撑力、连续时序或整套服装质量。仅供本地个人研究，遵守 V49/Runtime/Credits 中的原素材条款。
