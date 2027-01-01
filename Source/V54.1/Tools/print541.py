import markdown
from pathlib import Path
root=Path(__file__).resolve().parents[1]
style="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>基石少女 V54.1 — 正式回读与验收</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#233d51;font:19px/1.53 'Microsoft YaHei UI',sans-serif;letter-spacing:.02em;font-variant-numeric:tabular-nums}
@page{size:790px 1170px;margin:0}section{width:790px;height:1169px;break-after:page;position:relative;padding:0 46px;overflow:visible}
section:last-child{break-after:auto}
header{background:#13334a;color:#cff1e8;margin:0 -46px 24px;padding:24px 46px 22px;font-size:20px;font-weight:600}
header span{float:right;letter-spacing:.05em;color:white}
h1{font-size:36px;margin:10px 0 18px;line-height:1.3;color:#10293e}
h2{font-size:24px;line-height:1.4;margin:20px 0 7px;color:#145751}
p{margin:12px 0}
b,strong{color:#0b6a62}
table{border-collapse:collapse;width:100%;font-size:18.5px;margin:16px 0 17px}
th,td{text-align:right;padding:10px 11px;border-bottom:1px solid #d8e2e9}
th{background:#ecf2f6}td:last-child{background:#eaf6f1;color:#126556;font-weight:600}
th:first-child,td:first-child{text-align:left}
footer{position:absolute;bottom:23px;width:698px;display:flex;justify-content:space-between;border-top:2px solid #b6d2d2;padding-top:13px;font-size:16px;color:#466779}
section.img{padding:0;background:#edf2f5;display:flex;align-items:center}
img{width:790px;height:1168px;object-fit:contain}
section.t0{font-size:17.7px;line-height:1.46} .t0 h2{margin-top:16px} .t0 td,.t0 th{padding:8px 11px}section.t1{font-size:17.7px;line-height:1.46} .t1 td,.t1 th{padding:8px 11px}
section.t2{font-size:17.9px}
section.t3{font-size:18px}
section.t5{font-size:17.8px;line-height:1.47}section.t4{font-size:16.9px;line-height:1.45}
.t4 strong{color:#a13f27}
</style>"""
buf=style
for i,txt in enumerate((root/'复核说明.md').read_text('utf8').split('\n---\n'),1):
 h=markdown.markdown(txt.strip(),extensions=['tables'])
 buf+=f'<section class="t{i-1}"><header>基石少女　 /　 V54.1　 ·　 正式工程回读<span>0{i}　 /　 06</span></header>{h}<footer><span>2026.12.30　　A1 对照　 /　 B1 候选</span><span>领口、侧胸与服装复核</span></footer></section>'
for img in [root/'Delivery'/n for n in ['领口贴合与保形.png','侧胸修形与横剖面.png','后帽接缝与戒指定位.png','戒指横剖面.png','外翻袖口与腿部修正.png','大腿局部斜光复核.png']]+sorted((root/'Delivery').glob('0*.png')):
 buf+=f'<section class="img"><img src="{img.as_uri()}"></section>'
(root/'Temp/receipt541.html').write_text(buf+'</html>','utf8')
