(async()=>{
 const assert=(v,msg)=>{if(!v)throw Error(msg)};
 const seen=new Set(),slots=new Set();
 let panels=0,draws=0;
 function verify(n){
  assert($('err').hidden&&+document.body.dataset.ready===serial&&!$('save').disabled,'incomplete render');
  const views=[...document.querySelectorAll((mode==='wipe'?'#dual':'#plates')+' canvas')];
  assert(views.length===n&&layout.length===n,'bad count in '+mode);
  for(const cv of views){
   assert(cv.getAttribute('aria-label')&&cv.dataset.source&&cv.width>300&&cv.height>300,'invalid panel '+mode);
   const box=cv.getBoundingClientRect();
   assert(box.width>30&&box.height>30&&Math.abs(box.width/box.height-cv.width/cv.height)<.01,'canvas distortion '+mode);
   seen.add(cv.dataset.source);slots.add(cv.dataset.source+'@'+cv.dataset.offset);
   panels++;
  }
  draws++;
 }
 for(const k of ['fit','refs','stack','dress','wipe']){
  await setMode(k);$('line').checked=true;$('edge').checked=k!=='stack';
  if(k==='dress'){
   verify(8);assert(proof().width>1500,'atlas export');
  }
  for(const [i,[a]] of angles.entries()){
   zoom=crops[i%crops.length][0];
   if(k==='refs')baseline='E2';
   await setAngle(a);
   verify(k==='dress'?1:k==='wipe'?2:4)
  }
  assert(proof().height>500,'export '+k);
 }
 assert(ang===-35,'last angle');
 await step(1);assert(ang===0,'angle wrap');await step(-1);assert(ang===-35,'reverse wrap');
 await setMode('refs');await setChoice('S3');await setChoice('V52');
 assert(layout.map(x=>x[0]).join(' ')==='M V52 S3 X','choice');
 await setMode('wipe');assert(pair.join(' ')==='V52 S3','pair');
 move(23);assert($('left').style.clipPath.includes('77%'),'left mask');
 assert(getComputedStyle($('left')).backgroundImage.includes('gradient'),'split background');
 setAxis('y');assert($('divider').style.top==='23%','up mask');assert(proof().width>600,'split export');
 $('flip').click();assert(split===100,'flip 1');$('flip').click();assert(split===0,'flip 2');
 $('reset').click();assert(split===50,'reset');$('swap').click();await render();assert($('left').dataset.source.startsWith('S3'),'swap');
 for(let i=0;i<colors.length;i++)shade();assert(document.body.dataset.tone==='slate','tone');
 await setMode('dress');assert(atlas&&!$('edgeLabel').offsetWidth,'no ghost');await setAngle(-90);assert(!atlas&&ang===-90,'one dress');
 assert(seen.size===72&&slots.size===80,'missing '+Object.keys(archive).filter(k=>!seen.has(k)).join(','));
 document.body.textContent='PASS 72 plates / 80 visible model-angle combinations / '+panels+' panels / '+draws+' layouts / controls, overlay, rotation, slider, comparison PNG';
})().catch(e=>document.body.textContent='FAIL '+e.stack);
