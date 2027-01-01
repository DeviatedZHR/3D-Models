'use strict';
const archive=/*__PLATES__*/;
const $=k=>document.getElementById(k);
const tabs=[['four','四人对照'],['pair','服装特写'],['clay','灰模对照'],['wipe','滑动对照'],['stack','衣物分层']];
const directions=[[0,'正面'],[35,'前侧 35°'],[90,'侧面 90°'],[135,'后侧 135°'],[180,'背面'],[-135,'后侧 −135°'],[-90,'侧面 −90°'],[-35,'前侧 −35°']];
const closeAngles=[0,35,-35,180],stackAngles=[0,35,180];
const focusList=[['all','全身'],['bodice','肩至裙摆'],['top','领肩'],['waist','腰胯']];
const sections={all:[0,0,816,1116],bodice:[204,223,408,476],top:[273,236,270,315],waist:[252,306,312,364]};
// View-space origin of the separate 1.25 px/mm close camera in the 0.60 px/mm overview.
const scale=1250/600,offX=408-480/scale,offY=558-(1.062-.876)*600-560/scale;
const names={
 M:['','女管理员','主要参考','开襟与后摆'],
 E:['E2','自然舒展','V51.2','原版试衣'],
 V:['V52','服装重建','当前版本','重建后'],
 X:['','小刻','辅助参考','内搭与层次'],
 L0:['01','内搭与内裙','贴身层','确认内层轮廓'],
 L1:['02','叠加侧裙','第二层','观察侧裙搭接'],
 L2:['03','叠加外套','第三层','保留前襟开口'],
 L3:['04','完整穿衣','V52','核对装饰与衣缘']
};
const tips={
 four:'对照女管理员的开襟和后摆，再看小刻的内外层间距。两位参考按颈高对齐。',
 pair:'先看领结下方的开口，再看星饰、链饰和浅色内裙露出的宽度。',
 clay:'去掉色彩干扰，观察主外套的前后落差、折线与内层边缘。',
 wipe:'拖动分界线对齐细节，或用「整张切换」交替查看两个版本。',
 stack:'从内搭到全装依次叠加。第三组保留外套结构，第四组显示新增装饰与链饰。'
};
const shades=[['mist','雾蓝底'],['night','深蓝底'],['white','纯白底']];
let mode='four',ang=0,zoom='all',gray=false,swapped=false,sep=50,shade=0,serial=0;
const pics=new Map(),edges=new Map();
function button(el,id,label,callback){
 const b=document.createElement('button');b.type='button';b.textContent=label;
 if(id!==null)b.dataset.key=String(id);
 b.onclick=callback;el.append(b);return b;
}
function group(el,kvs,fn){for(const [key,text]of kvs)button(el,key,text,()=>fn(key))}
function mark(el,value){
 for(const b of el.children)if(b.dataset.key!==undefined)b.setAttribute('aria-pressed',String(b.dataset.key===String(value)))
}
function available(){return directions.filter(([k])=>mode!=='stack'||stackAngles.includes(k))}
function setAngle(n){
 if(!available().some(([k])=>k===n))return;
 ang=n;return render()
}
function step(dir){const a=available(),i=a.findIndex(([k])=>k===ang);return setAngle(a[(i+dir+a.length)%a.length][0])}
function focus(z){if(!sections[z])return;zoom=z;return render()}
function changeShade(){
 shade=(shade+1)%shades.length;const [id,text]=shades[shade];
 document.body.dataset.tone=id;$('tone').textContent=text;
 $('shade').title='更换背景，当前为'+text;
}
function setMode(k){
 const old=mode;
 mode=k;
 if(mode==='stack'&&!stackAngles.includes(ang))ang=Math.abs(ang)===135?180:35;
 if(mode==='pair'&&old!=='wipe'&&zoom==='all')zoom='bodice';
 if((mode==='four'||mode==='stack')&&old!==mode)zoom='all';
 if(mode==='clay'){gray=true;if(old!=='wipe')zoom='all'}
 if(mode==='pair'||mode==='four'||mode==='stack')gray=false;
 if(mode==='wipe'){
   gray=old==='clay'||(old==='wipe'&&gray);
   if(zoom==='all')zoom='bodice';move(50);
 }
 return render()
}
function move(v){
 sep=Math.max(0,Math.min(100,Number(v)));$('bar').value=sep;
 $('sliderLine').hidden=sep<=0||sep>=100;
 $('sliderLine').style.left=sep+'%';
 $('left').style.clipPath='inset(0 '+(100-sep)+'% 0 0)';
}
function drag(e){
 const box=$('slideFrame').getBoundingClientRect();
 move(100*(e.clientX-box.left)/box.width)
}
function fileFor(k){
 const ref=k==='M'||k==='X',stack=k[0]==='L',isClay=(mode==='clay'||mode==='wipe'&&gray)&&!ref&&!stack;
 const hd=!ref&&!stack&&!isClay&&zoom!=='all'&&closeAngles.includes(ang);
 const file=(ref?'ref':stack?'layers':isClay?'clay':k==='E'?'E2':'V52')+'-'+(hd?'z':'')+ang;
 const n=stack?4:ref||isClay?2:1;
 const i=stack?Number(k[1]):n===2&&['V','X'].includes(k)?1:0;
 return {file,i,n,hd,key:k,w:hd?960:816,h:hd?1120:1116};
}
async function load(src){
 let promise=pics.get(src.file);
 if(!promise){
   promise=new Promise((success,fail)=>{
    const im=new Image();
    im.onload=()=>im.naturalWidth===src.n*src.w&&im.naturalHeight===src.h?success(im):fail(new Error(src.file+' 尺寸异常'));
    im.onerror=()=>fail(new Error(src.file+' 未能解码'));
    im.src=archive[src.file];
   });
   pics.set(src.file,promise);if(pics.size>8)pics.delete(pics.keys().next().value);
 }
 const image=await promise;return {...src,image};
}
function crop(src,region){
 const [u,v,a,b]=region;
 return src.hd?[(u-offX)*scale,(v-offY)*scale,a*scale,b*scale]:region;
}
function boundary(src){
 const id=src.file+'@'+src.i;
 if(edges.has(id))return edges.get(id);
 const c=document.createElement('canvas'),w=c.width=src.w,h=c.height=src.h;
 const ctx=c.getContext('2d',{willReadFrequently:true});ctx.drawImage(src.image,src.i*w,0,w,h,0,0,w,h);
 const a=ctx.getImageData(0,0,w,h).data,p=new Path2D();
 for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){
  const i=4*(x+y*w)+3,t=a[i]>127;
  if(t!==(a[i+4]>127)){p.moveTo(x+1,y);p.lineTo(x+1,y+1)}
  if(t!==(a[i+w*4]>127)){p.moveTo(x,y+1);p.lineTo(x+1,y+1)}
 }
 edges.set(id,p);return p
}
async function paint(cv,k,stamp){
 const base=$('edge').checked&&k==='V';
 const line=$('waist').checked,area=sections[zoom];
 const src=fileFor(k),old=base?fileFor('E'):null;
 const [plate,ghost]=await Promise.all([load(src),base?load(old):null]);
 if(stamp!==serial)return;
 const w=cv.width=area===sections.all?816:960,h=cv.height=area===sections.all?1116:1120;
 const c=cv.getContext('2d');c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
 const [x,y,d,b]=crop(plate,area);
 c.drawImage(plate.image,plate.i*plate.w+x,y,d,b,0,0,w,h);
 if(ghost){
   c.save();c.scale(w/d,h/b);c.translate(-x,-y);c.strokeStyle='#cb6427';c.lineCap='round';c.lineJoin='round';
   c.globalAlpha=.87;c.lineWidth=d/w*(mode==='four'?3.4:2.55);c.stroke(boundary(ghost));c.restore()
 }
 if(line){
   const yy=(558+(.876-1.15932)*600-area[1])/area[3]*h;
   c.save();c.setLineDash([w*.022,w*.011]);c.lineWidth=w*.006;c.strokeStyle='rgba(255,255,255,.9)';c.beginPath();c.moveTo(.035*w,yy);c.lineTo(.965*w,yy);c.stroke();
   c.lineWidth=w*.0027;c.strokeStyle='#1b427d';c.stroke();c.restore()
 }
 cv.setAttribute('aria-label',names[k].slice(0,2).join(' ').trim()+' · '+directions.find(a=>a[0]===ang)[1]);
 cv.dataset.source=plate.file;
}
function cycleFocus(){return focus(zoom==='all'?'bodice':zoom==='bodice'?'waist':'all')}
function card(k){
 const a=document.createElement('article'),ref=k==='M'||k==='X',last=k==='V'||k==='L3';
 a.className='item'+(ref?' ref':'')+(last?' lead':'');
 const [id,name,note,cap]=names[k];
 a.innerHTML='<div class="label"><h2>'+(id?'<b>'+id+'</b>':'')+name+'</h2><small>'+note+'</small></div><div class="field"><figure class="frame"><canvas></canvas></figure></div><div class="ftr"><span>'+cap+'</span></div>';
 const field=a.querySelector('.field');
 field.onclick=cycleFocus;
 field.title='点击切换全身、肩至裙摆、腰胯';
 const f=a.querySelector('.ftr');
 if(mode==='four'&&!ref||mode==='pair'||mode==='clay'){
   button(f,null,'滑动对照',()=>setMode('wipe'))
 }else{
   button(f,null,zoom==='all'?'同步放大':'恢复全身',()=>focus(zoom==='all'?'bodice':'all'))
 }
 $('plates').append(a);return a.querySelector('canvas');
}
function angleButtons(){
 const box=$('angles');
 if(box.dataset.short!==String(mode==='stack')){
  box.replaceChildren();box.dataset.short=String(mode==='stack');box.classList.toggle('short',mode==='stack');
  function arr(dir){
    const b=button(box,null,dir<0?'‹':'›',()=>step(dir));b.className='arrow';b.setAttribute('aria-label',dir<0?'上一角度':'下一角度')
  }
  arr(-1);group(box,available(),setAngle);arr(1)
 }
 mark(box,ang);
}
async function render(){
 const stamp=++serial,dual=mode==='wipe';$('err').hidden=true;
 const views=$('views');views.dataset.mode=mode;views.classList.toggle('big',zoom!=='all');views.classList.toggle('full',zoom==='all');
 mark($('tabs'),mode);mark($('zooms'),zoom);angleButtons();
 $('edgeLabel').hidden=mode==='stack';$('dual').hidden=!dual;$('plates').hidden=dual;
 $('plates').replaceChildren();
 $('tip').textContent=tips[mode];
 const high=!gray&&mode!=='stack'&&zoom!=='all'&&closeAngles.includes(ang);
 const tags=[high?'E2 与 V52 采用独立特写渲染':mode==='stack'?'同一套 V52 逐层显示':mode==='clay'||dual&&gray?'灰模 · 去除颜色与纹理':'正交相机 · 同比例显示'];
 if($('edge').checked&&mode!=='stack')tags.push('橙线为 E2 轮廓');
 if($('waist').checked)tags.push('虚线为 E2 收腰高度');
 $('key').textContent=tags.join('　 /　 ');
 let jobs;
 if(dual){
  const l=swapped?'V':'E',r=swapped?'E':'V';
  for(const [i,k]of [['l',l],['r',r]]){
   $(i+'t').textContent=names[k][0]+' '+names[k][1];$('s'+i).textContent=names[k][0]
  }
  mark($('pairType'),gray?'gray':'color');
  jobs=[paint($('right'),r,stamp),paint($('left'),l,stamp)];
 }else{
  const ids=mode==='four'?['M','E','V','X']:mode==='stack'?['L0','L1','L2','L3']:['E','V'];
  $('plates').style.setProperty('--n',ids.length);
  jobs=ids.map(k=>paint(card(k),k,stamp))
 }
 try{await Promise.all(jobs);if(stamp===serial)document.body.dataset.ready=stamp}
 catch(e){if(stamp===serial){$('err').textContent='图板加载失败。请用浏览器打开完整的 HTML 文件。'+e.message;$('err').hidden=false}throw e}
}
group($('tabs'),tabs,setMode);group($('zooms'),focusList,focus);
group($('pairType'),[['color','彩色服装'],['gray','灰模']],v=>{gray=v==='gray';render()});
$('shade').onclick=changeShade;$('waist').onchange=render;$('edge').onchange=render;
$('bar').oninput=e=>move(e.target.value);
$('swap').onclick=()=>{swapped=!swapped;render()};
$('reset').onclick=()=>move(50);
$('flip').onclick=()=>move(sep<50?100:0);
$('slideFrame').onpointerdown=e=>{if(e.button!==0)return;$('slideFrame').setPointerCapture(e.pointerId);drag(e)};
$('slideFrame').onpointermove=e=>{if($('slideFrame').hasPointerCapture(e.pointerId))drag(e)};
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||e.target.closest('input,textarea,select'))return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
});
move(50);
/*START*/render();
