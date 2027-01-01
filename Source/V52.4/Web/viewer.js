'use strict';
const byId=id=>document.getElementById(id);
const $=byId;
const frames=JSON.parse($('frames').textContent);
$('frames').remove();
const modes={clasp:'胸扣对照',ink:'纹样对照',grid:'九种组合',slider:'滑动比较',album:'多角度'};
const poses={R:'自然垂臂',A:'标准 A 字'};
const clasps={H0:'原版对照',H1:'清简圆环',H2:'立体棱面',H3:'综合造型'};
const inks={T1:'圆弧',T2:'菱角',T3:'融合'};
const views={front:'正面',detail:'胸扣特写',tilt:'斜俯视',left:'斜侧面',side:'侧面','0':'正面','35':'35°','90':'90°','180':'背面','-35':'−35°'};
const lens={detail:'俯角 9°',tilt:'横转 23° · 俯角 26°',left:'横转 −41° · 俯角 5°',side:'横转 79° · 俯角 5°'};
const local=['front','detail','tilt','left','side'], full=['0','35','90','180','-35'];
const order=[...local,...full];
const Hs=Object.keys(clasps).slice(1),Ts=Object.keys(inks);
const combinations=Hs.flatMap(h=>Ts.map(t=>h+t)), codes=['H0',...combinations];
const short=k=>k==='H0'?'H0':k.slice(0,2)+' · '+k.slice(2);
const labels=Object.fromEntries(codes.map(k=>[k,k==='H0'?'H0 原版':short(k)]));
const vname=v=>(full.includes(v)?'全身':'局部')+' '+views[v];
const hkey=k=>k.slice(0,2), tkey=k=>k.slice(2);
const title=(p,k,v)=>short(k)+'　/　'+poses[p]+'　/　'+vname(v);
const initial={mode:'clasp',pose:'R',view:'front',h:'H3',t:'T3',album:'H3T3',left:'H0',right:'H3T3',pos:50,tone:0};
let s={...initial},modalIndex=0,modalList=[];
const frameKey=(k,v,p=s.pose)=>p+k+'-'+v;
const has=(k,v)=>Object.hasOwn(frames,frameKey(k,v));
const getViews=ks=>order.filter(v=>ks.every(k=>has(k,v)));
function groupKeys(){
  if(s.mode==='clasp')return ['H0',...Hs.map(h=>h+s.t)];
  if(s.mode==='ink')return Ts.map(t=>s.h+t);
  if(s.mode==='grid')return combinations;
  if(s.mode==='slider')return [s.left,s.right];
  return [s.album];
}
function getList(){
  const ks=groupKeys();
  return s.mode==='album'?getViews(ks).map(v=>[s.album,v]):ks.map(k=>[k,s.view]);
}
function button(field,key,text,active=false,extra=''){
  return '<button data-key="'+field+'" data-choice="'+key+'" aria-pressed="'+active+'" '+extra+'>'+text+'</button>';
}
function buttons(field,values,labels={}){
  return values.map(k=>button(field,k,labels[k]||k,k===s[field])).join('');
}
function select(field,caption){
  const opts=codes.map(k=>'<option value="'+k+'"'+(s[field]===k?' selected':'')+'>'+labels[k]+'</option>').join('');
  return '<label class="sidepick"><span>'+caption+'</span><select data-select="'+field+'">'+opts+'</select></label>';
}
const row=(a,b='')=>'<div class="row"><div class="ctrl">'+a+'</div>'+b+'</div>';
const group=(caption,contents,extra='')=>'<div class="group '+extra+'"><span class="label">'+caption+'</span>'+contents+'</div>';
const withNames=obj=>Object.fromEntries(Object.entries(obj).map(([key,val])=>[key,key+' '+val]));
function controls(){
  $('nav').innerHTML=buttons('mode',Object.keys(modes),modes);
  $('pose').innerHTML=buttons('pose',Object.keys(poses),poses);
  const m=s.mode, ks=groupKeys(), av=getViews(ks);
  if(!av.includes(s.view))s.view='front';
  let top='',info='',message='';
  const base='<strong>'+vname(s.view)+(lens[s.view]?'　'+lens[s.view]:'')+'</strong>';
  const action=(act,label,style='')=>'<button class="'+style+'" data-action="'+act+'">'+label+'</button>';
  if(m==='clasp'){
    top=group('新款纹样',buttons('t',Ts,withNames(inks)),'filter');
    info='H0 保留原扣与原飘带。H1 至 H3 使用同一款新飘带。';
  }else if(m==='ink'){
    top=group('固定胸扣',buttons('h',Hs,withNames(clasps)),'filter');
    info=s.h+' · '+clasps[s.h]+'，只切换白带图案。';
  }else if(m==='grid'){
    top='<span class="hint">每行使用同一胸扣，每列使用同一纹样。</span>';
    info='H1 至 H3 从上到下，T1 至 T3 从左到右。';
  }else if(m==='album'){
    top=select('album','查看组合')+action('prevAlbum','上一个')+action('nextAlbum','下一个');
    info='点图放大，再用方向键切换镜头。';
  }else{
    top='<div class="group">'+select('left','左')+action('swap','⇄')+select('right','右')+'</div>';
    info='拖动画面移动分界线。下方滑块支持方向键微调。';
  }
  let bar=row(top,action('tone','底色 · '+['灰蓝','深蓝','浅灰'][s.tone],'tone'));
  if(m!=='album'){
    const viewGroup=(name,list)=>group(name,buttons('view',list.filter(x=>av.includes(x)),views));
    bar+=row(viewGroup('局部',local)+viewGroup('全身',full));
  }
  if((m==='ink'||m==='grid')&&s.view==='detail')info='主扣特写用于核对金属轮廓。选择正面或斜俯视可查看完整纹样。';
  if(m==='slider'&&s.left===s.right)info='左右选择了同一组合，可切换任意一侧。';
  $('tools').innerHTML=bar;
  const swap=document.querySelector('[data-action="swap"]');
  if(swap)swap.setAttribute('aria-label','交换左右组合');
  $('legend').innerHTML=(m==='album'?'<strong>'+labels[s.album]+' · '+av.length+' 个镜头</strong>':base)+info;
  if(m==='album')message='← → 更换组合。H0 和 T3 组合提供更多角度。';
  else if(av.length===4)message='← → 切换镜头。H0 和 T3 组合另有侧面及多角度全身。';
  else message='← → 切换镜头。点图放大，Esc 关闭。';
  if(m==='slider')message='分界左侧显示 '+labels[s.left]+'，右侧显示 '+labels[s.right]+'。';
  $('hint').textContent=message;
  document.documentElement.dataset.tone=s.tone;
  const focus=m==='album'?'':s.view==='tilt'||s.view==='detail'?'ref6':m==='ink'||s.view==='left'||s.view==='side'?'ref8':'ref7';
  for(const el of document.querySelectorAll('.guide article'))el.classList.toggle('active',el.id===focus);
}
const magnifier='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15l6 6M10 6v8M6 10h8"/></svg>';
function photo(k,v){
  const id=frameKey(k,v),alt=title(s.pose,k,v);
  return '<img data-frame="'+id+'" alt="'+alt+'" draggable="false">';
}
function tile(k,v,index){
  const m=s.mode,h=hkey(k),t=tkey(k),desc=title(s.pose,k,v);
  let heading=short(k),name='',action='';
  if(m==='clasp'){
    heading=short(k);
    name=clasps[h];
  }else if(m==='ink'){
    heading=t;
    name=inks[t]+' · '+h;
  }else if(m==='album'){
    heading=vname(v);
  }else if(m==='grid'){
    name=clasps[h]+' · '+inks[t];
  }
  if(m!=='slider'&&k!=='H0')action='<button class="action" data-side="'+k+'" data-view="'+v+'" aria-label="与 H0 滑动比较 '+desc+'">对照 H0</button>';
  else if(m!=='slider'&&k==='H0')action='<small>V52.3 · G2</small>';
  return '<article class="tile"><div class="cardtop"><div class="title"><b>'+heading+'</b><span class="name">'+name+'</span></div>'+action+'</div>'+
    '<button class="photo" data-zoom="'+index+'" aria-label="放大 '+desc+'">'+photo(k,v)+magnifier+'</button></article>';
}
function cards(list){
  const cls={clasp:'four',ink:'three',grid:'nine',album:'four'}[s.mode];
  const cols=cls==='four'?4:3;
  const album=s.mode==='album'?' album'+(list.length===10?' ten':''):'';
  return '<div class="grid '+cls+album+'" style="--columns:'+cols+'">'+list.map(([k,v],i)=>tile(k,v,i)).join('')+'</div>';
}
function slider(){
  const {left:a,right:b,view:v}=s;
  const middle='<div class="center"><div class="slicer" id="slicer" style="--pos:'+s.pos+'%">'+photo(a,v)+photo(b,v)+
  '<div class="split"><span>↔</span></div></div><div class="range">'+short(a)+'<input id="split" aria-label="左图占比" type="range" min="0" max="100" step="0.5" value="'+s.pos+'">'+short(b)+'</div></div>';
  const aspect=v==='detail'?'1.316':full.includes(v)?'0.731':'0.8';
  return '<div class="compare" style="--ratio:'+aspect+'">'+tile(a,v,0)+middle+tile(b,v,1)+'</div>';
}
function placeDivider(pos){
  s.pos=Math.min(100,Math.max(0,pos));
  $('slicer').style.setProperty('--pos',s.pos+'%');
  $('split').value=String(s.pos);
}
function setupDivider(){
  const target=$('slicer');
  $('split').oninput=e=>placeDivider(Number(e.target.value));
  const move=e=>{
    const r=target.getBoundingClientRect();
    placeDivider(100*(e.clientX-r.left)/r.width);
  };
  target.onpointerdown=e=>{
    if(e.button!==0)return;
    target.setPointerCapture(e.pointerId);
    move(e);
  };
  target.onpointermove=e=>{if(target.hasPointerCapture(e.pointerId))move(e)};
  target.ondblclick=()=>placeDivider(50);
}
function render(){
  const focused=document.activeElement, ds=focused?.dataset||{};
  $('status').textContent='';
  controls();
  const stage=$('stage');
  modalList=getList();
  stage.innerHTML=s.mode==='slider'?slider():cards(modalList);
  for(const img of stage.querySelectorAll('[data-frame]')){
    const id=img.dataset.frame;
    img.onerror=()=>{if(img.isConnected)$('status').textContent='图像加载失败 '+id};
    if(!frames[id])throw Error('缺少镜头 '+id);
    img.src=frames[id];
  }
  if(s.mode==='slider')setupDivider();
  let next;
  if(ds.key)next=document.querySelector('[data-key="'+ds.key+'"][data-choice="'+ds.choice+'"]');
  if(ds.select)next=document.querySelector('[data-select="'+ds.select+'"]');
  if(ds.action)next=document.querySelector('[data-action="'+ds.action+'"]');
  if(ds.side)next=document.querySelector('[data-select="right"]');
  next?.focus({preventScroll:true});
}
function change(key,val){
  if(key==='mode'&&s.mode!==val){
    if(val==='ink'||val==='grid')s.view='front';
    if(val==='slider'){
      s.left='H0';s.right=s.mode==='album'&&s.album!=='H0'?s.album:s.h+s.t;
      s.pos=50;
    }
    if(val==='album')s.album=s.mode==='slider'?s.right:s.h+s.t;
    if(val==='clasp'&&s.mode!=='album')s.t='T3';
    if(s.mode==='album'&&s.album!=='H0'){s.h=hkey(s.album);s.t=tkey(s.album)}
  }
  s[key]=val;
  render();
}
function turn(delta){
  const gallery=s.mode==='album',xs=gallery?codes:getViews(groupKeys()),key=gallery?'album':'view';
  change(key,xs[(xs.indexOf(s[key])+delta+xs.length)%xs.length]);
}
function showLarge(index){
  modalIndex=(index+modalList.length)%modalList.length;
  const [k,v]=modalList[modalIndex],label=title(s.pose,k,v),img=$('large');
  $('zoomTitle').textContent=label;
  img.src=frames[frameKey(k,v)];img.alt=label;
  $('enlarge').classList.remove('zoom');
  $('size').textContent='放大';
  if(!$('modal').open)$('modal').showModal();
}
function scale(e){
  const holder=$('enlarge'),img=$('large'),rect=img.getBoundingClientRect();
  if(!img.naturalWidth||!img.naturalHeight)return;
  const fit=Math.min(rect.width/img.naturalWidth,rect.height/img.naturalHeight);
  const t=e?.target===img&&e.detail>0;
  const x=t ? .5+(e.clientX-rect.left-rect.width/2)/(img.naturalWidth*fit) : .5;
  const y=t ? .5+(e.clientY-rect.top-rect.height/2)/(img.naturalHeight*fit) : .5;
  const on=holder.classList.toggle('zoom');
  $('size').textContent=on?'适应窗口':'放大';
  if(on){
    const w=Math.round(img.naturalWidth*Math.max(1,fit*1.8));
    img.style.width=w+'px';
    holder.scrollLeft=w*x-holder.clientWidth/2;
    holder.scrollTop=w*img.naturalHeight/img.naturalWidth*y-holder.clientHeight/2;
  }else img.style.width='';
}
function switchLarge(i){$('large').style.width='';showLarge(i)}
$('prev').onclick=()=>switchLarge(modalIndex-1);
$('next').onclick=()=>switchLarge(modalIndex+1);
$('size').onclick=scale;
$('large').onclick=scale;
$('close').onclick=()=>$('modal').close();
$('modal').onclick=e=>{if(e.target===$('modal'))$('modal').close()};
$('modal').onclose=()=>{$('large').style.width=''};
$('reset').onclick=()=>{s={...initial};render();window.scrollTo(0,0)};
document.addEventListener('click',e=>{
  const btn=e.target.closest('button');
  if(!btn||btn.disabled)return;
  const d=btn.dataset;
  if(d.key){change(d.key,d.choice);return}
  if(Object.hasOwn(d,'zoom')){switchLarge(Number(d.zoom));return}
  if(d.side){
    s.mode='slider';s.left='H0';s.right=d.side;s.view=d.view;s.pos=50;
    render();$('tools').scrollIntoView({block:'nearest'});return;
  }
  if(d.action==='tone'){
    s.tone=(s.tone+1)%3;
    document.documentElement.dataset.tone=s.tone;
    btn.textContent='底色 · '+['灰蓝','深蓝','浅灰'][s.tone];
  }
  if(d.action==='swap'){
    [s.left,s.right]=[s.right,s.left];s.pos=100-s.pos;render();
  }
  if(d.action==='nextAlbum')turn(1);
  if(d.action==='prevAlbum')turn(-1);
});
document.addEventListener('change',e=>{const key=e.target.dataset.select;if(key)change(key,e.target.value)});
document.addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey||/INPUT|SELECT/.test(e.target.tagName))return;
  const delta=e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0;
  if(!delta)return;
  e.preventDefault();
  if($('modal').open)switchLarge(modalIndex+delta);
  else turn(delta);
});
render();
