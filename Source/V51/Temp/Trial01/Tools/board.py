"""Typeset our orthographic comparison. Load Blender renders verbatim, with native CSS viewports."""
from pathlib import Path
import base64,json
D=Path(__file__).resolve().parents[1]
R=D/'Review';T=D/'Temp'
m=json.loads((D/'Audit/dimensions.json').read_bytes())
def img(n):return 'data:image/webp;base64,'+base64.b64encode((R/n).read_bytes()).decode()
a="""<!doctype html><html lang="zh-CN"><meta charset=utf-8><style>
*{box-sizing:border-box}html,body{margin:0;width:2400px;height:1696px;overflow:hidden;background:#f4f5f5;color:#192d40;font-family:"Microsoft YaHei UI","Microsoft YaHei",sans-serif}
body{padding:0 52px}header,section,footer,.cols,.picture,aside,.labels,.stats{display:flex;align-items:center}
header{height:155px;justify-content:space-between;border-bottom:2px solid #a3b0b8}
h1{margin:0;font-size:56px;font-weight:700;letter-spacing:1px}
h1 span{font-family:Arial;font-size:63px;margin-right:30px;letter-spacing:1px;color:#117976}
p{margin:0;text-align:right;font-size:25px;font-weight:500;color:#476074;line-height:1.65}
.cols{height:816px;padding-top:10px}
.col{width:25%;border-right:1px solid #c0cdd4}
.col:last-child{border-right:none}
.name{display:flex;align-items:center;justify-content:center;height:61px;gap:17px;font-weight:700;font-size:33px}
.name em{display:inline-block;font:700 27px/42px Arial;font-style:normal;text-align:center;background:#127673;color:white;width:44px;height:42px;border-radius:8px}
.name b{font-size:25px;font-weight:500;color:#526579}.orig{color:#526579}
.picture{height:665px;justify-content:center;gap:6px}
.mask{overflow:hidden;position:relative;height:660px}
.figure{position:absolute;top:0;height:660px;width:482.580645px;left:50%;transform:translateX(-50%);background-repeat:no-repeat;background-size:400% 100%}
.front{width:356px}.side{width:174px}.front .figure{background-image:url('"""+img("form-0.webp")+"""')}.side .figure{background-image:url('"""+img("form-90.webp")+"""')}
.stats{height:50px;gap:20px;justify-content:center;color:#475e71;font-size:24px;font-variant-numeric:tabular-nums}
.stats strong{color:#0c7472;font-family:Arial;font-size:28px}
section{height:81px;justify-content:space-between;border-top:2px solid #a3b0b8;font-size:27px}
section strong{font-size:32px}
aside{height:505px;justify-content:space-between}
.fit{width:369.25px;height:505px;background-size:600% 100%;background-repeat:no-repeat;background-image:url('"""+img("coat-35.webp")+"""')}
.labels{height:58px;justify-content:space-between}.labels div{width:369.25px;font-size:26px;text-align:center;font-weight:600}
small{color:#116e6a;font-weight:500;font-size:22px;margin-left:15px}
footer{height:81px;border-top:1px solid #c5cdd3;justify-content:space-between;color:#536578;font-size:21px}
</style><header><h1><span>V51</span>基石少女 · 体型候选</h1><p>正面与侧面　 /　同一正交相机、相同光照<br>体积变化以现款身体网格为基准，头部与鞋不计入</p></header><div class="cols">"""
names=['现款','轻盈','均衡','充实']
for i,k in enumerate('OABC'):
 x=m[k];v=x['volume_rel']
 title='<span class="orig">现款</span><b>V50.1-G1</b>' if i==0 else '<em>'+k+'</em>'+names[i]
 a+=f'<div class="col"><div class="name">{title}</div><div class="picture">'
 for mode in ['front','side']:a+=f'<div class="mask {mode}"><div class="figure" style="background-position-x:{100*i/3}%"></div></div>'
 a+=f"""</div><div class="stats"><span>腰宽 {x['section']['waist'][0]:.0f} mm</span><span>腰厚 {x['section']['waist'][1]:.0f} mm</span><strong>{('+' if i else '')}{v:.1f}%</strong></div></div>"""
a+='</div><section><strong>原衣随形　/　前侧 35°</strong><p>两位参考角色按颈部高度等比对齐，保留各自站姿。候选只预览原衣轮廓，未重建服装。</p></section><aside>'
for i in range(6):a+=f'<div class="fit" style="background-position-x:{20*i}%"></div>'
a+='</aside><div class="labels">'+''.join('<div>'+x+'</div>' for x in ['女管理员<small>主参考</small>','现款','A　轻盈','B　均衡','C　充实','小刻<small>辅助参考</small>'])+'</div>'
a+='<footer><span>基石少女原型　宁嗲我叫那路多　　 /　　 《明日方舟：终末地》参考模型　茶叶味香皂</span><span>腰部为对应截面外接宽度与前后厚度　　·　　静置选型，未作动态验收</span></footer></html>'
(T/'board.html').write_text(a,encoding='utf8')
