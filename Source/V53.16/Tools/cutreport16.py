"""Measured diagnostic prints, rendered with Edge headless by cutreport16.ps1. No input screenshots."""
from cutmesh16 import *
import html
dry='test' in sys.argv
def load(path):return json.loads(path.read_text('utf8'))
def source(tag):return 'C1' if dry else tag
cols=['C1','D1']
M={tag:data(source(tag))for tag in cols}
raw={tag:load(U/f'cuts16{source(tag)}.json')for tag in cols}
signed={tag:load(U/f'cuts16signed{source(tag)}.json')['stats']for tag in cols}
maps={tag:load(T/f'cutMap{source(tag)}.json')for tag in cols}
matched=load(T/'cuts16drymatched.json' if dry else U/'cuts16matched.json')['rows']['front']
def base(title,num):
 return """<!doctype html><meta charset="utf-8"><style>
 *{box-sizing:border-box;margin:0;padding:0}body{font:29px/1.45 "Microsoft YaHei UI","Microsoft YaHei",sans-serif;color:#163448;background:#eef3f6;font-variant-numeric:tabular-nums}
 body{width:1440px;height:1940px}header{background:#112d41;height:115px;color:#fff;padding:22px 40px;display:flex;justify-content:space-between;align-items:center}header span{font:700 33px Arial;color:#97dfd0}h1{font-size:44px;letter-spacing:.02em}
 main{padding:25px 32px 20px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:22px}h2{font-size:32px;line-height:69px;padding:0 24px;background:white;border-radius:14px 14px 0 0;color:#284559}
 h2:last-child{background:#d6eee6;color:#0c604f}h2 span{font-size:26px;float:right;font-weight:500}
 article{border-radius:16px;background:white;margin-bottom:16px;overflow:hidden;padding-top:2px}article.top{border-radius:0 0 16px 16px}
 h3{font-size:31px;font-weight:700;display:flex;align-items:center;justify-content:space-between;padding:15px 24px 8px}h3 span{font-size:24px;color:#4d677a;font-weight:500}
 .legend{display:flex;align-items:center;gap:29px;font-size:27px;line-height:53px;color:#36536a}
 .legend i{display:inline-block;width:41px;height:6px;vertical-align:middle;border-radius:7px;margin-right:9px}
 svg,img{display:block;width:100%}svg text{font-size:24px;font-family:"Microsoft YaHei UI";font-variant-numeric:tabular-nums}
 section:first-child{position:relative}section:first-child:after{content:"";position:absolute;right:-12px;top:0;bottom:0;border-right:2px solid #e4ebf0}
 footer{font-size:24px;line-height:1.55;color:#496173;padding:0 9px}
 .metric{height:73px;display:flex;align-items:center;justify-content:space-around;font-size:24px;color:#526878;border-top:1px solid #e1e9ee}
 .metric b{color:#163448;font-family:Arial,sans-serif;font-size:30px;margin-left:5px}
 section:nth-child(2) .metric b{color:#087461}
 .graph{margin:0 12px}.graph img{height:316px;object-fit:cover}
 .scales{display:flex;align-items:center;gap:21px;font:26px/50px "Microsoft YaHei UI";color:#486073}
 .scales i{display:inline-block;width:35px;height:19px;vertical-align:middle;margin-right:9px;border-radius:4px}
 </style><header><h1>"""+title+f"""</h1><span>V53.16　/　{num}</span></header><main>
 <div class="grid"><h2>C1　V53.15<span>对照</span></h2><h2>D1　V53.16<span>本轮候选</span></h2></div>"""
def section(p,t,axis,d):
 q=p[t].astype('d');w=q[:,:,axis]-d
 sel=(w.min(1)<=0)&(w.max(1)>0)
 q=q[sel];w=w[sel];a,b=np.roll(q,-1,axis=1),np.roll(w,-1,axis=1)
 g=(w<=0)!=(b<=0);s=q[g]+(a[g]-q[g])*(-w[g]/(b[g]-w[g]))[:,None]
 return s.reshape(-1,2,3)
def marker(seg,h):
 p=seg[(seg[:,:,2].min(1)<=h)&(seg[:,:,2].max(1)>h)]
 y=p[:,0,1]+(h-p[:,0,2])*(p[:,1,1]-p[:,0,1])/(p[:,1,2]-p[:,0,2])
 y=y[y<-63]
 return y
