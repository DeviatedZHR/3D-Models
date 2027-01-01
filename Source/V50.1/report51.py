"""Compile the first-stage review only from existing local measurements."""
from pathlib import Path
import csv,hashlib,json
D=Path(__file__).resolve().parent
def read(p):return json.loads((D/p).read_bytes())
def rows(name):
 with (D/('Audit/'+name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
sl=rows('sleeves');se=rows('seams');asmb=rows('assembly');pin=rows('pins')
m=read('Mapping/handoff.json')
for fn,d in m['candidate_inputs'].items():assert hashlib.sha256((D/fn).read_bytes()).hexdigest()==d,fn
for fn,d in m['evidence'].items():assert hashlib.sha256((D/'Frames'/fn).read_bytes()).hexdigest()==d,fn
log=read('Frames/log.json')
assert len(sl)==384 and len(log)==14 and len(m['evidence'])==32
ph=['raw','pose','final'];vs=['V50','V50.1']
keys=['legacy-749','overhead-026','guide-007','guide-037','guide-038','young-010']
pics={k:{x['stage']:x for x in read('Browser/Stills/'+k+'.json')['samples']}for k in read('Blender/results.json')['game']['frames']}
def risk(k,v,l,i):return sum(x[i] for x in pics[k][('old'if v=='V50'else '')+l]['eight'])
out=[]
def add(t):out.append(t.strip()+'\n')
def table(header,values):
 a=[header.split('|')];a+=[['---']*len(a[0])]+list(values);assert all(len(r)==len(a[0])for r in a)
 add('\n'.join('| '+' | '.join(map(str,r))+' |'for r in a))
add('''# 基石少女 V50.1 ｜ 服装基础几何与绑定修复

**第一阶段候选 50.1-G1　·　2026-12-28　·　动态验收退回，等待 Dot**

guide F007 后腋两处皮肤得到遮蔽，guide F038 原本陷在身体内的缝点已移至体外，0975 局部塌缩缓解。左转仍有露肤，坐起新增内搭外露，主衣自交增多。保留这套双版供复核，不能替代冻结基准，也不能作为动态生产版本。

先看 [15 组分层与四组三端对照](Browser/index.html)。单独下载本文时，文中相对路径以配套复核包内 V50.1 为根。独立可编辑的 Blender/master.blend 与 Blender/game.blend 在本机工程中。压缩包仅带模型差量、映射、程序和证据，避免重复存储模型。

## 范围与基准

已读 [V50 网页独立验收](https://chatgpt.com/library?file_id=libfile_fde3_f-9d4719078f70819190545a94f23e7a91_145554d108088191893d7f274328e449&account_id=personal) 与 [动作复核](https://chatgpt.com/library?file_id=libfile_fde3_f-f277517bb834819185067d298ba670cf_145554d108088191893d7f274328e449&account_id=personal)。V49 的 E0–E2 仅提示需要先查锚点和手衣冲突。下文对照值由 V50 实际文件重建。没有引入 E2-R 或尚未交接的 E3 结果。

- V48 仍为指定基准。V50 静态双版提供本次造型。独立 V50.1 只读取上游，未改动 V48–V50、PhysicsResearch、共用资产、动作或正式归档。
- 32 个离散样本来自 14 个短窗。guide F007、037–039，overhead F025–027，历史 F748–750、781，young F007–013，soft F050，left F062–066，seat F064、106–108、117，bend F077，happy F047、052。前后最多各取 4 帧上下文。算窗日志合计 53.891 秒，不含渲染和检测。跨窗口不求差分，结果受短窗边界影响。
- 156 骨以及 21 条源流共 2,611 帧已核对指纹，历史流含两段。保留 366 路 Fit 源接口。指纹核对不计入动态验收。身体 0972、安全裤 0973、脸眼、深蓝材质、体型、现有领口、饰物和原动作受保护。无 IK、删体、隐藏衣片或按动作名与帧号驱动的修补。
- V50 原始数据按骨流、姿态包和接触包解码。候选在独立进程用原始骨流重新蒙皮，重算身体和裤，按新输入执行原接触模块。原型的座面仅由姿态和既有裤体数据估计，seat F107 为 379.805 mm。历史 F749 等的中间层是历史 Fit，最终层在未改区域保留历史人工通道，改动索引禁用原接触增量并重算外层。该分支不能证明新动作泛化。

## 一　缝线、裁片和绑定

沿用真实接条 0943。与 0937、0938、0939、0940 分别配对 43、33、35、92 个几何位置，共 203 组，对应 231 项导出配对。再核查 0974 的 43 个锚点与 0975 的 24 个锚点。保留原拓扑、UV、材料和索引，调整原有后腋裁片与袖山折返余量，未新增遮挡片。用胸腔、锁骨和上臂渐变带过渡肩胛区，削弱袖根的长辅助骨影响，按每点最多四骨归一化。没有新增肩胛骨。

改动索引数为 0937 的 789、0938 的 442、0939 的 426、0940 的 413、0943 的 431、0946 的 1,085 及 0974 的 43。导出拆点会重复计数。接条对应 Blender 的 182 个改动点，共 208 点。0975 保留原网格，单独更新映射响应。

同片重合点须核对原坐标、骨索引和权重。对符合条件的拆点统一各层增量，真实缝点按共同接条同步。未把搭接边焊合。以新静置面路径重算 0937、0938、0939、0940 的 24、112、112、32 mm 保护过渡及源形态衰减。沿用原接触代码，更新它的距离输入。几何、绑定和标定共同改变，不能将最终收益全归于权重。

- Mapping/seams501.json、profile.npz、Blender/bridge.npz 记录配对、保护带与三端索引。Mapping/splits.csv 记录 1,105 条拆点副本。0940 点 657/661 在历史 F749 最终相差 3.172 mm，0946 点 0/4 在 F781 相差 1.364 mm，本轮均为 0。V50 在这 32 帧三层内 0938、0939、0940、0946 的最大拆点差依次为 1.564、1.869、3.191、1.364 mm。
- Mapping/faces.csv 共 47,057 面，含 0972 身体、上衣及相关构件。Mapping/edges.csv 共 5,011 边。Inner/layers.csv 另记 0975 和 0946 共 7,762 面。逐面列左右、部位、应遮蔽区、三边性质、滑动方式与可接触对象。设计边缘 design-rim、允许搭滑 overlap-slide、固定 fixed、拆点 split 分开。正常露肩与领口标待核，不给后腋豁免。允许贴靠不代表允许穿越。自动分区尚未逐面人工签认，白裙焊接位置的三分支边保留复查。
- 32 帧全部三层 298 项最大缝差和本轮追踪的同片拆点最大差均为 0 mm。双版静态重开也为 0 mm。静态 ≤0.2 mm、动态 ≤1 mm 在这些配对样本通过。缝点相合仍可能整体位于身体内。''')
def totals():
 for v in vs:
  for l in ph:
   z=[r for r in sl if r['version']==v and r['stage']==l]
   def n(f):return sum(int(r[f])for r in z)
   def worst(f):return format(min(float(r[f])for r in z),'.3f')
   yield [v,l,worst('seam_body_min_mm'),worst('root_body_min_mm'),n('root_winding_ambiguous'),n('self_pairs_root'),n('self_pairs_full'),sum(risk(k,v,l,i)for k in pics for i in (2,3))]
add('''## 二　袖根定量结果

正值在体外，负值在体内，单位 mm。0972 三角面最近距离取有向射线绕数判号。原始统计保留所有点，绝对绕数大于 1 的点另列存疑，不作可靠穿深。袖根统一沿用 **V50 路径距离 ≤112 mm** 的固定索引集。边至少一端在区内，倍率为变形边长除以各版自身静置长度。自交对是去掉共享顶点后同片非相邻三角形交线计数（静置同位点视为共享，交线长超过 0.001 mm），袖根对至少一面触及袖根，整袖含袖根。交线数不等于可见缺陷数。

前五个数值列合计 32 帧双侧或取全样本最差值。基础层候选绕数存疑点次由 52 增至 99。最终层两袖配对点最小净距 +1.538 mm，但袖根非配对点仍可内陷 6.049 mm。末列仅 15 个实拍姿态，每个有八个 368×368 视角，按上臂 45–250 mm 首见标记像素相加。可见性风险受透视和正常开口影响，未折算成缺陷帧数。''')
table('版本|层|配对点最小|袖根最小|绕数存疑点次|袖根自交对|整袖自交对|八向像素',totals())
add('''### 指定六帧逐侧复核

每格按基础蒙皮 / 姿态 / 接触最终排列。这六帧的双侧袖根检查点均无多重绕数。左右为角色自身，左 0938、右 0939。三层配对缝差均为 0 mm。八向像素含正常设计露肤风险，实际缺陷见下文实拍。原始全精度及双端固定、单端固定、自由边的分组数据见 Audit/sleeves.csv、edges.csv、pins.csv、witness.csv、seams.csv。''')
def detail(v):
 for k in keys:
  for i,mesh in enumerate(('938','939')):
   z=[r for r in sl if r['version']==v and r['sample']==k and r['panel']==mesh]
   assert [r['stage'] for r in z]==ph
   def col(f):return ' / '.join(format(float(r[f]),'.2f') if f!='self_pairs_root'else r[f]for r in z)
   yield [k+(' 左'if i==0 else ' 右'),*[col(f)for f in ['seam_body_min_mm','root_body_min_mm','edge_min','edge_max','self_pairs_root']],' / '.join(str(risk(k,v,l,i+2))for l in ph)]
for v in vs[::-1]:
 add('### '+v)
 table('片段|缝点最小 mm|袖根最小 mm|最短倍率|最长倍率|袖根自交对|八向像素',detail(v))
add('''### 固定边与其他风险

- guide F038 右袖 830 与接条 346 的净距从 −25.861 / −15.577 / −15.577 变为 +3.315 / +13.052 / +13.052 mm。历史 F749 接条 367 最终由 −8.057 改为 +5.996 mm。这两点已脱离人体，但接条其他部位仍有负值。
- overhead F026 左右原固定边 151–154、855–858 基础倍率由 3.021 / 3.069 降到 0.885 / 0.891。原最终峰值 4.514 / 4.246 出在另外两条边 115–128、792–796，现为 1.422 / 1.444。峰值转移到其他固定边，最终仍达 2.733 / 2.746。局部有压缩，不能判整区安全。
- 同帧左袖根最终自交 8→13 对，右侧 2→2 对。左整袖最长交线由 13.203 缩到 2.033 mm，右侧反增 2.185→5.737 mm。候选袖根自交在基础层为 0/0 对，姿态层 0/1，最终 13/2。young F009→010 左右最终最大邻边长度跳变量从 13.398 / 12.706 降至 2.166 / 1.171 mm。没有检验全部帧间插值。
- 接条不能代表整套衣服。下表保留 32 帧各片的最终最小值和片内自交累计，详见 Audit/assembly.csv。0940、0937 和 0974 均有回退，特别是 0940。''')
def body():
 for p in ['937','940','943','974']:
  a=['0'+p]
  for v in vs:
   r=[x for x in asmb if x['version']==v and x['stage']=='final'and x['panel']==p]
   w=min(r,key=lambda x:float(x['body_min_mm']))
   a.extend([format(float(w['body_min_mm']),'.3f')+' '+w['sample'],sum(int(x['self_pairs'])for x in r)])
  yield a
table('分件|V50 最小 mm 与帧|V50 自交对|V50.1 最小 mm 与帧|V50.1 自交对',body())

add('''## 三　内搭与白裙

详见 [分层验证和淘汰试验](Inner/README.md)。0975 沿用领胸至腰部连续网格及原人体重心映射，在衣片邻接图上传递压缩权重，向蒙皮法线投影稳定的局部形状回退，按边界衰减并复位锚点。没有整体缩放或切断腰身。0946 改变大腿与下摆的渐变权重，在既有坐姿姿态之后、接触之前，根据实际屈髋与变形大腿截面增加局部支撑。未改变人体姿态和裙片总尺寸。

| 数据 | V50 | V50.1 | 结论 |
| --- | --- | --- | --- |
| guide F038 内搭面 3208 的静置面积占比 | 基础 70.54%，最终 2.84% | 基础 70.54%，最终 29.88% | 仍有明显压缩 |
| 该面相对基础的法线转角 / 最大邻面夹角 | 76.94° / 97.16° | 26.49° / 65.18° | 缓解 |
| 32 帧中最终最小面积占比 / 小于 10% 的帧 | 2.84% / 3 | 21.59% / 0 | 局部改善 |
| 内搭自交 / 与身体相交 / 与白裙非共边交线帧 | 0 / 6 / 9 | 0 / 6 / 9 | 未减少 |
| happy F047 内搭与身体相交对 | 604 | 621 | 退步 |
| seat F107 白裙 264 净距 mm | −31.374 / −11.629 / −35.802 | −17.355 / +8.357 / −30.735 | 基础仍内陷，接触再次压入 |
| 同帧白裙面 417 上 406 点中内陷超过 2 mm | 406 / 406 / 406 | 406 / 0 / 406 | 局部姿态改善未保住 |
| 同帧全白裙最终内陷超过 2 mm 的顶点 / 自交对 | 92 / 1,344 | 96 / 1,226 | 两项方向不同 |

- 内搭最小轴向重叠 17.546 mm。guide F039 面 3208 最终 7.10%→26.60%，邻面夹角却从 23.0° 增至 49.3°。happy F047 面 1402 从 8.61% 回升至 26.34%。保持连通不能保证层序。
- F107 该小面绕数均可判。全白裙基础层有 114 个顶点绕数存疑，不能用确认为内陷的点数下降证明全裙通过。早期强随动试验曾把基础自交从 300 对推高到 1,531 对。另一版点 264 仅内陷约 1.24 mm，却有 400/406 个局部点绕数为 2，姿态层自交达 602 对，均未采用。候选姿态层仍为 116 对，V50 为 110 对。
- seat F117 白裙 2330 净距 −56.344 / +7.148 / −15.960 mm，基础和后续接触均有问题。点 96 为 +7.026 / 绕数存疑 / −10.144 mm。bend F077 点 1686 为 +1.953 / +1.853 / −14.791 mm，最终比 V50 的 −13.763 mm 更差。未用手腕位移转嫁风险。

## 四　真实穿着与三端核对

[后腋与袖内缘](Browser/Stills/layers.jpg)　·　[双版与网页同帧](Browser/Stills/triplet.jpg)　·　[相机及取样说明](Browser/README.md)　·　[双版核验](Blender/README.md)

网页在 Edge 的 ANGLE Intel UHD D3D11 中使用 V50 的完整着装材质与新分层坐标绘制，860×790，每帧两版各三层，共 90 张。同步保留对象 ID 与射线，未将其冒充着装图。15 帧中仅四帧做了三端最终层实拍。其余 17 个几何样本没有逐帧实渲，不按无缺陷处理。网页用离线坐标重算法线后绘制，未生成全库在线服装求解或成品播放缓存。

| 片段与机位 | 实拍与首见对象 | 判断 |
| --- | --- | --- |
| guide F007 后视 180° | 左右各 246×263 窗，V50 皮肤 934/856→756/592→42/34；候选三层均 0/0。两点先见 0938、0939 | 指定皮肤缺口消失。基础层改露 0975，左右 3/301 像素，后两层为零 |
| left F063 −90° | 193×180 窗两版均 0→0→621 个体表像素。两射线先见 0972，沿视线衣片落后约 7.01、6.03 mm | 接触后仍露肤，零容忍项失败 |
| seat F107 35° / 20° | (452.5,427.5) 附近 21×21 窗的 0975 首见像素从原版三层 0 增至 323→271→405。另用 Blender 同镜射线确认可见灰白三角 | 新增内搭外露，基础即出现，最终加重 |
| overhead F026、历史 F749 | 细线投影点 (323,248)、(536,231) 首见 0947。过头另一个 41×41 小窗未见 0972 | 不按肤色直接认定露肤。几何自交仍失败 |

八向上臂标记的最终累计像素虽从 393 降到 323，seat F064、107、117 分别从 3、11、196 升至 6、21、224。以上是局部可见性筛查。未逐帧统计全身所有遮挡或整段可见缺陷。

- 双版重新打开，核查母版 414 个、游戏版 139 个网格对象。变化限七个衣片的位置、权重及随基底移动的形态键。骨架、UV、拓扑、材料槽和每版四份打包图像指纹保持。未重新独立测量 V34 弧高或重做 M06 色差验收。
- 15 帧在 156 骨对齐层与帧包最大坐标差 0.004327 mm，骨枢轴最大差 0.003217 mm。关闭母版运行对齐时，seat F107 的 0946 原生编辑控制器对运行层最大坐标差由 316.02 增至 332.19 mm。此为两套控制路径坐标差，不能解读为穿透深度。编辑层不具备替代运行层回放的条件。
- guide F007、overhead F026、seat F107、历史 F749 双版实拍均使用 Cycles 4 采样降噪、各自场景灯光及透明底，网页使用原 WebGL 着色。F107 仅 Blender 有场景凳子，座高未经实测。不同材质与光照下不能以色值差推断几何差。

## 五　验收与移交

| 项目 | 现阶段判定 | 边界 |
| --- | --- | --- |
| M01 设计边界与覆盖 | 部分通过 | 面与边有映射，设计边界待人工签认 |
| M02 袖根与肩顶、M03 内搭连续性 | 局部通过 | 核查配对与原连续拓扑，未给出全动作遮蔽保证 |
| M04 网格绑定、M05 活动量 | 部分通过 | 未穷尽角度，过头固定边仍高应变，原生控制器不对齐 |
| M06 深蓝一致性 | 继承锁定，未重新验色 | 无材质重做 |
| C01 动态缝合 | 32 帧局部通过 | 登记对和本轮追踪拆点 |
| C02、C03、C04 | 未通过 | 左转露肤、白裙内陷、层序及自交 |
| C05 滑动与释放 | 未验证 | 未做长时贴靠与座具试验 |
| C06、C07 | 未通过 | 局部强压缩、拉伸和新增外露，未全段比较 V49 |
| R01 输入与缓存 | 部分通过 | 版本与失效清单已生成，未制成可发布的全部缓存 |
| R02 全库 | 未验证 | 按本阶段限制未执行 |
| R03 三端和交互 | 部分通过 | 四组三端实拍，未验证交互或连续切换 |

应保留模型侧问题清单，包括主衣 0940 自交增加、0974 局部内陷、坐姿基础裙型、内搭外露、过头固定边应变和母版对齐。后续收到 Dot 转交数据后，再由 E3 核对人体自交与手腿可行空间，由 E4 检查袖根、主衣、白裙及内搭的接触顺序和释放。当前不对 E3/E4 的效果下结论。

## 六　最小复建与缓存隔离

先打开 Browser/index.html 查看已有证据，不需 Blender。重算才需要同级 V50 原模型、Rig、Motion、Lining、Physics、Runtime、Blender、Tools、原对照缓存及工程管理接口。复建时在空的试验目录展开差量包，给它提供同级只读源目录。不要覆盖本轮交付或装配原 V50 成品衣物缓存。Windows 现有 Python 3.12、NumPy、SciPy、Numba、OpenCV、Edge、PowerShell 及 Blender 5.3.1 环境即可，Blender 位置可由 BLENDER_EXE 指定。

下列第一组仅重算规定的短窗。直接使用包内 patch.npz 和 Inner/support.npz，不需重新拟合。如需从源码重新生成差量，在独立试验路径依次运行 Inner/make.py、Inner/build_map.py、tailor.py。参数变化后还须重新生成保护区、映射、双版与取证，不能复用旧指纹。

~~~powershell
python -B solve.py
python -B audit.py
python -B Inner/verify.py
python -B Inner/skirt_check.py
python -B Inner/layers.py
python -B Inner/notes.py
~~~

第二组仅在需要重建本地双版与取证时执行。分别使用静态母版与游戏版，不能用带帧缓存的场景派生。

~~~powershell
python -B Blender/derive.py build
$env:B501_SAMPLES = '4'
python -B Blender/derive.py render
python -B Blender/derive.py verify
python -B Browser/replay.py --native
python -B Browser/replay.py
python -B Browser/replay.py --triplet
python -B Browser/report.py
python -B handoff.py
python -B report51.py
~~~

Mapping/handoff.json 对应 50.1-G1，包含原始模型及骨流指纹、差量、求解代码、映射和 32 份本地帧包 SHA-256。retired_on_candidate 列出 45 个停用的旧压缩项，旧预览、位移法线、保护距离和旧网页缓存均不得给新候选使用。保留 V50 文件作基线没有删除。历史动作只继承上述有选择的源通道。模型差量 SHA-256 为 933d6f289e514d9494231a815ce12747f0952e2bef3cd7411ea20b08af63c9e2。

本次仅交付第一阶段试验。未启动新版本，未替换正式工程，未推送物理参数。''')
text='\n'.join(out).replace('；','。')
(D/'README.md').write_text(text,encoding='utf-8')
print(len(text),len(sl),len(pics),len(m['evidence']))
