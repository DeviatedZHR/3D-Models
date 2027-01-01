
const eventChecks={};
const after71=ms=>new Promise(ok=>setTimeout(ok,ms));
async function tryWorker(){
 const wait=async(k,f,ms=4500)=>{
   const end=performance.now()+ms;
   while(!f()&&performance.now()<end)await after71(40);
   eventChecks[k]=!!f()
 };
 await wait('worker',()=>window.liveStats?.paint>10,8000);
 $('#pause').click();await after71(560);
 const f=play.state().frame,v=pos.slice();
 await after71(700);
 eventChecks.pause=opt.paused&&Math.abs(play.state().frame-f)<1e-5;
 eventChecks.wind=pos.some((x,j)=>Math.abs(v[j]-x)>.0005);
 $('#wind').click();eventChecks.stillAir=!opt.wind;
 $('#wind').click();$('#enable').click();await after71(600);eventChecks.bypass=!opt.enabled&&pos.every(Number.isFinite);
 $('#enable').click();
 cv.dispatchEvent(new PointerEvent('pointermove',{clientX:.88*innerWidth,clientY:.47*innerHeight}));
 await wait('pointer',()=>play.state().yaw>.02);
 $('#face').click();await wait('close',()=>focus>.92);
 $('#home').click();await wait('return',()=>focus<.1);
 $('#speed').click();$('#speed').click();eventChecks.speed=opt.speed===1.5;
 $('#partner').click();buttons[4].click();
 await wait('queue',()=>play.state().next===4||play.state().key===4);
 await wait('turn',()=>play.state().key===4,6500);
 $('#auto').click();eventChecks.auto=opt.auto;
 eventChecks.webgl=gl.getContext().getError()===0&&pos.every(Number.isFinite);
 console.log('PERF71',JSON.stringify({eventChecks,stats:window.liveStats}))
}
tryWorker().catch(fail);
