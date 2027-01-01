from seat13 import *
def card(k,n,cap,metric):
 pic='data:image/webp;base64,'+base64.b64encode((R/f'Review/{k}-d{n}.webp').read_bytes()).decode() if n else grid(k)
 return f'<div class="cell"><div class="shot q{n}"><img src="{pic}"></div><div class="txt">{cap}<b>{metric}</b></div></div>'
def row(k):
 a=d[k]['Dress']['160'];b=d[k]['0940']['160']
 return f'''<section class="{k}"><aside><strong>{k}</strong>{'对照'if k=='Z1'else'本轮'}</aside>
 {card(k,27,'白裙后幅　折角 P95',f'{a["crease95"]:.1f}°')}
 {card(k,28,'外衣后幅　折角 P95',f'{b["crease95"]:.1f}°')}
 {card(k,0,'距座面 2 mm 以内',f'{d[k]["seat"][1]:.1f} cm²')}</section>'''
page="""<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{width:1420px;height:851px;overflow:hidden;margin:0;font:18px "Microsoft YaHei UI",sans-serif;color:#163044;background:#edf2f6;font-variant-numeric:tabular-nums}
header{display:flex;align-items:center;background:#132e41;color:white;padding:0 35px;height:96px}header b{font-size:29px;letter-spacing:.04em}header span{margin-left:24px;color:#9bd8cd;border-left:1px solid #6c929f;padding-left:24px;font-size:23px}header i{margin-left:auto;font:600 19px "Microsoft YaHei UI";color:#b8ded8}
section{margin:18px 30px 0;display:grid;height:317px;grid-template-columns:100px 1fr 1fr 1fr;gap:13px}
.cell,aside{background:white;overflow:hidden;border-radius:14px;border:1px solid #d2dce4}
aside{display:flex;align-items:center;justify-content:center;flex-direction:column;gap:8px;color:#5d7383}
aside strong{font:bold 31px "Consolas";color:#354e64}
.shot{overflow:hidden;height:259px;position:relative;background:linear-gradient(140deg,#f9fafc,#e1e9f1)}
.shot img{position:absolute;width:100%}.q27 img{width:119%;top:-100px;left:-9%}.q28 img{width:110%;top:-57px;left:-2%}.q0{background:#f3f6f9}.q0 img{top:-11px;width:110%;left:-5%}
.txt{padding:0 17px;display:flex;align-items:center;height:56px;font-size:19px;font-weight:600}.txt b{margin-left:auto;font-size:24px}
.A1 aside{background:#0c7065;color:#ddfaf1}.A1 aside strong{color:white}.A1 .txt{color:#116356;background:#e2f3ef}
footer{display:flex;align-items:center;height:78px;margin:0 33px;color:#4b6276;font-size:17px}footer span{margin-left:auto;display:flex;align-items:center;gap:9px}em{display:inline-block;height:14px;width:22px;border-radius:3px;margin-left:12px}
</style><header><b>基石少女　V53.13</b><span>裙摆后幅与座面间距</span><i>F160　坐稳　/　同帧对照</i></header>"""+row('Z1')+row('A1')+"""<footer>折角取后幅相邻面夹角的第 95 百分位。右图为双层裙摆俯视投影，上方为后。<span>距座面<em style="background:#0d4f51"></em>≤ 1<em style="background:#19887b"></em>1–2<em style="background:#69baac"></em>2–3<em style="background:#a7cfd2"></em>3–5<em style="background:#c8d8e4"></em>5–10 mm</span></footer>"""
(R/'Temp/poster.html').write_text(page,'utf8')

