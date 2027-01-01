"""Render self-contained review controls. Generate caches with showFilm.py and showUpper.py, showOcc.py, showVerify.py and showLow.py first."""
from pathlib import Path
from base64 import b64encode
import json,sys
R=Path(__file__).resolve().parents[1]
def html(test=False):
 im={};db={}
 def put(path):
  raw=path.read_bytes()
  assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP',path
  return im.setdefault(raw,len(im))
 for key in ('D','C1','D1','X'):
  tag='C1' if key=='D1' and test else key
  assets=R if tag in ('C1','D1') else R.parent/'V53.12'
  jf=json.loads((assets/'Temp'/('showJ'+tag+'.json')).read_text(encoding='utf8'))
  assert len(jf)==172 and all(len(k)==23 for k in jf)
  prefix='show'+tag+'-'
  p=assets/'Review';ref=R.parent/'V53.10/Review'
  motion=[put(ref/(key+'-m'+str(i)+'.webp') if key in ('D','X') and (ref/(key+'-m'+str(i)+'.webp')).is_file() else p/(prefix+'m'+str(i)+'.webp')) for i in range(172)]
  v=db[key]={'j':jf,'m':motion}

  v['worn']=[put(R/'Review'/(prefix+'j'+str(i)+'.webp'))for i in range(172)]
  v['jJacket']=json.loads((R/'Temp'/('showJacket'+tag+'.json')).read_text())
  assert len(v['jJacket'])==172 and all(len(k)==23 for k in v['jJacket'])
  measurements=json.loads((R/'Audit'/f'cuts16{tag}.json').read_text('utf8'))
  layer={'D':'Dcoat','X':'Xcoat'}.get(tag,'coat')
  v['strain']=[measurements['strain'][layer][str(i)]for i in range(172)]
  if key not in ('C1','D1'):continue
  v['still']={k:[put(p/(prefix+k+str(i)+'.webp')) for i in range(0,360,45)] for k in 'gcw'}
  for md in ('i','t'):v['still'][md]=[put(R/'Review'/(prefix+md+str(i)+'.webp')) for i in range(0,360,45)]
  v['u']=[put(R/'Review'/(prefix+'u'+str(i)+'.webp'))for i in range(172)]
  v['jUpper']=json.loads((R/'Temp'/('showTorso'+tag+'.json')).read_text())
  assert len(v['jUpper'])==172 and all(len(k)==23 for k in v['jUpper'])
  up=json.loads((R/'Audit'/('showUpper'+tag+'.json')).read_text())
  ids={(f,*angle,j) for f,angle,nums in up['flags'] for j in nums}
  if key=='C1':prior_ids=ids
  v['grazing']=dict(up['grazing'],increase=len(ids-prior_ids),decrease=len(prior_ids-ids))
  assert v['grazing']['offset_mm']==.001
  v['gaps']=[up['gaps'][str(i)]for i in range(172)]
  a=json.loads((R/'Audit'/('showOcc'+tag+'.json')).read_text(encoding='utf8'))
  assert a['directions']==[[az,el] for el in (0,25,40,60,-20,-35,-50) for az in range(-180,180,15)]
  assert up['directions']==a['directions']
  v['pools']=a['pools']+[up['pool']]
  shoulder=json.loads((R/'Audit'/('showShoulder'+tag+'.json')).read_text('utf8'))
  assert shoulder['angles']==a['directions'] and len(shoulder['rows'])==74
  v['lift']=[]
  for f,rr in shoulder['rows'].items():
   ix=float(f)
   if ix.is_integer():assert rr==[r[0] for r in a['rows'][str(int(ix))]]
   else:v['lift'].append([ix,sum(int(i>0)for i in rr),max(rr)])
  assert len(v['lift'])==63
  low=json.loads((R/'Audit'/('showLow'+tag+'.json')).read_text(encoding='utf8'))
  assert low['angles']==a['directions'][-72:]
  assert a['waist_count']==low['waist_vertices']>0
  v['low']=[low['rows'][str(i/8)] for i in range(156*8,163*8+1)]
  assert len(v['low'])==57
  v['occ']=[[[row[j]for j in (0,1,2,4,6)]+[row[1]+row[6],up['rows'][str(i)][j]]for j,row in enumerate(a['rows'][str(i)])] for i in range(172)]
  assert all(len(pts)==168 for pts in v['occ'])
  for j in range(8):
   assert [[row[1],row[4]] for row in v['occ'][156+j][-72:]]==v['low'][8*j],(key,156+j,'stale or mismatched coverage')
 assert db['C1']['pools']==db['D1']['pools']
 db['img']=[b64encode(k).decode('ascii') for k in im]
 return _PANEL.replace('__DATA__',json.dumps(db,separators=(',',':'),allow_nan=False))

