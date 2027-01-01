from pathlib import Path
import json,base64
d=Path(__file__).resolve().parents[1]
def url(k):return (d/'Review'/(k+'.webp')).as_uri()
def img(k):return '<img src="'+url(k)+'">'
m=json.loads((d/'Audit/metrics.json').read_bytes())
sec=json.loads((d/'Audit/sections.json').read_bytes())
doc="""<!doctype html><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;font:22px/1.5 "Microsoft YaHei";color:#18344f;background:#fff;font-variant-numeric:tabular-nums}main{padding:30px 43px 0}header{background:#172f4d;color:white;padding:29px 46px;display:flex;justify-content:space-between;align-items:center;height:118px}header b{font-size:38px;letter-spacing:1px}header span{color:#a0dece;font-size:21px}h2{font-size:27px;margin:0 0 16px;display:flex;align-items:baseline;justify-content:space-between}small{font-size:18px;font-weight:400;color:#526a81}section{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin:0 0 26px}article{border:1px solid #d1dee9;border-radius:14px;overflow:hidden;background:#f1f5f9}figure{position:relative;background:linear-gradient(145deg,#e5edf5,#bdcddd);margin:0;height:382px;overflow:hidden}img{display:block;object-fit:cover;width:100%;height:100%}h3{display:flex;justify-content:space-between;align-items:center;font-size:22px;margin:0;padding:10px 16px}h3 span{font-weight:500;color:#117266}footer{padding:9px 16px;color:#264664;display:flex;justify-content:space-between;font-size:19px}svg{position:absolute;width:145px;height:166px;bottom:12px;right:12px;background:#ffffffef;border-radius:9px;border:1px solid #cfdae6}section.b figure{height:307px}section.b h3{font-size:20px}aside{background:#e5f3f2;padding:15px 21px;font-size:19px;color:#235b5c;margin-top:-6px;border-radius:8px}strong{color:#057265}</style>
<header><b>基石少女　 /　V52.9</b><span>胸前侧影　 ·　衣层距离　 ·　举臂跟随</span></header><main>
<h2>01　垂臂侧影与中央纵剖 <small>白裙前移取 Z = 1314 mm　　<span style="color:#118477">绿色为白裙</span>　<span style="color:#a16123">棕色为胸扣</span>　<span style="color:#ad536d">粉色为人体</span></small></h2><section>"""
for k,label,dx in [('C','C3 + D3','对照'),('E1','E1　自然过渡','+7 mm'),('E2','E2　均衡填充','+10 mm'),('E3','E3　红线轮廓','+13.4 mm')]:
 g=m[k]['measurements'];graph='<svg viewBox="30 -1382 145 168"><g transform="scale(1,-1)">'
 for key,color in [('body','#bd647b'),('inner','#008c7e'),('coat','#5872a4'),('lapel','#264f96'),('metal','#995b28'),('seat','#76a145')]:
  p=''.join(f'M{x} {y}L{u} {v}' for x,y,u,v in sec[k]['1']['X0'][key])
  graph+=f'<path d="{p}" stroke="{color}" fill="none" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>'
 graph+='</g></svg>'
 doc+=f'<article><h3>{label}<span>{dx}</span></h3><figure>{img(k+"-001-near")}{graph}</figure><footer><span>环至白裙　{g["ring"]["inner"]["mm"]:.2f}</span><span>星尖　{g["tip"]["inner"]["mm"]:.2f}</span></footer></article>'
doc+='</section><h2>02　领缘肩扣随动作的变化 <small>同一 35° 正交相机　 /　数值为肩扣最近顶点至翻领面的距离，单位 mm</small></h2><section class="b">'
for k,l,f in [('C','对照 · 垂臂',1),('C','对照 · 过顶',37),('E2','E2 · 垂臂',1),('E2','E2 · 过顶',37)]:
 h=json.loads((d/'Audit'/('C3+D3.json' if k=='C'else'E2.json')).read_bytes())[str(f)]['links']['0958-0937'][0]
 doc+=f'<article><h3>{l}<span>{h:.2f} mm</span></h3><figure>{img(k+"-%03d-right"%f)}</figure></article>'
doc+='</section><aside><strong>选型参考　</strong> E2 保留较多活动余量。E3 的白裙更接近手绘红线，穿带环到翻领最近约 0.46 mm。上排两个距离均量到白裙，单位 mm。</aside></main>'
(d/'Temp/board.html').write_text(doc,'utf8')
