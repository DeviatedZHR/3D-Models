from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
d=json.loads((root/'Audit/side16.json').read_text('utf8'))
html="""<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}html,body{width:1400px;margin:0;background:#eef3f6;font-family:"Segoe UI","Microsoft YaHei";font-size:30px;color:#193649}
header{height:144px;background:#142f44;color:white;padding:5px 40px 0;display:flex;align-items:center;justify-content:space-between}header b{font-size:56px} header span{font-size:31px;color:#c8e9ea}
main{padding:24px 32px}section{display:grid;grid-template-columns:1fr 1fr;gap:16px}
h2{margin:0;font-size:33px;padding:12px 25px;background:#fff;border-radius:18px 18px 0 0;display:flex;justify-content:space-between}
h2:nth-child(2){background:#dcf0eb;color:#166959}
article{position:relative;overflow:hidden;border-radius:0 0 18px 18px;height:490px;background:linear-gradient(135deg,#fff 0%,#e0e8ef 100%)}
article img{width:100%;display:block}
article span{position:absolute;bottom:10px;left:12px;padding:5px 15px;border-radius:10px;font-weight:600;font-size:28px;background:#ffffffd6;color:#263e53}
section.pics{row-gap:20px}
article:nth-child(n+3){border-radius:18px}
aside{background:white;border-radius:18px;padding:20px 28px;margin-top:20px}
aside div{display:flex;justify-content:space-between;align-items:center}
aside div b{font-size:36px}
aside div span{color:#50697a;font-size:27px}
aside p{font-size:28px;color:#425c70;margin:12px 0 0;line-height:1.5}
aside footer{border-top:2px solid #e3ebef;padding-top:12px;color:#284b60;font-size:29px;line-height:1.6}
svg{display:block;width:100%;height:308px}
</style><header><b>02　外衣后背与腰线</b><span>基石少女　/　F171 站立灰模</span></header>
<main><section><h2>V53.15　C1<span>对照</span></h2><h2>V53.16　D1<span>本轮</span></h2></section><section class="pics">"""
for key,name in [('whole','180°　背面'),('waist','180°　腰线放大'),('oblique','154°　斜后方')]:
 for tag in ('C1','D1'):
  html+=f'<article><img src="side{tag}_{key}.webp"><span>{name}</span></article>'
html+='''</section><aside><div><b>两侧外凸均减小，仍有局部起伏</b><span>固定 Y = 0 mm　/　正背视图左右</span></div><p>按高度逐毫米取外衣剖线，计算相对 Z 1170–1205 mm 两端连线的向外偏移。</p>
<svg viewBox="0 0 1280 308"><g font-size="26" fill="#415f73">'''
for shift,name in [(0,'画面左侧'),(646,'画面右侧')]:
 i=shift//646
 html+=f'<g transform="translate({shift},0)"><text x="4" y="43" font-size="29" font-weight="600">{name}</text>'
 for tag,col,x in [('C1','#99602a',183),('D1','#12796b',420)]:
  peak=d[tag]['0']['peak'][i]
  html+=f'<text x="{x}" y="43" font-size="31" fill="{col}" font-weight="700">{tag}  {peak:.2f} mm</text>'
 for m in [0,6,12]:
  y=216-10*m
  html+=f'<path d="M63 {y}H609" stroke="#cfdae2" stroke-width="2"/><text x="50" y="{y+9}" text-anchor="end">{m}</text>'
 html+='<text x="63" y="290">Z 1170</text><text x="609" y="290" text-anchor="end">1205 mm</text>'
 for tag,col in [('C1','#99602a'),('D1','#12796b')]:
  a=[p[i] for p in d[tag]['0']['profile'][40:76]]
  pts=' '.join(f'{63+546*j/35:.2f},{216-10*(p-a[0]-j*(a[-1]-a[0])/35):.2f}'for j,p in enumerate(a))
  html+=f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="6" stroke-linejoin="round"/>'
 html+='</g>'
html+='''</g></svg><footer>5 个纵剖面两侧的外凸峰值都下降。仅 Y = 10 mm 处相邻线段转角的第 95 百分位略增，<br>左侧 16.69° → 17.67°，右侧 12.17° → 12.39°（统计高度 Z 1130–1220 mm）。</footer></aside></main>'''
(root/'Temp/side16phone.html').write_text(html,'utf8')
