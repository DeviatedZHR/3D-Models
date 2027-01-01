(async()=>{
 try {
  const assert=(val,why)=>{if(!val)throw new Error(why)};
  const seen=new Set();
  function check(){
   assert(document.documentElement.scrollWidth<=window.innerWidth+1,'viewport overflow '+JSON.stringify(state));
   for(let i of document.querySelectorAll('main img')){
    assert(i.src.startsWith('blob:'),'image URI');
    if(i.dataset.id)seen.add(i.dataset.id);
   }
  }
  function click(action,k){
   const picker=document.querySelector('select[data-field="'+action+'"]');
   if(picker&&picker.getBoundingClientRect().width){
      picker.value=k;picker.dispatchEvent(new Event('change',{bubbles:true}));return
   }
   const b=document.querySelector('button[data-action="'+action+'"][data-k="'+k+'"]');
   assert(b,'button '+action+' '+k);b.click()
  }
  function updatePicker(idx,value){
   const s=document.querySelector('select[data-index="'+idx+'"]');
   s.value=value;s.dispatchEvent(new Event('change',{bubbles:true}));
  }
  assert(Object.keys(assets).length===163,'asset count');
  assert(!!document.querySelector('.compact').offsetWidth===(window.innerWidth<=760),'responsive controls');
  assert(state.mode==='grid'&&gallery.length===3,'initial');
  for(let pose of Object.keys(cfg.cameras)){
   click('pose',pose);
   for(const cam of cfg.cameras[pose]){
    click('view',cam);assert(state.view===cam,'camera');
    for(let g of ['size','fit','origin','progress']){
     click('group',g);check();
     assert(gallery.length===3&&gallery.every(([k],i)=>k===pose+groups[g][i]+'-'+cam),'wrong render');
    }
   }
  }
  assert(seen.size===160,'view count '+seen.size);
  click('pose','R');click('view','front');click('group','size');click('count',2);
  assert(gallery.length===2,'pair');updatePicker(0,'H0');updatePicker(1,'P3');check();
  click('count',3);assert(gallery.length===3,'triple');check();
  click('zoom',0);assert($('lightbox').open,'lightbox');$('next').click();assert(active===1,'next');
  $('prev').click();$('zoomBtn').click();assert($('zoom').classList.contains('big'),'big');
  $('close').click();assert(!$('lightbox').open,'close');
  click('pair',0);assert(state.slider.join()==='H0,P3','preselection');
  for(const a of cfg.codes)for(const b of cfg.codes){
   if(a===b)continue;
   updatePicker(0,a);updatePicker(1,b);
   assert(state.slider.join()===[a,b].join(),'selection '+a+b);
   click('split',50);check();
   const rect=$('slide').getBoundingClientRect();assert(rect.width>80&&rect.height>60,'empty stage')
  }
  click('swap',0);click('gridpair',0);check();
  click('mode','ref');
  for(let k of cfg.codes){
   click('ref',k);click('opacity',0);assert($('model').style.opacity==='0','ref');
   $('opacity').value=47;$('opacity').dispatchEvent(new Event('input',{bubbles:true}));assert($('model').style.opacity==='0.47','opacity');
   click('opacity',100);assert($('model').src===source('R'+k+'-match'),'model');check();
   const box=$('overlay').getBoundingClientRect(),im=$('reference').getBoundingClientRect();
   assert(Math.abs(box.x-im.x-box.width*cfg.crop[0]/cfg.crop[2])<.25,'crop x');
   assert(Math.abs(box.y-im.y-box.height*cfg.crop[1]/cfg.crop[3])<.25,'crop y');
  }
  click('mode','cut');click('cut','fits');check();click('large',1);assert($('lightbox').open&&$('zoom').src===source('fits'),'fit chart');$('close').click();
  click('cut','sizes');check();click('mode','delta');check();assert(document.querySelectorAll('.fields canvas').length===8,'maps');assert(document.querySelector('.fields canvas').getContext('2d').getImageData(110,90,1,1).data[3]===255,'map paint');click('mode','notes');check();click('go','P3');check();
  const keys=Object.keys(assets),probe=document.createElement('canvas').getContext('2d');
  while(keys.length){
   await Promise.all(keys.splice(0,5).map(async k=>{
    let i=new Image();await new Promise((ok,bad)=>{i.onload=ok;i.onerror=()=>bad(new Error('image '+k));i.src=source(k)});
    assert(i.naturalWidth===cfg.dims[k][0]&&i.naturalHeight===cfg.dims[k][1],'dimensions '+k);
    probe.drawImage(i,0,0,1,1);
   }))
  }
  parent.document.body.textContent='PASS 160 163 '+window.innerWidth
 }catch(e){parent.document.body.textContent='FAIL '+e+' '+e.stack}
})();
