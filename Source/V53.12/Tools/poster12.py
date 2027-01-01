from heat12 import *
import base64,json
R=root
q=json.loads((R/'Audit/ref12.json').read_text('utf8'))
css="""<meta charset="utf-8"><style>*{box-sizing:border-box}body{font-family:"Microsoft YaHei UI";background:#f0f4f7;color:#172f45;margin:0;padding:29px 35px}h1{font-size:32px;margin:0 0 9px}p{color:#496376;font-size:17px;margin:0}header,footer,aside{display:flex;align-items:center;justify-content:space-between}header{height:79px;margin-bottom:20px}header b{font-size:17px;line-height:1.8;color:#356471}section{display:grid;grid-template-columns:1.03fr repeat(3,1fr);gap:14px;margin:0 0 18px}article{background:#fff;border-radius:13px;border:1px solid #d7e1e8;overflow:hidden}label{display:flex;background:#f8fbfd;height:47px;align-items:center;justify-content:space-between;padding:0 16px;font-size:18px;font-weight:650}section.z label{background:#dbefeb;color:#126659}article b{font-size:18px;font-weight:650}canvas,img{display:block;width:100%;height:249px;object-fit:contain}img{background:radial-gradient(#fff,#e8edf5)}small{font-size:15px}footer{margin-top:4px;color:#465f71;font-size:16px;line-height:1.72}.bar{width:380px;background:linear-gradient(90deg,#537da3,#269e9d 16.67%,#f1d570 33.33%,#e88840 66.67%,#b2393d);height:13px;border-radius:4px;margin-bottom:6px}aside{font-size:15px}</style>"""
html=css+"""<header><div><h1>基石少女  /  坐稳时的衣裙拉伸</h1><p>同一姿态、同一色标　·　颜色表示每个三角面三条边中的最大伸长比，百分比表示腰臀测区受拉伸的面积占比</p></div><b>V53.12　　F160<br>Y5　→　Z1</b></header>"""
for tag in ['Y5','Z1']:
 img=base64.b64encode((R/'Review'/(tag+'-d0.webp')).read_bytes()).decode()
 version='V53.11　对照' if tag=='Y5' else 'V53.12　调整后'
 html+='<section class="'+tag[0].lower()+'"><article><label>'+tag+'<b>'+version+'</b></label><img src="data:image/webp;base64,'+img+'"></article>'
 for typ,t in [('i','白裙'),('o','蓝外衣'),('s','安全裤')]:
  val=q[tag+typ]['excess'][160]*100
  html+=f'<article><label>{t}<b>{val:.1f}%</b></label><canvas id="map{tag+typ}" width="960" height="704"></canvas></article>'
 html+='</section>'
html+='<footer><div>初姿高度 845–1075 mm，按初始三角面面积加权。<br>原长大于 1 mm 的任一边伸长超过 20%，该面计入受影响范围。热图仅反映伸长比。</div><div><div class="bar"></div><aside><span>≤1.0×</span><span>1.2×</span><span>1.4×</span><span>≥1.6×</span></aside></div></footer>'
script=heat().split('<script>')[-1].split("get('max'+tag)")[0].replace("get('map'+tag)","get('map'+tag+typ)")
html+='<script>'+script+"}}for(typ of ['i','o','s'])draw()})();</script>"
(R/'Temp/poster.html').write_text(html,'utf8')
