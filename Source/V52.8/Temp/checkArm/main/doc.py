import base64,json,math
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parent
F=W.parent/'ref'
G=W.parent/'red'
S=W.parent/'ks'
O=W.parents[2]/'Checks'
O.mkdir(exist_ok=True)
def read(f):return json.loads(f.read_text(encoding='utf8'))
sct=read(G/'sections_temp.json')
track=read(S/'tracking.json')['0958-0937']['meas']
K=read(W/'track.json')
drv=np.load(F/'drv.npz')
skeleton={a:np.load(F/(a+'pose.npz'))for a in 'DX'}
videos=(W/'frames.b64').read_text().splitlines()
def photo(p,caption,overlay='',klass=''):
 if type(p)==int:src='image/png;base64,'+videos[p]
 else:src='image/'+p.suffix[1:]+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
 return f'<figure class="{klass}"><div class="img"><img alt="{caption}" src="data:{src}">{overlay}</div><figcaption>{caption}</figcaption></figure>'
def tab(name,opts,active):
 return '<div class="controls">'+''.join(f'<label><input type="radio" name="{name}" value="{i}" '+('checked' if i==active else '')+f'><span>{v}</span></label>' for i,v in enumerate(opts))+'</div>'
def sw(name,text,checked=False):
 return '<label class="sw"><input id="'+name+'" type="checkbox" '+('checked'if checked else '')+'><span>'+text+'</span></label>'
def row(names,data):
 return '<div class="table"><table><thead><tr>'+''.join('<th>'+s+'</th>'for s in names)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(s)+'</td>'for s in t)+'</tr>'for t in data)+'</tbody></table></div>'
def svg(w,h,data):
 return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{data}</svg>'
def line(pts,col,size=2,more=''):
 return '<polyline points="'+' '.join('%.2f,%.2f'%tuple(p) for p in pts)+f'" fill="none" stroke="{col}" stroke-linejoin="round" stroke-linecap="round" stroke-width="{size}" {more}/>'
def dot(x,y,r,col,edge='white',stroke=2):
 return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" stroke="{edge}" stroke-width="{stroke}" fill="{col}"/>'
def txt(x,y,t,a='middle',col='#64748b',size=13):
 return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{size}" fill="{col}">{t}</text>'
def overlay(a,u,v):
 ang=math.radians(-46 if v=='s'else 0)
 def conv(x):
  return (372+(x[0]*math.cos(ang)+x[1]*math.sin(ang))*920/1026,460+(1414-x[2])*920/1026)
 if a=='K':
  if u=='N':sk=read(W/'neutral.json')['joints']
  else:sk=[[drv[u+side+b]for b in ['Shoulder','UpperArm_1','Forearm_1','Wrist']]for side in 'RL']
 else:
  q=skeleton[a][{'R':'Rq','N':'Uq','U':'U50q'}[u]]
  sk=[q[[57,59,62,65]],q[[31,33,36,39]]]
 out='<g class="bones">'
 for t,c in zip(sk,['#ffcb68','#60f5e2']):
  pts=[conv(x)for x in t]
  out+=line(pts,'#112638aa',11)+line(pts,c,5)+''.join(dot(x,y,8,c,'#183354',3)for x,y in pts)
 out+='</g>'
 if a=='K' and u!='N':
  b=track[u+'D3'];f,e=[conv(b[k])for k in ['fabric','ornament']]
  out+='<g class="marks">'+line([e,f],'white',6)+line([e,f],'#ec414d',3)+dot(*f,9,'#04ab9a')+dot(*e,6,'#e42c49')+'</g>'
 return svg(744,920,out)
