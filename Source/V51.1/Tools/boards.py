"""Put unmodified Blender image strips into fixed-size proof sheets; draw measured section curves as SVG paths."""
from cross import *
import json,base64
numbers=json.loads((D/'Audit/comparison.json').read_bytes())
def make_uri(p):return 'data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
def fonts(title,note):return '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>
*{box-sizing:border-box}html,body{margin:0;background:#f6f7f6;color:#1b3242;font:24px/1.45 "Microsoft YaHei UI","Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}main{width:2160px;height:1530px;overflow:hidden;padding:0 52px}
header,footer,aside,.row,.line,.pair{display:flex;align-items:center;justify-content:space-between}
header{height:133px;border-bottom:2px solid #a6b7bf}h1{display:flex;align-items:center;font-size:48px;margin:0;gap:30px;letter-spacing:1px}
h1 span{font:bold 49px Arial;color:#0b7673}header p{margin:0;font-size:24px;line-height:1.6;color:#496072;text-align:right}
.box{height:100%;text-align:center;overflow:hidden;position:relative}h2{font-size:30px;line-height:72px;height:72px;display:flex;align-items:center;justify-content:center;gap:14px;margin:0}
h2 b{font:bold 26px/42px Arial;color:white;border-radius:7px;height:42px;min-width:54px;padding:0 12px;background:#087671}
.ref h2 b{background:#657987}.box+.box{border-left:1px solid #c6d3da}
.mainrow{margin:14px 0;height:771px}.ref{background:#edf1f2}
.crop{position:relative;overflow:hidden;width:100%;margin:0 auto}
.img{width:100%;position:absolute;left:50%;transform:translateX(-50%);background-repeat:no-repeat}
small{font-size:21px;color:#577083}.figure b{font:bold 28px Arial;color:#06746d;padding:0 4px}
aside{height:76px;border-top:2px solid #acbec6;border-bottom:1px solid #c6d3da;font-size:24px;color:#455e6e}
aside strong{font-size:30px;color:#193347}footer{height:73px;border-top:1px solid #acbec6;color:#53697a;font-size:20px}
.cuts{height:449px}.capt{font-size:24px;height:53px;line-height:53px}.layers{margin:14px 0;height:739px}
.pair{height:481px}.plot{height:100%;width:50%;display:flex;align-items:center;gap:14px}
.plot h3{font-size:29px;margin:0 0 18px}.plot p{font-size:22px;color:#495f70;line-height:1.6;margin:9px 0}
.key{display:flex;gap:19px;align-items:center}.key b{display:inline-block;width:28px;height:6px;vertical-align:middle;margin:0 8px 3px 0}
</style></head><body><main><header><h1><span>V51.1</span>'''+title+'</h1><p>'+note+'</p></header>'
def panel(group,i,n,h,cut,top):
 return f'<div class="crop" style="height:{cut}px"><div class="img {group}" style="top:-{top}px;width:{816*h/1116}px;height:{h}px;background-size:{n*100}% 100%;background-position:{i*100/(n-1):.7f}% 0"></div></div>'
def style(k,p):return '<style>.'+k+'{background-image:url("'+make_uri(p)+'")}</style>'
footer='<footer><span>基石少女原型 · 宁嗲我叫那路多　　　造型研究　/　静态试衣</span><span>统一颈高与光照　　·　　未通过动作验收</span></footer></main></body></html>'
def looks():
 h=fonts('基石少女 · 三套试衣','D1、D2、D3 共用同一套 D 体型<br>正交正面　/　A 为着装参照，B 为体量参照')
 for group,folder,srcname in [('old',D.parent/'V51'/'Review','coat'),('new',D/'Review','look')]:
  for a in (0,35):h+=style(group+str(a),folder/(srcname+'-'+str(a)+'.webp'))
 items=[('A','轻盈','原衣随形 · 轻盈参照'),('B','均衡','原衣随形 · 填充参照'),('D1','原型收腰','保留领结，收回腰侧'),('D2','纵向开襟','拉长门襟，加入窄嵌线'),('D3','短摆束腰','缩短外摆，显露腰片')]
 for side in (0,35):
  if side:h+='<aside><strong>前侧 35°　 /　肩、腰与裙片</strong><span>正面腰宽为同机位投影的最窄像素宽度，不代表腰围。</span></aside>'
  h+='<div class="row '+('cuts' if side else 'mainrow')+'">'
  for i,(k,name,info) in enumerate(items):
   idx=i+2 if i<2 else i-1
   grp=('old' if i<2 else 'new')+str(side);n=6 if i<2 else 4
   h+='<div class="box '+('ref' if i<2 else '')+'" style="width:20%">'
   if side:
    h+=panel(grp,idx,n,974,381,182)+f'<div class="capt">{info}</div>'
   else:
    h+=f'<h2><b>{k}</b>{name}</h2>'+panel(grp,idx,n,622,628,0)+f'<div class="figure"><small>外衣腰宽　</small><b>{numbers[k]["waist_px"]}</b> px</div>'
   h+='</div>'
  h+='</div>'
 (T/'board.html').write_text(h+footer,encoding='utf8')
def layers():
 h=fonts('基石少女 · D3 衣物分层','同一身体逐层显示　/　下方为水平截面<br>腰部取高 1160.36 mm，朝向画面下方')
 h+=style('seq',D/'Review/layers.webp')+'<div class="row layers">'
 for i,title in enumerate(['D 量体','内搭与内裙','束腰片与侧裙','短摆外套与配饰']):
  h+=f'<div class="box" style="width:25%"><h2><b>0{i+1}</b>{title}</h2>'+panel('seq',i,4,667,665,0)+'</div>'
 cols=['#385770','#c48332','#789884','#027977']
 h+='</div><aside><strong>从身体到外套　/　腰部横截面</strong><span class="key">'+''.join(f'<span><b style="background:{c}"></b>{name}</span>' for c,name in zip(cols,['身体','贴身内搭','内裙','主外套']))+'</span></aside><section class="pair">'
 for k,title in [('B','B · 原衣随形'),('3','D3 · 重新试衣')]:
  p=src(k);st=numbers['D3'if k=='3'else k]['vertical_slices_mm']['1160.36']
  h+='<div class="plot"><svg width="565" height="450" viewBox="-168 -130 336 270">'
  for i,col in zip([972,975,946,940],cols):
   sec=section(p,i,1160.36);sec=sec[np.max(abs(sec[:,:,0]),axis=1)<165]
   line=''.join('M%.2f %.2f L%.2f %.2f '%(x,-y,u,-v)for ((x,y),(u,v)) in sec)
   h+=f'<path d="{line}" stroke="{col}" fill="none" stroke-width="{2.2 if i==940 else 1.5}" stroke-linecap="round"/>'
  h+='<path d="M0 -102V125M-151 0H151" stroke="#587182" opacity=".48" fill="none" stroke-width=".6" stroke-dasharray="2 3"/>'
  for axis in ('side','back'):
   m=st[axis]
   xy=lambda r:(r,0) if axis=='side' else (0,-r)
   x,y=xy(m['972'][0]);u,v=xy(m['940'][0])
   h+=f'<path d="M{x} {y}L{u} {v}" stroke="#203950" stroke-width="1.4"/><circle cx="{x}" cy="{y}" r="2.4" fill="#203950"/><circle cx="{u}" cy="{v}" r="2.4" fill="#203950"/>'
  h+='</svg><div><h3>'+title+'</h3>'
  for axis,nm in [('side','侧腰'),('back','后腰')]:
   m=st[axis];gap=m['940'][0]-m['972'][0]
   h+=f'<p>{nm}至主外套　<b>{gap:.1f} mm</b></p>'
  h+='<p>侧腰至内搭　　 3.7 mm</p></div></div>'
 h+='</section><footer><span>按水平截面中心向侧方与后方取首个交点，数值为沿射线的间距。</span><span>截面仅示四层主体，未画侧裙、金属件和束腰装饰。</span></footer></main></body></html>'
 (T/'layer.html').write_text(h,encoding='utf8')
if __name__=='__main__':looks();layers()
