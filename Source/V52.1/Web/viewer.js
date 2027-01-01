'use strict';
const archive=/*__PLATES__*/;
const measures=/*__WIDTHS__*/;
const $=id=>document.getElementById(id);
const tabs=[['fit','肩宽候选'],['refs','角色对照'],['dress','白裙八向'],['stack','分层试衣'],['wipe','滑动对照']];
const angles=[[0,'正面'],[35,'前侧 35°'],[90,'侧面 90°'],[135,'后侧 135°'],[180,'背面'],[-135,'后侧 −135°'],[-90,'侧面 −90°'],[-35,'前侧 −35°']];
const crops=[['all','全身'],['head','头肩'],['top','领肩'],['core','整衣'],['hem','裙摆']];
const regions={all:[0,0,816,1116],head:[213,4,390,420],core:[205,216,406,465],top:[213,220,390,260],hem:[168,362,480,320]};
const colors=[['slate','灰蓝底'],['mist','雾蓝底'],['night','深蓝底'],['paper','纯白底']];
const kinds={
 E2:['E2','自然舒展','原版试衣','V51.2 对照'],
 V52:['V52','原版对照','','同一 E2 身体'],
 S1:['S1','轻度收肩','','轻微调整'],
 S2:['S2','自然收肩','','中等调整'],
 S3:['S3','窄肩对照','','较多调整'],
 M:['','女管理员','','主要参考'],
 X:['','小刻','','辅助参考'],
 white:['01','白色连衣裙','单穿','领口、侧腰与背部'],
 side:['02','叠加深色侧裙','第二层','不对称叠片'],
 coat:['03','叠加蓝色外衣','第三层','外衣与后摆'],
 full:['04','完整穿衣','S2','配饰与飘带']
};
const ordered=['V52','S1','S2','S3','E2','M','X','white','side','coat'];
const ref=id=>id==='M'||id==='X',cand=id=>['S1','S2','S3'].includes(id);
const name=id=>[kinds[id][0].match(/^\d/)?'':kinds[id][0],kinds[id][1]].filter(Boolean).join(' ');
const short=id=>kinds[id][0].match(/^(S|V|E)/)?kinds[id][0]:kinds[id][1];
const angleName=a=>angles.find(v=>v[0]===a)[1];
const dict=(pairs,k)=>pairs.find(t=>t[0]===k)[1];
const width=id=>measures[id].toFixed(1)+' mm';
const reduction=id=>(measures.V52-measures[id]).toFixed(1)+' mm';
for(const k of ['V52','S1','S2','S3','M','X'])kinds[k][2]=width(k);
for(const k of ['S1','S2','S3'])kinds[k][3]='较 V52 窄 '+reduction(k);
for(const k of ['V52','S1','S2','S3','M','X']){
 const row=$('measure').insertRow();
 for(const v of [name(k),width(k),cand(k)?reduction(k):'—'])row.insertCell().textContent=v;
 if(cand(k))row.className='choice';
}
const photos=new Map(),paths=new Map();
let mode='fit',ang=0,zoom='all',choice='S2',baseline='V52',atlas=true,serial=0,tone=0,axis='x',split=50,pair=['V52','S2'];
let layout=[];
function button(to,id,text,fn,kind=''){
 const b=document.createElement('button');b.type='button';b.textContent=text;b.onclick=fn;b.className=kind;
 if(id!==null)b.dataset.key=id;
 to.append(b);return b
}
function group(to,pairs,fn){for(const [k,title]of pairs)button(to,k,title,()=>fn(k))}
function mark(to,value){for(const b of to.children)if(b.dataset.key!==undefined)b.setAttribute('aria-pressed',String(b.dataset.key===String(value)))}
function setAngle(a){if(!angles.some(x=>x[0]===a))return;ang=a;if(mode==='dress')atlas=false;return render()}
function step(dir){const i=angles.findIndex(t=>t[0]===ang);return setAngle(angles[(i+dir+angles.length)%angles.length][0])}
function setZoom(z){if(!regions[z])return;zoom=z;return render()}
function nextZoom(){return setZoom(crops[(crops.findIndex(x=>x[0]===zoom)+1)%crops.length][0])}
function setMode(k){
 if(k==='dress'&&mode!=='dress'){atlas=true;zoom='all'}
 if(k==='stack'&&mode!=='stack')zoom='core';
 if(k==='wipe'&&mode!=='wipe'){
  pair=mode==='dress'?['white','S2']:mode==='stack'?['white','coat']:mode==='refs'?[baseline,choice]:['V52',choice];
  move(50);
 }
 mode=k;return render()
}
function wipeWith(a,b){
 mode='wipe';pair=[a,b];move(50);return render()
}
function setChoice(k){if(cand(k))choice=k;else if(['V52','E2'].includes(k))baseline=k;return render()}
function shade(){tone=(tone+1)%colors.length;const [v,label]=colors[tone];document.body.dataset.tone=v;$('tone').textContent=label;$('shade').title='当前为'+label+'，点击更换'}
function setAxis(a){
 axis=a;$('dual').dataset.axis=a;mark($('axis'),a);
 $('divider').querySelector('i').textContent=a==='x'?'↔':'↕';move(split)
}
function move(v){
 const n=split=Math.min(100,Math.max(0,Number(v)));$('bar').value=n;
 const line=$('divider');line.hidden=n===0||n===100;
 line.style.left=axis==='x'?n+'%':'0';line.style.top=axis==='y'?n+'%':'0';
 $('left').style.clipPath=axis==='x'?'inset(0 '+(100-n)+'% 0 0)':'inset(0 0 '+(100-n)+'% 0)';
}
function drag(e){const b=$('slideFrame').getBoundingClientRect();move(100*(axis==='x'?(e.clientX-b.left)/b.width:(e.clientY-b.top)/b.height))}
function source(id,a){
 const key=(ref(id)?'ref':id==='full'?'S2':id)+'-'+a;
 return {key,offset:id==='X'?816:0,cols:ref(id)?2:1};
}
async function load(src){
 let p=photos.get(src.key);
 if(!p){
  p=new Promise((success,fail)=>{
   const im=new Image();
   im.onload=()=>im.naturalWidth===src.cols*816&&im.naturalHeight===1116?success(im):fail(Error(src.key+' 尺寸异常'));
   im.onerror=()=>fail(Error(src.key+' 无法解码'));
   im.src=archive[src.key];
  });
  if(photos.size>=12)photos.delete(photos.keys().next().value);
  photos.set(src.key,p)
 }
 return {...src,image:await p}
}
function outline(src){
 if(paths.has(src.key))return paths.get(src.key);
 const cv=document.createElement('canvas'),w=cv.width=816,h=cv.height=1116;
 const c=cv.getContext('2d',{willReadFrequently:true});c.drawImage(src.image,0,0);
 const alpha=c.getImageData(0,0,w,h).data,p=new Path2D();
 for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){
  const i=4*(x+y*w)+3,t=alpha[i]>127;
  if(t!==(alpha[i+4]>127)){p.moveTo(x+1,y);p.lineTo(x+1,y+1)}
  if(t!==(alpha[i+w*4]>127)){p.moveTo(x,y+1);p.lineTo(x+1,y+1)}
 }
 paths.set(src.key,p);return p;
}
function labelOf(k,a){
 if(mode==='dress')return ['',angleName(a),'白色连衣裙',''];
 return kinds[k]
}
function refsChoice(){return [baseline,choice]}
function selection(){
 if(mode==='dress')return (atlas?angles:[[ang]]).map(([a])=>['white',a]);
 return (mode==='fit'?['V52','S1','S2','S3']:mode==='refs'?['M',...refsChoice(),'X']:mode==='stack'?['white','side','coat','full']:pair).map(k=>[k,ang])
}
function ghostAllowed(k){return cand(k)}
function label(k,a){return labelOf(k,a).slice(0,2).filter(Boolean).join('  ')}
function card(k,a){
 const el=document.createElement('article');
 el.className='item'+(ref(k)?' ref':'')+(mode==='refs'&&k===choice||mode==='stack'&&k==='full'?' pick':'');
 const [id,title,side,cap]=labelOf(k,a);
 el.innerHTML='<div class="label"><h2>'+(id?'<b>'+id+'</b>':'')+title+'</h2></div><div class="field"><figure class="frame"><canvas></canvas></figure></div>';
 const field=el.querySelector('.field'),top=el.querySelector('.label');
 if(mode==='dress'){
  button(top,null,atlas?'放大':'八向总览',()=>{if(atlas)return setAngle(a);atlas=true;return render()},'btn');
  field.onclick=atlas?()=>setAngle(a):nextZoom;
  field.title=atlas?'单独查看'+angleName(a):'切换观察范围';
 }else{
  const sm=document.createElement('small');sm.textContent=side;top.append(sm);
  const foot=document.createElement('div');foot.className='ftr';
  const desc=document.createElement('span');desc.textContent=cap;foot.append(desc);
  if(mode==='fit'){
   button(foot,null,'滑动对照',()=>{if(cand(k))choice=k;return wipeWith('V52',choice)},'btn')
  }else if(mode==='refs'){
   button(foot,null,'滑动对照',()=>wipeWith(k===choice?baseline:k,choice),'btn');
  }else{
   button(foot,null,zoom==='all'?'查看衣层':'恢复全身',()=>setZoom(zoom==='all'?'core':'all'),'btn')
  }
  el.append(foot);field.title='点击同步切换观察范围';field.onclick=nextZoom;
 }
 $('plates').append(el);return el.querySelector('canvas')
}
async function draw(cv,k,a,stamp){
 const area=regions[zoom],ghost=$('edge').checked&&ghostAllowed(k),guide=$('line').checked;
 const [src,old]=await Promise.all([load(source(k,a)),ghost?load(source('V52',a)):null]);
 if(stamp!==serial)return;
 const [x,y,d,b]=area,m=zoom==='all'?1:2,w=cv.width=d*m,h=cv.height=b*m;
 const c=cv.getContext('2d');c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
 c.drawImage(src.image,x+src.offset,y,d,b,0,0,w,h);
 if(old){
  c.save();c.scale(m,m);c.translate(-x,-y);c.lineCap='round';c.lineJoin='round';
  c.strokeStyle='#763c07';c.lineWidth=(zoom==='all'?3.8:1.85);c.globalAlpha=.8;c.stroke(outline(old));
  c.lineWidth*=.56;c.globalAlpha=.97;c.strokeStyle='#ffcc77';c.stroke(outline(old));c.restore();
 }
 if(guide){
  const mm=zoom==='hem'?1159.32:1340.573213824;
  const yy=(558+(.876-mm/1000)*600-y)*m;
  c.save();c.setLineDash([w*.017,w*.011]);c.lineWidth=w*.005;c.strokeStyle='rgba(20,47,82,.8)';c.beginPath();c.moveTo(.035*w,yy);c.lineTo(.965*w,yy);c.stroke();
  c.lineWidth=w*.0028;c.strokeStyle='#eff9ff';c.stroke();c.restore()
 }
 cv.dataset.source=src.key;cv.dataset.offset=src.offset;cv.setAttribute('aria-label',name(k)+' · '+angleName(a));
}
function note(){
 if(mode==='fit')return '沿用 E2 身体。选「头肩」看比例，选「领肩」看袖山。数值为主袖跨度。';
 if(mode==='refs')return '按颈高对齐。站姿与着色不同，数值为主袖跨度。';
 if(mode==='dress')return atlas?'观察白裙从领口到裙摆的连续性。点击任一角度可单独放大。':'点击「八向总览」返回整组。侧后方被遮挡的结构按原模型推定。';
 if(mode==='stack')return '固定 S2 肩宽，从白裙、深色侧叠裙到蓝色外衣逐层查看。';
 return '选择任意两张图，拖动分界线或用「整张切换」比较。'
}
function setupAngles(){
 const el=$('angles'),kind=mode==='dress'?'dress':'normal';
 if(el.dataset.kind!==kind){
  el.replaceChildren();el.dataset.kind=kind;
  if(kind==='dress')button(el,'atlas','八向总览',()=>{atlas=true;return render()},'atlas');
  function arrow(i){const b=button(el,null,i<0?'‹':'›',()=>step(i),'arrow');b.setAttribute('aria-label',i<0?'上一角度':'下一角度')}
  arrow(-1);group(el,angles,setAngle);arrow(1)
 }
 mark(el,kind==='dress'&&atlas?'atlas':ang);
}
function status(){
 const flags=[mode==='dress'&&atlas?'白裙单穿 · 八向':angleName(ang),dict(crops,zoom)];
 if($('edge').checked&&!$('edgeLabel').hidden)flags.push('金线为 V52 轮廓');
 if($('line').checked)flags.push(zoom==='hem'?'腰线':'主袖截面高度');
 $('key').textContent=flags.join('　/　 ');
}
async function render(){
 const stamp=++serial,dual=mode==='wipe',chart=mode==='dress'&&atlas,views=$('views'),area=regions[zoom];
 $('save').disabled=true;$('err').hidden=true;
 layout=selection();views.dataset.mode=mode;views.dataset.focus=zoom;views.dataset.atlas=chart;
 views.style.setProperty('--ratio',area[2]+'/'+area[3]);
 mark($('tabs'),mode);mark($('zooms'),zoom);setupAngles();
 $('choice').hidden=mode!=='refs';
 mark($('base'),baseline);mark($('variants'),choice);
 $('edgeLabel').hidden=!layout.some(([k])=>ghostAllowed(k));
 $('lineName').textContent=zoom==='hem'?'腰部标线':'肩部标线';
 $('dual').hidden=!dual;$('plates').hidden=dual;$('plates').replaceChildren();
 $('tip').textContent=note();status();
 document.querySelector('.guide span').textContent=dual?'← → 切换角度　·　拖动分界线':chart?'点击画面单独查看':'← → 切换角度　·　点击切换范围';
 let jobs;
 if(dual){
  for(let i=0;i<2;i++){
   const sel=$(i?'selB':'selA');sel.value=pair[i];for(const opt of sel.options)opt.disabled=opt.value===pair[1-i];
   $(i?'endB':'endA').textContent=short(pair[i]);
  }
  setAxis(axis);jobs=[draw($('right'),pair[1],ang,stamp),draw($('left'),pair[0],ang,stamp)];
 }else{
  $('plates').style.setProperty('--n',chart?4:layout.length);
  jobs=layout.map(([k,a])=>draw(card(k,a),k,a,stamp))
 }
 try{
  await Promise.all(jobs);
  if(stamp===serial){document.body.dataset.ready=stamp;$('save').disabled=false}
 }catch(e){
  if(stamp===serial){$('err').textContent='图板加载失败。请用浏览器打开完整的 HTML 文件。'+e.message;$('err').hidden=false}
  throw e
 }
}
group($('tabs'),tabs,setMode);group($('zooms'),crops,setZoom);
group($('base'),['E2','V52'].map(k=>[k,k]),setChoice);
group($('variants'),['S1','S2','S3'].map(k=>[k,k]),setChoice);
group($('axis'),[['x','左右切分'],['y','上下切分']],setAxis);
for(let i=0;i<2;i++){
 const el=$(i?'selB':'selA');
 for(const k of ordered)el.add(new Option(name(k),k));
 el.onchange=()=>{pair[i]=el.value;return render()}
}
$('shade').onclick=shade;$('line').onchange=render;$('edge').onchange=render;
$('bar').oninput=e=>move(e.target.value);$('swap').onclick=()=>{pair.reverse();return render()};
$('reset').onclick=()=>move(50);$('flip').onclick=()=>move(split<50?100:0);
$('slideFrame').onpointerdown=e=>{if(e.button!==0)return;$('slideFrame').setPointerCapture(e.pointerId);drag(e)};
$('slideFrame').onpointermove=e=>{if($('slideFrame').hasPointerCapture(e.pointerId))drag(e)};
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||e.target.closest('input,select,textarea'))return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();step(e.key==='ArrowRight'?1:-1)}
});
function proof(){
 const dual=mode==='wipe',many=mode==='dress'&&atlas;
 const cols=dual||layout.length===1?1:4,rows=many?2:1;
 const ax=axis==='x';
 const c0=dual?$('left'):$('plates').querySelector('canvas');
 const w=Math.round(cols===4?(many?462:580):zoom==='all'?816:1120);
 const h=Math.round(w*c0.height/c0.width);
 const W=cols*w+(cols-1)*8+72,H=rows*(h+56)+(rows-1)*15+204;
 const page=document.createElement('canvas');page.width=W;page.height=H;
 const ctx=page.getContext('2d'),ink='#162a46',soft='#465f7a';
 function box(x,y,w,h,fill){ctx.fillStyle=fill;ctx.fillRect(x,y,w,h)}
 function type(t,x,y,size,col=ink,bold=false,align='left',limit=W-72){
  ctx.fillStyle=col;ctx.textAlign=align;ctx.textBaseline='middle';
  ctx.font=(bold?'700 ':'500 ')+size+'px "Microsoft YaHei UI","Microsoft YaHei","PingFang SC",sans-serif';
  ctx.fillText(t,x,y,limit)
 }
 box(0,0,W,H,'#f4f7fa');box(0,0,W,7,'#214677');
 type('基石少女   /   V52.1   ·   '+dict(tabs,mode),36,53,cols===4?38:28,ink,true);
 type($('key').textContent,36,100,cols===4?23:19,soft);
 if(cols===4){
  const note=mode==='refs'?'同颈高对齐，各自保留原站姿':mode==='fit'?'上臂根部水平截面的左右主袖跨度':mode==='stack'?'E2 自然舒展   /   S2 试衣':'E2 自然舒展   /   露肩连衣裙';
  type(note,W-36,55,24,soft,false,'right');
 }
 const style=getComputedStyle(document.body),t=style.getPropertyValue('--top').trim(),f=style.getPropertyValue('--floor').trim();
 const plates=[...$('plates').querySelectorAll('canvas')];
 function under(x,y){
  const gradient=ctx.createLinearGradient(0,y,0,y+h);gradient.addColorStop(0,t);gradient.addColorStop(1,f);
  box(x,y,w,h,gradient);
 }
 for(let i=0;i<(dual?1:layout.length);i++){
  const x=36+(i%cols)*(w+8),y=135+Math.floor(i/cols)*(h+71);
  const [k,a]=layout[i];const highlight=mode==='refs'&&k===choice||mode==='stack'&&k==='full'||dual;
  box(x,y,w,56,highlight?'#214674':'#e0e9f2');
  type(dual?(ax?'左   ':'上   ')+name(pair[0]):label(k,a),x+17,y+28,25,highlight?'white':ink,true,'left',w*.55);
  type(dual?(ax?'右   ':'下   ')+name(pair[1]):labelOf(k,a)[2],x+w-17,y+28,22,highlight?'#f2f6ff':soft,false,'right',w*.41);
  const Y=y+56;under(x,Y);
  if(dual){
   const ww=ax?w*split/100:w,hh=ax?h:h*split/100;
   ctx.drawImage($('right'),x,Y,w,h);ctx.save();ctx.beginPath();ctx.rect(x,Y,ww,hh);ctx.clip();under(x,Y);ctx.drawImage($('left'),x,Y,w,h);ctx.restore();
   if(split>0&&split<100)box(ax?x+ww-1:x,ax?Y:Y+hh-1,ax?2:w,ax?h:2,'#e3ecf8')
  }else ctx.drawImage(plates[i],x,Y,w,h);
 }
 type('基石少女原型 · 宁嗲我叫那路多　 /　 《明日方舟：终末地》参考模型 · 茶叶味香皂',36,H-35,cols===4?20:16,soft);
 if(cols===4)type('静置渲染　·　个人研究',W-36,H-35,20,soft,false,'right');
 return page
}
$('save').onclick=()=>{
 const anchor=document.createElement('a');
 anchor.download='基石少女-V52.1-'+dict(tabs,mode)+'-'+(mode==='dress'&&atlas?'总览':angleName(ang))+'-'+dict(crops,zoom)+'.png';
 proof().toBlob(blob=>{
  if(!blob){$('err').hidden=false;$('err').textContent='浏览器无法生成图像。请尝试在桌面浏览器中打开。';return}
  const url=URL.createObjectURL(blob);anchor.href=url;document.body.append(anchor);anchor.click();anchor.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)
 },'image/png')
};
/*START*/render();
