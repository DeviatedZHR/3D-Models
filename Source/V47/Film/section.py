"""Diagnostic YZ sections in a gravity-aligned space. Topological cuts use decoded WebGL vertices."""
from pathlib import Path
import sys,json,numpy as np
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'Engine'))
from skin import *
a=read('seat')
r,b=matrices(a)
U=np.array([15,63,106,116,124]);src=np.load(p/'Body/support.npz')
sections={}
S=src['pos'];inds=src['ids'];W=src['weights'];garments=[559,849,850,940,944,946]
def read_layer(tag):
 buf=gzip.decompress((assets/tag/'seat-pose.gz').read_bytes())
 for file in ['pose','collision']:
  buf=gzip.decompress((assets/tag/('seat-'+file+'.gz')).read_bytes())
  h=4+int.from_bytes(buf[:4],'little')
  for group,name,rows,n in json.loads(buf[4:h])[2]:
   j=np.frombuffer(buf,'<u4',n,h);h+=4*n
   yield int(name[-4:]),rows,j,np.frombuffer(buf,'<i2',n*len(rows)*3,h).reshape(-1,n,3)*1.e-5
   h+=n*len(rows)*9
def cut(f,x,d,h):
 q=x[f]
 g=q[:,:,0]-h
 choose=(g.min(1)<0)&(g.max(1)>=0);q=q[choose];g=g[choose]
 s=[]
 for k in range(3):
  k2=(k+1)%3
  hit=(g[:,k]<0)!=(g[:,k2]<0)
  t=g[hit,k]/(g[hit,k]-g[hit,k2])
  s.extend(zip(np.flatnonzero(hit),(1-t[:,None])*q[hit,k,1:]+t[:,None]*q[hit,k2,1:]))
 s.sort(key=lambda a:a[0])
 if not s:return []
 return np.around(np.array([z for _,z in s]).reshape(-1,4)*1000,2).tolist()
fdata=np.load(p/'Engine/seat.npz')
for tag in ['v45','lab']:
 layers=list(read_layer(tag))
 for i in U:
  Z={k:skin(r[i:i+1],b[i:i+1],k)[0] for k in garments}
  for k,rows,j,d in layers:
   if k in Z and i in rows:Z[k][j-sel(k).start]+=d[rows.index(i)]
  if tag=='lab':
   T=0.
   for l in range(4):
    idx=inds[:,l]
    T+=W[:,l,None]*(np.einsum('nab,nb->na',r[i,idx],S-bind[idx])+b[i,idx])
   Z[971]=T
  ax=b[i,101]-b[i,109];ax[2]=0.;ax/=np.linalg.norm(ax)
  rot=np.stack([ax,[-ax[1],ax[0],0],[0.,0.,1.]],1)
  for h in [-.09,0.,.09]:
   shell={k:cut(tris(k) if k!=971 else src['faces'],(X-b[i,1])@rot,i,h) for k,X in Z.items()}
   sections['%s/%s/%s'%(tag,i+1,int(h*1000))]=[shell,round(float(fdata['estimated_seat_plane'][i]-b[i,1,2])*1000,1),float(fdata['seat_contact'][i])]
