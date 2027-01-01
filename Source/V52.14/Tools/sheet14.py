from data14 import *
m=rd('profile')
html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;padding:42px 48px;background:#ecf1f7;color:#193754;font:20px/1.5 "Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}header{display:flex;justify-content:space-between;align-items:end}header div{font:600 20px/1.2 Consolas;letter-spacing:.13em;color:#007c78}h1{margin:6px 0 0;font:700 42px/1.35 "Microsoft YaHei"}p{margin:6px 0;color:#546d81}section{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin-top:22px}article,footer{border:1px solid #ccd8e4;border-radius:14px;overflow:hidden;background:#fff}h2{margin:0;padding:11px 17px;font:600 22px/1.5 "Microsoft YaHei";background:#f8fafc}h2 b{font:bold 22px Consolas;color:#316080;margin-right:12px}#A2 h2,#A2 b{background:#d7efed;color:#086862}#A2{border-color:#65b0ab}figure{margin:0;position:relative;background:#f2f5fa}img{width:100%;display:block}svg{position:absolute;inset:0;width:100%}aside{padding:12px 15px}aside div{display:flex;justify-content:space-between;padding:4px 0;color:#526a80;font-size:18px}strong{font-size:19px;color:#153c54}footer{margin-top:20px;padding:15px 22px;display:flex;gap:23px;align-items:center}footer img{width:226px;background:#f2f5fa;border-radius:10px}footer div{flex:1}h3{font-size:24px;margin:0 0 8px}small{display:block;margin-top:12px;font-size:17px;color:#516e85}
</style><body><header><div>KEYSTONE　/　V52.14<h1 style="letter-spacing:0;color:#13304b">肩袖轮廓与头肩比例</h1></div><p>自然垂臂　·　正交同尺度　/　<span style="color:#008981">青线为本版右袖</span>　<span style="color:#b06424">橙色虚线为女管理员</span></p></header><section>"""
for k,title in zip(keys,['原版 U1','原型顺袖','参考重裁','袖片移植','女管理员','小刻']):
 src=V/('Study' if k in 'DX' else 'Studio')/(k+('-wear0.webp' if k in 'DX'else'-natural0.webp'))
 html+=f'<article id="{k}"><h2><b>{k}</b>{title}</h2><figure><img src="data:image/webp;base64,{enc(src)}"><svg viewBox="0 0 650 1120">'
 for t,line in [('D','stroke="#ee8c33" stroke-dasharray="9 5"'),(k,'stroke="#08a9a2"')]:
  for j in (1,2):
   vec=' '.join(f'{325-v[j]*1120/1870:.2f},{560-(v[0]-880)*1120/1870:.2f}'for v in m[t])
   html+=f'<polyline points="{vec}" fill="none" stroke-width="3.5" {line}/>'
 html+='</svg></figure><aside>'
 row={z:(l,r)for z,l,r in m[k]}
 values=[row[1220][1]-row[1260][1]]+[row[z][1]-row[z][0]for z in (1180,1100,1020)]
 for label,x in zip(['上臂外缘变化','Z1180 袖宽','Z1100 袖宽','Z1020 袖宽'],values):html+=f'<div>{label}<strong>{x:.1f}</strong></div>'
 html+='</aside></article>'
html+='</section><footer>'
for h in [0,2]:
 html+='<img src="data:image/webp;base64,'+enc(V/'Studio'/f'A2-H{h}_0.webp')+'">'
html+="""<div><h3>建议先看 A2，再单独比较 H0 和 H2</h3>
<p>A2 沿用原袖片布线，用小刻手臂截面调整体表，按女管理员的内外袖线重裁。右袖与女管理员的平均轮廓偏差由 24.1 降至 12.8 mm，袖口上方仍偏外。A3 接入女管理员袖片后，屈肘时出现局部相交。</p>
<p>左图依次为原比例、头部上移并缩至 98%。两版眼型不变，比例测试未写入原动作。</p></div></footer>
<small>上臂外缘变化取 Z1260 至 Z1220 的水平位移，单位均为毫米。袖线只统计右袖主片及袖口。参考模型为简化着色，完整材质和动作见离线对比页。</small></body></html>"""
(T/'sheet.html').write_text(html,encoding='utf8')