colors=dict(body='#bc778b',inner='#008377',coat='#2a478b',lapel='#497dd8',seat='#8562b2',metal='#985f19',pin='#985f19',sash='#5da8c5',silk='#8891ac',inner_trial='#e14245',body_trial='#c28e9b')
def graph(k):
 wide=k[0]=='Z'
 x0,x1,y0,y1=(-90,90,60,170) if wide else (25,175,1225,1385)
 sc=min(480/(x1-x0),460/(y1-y0))
 l=62;bottom=30+(y1-y0)*sc
 def xy(p):return (l+(p[0]-x0)*sc,30+(y1-p[1])*sc)
 d='<defs><clipPath id="bound'+k+'"><rect x="62" y="30" width="'+str((x1-x0)*sc)+'" height="'+str(bottom-30)+'"/></clipPath></defs>'
 for v in range(math.ceil(x0/20)*20,x1+1,20):
  x=xy([v,0])[0]; d+=line([(x,30),(x,bottom)],'#b8cce0' if v==0 else '#e0e7ef',1)+txt(x,bottom+21,v)
 for v in range(math.ceil(y0/20)*20,y1+1,20):
  y=xy([0,v])[1];d+=line([(l,y),(xy([x1,v])[0],y)],'#e0e7ef',1)+txt(49,y+5,v,'end')
 d+=txt(l,17,'D · 前方 ↑' if wide else 'Z · 高度 ↑','start')+txt(xy([x1,0])[0],bottom+42,'X · 左右 / mm' if wide else 'D · 前方 → / mm','end')
 d+=f'<g clip-path="url(#bound{k})">'
 for tag in ['body','inner','coat','lapel','metal','pin','seat','sash','silk','inner_trial']:
  pts=sct[k][tag]
  path=''.join('M%.2f,%.2fL%.2f,%.2f'%(*xy(a),*xy(b))for a,b in pts)
  cls='target' if tag=='inner_trial' else 'ribbons' if tag in ('sash','silk') else 'shell' if tag in ('coat','lapel') else ''
  d+=f'<path class="{cls}" d="{path}" stroke="{colors[tag]}" fill="none" stroke-linecap="round" stroke-width="{3.1 if tag=="inner_trial"else 2.2 if tag in ["body","inner","coat","lapel"]else 1.6}"/>'
 if k=='X0':
  d+='<g class="target">'+''.join(dot(*xy(p),3,'#e14245','white',1)for p in sct['red'])
  y=xy([0,1314])[1];x=xy([101.7,1314])[0];t=xy([115.1,1314])[0]
  d+=line([(x,y),(t,y)],'#d62b42',2)+line([(x,y),(x-30,y-20),(x-99,y-20)],'#d62b42',1.4)+txt(x-91,y-26,'+13.4 mm','start','#d62b42',15)+'</g>'
 if k=='Z1314':
  d+='<g class="target">'+line([xy((30,112.7)),xy((54,137)),xy((85,137))],'#cc3751',1.25)+txt(xy((85,137))[0],xy((85,137))[1]-6,'触及领内侧','end','#cc3751')+'</g>'
 return svg(570,round(bottom+54),d+'</g>')
leg=''.join(f'<span><b style="background:{colors[i]}"></b>{j}</span>'for i,j in [('body','人体'),('inner','白裙'),('inner_trial','试推后的白裙'),('coat','蓝外衣'),('lapel','翻领'),('metal','金属'),('seat','支托'),('sash','浅蓝带'),('silk','白丝带')])
def block(group,idx,cls,body,init=0):
 return f'<div data-g="{group}" data-i="{idx}" class="{cls}" '+('hidden' if idx!=init else '')+'>'+body+'</div>'