_PANEL=r'''<div id="ks12show"></div>
<script>
(()=>{
const root=document.currentScript.previousElementSibling.attachShadow({mode:'open'}), db=__DATA__;
root.innerHTML=`<style>
:host{display:block;max-width:1150px;margin:18px auto;--ink:#183044;--fg:#50667a;--line:#dae3ec;--p:#116956;--bg:#e2f3ed;color:var(--ink);font:14px/1.65 "Segoe UI","Microsoft YaHei",system-ui,sans-serif;font-variant-numeric:tabular-nums}
*{box-sizing:border-box}[hidden]{display:none!important}
.wrap{background:#fff;border:1px solid var(--line);border-radius:17px;padding:18px;overflow:hidden}
.row{display:flex;flex-wrap:wrap;align-items:center;gap:8px}.apart{justify-content:space-between}.box{padding:10px 0}
h2{margin:0;font-weight:680;font-size:20px;line-height:1.5}
button,select{color:var(--ink);border:1px solid #d5dfe8;background:white;padding:5px 12px;line-height:1.45;font:inherit;cursor:pointer;border-radius:8px;transition:background .2s}
button:hover,select:hover{border-color:var(--p)}button.on,button[aria-pressed=true]{color:var(--p);background:var(--bg);border-color:#a2cfc3;font-weight:650}
button.main{color:white;background:var(--p);border-color:var(--p);min-width:80px}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #64a698}
p{margin:8px 0 0;color:var(--fg);font-size:13px}b{color:var(--ink)}
hr{border:none;border-top:1px solid var(--line);margin:13px 0}
input[type=range]{flex:1;min-width:100px;accent-color:var(--p);cursor:pointer}
#fn{font-weight:700;font-size:16px;min-width:49px;letter-spacing:.025em}
#jump button,#angles button{padding:3px 11px}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.grid.two{grid-template-columns:repeat(2,minmax(0,1fr))}
.card{border-radius:12px;border:1px solid var(--line);overflow:hidden;background:linear-gradient(#f4f7fa,#e8edf5)}
.card header{padding:8px 13px;background:#fff;line-height:1.55;font-weight:650}
.card.c1{border-color:#accdc6}.card.c1 header{background:var(--bg);color:var(--p)}
.card section{position:relative;margin:auto;max-width:448px;overflow:hidden}.card img{width:100%;height:auto;display:block}
.card svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.card.bones img{opacity:.7}
.upper .card section{max-width:585px}
.card footer{font-size:13px;background:#fff;color:var(--fg);padding:8px 12px}
button:disabled{opacity:.5;cursor:default}
.legend em{font-style:normal;font-weight:600;margin-left:.7em}
#eight .grid{max-width:1020px;margin:auto}#eight .card section{max-width:518px}
#eight .grid.mini{grid-template-columns:repeat(8,minmax(90px,1fr));gap:4px;max-width:none;overflow:auto}
#eight .mini header{font-size:12px;padding:4px}
.scroll{overflow:auto}
table{min-width:675px;width:100%;border-collapse:collapse;font-size:13px;text-align:right}
td,th{padding:6px 10px;border-bottom:1px solid #e3eaf0;white-space:nowrap}
th{color:var(--fg);font-weight:550;background:#f5f8fb}
tr:last-child td{border-bottom:none}td:first-child,th:first-child{text-align:left}
#heat{min-width:740px;margin-top:8px}
.map{display:grid;grid-template-columns:58px repeat(24,minmax(0,1fr));grid-gap:2px;align-items:stretch;font-size:12px;line-height:26px;text-align:center}
.map div{border-radius:3px;white-space:nowrap;cursor:default}
.map .axis{color:var(--fg)}.map .sq:hover{outline:2px solid var(--p);z-index:1}
.hname{padding:6px 0 2px;color:var(--ink)}
.strip{display:grid;min-width:680px;grid-template-columns:58px repeat(57,minmax(0,1fr));column-gap:1px;font-size:12px;line-height:24px;margin-top:3px}.strip div{font-size:10px;text-align:center;white-space:nowrap}.strip div:nth-child(8n+2){border-left:1px solid #849ca9}.strip .mark{display:flex;justify-content:center}#tip{min-height:24px;color:var(--p)}
@media(max-width:760px){.wrap{padding:11px}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}button,select{padding:4px 8px}.row{gap:6px}.card header{padding:5px 7px;font-size:12px}.card header span{font-size:11px}}
</style>
<div class="wrap">
<div class="row apart"><h2>动作、骨架与遮挡</h2><div id="tabs" class="row"><button value="film">同步动作</button><button value="eight">八向视图</button><button value="check">遮挡检测</button></div></div>
<hr>
<div id="transport">
<div class="row">
<button id="play" class="main">播放</button><button id="prev" aria-label="上一帧">−</button>
<input type="range" aria-label="当前帧" min="0" max="171" value="37" id="slider"><button id="next" aria-label="下一帧">+</button><span id="fn">F037</span>
<select id="span" aria-label="循环段"><option value="140">迈步至起身</option><option value="0" selected>全部动作</option></select>
<select id="rate" aria-label="预览帧率"><option value="3">3 帧/秒</option><option value="6">6 帧/秒</option><option value="12" selected>12 帧/秒</option><option value="24">24 帧/秒</option></select>
</div>
<div class="row apart box"><div class="row" id="jump"></div><div class="row" id="tog"><button id="outer">外衣跟踪</button><button id="upper">内搭跟踪</button><button id="pair">仅看两版</button><button id="skeleton">骨架叠加</button></div></div>
</div>
<div id="film">
<div class="grid" id="motion"></div>
<p class="legend" id="legend">躯干及四肢的 23 个对应关节点按各自三维位置投影，辅助骨未显示。<em style="color:#184985">躯干</em><em style="color:#ad472b">角色右侧</em><em style="color:#087466">角色左侧</em></p>
<p id="torsoTip" hidden>84° 侧面，镜头随胸颈移动。仅显示人体与内搭，隐藏头发、头部、外衣及肩衬。每帧沿共同胸背样点的皮肤法线向外测距，统计 20 mm 内首次命中的距离。最大值可位于内搭跨过胸前凹处的区域。此项沿皮肤法线测量，和两层间的最近距离有区别。</p>
<p id="jacketTip" hidden>36° 斜前方，镜头跟随胸颈。P95 取站姿前片指定区域内、初长超过 1 mm 的边长比。任一有效边伸长超过 20% 时计入该三角形的初始面积。小刻仅两侧窄片进入采样区域，数值仅作参考。切换「仅看两版」可放大肩袖，真实材质见八向视图。</p>\n<p id="wideTip">四组采用相同的正交机位和工程动作时间。女管理员与小刻使用项目中已有的 PMX 姿势缓存，专属衣骨随父骨运动。这里展示工程测试动作，未验证游戏原生布料动力学。</p>
</div>
<div id="eight" hidden>
<div class="row apart">
<div id="modes" class="row"><button value="t">原材质着装</button><button value="g">人体灰模</button><button value="i">单层内搭</button><button value="c">穿衣灰模</button><button value="w">穿衣分色</button></div>
<button id="atlas">八向总览</button></div>
<div class="row box" id="angles"></div>
<div class="grid two" id="still"></div>
<p>F171 站姿，同一正交比例。人体灰模保留安全裤。单层内搭分层展示，保留裤腰衬及鞋袜。「原材质着装」为 Blender 工程渲染，保留当前图案、布料与配饰。其余四组使用简化着色对照形体。</p>
<p>简化着装视图和 MCP 对照沿用 C1 的鞋内处理，略去站姿高度 105 mm 以下的足部皮肤面。人体灰模可查看完整脚部。两版的肩、胸、腰部均保留皮肤网格。</p>
</div>
<div id="check" hidden>
<div class="row apart"><div class="row" id="zones"><button value="6">单层胸背</button><button value="0">肩口</button><button value="5">腰腹合计</button><button value="1">原腰腹区</button><button value="4">裤腰上沿</button><button value="2">髋腿与裤口</button><button value="3">安全裤</button></div><button id="max">定位 D1 峰值</button></div>
<div class="scroll"><div id="heat"></div></div><div id="tip"></div>
<div class="row apart box"><b>单层胸背 · 掠射检查</b><span>沿皮肤法线外移 0.001 mm 起测</span></div>
<div class="scroll"><table><thead><tr><th>版本</th><th>涉及样点</th><th>可见射线</th><th>偏离切面中位角</th><th>最大偏角</th><th>超过 5°</th><th>超过 10°</th></tr></thead><tbody id="incidence"></tbody></table></div>
<p id="newGrazing"></p><p>将同一样点在不同帧或视角被看到的情况逐次计入射线总数。沿皮肤切面看为 0°，正对表面为 90°。微小夹角的结果也全部计入热图。两版均使用同一组样点与视角。</p>
<div class="row apart box"><b>全程可见性</b><span>172 整帧 × 168 视向 / 版</span></div>
<div class="scroll"><table><thead><tr><th>采样区</th><th>版本</th><th>平视及俯视</th><th>仰看 20°</th><th>仰看 35°</th><th>仰看 50°</th></tr></thead><tbody id="summary"></tbody></table></div>
<p>各列依次列出可见帧数和单视角峰值。将指针移到数值上可查看首次峰值帧。</p>
<div class="row apart box"><b>肩口子帧复查</b><span>F034–040 及 F127–130　每 1/8 帧 × 168 个视角</span></div>
<div class="scroll"><table><thead><tr><th>版本</th><th>动作区间</th><th>子帧数</th><th>可见子帧数</th><th>可见视角与时刻</th><th>单视角峰值</th></tr></thead><tbody id="shoulder"></tbody></table></div>
<p>本表只覆盖上述两个动作区间，共 63 个非整帧姿态。每个时刻在 Blender 内重新计算可见网格与蒙皮顶点，沿用肩口 911 个指定样点。另取区间内 11 个整帧核对上表，未重复计入。全程 1,369 个时刻的加密复查单独列入报告。</p>
<div class="row apart box"><b>腰腹低机位复查</b><span>F156–163　每 1/8 帧 × 72 个视角</span></div>
<div class="row" id="controls"><select id="lowArea" aria-label="专项区域"><option value="2">腰腹合计</option><option value="0">原腰腹区</option><option value="1">裤腰上沿</option></select>
<select id="degree" aria-label="仰看角度"><option value="0">仰看 20°</option><option value="1">仰看 35°</option><option value="2">仰看 50°</option></select></div>
<div class="scroll"><div id="low"></div></div><p id="lowlegend"></p>
<p id="note"></p>
<p>方位 0° 在正前方，正角向场景 +X 方向转。行标为相机仰角，负值表示低机位。每格为单视角可见样点数，安全裤一项为可见三角形的估计投影面积，以 cm² 计。两版使用同一色阶，浅灰表示未检出。</p>
<p>单层胸背只保留皮肤和内搭，其余项目使用整套穿衣模型，沿用原测试的 0.025 mm 起点偏置。对不透明几何做正面样点射线测试，未模拟纹理透明度，未加入座椅遮挡。可见帧指该组中至少一个视角检出样点。开放下摆和裤口附近可能正常可见，单凭可见性不能判断是否穿模。离散采样也可能漏掉更细的缝隙。</p>
</div>
</div>`;
const $=id=>root.getElementById(id);
const labels={D:'女管理员',C1:'V53.15 · 对照',D1:'V53.16 · 本轮',X:'小刻'};
const all=['D','C1','D1','X'], pair=['C1','D1'], ctr=['#174a87','#b5472d','#057464'];
let f=37, tab='film', upper=false, jacket=false, paired=false, bone=true, torsoBone=false, mode='t', angle=0, sheet=false, zone=6, timer=null;
const link=id=>'data:image/webp;base64,'+db.img[id], frame=n=>'F'+String(n).padStart(3,'0');
const pick=(id,v)=>$(id).querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.value===String(v))));
function hook(id,fn){$(id).querySelectorAll('button').forEach(b=>b.onclick=()=>fn(b.value))}
const poses=[[0,'初姿'],[13,'平举'],[37,'举臂'],[85,'挥手'],[130,'交臂'],[140,'迈步'],[150,'半蹲'],[160,'坐稳'],[163,'起身'],[171,'站立']];
$('jump').innerHTML=poses.map(([k,t])=>'<button value="'+k+'" title="'+frame(k)+'">'+t+'</button>').join('');
$('angles').innerHTML=Array.from({length:8},(_,i)=>'<button value="'+i+'">'+i*45+'°</button>').join('');
const chains=[[[0,1,2,3,4],0],[[0,10,11,12,13],1],[[0,19,20,21,22],2],[[3,5,6,7,8,9],1],[[3,14,15,16,17,18],2]];
function skeleton(p){
 let lines=[],dots=[];
 chains.forEach(([ids,c])=>ids.slice(1).forEach((b,k)=>{
  const a=ids[k];
  lines.push([p[a][2]+p[b][2],'<path d="M'+p[a][0]+' '+p[a][1]+' L'+p[b][0]+' '+p[b][1]+'" ',c])
 }));
 lines.sort((a,b)=>a[0]-b[0]);
 p.forEach(([x,y,z],i)=>{const c=i<5?0:i<14?1:2;
  dots.push([z,'<circle cx="'+x+'" cy="'+y+'" r="4" stroke="#fff" stroke-width="1.8" fill="'+ctr[c]+'"/>'])
 });
 dots.sort((a,b)=>a[0]-b[0]);
 return lines.map(([z,d,c])=>d+'stroke="#fff" stroke-width="6"/>'+d+'stroke="'+ctr[c]+'" stroke-width="3.5"/>').join('')+dots.map(t=>t[1]).join('')
}
$('motion').innerHTML=all.map(k=>'<div class="card '+k.toLowerCase()+'" id="card'+k+'"><header class="row apart"><b>'+k+'</b><span>'+labels[k]+'</span></header><section><img width="448" height="663" id="m'+k+'" alt="'+labels[k]+'动作"><svg id="b'+k+'" aria-hidden="true" viewBox="0 0 448 663"></svg></section><footer hidden id="gap'+k+'"></footer></div>').join('');
function film(){
 const close=upper||jacket;
 $('motion').classList.toggle('two',paired||upper);
 $('motion').classList.toggle('upper',close);
 $('outer').setAttribute('aria-pressed',String(jacket));$('jacketTip').hidden=!jacket;
 $('upper').setAttribute('aria-pressed',String(upper));
 $('pair').disabled=upper;$('torsoTip').hidden=!upper;$('wideTip').hidden=close;
 const drawBone=close?torsoBone:bone;
 $('pair').setAttribute('aria-pressed',String(paired));
 $('skeleton').setAttribute('aria-pressed',String(drawBone));$('legend').hidden=!drawBone;
 for(const k of all){
  const card=$('card'+k);card.hidden=(paired||upper)&&!pair.includes(k);
  if(card.hidden)continue;
  const img=$('m'+k),id=db[k][upper?'u':jacket?'worn':'m'][f],svg=$('b'+k),foot=$('gap'+k);
  const w=close?585:448,h=close?535:663;
  if(img.width!==w||img.height!==h){img.width=w;img.height=h}
  svg.setAttribute('viewBox','0 0 '+w+' '+h);
  foot.hidden=!close;
  if(jacket){
   const [n,q,pk,area]=db[k].strain[f];
   foot.innerHTML='<b>边长比 P95　'+q.toFixed(3)+'×</b><br>超过 20% 面积　'+area.toFixed(2)+'%<br>单边最大值　'+pk.toFixed(3)+'×<br>采样边　'+n.toLocaleString('zh-CN')+' 条';
  }
  if(upper){
   const [,mid,p95,peak,h1,h0]=db[k].gaps[f];
   foot.innerHTML='法线间距中位数 '+mid.toFixed(2)+' mm　P95 '+p95.toFixed(2)+' mm<br>最大 '+peak.toFixed(2)+' mm　未命中 '+h0+' / '+(h1+h0);
  }
  if(img.dataset.n!==String(id)){img.src=link(id);img.dataset.n=String(id)}
  card.classList.toggle('bones',drawBone);
  svg.innerHTML=drawBone?skeleton(db[k][upper?'jUpper':jacket?'jJacket':'j'][f]):''
 }
}
function eight(){
 pick('angles',sheet?-1:angle);pick('modes',mode);
 $('atlas').setAttribute('aria-pressed',String(sheet));
 $('still').className='grid '+(sheet?'mini':'two');
 $('still').innerHTML=pair.map(k=>(sheet?[0,1,2,3,4,5,6,7]:[angle]).map(i=>'<div class="card '+k.toLowerCase()+'"><header class="row apart"><b>'+k+'</b><span>'+(sheet?'':labels[k]+'　')+i*45+'°</span></header><section><img width="518" height="790" alt="'+k+' / '+i*45+'°" src="'+link(db[k].still[mode][i])+'"></section></div>').join('')).join('');
}
const zones=['肩口','原腰腹区','髋腿与裤口','安全裤','裤腰上沿','腰腹合计','单层胸背'], els=[0,25,40,60,-20,-35,-50];
const fmt=(v,z)=>z===3?(v===0?'0':v<1?'＜0.01':(v/100).toFixed(2))+' cm²':v+' 点';
const extrema={};
let summary='';
for(const z of [6,0,5,1,4,2,3]){
 let limit=0;
 for(const k of pair){
  let pk=0,at=0;
  summary+='<tr><td>'+zones[z]+'</td><td><b>'+k+'</b></td>';
  for(const [lo,hi] of [[0,96],[96,120],[120,144],[144,168]]){
   let count=0,pm=0,ix=0;
   db[k].occ.forEach((row,i)=>{
    const v=Math.max(...row.slice(lo,hi).map(r=>r[z]));
    if(v>0)count++;
    if(v>pm){pm=v;ix=i}
    if(v>pk){pk=v;at=i}
   });
   summary+='<td title="'+(pm?frame(ix):'未检出')+'">'+count+' 帧 / '+fmt(pm,z)+'</td>'
  }
  summary+='</tr>';extrema[k+z]=[pk,at];limit=Math.max(limit,pk)
 }
 extrema[z]=limit;
}
$('summary').innerHTML=summary;
$('incidence').innerHTML=pair.map(k=>{
 const q=db[k].grazing,[median,,peak]=q.angles_deg_median_p95_max,t=q.threshold_exceedance;
 const deg=a=>a==null?'—':a.toFixed(2)+'°';
 return '<tr><td><b>'+k+'</b></td><td>'+q.unique_samples+' / '+db[k].pools[5]+'</td><td>'+q.rays.toLocaleString('zh-CN')+'</td><td>'+deg(median)+'</td><td>'+deg(peak)+'</td><td>'+t[5]+'</td><td>'+t[10]+'</td></tr>'
}).join('');
$('newGrazing').textContent='与 C1 按帧号、视角和皮肤点逐一配对。D1 减少 '+db.D1.grazing.decrease+' 条，新增 '+db.D1.grazing.increase+' 条。';
$('shoulder').innerHTML=pair.map(k=>[0,1].map(i=>{
 const vals=db[k].lift.filter(t=>i?t[0]>100:t[0]<100);
 const max=Math.max(...vals.map(t=>t[2])),hit=vals.filter(t=>t[2]>0).length,views=vals.reduce((sum,t)=>sum+t[1],0);
 return '<tr><td>'+k+'</td><td>'+(i?'交臂':'举臂')+'</td><td>'+vals.length+'</td><td>'+hit+'</td><td>'+views+'</td><td>'+max+' 点</td></tr>'
}).join('')).join('');
function lowPanel(){
 const iz=Number($('degree').value), zone=Number($('lowArea').value);
 const low=k=>db[k].low.map(r=>r.slice(iz*24,iz*24+24).map(p=>zone===2?p[0]+p[1]:p[zone]));
 const lim=Math.max(1,...pair.map(k=>Math.max(...low(k).flat())));
 const spans=[];
 $('low').innerHTML=pair.map(k=>{
  let count=0,frames=0,peak=0;
  const row=low(k).map((a,i)=>{
   const pk=Math.max(...a),hit=a.filter(t=>t>0).length;
   count+=hit;frames+=pk>0;peak=Math.max(peak,pk);
   const u=pk/lim,title=k+'　F'+(156+i/8)+'　可见方位 '+hit+' / 24　峰值 '+pk+' 点';
   return '<div title="'+title+'" style="background:'+(pk?'rgba(178,82,30,'+(.16+.84*u)+')':'#edf1f5')+';color:'+(u>.63?'white':'#662b10')+'">'+(pk||'')+'</div>'
  }).join('');
  spans.push(k+' 有 '+frames+' / 57 个时刻可见，涉及 '+count+' 组视角与时刻，单角峰值 '+peak+' 点');
  return '<div class="strip"><b>'+k+'</b>'+row+'</div>'
 }).join('')+'<div class="strip"><b></b>'+db.C1.low.map((a,i)=>'<span class="mark">'+(i%8?'':156+i/8)+'</span>').join('')+'</div>';
 $('lowlegend').textContent='各列为当前低机位下 24 个方位中最多的可见样点数。'+spans.join('。')+'。';
}
$('lowArea').onchange=lowPanel;$('degree').onchange=lowPanel;lowPanel();
const pool=db.C1.pools;
$('note').textContent='两版沿用同一组人体采样点。单层胸背 '+pool[5]+' 点，沿用 A1 与 C1 的共同样点，取站姿高度 1180–1350 mm 范围、避开开口的内搭覆盖区。肩口受遮盖区 '+pool[0]+' 点，原腰腹区 '+pool[1]+' 点（初姿高度 1040–1180 mm），裤腰上沿 '+pool[4]+' 点（1000–1040 mm）。腰腹合计统计这两个区域。髋腿与裤口区 '+pool[2]+' 点，安全裤 '+pool[3]+' 个三角形质心。';
function heat(){
 pick('zones',zone);
 const top=extrema[zone];
 const ref='当前显示'+zones[zone]+'，全程共同色阶上限 '+fmt(top,zone)+'。将指针移到色块上，可查看精确值。';
 $('tip').textContent=ref;$('max').disabled=!extrema['D1'+zone][0];
 $('heat').innerHTML=pair.map(k=>{
  const a=db[k].occ[f].map(r=>r[zone]);
  let s='<div class="row apart hname"><b>'+k+'　'+frame(f)+'</b><span>本帧峰值 '+fmt(Math.max(...a),zone)+'</span></div><div class="map"><div></div>';
  for(let i=0;i<24;i++)s+='<div class="axis">'+(i*15-180)+'°</div>';
  a.forEach((v,i)=>{
   const el=els[Math.floor(i/24)],az=(i%24)*15-180;
   if(i%24===0)s+='<div class="axis">'+el+'°</div>';
   const name=k+'　'+frame(f)+'　'+zones[zone]+'　方位 '+az+'°　相机仰角 '+el+'°　'+fmt(v,zone);
   const u=v?Math.sqrt(v/top):0;
   const txt=!v?'':zone===3?v<10?'·':v>=1000?Math.round(v/100):(v/100).toFixed(1):v;
   s+='<div class="sq" title="'+name+'" style="background:'+(v?'rgba(178,82,30,'+(.16+.84*u)+')':'#edf1f5')+';color:'+(u>.63?'white':'#662b10')+'">'+txt+'</div>'
  });
  return s+'</div>'
 }).join('');
 $('heat').onpointerover=e=>{$('tip').textContent=e.target.title||ref};$('heat').onpointerleave=()=>{$('tip').textContent=ref}
}
function update(){
 $('slider').value=f;$('fn').textContent=frame(f);pick('jump',f);
 if(tab==='film')film();else if(tab==='check')heat();else eight()
}
function stop(){clearInterval(timer);timer=null;$('play').textContent='播放'}
function start(){
 stop();
 const tick=()=>{
  if(document.hidden||!root.host.getClientRects().length){stop();return}
  const start=Number($('span').value);
  f=f===171||f<start?start:f+1;update()
 };
 $('play').textContent='暂停';timer=setInterval(tick,1000/Number($('rate').value))
}
function go(n){stop();f=Math.max(0,Math.min(171,n));if(f<140)$('span').value='0';update()}
function view(v){
 stop();tab=v;pick('tabs',v);
 for(const id of ['film','eight','check'])$(id).hidden=id!==v;
 $('transport').hidden=tab==='eight';$('tog').hidden=tab!=='film';update()
}
$('max').onclick=()=>go(extrema['D1'+zone][1]);
$('play').onclick=()=>timer?stop():start();
$('rate').onchange=()=>{if(timer)start()};$('span').onchange=()=>go(Number($('span').value));
$('slider').oninput=e=>go(+e.target.value);$('prev').onclick=()=>go(f-1);$('next').onclick=()=>go(f+1);
$('upper').onclick=()=>{upper=!upper;jacket=false;film()};
$('outer').onclick=()=>{jacket=!jacket;upper=false;film()};
$('skeleton').onclick=()=>{if(upper||jacket)torsoBone=!torsoBone;else bone=!bone;film()};$('pair').onclick=()=>{paired=!paired;film()};
$('atlas').onclick=()=>{sheet=!sheet;eight()};
hook('tabs',view);hook('jump',v=>go(+v));hook('angles',v=>{sheet=false;angle=+v;eight()});hook('modes',v=>{mode=v;eight()});hook('zones',v=>{zone=+v;heat()});
function route(initial=false){const target={show:'film',eight:'eight',check:'check'}[location.hash.slice(1)];if(target||initial)view(target||'film')}
window.addEventListener('hashchange',()=>route(false));route(true)
})();
</script>'''

if __name__=='__main__':
 page=html('test' in sys.argv)
 (R/'Temp'/('showTrial.html' if 'test' in sys.argv else 'showPage.html')).write_text('<!doctype html><meta charset="utf-8"><body style="background:#eef2f7">'+page,encoding='utf8')
 print('self-contained component',round(len(page)/1048576,2),'MiB')
