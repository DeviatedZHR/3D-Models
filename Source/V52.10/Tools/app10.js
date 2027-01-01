const $=s=>document.getElementById(s), M=data.m, Z=$('zoom'),keys=Object.keys(M),A=keys.slice(0,4)
let s={tab:0,mode:'wear',a:0,group:'four',pick:'A2',pair:'A0',bone:false,dark:false,pose:37,motion:'pose',wire:'sh',area:'torso',pin:'match',opacity:45,raw:37}
const name={A0:'A0　原版 E2',A1:'A1　保形校准',A2:'A2　折中比例',A3:'A3　参考骨段',D:'女管理员',X:'小刻'}
const tabs=['八向试衣','骨段与关节','局部拓扑','动作与拉伸','胸扣校准','检查记录']
const poses={0:'A 字',1:'垂臂',13:'平举',25:'斜举',37:'过顶',85:'招手',120:'屈肘',130:'前交臂',140:'迈步',150:'屈膝',160:'坐姿'}
const cam={120:35,130:-30,140:63,150:65,160:70}
const zones={sh:'肩颈与袖根',ax:'过顶腋下',arm:'屈肘',waist:'腰与侧裙',leg:'屈膝',neck:'锁骨',knee:'膝关节',pelvis:'髋部',pin:'胸扣'}
const planes=['正前','斜前','正侧','斜后','背面','斜后','正侧','斜前']
const angles=[0,45,90,135,180,225,270,315]
const dec=(v,n=1)=>v==null?'—':Number(v).toFixed(n), fmt=v=>Number(v).toLocaleString('en-US')
const labels=['肩间距','上臂','前臂','掌段','髋间距','大腿','小腿','髋高','膝高','颈根到髋','上臂占比']
const note=t=>'<div class="note">'+t+'</div>', lead=(a,b)=>'<h2>'+a+'</h2><p>'+b+'</p>'
function change(k,v){s[k]=v;if(k==='pin'&&!A.slice(1).includes(s.pick))s.pick='A2';if(k==='pose'&&s.motion==='detail'&&![1,13,37,85].includes(v))s.motion='pose';if(k==='motion'&&v==='detail'&&![1,13,37,85].includes(s.pose))s.pose=37;draw()}
function btn(k,v,label){return '<button data-k="'+k+'" data-v="'+v+'" class="'+(s[k]===v?'on':'')+'">'+label+'</button>'}
function row(k,opts){return Object.entries(opts).map(([id,l])=>btn(k,isNaN(+id)?id:+id,l)).join('')}
function choose(k,arr){return '<select data-k="'+k+'">'+arr.map(q=>'<option value="'+q+'" '+(s[k]===q?'selected':'')+'>'+name[q]+'</option>').join('')+'</select>'}
function tick(k,t){return '<label><input data-k="'+k+'" type="checkbox" '+(s[k]?'checked':'')+'>'+t+'</label>'}
function group(only=false){
 let h='<div class="bar"><strong>并排查看</strong>'+row('group',only?{four:'四版',two:'双版'}:{four:'四版',three:'候选与参考',two:'双版',all:'全部'})
 if(s.group==='two')h+=choose('pair',only?A:keys)
 if(s.group==='two'||s.group==='three')h+=choose('pick',A)
 return h+tick('dark','深底')+'</div>'
}
function selected(only){let arr=s.group==='two'?[only&&!A.includes(s.pair)?'A0':s.pair,s.pick]:only||s.group==='four'?A:s.group==='three'?[s.pick,'D','X']:keys
 return [...new Set(arr)]}
