# V69 衣片定位和接触传播预研

本目录使用历史动作定位材料问题。V69 主片与留出动捕分别在 V69/Review、V69/Unseen。这里的 111_18 和 15_06 只用于应力测试，不能作为当版角色表演或独立验证。

## 已采用的导出修正

panel69.py 给 0940 外衣的 V53.11 座面修饰器复制独立节点树。原节点树共用者有 7 件，新增蒙版仅限 0940。以原始绑定世界高度确定座面影响，1.055 m 以下保留，1.148 m 以上取消，中间连续衰减。后续步骤保留缝合和附着物。导出时在首次 sample(354) 前执行一次，无需写回 Blender 母版。节点实现没有动作名称、帧号或骨架限幅。

在 CMU 111_18 的第 73 个姿态索引，按从 0 计数，取外衣点 55440 至 55441。Results/modifiers.json 与 Results/fixedmodifiers.json 保存分段检查。原 V53.11 把已经进入低处的前襟当成裙摆压低，V53.16 对相邻点只恢复了其中一部分，上一阶段的 19.68 mm 边因而变为 82.62 mm。修正后最终长度由 82.60 降至 24.92 mm。网页 60 Hz 插值的第 182 步为 82.13 降至 25.05 mm。不能把这条定位边当作整层平均伸长。

## 固定旧动作的隔离试验

动作、皮肤、脸和头发位置全部保持 V68。仅更换 0940 及其附着物的重新导出数据，整套 V68 网页物理解算保持原样。两个版本分别见 Results/v68-*.json 和 Results/linked-*.json。Results/verified-inputs.json 核对了初始与更新后 Blender 导出的差异范围，四段所有相关衣料和附着物之外的最大偏移均为 0。接触前缓存再经过原版 contact 和 sleeve 也能逐字节复现整段结果。

| 历史输入 | 步数 | 跨部件相交步数 | 自交步数 | 自交三角对累计 | 衣料 35 mm 峰值伸长 |
| --- | ---: | ---: | ---: | ---: | ---: |
| pick · 111_18 | 341 | 186 → 186 | 177 → 171 | 11820 → 9325 | 27.64% → 27.65% |
| bend · 15_06 | 551 | 6 → 30 | 219 → 208 | 9371 → 9446 | 35.59% → 35.59% |
| drink · 79_38 | 341 | 0 → 0 | 85 → 85 | 996 → 1003 | 18.59% → 18.59% |
| seat · 13_05 | 404 | 0 → 0 | 42 → 38 | 106 → 84 | 17.70% → 17.70% |

pick 的 0940 单层自交由 149 步 2880 对降至 53 步 367 对，最长交线从 50.88 降至 2.71 mm。白裙仍需后续运行时薄壳修正。bend 对胸侧间距敏感，单用导出修正增加了侧胸交叉。以上四段修正实验的 165 个缝点最大间距均为 0 mm。

跨部件按 1013 组配对检查，排除白裙折边与裙身固定重叠。同片自交按六个裙壳检查非邻接三角面。交线长度不能解释为穿透深度或屏幕可见距离。最初导出和体表缓存源自 V68 的完整 108102 点编号，单位为米，JSON 顶点坐标转换成毫米。

## 快速调试

从 D 盘 model 根目录运行。常用命令如下。

~~~powershell
python -B -X utf8 V69/Folds/test.py pick --bound --frames 155,182,187 --top 4 --tag detail
python -B -X utf8 V69/Folds/test.py pick bend drink seat --bound --stride 8 --js V69/Tools/fold69.js --tag trial
python -B -X utf8 V69/Folds/verify_inputs.py
~~~

