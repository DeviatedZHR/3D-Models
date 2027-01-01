# 基石少女 V51.2 · 可编辑静态试衣

## 查看四组同拓扑候选

用 Blender 5.3.1 打开 game.blend，停在第 1 帧。在场景属性的自定义属性里设置整数 `V512_Model`。打开时显示 D1。切换依靠形态键驱动，无需运行附加文本脚本。所有长度均相对于 D1，单位为毫米。

| 值 | 外观 | 髋位下调 | 外衣收腰点下调 |
| --- | --- | ---: | ---: |
| 0 | V50.1 底版 | — | — |
| 1 | D1 原型收腰 | 0 | 0 |
| 2 | E1 舒展收腰 | 0 | 12 |
| 3 | E2 自然舒展 | 10 | 15 |
| 4 | E3 长腰对照 | 20 | 20 |

D1 与 E1 量体身体相同。E2、E3 的髋位变化只落实在静态网格与设计定位点，未改静置骨架。确认后仍需调整绑定、接触标定与动作，旧物理缓存不可套用。四组试衣的独立灰模对照见 Blender 目录中的四组试衣文件。两份可编辑工程不包含参考模型。

## 核验记录

- **game.blend**　100 件受影响网格各加四个相对形态键。重新打开后依次切换 1、2、3、4、0、1、0，核验全部 128 件输入物件的世界坐标，四款试衣最大逐点误差 0.000123 mm。切回 0 时，100 件形变物件与本次读取的源工程逐点一致。
- **master.blend**　保留在本机。45 件原生主体网格切换形态，28 件隐藏索引代理同步差量。按首帧蒙皮响应反解主体形态键，重新打开切换后，同序主体最大逐点误差小于 0.000241 mm。其余 55 项异拓扑附件包含羽饰、指环和胸针等，保留高模原位，可能出现偏移。完整选型以 game.blend 或独立试衣场景为准。未映射项目见 master-verify.json 的 omitted。
- 两版从 V50.1 未装配底版分别派生。对照原件检查了 139 和 414 个主场景网格，预期新增形态键之外，未发现基准顶点、拓扑、权重、UV、材质槽、静置骨架及内置图像变化。该核验未覆盖全部材质节点、法线与约束参数。
- 两版均只作首帧比较。相对形态键中的局部坐标不等于最终世界坐标。导出新角色前需据选定版本重新计算物理与映射，不能用现有动作或网页预览代替复验。

## 本机复现

以下命令从 D 盘 model 工程根目录运行，依赖 V49、V50、V50.1、V51、V51.1 和 V51.2 的既有源文件。先确保 V51.2 的四份 fit 文件和设计记录已生成。derive.py 会比对现有输出指纹，防止覆盖经编辑的同名文件。

```powershell
$blender = 'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
& $blender --background --factory-startup --offline-mode --disable-autoexec --threads 3 --python-exit-code 1 -P V51.2/Editable/probe.py
& $blender --background --factory-startup --offline-mode --disable-autoexec --threads 3 --python-exit-code 1 -P V51.2/Editable/derive.py -- game master
& $blender --background --factory-startup --offline-mode --disable-autoexec --threads 3 --python-exit-code 1 -P V51.2/Editable/audit_edit.py
```
