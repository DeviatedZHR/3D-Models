(async()=>{
  let checks=0;
  const seen=new Set();
  function expect(condition,reason){if(!condition)throw Error(reason)}
  const confirmPage=()=>{
    render();
    const images=[...document.querySelectorAll('#stage img')];
    expect(document.documentElement.scrollWidth<=window.innerWidth,'Horizontal overflow');
    expect(images.length===(s.mode==='slider'?4:getList().length),'Image count');
    for(const img of images){
      expect(img.src.startsWith('data:image/webp'),'Image source');
      seen.add(img.dataset.frame);
    }
    checks++;
  };
  try{
    expect(getList().map(([k])=>k).join()==='H0,H1T3,H2T3,H3T3','Default state');
    expect(s.pose==='R'&&s.view==='front','Default camera');
    expect(Object.keys(frames).length===128,'Frame count');
    for(const pose of ['R','A']){
      s.pose=pose;
      for(const mode of Object.keys(modes)){
        s.mode=mode;
        if(mode==='slider'){
          for(const x of codes)for(const y of codes){
            s.left=x;s.right=y;
            confirmPage();
            placeDivider(18);
            expect($('split').value==='18','Divider');
          }
        }else if(mode==='album'){
          for(const a of codes){s.album=a;confirmPage()}
        }else{
          for(const h of Hs)for(const t of Ts){
            s.h=h;s.t=t;
            for(const v of getViews(groupKeys())){s.view=v;confirmPage()}
          }
        }
      }
    }
    expect(seen.size===128,'Frame coverage');
    $('reset').click();
    document.querySelector('[data-zoom="0"]').click();
    expect($('modal').open,'Zoom');
    $('next').click();expect(modalIndex===1,'Next');
    $('prev').click();expect(modalIndex===0,'Previous');
    $('close').click();
    expect(!$('modal').open,'Close');
    document.querySelector('[data-side="H1T3"]').click();
    expect(s.mode==='slider'&&s.right==='H1T3','Compare');
    document.querySelector('[data-action="swap"]').click();
    expect(s.left==='H1T3','Swap');
    document.querySelector('[data-key="mode"][data-choice="grid"]').click();
    expect(getList().length===9,'Grid');
    $('reset').click();
    const found=Object.keys(frames), probe=document.createElement('canvas').getContext('2d');
    while(found.length){
      await Promise.all(found.splice(0,5).map(async id=>{
        const img=new Image();
        await new Promise((ok,bad)=>{
          img.onload=ok;
          img.onerror=()=>bad(new Error('Image error '+id));
          img.src=frames[id];
        });
        expect(img.naturalWidth>0&&img.naturalHeight>0,'Undecodable '+id);
        probe.drawImage(img,0,0,1,1);
      }));
    }
    document.body.textContent='PASS '+seen.size+' '+checks;
  }catch(e){document.body.textContent='FAIL '+e+' '+JSON.stringify(s)}
})();