def plot(tag,axis,d,f=171):
 mesh=M[tag];vert=axis==0;W=677;H=692 if vert else 288
 left,right=(-228,-7) if vert else (-133,133)
 scale=W/(right-left)
 top=1340 if vert else -28
 bottom=top-H/scale
 x=lambda a:(a-left)*scale
 y=lambda a:(top-a)*scale
 a,b=(1,2) if vert else (0,1)
 rows=[]
 def line(x1,y1,x2,y2,stroke='#dbe5ea',width=1.4,dash=''):
  rows.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
 def label(x,y,s,anchor='start',color='#526c80',bold='400',size=24):
  rows.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{color}" font-weight="{bold}" style="font-size:{size}px">{s}</text>')
 def dot(x,y,color):
  rows.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.2" fill="{color}"/>')
 rows.append(f'<svg viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#f9fbfc"/>')
 for h in np.arange(np.ceil(left/25)*25,right,25):line(x(h),0,x(h),H,'#c4d7e1'if h==0 else '#dde7ec')
 for h in np.arange(np.ceil(bottom/25)*25,top,25):line(0,y(h),W,y(h))
 segs={}
 for key,color,thick in [('body','#7b8592',6.4),('dress','#008973',4.0),('coat','#2f58b6',4.6)]:
  v,t=mesh[key];s=section(v[f],frame(t,f),axis,d);segs[key]=s
  points=np.stack((x(s[:,:,a]),y(s[:,:,b])),axis=2)
  cmds=''.join('M%.2f %.2fL%.2f %.2f'%tuple(pair.ravel()) for pair in points if pair[:,0].max()>-10 and pair[:,0].min()<W+10 and pair[:,1].max()>-10 and pair[:,1].min()<H+10)
  rows.append(f'<path d="{cmds}" stroke="{color}" stroke-width="{thick}" fill="none" stroke-linecap="round"/>')
 if vert:
  for h in [1260,1190]:
   q=marker(segs['dress'],h);r=marker(segs['coat'],h)
   if not len(q) or not len(r):continue
   start=min(q);r=r[r<start]
   if not len(r):continue
   end=max(r);dy=y(h)
   line(82,dy,W-16,dy,'#8099ad',1.9,'9 6')
   line(x(start),dy,x(end),dy,'#c56b32',5)
   dot(x(start),dy,'#007c6b');dot(x(end),dy,'#2449a2')
   label(16,dy+8,str(h))
   label(W-24,dy-12,f'{start-end:.2f} mm','end','#98461e','700',29)
   print(tag,'axis y',h,start-end)
  label(17,41,'↑ 高度 Z');label(17,H-18,'← 前')
  label(W-20,H-18,'后 →','end')
  line(W-153,H-76,W-153+25*scale,H-76,'#445769',3)
  for xx in [W-153,W-153+25*scale]:line(xx,H-84,xx,H-68,'#445769',3)
  label(W-111,H-92,'25 mm','middle')
 else:
  label(W*.5,37,'后 ↑','middle');label(20,H-18,'前 ↓')
  label(W-20,H-18,'25 mm / 格','end')
 rows.append('</svg>')
 return ''.join(rows)
def metrics(items):return '<div class="metric">'+''.join('<span>'+u+' <b>'+v+'</b></span>' for u,v in items)+'</div>'
def panels():
 out=base('外衣与内搭　·　胸腹剖面','04')
 for j,(axis,d,title,sub)in enumerate([(0,45,'纵剖　X = +45 mm','站姿 F171　·　沿前后方向读取两层间距'),(2,1190,'横剖　Z = 1190 mm','胸下弧与腹上部'),(2,1120,'横剖　Z = 1120 mm','腰线与双侧开襟')]):
  out+=f'<article class="{"top"if not j else""}"><h3>{title}<span>{sub}</span></h3>'
  if j==0:out+='<div class="legend" style="padding-left:24px"><span><i style="background:#7b8592"></i>人体</span><span><i style="background:#008973"></i>白色内搭</span><span><i style="background:#2f58b6"></i>蓝色外衣</span><span><i style="background:#c56b32"></i>局部测线</span></div>'
  out+='<div class="grid">'
  for tag in cols:out+='<section>'+plot(tag,axis,d)+'</section>'
  out+='</div></article>'
 out+='<footer>两版同一世界坐标，按实际三角面与切平面相交绘制，曲线断点保留。橙线取白搭前表面沿前方遇到的第一层蓝衣，区别于热图中的三维最近间距。灰线与绿线重合处表示内搭贴身。</footer></main>'
 return out
def mapboard():
 out=base('外衣前片　·　间距与举臂拉伸','05')
 gap=[('#99398a','负值'),('#234b87','0–2'),('#19869e','2–5'),('#7cccb8','5–10'),('#e8c761','10–15'),('#e28a47','15–20'),('#b5403d','≥20 mm')]
 stretch=[('#31518e','≤1.05'),('#2e91ad','1.05–1.2'),('#80c7b1','1.2–1.35'),('#f3ce64','1.35–1.5'),('#e78646','1.5–1.8'),('#b4423b','>1.8×')]
 for j,(f,key,title)in enumerate([('171','gap','站姿　·　外衣到白搭的带符号间距'),('37','gap','举臂　·　外衣到白搭的带符号间距'),('37','stretch','举臂　·　各面的最大边长比')]):
  out+=f'<article class="{"top"if not j else""}"><h3>{title}<span>F{int(f):03d}　/　正面</span></h3>'
  out+='<div class="scales" style="padding-left:24px">'+''.join(f'<span><i style="background:{c}"></i>{t}</span>'for c,t in (gap if key=='gap' else stretch))+'</div><div class="grid">'
  for tag in cols:
   img=maps[tag][f]['0'][key];v=signed[tag][f]['front']['signed'];strain=raw[tag]['strain']['coat'][f]
   words=[('前片中位',f'{v[1]:+.2f} mm'),('P90',f'{v[2]:+.2f} mm')] if key=='gap'else[('P95',f'{strain[1]:.3f}×'),('超 20% 面积',f'{strain[3]:.2f}%')]
   out+='<section><div class="graph"><img src="'+img+'"></div>'+metrics(words)+'</section>'
  out+='</div></article>'
 d=load(U/'cuts16D.json')['strain']['Dcoat']['37'];x=load(U/'cuts16X.json')['strain']['Xcoat']['37']
 out+=f'<footer><b style="color:#183446;font-size:26px">举臂对照　女管理员 {d[1]:.3f}×  /  {d[3]:.2f}%　　小刻 {x[1]:.3f}×  /  {x[3]:.2f}%（仅两侧小片）</b><br>数字取前片，热图另显示侧腰、腋下和腹前，灰色为其他外衣。距离沿白搭外法线判正负，开口边负号需核对穿模。各自对比站姿，任一有效边伸长超过 20% 即计入面积。参考为同一套重定向动作。</footer></main>'
 return out
if __name__=='__main__':
 for n,h in [('04',panels()),('05',mapboard())]:
  (T/f'cutPrint{n}.html').write_text(h,'utf8')
