const $=s=>document.getElementById(s),M=data.m,A=['A0','A3','B1','B2','B3'],B=A.slice(2),keys=[...A,'D','X'],cam={120:35,130:-30,140:63,150:65,160:70}
const names={A0:'A0　原版衣裙',A3:'A3　原参考骨段',B1:'B1　直接试穿',B2:'B2　腰胯适配',B3:'B3　全身适配',D:'女管理员',X:'小刻'}
const tabs=['八向试衣','骨架与比例','衣物剖面','动作回放','关键姿态','局部拓扑','胸扣校准','检查记录']
const poses={0:'A 字',1:'垂臂',13:'平举',25:'斜举',37:'过顶',85:'招手',120:'屈肘',130:'前交臂',140:'迈步',150:'屈膝',160:'坐姿'}
const zones={sh:'肩颈与袖根',ax:'过顶腋下',arm:'屈肘',waist:'腰与侧裙',leg:'屈膝',neck:'锁骨',knee:'膝关节',pelvis:'髋部',pin:'胸扣'}
const metrics=['肩关节间距','上臂长','前臂长','腕至中指根','双髋间距','大腿长','小腿长','髋高','膝高','颈根到髋','上臂占比']
const colors={A0:'#556a82',A3:'#c77b40',B1:'#c24361',B2:'#1577ac',B3:'#00857c',D:'#7762ba',X:'#b95ba2'}
const s={tab:0,group:'five',pick:'B3',pair:'A0',angle:0,mode:'wear',bone:false,dark:false,wire:'sh',pose:37,motion:'pose',part:'waist',against:'A0',pver:'B3',opacity:50,pin:'match',area:'torso',f:37,rate:12,region:'waist',split:50,compare:'B3'}
let timer=null
const dec=(n,t=1)=>n==null?'—':Number(n).toFixed(t),lead=(a,b)=>'<h2>'+a+'</h2><p>'+b+'</p>',note=(t,w=false)=>'<div class="note '+(w?'warn':'')+'">'+t+'</div>'
function btn(k,v,l){return '<button data-k="'+k+'" data-v="'+v+'" class="'+(s[k]===v?'on':'')+'">'+l+'</button>'}
const row=(k,obj)=>Object.entries(obj).map(([a,b])=>btn(k,isNaN(+a)?a:+a,b)).join(''),check=(k,l)=>'<label><input type="checkbox" data-k="'+k+'" '+(s[k]?'checked':'')+'> '+l+'</label>'
const choose=(k,ar)=>'<select data-k="'+k+'">'+ar.map(n=>'<option value="'+n+'" '+(s[k]===n?'selected':'')+'>'+names[n]+'</option>').join('')+'</select>'
const bar=t=>'<div class="bar">'+t+'</div>',grid=(ar,fn,n=ar.length)=>'<div class="grid '+(n<=2?'large':'')+'" style="--n:'+n+'">'+ar.map(fn).join('')+'</div>'
function table(h,rr,hi=-1){return '<div class="scroll"><table><thead><tr>'+h.map(n=>'<th>'+n+'</th>').join('')+'</tr></thead><tbody>'+rr.map(r=>'<tr>'+r.map((v,i)=>'<td class="'+(hi===i?'em':'')+'">'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function group(only=false){
 let t=row('group',only?{five:'五版',cand:'三候选',two:'双版'}:{five:'五版',cand:'三候选',ref:'候选与参考',two:'双版',all:'全部'})
 if(s.group==='two')t+=choose('pair',only?A:keys)
 if(s.group==='two'||s.group==='ref')t+=choose('pick',A)
 return bar(t+check('dark','深色底'))
}
function set(only=false){
 let a=s.group==='two'?[only&&!A.includes(s.pair)?'A0':s.pair,s.pick]:s.group==='cand'?B:only||s.group==='five'?A:s.group==='ref'?[s.pick,'D','X']:keys
 return [...new Set(a)]
}
function bones(k,f,a,w,h,scale,z,ghost=false){
 let b=M[k].j[f],u=Math.cos(a*Math.PI/180),v=Math.sin(a*Math.PI/180),xy=([x,y,t])=>[w/2+(u*x+v*y)*h/scale,h/2-(t-z)*h/scale]
 let lines=[['spine','ribs','chest','neck','head']]
 for(let side of ['R','L'])lines.push(['chest',...['clavicle','shoulder','elbow','wrist','finger'].map(t=>t+side)],['spine',...['hip','knee','ankle','toes'].map(t=>t+side)])
 let html='<svg viewBox="0 0 '+w+' '+h+'" preserveAspectRatio="none" fill="none" stroke-linecap="round" stroke-linejoin="round">'
 lines.forEach((l,i)=>{
  let p=l.map(n=>xy(b[n])),c=ghost?'#e04c5d':i===0?'#bf91ff':i<=2?'#ffad39':'#1dded1',pts=p.map(j=>j.join(',')).join(' ')
  html+='<polyline stroke="#152f46" opacity=".74" stroke-width="6" points="'+pts+'"/><polyline stroke="'+c+'" stroke-width="3.6" points="'+pts+'"/>'
  for(const [x,y]of p)html+='<circle cx="'+x+'" cy="'+y+'" r="5" stroke="#102c43" stroke-width="2" fill="'+c+'"/>'
 })
 return html+'</svg>'
}
function card(k,id,caption='',extra='',foot='',title=''){
 if(!img[id])throw Error(id)
 return '<figure class="k-'+k+'"><figcaption><b>'+(title||names[k])+'</b><small>'+caption+'</small></figcaption><div class="stage'+(id==='ref'?' ori':'')+'" data-key="'+k+'"><img data-src="'+id+'" alt="'+id+'">'+extra+'</div><div class="foot">'+foot+'</div></figure>'
}
const matrix=(title,ks,rows)=>table([title,...ks.map(k=>names[k])],rows.map(([n,get])=>[n,...ks.map(k=>get(k))]),ks.includes('B3')?ks.indexOf('B3')+1:-1)
const angles=()=>bar(['正前','右斜前','右侧','右斜后','背面','左斜后','左侧','左斜前'].map((n,i)=>btn('angle',i*45,i*45+'° '+n.replace('右','').replace('左',''))).join(''))
function wear(){
 let pure=s.mode==='body',ar=set(pure)
 return lead('保持 A0 的腰线与裙长，观察关节落点变化','A0 和 A3 为 V52.10 对照。B1 直接套用原衣裙，B2 调整腰胯体表，B3 继续校准肩带、脊柱及四肢。')+
 '<div class="sp">'+bar(row('mode',{wear:'完整穿衣',clay:'穿衣灰模',body:'人体灰模'})+check('bone','骨架叠加'))+group(pure)+'</div>'+angles()+
 grid(ar,k=>card(k,k+'-'+s.mode+s.angle,s.angle+'°',s.bone?bones(k,1,s.angle,650,1120,1870,880):'','髋高 '+dec(M[k].m[7])+' mm　·　上臂 '+dec(M[k].m[10])+'%'))+
 note(pure?'两位参考角色有衣下网格缺片，单独的人体灰模只展示基石少女五版，保留基础短裤。':'基石少女为 Cycles 实渲，两位参考为 PMX 原贴图顶点采样。比较曲面请选穿衣灰模。B1 的腰胯有穿插，特意保留供判断。')+
 '<h3>原版衣裙复核　·　F1 自然垂臂</h3>'+garment()+overlay()
}
function overlay(){
 let a=s.angle,k=s.compare
 return '<h3>同机位轮廓叠图　·　'+a+'°</h3><div class="wide"><div>'+
 bar('A0 <input type="range" aria-label="轮廓叠图" id="mixrange" min="0" max="100" value="'+s.split+'">'+choose('compare',A.slice(1)))+
 '<p>切换页面上方的八向按钮，拖动滑块比较穿衣灰模。只调整两张真实渲染图的透明度，保持投影尺度一致。</p>'+
 note('建议先选 A3，观察白裙下摆和腰部位置的变化。再切到 B3，检查袖口、翻领与外衣整体轮廓。')+
 '<p class="subtle">横向虚线从上至下标出 A0 的 Z 1090 腰部测量位置、蓝色外衣与白裙最低点。</p></div>'+
 '<div style="max-width:410px;width:100%;margin:auto">'+card(k,'A0-clay'+a,'A0　/　'+k,
 '<img class="top" id="veil" data-src="'+k+'-clay'+a+'" style="opacity:'+s.split/100+'"><svg viewBox="0 0 650 1120">'+[1090,817.9,772.4].map((v,i)=>'<path stroke="'+['#187d83','#2d4e9f','#df7331'][i]+'" stroke-width="1.8" stroke-dasharray="6 4" d="M65 '+(560-(v-880)*1120/1870)+'H585"/>').join('')+'</svg>')+'</div></div>'
}
function garment(){
 let g=k=>data.metrics[k].garment
 return matrix('毫米',A,[['白裙最低点',k=>dec(g(k).layers.Dress.hem.min.z)],['蓝衣最低点',k=>dec(g(k).layers['0940'].hem.min.z)],['侧叠裙最低点',k=>dec(g(k).layers.Cascade.hem.min.z)],['蓝色外衣宽 · Z 1090',k=>dec(g(k).layers['0940'].sections['1090'].width)],['腰侧单点余量',k=>dec(data.waist[k],2)],['腰部截面宽深最大变化',k=>dec(g(k).waistMax,3)],['五层摆点最大偏移',k=>dec(g(k).hemMax,3)],['腰裙同顶点最大偏移',k=>dec(g(k).pointMax,3)]])
}
function rig(){
 let ar=set()
 return lead('同尺度对照主要骨段','橙色为角色右侧，青色为左侧，紫色为躯干。连线表示关节中心，头发与衣物辅助骨不在简图上显示。')+group()+angles()+
 grid(ar,k=>card(k,k+'-clay'+s.angle,'F1',bones(k,1,s.angle,650,1120,1870,880),'肩高 '+dec(M[k].j[0].shoulderL[2])+' mm'))+
 matrix('静置 · mm',keys,[...metrics.map((n,i)=>[n,k=>dec(M[k].m[i])+(i===10?'%':'')]),['左肩高 Z',k=>dec(M[k].j[0].shoulderL[2])],['左肩纵深 Y',k=>dec(M[k].j[0].shoulderL[1])],['12 关节位置 RMS',k=>dec(data.metrics[k].joints.rms,3)]])+
 note('RMS 比较静置时双侧肩、肘、腕、髋、膝、踝到女管理员与小刻对应关节中点的三维距离。它反映骨架的拟合程度，不能单独衡量动画表现。') 
}
function cut(){
 let ar=[...new Set([s.against,s.pick])],t={waist:'腰胯横剖',hem:'衣裙纵剖',chest:'胸前衣层',ring:'上半环',seat:'坐姿纵剖'}
 return lead('检查腰线、裙摆与衣层间隙','所有剖线来自实际求值网格与平面相交。选择任意两版并排，点击图像查看细节。')+bar(row('part',t))+bar(choose('against',A)+' 与 '+choose('pick',A))+
 grid(ar,k=>card(k,k+'-'+s.part,t[s.part]))+note('腰侧单点余量取 Z = 1070 mm、向前 20 mm 处，沿正 X 方向比较白裙与身体交点。负值表示该处身体越过白裙。此读数仅代表这条射线。')+garment()
}
const keyLegend=()=>bar([['#407d98','≤1.12 倍'],['#39b7a2','1.12–1.25'],['#fbd675','1.25–1.5'],['#f38d41','1.5–2'],['#df393d','≥2 倍'],['#7e8ea0','非统计区']].map(([c,l])=>'<span><i class="tag" style="background:'+c+'"></i>'+l+'</span>').join('　'))

function plot(ar,ytitle,maxx,lo,hi,trace,mark=true){
 const xx=i=>68+i/maxx*888,yy=y=>171-142*(y-lo)/(hi-lo)
 let out='<div class="plot"><svg viewBox="0 0 984 201"><text x="12" y="16" fill="#294660">'+ytitle+'</text>'
 for(let j=0;j<=4;j++){
  let g=lo+(hi-lo)*j/4
  out+='<path stroke="#dce5ed" d="M68 '+yy(g)+'H956"/><text fill="#546b82" text-anchor="end" x="60" y="'+(yy(g)+4)+'">'+dec(g)+'</text>'
 }
 for(let i of mark?[1,13,25,37,61,85,109,120,130,140,150,160,170]:[1,20,40,60,79])out+='<text x="'+xx(i-1)+'" y="191" fill="#53677a" text-anchor="middle">'+i+'</text>'
 for(let k of ar)out+='<polyline fill="none" stroke-linejoin="round" stroke="'+colors[k]+'" stroke-width="2.2" points="'+trace(k).map((z,i)=>xx(i)+','+yy(z)).join(' ')+'"/>'
 if(mark)out+='<line id="cursor" x1="'+xx(s.f-1)+'" x2="'+xx(s.f-1)+'" y1="25" y2="172" stroke="#142941" stroke-width="1.6" stroke-dasharray="3 2"/>'
 return out+'</svg></div>'+bar(ar.map(k=>'<b style="color:'+colors[k]+'">● '+names[k]+'</b>').join('　'))
}
function film(){
 const ar=set(),d=data.film.models,trace=k=>d[k][s.area],hi=Math.max(1,Math.ceil(Math.max(...ar.flatMap(k=>trace(k)))))
 return lead('连续动作　·　逐帧比较拉伸','从垂臂、双臂过顶到招手，再观察交臂、迈步、屈膝和坐下。第 110–140 帧逐渐转至 65°。')+group()+
 '<div class="flow"><button id="play">▶ 播放</button><button id="prev">−1</button><input aria-label="帧" id="seek" type="range" min="1" max="170" value="'+s.f+'"><button id="next">+1</button><strong id="frame" class="mono">F'+s.f+'</strong><select id="rate">'+[6,12,24].map(n=>'<option value="'+n+'" '+(n===s.rate?'selected':'')+'>'+n+' 帧/秒</option>').join('')+'</select></div>'+
 bar(row('f',Object.fromEntries(Object.entries(poses).filter(q=>q[0]!=='0'))))+keyLegend()+
 grid(ar,k=>card(k,k+'-'+s.f,'','',filmNote(k)))+
 '<h3>超过两倍原长的边占比</h3>'+bar(row('area',{torso:'上衣侧区',lower:'腰裙'}))+
 plot(ar,'占比 / %',169,0,hi,trace)+note('按各版 F1 的同一空间范围选边，排除原长 ≤ 2 mm 的短边。红色表示该三角形至少有一条有效边达到原长两倍。此图只反映几何拉伸。动作属于测试姿态序列，未运行布料物理。')
}
function filmNote(k){let d=data.film.models[k];return '上衣 '+dec(d.torso[s.f-1],2)+'%　腰裙 '+dec(d.lower[s.f-1],2)+'%<br>鞋底 Z '+dec(d.sole_min_mm[s.f-1])+' mm'+(A.includes(k)?'<br>白裙自交 '+data.contact.models[k].self[s.f-1]+' 对':'')}
function stop(){clearInterval(timer);timer=null;if($('play'))$('play').textContent='▶ 播放'}
function seek(f){
 s.f=Math.max(1,Math.min(170,f))
 $('frame').textContent='F'+String(s.f).padStart(3,'0');$('seek').value=s.f
 for(const el of document.querySelectorAll('#page .stage')){
  const k=el.dataset.key,pic=el.firstElementChild,id=k+'-'+s.f;pic.src=img[id];pic.dataset.src=id;el.nextElementSibling.innerHTML=filmNote(k)
 }
 const pos=68+888*(s.f-1)/169
 $('cursor').setAttribute('x1',pos);$('cursor').setAttribute('x2',pos)
 document.querySelectorAll('#page button[data-k="f"]').forEach(b=>b.classList.toggle('on',+b.dataset.v===s.f))
}
function motion(){
 const m=s.motion,detail=m==='detail',ar=set(detail),heat=['front','side'].includes(m),f=s.pose,a=heat?(m==='side'?78:0):(cam[f]||0)
 const list=detail?{1:'垂臂',13:'平举',37:'过顶',85:'招手'}:poses
 return lead('关键姿态　·　衣物与拉伸','穿衣视图突出动作方向，正面与侧面的热力图固定视角，可叠加骨架。')+bar(row('motion',{pose:'完整穿衣',front:'正面拉伸',side:'侧面拉伸',detail:'肩袖特写'})+(detail?'':check('bone','叠加骨架')))+bar(row('pose',list))+group(detail)+(heat?keyLegend():'')+
 grid(ar,k=>card(k,k+'-'+(heat?'stress'+f+'_'+a:m+f),'F'+f,!detail&&s.bone?bones(k,f,a,790,940,2070,945):'','上衣 '+dec(M[k].e.torso.frames[f][1],2)+'%　腰裙 '+dec(M[k].e.lower.frames[f][1],2)+'%'),detail?2:ar.length)+
 '<h3>同一批网格边 · F'+f+'</h3>'+matrix('基石少女',A,['上衣侧区','腰裙'].flatMap(n=>[[n+' > 2 倍',k=>dec(data.common[n][k][f][2],3)+'%'],[n+' 第 95 百分位',k=>dec(data.common[n][k][f][3],2)+' 倍']]))+
 note('表中按 A0 划定区域，并在五版中保留原长均超过 2 mm 的同一批边。上方各图按自身姿态分区，分母略有差别。两位参考按 PMX 蒙皮和逆运动学重放，未模拟游戏内物理。')
}
function wires(){
 const pure=['neck','knee','pelvis','pin'].includes(s.wire),ar=set(pure),f={sh:0,ax:37,arm:120,waist:1,leg:150,neck:0,knee:150,pelvis:0,pin:1}[s.wire]
 return lead('局部拓扑　·　保留原有面连接','显示可见三角边，包含多边形的三角化对角线。请重点观察肩袖交界、屈肘和裙腰。')+bar(row('wire',zones))+group(pure)+grid(ar,k=>card(k,k+'-wire'+s.wire,'F'+f+' '+poses[f]),Math.min(ar.length,2))+
 '<h3>分区几何密度</h3>'+regions()
}
function regions(){
 const get=k=>data.metrics[k].regions[s.region]
 return bar(row('region',{upper:'上衣',sleeve:'袖子',waist:'腰部',skirt:'裙部',hand:'手部',thigh:'大腿'}))+
 matrix('同尺度分区',keys,[['三角面数量',k=>get(k).n||'—'],['三角面 / 100 cm²',k=>dec(get(k).density)],['最小角 < 10° 占比',k=>get(k).slim==null?'—':dec(get(k).slim)+'%'],['中位边长 mm',k=>dec(get(k).edge,2)]])+
 note('分区结果会受到衣片层数、遮挡与缺失皮肤影响。空值表示没有可比样本。原版腰部与手部的网格密度偏高，保留到正式拓扑阶段再调整。')
}
function pin(){
 let k=s.pver,p=data.pin
 return lead('胸扣上半环　·　消除星冠两侧的折返','以《下载（6）》未标注画面为准。A3 为修正前，三候选使用同一条重拟合的三维曲线。')+
 bar(choose('pver',B)+row('pin',{match:'参考机位',macro:'正面',r45:'斜侧',r90:'正侧',crown:'俯视'}))+
 grid(['ref','A3',k],q=>q==='ref'?card('D','ref','5.483 s','','','《下载（6）》'):card(q,q+'-pin'+s.pin,q==='A3'?'原主环':'新主环'))+
 '<div class="wide"><div><h3>按翻领对齐的投影叠图</h3>'+bar('原画 <input id="fade" type="range" min="0" max="100" aria-label="叠图比例" value="'+s.opacity+'"> 模型 <b id="pct">'+s.opacity+'%</b>')+
 card(k,'ref','20.5°','<img id="mix" class="top" data-src="'+k+'-pinmatch" style="opacity:'+s.opacity/100+'">')+'</div><div><h3>几何与投影检查</h3>'+
 table(['翼展百分比','视频估计','A3',k],[['主环上缘外跨','54–55',dec(p.before.ring_5pct.outer,2),dec(p.after.ring_5pct.outer,2)],['同高内跨','约 30',dec(p.before.ring_5pct.inner,2),dec(p.after.ring_5pct.inner,2)],['星冠到下尖','约 68',dec(p.before.star_to_tongue_pct,2),dec(p.after.star_to_tongue_pct,2)],['亮边最大三维转角','—',dec(p.arc_before.peak3_deg,2)+'°',dec(p.arc_after.peak3_deg,2)+'°'],['投影反向转角数','—',p.arc_before.reversals,p.arc_after.reversals]],3)+
 note('在翼尖连线上方 5% 翼展处截取投影。翼展 '+dec(p.after.wing_mm,3)+' mm，保留下半环、H0 穿带环、支座与丝带。星冠到下尖仍比视频估计短约 3.6 个百分点。')+'</div></div>'+
 '<h3>沿上半环亮边的投影转角</h3>'+plot(['A3',k],'相邻线段有符号转角 / °',78,-8,12,n=>n==='A3'?p.arc_before.turn_deg:p.arc_after.turn_deg,false)+
 '<p>沿上半环从一翼到另一翼取 81 个连续顶点。曲线落到零线以下表示局部转向反转。高光变化还会受倒角和照明影响。</p>'+
 grid(Object.keys(img).filter(n=>/^v[0-9]+$/.test(n)).map(n=>n),q=>card('D',q,'','','','视频补充画面'))
}
function audit(){
 return lead('检查记录　·　选型边界','五个场景沿用原有顶点顺序、面连接和 UV。B3 试调了服饰控制与权重。正式拓扑、烘焙、运行端和物理尚未变更。')+
 matrix('每版 126 个网格',A,[['调整静置矩阵的骨骼数',k=>data.status[k].n],['变化的权重或顶点组物件数',k=>data.status[k].w.length],['282 对接缝最大间距 mm',k=>dec(data.status[k].seam,5)]])+
 '<h3>170 帧连续检查</h3>'+matrix('测试序列出现相交的帧数',A,[['人体 × 白裙',k=>data.contact.summary[k].skin.nonzero],['内层短裤 × 白裙',k=>data.contact.summary[k].inner.nonzero],['蓝色外衣主体 × 白裙',k=>data.contact.summary[k].coat.nonzero],['白裙自交',k=>data.contact.summary[k].self.nonzero],['自交峰值 · 三角面对',k=>data.contact.summary[k].self.max],['鞋底最低 Z · mm',k=>dec(Math.min(...data.film.models[k].sole_min_mm),2)]])+note('B3 的三项白裙层间检查在 170 帧中均未发现相交。第 143–169 帧仍有局部白裙自交，峰值 39 对三角面。袖根拉伸与配件接触仍需单独处理。',true)+
 '<h3>关键姿态的相交三角面对</h3>'+bar(row('pose',poses))+
 matrix('F'+s.pose,A,['人体 × 白裙','内层短裤 × 白裙','人体 × 袖饰及袖片','胸扣或丝带 × 其他部件','白裙自交','蓝外衣 × 白裙','人体自交'].map((n,i)=>[n,k=>M[k].hits[s.pose][i]]))+
 note('相交面片对数不等于可见穿模处数。金属安装、饰边等处可能有设计重叠。请结合穿衣图和剖面判断。B1 的静态腰部穿插、抬臂时的腋下拉伸和坐姿的层间接触仍需关注。',true)+
 '<h3>建模指标</h3>'+regions()+
 '<h3>使用范围</h3><p>对照 A0、A3 来自 V52.10，保留 0–170 帧。B1 用 A3 人体直接试穿 A0 腰裙，B2 保留髋高并调整腰胯，B3 进一步重定位关节，使用四个裙片控制骨测试前后衣层。数值对比均采用相同地面和颈根标高。</p><p>女管理员及小刻使用原 PMX 网格、着色采样和权重，姿态按 A0 映射，与游戏内完整动画存在差别。未运行服装物理，未导出运行版，不复用旧碰撞缓存。角色原型署名 宁嗲我叫那路多。</p>'
}
const pages=[wear,rig,cut,film,motion,wires,pin,audit]
function draw(){
 stop()
 if(s.motion==='detail'&&![1,13,37,85].includes(s.pose)&&s.tab===4)s.pose=37
 $('nav').innerHTML=tabs.map((t,i)=>btn('tab',i,'0'+(i+1)+'　'+t)).join('')
 const p=$('page');p.className=s.dark?'dark':'';p.innerHTML=pages[s.tab]()
 p.querySelectorAll('[data-src]').forEach(q=>{if(!img[q.dataset.src])throw Error(q.dataset.src);q.src=img[q.dataset.src]})
 if($('mixrange'))$('mixrange').oninput=e=>{s.split=+e.target.value;$('veil').style.opacity=s.split/100}
 if($('fade'))$('fade').oninput=e=>{s.opacity=+e.target.value;$('pct').textContent=s.opacity+'%';$('mix').style.opacity=s.opacity/100}
 if($('play')){
  seek(s.f)
  $('play').onclick=()=>{if(timer)stop();else{timer=setInterval(()=>seek(s.f%170+1),1000/s.rate);$('play').textContent='Ⅱ 暂停'}}
  $('seek').oninput=e=>{stop();seek(+e.target.value)}
  $('prev').onclick=()=>{stop();seek(s.f-1)}
  $('next').onclick=()=>{stop();seek(s.f+1)}
  $('rate').onchange=e=>{s.rate=+e.target.value;if(timer){stop();$('play').click()}}
 }
}
document.addEventListener('click',e=>{
 let t=e.target.closest('button[data-k]')
 if(t){
  let k=t.dataset.k,v=t.dataset.v;s[k]=isNaN(+v)?v:+v
  if(k==='pose'&&s.motion==='detail'&&![1,13,37,85].includes(+v))s.motion='pose'
  draw();if(k==='tab')window.scrollTo(0,0);return
 }
 let st=e.target.closest('.stage')
 if(e.target.id==='close'||e.target.closest('#zoom')){$('zoom').close();return}
 if(st){stop();$('big').replaceChildren(st.parentElement.cloneNode(true));$('zoom').showModal()}
})
document.addEventListener('change',e=>{const el=e.target;if(!el.dataset.k)return;s[el.dataset.k]=el.type==='checkbox'?el.checked:el.value;draw()})
document.addEventListener('keydown',e=>{if(s.tab===3&&!$('zoom').open&&!['SELECT','INPUT','BUTTON'].includes(e.target.tagName)&&['ArrowRight','ArrowLeft',' '].includes(e.key)){e.preventDefault();if(e.key===' ')$('play').click();else{stop();seek(s.f+(e.key==='ArrowRight'?1:-1))}}})
draw()
