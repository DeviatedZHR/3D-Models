let testStep=7,testSet='elbow',wipeStyle=0,wipeAmount=36;
const testNames={elbow:'仅前臂内收',cross:'大臂和前臂同时内收'};
const hitNames={coatSelf:'外衣自交',seal3:'外衣与连接片',armL:'左袖自交',cuff:'外衣与左袖口',armcoatL:'外衣与左袖',skinSelf:'皮肤自交',hookArm:'肩钩与袖筒',badge:'袖饰与翻领',skinHook:'皮肤与肩钩'};
function crossView(){
 const g=$('grid');g.className='';g.style.setProperty('--n',2);
 for(let [key,txt] of Object.entries(testNames))$('sel').append(button(txt,testSet===key,()=>{testSet=key;draw()}))
 const seek=document.createElement('input');seek.type='range';seek.min=0;seek.max=10;seek.value=testStep;seek.setAttribute('aria-label','附加交臂幅度');
 const cap=document.createElement('b');$('opts').append(button('F130 原姿态',false,()=>paint(0)),seek,cap,button('第 7 档',false,()=>paint(7)),button('最大',false,()=>paint(10)))
 const panelList=[];
 for(let k of orig){
  let a=document.createElement('article');a.className=k==='S1'?'hot':'';
  a.innerHTML='<header><b>'+k+'</b>'+names[k]+'</header><figure><img alt="交臂正视灰模"></figure><footer></footer>'
  a.querySelector('figure').onclick=()=>{const z=$('zoom');z.querySelector('div').textContent=k+'  /  '+testNames[testSet]+'  /  '+testStep;z.querySelector('img').src=a.querySelector('img').src;z.showModal()};g.append(a);panelList.push(a)
 }
 function paint(i){
  testStep=Math.min(10,Math.max(0,i));seek.value=testStep;cap.textContent=testStep+' / 10'
  const row=(k,type)=>db[type].tests[k][testStep],u=row('S1',testSet);
  const mark=t=>Object.keys(t.contacts).map(h=>hitNames[h]||h).join('、')||'未检出'
  for(let j=0;j<2;j++){
   const k=orig[j],a=panelList[j],s=row(k,testSet);
   a.querySelector('img').src=src(k+'-'+testSet+testStep);
   a.querySelector('footer').textContent='肩部皮肤峰值 '+s.peak.toFixed(3)+' 倍　·　超两倍 '+s.high+' 条边'
  }
  $('remark').textContent='相对于 F130，绕竖轴向内转动大臂 '+fmt(u.upper_deg)+'°、再转动前臂 '+fmt(u.extra_forearm_deg)+'°。两条路径的旋转分配不同，按腕点实际位置比较。'
  $('info').innerHTML=panel('附加试验　·　第 '+testStep+' 档',table(['路径','版本','右腕 X mm','左腕 X mm','肩区峰值','相交或接触部位'],Object.keys(testNames).flatMap(t=>orig.map(k=>{const v=row(k,t);return [testNames[t]+' / '+k,k,fmt(v.wristX[0]),fmt(v.wristX[1]),v.peak.toFixed(3),mark(v)]})))+'<p>右腕 X 变为正、左腕 X 变为负时，两腕均已越过中线。只转前臂时，第 7 档未检出相交，第 8 档出现左袖自交。大臂同步内收时，两版在第 1 档就有外衣自交。建议需要较深交臂时先调整肘部方向。</p><p>每条路径含起点共 11 个样本，在原动作外独立评估 89 组网格。旋转角只描述本次测试姿态，不代表其他动作下的通用限值。着装灰模显示正面，检测包含被遮挡的几何。</p>')
 }
 seek.oninput=()=>paint(+seek.value);paint(testStep)
}
const wipes=[...db.anatomy.map((x,i)=>[x.name,'an'+i]),['正面着装','natural0'],['外衣侧面','natural90'],['正面灰模','relaxclay0'],['背面灰模','relaxclay180'],['白裙','detail6'],['侧褶','cut3'],['上袖','cut0'],['过顶','isoblue_37'],['交臂','isoskin_130']];
function wipeView(){
 const g=$('grid');g.className='';g.style.setProperty('--n',1);
 buttons('sel',wipes.map(a=>a[0]),wipeStyle,i=>{wipeStyle=i;draw()});
 const stage=document.createElement('article');stage.style.cssText='width:min(100%,960px);margin:auto';
 stage.innerHTML='<header><b style="color:#65488a">S0　V53.2-R1</b><b style="color:#007b72">V53.3　S1</b></header><div style="position:relative;background:#eaf0f7;cursor:ew-resize;overflow:hidden;touch-action:pan-y"><img alt="新版" draggable="false" style="max-width:100%;max-height:74vh;margin:auto;display:block"><div style="position:absolute;inset:0;background:#eaf0f7"><img alt="对照" draggable="false" style="max-width:100%;max-height:74vh;margin:auto;display:block"></div><span style="position:absolute;top:0;bottom:0;border-left:2px solid #167b7a;pointer-events:none"><b style="position:absolute;top:48%;left:-19px;display:grid;place-items:center;border-radius:25px;width:36px;height:36px;background:#006e68;color:white;border:2px solid white;font:19px sans-serif">↔</b></span></div>'
 const slider=document.createElement('input');slider.type='range';slider.min=0;slider.max=100;slider.value=wipeAmount;slider.setAttribute('aria-label','左右叠放位置');
 const area=stage.querySelector('div'),front=area.querySelector('div'),bar=area.querySelector('span');
 const images=area.querySelectorAll('img');images[0].src=src('S1-'+wipes[wipeStyle][1]);images[1].src=src('S0-'+wipes[wipeStyle][1]);
 function paint(x){wipeAmount=Math.max(0,Math.min(100,x));slider.value=wipeAmount;front.style.clipPath='inset(0 '+(100-wipeAmount)+'% 0 0)';bar.style.left=wipeAmount+'%';bar.style.display=wipeAmount>0&&wipeAmount<100?'block':'none'}
 function drag(e){let b=area.getBoundingClientRect();paint(100*(e.clientX-b.left)/b.width)}
 slider.oninput=()=>paint(+slider.value);area.onpointerdown=e=>{area.setPointerCapture(e.pointerId);drag(e)};area.onpointermove=e=>{if(area.hasPointerCapture(e.pointerId))drag(e)}
 $('opts').append(button('只看 S0',false,()=>paint(100)),slider,button('只看 S1',false,()=>paint(0)),button('居中',false,()=>paint(50)));g.append(stage);paint(wipeAmount)
 $('remark').textContent='拖动竖线对照同一部位，或用“只看”按钮在原位切换。左右方向键切换部位。过顶图显示蓝色外衣的伸长倍率，交臂图显示右肩皮肤。详细数值见“分层受拉”。'
}
