"""Produce the local stage note from audit and skirt CSVs. Names identify witnesses only."""
from pathlib import Path
import csv
D=Path(__file__).resolve().parent
def read(name):
 with (D/name).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def report():
 audit=read('audit.csv');skirt=read('skirt.csv')
 def at(table,k,f,stage):
  return next(a for a in table if a['clip']==k and int(a['index'])==f and a['stage']==stage)
 def pick(table,*args):
  d=at(table,*args);return lambda k:float(d[k])
 def row(values):
  return '| '+' | '.join(map(str,values))+' |'
 events={ (q['clip'],int(q['index']))for q in audit}
 assert len(events)*6==len(audit)
 out=['''# V50.1 第一阶段 · 白色内搭与内裙

**几何与绑定试验，暂不放行。** 本项按 V50 现有衣装、人体和原骨流，核查同一代表帧六种实际三维输出。未使用旧动作名或帧号驱动修形。原始、姿态、最终分别表示基础线性蒙皮、姿态与体表映射、接触后输出。下表的 V50.1 指前裙第三个候选。

## 白色内搭 0975

保留 1,722 点、3,316 面、上下边界、24 个固定缝点和原 0972 三角形重心映射。原始身体增量在相邻点上变化过快。先在衣片真实邻接图上以倒边长加权扩散，再对受挤压面沿当帧蒙皮法线的投影面积做柔性恢复，按压缩量平滑启用，并把影响向周边衰减。修形不会消耗原法向余量，边界与固定点位移增量为零。该方法仍允许切向滑移，不能保证衣层顺序。

局部面号从零开始。3208 的 1603、1604、1667 分别映射至人体面 28692、28564、18820。1402 的 695、696、760 分别映射至 27777、27778、27842。原三角面顶点、重心、邻接与校验值见 audit-inputs.json。角度为关注面相对当帧基础蒙皮法线的变化，以及它与相邻面的最大二面角。

| 片段 | 面 | 原始面积占静置 | V50 最终 | 候选最终 | 法线转角，度 | 邻面夹角，度 | 里布与身体相交对 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |''']
 for k,f in [('guide',37),('guide',38),('guide',39),('happy',47),('happy',52)]:
  if (k,f)not in events:continue
  a,b,c=[pick(audit,k,f,s)for s in ('raw','oldfinal','final')]
  def pair(key):return f'{b(key):.1f} → {c(key):.1f}'
  out.append(row([f'{k} F{f:03d}',int(c('tri')),f"{a('area_frac'):.2%}",f"{b('area_frac'):.2%}",f"{c('area_frac'):.2%}",pair('focus_vs_skin_deg'),pair('focus_dihedral_max_deg'),f"{int(b('body_pairs'))} → {int(c('body_pairs'))}"]))
 out+=['','共 '+str(len(events))+' 个离散代表帧。两版最终层的统计如下。','']
 for key,nm in [('oldfinal','V50'),('final','V50.1')]:
  a=[q for q in audit if q['stage']==key]
  def hits(k):return sum(float(d[k])>0 for d in a)
  out.append(f"- {nm} 的最小面积比例 {min(float(d['min_area_frac'])for d in a):.2%}，低于 10% 的帧数 {hits('below_10pct')}。最大缝差 {max(float(d['join_max_mm'])for d in a):.6f} mm，裤腰沿骨盆纵轴最小搭量 {min(float(d['waist_min_z_mm'])for d in a):.3f} mm。里布自交 {hits('self_pairs')} 帧，与身体相交 {hits('body_pairs')} 帧，与白裙非共缝相交 {hits('dress_pairs')} 帧。")
 out+=['''
统计对象是离散抽样中的非共面三角交线。共用顶点的装配交对另计，纯共面重叠未判。法线翻转与体表相交分开记录，实际可见区域另看原材质。未标定承重、材料曲线、体表横截面全部方向的有效搭量和连续时间接触。

## 白裙 0946

按前片静置横向位置、深度和高度划分不同大腿的渐变随动范围。共更新 1,085 份运行点权重，保持四通道归一及 UV 拆点对应。原有四个有效槽无余量时，仅合并较小的骨盆与同组衣摆辅助权重。当前动作中这些辅助骨大多随骨盆运动，未来激活独立衣摆骨时须复查。白裙原算法在深屈髋时会以姿态目标重设前片，单改基础权重无法传递到最终形态。因此在原姿态之后、接触之前读取左右髋角和实际变形大腿点集，按骨盆坐标建立局部承托高度，局部衰减跨层误吸，按静置衣片邻域平滑后施加。没有更改骨流、步幅、人体、接触求解器或裙片总尺寸。

### 筛选摘要

- 首次将大腿影响提高至前片约 0.59、下摆约 0.80，F107 单点减轻，原始白裙非邻三角自交却由 300 增至 1,531 对，淘汰。
- 第二次收敛到 0.455 并从 1.08 m 向下渐变。F107 点 264 原始净距约 −1.24 mm，但其邻面 417 的 406 个样点中 400 个落在人体绕数 2 区域，无法按单层判定。未平滑的承托位移还把姿态层白裙自交推高至 602 对，淘汰。
- 第三次采用较低的大腿权重目标 0.375，渐变起点 1.04 m，接近下摆时降至 0.335。支撑增量按距离衰减，在 64 个静置邻点上以 22 mm 核宽处理。选择依据包括邻域可判定性、交线、邻面面积与动作姿态，不追求孤立点的最好值。

### seat F107

净距以正值表示体外。局部面 417 为 264、261、259，在包含边界的 27 等分重心网格上测 406 点。整裙点数为 2,492，含拆点。人体绕数绝对值大于 1 的位置另列未判，不能混入通过数量。

| 版本和层 | 点 264 净距 mm | 417 面最小净距 mm | 417 面内陷超过 2 mm 点 | 417 面未判 | 整裙超过 2 mm 点 | 整裙未判 | 白裙自交对 | 自交总长 mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |''']
 for code,label in [('oldraw','V50 原始'),('oldpose','V50 姿态'),('oldfinal','V50 最终'),('raw','V50.1 原始'),('pose','V50.1 姿态'),('final','V50.1 最终')]:
  a=pick(skirt,'seat',107,code)
  out.append(row([label,f"{a('264_mm'):.3f}",f"{a('f417_min_mm'):.3f}",*[int(a(k)) for k in ('f417_over2mm','f417_ambiguous','apron_over2mm','apron_ambiguous','self_pairs')],f"{a('self_mm'):.2f}"]))
 out+=['''
基础几何仍存在深屈髋的内陷和身体重叠区。姿态改善之后，接触重新把局部压入身体，故不通过。单点改善不外推至整个前片。下表补充其他压力点。绕数 2 附近只记录不可判，手与腿争夺有限空间的情况交由 E3 复查，E4 再检查衣层排序与承托。

| 片段 | 白裙点 | V50 原始 / 姿态 / 最终 mm | V50.1 原始 / 姿态 / 最终 mm |
| --- | ---: | --- | --- |''']
 for clip,ix,pt in [('seat',64,264),('seat',106,264),('seat',108,264),('seat',117,2330),('seat',117,96),('bend',77,1686),('happy',52,2004)]:
  if (clip,ix)not in events:continue
  def seq(prefix):
   def fmt(q):return '未判'if abs(q(f'{pt}_wn'))>1 else f"{q(f'{pt}_mm'):.3f}"
   return ' / '.join(fmt(pick(skirt,clip,ix,prefix+state))for state in ('raw','pose','final'))
  out.append(row([f'{clip} F{ix:03d}',pt,seq('old'),seq('')]))
 out+=['''
## 逐面标注与复核

layers.csv 按原三角面局部索引登记 0975 和 0946 的 7,762 面。L、R 按角色自身分侧，sector 和 piece 给出方位与衣区。应遮蔽区不排除肩下皮肤，正常露肩开口只标实际边。ab、bc、ca 分别对应一张三角形的三条边。fixed 为约束，split 为拆点，inside 为衣片内部，overlap 为搭接滑动。允许接触并不允许越层。assembly_review 为既有白裙三支折边，在原顶点索引下没有非流形边，但按静置位置合并后，面 2309、2312、2317 共用一条边，未据此更改拓扑。滑移仅为设计许可，尚无实测摩擦参数。

在 V50.1 目录按需执行 python -B Inner/verify.py 和 python -B Inner/skirt_check.py。输入仅限已有 Frames 下代表帧，不触发衣装解算。前者复用只读 V50 独立三角检测内核，后者另以整个人体三角面的立体角绕数和最近边、面、点核对 F107 代表点。audit.csv、audit-gradient.csv、skirt.csv 分别记录各层相交与形变、局部法线及面积，以及白裙抽测。python -B Inner/notes.py 更新本说明。

制作模型时，Inner/make.py 和 Inner/build_map.py 分别生成局部权重及支撑映射。更改任一输入后必须重新装配游戏版和母版，刷新合并映射、受影响回放和法线。旧版衣装姿态、接触包和里布变形输出不适用于这一候选。''']
 (D/'README.md').write_text('\n'.join(out),'utf8')
if __name__=='__main__':report()