style="""*{box-sizing:border-box}body{background:#f1f4f8;color:#1c3047;font:16px/1.75 "Microsoft YaHei","PingFang SC",sans-serif;margin:0;font-variant-numeric:tabular-nums}main{max-width:1160px;margin:auto;padding:22px 28px 46px}header{background:#162c49;color:white;padding:32px 38px;border-radius:20px}h1,h2,h3{line-height:1.32;margin:0 0 14px;letter-spacing:.01em}h1{font-size:clamp(27px,4vw,40px)}h2{font-size:25px}h3{margin:24px 0 10px;font-size:19px}header p{max-width:900px;color:#dceaf3;margin:0 0 16px}small,.small,figcaption{font-size:13px;color:#53677d}header small{color:#8de3d1;letter-spacing:2px;display:block;margin-bottom:13px}a{color:#cae4ff;margin-right:18px;font-size:14px;text-underline-offset:5px}section{border:1px solid #dae2eb;padding:28px;background:#fff;margin-top:18px;border-radius:18px}h2 i{font:600 18px Georgia;color:#13837f;margin-right:12px}p{margin:10px 0 16px}b,strong{color:#114770}.tri,.two,.quad,.graphs{display:grid;gap:14px;grid-template-columns:repeat(3,minmax(0,1fr));align-items:start}.two,.graphs{grid-template-columns:1fr 1fr}.quad{grid-template-columns:repeat(4,minmax(0,1fr))}.graphs{align-items:center}.graphs>div{min-width:0}.img{position:relative;overflow:hidden;border-radius:10px;background:linear-gradient(150deg,#e3ecf7,#b7c7d9)}figure{margin:0;text-align:center}img,svg{display:block;width:100%;height:auto}.img svg{position:absolute;inset:0}figcaption{padding:7px 0 2px}.small{line-height:1.65}.legend,.switches,.controls{display:flex;align-items:center;flex-wrap:wrap;gap:7px 14px}.legend{font-size:13px;margin:12px 0}.legend b{display:inline-block;width:14px;height:4px;border-radius:2px;margin-right:5px;vertical-align:middle}.switches{margin:14px 0 12px}.controls{display:inline-flex;gap:0;border-radius:8px;background:#edf2f8;padding:3px}.controls input{position:absolute;opacity:0;width:1px}.controls span,.sw span{display:inline-block;padding:5px 13px;color:#3d5671;border-radius:6px;cursor:pointer;font-size:14px}.controls input:checked+span,.sw input:checked+span{color:white;background:#1b4c70}.controls input:focus-visible+span,.sw input:focus-visible+span{outline:2px solid #009b84}.sw input{position:absolute;opacity:0}.sw span{background:#eff3f6}.sw input:checked+span:before{content:'✓ '}.sw input:checked+span{background:#117d77}.table{overflow:auto;margin:12px 0}table{border-collapse:collapse;width:100%;text-align:left;font-size:14px}th,td{padding:10px 13px;border-bottom:1px solid #dee6ef}th{background:#ecf2f9;color:#425775;font-weight:600}td:first-child{font-weight:600}tr:last-child td{border:0}.note{background:#ecf7f5;border-left:3px solid #1b9886;padding:14px 17px;margin:15px 0 3px;font-size:15px}.red{color:#c52642}summary{cursor:pointer;color:#1b5a82;font-size:15px}details{margin-top:16px}footer{padding:16px 5px}body:not(.skel) .bones,body:not(.spot) .marks,body:not(.targeton) .target,body:not(.shellon) .shell,body:not(.rib) .ribbons,[hidden]{display:none!important}.graphs svg{background:#f8fafc;border-radius:10px}.lean{font-size:14px;color:#435874}.half{max-width:700px}.diag{margin:0 0 6px;font-weight:600;color:#233e5f}.vcol{background:#edf3f9;padding:15px 18px;border-radius:10px}.vcol p{margin:5px 0}.graphs figure{width:100%}.sidecaption{margin-top:0}.fr{float:right;color:#137570;font-size:14px} @media(max-width:720px){main{padding:9px}section,header{padding:17px 13px;border-radius:12px}body{font-size:15px}h2{font-size:21px}.quad{grid-template-columns:1fr 1fr}.graphs{grid-template-columns:1fr}.tri,.two,.quad{gap:6px}figcaption{font-size:12px}.tri{overflow-x:auto;grid-template-columns:repeat(3,minmax(154px,1fr))}th,td{padding:7px;font-size:13px}.controls span,.sw span{font-size:13px;padding:5px 8px}a{display:inline-block;margin:4px 10px 4px 0}}@media print{header{color:#20344f;background:white;padding:16px}header p,header a,header small{color:#20344f}section{break-before:page;border:none;padding:10px}section:first-of-type{break-before:auto}body{font-size:13px}figure,.table{break-inside:avoid}.img{background:#d6e2ef}main{padding:0}}"""
doc=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>基石少女 · V52.8 侧影与举臂复核</title><style>'+style+'</style><body class="spot targeton shellon"><main>']
add=doc.append
add("""<header><small>基石少女　 /　V52.8　 ·　静态几何复核</small><h1>胸前的弧线与举臂时的肩扣</h1>
<p>建议保留 C3 的浅弧和 D3 的浮雕。胸前上半段的白裙可以更舒展，星冠另调安装角。举臂时，右肩钩需要跟住翻领与袖根交界，左侧白章需要跟住袖面的变形。</p>
<nav><a href="#shape">侧影与视频</a><a href="#cut">红线剖面</a><a href="#rig">三套骨架</a><a href="#hook">悬空定位</a><a href="#next">调整顺序</a></nav></header>
<section id="shape"><h2><i>01</i>侧影要看三层</h2>
<p>工程中的 D3 用的是 C2 弧度。本页把 C3 与 D3 临时合在同一件胸扣上，保留原白裙、外衣和饰带。切换视角，看从白裙到翻领、再到胸扣的轮廓如何接续。</p>""")
add('<div class="switches">'+tab('angle',['正侧 90°','斜侧 45°'],0)+'</div>')
for j,ang in enumerate(['r90','r45']):
 add(block('angle',j,'tri',''.join(photo(W/(p+'-'+ang+'.webp'),l)for p,l in [('white','白裙单穿'),('bare','加蓝衣 · 隐去胸扣与飘带'),('R','C3 + D3 · 完整穿衣')])))
