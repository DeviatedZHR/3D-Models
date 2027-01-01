let isoTag='skin',isoFrame=130;
const isoLabels={skin:'肩部皮肤',blue:'蓝外衣',white:'白裙',collar:'翻领及连接片',arm:'主袖'};
function isoShift(d){const a=db.iso.frames;isoFrame=a[(a.indexOf(isoFrame)+a.length+d)%a.length];draw()}
function isoView(){
 const labs=Object.keys(isoLabels),skin=isoTag==='skin',sec=db.iso.models,i=isoFrame,ff=n=>'F'+String(n).padStart(3,'0');
 const pct=n=>n==null?'—':n.toFixed(2)+'%';
 for(let t of labs)$('sel').append(button(isoLabels[t],isoTag===t,()=>{if(isoTag==='skin'&&t!=='skin'&&i===130)isoFrame=37;else if(t==='skin')isoFrame=130;isoTag=t;draw()}))
 const desc=['垂臂','平举','上抬','过顶','回落','招手','屈肘','前伸','交臂','展开','迈步','屈膝','坐姿'];
 db.iso.frames.forEach((n,j)=>$('opts').append(button(ff(n)+' '+desc[j],n===i,()=>{isoFrame=n;draw()})));
 const g=$('grid');g.className='';g.style.setProperty('--n',2)
 for(const k of orig){
  const a=document.createElement('article'),id=k+'-iso'+isoTag+'_'+i;
  a.className=k==='S1'?'hot':'';
  const u=db.stretch[k].skinShoulder.frames[i-1],result=skin?'肩区峰值 '+u[3].toFixed(3)+' 倍　·　超过 2 倍的边 '+u[1]+' 条':'胸侧窗口内受拉面积占本层 '+pct(sec[k][isoTag][i].pct)
  a.innerHTML='<header><b>'+k+'　'+names[k]+'</b>'+isoLabels[isoTag]+'　'+ff(i)+'</header><figure><img alt="'+isoLabels[isoTag]+'" src="'+src(id)+'"></figure><footer>'+result+'</footer>'
  a.querySelector('figure').onclick=()=>{const z=$('zoom');z.querySelector('div').textContent=k+'  /  '+isoLabels[isoTag]+'  /  '+ff(i);z.querySelector('img').src=src(id);z.showModal()};g.append(a)
 }
 $('remark').textContent='用各版 F001 作为基准，深蓝低于 1.12 倍，绿、黄、橙、红分别从 1.12、1.25、1.5、2 倍起。'+(skin?'斜侧镜头跟随角色右肩。只对肩区原网格边着色，浅灰区域不参与统计。两肩共同计数，最高值可能在遮挡处。':'单独显示当前衣层。颜色按三角面最长伸长倍率显示，统计只取胸侧窗口，包含背向镜头及受遮挡的衣面。')
 const a=panel('肩部皮肤　·　'+ff(i)+' 与完整动作',table(['版本','本帧 P95','本帧峰值','本帧超两倍边数','170 帧最高值','超两倍帧数'],orig.map(k=>{const t=db.stretch[k].skinShoulder,u=t.frames[i-1];return [k+'　'+names[k],u[2].toFixed(3),u[3].toFixed(3),u[1],t.worst[0].multiplier.toFixed(3),t.frames_over2]}))+'<p>以 F001 原边中点距中线 70–200 mm、高度 1150–1390 mm 选取肩区，排除长度不超过 2 mm 的边。收肩后起始边长发生变化。请同时比较相对伸长与两帧的实际长度。单击 F125、F130、F135 可检查过渡。</p>')
 const b=panel('各层受拉面积占比　·　'+ff(i),table(['衣片','S0 基准面积 cm²','S1 基准面积 cm²','S0 受拉','S1 受拉','变化（百分点）'],labs.slice(1).map(t=>{const x=sec.S0[t][i],y=sec.S1[t][i];return [isoLabels[t],fmt(x.area/100),fmt(y.area/100),pct(x.pct),pct(y.pct),y.pct==null?'—':(y.pct-x.pct>0?'+':'')+(y.pct-x.pct).toFixed(2)]}))+'<p>选 F001 前侧距中线 50–150 mm、高度 1110–1340 mm 的三角面，按原面积统计至少一条有效边伸至 1.25 倍的比例。翻领和袖根只有一小部分落在这个窗口内，表中百分比只针对入选部分。</p><p>F037 时翻领、蓝外衣和袖根在本窗口内的比例均上升。F130 的肩部皮肤峰值从 1.69 倍升到 1.77 倍。</p>')
 $('info').innerHTML=skin?a+b:b+a
}