function table(th,tr,em=-1){return '<div class="scroll"><table><thead><tr>'+th.map(c=>'<th>'+c+'</th>').join('')+'</tr></thead><tbody>'+tr.map(r=>'<tr>'+r.map((item,i)=>'<td class="'+(em===i?'em':'')+'">'+item+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function skeleton(k,f,a,w,h,scale,z,ghost=false){
 let b=M[k].j[f],u=Math.cos(a*Math.PI/180),v=Math.sin(a*Math.PI/180),xy=([x,y,t])=>[w/2+(u*x+v*y)*h/scale,h/2-(t-z)*h/scale]
 let lines=[['spine','ribs','chest','neck','head']]
 for(let side of ['R','L']){lines.push(['chest',...['clavicle','shoulder','elbow','wrist','finger'].map(t=>t+side)]);lines.push(['spine',...['hip','knee','ankle','toes'].map(t=>t+side)])}
 let tx='<svg viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="none" fill="none" stroke-linecap="round" stroke-linejoin="round">'
 lines.forEach((chain,i)=>{
  let pts=chain.map(n=>xy(b[n])),c=ghost?'#d34256':i===0?'#a969fe':i<3?'#ff9e30':'#16c9d1'
  let at=pts.map(d=>d.join(',')).join(' ')
  tx+='<polyline stroke="#102c43" opacity=".75" stroke-width="6" points="'+at+'"/><polyline stroke="'+c+'" stroke-width="3.6" points="'+at+'"/>'
  for(let [x,y]of pts)tx+='<circle cx="'+x+'" cy="'+y+'" r="5" stroke="#102c43" stroke-width="2" fill="'+c+'"/>'
 })
 return tx+'</svg>'
}
function card(k,id,comment='',extra='',bottom='',title=''){
 if(!img[id])throw new Error(id)
 return '<figure class="k-'+k+'"><figcaption><b>'+(title||name[k])+'</b><small>'+comment+'</small></figcaption><div class="stage" data-id="'+id+'"><img data-src="'+id+'" alt="'+name[k]+'">'+extra+'</div>'+(bottom?'<div class="ruler">'+bottom+'</div>':'')+'</figure>'
}
function grid(arr,fn,n=arr.length){return '<div class="cards" style="--n:'+n+'">'+arr.map(fn).join('')+'</div>'}
function allMeasures(){
 return table(['静置测量 · mm',...keys.map(k=>name[k])],labels.map((l,i)=>[l,...keys.map(k=>dec(M[k].m[i])+(i===10?'%':''))]),3)
}
function wear(){
 let pure=s.mode==='body',arr=selected(pure)
 return lead('先看全身比例，再看衣服如何落在身体上','统一颈根标高、相机尺度和地面。A0 保留上一版，A1 至 A3 逐步调整肘位与腰胯。')+
 '<div class="split"><div class="bar">'+row('mode',{wear:'完整穿衣',clay:'穿衣灰模',body:'人体灰模'})+tick('bone','叠加骨架')+'</div>'+group(pure)+'</div>'+
 '<div class="bar">'+angles.map((a,i)=>btn('a',a,a+'° '+planes[i])).join('')+'</div>'+
 grid(arr,k=>card(k,k+'-'+s.mode+s.a,s.a+'°',s.bone?skeleton(k,1,s.a,650,1120,1870,880):'','髋高 '+dec(M[k].m[7])+'　·　上臂 '+dec(M[k].m[10])+'%'),arr.length===6?3:arr.length)+
 note(pure?'展示身体底模、头发与基础短裤。参考 PMX 的衣下躯干有缺片，仅在穿衣和穿衣灰模中并排对照。':'建议切换到 90° 和 180°，观察袖口、腰线和裙摆之间的距离。基石少女采用 Cycles，参考角色使用原贴图顶点采样预览。比较曲面请选穿衣灰模。')+
 '<h3>全身主要骨段</h3>'+allMeasures()
}
function bones(){
 let arr=selected(false)
 return lead('骨段分配怎样改变关节落点','紫色为躯干，橙色为角色右侧，青色为左侧。按各模型主要关节投影连线。')+group()+ '<div class="bar">'+angles.map(a=>btn('a',a,a+'°')).join('')+'</div>'+
 grid(arr,k=>card(k,k+'-clay'+s.a,'F01',skeleton(k,1,s.a,650,1120,1870,880),'肩距 '+dec(M[k].m[0])+'　·　髋高 '+dec(M[k].m[7])),arr.length===6?3:arr.length)+
 allMeasures()+'<h3>相同肩臂输入与适配后姿态</h3><div class="bar">'+choose('pick',A)+btn('raw',1,'垂臂')+btn('raw',37,'双臂过顶')+'</div>'+
 grid([['A0','same','A0 原始输入'],[s.pick,'same',s.pick+' 相同输入'],[s.pick,'solved',s.pick+' 适配后']],([k,v,t])=>card(k,k+'-'+v+s.raw,'F'+s.raw,'','左腕 X '+dec(v==='same'?M[k].ctl.wrists[s.raw===1?0:1][0]:M[k].j[s.raw].wristL[0])+' mm',t))+
 note('相同输入组用 A0 的肩根、上臂与前臂局部矩阵重算。适配组根据各版臂长微调垂臂角度及过顶轨迹，减少袖口碰脸和手指穿插。三版静置骨段、服饰形变和饰件跟随都保留。')+
 '<h3>过顶时上衣两侧边长超过两倍的比例</h3>'+table(['场景','同肩臂输入','适配姿态','适配后左腕高度'],A.map(k=>[name[k],dec(M[k].ctl.raw.torso.frames[37][1],2)+'%',dec(M[k].e.torso.frames[37][1],2)+'%',dec(M[k].j[37].wristL[2])+' mm']))+
 '<p class="notes">骨长以 F0 静置关节中心距计，掌段取腕至中指根。髋高以地面为基准。参考保留自身骨长和关节间距，髋与肘的实际位置比总身高更值得比较。</p>'
}
function wire(){
 let pure=['neck','knee','pelvis','pin'].includes(s.wire),arr=selected(pure),f={sh:0,ax:37,arm:120,waist:1,leg:150,neck:0,knee:150,pelvis:0,pin:1}[s.wire]
 return lead('观察网格走向和关节附近的三角形','线框来自实际求值网格的可见三角边，包含多边形内部的三角化对角线。原有多边形、UV 和权重保持不变。')+
 '<div class="bar">'+row('wire',zones)+'</div>'+group(pure)+grid(arr,k=>card(k,k+'-wire'+s.wire,'F'+f+' · '+poses[f]),arr.length>=4?2:arr.length)+
 note(pure?'此处只比较基石少女四版。参考角色衣下皮肤有缺片，胸扣为基石少女独有。':'重点看腋下连向侧腰的长三角面、屈肘时的袖褶和髋部裙片。参考模型服装剪裁不同，检查网格能否分散形变，不追求一致的面数。')
}
let modes={pose:'穿衣动作',front:'正面拉伸',side:'侧面拉伸',detail:'肩部放大',bare:'人体动作'}
function motion(){
 let f=s.pose,pure=['detail','bare'].includes(s.motion),set=selected(pure)
 let heat=['front','side'].includes(s.motion),ang=heat?s.motion==='side'?78:0:s.motion==='bare'?f===0?0:68:(cam[f]||0)
 let valid=s.motion==='detail'?[1,13,37,85]:s.motion==='bare'?[0,120,130,140,150,160]:Object.keys(poses).map(Number)
 if(!valid.includes(f))f=s.pose=valid[0]
 if(s.motion==='bare')ang=f===0?0:68
 let z=s.area,arr=z==='blue'?A:keys
 return lead('同一动作下的形变和拉伸','按关键帧逐个检查。拉伸图以各自垂臂姿态为基准，红色表示至少一条有效三角边达到原长的两倍。')+
 '<div class="split"><div class="bar">'+row('motion',modes)+(s.motion==='detail'?'':tick('bone','骨架'))+'</div>'+group(pure)+'</div>'+
 '<div class="bar">'+valid.map(m=>btn('pose',m,m+' '+poses[m])).join('')+'</div>'+
 (heat?'<div class="legend">'+['＜1.12×','1.12–1.25×','1.25–1.50×','1.50–2.00×','≥2.00×','非测试部件'].map((l,i)=>'<span><i style="background:'+['#407d98','#39b7a2','#fbd675','#f38d41','#df393d','#7e8ea0'][i]+'"></i>'+l+'</span>').join('')+'</div>':'')+
 grid(set,k=>card(k,k+'-'+(heat?'stress'+f+'_'+ang:s.motion+f),'F'+f+' · '+poses[f],s.bone&&s.motion!=='detail'?skeleton(k,f,ang,790,940,2070,945):'','上衣侧区 '+dec(M[k].e.torso.frames[f][1],2)+'%　·　腰裙 '+dec(M[k].e.lower.frames[f][1],2)+'%'),set.length>=4?set.length===6?3:2:set.length)+
 '<div class="bar"><strong>测量分区</strong>'+row('area',{torso:'上衣两侧',lower:'腰部与裙摆',blue:'蓝色外衣主体',skin:'身体皮肤'})+'</div>'+
 table(['F'+f+'　'+poses[f],'有效边','超过两倍','所占比例','95 分位','最大倍数'],arr.map(k=>{let g=M[k].e[z],r=g.frames[f];return [name[k],fmt(g.n),fmt(r[0]),dec(r[1],2)+'%',dec(r[2],2)+'×',dec(r[3],2)+'×']}),3)+
 '<h3>各姿态超过两倍的边占比 · %</h3>'+table(['选定分区',...Object.values(poses)],arr.map(k=>[name[k],...Object.keys(poses).map(p=>dec(M[k].e[z].frames[p][1],2))]),1+Object.keys(poses).indexOf(String(f)))+
 note('各版按自身 F1 的有效边取样，剔除初长 ≤ 2 mm 的边。上衣侧区取 |X| 70–200 mm、Z 1150–1390 mm。腰裙区取 |X| ≤ 240 mm、Z 680–1070 mm。不同裁片覆盖和密度会影响统计，倍数反映网格变形，无法直接换算织物应力。')+
 '<h3>重点接触抽检 · 相交三角形对数</h3>'+table(['F'+f,'身体与白裙','身体与袖部','扣件及丝带相关','白裙自交','袖口与头脸头发'],A.map(k=>[name[k],...M[k].hits[f].map(fmt)]))+
 '<p class="notes">排除共享顶点与 0.002 mm 以内的同点接缝。固定座和翻领、金属拼件等装配接触不必然可见。迈步、屈膝和坐姿保留实际穿插。新增帧用于极限姿态检查，未解算裙摆、后坠饰和头发物理。</p>'
}

function pins(){
 if(!A.slice(1).includes(s.pick))s.pick='A2';let k=s.pick
 let match=t=>'<figure><figcaption><b>'+t+'</b><small>5.483 s</small></figcaption><div class="stage" data-id="ref" style="aspect-ratio:960/760"><img class="ori" data-src="ref">'+(t.includes('叠')?'<img data-src="'+k+'-pinmatch" class="top" id="fade" style="opacity:'+s.opacity/100+'">':'')+'</div></figure>'
 let x=data.pin.before,y=data.pin.after
 return lead('保持翼展，重新校准主环和星冠','校准依据为《下载（6）》的未标注画面。翼尖固定，外缘与内缘分别收窄，保留穿带环、丝带和安装座。')+
 '<div class="split"><div class="bar">'+choose('pick',A.slice(1))+row('pin',{match:'参考机位',macro:'正视',r45:'斜前',r90:'正侧',crown:'俯视'})+'</div>'+tick('dark','深底')+'</div>'+
 '<div class="cards" style="--n:3">'+match('原始视频帧')+card('A0','A0-pin'+s.pin,'旧胸扣')+card(k,k+'-pin'+s.pin,'校准后')+'</div>'+
 '<div class="cards" style="--n:2">'+match('翻领对齐 · 叠图')+'<div><div class="bar"><label for="opacity">原画</label><input id="opacity" type="range" min="0" max="100" value="'+s.opacity+'"><span>模型 <b id="value">'+s.opacity+'%</b></span></div>'+
 table(['以翼展为 100%','视频估计','A0','候选'],[['主环上部外跨','54–55',dec(x.ring_5pct.outer,2),dec(y.ring_5pct.outer,2)],['同高内跨','约 30',dec(x.ring_5pct.inner,2),dec(y.ring_5pct.inner,2)],['星冠高出两翼','约 38',dec(x.star_above_wing_pct,2),dec(y.star_above_wing_pct,2)],['星冠至下尖','约 68',dec(x.star_to_tongue_pct,2),dec(y.star_to_tongue_pct,2)]],3)+
 '<p class="notes">按双翼尖连线作横轴，向上移 0.05 倍翼展作平行截线。模型取 20.5° 俯视投影与主环边界的交点。三版共用同一校准轮廓和 128.22 mm 翼展。叠图按整条翻领配准，始终使用参考机位。</p>'+
 note('星冠至下尖仍短约 3.6 个百分点。保留 H0 穿带环、原有下尖和丝带，避免为了单帧叠合改变穿带关系。')+'</div></div>'+
 '<h3>同一视频中的其他视角</h3>'+grid([0,1,2,3],i=>card(k,'v'+i,'原帧','','',['4.17 s　肩扣','4.50 s　翻领','5.35 s　俯视','6.02 s　宽度'][i]))
}
function notes(){
 return lead('选型记录与使用范围','四套场景均可独立编辑。默认打开 A2 方便比较，尚未指定正式版本。')+
 table(['场景','变化范围','建议观察'],[['A0','V52.9-E2 原样保留，新增诊断帧','服装原有的松量和肩臂走势'],['A1','保持腰胯、肩距与总臂长，肘位上移','袖褶和肘心能否协调'],['A2','肩髋尺寸取中间值，调整大小臂、手掌、腿长','腰线、髋位、裙边与膝盖的关系'],['A3','主要四肢骨长接近双参考，保留原头面及颈部枢轴','长前臂、缩短的腰胯段与坐姿风险']])+
 '<h3>比例与姿态</h3>'+allMeasures()+
 '<h3>服装在测试动作中的反应</h3>'+
 table(['模型','过顶上衣侧区 >2×','坐姿腰裙 >2×','坐姿身体 × 白裙'],keys.map(k=>[name[k],dec(M[k].e.torso.frames[37][1],2)+'%',dec(M[k].e.lower.frames[160][1],2)+'%',M[k].hits[160]?M[k].hits[160][0]+' 对':'无同款裁片']))+
 note('A2 在手臂分段和髋位上更接近参考，坐姿仍需处理。A3 的上衣侧区在过顶时略好，但原有裙片在坐姿下拉伸更明显。正式重建应优先考虑袖窿、腋下和坐姿裙片。')+
 '<h3>固定同一批网格边复核</h3>'+table(['场景','过顶 · 上衣侧区','坐姿 · 腰裙','坐姿腰裙超过两倍的边数'],A.map(k=>[name[k],dec(data.common['上衣侧区'][k][37][2],2)+'%',dec(data.common['腰裙'][k][160][2],2)+'%',fmt(data.common['腰裙'][k][160][1])]))+
 '<p class="notes">将 A0 的取样位置固定，只保留四版垂臂时初长都超过 2 mm 的同编号边，得到上衣侧区 6,790 条和腰裙 41,380 条。该表用于排除各版取样区域变化的影响。跨模型比较请使用前表。</p>'+
 '<h3>如何复核</h3><p>Blender 5.3.1 里通过右上角场景选择器切换 A0–A3。F0 是 A 字，F1–109 为举臂及招手。F120、130、140、150、160 为新增的关节检查姿态，F170 回到垂臂。它们之间的过渡未做步态和布料求解。</p>'+
 '<p>原版 E2 的 126 个网格、156 骨与 A0 的 0–109 帧逐帧核对。A1–A3 使用原多边形、UV、蒙皮权重以及骨名和层级。独立网格、骨架、动作和形态键，共享材质。282 对原始接缝顶点在四版 11 姿态的最大分离量为 0 mm。</p>'+
 '<p>女管理员为无面具版，小刻为 SweetPie。原 PMX 骨长统一至颈根 1386.6 mm。上肢以 A0 的肩根运动及骨段方向重放，下肢按髋位移与双踝目标求解。保留原 BDEF 蒙皮，未使用游戏原生动画、服装物理或游戏着色器。女管理员坐姿后飘带有少量点低于地面。</p>'+
 '<p>相交按求值三角形筛查，未处理全部服装穿插。测试用手臂驱动和各形变层须在运行端重新实现。当前交付仅用于选型，未改动原基准、网页端或物理缓存。可在工程包的 Audit 中查看原始检测数据。</p>'
}
let renderers=[wear,bones,wire,motion,pins,notes]
function draw(){
 $('tabs').innerHTML=tabs.map((n,i)=>btn('tab',i,'0'+(i+1)+'　'+n)).join('')
 $('page').innerHTML=renderers[s.tab]()
 document.body.classList.toggle('dark',s.dark)
 document.querySelectorAll('#page img').forEach(el=>{el.src=img[el.dataset.src]})
 let r=$('opacity')
 if(r)r.oninput=()=>{s.opacity=+r.value;$('value').textContent=s.opacity+'%';$('fade').style.opacity=s.opacity/100}
}
function openPic(el){
 let box=$('big'),sample=el.querySelector('img'),w=el.offsetWidth,h=el.offsetHeight
 if(!w||!h)return
 box.innerHTML='';let dup=el.cloneNode(true);dup.querySelectorAll('[id]').forEach(x=>x.removeAttribute('id'))
 let k=Math.min(window.innerHeight*.83/h,window.innerWidth*.92/w,1700/w)
 dup.style.width=Math.round(k*w)+'px';dup.style.height=Math.round(k*h)+'px'
 box.append(dup);$('title').textContent=el.parentNode.querySelector('figcaption b').textContent;Z.showModal()
}
document.addEventListener('click',e=>{
 let n=e.target.closest('[data-k]');if(n&&n.tagName==='BUTTON'){let k=n.dataset.k,v=n.dataset.v;change(k,isNaN(+v)?v:+v);return}
 let x=e.target.closest('.stage');if(x){if(Z.open)Z.close();else openPic(x)}
 if(e.target===Z)Z.close()
})
document.addEventListener('change',e=>{let el=e.target;if(el.dataset.k)change(el.dataset.k,el.type==='checkbox'?el.checked:el.value)})
document.addEventListener('keydown',e=>{
 if(Z.open||!['ArrowLeft','ArrowRight'].includes(e.key)||e.target.matches('input,select'))return
 let key=['a','a','wire','pose','pin',null][s.tab];if(!key)return
 let arr=Array.from(document.querySelectorAll('#page button[data-k="'+key+'"]'));if(!arr.length)return
 let idx=arr.findIndex(b=>b.classList.contains('on'));arr[(idx+arr.length+(e.key==='ArrowLeft'?-1:1))%arr.length].click()
})
draw()
