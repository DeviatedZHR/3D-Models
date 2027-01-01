"""Regenerate the report fragment from local rendered diagnostics."""
from pathlib import Path
from base64 import b64encode
import numpy as np,json
p=Path(__file__).resolve().parent
def shots(images):
 pct=100/len(images)-.2
 return '<div style="display:flex;flex-wrap:wrap;gap:0.2%;margin:14px 0">' + ''.join(
 f'<figure style="width:{pct:.2f}%;margin:0"><img alt="{label}" style="display:block;width:100%;max-width:100%" src="data:image/png;base64,'+b64encode((p/(name+'.png')).read_bytes()).decode()+'"><figcaption>'+label+'</figcaption></figure>' for name,label in images)+'</div>'
out="""<section id="extra40">
<h2>独立动作与两项接触复查</h2>
<p><strong>测试范围</strong>　以下小图和数字来自高模试验场。新动捕使用 E 原件的独立副本。左转、第二次坐下沿用旧版独立压力测试场，分别测量鞋底和腕掌。它们不替代游戏运行版蒙皮、FBX 回读或 Unity 实测。测试运动以世界米制矩阵另存，均为 24 fps。</p>
<h3>留出动作 · 原地换重心与转向</h3>
<p>取自 RAI Institute 与 Boston Dynamics 的 HOLD，CC BY 4.0。<code>shuffle_turn_in_place.bvh</code> 为独立于主片的录制，零基 10920–11400，约 120 Hz。先前动作库用过同文件的另一段，此次区间没有重叠。重采样为局部帧 701 至 797，共 97 帧。清除高模测试副本上的 2352 个带动作曲线的形态键，重定向身体与足部，按当前几何重新求解手部约束和离线 XPBD。没有复用主片衣物缓存，没有重做发梢动力学。</p>"""
out+=shots([('recalc_'+str(k),f'独立重算 · F{k}') for k in (701,749,797)])
out+="""<p>三帧均可见两臂贴近身体。手掌及前臂与腿、贴身内层相交为 0/97。重新计算服装后，袖箍和星扣对前襟的交线由 92 帧降至 0 帧，但白色内袖和长袖从 0 增至 84 帧。掌及前臂、阔袖、长袖对裙襟仍各有 97 帧交线，三角形相交对数的逐帧中位数分别从 1825、847、1187 降至 1466、441、927。这一口径包括内部夹层，不等于画面中可见的破口数。手套口附近接触仍需在实时资产上核查。</p>
<h3>鞋底 · 仅补偿地面法向</h3>
<p>逐帧求值两只鞋底的全部顶点，以世界 Z=0 作为地面，垂向不足时给足 IK 增加分布至相邻帧的上移量，再测最低点。未改动动作节奏、水平目标或骨盆高度。以下均为最低高度，单位毫米。</p>
<table><thead><tr><th>独立片段</th><th>左 · 修正前 → 后</th><th>右 · 修正前 → 后</th><th>低于地面 0.1 mm 的帧数 · 左 / 右</th></tr></thead><tbody>
<tr><td>HOLD · 97 帧</td><td>−4.949 → 0.085</td><td>−8.303 → 0.090</td><td>94 / 97 → 0 / 0</td></tr>
<tr><td>左转 · 82 帧</td><td>−11.570 → 0.090</td><td>−12.835 → 0.087</td><td>43 / 41 → 0 / 0</td></tr>
</tbody></table>
<p>左转修正后，满足连续两帧离地小于 3 mm、接触跨度大于 90 mm 的帧对只有左 16、右 11 对，区间内水平漂移均值各为 2.26、1.16 mm/帧。足底陷地得到改善，不能据此判断全程无脚滑。</p>
<h3>第二次坐下 · CMU 14_32</h3>
<p>独立复查 911 至 964 帧。修正只作用于处在低位、双手已靠近前腿的区间。以裙面和腿部实际表面为高度场，在持续接触阶段一起选择腕部朝向和位置，再用三角网格射线回查局部穿入。该段参与接触调试，不列为盲测。</p>"""
for k in (957,964):out+=shots([('lapbase_'+str(k),f'原复测 · F{k}'),('lap_'+str(k),f'重新贴合 · F{k}')])
out+="""<p>末十帧双手与衣片无交线，全部 54 帧双手互相、手与腿及贴身内层均无相交。表中距离为每帧手部指定区域最近顶点到衣物三角面的距离，再取末十帧的中位数。指区取食指至小指的联合最小值。只反映贴近程度，不代表所有指腹承重。</p>
<table><thead><tr><th>部位</th><th>左 · 修正前 → 后</th><th>右 · 修正前 → 后</th></tr></thead><tbody>
<tr><td>掌心区 · mm</td><td>8.57 → 3.69</td><td>18.49 → 2.71</td></tr>
<tr><td>指区 · mm</td><td>24.58 → 2.23</td><td>24.10 → 2.39</td></tr>
<tr><td>掌根或掌心与指区同时小于 5 mm</td><td>0 → 8 帧</td><td>0 → 10 帧</td></tr>
<tr><td>54 帧中腕部相邻帧最大转角</td><td>65.99° → 13.54°</td><td>4.91° → 13.30°</td></tr>
</tbody></table>
<p>修正后手掌朝下，左手翻转减轻。右腕峰值转速上升。手与前臂整体对裙片或外衣发生交线的帧数，左侧为 38 → 38，右侧为 37 → 33。下降过程仍有交叠，不能将坐稳时的贴合外推到整段动作。关节矩阵与裙面形变分别记录，运行版没有这些高模裙面，须另核对掌面距离。</p></section>"""
(p/'section.html').write_text(out.replace('手套口','袖口'),'utf8')

