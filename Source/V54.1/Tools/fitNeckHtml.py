from pathlib import Path
import json
T=Path('Temp');d=json.loads(Path('Audit/fitNeck.json').read_text(encoding='utf8'))
pages=[('neck','领口内侧','方位 39°　俯角 40°'),('look','翻领的折面与高光','方位 58°　俯角 43°'),('front','正面开口与胸扣','方位 0°　俯角 16°')]
s="""<!DOCTYPE html><html lang=zh-CN><meta charset=utf-8><title>V54.1　翻领复核</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f9;color:#172d43;font:32px/1.35 'Microsoft YaHei',sans-serif;font-variant-numeric:tabular-nums}main{width:1440px}
header{background:#182e46;color:white;padding:38px 48px;height:180px}
.h{display:flex;align-items:center;justify-content:space-between}.key{font:700 28px 'Segoe UI';letter-spacing:2px;color:#aadad3}
h1{margin:9px 0 0;font-size:52px;letter-spacing:.5px}.meta{font-size:30px;color:#c3d0dc}
article{margin:0 36px}.row,.cols{display:grid;grid-template-columns:1fr 1fr;gap:12px}.cols{padding:20px 0 0;height:98px}
.cols div{padding:0 26px;background:#dfe6ef;display:flex;justify-content:space-between;align-items:center;border-radius:14px;color:#465975;font-weight:700;font-size:36px}
.cols div+div{color:#085c57;background:#cfeee8}.cols code{font:600 28px Consolas;color:inherit}
.bar{height:80px;display:flex;align-items:center;justify-content:space-between}.bar b{font-size:36px}.bar span{font-size:30px;color:#4a6178}.ix{font:700 33px 'Segoe UI';color:#0b7772;padding-right:20px}
.cell{overflow:hidden;position:relative;background:#465668;display:flex;flex-direction:column;border-radius:16px;gap:4px}
.view{height:474px;overflow:hidden;position:relative}.view+div{height:346px}.view img{width:100%;height:100%;display:block;object-fit:cover;object-position:50% 48%}
.view em{position:absolute;top:16px;left:14px;color:#fff;font:normal 700 26px/46px 'Microsoft YaHei';padding:0 18px;background:#19334adc;border-radius:9px}
section{background:#fff;padding:22px 32px 24px;margin-top:32px;border-radius:20px}h2{font-size:39px;margin:0}.metric{color:#0a6c68;font-weight:bold}
table{width:100%;border-collapse:collapse;margin:13px 0 16px}th{text-align:left;color:#53677e;font-weight:500;font-size:28px}th,td{height:59px;border-bottom:2px solid #e2eaf1}td{font-size:32px}td i{font-style:normal;font-family:'Segoe UI';font-weight:600;color:#0b7772}td span{color:#556679;font-family:'Segoe UI'}td small{font-size:30px;color:#91a3b6;padding:0 13px}
p{margin:0;font-size:30px;color:#405773;line-height:1.65}footer{font-size:27px;color:#52677b;padding:21px 40px}
</style><body><main><header><div class=h><div class=key>基石少女　/　V54.1　 B1</div><div class=meta>F171　站立　·　同机位对照</div></div><h1>翻领收拢与高光对照</h1></header><article>
<div class=cols><div>调整前<code>6d1626b7</code></div><div>本次调整<code>970a598f</code></div></div>"""
for n,(k,title,ang) in enumerate(pages,1):
 s+=f'<div class=bar><b><i class=ix>0{n}</i>{title}</b><span>{ang}</span></div><div class=row>'
 for rev in ['old','B1']:
  s+='<div class=cell>'
  for m in ['c','g']:
   fn=f'fit_{rev}_{k}_{m}.webp'
   assert (T/fn).stat().st_size>10000
   s+=f'<div class=view><img src="{fn}">'+('<em>灰模</em>' if m=='g' else '')+'</div>'
  s+='</div>'
 s+='</div>'
s+="""<section><div class=h><h2>翻领到皮肤的距离</h2><span class=metric>每排 12 点的中位数　/　mm</span></div>
<table><tr><th>姿态</th><th>内沿</th><th>第二排</th><th>第三排</th></tr>"""
for f,n in [('F171','站立'),('F037','举臂'),('F130','交臂')]:
 s+=f'<tr><td><b>{f}　{n}</b></td>'
 for a,b in zip(d['data']['previous'][f]['median'],d['data']['current'][f]['median']):s+=f'<td><span>{a:.2f}</span><small>→</small><i>{b:.2f}</i></td>'
 s+='</tr>'
s+="""</table><p>两侧开口弧长变化均不到 1%。举臂时内沿仍有松量，离肤中位数为 9.96 mm。</p>
<p>主高光线最大折角从 44.2° 降至 22.3°，一侧次线折角增至 40.7°。</p>
</section></article><footer>距离按模型表面的最近点计算。高光折角取自材质属性中心线，两侧取较大值。</footer></main></body></html>"""
(T/'fitNeckFinal.html').write_text(s,encoding='utf8')
(T/'fitNeckSmall.html').write_text('<!DOCTYPE html><style>body{margin:0}img{width:620px}</style><img src=fitNeckFinal.png>',encoding='utf8')

