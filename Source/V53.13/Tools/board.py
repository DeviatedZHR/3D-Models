from pathlib import Path
import base64,json,sys
from html import escape
import numpy as np
import seat13,skin13panel,profile13,show13,ref13,heat13
R=Path(__file__).resolve().parents[1]
read=lambda x:json.loads((R/'Audit'/(x+'.json')).read_text('utf8'))
data=read('readback');sub=read('substrain')
def bits(s):return 'data:image/webp;base64,'+base64.b64encode(s.read_bytes()).decode()
def stat(s,lab,fn):
 a=np.array(data[s][lab][fn][130:]);i=abs(a).argmax()
 return ((f'{abs(a[i]):.3f}×'if fn=='max' else f'{abs(a[i])*100:.2f}%')+' <small>F'+str(i+130)+'</small>')
def table(rows):
 return '<table>'+''.join('<tr>'+''.join(('<th>' if i==0 else '<td>')+str(c)+('</th>' if i==0 else '</td>') for c in row)+'</tr>' for i,row in enumerate(rows))+'</table>'
def summary():
 t=[['测量项','白裙 · Z1','白裙 · A1','外衣 · Z1','外衣 · A1']]
 for name,key in [('纵向总长偏差','V'),('单条纵线最大偏差','Vabs'),('横向总长偏差','H'),('单条横线最大偏差','Habs'),('局部边长比','max')]:
  t.append([name]+[stat(s,n,key) for n in ['Dress','0940']for s in ['Z1','A1']])
 return table(t)
def span():
 t=[['衣层','Z1 · 整帧与子帧','A1 · 整帧与子帧','A1 · 全部边含短边']]
 for label,name in [('Dress','白裙'),('0940','蓝外衣'),('0973','安全裤')]:
  def peak(s,key):
   val,k=max((q[label][key],float(f)) for f,q in sub[s].items())
   return f'{val:.3f}× <small>F{k:g}</small>'
  t.append([name,peak('Z1','max'),peak('A1','max'),peak('A1','all')])
 return table(t)
def cards():
 db=read('ref12')
 rows=[['腰臀高度带','局部边长比 P95','拉伸面积占比','横向弧长变化']]
 for key,name in [('Di','女管理员 · 内衫'),('Xs','小刻 · 短裤'),('Z1i','Z1 · 白裙'),('A1i','A1 · 白裙'),('Z1o','Z1 · 外衣'),('A1o','A1 · 外衣'),('Z1s','Z1 · 安全裤'),('A1s','A1 · 安全裤')]:
  e=db[key];rows.append([name,"%.3f×"%e['p95'][160],"%.1f%%"%(e['excess'][160]*100),"%+.2f%%"%((e['H'][160]-1)*100)])
 return table(rows)
def graph():
 def panel(key,title,lim,unit):
  p=['<svg viewBox="0 0 540 215" role="img" aria-label="'+title+'"><text x="14" y="23" font-size="16" font-weight="650">'+title+'</text>']
  X=lambda f:48+(f-130)*11.35
  Y=lambda r:180-135*r/lim
  for h in np.linspace(0,lim,4):
   y=Y(h);p.append(f'<path d="M48 {y:.1f}H515" stroke="#d9e3ea"/><text x="40" y="{y+4:.1f}" text-anchor="end">{h*100:.1f}%</text>')
  for f in [130,140,150,160,170]:
   x=X(f);p.append(f'<text x="{x}" y="201" text-anchor="middle">F{f}</text>')
  for s in ['Z1','A1']:
   for n,col in [('Dress','#05776b'),('0940','#475ba9')]:
    d=' '.join(('M' if i==130 else 'L')+'%.1f,%.1f'%(X(i),Y(abs(data[s][n][key][i])))for i in range(130,172))
    dash='stroke-dasharray="5 5" opacity=".60"'if s=='Z1'else ''
    p.append(f'<path d="{d}" stroke="{col}" fill="none" {dash} stroke-width="2.6" stroke-linejoin="round"/>')
  return ''.join(p)+'</svg>'
 return panel('V','纵向总长偏差',.012,'')+panel('H','横向总长偏差',.045,'')
pics={0:'坐稳侧面',1:'坐稳斜前',2:'坐稳斜后',3:'坐稳正面',4:'半蹲',5:'起身初段',19:'坐姿全身',22:'灰模与安全裤',23:'单层白裙',24:'屈髋灰模',25:'后腰与裤口',26:'俯视髋部',27:'内裙后片',28:'外衣后片',29:'后侧下摆',30:'站姿侧面',31:'站姿斜后',32:'站姿背面',33:'站姿全身',34:'屈髋初段',35:'离座',36:'接触座面',37:'屈髋后幅',38:'起身前幅',39:'落座裤口',40:'坐稳裤口'}
frames=[160]*4+[150,163]+[160]*9+[171]*4+[144,165,157,144,165,157,160]
assert len(frames)==len(pics)
imageData=[[j,f,t,bits(R/'Review'/f'Z1-d{j}.webp'),bits(R/'Review'/f'A1-d{j}.webp')]for (j,t),f in zip(pics.items(),frames)]
def render():
 assert data['dif']['control']==data['dif']['body']==0
 assert len(read('A1sub')['rows'])==459 and not read('A1sub')['issues']
 assert not read('Z1sub')['issues'] and len(read('A1arm')['rows'])==63 and not read('A1arm')['issues']
 assert len(sub['Z1'])==len(sub['A1'])==329
 page=(R/'Tools/ui13.txt').read_text('utf8')
 for k,v in [('skin',skin13panel.html()),('seat',seat13.html()),('heat',heat13.heat()),('summary',summary()),('graph',graph()),('span',span()),('cards',cards()),('images',json.dumps(imageData,ensure_ascii=False)),('show',show13.html()),('reference',ref13.html()),('profile',profile13.html())]:page=page.replace('%%'+k+'%%',v)
 assert '%%' not in page
 (R/'Delivery/基石少女-V53.13-衣裙与贴合复核.html').write_text(page,'utf8')
 (R/'Temp/model.html').write_text(page,'utf8')
 print('HTML',len(page))
if __name__=='__main__':render()
