(async()=>{
try{
 const assert=(p,t)=>{if(!p)throw new Error(t+' '+JSON.stringify(s))};
 const seen=new Set();
 function check(){
  assert(document.documentElement.scrollWidth<=window.innerWidth+1,'overflow');
  for(let p of document.querySelectorAll('#app img')){
   assert(p.src.startsWith('blob:'),'image');
   if(p.dataset.id)seen.add(p.dataset.id)
  }
 }
 function click(a,v){
  const el=document.querySelector('select[data-action="'+a+'"]');
  if(el&&el.offsetWidth){el.value=v;el.dispatchEvent(new Event('change',{bubbles:true}));return}
  const b=document.querySelector('button[data-a="'+a+'"][data-v="'+v+'"]');assert(b,'missing '+a+v);b.click()
 }
 check();
 if(!cfg.fixture){
   assert(Object.keys(cfg.gaps).length===7&&Object.keys(cfg.sections).length===8,'measurements');
   assert(Object.keys(cfg.contours).length===8&&Object.keys(cfg.stats).length===8,'registration');
   assert(Object.keys(cfg.posed).length===28,'pose measurements');
   click('profile',0);check();assert(s.cut==='profile'&&s.mode==='cuts'&&!!document.querySelector('tr.proportion'),'physical ratios');
   click('mode','grid');seen.clear();
 }
 for(const [p,angles] of Object.entries(cfg.cams)){
  click('pose',p);
  for(let a of angles){
   click('view',a);
   for(let g of ['fit','form','main','progress']){
    if(!groups[g].every(k=>cfg.allowed[p].includes(k)))continue;
    click('group',g);check();
    assert(gallery.every(([k],i)=>k===p+groups[g][i]+'-'+a),'gallery');
   }
  }
 }
 assert(seen.size===cfg.sharedCount,'render count '+seen.size);
 click('pose','R');click('view','detail');click('group','form');click('count',-1);check();click('count',-1);check();click('pick0','H0');click('pick1','D3');
 click('zoom',0);assert($('modal').open,'modal');$('next').click();assert(current===1,'next');$('prev').click();$('reset').click();assert($('zoom').classList.contains('big'),'large');$('close').click();
 click('toSlide',0);assert(s.slide.join()==='H0,D3','slide init');
 for(let c of codes)for(let d of codes){
  if(c===d)continue;
  click('pick0',c);click('pick1',d);click('pos',50);check();
  assert(s.slide.join()===[c,d].join(),'pair');
  const r=$('slide').getBoundingClientRect();assert(r.width>120&&r.height>80,'stage');
 }
 click('swap',0);click('toGrid',0);check();click('mode','parts');check();
 for(let c of codes){
  click('part',c);click('style','all');check();assert(gallery.length===8,'turntable angles');
  click('style','slider');click('step',1);click('pos',50);check();assert($('left').src===src('I'+s.compare+'-'+s.orient),'independent slide');
  click('style','pair');click('orient','315');click('step',1);check();assert(s.orient==='0','wrap');click('partSwap',0);check();assert(s.compare===c,'swapped')
 }
 click('mode','gray');check();
 for(let m of ['gray','metal'])for(let g of ['progress','fit','form','main'])for(let a of ['gray0','gray90']){
   click('material',m);click('grayGroup',g);click('grayAngle',a);check();
   assert(gallery.length===groups[g].length,'gray views')
 }
 click('mode','assembly');check();click('zoom',0);assert($('zoom').src===src('explode'),'exploded view');$('close').click();
 assert(seen.size===cfg.sharedCount+cfg.partsCount,'count '+seen.size);
 click('mode','ref');
 for(let c of codes){
  click('ref',c);click('opacity',0);assert($('model').style.opacity==='0','original');
  $('opacity').value=47;$('opacity').dispatchEvent(new Event('input',{bubbles:true}));assert($('model').style.opacity==='0.47','opacity');
  click('opacity',100);assert($('model').src===src('R'+c+'-match'),'model');check();
  if(cfg.contours[c])click('outline',0);
  for(let v of [0,1]){
   click('detail',v);check();const b=$('overlay').getBoundingClientRect(),f=$('original').getBoundingClientRect(),m=$('model').getBoundingClientRect();
   assert(Math.abs(m.x-f.x-f.width*cfg.crop[0]/1280)<.25,'registration x');
   assert(Math.abs(m.y-f.y-f.height*cfg.crop[1]/1707)<.25,'registration y');
   assert(Math.abs(m.width-f.width*cfg.crop[2]/1280)<.25,'scale');
   assert(b.width>100&&b.height>80,'overlay stage')
  }
 }
 click('mode','cuts');
 for(let i of [0,1]){
  const t=['fit','shape'][i];click('cut',t);check();
  const sel=document.querySelector('[data-action=level]');
  if(sel){
    for(let id of [...sel.options].map(o=>o.value)){
     click('level',id);check();
     const cards=document.querySelectorAll('.rowclip');assert(cards.length===(id==='all'?0:4),'chart crops');
     if(cards.length){
       const b=cards[0].getBoundingClientRect(),j=cards[0].firstChild.getBoundingClientRect();
       assert(b.width>100&&b.height>45&&b.x>=j.x-.2&&b.right<=j.right+.2&&b.y>=j.y-.2&&b.bottom<=j.bottom+.2,'crop overflow');
       cards[0].click();assert($('modal').open&&$('zoom').src===src(t),'cut focus');$('close').click();
     }
    }
  }
  click('zoom',i);
  assert($('modal').open&&$('zoom').src===src(t),'cut');$('close').click()
 }
 if(cfg.index.profile!==undefined){
  click('cut','profile');check();click('zoom',2);assert($('zoom').src===src('profile'),'profile');$('close').click()
 }
 click('mode','full');for(let c of codes){
  click('full',c);for(let v of ['0','35','front']){click('angle',v);check();assert(gallery.length-(cfg.extras[c]||[]).length===Object.values(cfg.allowed).filter(list=>list.includes(c)).length,'poses')}
 }
 for(let c of codes)for(let a of cfg.extras[c]||[])assert(seen.has('R'+c+'-'+a),'supplement');
 const keys=Object.keys(cfg.index),ctx=document.createElement('canvas').getContext('2d');
 while(keys.length){
  await Promise.all(keys.splice(0,4).map(async k=>{
   const img=new Image();
   await new Promise((ok,bad)=>{img.onload=ok;img.onerror=()=>bad(new Error('decode '+k));img.src=src(k)});
   assert(img.naturalWidth===cfg.dims[k][0]&&img.naturalHeight===cfg.dims[k][1],'dimensions '+k);
   ctx.drawImage(img,0,0,1,1)
  }))
 }
 parent.document.body.textContent='PASS V528 '+window.innerWidth+' images '+cfg.count
}catch(e){parent.document.body.textContent='FAIL '+e+' '+e.stack}
})();