add("""<p class="note">白裙上段的线条比较直，前凸集中在较低的位置。加上蓝衣后，领口下方的轮廓转折更明显。希望把转折摊开，可以把中上段做得圆顺，同时保留腰线和下端起伏。</p>
<h3>《下载（6）》能支持哪些判断</h3><div class="quad">""")
for i,t in enumerate(['4.17 s · 右肩扣位置','4.50 s · 翻领向中间收束','5.35 s · 俯看白裙与胸扣','6.02 s · 两人同框']):add(photo(i,t))
add("""</div><p>右肩的金属环搭在蓝色翻领下缘，弯钩向下垂。前胸的蓝领从两侧往扣环收拢，白裙从领口连续延伸到星冠背后。保留这两条关系，比把金属的每个点都贴死更重要。</p>
<p class="small">全片约 7.68 秒。基石少女清晰入镜时以正面和斜前俯视为主，没有可用于标定的正侧位，也没有双臂过顶动作。上排是模型正交实渲，下排是视频原帧。侧面形态另参考此前提供的侧视截图，不能从视频直接读出毫米值。</p></section>
<section id="cut"><h2><i>02</i>中央纵剖的红线，落到横剖会怎样</h2>
<p>红线从现有白裙上边界附近起笔，下端又回到白裙附近。这里按穿衣后的白裙表面来试算。侧面看到的外轮廓还包含两侧体积和外衣，不能直接用中央一条线替代。</p>""")
add('<div class="switches">'+tab('cut',['中央 X = 0','侧移 X = 30','横切 Z = 1314','横切 Z = 1300'],0)+sw('targeton','红线试推',True)+sw('shellon','外衣与翻领',True)+sw('rib','飘带')+'</div><div class="legend">'+leg+'</div>')
cap=['圆点是从原图估读的红线，红色实线是实际网格试推结果。','离开中线 30 mm，白裙也会进入翻领的空间。','横向衰减过快会让白裙正中比两侧更凸，翻领内侧也会发生相交。','白裙的试推线越过蓝外衣内折，需给布料重新留出空间。']
add('<div class="graphs"><div>')
for i,k in enumerate(['X0','X30','Z1314','Z1300']):add(block('cut',i,'',f'<figure>{graph(k)}<figcaption>{cap[i]}</figcaption></figure>'))
add('</div><div><h3>白裙中央需要前移多少</h3>')
add(row(['高度 Z','现有深度','红线深度','约需前移'],[['1350','74.9','78.0','3 mm'],['1340','85.4','92.9','8 mm'],['1323','96.8','109.7','13 mm'],['1314','101.7','115.1','13 mm'],['1300','110.4','122.7','12 mm'],['1280','125.5','128.9','3 mm'],['1260','129.8','130.9','1 mm']]))
add("""<p class="small">单位均为 mm。D 表示向前的深度。手绘粗线按 4.5 像素/mm 估读，目标误差约 1–2 mm。图中人体线保持现状，试推只显示白裙变化。</p></div></div>
<h3>哪些地方改善了，哪些地方会碰到</h3>""")
add(row(['白裙至对应部件','C3 + D3 现状','按红线试推','含义'],[['穿带环','15.30 mm','4.78 mm','中段明显靠近'],['上星尖测点','23.37 mm','20.71 mm','起笔处变化很小'],['固定支托','16.48 mm','6.87 mm','还有安装空间'],['蓝外衣','0.18 mm','73 对三角面相交','需重排内折'],['蓝翻领','3.52 mm','47 对三角面相交','需联动领缘']]))
add("""<p class="note">星尖旁的 36.6 mm 是同高水平距离。表里用的是三维最近距离。适当保留星尖悬挑，在背面调安装角与支座，比继续把上胸推向尖端更自然。</p>
<details><summary>展开试算条件与 C3 + D3 装配检查</summary><p class="lean">在垂臂姿态的原网格上，取目标与白裙中央表面之间的正深度差，横向按 exp[−(X/55)²] 衰减，人体跟随 80%，其余衣层、金属和飘带固定。该比例只用于寻找干涉。白裙在 Z = 1314 处的中央深度从 101.7 增至 115.2 mm，而 X = 30 处从 102.9 增至 112.7 mm，中部隆起反超两边。人体与外衣还有 25 对相交三角面。改为 75% 幅度，白裙与外衣、翻领仍有 36 和 37 对相交。不同网格上的面数不可直接比较严重程度。</p>
<p class="lean">未试推的 C3 + D3 在垂臂、A 字、上举、前倾四个静态姿态下，沿用 V52.8 的胸扣碰撞检查，未检出新增金属部件配对或固定件脱开。试推没有做动力学模拟，图中的红色曲线只用于诊断。</p></details></section>""")
add("""<section id="rig"><h2><i>03</i>三套模型同方向举臂</h2>
<p>每一列采用同一正交相机和画幅。女管理员和小刻按颈根高度归一化，使用各自原始网格与骨权重，保留各自骨长。参考模型以分色突出附件，橙色是臂饰，青色是小刻的衣身挂件。</p>""")
add('<div class="switches">'+tab('face',['正面','右前 46°'],0)+tab('pose',['垂臂','举臂 · 肩根固定','举臂 · 原工程补偿'],2)+sw('skel','骨链')+sw('spot','追踪点',True)+'</div>')
for j,angle in enumerate('fs'):
 val=''
 for i,u in enumerate('RNU'):
  grid=''
  for a,title in zip('KDX',['基石少女','女管理员','小刻']):
   p=(W/f'K-{u}-{angle}.webp' if a=='K'else F/(a+'-'+{'R':'R','N':'U','U':'U50'}[u]+'-'+angle+'.png'))
   grid+=photo(p,title,overlay(a,u,angle))
  val+=block('pose',i,'tri',grid,2)
 add(block('face',j,'',val))
