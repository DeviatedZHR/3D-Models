from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]
A=R/'Audit';D=R/'Delivery'
def get(s):return json.loads((A/(s+'.json')).read_text('utf8'))
B,C=get('cuts15B1'),get('cuts15C1')
tags=['B1','C1']
title=['V53.14　/　B1　对照','V53.15　/　C1　候选']
css="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:#edf2f5;color:#16334b;font:28px/1.42 'Microsoft YaHei UI',sans-serif;font-variant-numeric:tabular-nums}
header{padding:33px 46px 32px;background:#112c40;color:#fff;display:flex;align-items:center;justify-content:space-between}
h1{font-size:46px;letter-spacing:1px;font-weight:680;margin:4px 0}
small{font-size:22px;font-weight:600;letter-spacing:.08em;color:#8cd7c9}
header strong{font-size:27px;color:#99d6cf}
main{padding:25px 34px 16px}
.row{display:grid;gap:16px;grid-template-columns:1fr 1fr}
.lab span{display:block;background:#f8fafc;padding:18px 26px;border-radius:14px;color:#385267;font-weight:bold;text-align:center}
.lab span:last-child{background:#d3eee7;color:#125f53}
.block{border-radius:15px;background:white;padding:0;margin:18px 0;overflow:hidden;border:1px solid #d9e1e7}
h2{background:#fbfcfd;font-size:28px;margin:0;padding:15px 24px;display:flex;justify-content:space-between}h2 em{font-style:normal;color:#507084;font-weight:500;font-size:25px}
figure{margin:0;background:radial-gradient(#fff,#e5ebf3);overflow:hidden}
img{width:100%;height:100%;object-fit:contain;display:block}
aside{background:#fff;border-left:8px solid #288279;border-radius:10px;padding:19px 27px;margin:18px 0 0;font-size:26px;color:#304e62}
p{margin:8px 0 0}b{color:#12665b}
footer{font-size:22px;color:#536b7e;margin:20px 0 8px}
</style>"""
def pair(k,f,h,s=1,pos='50% 50%'):
 def url(t):return '../Review/'+(f'show{t}-t{f[1:]}.webp' if str(f).startswith('t') else f'{t}-{f}.webp')
 return '<div class="row">'+''.join(f'<figure style="height:{h}px"><img style="transform:scale({s});transform-origin:{pos}" src="{url(t)}"></figure>'for t in tags)+'</div>'
def line(label,cap,i,h,zoom=1,pos='50% 50%'):
 return f'<div class="block"><h2>{label}<em>{cap}</em></h2>'+pair(label,i,h,zoom,pos)+'</div>'
def page(k,name,h,rows,note,meta='同人体　·　同动作　·　同机位'):
 html=css+f'<header><div><small>基石少女　/　外衣贴合与灰模结构　　V53.15</small><h1>{name}</h1></div><strong>{k:02d}　/　08</strong></header><main><div class="row lab">'+''.join(f'<span>{t}</span>' for t in title)+'</div>'+rows+'<aside>'+note+'</aside><footer>'+meta+'　　|　　工程测试动作，非原生游戏动作</footer></main></html>'
 (R/'Temp'/f'phone{k}.html').write_text(html,'utf8')
 cfg.append(dict(id=k,name=f'{k:02d}-{name}.png',height=h))
cfg=[]
page(1,'全身立姿前侧背',2460,''.join(line(n,'F171　'+a,t,551)for n,a,t in [('正面','0°','t0'),('侧面','90°','t90'),('背面','180°','t180')]),'<b>观察外轮廓</b>　保留原有露肩、翻领、宽袖和深蓝配色。重点查看前片收拢后，侧腰与后摆是否仍然连续。')
def stat(c,n):return c['dist']['171']['outer'][n]
def statstr(n,i):return ' → '.join(f'{stat(q,n)[i]:.2f}'for q in [B,C])
page(2,'外衣前片与举臂肩袖',2220,line('胸腹至腰线','F171　站姿',16,477,1.08)+line('双侧肩袖','F037　举臂',17,477)+line('腋下与上臂','F037　斜前',9,477,1.12,'70% 47%'),f'<b>蓝外衣至白搭</b>　站姿前片中位 {statstr("front",1)} mm，P90 为 {statstr("front",2)} mm。<p>侧腰至腋下超 20% 拉伸的面积从 82.28% 升至 86.67%，前片改善未覆盖侧片。</p>')
page(3,'屈膝坐稳与起身',2340,line('屈膝','F150',18,520)+line('坐稳','F160',19,520)+line('起身','F165',20,520),'<b>保留原裙长</b>　对照前腰、髋膝与后幅轮廓。相同座面与动作下比较，不代表任意椅高和动作都能复现。')
page(7,'灰模结构与折返细节',2240,line('前片与翻领','F171　斜前',11,473,1.06)+line('交臂与袖根','F130　斜前',22,473)+line('腰与扣饰','F171　灰模',25,473,1.12),'<b>重点看高光是否连续</b>　保留扣饰、缎带与翻领原设计。首末行用统一灰材质临时渲染，工程原材质保持不变。')
import numpy as np
jump=get('jump15')
def patch(v,i):
 d=np.load(R/'Temp'/f'jump{v}{i}.npz')
 p=d['p'];f=d['f']
 x=310+15*(p[:,0]+3);y=214-15*(p[:,2]-1178)
 c=f[np.argsort(p[f,1].mean(1))[::-1]]
 lines=''
 assert set([509,506]).issubset(set(f.ravel()))
 for tri in c:
  lines+='<path fill="#e5f0f7" stroke="#8ca6bb" stroke-width="1.45" d="M'+' L'.join(f'{x[q]:.2f},{y[q]:.2f}'for q in tri)+' Z"/>'
 m,n=509,506
 lines+=f'<path stroke="#c54427" stroke-width="9" d="M{x[m]},{y[m]} L{x[n]},{y[n]}"/>'
 for j in [m,n]:lines+=f'<circle cx="{x[j]}" cy="{y[j]}" r="7" fill="#b82f18" stroke="white" stroke-width="2"/>'
 dist=next(t[1][0] for t in jump[v] if t[0]==i/8)
 return f'<div><svg viewBox="0 0 630 430" style="width:100%;background:#f8fbfe">{lines}<path stroke="#11415d" stroke-width="4" d="M25,396 H100"/><text x="110" y="404" font-size="21" fill="#11415d">5 mm</text></svg><div style="text-align:center;color:#ae371f;font-size:35px;font-weight:bold;padding:8px">{dist:.3f} mm</div></div>'
def crop(i):
 return f'<div class="block"><h2>F{i/8:.3f}<em>开襟内缘　·　同尺度正投影</em></h2><div class="row">'+''.join(patch(t,i)for t in tags)+'</div></div>'
def series(v):
 d=[r for r in jump[v] if 144<=r[0]<=146]
 pts=' '.join(str(65+250*(f-144))+','+str(300-28*e[0]) for f,e,_ in d)
 txts=''
 for j in (0,5,10):
  txts+=f'<path d="M65,{300-j*28} h500" stroke="#bbcddd"/><text x="20" y="{308-j*28}" fill="#50677b">{j}</text>'
 for j in (144,145,146):txts+=f'<text x="{65+250*(j-144)}" y="340" text-anchor="middle" fill="#50677b">F{j}</text>'
 return f'<div><svg viewBox="0 0 630 370" style="width:100%;font-size:24px">{txts}<polyline points="{pts}" fill="none" stroke="#0d7769" stroke-width="6"/>'+''.join(f'<circle cx="{65+250*(f-144)}" cy="{300-28*e[0]}" r="5.5" fill="#0d7769"/>' for f,e,_ in d)+'</svg></div>'
curve='<div class="block"><h2>边长变化　·　mm<em>每 1/8 帧回读一次</em></h2><div class="row">'+''.join(series(v)for v in tags)+'</div></div>'
page(8,'开襟短边的子帧跳变',2270,crop(1161)+crop(1162)+curve,'<b>未通过　·　边长连续性</b>　红色标记蓝衣同一条短边。相邻采样间 C1 突变 6.578 mm，B1 变化不足 0.001 mm。<p>线框仅投影蓝衣局部，数字为三维实长。需先复核跨面投影与开襟锚点。</p>','求值索引 509–506　·　局部裁片')
(R/'Temp/phone.json').write_text(json.dumps(cfg,ensure_ascii=False),'utf8')
