const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s)), main=$('main'), nav=$('nav')
const names={T1:'T1　原始对照',U1:'U1　肩袖精修',D:'女管理员',X:'小刻'}, all=['T1','U1','D','X'], pair=all.slice(0,2)
const tabs=['八向对比','局部拓扑','动作特写','连续形变','穿插与接缝','建模指标','肩宽与袖筒']
let cmp=0, cutpos=50, sv=0, page=0,angle=0,mode='natural',wire='sh',frame=37,sub='detail',time=null,fp=37,zoom=false,field='density',play=false
const modes={natural:'自然垂臂 · 穿衣',relaxbody:'自然垂臂 · 身体',relaxclay:'自然垂臂 · 灰模',wear:'同姿态 · 穿衣',body:'同姿态 · 身体',clay:'同姿态 · 灰模'}, angles=[0,45,90,135,180,225,270,315]
const spots={sh:'肩袖',ax:'举臂腋下',arm:'肘部',neck:'肩颈体表',hand:'手部',waist:'腰裙',pelvis:'骨盆',hem:'坐下后裙',leg:'腿部',knee:'膝后',boot:'鞋袜',pin:'胸扣保护区'}
const shots={0:'A 字',1:'垂臂',13:'平举',25:'斜举',37:'过顶',85:'招手',120:'屈肘',130:'交臂',140:'迈步',150:'屈膝',160:'坐下'}
const grp={detail:'肩根特写',hem155:'后裙特写',hem65:'侧裙特写',pose:'穿衣全身',front:'正面拉伸',side:'侧面拉伸'}
const tally={panelR:'右袖 × 肩部补片',panelL:'左袖 × 肩部补片',edgingL:'左袖口 × 嵌合饰件',edgingR:'右袖口 × 嵌合饰件',badge:'肩饰前端 × 翻领',ribbonChain:'飘带 × 腰链',seal2:'翻领 × 肩缝接条',seal3:'外套 × 肩缝接条',armcoatL:'左袖 × 外套',armcoatR:'右袖 × 外套',metalSleeve:'右袖 × 嵌合饰件',cuff:'左袖口 × 外套',seamClip:'翻领 × 外套',self:'白裙自交',sideSelf:'外叠裙自交',middleSelf:'中叠裙自交',turnSelf:'翻边自交',sideWhite:'白裙 × 外叠裙',midWhite:'白裙 × 中叠裙',turnWhite:'白裙 × 翻边',skin:'人体 × 白裙',inner:'内层 × 白裙',coat:'外套 × 白裙',skinSelf:'人体自交',skinInner:'人体 × 内层',skinL:'人体 × 左袖',skinR:'人体 × 右袖',skinCoat:'人体 × 蓝外套',skinHook:'人体 × 肩饰',hookRibbon:'肩饰 × 翻领',hookArm:'肩饰 × 袖',armL:'左袖自交',armR:'右袖自交',coatSelf:'外套自交',collar:'翻领自交',coatMiddle:'外套 × 中叠裙',waist:'腰饰 × 外套',belt:'腰饰 × 白裙',medal:'腰扣 × 白裙',collarMetal:'翻领 × 胸扣',collarSeat:'翻领 × 胸扣底座'}
const fmt=(x,n=1)=>x==null?'—':x.toLocaleString('zh-CN',{maximumFractionDigits:n})
const legend='<p>'+['≤ 1.12','1.12 – 1.25','1.25 – 1.5','1.5 – 2','≥ 2 倍','其余表面'].map((v,i)=>'<span class="tag"><i style="background:#'+['407d98','39b7a2','fbd675','f38d41','df393d','7e8ea0'][i]+'"></i>'+v+'</span>').join('')+'</p>'
const title=(a,b)=>'<h2>'+a+'</h2><p>'+b+'</p>'
const tab=(h,r)=>'<div class="tbl"><table><thead><tr>'+h.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+r.map(t=>'<tr>'+t.map(s=>'<td>'+s+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const cards=arr=>'<div class="cards">'+arr.map(([key,v])=>'<div><small>'+key+'</small><strong>'+v+'</strong></div>').join('')+'</div>'
const choose=(opts,v,fn)=>'<div class="menu">'+Object.entries(opts).map(([k,label])=>'<button data-key="'+k+'" data-f="'+fn+'" class="'+(String(v)==k?'on':'')+'">'+label+'</button>').join('')+'</div>'
const grid=(keys,get,cap=k=>names[k])=>'<div class="grid" style="--n:'+keys.length+'">'+keys.map(k=>'<figure class="'+(k=='U1'?'pick':'')+'"><figcaption>'+cap(k)+'</figcaption><img alt="'+cap(k)+'" src="'+img[get(k)]+'"></figure>').join('')+'</div>'
const box=html=>'<article>'+html+'</article>'
const listShots=()=>sub=='detail'?[1,13,37,85,130]:sub.startsWith('hem')?[140,150,160]:Object.keys(shots).map(Number)
function still(){
 const c=doc.check.scenes, m=doc.metric.U1.garment,base=({natural:'wear',relaxbody:'body',relaxclay:'clay'})[mode]||mode,alt=mode!=base
 return box(title('同尺度 · '+angle+'°',(alt?'U1 单独采用 F171，每侧上臂内收 3.25°。选择「同姿态」可隔离袖型变化。':'T1 与 U1 均为 F001，使用相同骨骼动作和机位。')+'参考角色按颈高对齐，穿衣图采用 PMX 基色近似。')+
 choose(modes,mode,'mode')+choose(Object.fromEntries(angles.map(n=>[n,n+'°'])),angle,'angle')+
 grid(base=='body'?pair:all,k=>k+'-'+(k=='U1'?mode:base)+angle,k=>k=='U1'&&alt?'U1　自然垂臂 · F171':names[k]))+
 box(title('轮廓复核','F001 单独比较白裙、蓝外衣裙和三层侧裙，不含袖片与翻领。腰部取五个横截面的宽度和深度，裙摆取各层最低点，水平轮廓取 32 个方向的最远点。')+
 cards([['腰部最大变化',fmt(m.waistMax,3)+' mm'],['裙长最大变化',fmt(m.hemMax,3)+' mm'],['衣裙水平外沿变化',fmt(m.pointMax,3)+' mm'],['同动作骨架核验',doc.check.skeleton_frames_equal?'171 / 171':'待核']])+
 '<small>身体灰模保留内层、头部与头发。参考模型的衣下人体覆盖不完整，身体单独展示仅比较本工程的两个版本。</small>')
}
function topology(){
 const keys=all.filter(k=>img[k+'-wire'+wire])
 return box(title('局部布线 · '+spots[wire],'T1 与 U1 显示可编辑网格边线，隐藏四边面内部的渲染对角线。参考角色显示原三角网格。')+
 choose(spots,wire,'wire')+grid(keys.slice(0,2),k=>k+'-wire'+wire))+(keys.length>2?box(grid(keys.slice(2),k=>k+'-wire'+wire)):'')+
 box('<b>检查要点</b><p>两袖各补 270 个顶点，保留原有缝点，沿肘窝和前臂重新布线。上臂外侧调整体表，肩关节位置保留。蓝外套局部调整裁片对角线，坐下时联动调整腰背和白裙。手、腿、鞋、胸扣和面部沿用 T1，便于复核。</p>')
}
function pose(){
 let keys=listShots()
 if(!keys.includes(frame))frame=keys[0]
 const isHeat=['front','side'].includes(sub)
 const tag=sub.startsWith('hem')?'hem'+frame+'_'+sub.slice(3):isHeat?'stress'+frame+'_'+(sub=='front'?0:78):sub+frame
 return box(title(shots[frame]+' · F'+String(frame).padStart(3,'0'),'点击相同帧查看不同角度，肩根与裙层特写使用独立近景机位。')+
 choose(grp,sub,'sub')+choose(Object.fromEntries(keys.map(n=>[n,shots[n]])),frame,'frame')+(isHeat?legend:'')+grid(all.filter(k=>img[k+'-'+tag]),k=>k+'-'+tag))
}
function setFilm(){
 let i=fp-1
 $('#val').textContent='F'+String(fp).padStart(3,'0')+' / 170'
 $('#slider').value=fp
 $$('#motion img').forEach((im,j)=>im.src=img[all[j]+(zoom?'Z':'')+'-'+fp])
 $$('#motion figcaption').forEach((t,j)=>{const k=all[j],a=doc.film.models[k]
 t.textContent=names[k]+'　'+fmt(a[fp>130?'lower':'torso'][i],3)+'%'})
 $('#zone').textContent=fp>130?'腰裙取样区 · Z680–1070 mm':'肩袖取样区'
 $$('.track i').forEach(el=>el.classList.toggle('active',Number(el.dataset.frame)==fp))
}
function film(){
 const pick=zoom?pair:all
 return box(title('连续形变 · 同步逐帧','百分比表示区域中长度超过垂臂时两倍的边所占比例。基线短于或等于 2 mm 的边不计。到第 131 帧，局部镜头和数据切换至腰裙。')+
 '<div class="menu"><button id="start" class="on">播放</button><button id="stop">暂停</button><button id="toggle">'+(zoom?'四人全身':'肩袖与后裙')+'</button><button id="prev">上一帧</button><button id="next">下一帧</button><input type="range" min="1" max="170" id="slider"><b id="val"></b><select id="speed"><option value="95">慢放</option><option value="42">原速</option><option value="200">逐步</option></select></div>'+
 '<div id="motion">'+grid(pick,k=>k+(zoom?'Z':'')+'-'+fp)+'</div>'+legend+'<b id="zone"></b>　/　颜色显示全衣最大边拉伸，百分比只统计取样区。F160 后腰的红色位于该范围上方，详见「建模指标」。未运行布料动力学。'+
 choose(Object.fromEntries(Object.entries(shots).filter(([k])=>+k>0)),fp,'fp'))+
 box('<h2>相交位置</h2><p>橙色为检出交叉的帧。点击色带定位到相应画面。</p>'+['collar','coatSelf','armL','armR','seal3','panelR','self'].map(n=>pair.map(k=>'<div class="track"><label>'+k+'　'+tally[n]+'</label><div class="band">'+doc.hit.models[k][n].map((v,i)=>'<i data-frame="'+(i+1)+'" class="'+(v?'bad':'')+'" title="F'+(i+1)+'　'+v+' 对"></i>').join('')+'</div></div>').join('')).join(''))
}
function go(){
 if(!play)return
 fp=fp%170+1;setFilm();time=setTimeout(go,Number($('#speed').value))
}
function pause(){play=false;clearTimeout(time)}
function stripInfo(){
 const drawStrip=(k,t)=>{
 const a=doc.quality[k],q=a.strip[t],p=q.edge
 const path=e=>'M'+e[0].join(' ')+'L'+e[1].join(' ')
 return '<figure><figcaption>'+k+'　F'+String(t).padStart(3,'0')+'　/　'+fmt(a.seam.length_mm[t],2)+' mm</figcaption><svg viewBox="-30 -22 60 44">'+
 '<path d="'+q.lines.map(path).join('')+'" stroke="#8da7b7" stroke-width=".24" fill="none"/><path d="'+path(p)+'" stroke="#d65731" stroke-width=".72"/>'+p.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r=".69" fill="#a94125"/>').join('')+
 '<path d="M-26 18h10" stroke="#193852" stroke-width=".42"/><text x="-26" y="16.5" font-size="2.1" fill="#193852">10 mm</text></svg></figure>'}
 return box(title('交臂时的肩缝 · 局部拉伸','左肩前侧接条 0943 的第 70–71 号边。以边中点为中心正投影，隐藏表层。标注值为三维边长，图上只显示正面投影。')+
 '<div class="chart">'+pair.map(k=>[1,130].map(t=>drawStrip(k,t)).join('')).join('')+'</div>'+
 '<p>U1 的两个端点分别固定在翻领和外套上，垂臂时更接近，交臂时分开。这条边从 3.00 mm 拉到 12.03 mm，达到约 4.01 倍。固定缝点仍重合，但接条本身受拉。可在连续形变页定位 F130。</p>'+
 title('袖片三角面 · F000–170','根据每帧实际三角化结果统计。新增中点所在的 74 处四边面固定切分方向，避免自动切分留下近共线的三角面。')+
 tab(['部位','三角面数','全程最小面积 / mm²','最小面积所在帧','面积低于 0.01 mm² 的累计面次'],pair.flatMap(k=>['0938','0939'].map((n,i)=>{let q=doc.quality[k].sleeves[n];return [k+(i?'　右袖':'　左袖'),q.n,fmt(q.min_mm2,3),q.smallest_frame,q.under_001_count]}))))
}
function contacts(){
 const z=doc.hit.summary, s=doc.check.scenes.U1
 return box(title('170 帧 · 表面相交','逐帧计算变形后的三角面。排除共顶点与顶点距离小于等于 0.002 mm 的重合缝。相交对数受网格密度影响，优先比较发生帧数。装饰与底座的接触需要结合近景判断。')+
 cards([['翻领自交帧数',z.T1.collar.nonzero+' → '+z.U1.collar.nonzero],['外套自交帧数',z.T1.coatSelf.nonzero+' → '+z.U1.coatSelf.nonzero],['验缝数量',doc.check.seam_count+' 对'],['最大缝点偏差',fmt(Math.max(...s.gap_mm),5)+' mm']])+
 tab(['检查部位','T1 帧数','U1 帧数','T1 峰值对数','U1 峰值对数','U1 首次峰值'],Object.entries(tally).map(([k,n])=>[n,z.T1[k].nonzero,z.U1[k].nonzero,z.T1[k].max,z.U1[k].max,z.U1[k].peakFrame||'—']))+
 '<p>其余鞋袜、袖口金属件、头颈与光羽等装配接触见工程中的 11 帧抽检。表中计数不代表穿透深度，也不能单凭零值判断所有动作都安全。两侧袖口及右袖饰件与布面仍有嵌合，单独列出。检查表包含全部出现相交的连续检测项，未计入 F171 展示姿态。</p>')+stripInfo()
}
function extent(){
 const format=(k,h)=>doc.film.models[k][h]
 return box(title('全程拉伸 · 发生频率与范围','比较 F001–170。每帧统计超过两倍原长的边数占比，再汇总达到条件的帧数和占比。肩袖的受拉范围收窄，零散受拉的帧数增加。')+
 tab(['区域和模型','出现帧数','平均占比','最大占比'],['torso','lower'].flatMap(h=>all.map(k=>{const s=format(k,h);return [(h=='torso'?'肩袖':'腰裙取样区')+' · '+names[k],s.filter(v=>v>0).length,fmt(s.reduce((a,b)=>a+b)/s.length,4)+'%',fmt(Math.max(...s),3)+'%']})))+
 title('后腰上沿 · 扩大取样范围','旧版按垂臂空间位置取样，腰裙区为 Z680–1070 mm，含进入区域的袖口。下表仅保留蓝外套、白裙和三层侧裙，并向上延伸至 Z1160 mm，横向均限定在中线两侧各 240 mm。')+
 tab(['五层衣片','T1 坐姿边数','U1 坐姿边数','T1 发生帧数','U1 发生帧数'],['lower','band','both'].map((h,i)=>[['Z680–1070','Z1070–1160','合计'][i],...['at160','frames'].flatMap(field=>pair.map(k=>doc.waist[k][h][field]))]))+
 '<p>F160 后腰处仍有 61 条超长边，蓝外套 46 条，侧叠裙 15 条，均在 Z1070 mm 以上。热图覆盖整件衣服，因此局部统计为零时仍可能看到其他区域的红色。</p>')
}
function metrics(){
 const c=doc.check.scenes,m=doc.metric,reg={upper:'上身衣片',sleeve:'袖片',waist:'腰部衣片',skirt:'裙摆',hand:'手部',thigh:'大腿'}
 return box(title('网格与骨架','身体和主要衣片按区域比较。两份参考包含的隐藏人体和饰件不同，网格总数仅用于核对规模。')+
 tab(['指标',...all.map(k=>names[k])],[['顶点',...all.map(k=>fmt(doc.scale[k][0]))],['三角面',...all.map(k=>fmt(doc.scale[k][1]))],['可编辑四边面',...pair.map(k=>fmt(c[k].total.q)),'—','—'],['12 关节 RMS / mm',...all.map(k=>fmt(m[k].joints.rms,4))],['过顶肩袖 >2 倍 / %',...all.map(k=>fmt(doc.film.models[k].torso[36],3))],['坐姿腰裙 >2 倍 / %',...all.map(k=>fmt(doc.film.models[k].lower[159],3))]])+
 '<p>12 个关节为双侧肩、肘、腕、髋、膝、踝。以女管理员和小刻同尺度坐标的平均值作为对齐目标。</p>'+
 choose({density:'每 100 cm² 三角面',slim:'最小角低于 10° 的比例 / %',edge:'边长中位数 / mm'},field,'field')+
 tab(['取样部位',...all.map(k=>names[k])],Object.entries(reg).map(([k,n])=>[n,...all.map(j=>fmt(m[j].regions[k][field],2))]))+
 '<p>按 A 字姿态下相同空间区域的三角形重心取样。横线表示该处缺少对应皮肤。袖片密度进入参考区间。裙摆细长三角形占比仍偏高。参考角色的内层与裁片数量不同，三角面总量仍有较大差距。详见下方的拉伸表，尤其注意 F120 屈肘和 F130 交臂时的局部峰值。</p>')+
 extent()+box(title('关键动作 · 拉伸','每格依次列出超过两倍原长的边数和最大拉伸倍数。相对本模型 F001，过滤原长不超过 2 mm 的短边。')+
 tab(['部位和动作',...all.map(k=>names[k])],[['torso',13],['torso',37],['torso',85],['torso',120],['torso',130],['lower',140],['lower',150],['lower',160]].map(([ch,i])=>[(ch=='torso'?'肩袖':'腰裙')+' · '+shots[i],...all.map(k=>{let x=doc.strain[k][ch].frames[i];return x[0]+' 条　/　'+fmt(x[3],3)+' ×'})])))+
 box(title('编辑网格 · 分件核对','四边面数基于编辑网格。固定对角线的裁片在渲染与变形时按指定方式三角化。')+
 tab(['部件','T1 顶点','U1 顶点','T1 四边面','U1 四边面'],Object.entries({'0972':'身体','0937':'翻领','0938':'左袖','0939':'右袖','0940':'蓝外衣裙','0943':'肩缝接条','0974':'补片',Dress:'白色连衣裙',Cascade:'侧叠裙',Middle:'中层',Turn:'翻边','0973':'内层','0959':'左袜','0960':'右袜',Metal:'胸扣'}).map(([k,n])=>[n,...['v','q'].flatMap(u=>pair.map(z=>fmt(c[z].parts[k][u])))])))
}
function shoulder(){
 const p=doc.profile,n={...names,N:'U1　自然垂臂'}, keys=['T1','U1','N','D','X'],colors={T1:'#bf6734',U1:'#027c77',D:'#3159a6',X:'#975a9d'}
 const versions=[['T1','U1'],['U1','N'],['T1','N']][cmp]
 const pic=k=>img[(k=='N'?'U1-sleeve171_':k+'-sleeve1_')+sv]
 const section=(z)=>'<figure><figcaption>离肩关节 '+z+' mm</figcaption><svg viewBox="-110 -110 220 220">'+
 [-100,-75,-50,-25,0,25,50,75,100].map(x=>'<path stroke="'+(x?'#dbe5ed':'#9eb4c9')+'" stroke-width=".6" d="M'+x+' -100v200M-100 '+x+'h200"/>').join('')+
 ['D','X','T1','U1'].map(k=>'<path fill="none" stroke-linecap="round" stroke-width="'+(k=='U1'?2.4:1.5)+'" stroke="'+colors[k]+'" d="'+p[k].section[z].cloth.map(([a,b])=>'M'+a.join(' ')+'L'+b.join(' ')).join(' ')+'"/>').join('')+'</svg></figure>'
 return box(title('视觉肩宽 · 分开看袖型与姿态','先看左、中两张的袖山和肘部，再看中、右两张的肘、腕位置。三张使用同一相机、光照和尺度。')+
 choose({0:'正面',45:'斜前',90:'正侧',180:'背面'},sv,'sv')+
 grid(keys.slice(0,3),k=>(k=='N'?'U1-sleeve171_':k+'-sleeve1_')+sv,k=>n[k]+(k=='N'?' · F171':' · F001'))+
 cards([['肩关节间距保持',fmt(p.U1.joints.shoulder)+' mm'],['袖型收窄 · Z1160',fmt(p.T1.width[1160]-p.U1.width[1160])+' mm'],['垂臂再收窄 · Z1160',fmt(p.U1.width[1160]-p.N.width[1160])+' mm'],['F171 两腕间距',fmt(p.N.joints.wrist)+' mm']]))+
 box('<div class="splitbox"><div class="split" style="--cut:'+cutpos+'%"><img src="'+pic(versions[1])+'" alt="右图"><img src="'+pic(versions[0])+'" alt="左图"></div><div><h3>拖动分界线检查轮廓</h3><p>选择对比组合，再拖动滑杆。上方视角同时控制这组叠图。</p>'+choose({0:'只看袖型',1:'只看垂臂变化',2:'合并效果'},cmp,'cmp')+'<label><span>'+n[versions[0]]+'</span><b>'+n[versions[1]]+'</b></label><input aria-label="叠图分界位置" id="wipe" type="range" min="0" max="100" value="'+cutpos+'"><p>肩关节和蓝色外套的腰线保持原位。留意袖筒外缘从上臂到前臂的变化，以及肘与腰之间的空隙。</p></div></div>')+
 box(title('肩部骨架与衣物横向跨度','单位为毫米。关节取左右两侧 X 坐标之差。衣物按同高度水平剖取两侧最外缘，基石少女取翻领、双袖与外套，参考角色取主衣物组。Z 为距地面高度。')+
 tab(['测点',...keys.map(k=>n[k])],[...['shoulder','elbow','wrist'].map((j,i)=>[['肩关节','肘关节','腕关节'][i],...keys.map(k=>fmt(p[k].joints[j]))]),...[1340,1300,1260,1220,1200,1160,1120].map(h=>['衣物 · Z'+h,...keys.map(k=>fmt(p[k].width[h]))])])+
 '<p>T1 的肩关节间距落在两位参考之间。露肩处的连续亮边、袖山与上臂外侧的余量，以及肘以下外张共同拉宽了视觉轮廓。U1 保留翻领开口与宽袖口，收顺上臂外侧和袖肘。自然垂臂只作为展示选项，原动作的骨骼轨迹仍可直接复测。</p>')+
 box(title('左袖横截面 · A 字姿态','以左肩到左肘为轴，垂直于轴线取截面。每格 25 mm。保留轴心 102 mm 内的布面线段，邻近衣片可能一同入图。')+
 '<div class="chart">'+[150,250,300].map(section).join('')+'</div><p>'+all.map(k=>'<span class="tag"><i style="background:'+colors[k]+'"></i>'+names[k]+'</span>').join('')+'</p>'+
 tab(['距肩距离',...all.map(k=>names[k])],[150,200,250,275,300].map(h=>[h+' mm',...all.map(k=>p[k].span[h].map(x=>fmt(x)).join(' × '))]))+
 '<p>各格给出截面宽 × 深，单位为毫米。约 300 mm 处，U1 的宽度接近小刻，深度仍大于两位参考。保留这部分松量以延续原版宽袖设计。参考角色衣下皮肤不完整，不能由衣物外沿反推实际肩骨或体表宽度。</p>')
}
function draw(){
 pause();nav.innerHTML=choose(tabs,page,'page')
 nav.querySelector('.menu').insertBefore(nav.querySelector('[data-key="6"]'),nav.querySelector('[data-key="1"]'))
 main.innerHTML=[still,topology,pose,film,contacts,metrics,shoulder][page]()
 if(page==6)$('#wipe').oninput=e=>{cutpos=+e.target.value;$('.split').style.setProperty('--cut',cutpos+'%')}
 if(page==3){
  setFilm();$('#slider').oninput=e=>{pause();fp=Number(e.target.value);setFilm()}
  $('#start').onclick=()=>{pause();play=true;go()};$('#stop').onclick=pause
  $('#toggle').onclick=()=>{zoom=!zoom;draw()}
  $('#prev').onclick=()=>step(-1);$('#next').onclick=()=>step(1)
 }
}
function step(d){
 pause()
 if(page==3){fp=(fp+169+d)%170+1;setFilm();return}
 if(page==6){let a=[0,45,90,180];sv=a[(a.indexOf(sv)+4+d)%4]}
 if(page==0)angle=(angle+45*d+360)%360
 if(page==1){let a=Object.keys(spots);wire=a[(a.indexOf(wire)+d+a.length)%a.length]}
 if(page==2){let a=listShots();frame=a[(a.indexOf(frame)+d+a.length)%a.length]}
 draw()
}
document.addEventListener('click',e=>{
 const t=e.target,k=t.dataset.key
 if(t.dataset.frame){pause();fp=+t.dataset.frame;setFilm()}
 if(t.matches('main img')){pause();$('dialog img').src=t.src;$('dialog').showModal()}
 if(k==null)return
 switch(t.dataset.f){case 'cmp':cmp=+k;break;case 'sv':sv=+k;break;case 'page':page=+k;window.scrollTo(0,0);break;case 'angle':angle=+k;break;case 'mode':mode=k;break;case 'wire':wire=k;break;case 'frame':frame=+k;break;case 'sub':sub=k;break;case 'fp':fp=+k;break;case 'field':field=k;break}
 draw()
})
document.onkeydown=e=>{if(!$('dialog').open&&!e.target.matches('input,select')&&['ArrowLeft','ArrowRight'].includes(e.key))step(e.key=='ArrowLeft'?-1:1)}
draw()
