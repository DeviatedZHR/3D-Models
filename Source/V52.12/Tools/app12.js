const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s)), main=$('main'), nav=$('nav')
const names={B3:'B3　原始对照',T1:'T1　拓扑重建',D:'女管理员',X:'小刻'}, all=['B3','T1','D','X'], pair=all.slice(0,2)
const tabs=['八向对比','局部拓扑','动作特写','连续形变','穿插与接缝','建模指标']
let page=0,angle=0,mode='wear',wire='sh',frame=37,sub='detail',time=null,fp=37,zoom=false,field='density',play=false
const modes={wear:'穿衣',body:'身体灰模',clay:'穿衣灰模'}, angles=[0,45,90,135,180,225,270,315]
const spots={sh:'肩袖',ax:'举臂腋下',arm:'肘部',neck:'肩颈体表',hand:'手部',waist:'腰裙',pelvis:'骨盆',hem:'坐下后裙',leg:'腿部',knee:'膝后',boot:'鞋袜',pin:'胸扣保护区'}
const shots={0:'A 字',1:'垂臂',13:'平举',25:'斜举',37:'过顶',85:'招手',120:'屈肘',130:'交臂',140:'迈步',150:'屈膝',160:'坐下'}
const grp={detail:'肩根特写',hem155:'后裙特写',hem65:'侧裙特写',pose:'穿衣全身',front:'正面拉伸',side:'侧面拉伸'}
const tally={self:'白裙自交',sideSelf:'外叠裙自交',middleSelf:'中叠裙自交',turnSelf:'翻边自交',sideWhite:'白裙 × 外叠裙',midWhite:'白裙 × 中叠裙',turnWhite:'白裙 × 翻边',skin:'人体 × 白裙',inner:'内层 × 白裙',coat:'外套 × 白裙',skinSelf:'人体自交',skinInner:'人体 × 内层',skinL:'人体 × 左袖',skinR:'人体 × 右袖',skinCoat:'人体 × 蓝外套',skinHook:'人体 × 肩饰',hookRibbon:'肩饰 × 翻领',hookArm:'肩饰 × 袖',armL:'左袖自交',armR:'右袖自交',coatSelf:'外套自交',collar:'翻领自交',coatMiddle:'外套 × 中叠裙',waist:'腰饰 × 外套',belt:'腰饰 × 白裙',medal:'腰扣 × 白裙',collarMetal:'翻领 × 胸扣',collarSeat:'翻领 × 胸扣底座'}
const fmt=(x,n=1)=>x==null?'—':x.toLocaleString('zh-CN',{maximumFractionDigits:n})
const legend='<p>'+['≤ 1.12','1.12 – 1.25','1.25 – 1.5','1.5 – 2','≥ 2 倍','其余表面'].map((v,i)=>'<span class="tag"><i style="background:#'+['407d98','39b7a2','fbd675','f38d41','df393d','7e8ea0'][i]+'"></i>'+v+'</span>').join('')+'</p>'
const title=(a,b)=>'<h2>'+a+'</h2><p>'+b+'</p>'
const tab=(h,r)=>'<div class="tbl"><table><thead><tr>'+h.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+r.map(t=>'<tr>'+t.map(s=>'<td>'+s+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const cards=arr=>'<div class="cards">'+arr.map(([key,v])=>'<div><small>'+key+'</small><strong>'+v+'</strong></div>').join('')+'</div>'
const choose=(opts,v,fn)=>'<div class="menu">'+Object.entries(opts).map(([k,label])=>'<button data-key="'+k+'" data-f="'+fn+'" class="'+(String(v)==k?'on':'')+'">'+label+'</button>').join('')+'</div>'
const grid=(keys,get,cap=k=>names[k])=>'<div class="grid" style="--n:'+keys.length+'">'+keys.map(k=>'<figure class="'+(k=='T1'?'pick':'')+'"><figcaption>'+cap(k)+'</figcaption><img alt="'+cap(k)+'" src="'+img[get(k)]+'"></figure>').join('')+'</div>'
const box=html=>'<article>'+html+'</article>'
const listShots=()=>sub=='detail'?[1,13,37,85,130]:sub.startsWith('hem')?[140,150,160]:Object.keys(shots).map(Number)
function still(){
 const c=doc.check.scenes, m=doc.metric.T1.garment
 return box(title('同尺度 · '+angle+'°','B3 与 T1 使用相同机位、姿态和灯光。参考角色按颈部高度对齐，穿衣图使用原 PMX 基色近似，灰模可直接比较体量。')+
 choose(modes,mode,'mode')+choose(Object.fromEntries(angles.map(n=>[n,n+'°'])),angle,'angle')+
 grid(mode=='body'?pair:all,k=>k+'-'+mode+angle))+
 box(title('轮廓复核','五层衣裙按层比较。腰部取五个横截面的宽度和深度，裙摆取各层最低点，水平轮廓取 32 个方向的最远点。')+
 cards([['腰部最大变化',fmt(m.waistMax,3)+' mm'],['裙长最大变化',fmt(m.hemMax,3)+' mm'],['水平轮廓最大变化',fmt(m.pointMax,3)+' mm'],['骨架静置与动作',doc.check.skeleton_frames_equal?'171 / 171':'待核']])+
 '<small>身体灰模保留内层、头部与头发。参考模型的衣下人体覆盖不完整，身体单独展示仅比较本工程的两个版本。</small>')
}
function topology(){
 const keys=all.filter(k=>img[k+'-wire'+wire])
 return box(title('局部布线 · '+spots[wire],'B3 与 T1 显示可编辑网格边线，隐藏四边面内部的渲染对角线。参考角色显示原三角网格。')+
 choose(spots,wire,'wire')+grid(keys.slice(0,2),k=>k+'-wire'+wire))+(keys.length>2?box(grid(keys.slice(2),k=>k+'-wire'+wire)):'')+
 box('<b>检查要点</b><p>肩根保留缝点与接条，袖片在容易翻折的部位保留部分三角面。身体在手和腿部按姿态与曲率精简。白裙锁定裁片对角线，三层侧裙重新分布双面边环。胸扣、H0 丝带、眼型与发束为保留区。</p>')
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
 $('#zone').textContent=fp>130?'腰裙':'肩袖'
 $$('.track i').forEach(el=>el.classList.toggle('active',Number(el.dataset.frame)==fp))
}
function film(){
 const pick=zoom?pair:all
 return box(title('连续形变 · 同步逐帧','百分比表示区域中长度超过垂臂时两倍的边所占比例。基线短于或等于 2 mm 的边不计。到第 131 帧，局部镜头和数据切换至腰裙。')+
 '<div class="menu"><button id="start" class="on">播放</button><button id="stop">暂停</button><button id="toggle">'+(zoom?'四人全身':'肩袖与后裙')+'</button><button id="prev">上一帧</button><button id="next">下一帧</button><input type="range" min="1" max="170" id="slider"><b id="val"></b><select id="speed"><option value="95">慢放</option><option value="42">原速</option><option value="200">逐步</option></select></div>'+
 '<div id="motion">'+grid(pick,k=>k+(zoom?'Z':'')+'-'+fp)+'</div>'+legend+'<b id="zone"></b>　/　图中颜色取各三角形有效边的最大拉伸倍数。动作采用骨骼蒙皮与形态驱动，未运行布料动力学。'+
 choose(Object.fromEntries(Object.entries(shots).filter(([k])=>+k>0)),fp,'fp'))+
 box('<h2>白裙自交帧</h2><p>橙色为检测到自交的帧。点击任一格定位到该帧。</p>'+pair.map(k=>'<div class="track"><label>'+k+'</label><div class="band">'+doc.hit.models[k].self.map((v,i)=>'<i data-frame="'+(i+1)+'" class="'+(v?'bad':'')+'" title="F'+(i+1)+'　'+v+' 对"></i>').join('')+'</div></div>').join(''))
}
function go(){
 if(!play)return
 fp=fp%170+1;setFilm();time=setTimeout(go,Number($('#speed').value))
}
function pause(){play=false;clearTimeout(time)}
function contacts(){
 const z=doc.hit.summary, s=doc.check.scenes.T1
 return box(title('170 帧 · 表面相交','逐帧计算变形后的三角面。排除共顶点与顶点距离小于等于 0.002 mm 的重合缝。相交对数受网格密度影响，优先比较发生帧数。装饰与底座的接触需要结合近景判断。')+
 cards([['白裙自交帧数',z.B3.self.nonzero+' → '+z.T1.self.nonzero],['外叠裙自交帧数',z.B3.sideSelf.nonzero+' → '+z.T1.sideSelf.nonzero],['验缝数量',doc.check.seam_count+' 对'],['最大缝点偏差',fmt(Math.max(...s.gap_mm),5)+' mm']])+
 tab(['检查部位','B3 帧数','T1 帧数','B3 峰值对数','T1 峰值对数','T1 首次峰值'],Object.entries(tally).map(([k,n])=>[n,z.B3[k].nonzero,z.T1[k].nonzero,z.B3[k].max,z.T1[k].max,z.T1[k].peakFrame||'—']))+
 '<p>其余鞋袜、袖口金属件、头颈与光羽等装配接触见工程中的 11 帧抽检。表中计数不代表穿透深度，也不能单凭零值判断所有动作都安全。左袖、翻领、外套自交帧数增加，建议结合 F118、F126、F149 局部检查。</p>')
}
function metrics(){
 const c=doc.check.scenes,m=doc.metric,reg={upper:'上身衣片',sleeve:'袖片',waist:'腰部衣片',skirt:'裙摆',hand:'手部',thigh:'大腿'}
 return box(title('网格与骨架','身体和主要衣片按区域比较。两份参考包含的隐藏人体和饰件不同，网格总数仅用于核对规模。')+
 tab(['指标',...all.map(k=>names[k])],[['顶点',...all.map(k=>fmt(doc.scale[k][0]))],['三角面',...all.map(k=>fmt(doc.scale[k][1]))],['可编辑四边面',...pair.map(k=>fmt(c[k].total.q)),'—','—'],['12 关节 RMS / mm',...all.map(k=>fmt(m[k].joints.rms,4))],['过顶肩袖 >2 倍 / %',...all.map(k=>fmt(doc.film.models[k].torso[36],3))],['坐姿腰裙 >2 倍 / %',...all.map(k=>fmt(doc.film.models[k].lower[159],3))]])+
 '<p>12 个关节为双侧肩、肘、腕、髋、膝、踝。以女管理员和小刻同尺度坐标的平均值作为对齐目标。</p>'+
 choose({density:'每 100 cm² 三角面',slim:'最小角低于 10° 的比例 / %',edge:'边长中位数 / mm'},field,'field')+
 tab(['取样部位',...all.map(k=>names[k])],Object.entries(reg).map(([k,n])=>[n,...all.map(j=>fmt(m[j].regions[k][field],2))]))+
 '<p>按 A 字姿态下相同空间区域的三角形重心取样。横线表示该处缺少对应皮肤。袖片密度仍低于参考，裙摆细长三角形占比仍偏高。坐姿腰裙的超长边占比略降，但最大倍数从 2.60 升至 3.58，集中在少量短边。</p>')+
 box(title('编辑网格 · 分件核对','四边面数基于编辑网格。固定对角线的裁片在渲染与变形时按指定方式三角化。')+
 tab(['部件','B3 顶点','T1 顶点','B3 四边面','T1 四边面'],Object.entries({'0972':'身体','0937':'翻领','0938':'左袖','0939':'右袖','0940':'蓝外衣裙','0943':'肩缝接条','0974':'补片',Dress:'白色连衣裙',Cascade:'侧叠裙',Middle:'中层',Turn:'翻边','0973':'内层','0959':'左袜','0960':'右袜',Metal:'胸扣'}).map(([k,n])=>[n,...['v','q'].flatMap(u=>pair.map(z=>fmt(c[z].parts[k][u])))])))
}
function draw(){
 pause();nav.innerHTML=choose(tabs,page,'page')
 main.innerHTML=[still,topology,pose,film,contacts,metrics][page]()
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
 switch(t.dataset.f){case 'page':page=+k;window.scrollTo(0,0);break;case 'angle':angle=+k;break;case 'mode':mode=k;break;case 'wire':wire=k;break;case 'frame':frame=+k;break;case 'sub':sub=k;break;case 'fp':fp=+k;break;case 'field':field=k;break}
 draw()
})
document.onkeydown=e=>{if(!$('dialog').open&&!e.target.matches('input,select')&&['ArrowLeft','ArrowRight'].includes(e.key))step(e.key=='ArrowLeft'?-1:1)}
draw()