add("""<p class="small">骨链从肩根、肩关节、肘到腕，黄色为角色右臂，青色为左臂。基石少女垂臂与原工程举臂可见红点和绿点，分别标记右肩钩外端与原本最近的翻领布点。二者是投影位置，可能被衣片遮挡。手机可横滑查看三列。</p>
<h3>肩关节中心间距</h3>""")
add(row(['模型','垂臂','同方向举臂，肩根固定','同方向举臂，加入工程补偿'],[['基石少女','201.1 mm','189.3 mm','289.3 mm'],['女管理员','217.4 mm','227.6 mm','327.6 mm'],['小刻','214.1 mm','227.9 mm','327.9 mm']]))
add("""<p>基石少女举臂时的横向增宽主要来自姿态补偿。原脚本在肩部旋转 22° 的同时，把每侧肩根外移 50 mm、上移 2 mm。两套参考的最右列也人为加上同样补偿，供隔离变量，不能视为它们的默认举臂方式。</p>
<div class="two"><div class="vcol"><b>女管理员</b><p>右臂章挂在上臂扭转链。肩根固定时，举臂后臂章中心上移约 203 mm。前胸衣片大部分保持原位。衣物覆盖下的前胸皮肤有裁剪，无法还原完整的人体侧影。</p></div><div class="vcol"><b>小刻</b><p>双侧臂饰跟上臂，右边的中心上移约 94 mm。两侧胸前挂件留在上身骨上。举臂牵动肩部皮肤和袖根，胸前中央大部分采样点仍保持原位。</p></div></div>
<h3>为什么不直接取消 50 mm</h3><div class="two">""")
for v,caption in [('50','原姿态 · 每侧外移 50 mm'),('0','仅取消横移 · 仍保留上移 2 mm')]:add(photo(S/f'UD3-shoulder-{v}.webp',caption))
add("""</div><p class="note">只取消横移时，肩扣至翻领的最近距离仍有 10.54 mm，袖子却开始穿入头发和面部。应先调整锁骨支点、肘部路径和手腕交叠，再逐渐减小额外平移。</p>
<details><summary>查看肩部与衣片位移、姿态重放的限制</summary><p class="lean">采用 V52.8 的垂臂与举臂骨向，重放到女管理员无面具版与小刻 SweetPie 两份 PMX。参考上臂、前臂方向误差小于 0.02°。肩根固定时参考腕点离基石少女原举臂腕点约 70–74 mm，加入平移后仍相差约 28–37 mm。没有运行官方动作、刚体或布料解算。参考模型的头发和衣饰仍可能互相遮挡。</p>""")
add(row(['区域 · 垂臂至举臂','位移中位数','第 95 百分位'],[['基石少女 · 人体前中部','0.0 mm','1.0 mm'],['基石少女 · 白裙前中部','0.0 mm','0.1 mm'],['基石少女 · 翻领前中部','0.0 mm','15.8 mm'],['基石少女 · 右肩皮肤','26.7 mm','92.4 mm'],['女管理员 · 前中衣片','0.0 mm','9.3 mm'],['小刻 · 前中衣片','0.0 mm','9.4 mm'],['小刻 · 前中皮肤','0.0 mm','4.6 mm'],['小刻 · 右肩皮肤','39.2 mm','111.7 mm']]))
add("""<p class="small">基石少女取原工程举臂，参考模型取肩根固定。按各自初始网格选取 |X| &lt; 78、D &gt; 25、1210 &lt; Z &lt; 1335 的前中区域，右肩取 −134 &lt; X &lt; −72、1280 &lt; Z &lt; 1390，单位 mm。不同裁片与采样密度会影响统计，只用于判断牵拉集中在哪里。</p></details></section>
<section id="hook"><h2><i>04</i>红圈里的弯钩为什么留下了</h2><p>右肩钩 0958 的 613 个顶点都绑定在肩部刚性骨上。它旁边的翻领面约 84% 的权重随上臂走。垂臂到举臂，肩骨转了 22°，上臂在世界坐标下转了约 134°。抬高手臂后，原先相邻的布料已经移到钩子上方。</p>""")
add('<div class="switches">'+tab('hw',['右领缘弯钩','左袖白章'],0)+'</div>')
for i,f in enumerate('RL'):
 add(block('hw',i,'tri',''.join(photo(S/f'{u}D3-{f}.webp',t)for u,t in zip('RAU',['自然垂臂','标准 A 字','双臂过顶']))))
