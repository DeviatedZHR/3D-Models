from section import *
import csv,json
R=base/'Results'
def read(k):
 with (R/(k+'.csv')).open(encoding='utf8')as f:return list(csv.DictReader(f))
s=read('subframes')
cmp=read('comparison')
def n(k):return sum(float(r[k])>0 for r in s)
assert len(s)==1369 and n('base_mid')==58 and n('pose_mid')==0
def slice_pair():
 y,g,v,f,d=actual();z=686.25
 a=slice2d(v,f,z);b=slice2d(y,g,z);c=slice2d(y+d,g,z)
 def plot(q,name):
  cx,cy=166.5,-108.4
  def pt(x):return [180+(x[0]-cx)*9.,134-(x[1]-cy)*9.]
  def trace(t,col,w):
   path=''
   for i,j in t:
    if max(i[0],j[0])<cx-21 or min(i[0],j[0])>cx+21 or max(i[1],j[1])<cy-16 or min(i[1],j[1])>cy+16:continue
    path+='M%.2f,%.2fL%.2f,%.2f'%(*pt(i),*pt(j))
   return '<path d="'+path+'" fill="none" stroke="'+col+'" stroke-width="'+str(w)+'" stroke-linecap="round"/>'
  marks=hits(a,q)
  top='<svg role="img" aria-label="'+name+'" viewBox="0 0 360 268" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="'+name+'" width="45" height="45" patternUnits="userSpaceOnUse"><path d="M45 0H0V45" fill="none" stroke="#dbe6eb" stroke-width="1.1"/></pattern></defs><rect width="360" height="268" fill="url(#'+name+')"/>'
  dots=''.join('<circle cx="%.2f" cy="%.2f" r="5" stroke="#cb3e2f" stroke-width="2.6" fill="#fff"/>'%tuple(pt(i)) for i in marks)
  return top+trace(a,'#be762b',2.4)+trace(q,'#2465bc',2.6)+dots+'<path d="M14 242v6H59v-6" fill="none" stroke="#516274" stroke-width="1.5"/><text x="21" y="237" font-size="11" fill="#516274">5 mm</text></svg>'
 assert len(hits(a,b))==4 and len(hits(a,c))==0
 return plot(b,'before'),plot(c,'after')
def table():
 t=''
 for a in cmp:
  if a['key']=='nedoFull':continue
  key=a['key']
  cls='good' if key=='pose' else ('primary' if key in ['nedoThird','ppfThird','baseline']else 'extra')
  t+='<tr class="'+cls+'"><th>'+a['label']+'</th>'
  for k in ['proxy_layer','proxy_middle','white_blue','blue_middle','self_intersection','body','peak','seconds']:
   x=a[k]or'—'
   t+='<td'+(' class="warn"'if k in ['white_blue','blue_middle','self_intersection','body']and x not in ['0','—'] else '')+'>'+x+'</td>'
  t+='</tr>'
 return t
def plot():
 rows=[[float(r[k]) for k in ['t','base_vf','pose_vf','base_mid','pose_mid','peak_mm']]for r in s if 140<=float(r['t'])<=168]
 def coord(x,y):return 53+(x-140)/28*782,218-y*51
 plot=''
 for j in range(4):
  y=coord(140,j)[1];plot+=f'<path d="M53 {y}H835" stroke="#dae4e9"/><text x="33" y="{y+4}" text-anchor="end">{j}</text>'
 for i in range(140,169,4):
  x=coord(i,0)[0];plot+=f'<text x="{x}" y="241" text-anchor="middle">{i}</text>'
 plot+='<path d="M53 167H835" stroke="#bc6d52" stroke-dasharray="4 4"/>'
 for i,col in [(1,'#ad6635'),(2,'#13766e')]:
  pts=' '.join('%.2f,%.2f'%coord(r[0],r[i])for r in rows)
  plot+=f'<polyline points="{pts}" stroke="{col}" fill="none" stroke-width="2.8" stroke-linejoin="round"/>'
 return plot,json.dumps(rows,separators=(',',':'))
b,a=slice_pair();chart,data=plot()
content=(base/'report.html.in').read_text('utf8')
for key,val in [('BEFORE',b),('AFTER',a),('PLOT',chart),('DATA',data),('TABLE',table())]:
 content=content.replace('[[%s]]'%key,val)
assert '[[BEFORE]]' not in content and '[[DATA]]' not in content
(base/'基石少女-V54.1-开源布料实测.html').write_text(content,encoding='utf8')