from pathlib import Path
from base64 import b64encode
import json
p=Path(__file__).resolve().parent
def b(n):return b64encode((p/n).read_bytes()).decode('ascii')
def read(n):return json.loads((p/(n+'.json')).read_text('utf8'))
a=read('measures')['all']
shots={f.stem:b(f)for f in sorted((p/'boards').glob('*.jpg'))}
assert len(shots)==48
audit=read("framecheck");speed=read('speed')
assert len(audit['samples'])==576 and len(speed[1]['deltas'])==576
def rows():
 for n,c in [('leg','手和前臂 × 双腿'),('inner','手和前臂 × 贴身内层'),('palm','左手臂 × 右手臂'),('bodySleeve','下肢与内搭 × 衣袖'),('handCloth','手和前臂 × 裙襟'),('cuff','阔袖 × 裙襟'),('long','长袖 × 裙襟'),('neck','领巾蓝缎 × 手袖'),('liner','白内袖 × 长袖'),('tie','蓝缎 × 前襟内裙'),('metal','装饰物 × 手袖或衣片'),('legCloth','下肢与内搭 × 裙襟'),('stool','下肢和裙襟 × 座垫')]:
  d,e=[a[t][n] for t in 'DE']
  v=n not in ('leg','inner','stool')
  yield '<tr><td>'+c+'</td>'+''.join('<td class="'+('warn' if e[i]>d[i] else '')+'">'+(f'{d[i]:,} → {e[i]:,}' if i!=2 else f'{d[i]:.1f} → {e[i]:.1f}')+'</td>' if v or i<2 else '<td>—</td>' for i in range(4))+'</tr>'
