from pathlib import Path
import base64,json
p=Path(__file__).resolve().parent
m=json.loads((p/'measurement.json').read_text('utf8'))
def card(key,txt):
 s=base64.b64encode((p/'Frames'/(key+'.png')).read_bytes()).decode()
 return '<figure><img loading="lazy" alt="'+txt+'" src="data:image/png;base64,'+s+'"><figcaption>'+txt+'</figcaption></figure>'
def triplet(name,rows):
 return '<h2>'+name+'</h2><div class="grid">'+''.join(card(*z) for z in rows)+'</div>'
s="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>基石少女 V42 · 中性上睑复核</title>
<style>*{box-sizing:border-box}body{background:#0d1826;color:#dee6f4;font:16px/1.7 'Microsoft YaHei',sans-serif;margin:0 auto;max-width:1360px;padding:4vw}h1{font-size:clamp(26px,4vw,46px);line-height:1.35;margin:.25em 0}h2{font-size:22px;margin:2.1em 0 .6em}b,small{color:#8be1d7}small{letter-spacing:.1em}p,figcaption{color:#c5d3e5}p{max-width:80ch}table{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse;text-align:right}td,th{border-bottom:1px solid #2e4155;padding:9px}td:first-child,th:first-child{text-align:left}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}figure{margin:0}img{width:100%;height:auto;border-radius:6px}figcaption{font-size:14px}section{overflow:auto}code{color:#aee2f2}@media(max-width:720px){.grid{display:block}figure{margin-bottom:1em}table{white-space:nowrap}}</style>
<small>KEYSTONE / V42 · 眼部几何复核</small><h1>恢复 V34 的中性上睑</h1>
<p>V42 制作母版在 F1 的面部、下颌描边和左右睫缘，与 V34 相同细分条件下逐顶点一致。轻微微笑保持原弧度。运行版的中央弓高比母版大 <b>0.113 mm</b>，主要差别来自移除睫缘细分后的采样密度。网页无需额外抬升眼线。</p>"""
rows=[('V34','V34 审定母版'),('40master','V40 旧母版'),('42master','V42 新母版')]
s+=triplet('正交正面',rows)+triplet('转向 37°',[(n+'_left',label)for n,label in rows])
s+='<p>均为 Blender 实际重开后 Cycles 渲染，正交宽 191 mm，目标高度 1.510 m，990 × 440，Standard，保留各工程原材质和布光。此处用于核对轮廓，光色差异不计入几何结果。</p>'
s+='<section><table><tr><th>F1 中性</th><th>弓高 左 / 右 · mm</th><th>眼中部净开度 · mm</th><th>虹膜露出率</th><th>内 / 外端横距中轴 · mm</th></tr>'
for n,label in rows+[('40game','V40 运行版'),('42game','V42 运行版')]:
 l=m[n]['L']['base'];r=m[n]['R']['base']
 s+=f'<tr><td>{label}</td><td>{l["sag_mm"]:.3f} / {r["sag_mm"]:.3f}</td><td>{l["aperture_mm"]:.2f}</td><td>{l["iris_pct"]:.2f}%</td><td>{l["inner"][0]:.3f} / {l["outer"][0]:.3f}</td></tr>'
s+='</table></section><p>正视投影取靛色上眼线最内、最外顶点连线，在横向中点 ±0.95 mm 内计算相对该连线的平均竖直高度。母版每眼采样 11 点，运行版 4 点。开度和露出率为左眼正交几何估值，按 0.125 mm 网格深度测试面部及睫缘，统计眼轴居中七列净开度及未被遮住的虹膜投影面积占比。排除刘海、颜色和灯光干扰。</p>'
s+=triplet('运行版形态差值重建',[('40game','V40 中性'),('42game','V42 中性'),('42game_smile','V42 微笑 0.5')])+triplet('眨眼与笑眼',[('42game_4','半闭 0.5'),('42game_8','正常闭眼'),('42game_happy','笑眼闭合')])
s+='<h2>连续控制的九档采样</h2><section><table><tr><th>眨眼</th><th>母版开度 · mm</th><th>运行版开度 · mm</th><th>母版虹膜</th><th>运行版虹膜</th></tr>'
for i in range(9):
 l=m['42master']['L'][str(i)];r=m['42game']['L'][str(i)]
 s+=f'<tr><td>{i/8:.3f}</td><td>{l["aperture_mm"]:.2f}</td><td>{r["aperture_mm"]:.2f}</td><td>{l["iris_pct"]:.2f}%</td><td>{r["iris_pct"]:.2f}%</td></tr>'
s+='''</table></section>
<p>两侧九档虹膜露出率单调下降，闭眼及笑眼全部遮住。复睁后四件网格对各自中性基准的最大顶点残差均为 0 mm。局部睫缘贴合以同机位半闭、全闭和斜侧渲染检查，不能据此排除所有极端组合的微小穿插。</p>
<h2>保留这条曲线</h2>
<p>制作母版的 <code>37 · 表情与视线</code> 现值和默认值 <code>lidRest = 0</code>。中性时 <code>26 · 自然眨眼 = 0</code>、<code>32 · V29 上睑弧与随动睫缘 = 1</code>。去除微笑驱动里的额外轻合，保留喜悦闭眼和视线联动。基于母版重新采样眼周皮肤、睫缘、下颌壳和各表情，不缩放虹膜或眼球。</p>
<p>运行版重建 Basis 与各差值，半闭矫正从真实半闭采样扣除半量眨眼，笑眼矫正扣除普通闭眼及喜悦分量。眼部相关 9 条 Fit 的差值变化不超过 0.000004 mm。GLB 的四组基础顶点已按拆点索引复核，最大单轴坐标差 0.00012 mm。此项只核对基础位置，动画与 Shader 另由浏览器实测。</p>
<p>复测入口位于 Eyes/verify42.py 和 Eyes/measure42.py，原始数值保存在 Eyes/measurement.json。仅用于本地个人研究，工程原作者署名与使用限制保持不变。</p></html>'''
(p.parent/'Review/eyes.html').write_text(s,'utf8')

