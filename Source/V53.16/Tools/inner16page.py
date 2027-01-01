from pathlib import Path
import json,base64
R=Path(__file__).resolve().parents[1];T=R/'Temp'
d=json.loads((R/'Audit/inner16.json').read_text())
css="""*{box-sizing:border-box}
body{margin:0;background:#ecf2f6;color:#14314a;font:27px/1.48 'Microsoft YaHei UI',sans-serif;font-variant-numeric:tabular-nums}
header{display:flex;justify-content:space-between;align-items:center;padding:26px 43px;background:#122e44;color:#ffffff}
header b{font-size:29px;color:#a5ddd4}header h1{font-size:45px;margin:0}small{font-size:22px;color:#98d7cc;font-weight:600;letter-spacing:.06em}
main{padding:22px 33px 0}
.row{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.labels b{background:#fafbfe;border-radius:13px;display:block;padding:17px;text-align:center;font-size:29px;color:#435a70}
.labels b:last-child{background:#d0eee7;color:#116454}
article{background:white;border-radius:15px;margin-top:18px;overflow:hidden}
h2{display:flex;align-items:center;justify-content:space-between;margin:0;font-size:29px;padding:13px 23px}h2 span{color:#44627a;font-size:25px;font-weight:500}
figure{margin:0}img{display:block;width:100%;background:radial-gradient(#fff,#e4ebf4)}
figcaption{text-align:center;color:#546e81;font-size:25px;padding:12px 0}
figcaption b{font-size:28px;color:#283f53}figure:last-child figcaption b{color:#0d6960}
aside{margin-top:18px;padding:17px 24px 18px;border-radius:13px;background:white;border-left:7px solid #21756d;font-size:26px;color:#385567}
aside b{color:#0d665e}aside p{margin:7px 0 0}
footer{font-size:23px;color:#556d80;margin:16px 2px}"""
body="""<header><div><small>基石少女　　/　　V53.16　　裁片与连续性复核</small><h1>内搭前后袖窿</h1></div><b>01</b></header>
<main><div class="row labels"><b>V53.15　/　C1　对照</b><b>V53.16　/　D1　候选</b></div>"""
for i,(name,frame,label)in enumerate([('front','F171　正面','前片沿肩线扩展'),('back','F171　背面','后片从领侧延伸到腋下'),('raise','F037　斜后','举臂时的衣缘转折')]):
 body+=f'<article><h2>{label}<span>{frame}</span></h2><div class="row">'
 for tag in ('C1','D1'):
  x=d[tag]
  if i<2:
   cap='Z = 1370 mm　半宽　<b>%.2f mm</b>'%x['half']['1370'][i]
  else:
   q=x['angle'][37];cap='折角 P95　<b>%.2f°</b>　大于 25°　<b>%d 处</b>'%(q['p95'],q['over25'])
  img=base64.b64encode((T/f'inner16-{tag}-{name}.webp').read_bytes()).decode()
  body+=f'<figure><img src="data:image/webp;base64,{img}" alt="{tag} {label}"><figcaption>{cap}</figcaption></figure>'
 body+='</div></article>'
body+='<aside><b>贴合复核</b>　站姿衣身距皮肤 1 mm 内的面积占比 %.2f%% → %.2f%%。172 帧三圈衣缘最大间距 %.4f → %.4f mm。<p>站姿袖窿超过 25° 的折角从 6 处降至 0 处。举臂仍有 1 处，最大 %.2f°。</p></aside>'%(d['C1']['areaWithin1'],d['D1']['areaWithin1'],d['C1']['rimMax'],d['D1']['rimMax'],d['D1']['angle'][37]['peak'])
body+='<footer>半宽取左右衣缘到人体中线的平均横向距离。两列使用同一正交机位，均为独立内搭视图。</footer></main>'
(T/'inner16page.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>'+css+'</style>'+body+'</html>','utf8')

