"""Control views of matched project poses. Uses already evaluated geometry in millimetres."""
import numpy as np, sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
RF=R.parent/'V53.12'
_oldpath=sys.path.copy()
sys.path.insert(0,str(R.parent/'V53.11/FoldStudy/Tools'))
from measure import mesh,lines,lens,k
sys.path[:]=_oldpath
def sets(v,t,eps=.01):
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 _,i=np.unique(np.round(v/eps).astype('i'),axis=0,return_inverse=True);i=i.ravel();a=i[t].ravel();b=i[t[:,[1,2,0]]].ravel()
 c=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(i.max()+1,i.max()+1)),directed=False)[1]
 return c[i]
def refs(n):
 p=np.load(R.parent/'V53.10/Temp'/('pose'+n+'.npz'))
 assert np.array_equal(p['frames'],np.arange(172))
 v=p['v'];f=p['f'];kind=p['part'];c=sets(v[0],f)
 if n=='D':
  named=[('Di',(c==88)&(kind==10)),('Ds',(c==96)&(kind==10)),('Do',(c==1)&np.isin(kind,[10,11]))]
 else:
  sel=(c==16)&(kind==10)&(v[0,:,2]<1090)&(v[0,:,2]>760)&(abs(v[0,:,0])<250)
  g=sets(v[0],f[sel[f].all(1)])
  ids,nums=np.unique(g[sel],return_counts=True)
  si=ids[nums.argmax()];assert nums.max()==1019
  named=[('Xs',sel&(g==si)),('Xo',np.isin(c,[51,489])&(kind==10))]
 for label,sel in named:
  ids=np.flatnonzero(sel)
  yield label,v[:,ids],np.searchsorted(ids,f[sel[f].all(1)])
def own(n):
 folder=RF/'Temp'if n=='Z1'else R/'Temp'
 for tag,lab in [('i','Dress'),('o','0940')]:
  v,t=mesh(lab,folder,n)
  yield n+tag,v,t
 s=np.load(R.parent/'V53.5/Temp/shorts.npz')
 yield n+'s',np.load(folder/(n+'.npy'),mmap_mode='r')[:,len(k.v)+len(k.q):],s['f']
def norms(v):return np.linalg.norm(v,axis=-1)
def measure(v,t):
 x,y,z=v[0,t].mean(1).T
 sub=t[(abs(x)<245)&(z>845)&(z<1075)]
 e=k.edges(sub)
 e=e[norms(v[0,e[:,0]]-v[0,e[:,1]])>1]
 de=norms(v[:,e[:,0]]-v[:,e[:,1]])
 de/=de[0]
 tri=v[:,sub];a=norms(np.cross(tri[:,:,1]-tri[:,:,0],tri[:,:,2]-tri[:,:,0]))
 a=a[:,a[0]>1];area=a.sum(1);area/=area[0]
 arcs=lens(v,lines(v[0],sub));metrics={}
 for tag in ['V','H']:
  take=np.array([ar for s,ar in arcs.items()if s.startswith(tag)and ar[0]>15])
  metrics[tag]=take.sum(0)/take[:,0].sum()
  metrics[tag+'n']=len(take)
 # For a material-area estimate, flag each F000 triangle if any edge >1 mm stretches 20%.
 q=np.zeros((len(v),len(sub)),bool)
 for j in range(3):
  x=norms(tri[:,:,j]-tri[:,:,(j+1)%3]);q|=(x[0]>1)&(x>x[0]*1.2)
 A0=norms(np.cross(tri[0,:,1]-tri[0,:,0],tri[0,:,2]-tri[0,:,0]))
 A0[A0<=1]=0
 excess=q@A0/A0.sum()
 metrics.update(p95=np.percentile(de,95,axis=1),p05=np.percentile(de,5,axis=1),peak=de.max(1),area=area,edge=len(e),excess=excess,face=int((A0>0).sum()))
 return {n:q.astype(float).round(6).tolist() if isinstance(q,np.ndarray)else q for n,q in metrics.items()}
def files(n):
 if n in ['D','X']:return [R.parent/'V53.10/Temp'/('pose'+n+'.npz')]
 p=RF/'Temp'if n=='Z1'else R/'Temp'
 return list(p/(n+k)for k in ['.npy','_coat.npz'])