add("""<p class="small">局部图采用原 D3。已核对 V52.8 同姿态下的袖子和饰件，切换胸扣候选时这些网格保持一致。</p>
<h3>同一块布料和饰件还在一起吗</h3>
<p>右肩钩外端与原先相邻的那一个翻领点，从 2.19 mm 分离到 77.65 mm。此时钩子距翻领其他位置最近 12.24 mm，距外衣最近 3.47 mm。追踪原点能看出它滑去了哪里，最近距离只能说明周围还有哪些布面。</p>""")
add(row(['饰件与对应衣片','垂臂','举臂','建议'],[['右肩钩 / 翻领','6.96 mm','80.88 mm','锚在领缘与袖根交界'],['右侧吊扣 / 袖面','0.90 mm','11.62 mm','按袖面另设固定点'],['左白章 / 袖面','1.71 mm','25.16 mm','贴合布面变形'],['女管理员右臂章 / 臂侧衣片','5.45 mm','7.36 mm','参考上臂扭转传递'],['小刻右臂饰 / 臂侧衣片','0.33 mm','1.41 mm','参考近袖根的固定方式'],['小刻左臂饰 / 臂侧衣片','3.34 mm','3.56 mm','参考近袖根的固定方式']]))
add("""<p class="small">表中取垂臂时离各自衣片最近的 30 个饰件顶点，按三角面重心坐标追踪同一批布点，列出距离中位数。基石少女使用工程原举臂，参考用肩根固定的重放。这些点是几何代理，未必是原作者预设的缝合位置。曲面和装饰的设计不同，重点看同一行的变化。</p>
<p class="note">如果把右肩钩整件直接改绑上臂，举臂时到翻领最近可降至约 1.35 mm，但到蓝外衣的最近距离随即增至 14.63 mm。更合理的做法是让固定端跟随领缘，金属保持刚性，小钩保留有限摆动。</p>
<details><summary>另一个问题在肩峰与翻领</summary><p>垂臂和 A 字的人体与翻领未检出交叉，举臂时全网格有 234 对三角面相交，其中 165 对在后半侧。旧检查限制在前中区域，只计到 9 对。相交集中在肩部两侧，约 |X| 98–114 mm、Z 1360–1387 mm。这里翻领顶点随上臂的平均权重约 75%，相邻皮肤约 7%。相交面数不代表可见破洞数，应从前后两侧检查抬臂时领缘是否吃进肩膀。</p></details></section>
<section id="next"><h2><i>05</i>建议下一轮先看这三件事</h2>
<h3>先定白裙与蓝衣之间的空间</h3><p>保持下端、腰围和肩宽，分散调整两侧上段体积，白裙跨过中间时保留布面张力。先比较中段前移约 8–10 mm 与接近手绘的 12–14 mm 两档，蓝衣内折和翻领下缘同步重排。每档同时看中央、偏侧和横剖。</p>
<h3>再调胸扣背面</h3><p>固定正面的圆角菱形、翼宽、穿带环与丝带纹样。优先试调星冠背面倾角和支托落点，观察星尖背后的亮缝。让固定处承力，让装饰尖端保留少量间隙。</p>
<h3>最后沿动作路径核对肩部</h3><p>从垂臂过渡到平举、斜上举和过顶，加入单臂挥手与回落。先校正肩肘轨迹和翻领权重，再把硬件固定端挂到局部布面，白章随袖面形变。逐段检查原布点漂移、硬件形状、肩峰接触和头发净空。</p></section>
<footer class="small">V52.8 · Blender 5.3.1　｜　临时组合与静态复核，未保存对母版的修改。视频帧取自《下载 (6).mp4》。参考为原 PMX 网格重定向分色图。几何读数仅对应本次测试姿态。</footer></main>
<script>
function refresh(){
 for(const g of document.querySelectorAll('[data-g]')){
 const r=document.querySelector('input[name="'+g.dataset.g+'"]:checked')
 g.hidden= r && r.value!==g.dataset.i
 }
 for(const x of document.querySelectorAll('.sw input')) document.body.classList.toggle(x.id,x.checked)
}
document.addEventListener('change',refresh);refresh()
</script></body></html>""")
path=O/'基石少女-V52.8-侧影与举臂复核.html'
path.write_text(''.join(doc),encoding='utf8')
print(path,path.stat().st_size)
