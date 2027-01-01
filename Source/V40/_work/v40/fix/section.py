"""Offline validation section. The illustrations are unretouched 634x552 Cycles renders."""
from pathlib import Path
import base64,json,numpy as np,hashlib
p=Path(__file__).resolve().parent
def get(k):return json.loads((p/(k+'.json')).read_text('utf8'))
f=get('summary');assert f['frames']==576
a,b=get('checkE'),get('checkF')
assert a['digest']==b['digest'] and len(b['frames'])==14
def fmt(x):return f'{x:,}'
def table(head,rows):
 return '<div class="fxscroll"><table><thead><tr>'+''.join('<th>'+a+'</th>'for a in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{n}</td>'for n in r)+'</tr>'for r in rows)+'</tbody></table></div>'
def pic(t,d):return 'data:image/png;base64,'+base64.b64encode((p/'detail'/d/f'{t:04d}X.png').read_bytes()).decode('ascii')
def pair(t):return '<div class="fxpair">'+''.join(f'<div><b>{n}</b><img alt="F{t} {n}" src="{pic(t,d)}" loading="lazy"></div>'for n,d in [('V39.6 E','Entry'),('V40 制作母版','Prep')])+'</div>'
stats=f['stats'];full=stats['all'];walk=stats['walk']
text=['''<section id="fix40" class="fix40">
<style>
.fix40{margin:24px auto;color:#e0eaf7;background:#111e2f;padding:clamp(14px,2vw,30px);font:15px/1.7 "Microsoft YaHei UI",system-ui,sans-serif;font-variant-numeric:tabular-nums;border-radius:13px;max-width:1200px}
.fix40 .fxscroll{width:100%;overflow:auto;margin:14px auto 18px}
.fix40 table{font-size:14px;width:100%;border-collapse:collapse;white-space:nowrap;text-align:right}
.fix40 th,.fix40 td{color:#dae6f4;background:#111e2f;border:none;padding:7px 12px;border-bottom:1px solid #304057;text-align:right}
.fix40 th{background:#1e324b;color:#bad0e4;text-align:right}
.fix40 td:first-child,.fix40 th:first-child{text-align:left}
.fix40 h2,.fix40 h3{color:#f2f5fd;line-height:1.55;margin:8px 0}
.fix40 h3{font-size:19px;margin-top:20px}
.fix40 p{color:#bdcde1;line-height:1.76;margin:8px 0}
.fix40 em{color:#7fdccc;font-size:inherit;font-style:normal;font-weight:bold;display:inline}
.fix40 .fxmeta{font:600 13px/1.5 system-ui;color:#7fdccc;letter-spacing:1px}
.fix40 summary,.fix40 b{color:#f4d49c;cursor:pointer}
.fix40 details{padding:10px 0;border-bottom:1px solid #33465f}
.fix40 .fxpair{display:grid;grid-template-columns:1fr 1fr;gap:5px;text-align:center;margin-top:12px}
.fix40 .fxpair div{background:#2b3c50;}
.fix40 .fxpair b{display:block;cursor:auto;background:#1b2a3d;padding:6px 0}
.fix40 .fxpair div:last-child b{color:#79dfcb}
.fix40 .fxpair img{max-height:initial;width:100%;height:auto;display:block;margin:auto;object-fit:contain}
</style>
<div class="fxmeta">MASTER　 /　701–1276　 ·　24 fps</div>
<h2>接触专项　衣片如何给手让出空间</h2>
<p>这里比较 V39.6 最终 E 和 V40 制作母版。游戏运行版与 FBX 的误差另行考察。两次从磁盘重开工程，保持 PMX 材质和同一段动作。两腕、两肘、脊柱、颈部和双脚 IK 共 8 个点的位移差在 0.0001 mm 记录精度下为零。手臂与腿、贴身层及袜子均未检测到交线。</p>
<p><em>行走时左手与裙襟发生交线的帧数从 112 降至 36，右手从 38 降至 1。</em>长袖与腰侧仍经常贴靠，起身时胸前衣片仍会切到手掌。下面的图可展开，左右保持同一相机、灯光和帧号。</p>''']
for t,title,caption in [
 (1065,'前裙与左手','左手无名指和小指附近的前裙向内回落。双手对三件主衣片的交线从 929 对减至 0。前裙中央仍能看见折角。'),
 (915,'落座初段','前襟不再完全吞没侧后方手掌。三件主衣片仍有 405 对交线，计入下摆衬条后为 470 对。'),
 (928,'屈髋落座','右手与三件主衣片的交线消失，左手还剩 136 对。注意贴近座沿的衣料折叠。'),
 (1058,'起身前倾','这里的主要干涉来自胸前开襟、挂颈内裙与双手。右手相关交线 542 → 210 对，左手 963 → 728 对。胸前压缩幅度有限，仍需调整。'),
 (1085,'右手从腿侧释放','两组都保持右手不穿腿。新版阔袖与腰侧已分离，长袖尚有交叠。远侧深色裙片在这一镜头挡住部分手掌。'),
 (1130,'行走中段','三件主衣片与双手无交线，计入铆钉和衬条仍有 155 对。后者单独保留刚性连接，不能用主衣片的结果代替。'),
 (1225,'摆臂靠近侧裙','高频相交集中于左侧深色拼接边和下摆，需继续区分衬条与金属件。')]:
 text.append('<details'+(' open'if t==1065 else '')+f'><summary>F{t}　{title}</summary>'+pair(t)+f'<p>{caption}</p></details>')
text+=['''<h3>全片与行走分段</h3>
<p>下表两版使用同一分区。主衣片包含钴蓝开襟、挂颈内裙、深色侧裙。手部近似区按每帧腕骨局部 Y 轴向前 15 mm 筛选三角面中心。整手臂统计还包含手腕后方的前臂网格。帧数按组取并集，交线对数为两侧相交三角面的配对数量。左右按角色自身方向。</p>''']
rows=[]
for k,label in [('tipsL','左手近似区 × 主衣片'),('tipsR','右手近似区 × 主衣片'),('hands','手及前臂 × 主衣片'),('cuffs','阔袖 × 主衣片'),('sleeves','长袖 × 主衣片'),('white','白色内袖 × 主衣片'),('trim','手臂及衣袖 × 下摆衬条与铆钉'),('neck','手臂及衣袖 × 领巾和蓝缎'),('inner','白色内袖 × 长袖'),('hand_skin','手及前臂 × 腿和贴身层'),('skirt_skin','主衣片及衬条 × 腿和贴身层'),('chair','腿、裙、衬条 × 座垫')]:
 row=[label]
 for h in [full,walk]:
  row.extend(' → '.join(fmt(v[i])for v in h[k])for i in [0,1])
 rows.append(row)
text.append(table(['对象','576 帧命中','全片交线对数','行走 155 帧命中','行走交线对数'],rows))
text.append('''<p>行走取 F1092–1246。起身衔接 F1079–1088，双手对主衣片从 10 帧、17,364 对降到 5 帧、200 对。阔袖从 10 帧、4,513 对降至 0。长袖从 7,049 对降到 1,429 对，仍有 10 帧发生接触。</p>
<h3>图像风险与内部交线分开检查</h3>
<p>从同一批 14 个关键时刻选取三组衣袖和手部，测量交线段中点朝正面、侧面、斜侧三方向的遮挡。每格为三方向外露交线长度均值，单位 mm。手部在这张表中包含铆钉与衬条的交线。方向采样只帮助定位缺陷，不能替代完整画面的检视。</p>''')
rr=[]
for t in b['frames']:
 rec=['F'+t]
 for k in ['handCloth','cuff','long','metal']:
  rec.append(' → '.join('%.1f'%np.mean(z['frames'][t]['visible'].get(k,[0.,0.,0.]))for z in [a,b]))
 rr.append(rec)
rr.append(['样本均值']+[' → '.join('%.2f'%np.mean([v['visible'].get(k,[0]*3)for v in z['frames'].values()])for z in [a,b])for k in ['handCloth','cuff','long','metal']])
text.append(table(['关键帧','手及前臂','阔袖','长袖','金属组'],rr))
text.append('''<h3>适用范围与剩余代价</h3>
<p>基于 E 的姿态，先在骨盆局部空间建立手、袖、腿的方向深度范围，再按布料分区与支撑面计算可压缩余量。碰到腿面时只回退压力点附近的顶点，对相邻帧做缓入缓出。袖筒压缩沿前臂横截面分配。原始 31 件 PMX 的拓扑、UV、材质分区、内嵌图像和署名哈希与 E 相符。</p>
<p>12 个对象新增 831 个“40 · 压力”离线增量键，F1 不加载。这批键记录现有动作的局部解，不能直接视为游戏实时物理。侧裙在个别时刻的局部压缩接近 84 mm。高幅值集中在裙侧少数点，可能产生明显内折。下摆包含三条长衬条和两个铆钉，当前均按连通区整件位移，行走时衬条接触对数上升。金属组外露线样本均值略增，内外袖和领巾也存在回退。整数帧测量不能捕获子帧穿越或完全包裹。</p></section>''')
(p/'section.html').write_text(''.join(text),'utf8')
