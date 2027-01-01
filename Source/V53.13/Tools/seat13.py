from pathlib import Path
import numpy as np,json,base64,zlib,struct
R=Path(__file__).resolve().parents[1]
d=json.loads((R/'Audit/rear.json').read_text('utf8'))
levels=[1,2,3,5,10]
def grid(s,a=None):
 if a is None:a=np.load(R/f'Temp/seat{s}.npy')

 # Indexed scalar map, 0.5 mm per sample, posterior at top
 p=np.searchsorted(levels,a[::-1]).astype('u1')
 n=lambda x:struct.pack('>I',x)
 chunk=lambda k,data:n(len(data))+k+data+n(zlib.crc32(k+data))
 head=struct.pack('>IIBBBBB',960,580,8,3,0,0,0)
 lut=bytes.fromhex('0d4f51 19887b 69baac a7cfd2 c8d8e4 f3f6f9')
 raw=b''.join(b'\0'+r.tobytes() for r in p)
 b=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',head)+chunk(b'PLTE',lut)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
 return 'data:image/png;base64,'+base64.b64encode(b).decode()
def track():
 out=['<article><h2>后幅随动作的变化</h2><p>白裙用青色，外衣用蓝色。实线是 A1，虚线是 Z1。每条曲线取后幅同一批边，从 F130 交臂末段跟踪到 F171 站稳。</p><div class="charts">']
 for title,k,mn,mx,unit in [('折角 P95','crease95',0,60,'°'),('局部边长比 P95','p95',.96,1.56,'×')]:
  x=lambda i:53+(i-130)*11.1
  y=lambda h:181-133*(h-mn)/(mx-mn)
  out.append(f'<svg viewBox="0 0 540 215"><text x="8" y="23" font-size="16" font-weight="650">{title}</text>')
  for h in np.linspace(mn,mx,4):
   out.append(f'<path d="M53 {y(h)}H510" stroke="#d9e3ea"/><text x="46" y="{y(h)+4}" text-anchor="end">{h:g}{unit}</text>')
  for f in [130,140,150,160,170]:out.append(f'<text x="{x(f)}" y="203" text-anchor="middle">F{f}</text>')
  out.append(f'<path d="M{x(160)} 44V181" stroke="#a98a56" stroke-dasharray="4 4"/>')
  for s in d:
   for n,col in [('Dress','#05776b'),('0940','#475ba9')]:
    xy=' '.join(f'{x(i):.1f},{y(d[s][n][str(i)][k]):.1f}'for i in range(130,172))
    dash='stroke-dasharray="4 5" opacity=".62"'if s=='Z1'else ''
    out.append(f'<polyline points="{xy}" stroke="{col}" stroke-width="2.5" stroke-linejoin="round" fill="none" {dash}/>')
  out.append('</svg>')
 return ''.join(out)+'</div></article>'
def slider():
 data=(R/'Audit/seatframes.json').read_text('utf8')
 return '''<script>(()=>{const a='''+data+''',el=x=>document.getElementById('seat-'+x),s=el('step'),pan=el('maps').querySelectorAll('.panel'),tab=el('data').querySelectorAll('tr');
 const num=v=>(Math.round((v+1e-7)*100)/100).toFixed(2);
 function run(t){s.value=t;el('t').textContent='F'+a.Z1[+s.value].frame;['Z1','A1'].forEach((k,i)=>{
 const d=a[k][+s.value];pan[i].querySelector('img').src=d.map;
 pan[i].querySelector('span').textContent='≤ 2 mm　'+num(d.areas[1])+' cm²';
 d.areas.forEach((u,j)=>tab[i+1].cells[j+1].textContent=num(u));
 el(k).textContent=k+'　白裙 '+num(d.min[0])+' mm　外衣 '+num(d.min[1])+' mm';})}
 el('prev').onclick=()=>run(+s.value-1);el('next').onclick=()=>run(+s.value+1);el('zero').onclick=()=>run(16);s.oninput=()=>run(+s.value);run(16)})();</script>'''
