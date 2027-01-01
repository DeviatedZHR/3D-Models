(async()=>{
 function assert(a,b){if(!a)throw Error(b)}
 const seen=new Set();let panels=0,epochs=0;
 function check(n){
  assert($('err').hidden&&+document.body.dataset.ready===serial,'incomplete render');
  const nodes=Array.from(document.querySelectorAll((mode==='wipe'?'#dual':'#plates')+' canvas'));
  assert(nodes.length===n,'count in '+mode);
  for(const c of nodes){
   assert(c.getAttribute('aria-label')&&c.dataset.source,'empty '+mode+' '+ang);
   seen.add(c.dataset.source);
   panels++;
  }
  epochs++;
 }
 for(const key of ['four','pair','clay','stack','wipe']){
  await setMode(key);$('waist').checked=true;
  $('edge').checked=(key==='clay'||key==='pair');
  for(const [i,a] of available().entries()){
   zoom=(key==='pair'?'bodice':key==='four'?'all':['all','bodice','top','waist'][i%4]);
   await setAngle(a[0]);check(['stack','four'].includes(key)?4:2)
  }
 }
 assert(ang===-35,'last angle');
 await step(1);assert(ang===0,'wrap right');await step(-1);assert(ang===-35,'wrap left');
 await setMode('stack');assert(ang===35,'layers lock');
 await setMode('clay');await setMode('wipe');assert(gray,'preserved clay');
 await setMode('pair');await setMode('wipe');assert(!gray,'preserved color');
 move(23);assert($('left').style.clipPath.includes('77%'),'slider mask');
 assert(getComputedStyle($('left')).backgroundImage.includes('gradient'),'opaque split');
 $('flip').click();assert(sep===100,'flip');$('flip').click();assert(sep===0,'flip again');
 $('reset').click();assert(sep===50,'reset');$('swap').click();await render();assert($('left').dataset.source.startsWith('V52'),'swap');
 $('shade').click();assert(document.body.dataset.tone==='night','shade');
 assert(seen.size===43,'only '+seen.size+' source plates: '+Object.keys(archive).filter(k=>!seen.has(k)).join(','));
 document.body.textContent='PASS 43 plates / '+panels+' panels / '+epochs+' modes and angles / image decode, controls, split, shade, outline and waist';
})().catch(e=>document.body.textContent='FAIL '+e.stack);