html="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>坐姿纵剖与支撑 · V46</title><style>
*{box-sizing:border-box}body{max-width:1390px;font:15px/1.6 "Microsoft YaHei",sans-serif;background:#edf3f7;color:#112a46;margin:24px auto;padding:0 3%}h1{font-size:29px;margin:5px 0}p{color:#475f78;margin:6px 0 14px}b{letter-spacing:2px;color:#17796e}header,section,nav{display:flex;gap:9px;flex-wrap:wrap;justify-content:space-between;align-items:center}button{border:1px solid #c0cfdc;border-radius:7px;padding:8px 12px;color:inherit;background:white;font:inherit;cursor:pointer}button.on{background:#183957;color:white}main{display:grid;grid-template-columns:1fr 1fr;gap:15px}article{border:1px solid #d6e1eb;border-radius:15px;background:white;padding:12px 18px}h2{font-size:19px;margin:3px 0}svg{width:100%;display:block}nav{justify-content:start}label{cursor:pointer;padding-right:16px;font-size:14px}input{accent-color:currentColor}#keys{margin:15px 0}footer{background:white;margin:15px 0;border-radius:12px;padding:15px 20px}small{color:#445c76}@media(max-width:850px){main{grid-template-columns:1fr}h1{font-size:23px}}</style>
<header><b>KEYSTONE　 /　46　　结构分析</b><span>CMU　14_32　　·　　单位 mm</span></header><h1>侧向剖切，检查裙摆和身体支撑</h1><p>沿左右髋关节连线选择切面，图中左侧朝向角色前方。每条实线来自实际蒙皮后三角形和切面的交线，勾选图例可单独检查各层。</p>
<section><nav id=frames></nav><nav id=cols></nav></section><nav id=keys></nav>
<main><article><h2>V45　原有衣物与身体</h2><svg viewBox="0 0 584 554" id=v45></svg></article><article><h2>V46　连续内衬与裙片支撑</h2><svg viewBox="0 0 584 554" id=lab></svg></article></main>
<footer><div id=read></div><small>网格间距 50 mm，零点在骨盆骨轴心。该截面仅绘出胸颈、双腿、安全裤、主衣片和新增内衬，不显示手、其他附件和头发。部分原网格留有开放边界。交线重合可能来自衣物层厚或相交，不能仅凭一条线判断表面破损。座面高度从穿戴后的骨盆低点估算，不代表现场实测。</small></footer>
<script>
const S=DATA, colors={559:['胸颈','#916848'],849:['大腿','#966744'],850:['安全裤','#6d478f'],940:['蓝外套','#174c99'],944:['侧裙','#3489cc'],946:['白内裙','#d05031'],971:['新增内衬','#00967d']},$=i=>document.getElementById(i)
let f=64,h=0
function options(dest,v,fn){for(let [x,n] of v){let el=document.createElement('button');el.textContent=n;el.dataset.value=x;el.onclick=()=>{fn(x);draw()};$(dest).append(el)}}
options('frames',[16,64,107,117,125].map(x=>[x,'F'+String(x).padStart(3,'0')]),x=>f=x)
options('cols',[[-90,'角色右 90'],[0,'正中'],[90,'角色左 90']],x=>h=x)
for(const [k,[n,c]] of Object.entries(colors)){$('keys').insertAdjacentHTML('beforeend','<label style="color:'+c+'"><input checked id=c'+k+' type=checkbox> '+n+'</label>');$('c'+k).onchange=draw}
function draw(){
 for(let [a,n]of [['frames',f],['cols',h]])for(let b of $(a).children)b.classList.toggle('on',+b.dataset.value===n)
 for(const tag of ['v45','lab']){
 let [mesh,plane,contact]=S[tag+'/'+f+'/'+h],raw=''
 const L=(x,y,u,v,c,w=1,dash='')=>'<path d="M'+x+' '+y+'L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+dash+'"/>'
 for(let x=-350;x<=200;x+=50)raw+=L(x,-300,x,210,x?'#e3ebf3':'#9db4c8')
 for(let y=-300;y<=200;y+=50)raw+=L(-350,y,200,y,y?'#e3ebf3':'#9db4c8')
 if(contact>.05&&tag==='lab')raw+=L(-115,-plane,179,-plane,'#9c6273',1.7,'6 3')
 for(let k of [559,849,971,850,940,944,946]){
  if(!$('c'+k).checked||!mesh[k])continue
  let d=mesh[k].map(([y,z,b,c])=>'M'+y+' '+(-z)+'L'+b+' '+(-c)).join('')
  raw+='<path fill="none" d="'+d+'" stroke="'+colors[k][1]+'" stroke-width="'+(k===946||k===971?2.4:1.85)+'" stroke-linecap="round"/>'
 }
 $(tag).innerHTML='<g transform="translate(366,319)">'+raw+'</g><g font-family="Microsoft YaHei" fill="#52708c" font-size="13"><text x="14" y="546">← 前方</text><text x="352" y="546">0</text><text x="506" y="546">后方 →</text></g>'
 $('read').textContent='F'+String(f).padStart(3,'0')+'　·　切面横向位置 '+h+' mm　·　'+(contact>.05?'虚线为 V46 离线求解中的估算座面，相对骨盆 '+plane+' mm。':'座面支撑未激活。')
 }
}
draw()</script></html>"""
(p/'基石少女-V46-坐姿分层剖面.html').write_text(html.replace('=DATA,','= '+json.dumps(sections,separators=(',',':'))+','),'utf8')