def html():
 def t(rows):return '<table>'+''.join('<tr>'+''.join(f'<{k}>{c}</{k}>' for c in row)+'</tr>'for i,row in enumerate(rows)for k in ['th' if not i else 'td'])+'</table>'
 def metric(key,unit):
  return [f"{v*100:.2f}%" if unit=='%' else f'{v:.3f}×' if unit=='×' else f'{v:.2f}'+unit for n in ['Dress','0940']for s in d for v in [d[s][n]['160'][key]]]
 panel=''.join(f'<div class="panel"><strong>{s}　{lab}<span style="float:right">≤ 2 mm　{d[s]["seat"][1]:.2f} cm²</span></strong><img src="{grid(s)}" alt="{s} 座面高度图" style="display:block;width:100%"></div>' for s,lab in zip(d,['对照','调整后']))
 legend=''.join(f'<span style="display:inline-block;margin-right:18px"><i style="display:inline-block;width:16px;height:12px;border-radius:2px;background:#{c}"></i> {v} mm</span>'for v,c in zip(['≤ 1','1–2','2–3','3–5','5–10'],['0d4f51','19887b','69baac','a7cfd2','c8d8e4']))
 areas=t([['投影并集','≤ 1 mm','≤ 2 mm','≤ 3 mm','≤ 5 mm','≤ 10 mm']]+[[s+' · cm²']+[f'{x:.2f}'for x in d[s]['seat']]for s in d])
 rows=[['后幅 · 坐稳','白裙 Z1','白裙 A1','外衣 Z1','外衣 A1']]
 for title,k,u in [('折角均值','creaseMean','°'),('折角 P95','crease95','°'),('大于 45° 的边长占比','sharp','%'),('局部边长比 P95','p95','×'),('局部边长比峰值','peak','×'),('拉伸超过 20% 的面积占比','excess','%'),('最小座面间距','zmin',' mm')]:rows.append([title]+metric(k,u))
 return f'''<article><div class="badge">F158–161　/　后幅 · 座面俯视</div><h1>裙摆如何靠近和离开座面？</h1>
 <p>白裙和外衣一起计算，每个位置取更靠近座面的一层。上方为身体后方。深色区域距离座面更近。两版在 F159.375 至 F160.125 均有布料进入 2 mm 范围。</p>
 <div class="row" style="margin:12px 0"><button id="seat-prev">−</button><b id="seat-t" style="min-width:85px">F160</b><input aria-label="座面子帧" type="range" min="0" max="24" value="16" id="seat-step" style="flex:1;accent-color:#146759"><button id="seat-next">＋</button><button id="seat-zero">回到坐稳</button></div>
 <div id="seat-maps" class="pair">{panel}</div><p>{legend}</p><div id="seat-data">{areas}</div>
 <div class="row" style="margin-top:12px"><b>最低点间距</b><span id="seat-Z1"></span><span id="seat-A1"></span></div>{slider()}
 <p class="note">座面高度 515 mm。横向 −240 至 240 mm，前后方向 20 至 310 mm，网格间距 0.5 mm。留白表示超出 10 mm 或无投影。统计的是接近座面的覆盖面积，无法推断接触压力。F160 最小间距保留约 0.48 mm 余量。</p></article>
 {track()}<article><h2>坐稳 F160　·　折角与局部拉伸</h2>{t(rows)}
 <p>白裙后幅的大折角减少，蓝外衣在接近座面处随白裙回落。白裙仍有约一半后幅面积存在超过 20% 的局部伸长。可结合<a href="#heat">拉伸热图</a>和<a href="#profile">连续剖面</a>检查具体部位。</p>
 <p class="note">取初姿三角面重心高度低于 1050 mm、后向坐标大于 20 mm 的区域。折角为邻面法线夹角，限初姿夹角小于 24°、共边大于 3 mm 且两邻面面积均大于 3 mm²。均值按共边长度加权，P95 取第 95 百分位。边长比只统计初始长度大于 1 mm 的边，面内任一有效边伸长超过 20% 即计入该面初始面积。</p></article>'''