def build(tags=('D','X','Z1','A1'),save=True):
 o={}
 for n in tags:
  for tag,v,t in refs(n)if n in ('D','X')else own(n):
   obs=measure(v,t);o[tag]=obs;print(tag,obs['edge'],' F160',*[round(obs[name][160],3)for name in ('V','H','p95','p05','peak','area','excess')],flush=True)
 if save:
  (R/'Audit'/'ref12.json').write_text(json.dumps(o,ensure_ascii=False,allow_nan=False),'utf8')
 return o
def data():
 p=R/'Audit/ref12.json'
 o=json.loads(p.read_text('utf8')) if p.exists() else {}
 if 'A1o' not in o or any(src.stat().st_mtime_ns>p.stat().st_mtime_ns for n in ('D','X','Z1','A1') for src in files(n)+[Path(__file__)]):
  o=build()
 return o
if __name__=='__main__':
 build(sys.argv[1:]or ('D','X','Z1','A1'))
def html():
 return _view(data())
def _view(o):
 src=r"""<div class="rf12root"></div><script>
(()=>{
const root=document.currentScript.previousElementSibling.attachShadow({mode:"open"}), db=__DATA__;
root.innerHTML=`
<style>
:host{display:block;min-width:0;font:15px/1.6 "Segoe UI","Microsoft YaHei UI",sans-serif;color:#182e44;font-variant-numeric:tabular-nums;--key:#14675b;--mut:#51697b;--rule:#dae4e8}
*{box-sizing:border-box}.box,.graph{padding:18px 20px;background:white;border:1px solid var(--rule);border-radius:14px;margin:10px 0}
.line,.cols,.actions{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.actions{justify-content:flex-start;margin-top:13px}
label,small,.hint{color:var(--mut);font-size:14px}strong{font-size:18px;font-weight:700}
button,select{border-radius:8px;border:1px solid #c7d6dd;background:white;color:#243b4c;cursor:pointer;padding:6px 12px;font:inherit;font-size:14px}button.on{color:white;background:var(--key);border-color:var(--key)}
button:hover{border-color:var(--key)}.slider{display:flex;align-items:center;gap:12px;padding:9px 0}.slider b{color:var(--key);width:48px}.slider input{accent-color:var(--key);min-width:60px;flex:1}
#key{display:flex;gap:18px;flex-wrap:wrap;margin-top:10px;font-size:14px}
svg{display:block;max-height:285px;width:100%;overflow:visible;cursor:pointer;touch-action:pan-y}
table{border-collapse:collapse;width:100%;font-size:14px}
td,th{white-space:nowrap;text-align:right;border-top:1px solid #dee6eb;padding:8px 9px}
th{font-weight:500;color:#526779}td:first-child,th:first-child{text-align:left}
#body tr:last-child{background:#e0f0ec;color:#154c48;font-weight:700}
.scroll{overflow-x:auto}.blurb{font-size:14px;color:var(--mut);margin-top:9px}.smallbox{font-size:14px;line-height:1.75;display:grid;grid-template-columns:1fr 1fr;gap:20px}.smallbox b{display:block;margin-bottom:4px}
details{margin:13px 0 0}summary{color:var(--key);cursor:pointer;font-weight:600}
@media(max-width:770px){.box,.graph{padding:12px}.smallbox{grid-template-columns:1fr;gap:12px}button{padding:5px 8px}td,th{padding:7px}svg{min-height:130px}}
</style>
<div class="graph">
<div class="line"><strong>同动作对照　·　腰胯衣片</strong><small>统一坐标与动作时间　/　相对 F000</small></div>
<div class="actions" id="group"><button value="i" class="on">白裙与内衫</button><button value="o">外衣与外摆</button><button value="s">安全裤与贴腿层</button>
<select id="metric" aria-label="曲线指标"><option value="p95">边长比 P95</option><option value="excess">拉伸影响面积</option><option value="V">纵向总长比</option><option value="H">横向总长比</option><option value="area">面片面积比</option><option value="p05">边长比 P05</option><option value="peak">边长比峰值</option></select>
<select id="scope" aria-label="时间段"><option value="131">迈步与坐起</option><option value="0">全部测试动作</option></select></div>
<div id="key"></div>
<svg id="plot" viewBox="0 0 970 264" role="img" aria-label="各衣片同一时刻变形曲线"></svg>
<div class="slider"><button id="prev" aria-label="上一帧">−</button><input type="range" id="f" min="131" max="171" step="1" value="160" aria-label="动作帧"><button id="next" aria-label="下一帧">+</button><b id="frame">F160</b></div>
<div id="jump" class="actions" style="margin:0 0 12px"><button value="140">迈步</button><button value="144">过渡</button><button value="150">半蹲</button><button value="160">坐稳</button><button value="163">起身</button><button value="171">站立</button></div>
<div class="scroll"><table><thead><tr><th>衣层</th><th>纵向比</th><th>横向比</th><th>P95</th><th>峰值</th><th>影响面积</th><th>面积比</th></tr></thead><tbody id="body"></tbody></table></div>
<div id="hint" class="blurb"></div>
<details><summary>各版与参考曲线的平均差异</summary>
<div class="scroll"><table><thead><tr><th id="time"></th><th>纵向比</th><th>横向比</th><th>P95</th><th>影响面积</th><th>面积比</th></tr></thead><tbody id="delta"></tbody></table></div>
<div class="blurb">逐帧取与相应参考的绝对差，再在所选时段内求平均，单位为百分点。小差异表示该项趋势接近。对照层的局部极值与刚性外摆仍需结合实际穿衣效果判断。</div></details>
</div>
<div class="box"><div class="smallbox">
<div><b>参考动作能说明什么</b>女管理员与小刻的 PMX 使用同一工程动作时间和髋、踝目标。专属衣骨继承父骨，未加入游戏里的独立布料动力学。两位参考的外衣在所测区域几乎保持刚性，曲线会重合。它们可用于观察布长稳定性，坐姿仍需结合座面约束单独检查。</div>
<div><b>怎样看局部牵拉</b>建议先看边长比 P95 和影响面积，再查看峰值。P95 为 95% 采样边未超过的长度比。面片有一条有效边伸长超过 20% 就计入影响区，按该面初始面积加权。峰值对短边、折边很敏感，不能代表整件衣服。</div>
</div>
<details><summary>采样范围与计算口径</summary><div class="blurb">
采用 F000 三角面中心高度 845 至 1075 mm、离身体中线小于 245 mm 的固定区域。每帧沿相同材料点测量。只统计初始长度超过 1 mm 的边和初始面积超过 0.5 mm² 的三角面。P05 表示长度比的第 5 百分位。比值低于 100% 为缩短，高于 100% 为拉长。<br>
每隔 15° 采样纵向材料路径，横向按 25 mm 分层，在同一高度范围统计各自裁片内的线段，保留初始总长超过 15 mm 的路径。此处只比较四个模型腰胯高度带，和全裙验收使用的路径范围不同。衣层裁剪、遮挡、裙长和骨骼分布都可能影响数值。<br>
参考区域由连通网格、材质和骨骼分组核对。女管理员采用外套、内衫及衣下贴腿层，小刻采用外衣下摆两侧和独立短裤主片，不含皮肤与相关腿带。X、D 取项目重定向后的姿态，未使用独立原生全身动画。
</div></details></div>`;
const labels={Di:'女管理员 · 内衫',Do:'女管理员 · 外套',Ds:'女管理员 · 贴腿层',Xs:'小刻 · 短裤',Xo:'小刻 · 两侧外摆',Z1i:'Z1 · 白裙',Z1o:'Z1 · 外衣',Z1s:'Z1 · 安全裤',A1i:'A1 · 白裙',A1o:'A1 · 外衣',A1s:'A1 · 安全裤'};
const tips={i:'小刻没有对应的连衣裙。白裙与女管理员内衫对照，短裤和两侧外摆可切换分组查看。',o:'女管理员与小刻的两条参考曲线接近重合。在 F160，女管理员外套测区的最低顶点低于项目座面，因此仅取布长趋势作为参考。',s:'比较贴腿裁片的牵拉分布。小刻短裤在深屈时少量边伸长较大，不宜把这些极值当作安全裤的目标。'};
const $=id=>root.getElementById(id),fmt=(n,v)=>['peak','p95','p05'].includes(n)?v.toFixed(3)+'×':(v*100).toFixed(1)+'%',pad=i=>'F'+String(i).padStart(3,'0');
let group='i', min=131,f=160;
function draw(){
 const keys=(group==='i'?['D']:['D','X']).concat('Z1','A1').map(s=>s+group);
 const m=$('metric').value;
 const color=n=>({D:'#3c598a',X:'#7951a1',Y:'#b36534',Z:'#12695c'})[n.charAt(0)];
 $('key').innerHTML=keys.map(n=>'<span style="color:'+color(n)+'">● '+labels[n]+'　<b>'+fmt(m,db[n][m][f])+'</b></span>').join('');
 const values=keys.flatMap(n=>db[n][m].slice(min));
 const base=m==='excess'?0:1;
 const a=Math.min(base,...values),b=Math.max(base,...values),margin=Math.max(0.01,(b-a)*.08);
 const low=Math.max(0,a-margin),high=b+margin;
 const X=i=>82+(i-min)*864/(171-min),Y=r=>220-203*(r-low)/(high-low);
 let p='<g fill="#577084" font-size="14">';
 for(let i=0;i<=4;i++){
  const v=low+(high-low)*i/4;
  p+='<path stroke="#e3eaee" d="M82 '+Y(v)+'H946"/><text x="72" y="'+(Y(v)+5)+'" text-anchor="end">'+fmt(m,v)+'</text>'
 }
 for(let i of min?[131,135,140,144,150,155,160,165,171]:[0,13,37,60,85,105,130,150,171]){
  p+='<text x="'+X(i)+'" y="249" text-anchor="middle">'+pad(i)+'</text>'
 }
 p+='</g><path stroke="#738892" stroke-dasharray="4 5" d="M82 '+Y(base)+'H946"/><path stroke="#93aab5" stroke-dasharray="5 4" d="M'+X(f)+' 8V229"/>';
 for(let n of keys){
  let path=db[n][m].slice(min).map((v,i)=>(i?'L':'M')+X(i+min).toFixed(2)+' '+Y(v).toFixed(2)).join('');
  p+='<path stroke="'+color(n)+'" stroke-width="'+(n[0]==='Z'?3.1:2.1)+'" '+(n[0]==='X'?'stroke-dasharray="7 5"':'')+' fill="none" d="'+path+'"/>';
 }
 for(let n of keys)p+='<circle cx="'+X(f)+'" cy="'+Y(db[n][m][f])+'" r="4" stroke="white" stroke-width="1" fill="'+color(n)+'"/>';
 $('plot').innerHTML=p;
 $('body').innerHTML=keys.map(n=>'<tr><td>'+labels[n]+'</td>'+['V','H','p95','peak','excess','area'].map(v=>'<td>'+fmt(v,db[n][v][f])+'</td>').join('')+'</tr>').join('');
 const diff=[];
 for(let a of keys.slice(0,-2))for(let b of keys.slice(-2)){
  const row=['V','H','p95','excess','area'].map(metric=>db[a][metric].slice(min).reduce((total,v,j)=>total+Math.abs(v-db[b][metric][j+min]),0)*100/(172-min));
  diff.push('<tr><td>'+b.slice(0,2)+' 与 '+labels[a].split(' · ')[0]+'</td>'+row.map(x=>'<td>'+x.toFixed(2)+'</td>').join('')+'</tr>');
 }
 $('delta').innerHTML=diff.join('');
 $('time').textContent=pad(min)+'–171';
 $('hint').textContent=tips[group];$('frame').textContent=pad(f);
 $('f').min=min;$('f').value=f;
 for(const b of root.querySelectorAll('#group button'))b.classList.toggle('on',b.value===group);
 for(const b of root.querySelectorAll('#jump button'))b.classList.toggle('on',+b.value===f);
}
function move(pos){f=Math.max(min,Math.min(171,Math.round(pos)));draw()}
$('group').onclick=e=>{if(e.target.tagName==='BUTTON'){group=e.target.value;draw()}};
$('metric').onchange=draw;$('scope').onchange=()=>{min=+$('scope').value;move(f)};
$('f').oninput=e=>move(+e.target.value);
$('jump').onclick=e=>{if(e.target.tagName==='BUTTON')move(+e.target.value)};
$('prev').onclick=()=>move(f-1);$('next').onclick=()=>move(f+1);
$('plot').onclick=e=>{const pt=$('plot').createSVGPoint();pt.x=e.clientX;pt.y=e.clientY;const x=pt.matrixTransform($('plot').getScreenCTM().inverse()).x;move(min+(x-82)*(171-min)/864)};
draw();
})();
</script>"""
 return src.replace('__DATA__',json.dumps(o,separators=(',',':'),allow_nan=False))
