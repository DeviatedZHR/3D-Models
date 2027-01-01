from pathlib import Path
import base64
R=Path(__file__).resolve().parents[1]
def img(f):return 'data:image/webp;base64,'+base64.b64encode((R/'Review'/f).read_bytes()).decode()
a="""<!doctype html><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;width:1460px;height:904px;background:#eaf0f4;font:21px "Microsoft YaHei";color:#1a3547}
header{height:94px;background:#102e42;color:white;display:flex;align-items:center;justify-content:space-between;padding:0 34px}header b{font-size:33px;letter-spacing:.7px}
em{font:650 20px Arial;color:#89d5c7;margin-right:20px}
main{display:grid;grid-template-columns:1fr 1fr;gap:20px;padding:21px 23px}
article{background:#fff;border:1px solid #d1dce2;border-radius:16px;overflow:hidden}
h1{display:flex;align-items:center;justify-content:space-between;background:#f8fafb;padding:0 24px;height:65px;margin:0;font-size:26px}
h1 span{font-size:21px;font-weight:500}article+article h1{background:#d0e9e5;color:#155b53}
section{height:544px;overflow:hidden;display:flex;justify-content:center;background:radial-gradient(#fff,#e9eef5)}
img{height:544px}footer{display:flex;align-items:center;justify-content:space-around;height:111px;border-top:1px solid #eff3f6}
strong{display:block;font:700 32px Arial;color:#32536b}article+article strong{color:#176359}small{display:block;color:#566d7c;font-size:18px;margin-top:5px}
p{margin:0 26px;color:#426173;font-size:18px;line-height:1.85}
</style><header><b><em>V53.14</em>白色内搭　·　正侧对照</b><div>F171　站姿　 /　 同一人体与机位</div></header><main>"""
for k,version,name,m in [('A1','V53.13','原裁片与独立贴边',['53.3%','4.11 mm','11.25 mm']),('B1','V53.14','沿体表外扩，衣缘渐薄',['96.8%','0.60 mm','0.026 mm'])]:
 a+=f'<article><h1>{k}　{version}<span>{name}</span></h1><section><img src="{img(k+"-0.webp")}"></section><footer>'
 for value,title in zip(m,['衣身距皮肤 ≤ 1 mm 的面积占比','衣身间距 P90','全动作衣缘最大间距']):a+=f'<div><strong>{value}</strong><small>{title}</small></div>'
 a+='</footer></article>'
a+='</main><p>衣身按站姿高度 1165–1400 mm 取全周三角面，按面积加权。立领上段与腰裙过渡单列。衣缘取领口和双侧袖窿的裁片边界，覆盖 172 帧。</p>'
(R/'Temp/side.html').write_text(a,'utf8')