q='''<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>基石少女 · 分层接触复核 | 39.6</title>
<style>
*{box-sizing:border-box}body{background:#0c1522;color:#e6eff9;font:16px/1.72 system-ui,"Microsoft Yahei",sans-serif;margin:0;font-variant-numeric:tabular-nums}main{max-width:1100px;margin:auto;padding:26px 22px 70px}header,nav,section{border-bottom:1px solid #324359;padding:23px 0}nav{padding:10px 0;display:flex;gap:20px;flex-wrap:wrap}a{color:#98bdde;text-decoration:none}h1{font-size:clamp(26px,4vw,45px);margin:7px 0;letter-spacing:1px}h2{font-size:24px;margin:0 0 10px}b,small,em{color:#7de3d0}small{letter-spacing:2px}em{font-style:normal;font-size:24px;display:block}strong,.warn{color:#f2c589}p{color:#bdccdc;margin:10px 0}.row{display:flex;gap:9px;flex-wrap:wrap;margin:12px 0;align-items:center}.panel{flex:1;min-width:190px;background:#182739;padding:12px 18px;border-top:2px solid #6edbca}.scroll{overflow-x:auto}table{width:100%;white-space:nowrap;border-collapse:collapse;font-size:15px}td,th{text-align:right;padding:8px 11px;border-bottom:1px solid #2a3a4d}td:first-child,th:first-child{text-align:left}th{background:#19293b;color:#a8bdd1}video,img,canvas{display:block;max-width:100%;margin:auto}video{max-height:80vh;background:#101725}button,select{background:#1a2b40;color:#dfedf9;font:inherit;padding:4px 12px;border:1px solid #3c526b;border-radius:6px;cursor:pointer}button:hover,button.on{border-color:#77e3d3;color:#8ef1dd}input{accent-color:#64d7c6;flex:1;min-width:130px}canvas{width:100%;height:105px;cursor:pointer}#readout{font:15px/1.8 system-ui;color:#b9ccd9}.split{display:grid;grid-template-columns:1fr 1fr;background:#2c3d54;text-align:center;color:#9ad5de}.split img{width:100%}#proof{max-height:78vh;cursor:zoom-in}#proof.big{max-height:none;cursor:zoom-out}footer{color:#93a8be;font-size:14px;margin-top:27px}
</style><main><header><small>KEYSTONE　/　MOTION LAB　　　39.5 D　→　39.6 E</small>
<h1>基石少女 · 手部接触与衣料形变</h1>
<p>主片连续 576 帧。右手穿腿已消除，坐稳时双手靠近裙面。<strong>第二组坐下的手掌仍悬空，外层长袖和裙襟仍频繁相交。本轮保留为复核版。</strong></p>
<div class=row><div class=panel>手臂穿腿或贴身层<em>37 → 0 帧</em></div><div class=panel>挥手左腕峰值<em>1,745.74 mm</em>两版一致</div><div class=panel>三视角外露交线均长<em>168.6 → 95.8 mm</em>手袖与裙襟，下降 43.2%</div></div></header>
<nav><a href=#movie>连续动作</a><a href=#detail>四视图</a><a href=#scan>接触剖查</a><a href=#metrics>分层统计</a><a href=#test>动作泛化</a><a href=#method>方法与限制</a></nav>
<section id=movie><h2>01　同机位连续对照</h2><p>左侧为 V39.5 最终 D，右侧为 V39.6。两侧同步沿用 D 版的分段镜头、跟随锚点、材质和光照。24 fps，24 秒，无音频。点击曲线或拖动滑条可定位到任意一帧。</p>
<video controls muted playsinline id=v preload=metadata src="data:video/mp4;base64,@film"></video>
<div class=row><button onclick="step(-1)">−1 帧</button><b id=frame></b><button onclick="step(1)">+1 帧</button><input id=bar type=range min=701 max=1276 step=1 value=701><select id=rate><option value=1>原速</option><option value=0.5>半速</option><option value=0.25>四分之一速</option></select></div>
<div class=row id=chap></div><div class=row><select id=measure><option>手臂与腿或内层交线对数</option><option>阔袖与裙襟交线对数</option><option>手臂与裙襟交线对数</option><option selected>三视角外露交线均长 / mm</option><option>前倾角 / °</option><option>双腕较 D 最大偏移 / mm</option></select><strong>● 39.5</strong>　<b>● 39.6</b></div>
<canvas id=chart width=1040 height=109></canvas><div id=readout></div></section>
<section id=detail><h2>02　十二个时刻，四组镜头</h2><div class=row id=points></div><div class=row id=angles></div><img id=proof alt="双栏 Cycles 实渲"><p id=focus></p><button id=jump>查看这一帧的连续动作</button>　点击图片切换原尺寸。</section>
<section id=scan><h2>03　检查被衣片挡住的接触</h2><p>技术视图只显示求值后的手臂、双腿与贴身安全层。橙色为与腿或内层相交的手部三角面，颜色可能被前方网格遮挡。两侧共用 D 版的观察中心。完整衣装保留在上方实渲中。</p>
<div class=split><span>V39.5</span><span>V39.6</span></div><video id=sc controls muted playsinline src="data:video/mp4;base64,@layers"></video><div class=row><button onclick="scan(0)">左手 · F895–930</button><button onclick="scan(36)">右手 · F1055–1090</button><button onclick="scan(60)">右手 · F1079</button><b id=sf></b><select id=sr><option value=1>原速</option><option value=0.5>半速</option><option value=0.25>四分之一速</option></select></div>
<p>手和前臂与腿或内层交线，落座段 13 → 0 帧，起身段 13 → 0 帧，行走段 11 → 0 帧。F1079–1088 右手从连续 10 帧相交到零帧。D 在 F1082 的邻域法线投影深度估计为 21.29 mm。新版这十帧右手臂顶点到腿面的逐帧最近距离为 4.14–20.20 mm，到贴身内层为 18.20–26.80 mm。采样最近距是面间距的上界，另用完整三角面交线复核。</p>
<p>坐稳 F965–1021，左右掌根和小指指腹各 57/57 帧贴近衣面。近接要求该区至少 3% 顶点距衣面小于 5 mm，且该区没有交线。食指、中指并未同时承托。F1058 右掌和 F1065 左手无名指、小指仍切到外层布面。贴近不等于测得支撑力。</p></section>
<section id=metrics><h2>04　几何交线与画面风险</h2><p>每格为 D → E。交线按真实变形网格的三角面检测。最后两列指标仅供筛选视觉风险，分别为三方向外露交线的帧均长和任一方向超过 12 mm 的帧数。未测的方向指标以横线标出。</p><div class=scroll><table><tr><th>检测对象</th><th>命中帧</th><th>三角面对数</th><th>外露 mm</th><th>风险帧</th></tr>@rows</table></div>
<p>手、长袖和阔袖与裙襟合计命中仍为 565 → 565 帧，外露风险为 524 → 504 帧。长度下降主要来自单次交线缩短，长袖问题仍然高频。F788–1094 深色侧裙与手臂交线帧数 92 → 82，但三角面对数 28,387 → 41,046，局部更集中。内袖和蓝缎有小幅回退。</p>
<p>风险估计用交线片段中点做局部深度射线检测，方向为正、侧、斜侧。局部遮挡集不含完整发束等物件。接触线含贴合、压缩和安装重叠，未逐像素认定画面破损。统计不含完全包裹和整数帧之间的瞬时穿越。</p>
<p>另查 12 组局部图。F1079、1082、1085 三组旧版右手在腿侧出现明显截断或缺指，新版三组均恢复可见。F1065 前裙从平直的横片改为下折，仍有折角。F844 鞠躬时蓝白领巾仍挡住部分手指。F915、928 的手与前襟及 F1058、1065 的掌指与衣料共四处列为需要优先复看的时刻。画面遮挡本身不作为穿透计数。</p><h2>动作幅度与代价</h2><div class=scroll><table><tr><th>测量量</th><th>39.5 D</th><th>39.6 E</th></tr>
<tr><td>挥手腕部最高点 / mm</td><td>1745.74</td><td>1745.74</td></tr><tr><td>落座 / 起身最大前倾</td><td>51.82° / 41.90°</td><td>51.82° / 41.90°</td></tr><tr><td>走路双腕平均横距 / cm</td><td>38.59</td><td>40.11</td></tr><tr><td>左肩较初转 B 最大下压 / mm</td><td>46.71</td><td>34.73</td></tr><tr><td>肩缝单边最大增长 / mm</td><td>21.20</td><td>9.91</td></tr><tr><td>左长袖单边最大增长 / mm</td><td>32.01</td><td>26.64</td></tr><tr><td>左肘位置二阶差分峰值 / mm·帧⁻²</td><td>34.01</td><td class=warn>37.46</td></tr></table></div>
<p>肩部专项 F720–776 共 57 帧，168 组缝边配对最大间隙为 0 mm。左肩章最大形状偏差约 0.0014 mm。全片膝腿动作输入保持，双脚 IK 及躯干参考点与 D 位移差为零。双腕平均位置变化 6.65 mm，P95 为 23.80 mm，峰值 33.38 mm。手肘峰值变化 39.88 mm。保留原始动捕时序，未全局外展双臂。F1115–1127 右边界裁到留在身后的凳子，未裁到角色。</p></section>
@extra
</main><script>
@js
</script></html>'''
q=q.replace('@extra',(p/'supp.html').read_text('utf8')).replace('@js',(p/'motion.js').read_text('utf8')).replace('@rows',''.join(rows())).replace('@shots',json.dumps(shots)).replace('@trace',(p/'trace.json').read_text()).replace('@layers',b('layers.mp4')).replace('@film',b('main.mp4'))
for i in (p/'held').glob('[DE]_*.png'):q=q.replace('@'+i.name,b('held/'+i.name))
assert 'base64,@' not in q
(p/'index.html').write_text(q,'utf8')