- 省略 --bound 可使用原 V68 输入。--fixed 是早期仅改 0940 且故意遗漏同步附着物的消融结果，可能产生巨大缝点误差。不要用它评价交付版。
- --bound 对应修正后及附着物同步的历史输入。--pre 取同一输入在 contact 之前的缓存，此时 --js 还要依次调用 makeContact68、makeSleeve68 和末端解算。无论哪个入口，插件都应提供 makeFold69(parts,rest,tri)，返回函数参数为 pos、dt、reset。全局顶点编号按 0 起算，tri 为扁平 Uint32Array，pos 和 rest 为扁平 Float32Array。
- --stride、--frames 只减少几何检查步数，默认前序状态全部推进。--stateless 仅供无记忆算子。--save 另存被选结果，包含用于长度基准的第 0 步，索引见 saved_frames。--top 增加内部最长三角对详情，接触记录保留首对。Results 中 rows 下按步索引查 internal 或 hits。vid、bind_mm、before_mm、posed_mm 分别给出点号和对应坐标。

## 可复建步骤

1. cache.py 重放 V68 原始动作并校对已有报告。export_fixed.py 使用 Blender 5.3.1 离线后台工厂配置，以 -- pick bend drink 和 -- seat 各运行一次。仅加载已有 X2 和动捕，不保存母版。输出位于 Temp/isolated。
2. 运行 fixed.py --bound pick bend drink seat 生成四段 bound 缓存。probe.js 用于分段导出；以动作为首参，第二参数为 JSON 对象 {"mode":"group","stages":["hand"],"fixed":true,"bound":true,"tag":"pre"} 可生成接触前的逐步几何。
3. 分别运行 test.py pick bend drink seat --tag v68 和 test.py pick bend drink seat --bound --tag linked。运行 pre.py 生成原版回放入口，再运行 verify_inputs.py。早期 shared-node 试验的 Temp 根层 takes 文件不是验收来源，最终对照使用 Temp/isolated 内带有 panel69 源码指纹的版本。
4. 首次排查时误触内部导出，V68/Unseen 中 111_18 的 takes-reach.npy、takes-reach.json 和 joints68-reach.json 被相同输入重算。原数据指纹与当前文件逐字节一致，修改时间刷新。校验值见 Results/verified-inputs.json。后续探针以 Folds 为唯一输出目录。

## 未采用的接触传播实验

stress69.py 和 Temp/core-rim.js 是下一轮研究候选。保持其余解算一致，根据 0943 焊合条的绑定距离限制修正，在前胸与后背用不同宽度传递压力，轻微前倾时推迟介入。Temp/fold-lock.js 保存本次使用的网页末端解算快照，SHA-256 前缀 812bf684。该接触实验未合并网页，也未使用 V69 留出动作调参。

运行 stress69.py 后，对 eval-std.js、eval-both.js 和 eval-rim.js 分别使用 test.py pick drink seat bend --pre --stride 5 --js V69/Folds/Temp/eval-名称.js，标签按顺序为 oldPress、newPress 和 rimPress。这些实验从全部 60 Hz 状态中每 5 步抽取一次几何。各自共 330 个检查点。原版与 rim 在低头取物 bend 上的跨部件相交由 6 降至 0 步，自交从 19 步 162 对变为 21 步 145 对，35 mm 峰值伸长仍为 39.05%。其余三个历史输入的跨部件及自交步数没有明显变化。

补充全步测试的入口为 test.py bend pick --pre --js V69/Folds/Temp/eval-std.js --tag denseStd，将其中 std 与 denseStd 替换为 rim 和 denseRim 即可复测候选。两组都启用已冻结的末端薄壳修正，均为历史输入的隔离回放。对应原始数据见 Results/denseStd-*.json 与 Results/denseRim-*.json。

| 历史输入与接触方案 | 跨部件相交步数 | 自交步数 | 自交三角对累计 | 局部伸长峰值 |
| --- | ---: | ---: | ---: | ---: |
| 15_06 · 原压力 | 30 / 551 | 100 | 799 | 39.05% |
| 15_06 · 候选压力 | 0 / 551 | 107 | 709 | 39.05% |
| 111_18 · 原压力 | 186 / 341 | 0 | 0 | 25.40% |
| 111_18 · 候选压力 | 186 / 341 | 0 | 0 | 25.40% |

以上结果表明，扩大胸侧压力传播能处理部分胸前接触，但不能处理深弯腰时腰羽、袖子与身体之间的拥挤。应进一步解决 15_06 的右腰及胸侧局部拉伸，同时降低自交步数。未将这项实验作为角色定档依据。
