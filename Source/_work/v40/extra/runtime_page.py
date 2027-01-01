"""Generate a self-contained report fragment with numeric values from the audit."""
import numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/'movement.json').read_text('utf8'));Q=d['contact'];angles=d['joints']
def line(label,func):
 return '<tr><td>'+label+'</td>'+''.join('<td>'+str(func(Q[k]))+'</td>'for k in 'EBC')+'</tr>'
def LR(a,fmt='d'):return ' / '.join(format(v,fmt)for v in a)
def count(q,i):return LR([k[1]for k in q[i]['panel_wrist15mm_frames']])
text="""<section id="runtime-verify">
<h2>动作与接触 · 三版逐帧复测</h2>
<p>按 24 fps 对 701 至 1276 帧逐帧求值。A 为原始 E，B 为运行工程，C 为在空白场景以时间偏移 0 直接导入 <code>Full.fbx</code> 的数据。此处专门保留 C 默认读入结果，用于与后面的回读校正试验区分。表中斜线按角色自身左、右排列。</p>
<table><thead><tr><th>全片及分段</th><th>A · E 母版</th><th>B · 游戏版</th><th>C · 直接读入</th></tr></thead><tbody>"""
for label,fn in [
('手掌和前臂对腿、贴身层及袜的交线帧数',lambda q:LR([sum(x)for x in q['all']['hand_leg_liner_sock_frames']])),
('两手及前臂互交帧数',lambda q:q['all']['self_frames']),
('腕前 15 mm 对裙襟 · 576 帧',lambda q:count(q,'all')),
('同上，行走 · 1092 至 1246',lambda q:count(q,'walk')),
('阔袖对裙襟 · 576 帧',lambda q:LR(q['all']['cuff_frames'])),
('同上，起身过渡 · 1079 至 1088',lambda q:LR(q['release']['cuff_frames'])),
('连肩长袖对裙襟 · 576 帧',lambda q:LR(q['all']['sleeve_frames'])),
('最低鞋底高度 · mm',lambda q:LR(q['all']['shoe_min_mm'],'.3f')),
('挥手腕高出肩峰 · mm',lambda q:format(q['wave']['L_wrist_above_shoulder_mm'],'.3f')),
('行走双腕平均横向间距 · mm',lambda q:format(q['walk']['mean_wrist_span_world_X_mm'],'.3f')),
('鞠躬 / 坐下 / 起身躯干最大倾角 · °',lambda q:LR([q[k]['trunk_deg']for k in ('bow','sit','rise')],'.2f'))]:text+=line(label,fn)
text+=f"""</tbody></table>
<p>每次检测取双侧掌臂全网格与腿、贴身层和袜的逐三角交线。手对裙襟采用腕骨正向 15 mm 外的三角形质心，裙襟包括开襟外套、白裙和深色侧裙。此判据包含隐藏夹层，不能推算破口面积、深度或可见性。三版未发现掌臂穿入腿、袜或贴身层的交线。最低鞋底仍有不到 0.1 mm 的负值。</p>
<p>以同名 14 个变形骨头端为准，A 与 B 在全片中的最大距离为 {angles['EB']['max_mm']:.4f} mm。肩峰取上臂近端。躯干倾角取脊柱基部至颈部连线与世界竖直轴的夹角。腕距取世界 X 分量绝对差。挥手、鞠躬、坐下和起身的测量区间依次为 719–784、813–883、900–958、1029–1075。</p>
<h3>仍需检查的部位</h3>
<ul><li>915 帧双手，928 帧左手，1058 帧双手，1065 帧左手与衣片仍存在几何交线。运行版手部网格精度有变化，不能直接用三角形交叉对数降幅表示穿透改善比例。</li>
<li>1079 至 1088 帧阔袖对裙襟交线已消除，连肩长袖一侧或两侧仍有交线。1192 帧右侧阔袖与长袖仍与衣片相交。</li></ul>"""
raw=d['BC_vertex'];fixed=d['disconnect']
text+=f"""<h3>独立检查 FBX 回读</h3>
<p>以 B 的 {raw['vertices']:,} 个顶点和 C 同索引顶点进行 576 帧世界坐标对比。直接回读时，平均位置差 {raw['mean_mm']:.5f} mm，{raw['over_1mm']} 帧有顶点偏差大于 1 mm。F725 左手约 3.245 mm，F1112 左鞋最大 {raw['peak_mm']:.3f} mm。</p>
<p>在新的空白场景重复导入同一 FBX，保持骨父子关系、变换曲线及网格不变，仅解除 Blender 导入器自动添加的 24 个头尾连接标记 <code>use_connect</code>。复测平均差 {fixed['mean_mm']:.6f} mm，峰值 {fixed['peak_mm']:.5f} mm，超过 1 mm 的帧数为 {fixed['over_1mm']}。该试验限定于 Blender 5.3.1 的 FBX 回读。</p>
<h3>留出录制进入运行骨架</h3>
<p>在 B 的 1301 至 1397 帧检查 HOLD 转向。97 帧相对于高模试验场的 14 个同名骨点位置最大差 {angles['H']['max_mm']:.5f} mm。手对腿、贴身层、袜及左右手互交均为零，左右鞋底最低 {LR(Q['H']['all']['shoe_min_mm'],'.3f')} mm。运行版这一段未播放主片衣物形态键。左右腕前 15 mm 的手区、阔袖、长袖各自对裙襟仍有 97 帧交线。身体迁移得到验证，衣物在新动作上的接触依然是限制项。</p>
</section>"""
(p/'runtime.html').write_text(text,encoding='utf8')
