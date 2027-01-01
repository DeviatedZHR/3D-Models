from pathlib import Path
import json
T=Path(__file__).resolve().parents[1]/'Temp'
d=json.loads((T/'ridgeProfile.json').read_text('utf8'));res=json.loads((T/'ridgeSelfD.json').read_text('utf8'))
assert len(res['frames'])==172 and not res['changed_frames'] and res['max_three_rows_delta_mm']==0
s="""<!doctype html><html lang=zh-CN><meta charset=utf-8><style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f9;color:#172d43;font:27px/1.4 'Microsoft YaHei',sans-serif}main{width:1140px}
header{background:#182e46;color:white;padding:26px 36px;height:144px}.h{display:flex;align-items:center;justify-content:space-between}.key{font:700 26px 'Segoe UI';letter-spacing:1px;color:#aadad3}h1{margin:8px 0 0;font-size:42px}.meta{font-size:26px;color:#c3d0dc}
article{margin:0 36px}.row,.cols{display:grid;grid-template-columns:1fr 1fr;gap:12px}.cols{padding-top:18px;height:82px}
.cols div{padding:0 20px;background:#dfe6ef;display:flex;justify-content:space-between;align-items:center;border-radius:14px;color:#465975;font-weight:700;font-size:30px}
.cols div+div{color:#085c57;background:#cfeee8}.cols i{font-size:24px;font-style:normal;font-weight:500;color:inherit}
.bar{height:66px;display:flex;align-items:center;justify-content:space-between}.bar b{font-size:29px}.bar span{font-size:25px;color:#4a6178}.ix{font:700 28px 'Segoe UI';color:#0b7772;padding-right:17px}
img{border-radius:15px;width:100%;height:364px;object-fit:cover;display:block}.crop1 img{height:654px;object-position:center 62%}.crop2 img{height:470px;object-position:center 65%}
section{background:white;padding:22px 24px;margin-top:28px;border-radius:17px}h2{font-size:32px;margin:0}.metric{color:#0a6c68;font-weight:bold}
.measures{display:grid;grid-template-columns:repeat(3,1fr);margin:19px 0;border-top:2px solid #e2eaf1;border-bottom:2px solid #e2eaf1}
.measures div{padding:13px 0;color:#53677e;font-size:24px}.measures b{display:block;font:700 38px 'Segoe UI';color:#193149}.measures div+div+div b{color:#0b7772}
p{margin:0;color:#405773;line-height:1.62}footer{font-size:24px;color:#52677b;padding:18px 39px}
</style><main><header><div class=h><div class=key>基石少女　/　V54.1　 B1</div><div class=meta>翻领局部测试　·　F171 站姿</div></div><h1>翻领折面与高光</h1></header><article>
<div class=cols><div>调整前<i>原 B1　970a598f</i></div><div>本轮折脊<i>仅改动 0937 翻领</i></div></div>"""
for j,(k,t,sub) in enumerate([('user_w','标注侧俯视','近似反馈视角　·　40° / 俯角 62°'),('mirror_w','另一侧俯视','同光照　·　−40° / 俯角 62°'),('neck_c','内沿与外折面','材质渲染　·　39° / 俯角 40°'),('front_c','正面开口与胸扣','材质渲染　·　0° / 俯角 16°')],1):
 s+=f'<div class=bar><b><i class=ix>0{j}</i>{t}</b><span>{sub}</span></div><div class="row crop{j}">'
 for r in ['B1','D']:
  name=f'ridge{r}_{k}.webp';assert (T/name).stat().st_size>10000
  s+=f'<img src="{name}">'
 s+='</div>'
s+='<section><div class=h><h2>两侧折脊的面间转角</h2><span class=metric>同一组 23 条边的中位数</span></div><div class=measures>'
for k,t in [('GeomA1','V54 原版 A1'),('GeomB1','调整前 B1'),('FrameD','本轮折脊')]:s+=f'<div>{t}<b>{d[k]["med"]:.2f}°</b></div>'
s+='''</div><p>本轮折面比 A1 更分明。沿用贴身内沿，前三排 36 个测点的位置保持不变。</p><p>172 个整帧中，翻领自交及与身体、内搭的穿插均为 0。原有叠缝仍在。</p></section></article>
<footer>前两组为 Blender 工作台视图，后两组为 Cycles 渲染。仅对照翻领局部改动。</footer></main></html>'''
(T/'ridgePlate.html').write_text(s,encoding='utf8')
(T/'ridgeSmall.html').write_text('<!DOCTYPE html><style>body{margin:0}img{width:570px}</style><img src=ridgePlate.png>',encoding='utf8')

