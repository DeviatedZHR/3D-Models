
// Local audit entry point. V41 assets, draw calls and vertex+pixel programs stay intact.
(async function v41probe(){
 const setup=__CFG__, now=()=>performance.now(), stamp=now(),mem=()=>performance.memory?.usedJSHeapSize??null;
window.loadAgain=function(){const el=document.createElement('script');el.src='delay.js';el.onload=()=>el.remove();document.head.append(el)};
 if(setup.perf)loadAgain();
 const wait=setup.perf?null:setInterval(()=>{let m=performance.now();let acc=0;for(let i=0;i<65000;i++)acc+=Math.sin(i+m);window.__waiting=acc},1);
 const result={frames:{},nav:stamp,heapStart:mem(),browser:navigator.userAgent};
 try{
 const drawNative=await makeStage(scene,metadata),g=scene.getContext('webgl2');
 const ext=g.getExtension('WEBGL_debug_renderer_info');
 result.renderer=ext?g.getParameter(ext.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER);
 result.heapReady=mem();
 result.setup=now()-stamp;
 result.draws=metadata.draw.length;
 const stage=(v)=>{scene.width=v.w;scene.height=v.h;return [{x:0,y:0,yaw:v.yaw,pitch:v.pitch,span:v.span,z:v.z},{light:v.light,rim:true,originalFace:false}]};
 function shot(frame,c){
  const m=frameBase(null);m.raw=true;m.take=[frame,frame,0];m.balance=[0,0];
  drawNative(c[0],m,c[1]);
 }
 if(!setup.perf){
  for(const v of setup.views){
   shot(v.frame,stage(v));
   if(g.getError()!==g.NO_ERROR)throw Error('GL failure '+v.id);
   result.frames[v.id]=scene.toDataURL('image/png').split(',')[1];
  }
 }else{
  const c=stage(setup.views[0]),px=new Uint8Array(4), sync=()=>g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);
  shot(719,c);sync();result.firstPaint=now();
  const bind=poseMatrices,anim=deform;
  let ct=0,cpu=0;
  poseMatrices=m=>{const t=now(),x=bind(m);cpu+=now()-t;return x};
  deform=m=>{const t=now(),x=anim(m);cpu+=now()-t;return x};
  const times=[],animation=[],submission=[]; 
  for(let i=0;i<340;i++){
   const start=now();cpu=0;shot(719+(i+155)%165,c);const finish=now();sync();
   if(i>=10){times.push(now()-start);animation.push(cpu);submission.push(finish-start)}
  }
  if(g.getError()!==g.NO_ERROR) throw Error('gl.getError');
  result.timings=times;result.animation=animation;result.submission=submission;
 }
 result.heapEnd=mem();result.elapsed=now()-stamp;
 }catch(e){result.error=String(e.stack||e)}
 window.__done=true;clearInterval(wait);document.documentElement.innerHTML='<body><pre id="result"></pre></body>';
 document.querySelector('pre').textContent=JSON.stringify(result);
})();
