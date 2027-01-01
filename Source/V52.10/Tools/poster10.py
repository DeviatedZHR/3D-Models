"""Draw a comparison board from rendered mesh assets and measured joint positions."""
import base64,math,json,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1];T=D/'Temp';V=D/'Review'
d=json.loads((D/'Audit/viewer.json').read_bytes())['m']
def img(n):
 p=next(x for x in [V/'Study'/(n+'.webp'),V/'Studio'/(n+'.webp'),D/'References/ref6.png']if x.exists())
 if n!='ref':assert p.stem==n
 return '<img src="data:image/'+p.suffix[1:]+';base64,'+base64.b64encode(p.read_bytes()).decode()+'">'
def skel(k):
 b=d[k]['j']['1'];L=[['spine','ribs','chest','neck','head']]
 for a in 'RL':
  L.extend([[a0+a for a0 in u] for u in [('clavicle','shoulder','elbow','wrist','finger'),('hip','knee','ankle','toes')]])
  L[-2].insert(0,'chest');L[-1].insert(0,'spine')
 s='<svg viewBox="0 0 650 1120">'
 for row,c in zip(L,['#bb8aff','#ffa956','#ffa956','#22e8dd','#22e8dd']):
  qp=[(325+b[n][0]*1120/1870,560+(880-b[n][2])*1120/1870)for n in row]
  p=' '.join(f'{x:.1f},{y:.1f}'for x,y in qp)
  for a,w in [('#113551',7),(c,3.7)]:s+=f'<polyline fill="none" stroke="{a}" stroke-width="{w}" points="{p}"/>'
  for x,y in qp:s+=f'<circle fill="{c}" stroke="#0a2841" stroke-width="2" cx="{x:.1f}" cy="{y:.1f}" r="5.5"/>'
 return s+'</svg>'
doc="""<!DOCTYPE html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#eef3f7;color:#15344d;font:19px/1.4 "Microsoft YaHei";width:1760px}header{background:linear-gradient(115deg,#152e48,#183f56,#12666d);height:116px;padding:0 40px;color:white;display:flex;align-items:center;justify-content:space-between}header b{font-size:40px}header div{font-size:20px;text-align:right;color:#d9edf1;line-height:1.6}header em{color:#8fe0d9;letter-spacing:2px;font-size:16px;font-style:normal}main{margin:0 36px}h2{font-size:24px;display:flex;align-items:center;justify-content:space-between;line-height:38px;margin:18px 0 10px}small{font-weight:400;font-size:16px;color:#4b6476}.line{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
article{border:1px solid #cbd9e2;background:white;border-radius:11px;overflow:hidden;text-align:center;position:relative}.hero{position:relative;background:linear-gradient(#dce7ef,#fafbfd 78%,#deebf2)}img,svg{width:100%;display:block}svg{position:absolute;inset:0}
h3{font-size:20px;line-height:44px;margin:0}.line article:nth-child(3) h3{background:#0e7678;color:white}.line article:nth-child(n+5) h3{background:#e6e5f6;color:#42406d}
footer{padding:10px 8px 12px;line-height:1.5;font-size:18px}footer b{color:#0c6d76}
.split{display:grid;grid-template-columns:1fr 1fr;gap:24px}.tri{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.panel{height:281px;background:#e1eaf0;overflow:hidden;position:relative}.panel img{position:absolute}.heat img{width:167%;left:-33.5%;top:-7%}
.src img{width:313%;left:-73.5%;top:-267%}
.zoom img{width:230%;left:-65%;top:-38%}
aside{background:#fff;border-left:6px solid #0f8080;padding:13px 20px 13px;margin-top:18px;line-height:1.65;font-size:18px}aside b{color:#066d72}aside span{color:#556c80;font-size:16px}</style>
<header><b>基石少女　/　V52.10　全身比例与变形</b><div><em>KEYSTONE　 ·　 PROPORTION STUDY</em><br>4 个 Blender 场景　 /　 2 个 PMX 参考　 /　 11 组姿态</div></header>
<main><h2>01　同尺度垂臂灰模与主要关节 <small>颈根标高统一至 1386.6 mm　　橙色为角色右侧　·　青色为左侧　·　紫色为躯干</small></h2><div class="line">"""
for k,n in zip(d,['A0　原版 E2','A1　保形校准','A2　折中比例','A3　参考骨段','女管理员','小刻']):
 m=d[k]['m'];doc+=f'<article><h3>{n}</h3><div class="hero">'+img(k+'-clay0')+skel(k)+f'</div><footer>髋高 <b>{m[7]:.1f} mm</b><br>上臂占比 <b>{m[10]:.1f}%</b></footer></article>'
doc+='</div><div class="split"><div><h2>02　F37 过顶拉伸<small>标注值为上衣侧区超过两倍原长的边占比</small></h2><div class="tri">'
for k,n in zip(['A2','D','X'],['A2','女管理员','小刻']):
 x=d[k]['e']['torso']['frames']['37'][1];doc+=f'<article><h3>{n}　{x:.2f}%</h3><div class="panel heat">'+img(k+'-stress37_0')+'</div></article>'
doc+='</div></div><div><h2>03　胸扣主环与星冠<small>标注值为主环上部外跨占翼展的比例</small></h2><div class="tri">'
for k,n in zip(['ref','A0-pinmatch','A2-pinmatch'],['视频　约 54–55%','A0　62.16%','A1–A3　55.57%']):
 doc+=f'<article><h3>{n}</h3><div class="panel '+('src'if k=='ref'else'zoom')+'">'+img(k)+'</div></article>'
doc+='</div></div></div><aside><b>审阅重点　</b> A2 保留较长的腰段，A3 的髋高和四肢分段更接近参考。请在交互页查看屈膝与坐姿时裙片的变形。<br><span>角度与服装覆盖存在差异。拉伸图相对本版自然垂臂测量，红色为至少一条有效三角边达到原长两倍。参考采用 PMX 蒙皮重放，未解算布料物理。</span></aside></main>'
(T/'board.html').write_text(doc,'utf8')
