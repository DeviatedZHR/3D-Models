# V51.1 · 可编辑试衣候选

## 如何切换

在 Blender 中打开本目录的 game.blend 或 master.blend。保持在第 1 帧，在「场景属性 → 自定义属性」设置整数 V511_Model。保存的初值为 0。形态键通过简单表达式联动，无需运行文本脚本。

| 值 | 效果 |
| --- | --- |
| 0 | 保持 V50.1 原有几何及当前控制器 |
| 1 | D 体型和第 1 套试衣 |
| 2 | D 体型和第 2 套试衣 |
| 3 | D 体型和第 3 套试衣 |

game.blend 是与三套静态试衣数值最接近的编辑入口。原运行版 100 件变形对象均有新增的 3 个独立形态键。全部 128 件输入网格的第 1 帧世界坐标均逐点复核，三套候选的最大位置误差均小于 0.00013 mm。新增的独立束腰件和嵌线由轻量试衣版单独管理，未加入本双版。

master.blend 保留原生高模、控制器及修改器，45 件同序主体网格切换体型和服饰，28 件隐藏索引网格同步增量。主体第 1 帧经蒙皮后反解形态键，重开后相对试衣坐标的最大误差小于 0.00025 mm。母版中另有 55 件对应高模或曲线件，含羽饰、指环和部分胸针装饰。其原生拓扑与运行网格不同，未转写，切换后这些附件可能偏离新位置。具体清单见 master-verify.json 的 omitted 字段。查看完整的新衣饰设计请使用独立试衣版。

## 核验范围

- 两版均直接从 V50.1/Blender 对应的未装配第 1 帧底版派生。两版分别核验 414 和 139 个主场景网格，新旧文件之间仅预期对象的形态键字段改变。静置骨架、原有形态键数据、UV、权重、拓扑、基准顶点及材质槽均保留，两版各 4 张内置图像无变化。
- 重开后依次切换 0、1、2、3、0，再次关闭时所有映射物件逐点回到原底版。原生形态键的基础坐标包含抵消初始姿态的修正，不可将母版局部顶点坐标直接当作游戏版中性网格。
- 结果仅限静态造型，原衣物接缝、蒙皮权重、控制器及修改器沿用上游数据。尚未重新标定接触和完整动作，不沿用旧缓存。当前工程不切换正式基准。

## 重建及核验

以下命令在 D:\model 根目录使用 Blender 5.3.1 执行，仅读取上游文件并写入 V51.1/Editable。若本目录的双版文件有人工作业，不要重建覆盖，脚本也会校验上次输出 SHA-256 并拒绝覆写内容已变化的文件。仅更换同拓扑的三套 fit 文件时可省略 probe 步骤。改变分件时需重新核对映射和可编辑对象范围。

```powershell
$blender = 'E:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe'
& $blender --background --factory-startup --offline-mode --disable-autoexec --threads 3 --python-exit-code 1 -P V51.1/Editable/probe.py
& $blender --background --factory-startup --offline-mode --disable-autoexec --threads 3 --python-exit-code 1 -P V51.1/Editable/derive.py -- game master
& $blender --background --factory-startup --offline-mode --disable-autoexec --threads 3 --python-exit-code 1 -P V51.1/Editable/audit_edit.py
```

两个 verify.json 文件记录输入和产出指纹、映射和切换误差。两个 inspect.json 文件从对应的 V50.1 原件重新采集，逐项核对。受形态键影响的对象须在后续重新导出并更新物理标定。
