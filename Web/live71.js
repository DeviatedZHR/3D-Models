// Solver thread. Only the decoded motion stream moves once. Buffers are returned
// to the worker when the display clock has passed the segment using them.
function solver71(){
 let play,engine,cost=21,period=1/24,steps=0,fr=0;
 onmessage=({data:d})=>{
  if(d.meta){
   engine=makeState63(d.meta,d.mesh,d.poses);play=player63(d.meta,engine);
   postMessage({ready:true});return
  }
  const {air,...settings}=d.opt;
  Object.assign(play.opts,settings);play.opts.air=Math.max(-3,Math.min(3,play.opts.air+air));
  for(const key of d.events)play.play(key);
  play.opts.paused=settings.paused;
  const t=performance.now();
  const h=!steps?1/60:period;
  const r=play.simulate(h),pos=d.next||new Float32Array(engine.pos.length);
  pos.set(engine.pos);const ms=performance.now()-t;
  if(steps++>4&&settings.enabled){
   cost+=.11*(Math.min(ms,65)-cost);
   if(++fr>=12){
    if(cost>1000*period*.86&&period<1/18)period=period<.034?1/24:period<.044?1/20:1/18;
    else if(cost<1000*period*.56&&period>1/30)period=period>.053?1/20:period>.044?1/24:1/30;
    fr=0
   }
  }
  postMessage({s:play.state(),info:engine.info,pos,ms,period,enabled:settings.enabled},[pos.buffer])
 }
}
async function live71(source,buf,poses,p,play,engine,aim,paint,fail){
 const url=URL.createObjectURL(new Blob([source,'\n(',solver71.toString(),')();'],{type:'text/javascript'}));
 const worker=new Worker(url);URL.revokeObjectURL(url);
 const opt=play.opts,q=[],pool=[],events=[],track=window.liveStats={packets:0,under:0,paint:0,rate:0,elapsed:0,steps:0,simMS:0};
 let onScreen=play.state(),busy=false,clock=0,last=-1,period=1/30,nextID=0,hidden=false;
 const {info,pos}=engine;
 play.play=k=>events.push(k);
 play.state=()=>onScreen;
 await new Promise((ok,err)=>{
  worker.onerror=e=>err(Error(e.message));
  worker.onmessage=({data:d})=>{
   if(d.ready){request();return}
   q.push(d);busy=false;period=d.period;
   if(q.length<5)request();else ok()
  };
  worker.postMessage({meta:p,mesh:buf,poses},[poses.buffer])
 });
 worker.onerror=e=>fail(Error(e.message));
 worker.onmessage=({data:d})=>{
  busy=false;q.push(d);period=d.period;track.packets++;track.rate=1/period;
  track.simMS=d.ms;
  if(!hidden&&q.length<5)request()
 };
 function request(){
  if(busy)return;
  busy=true;const next=pool.pop();
  worker.postMessage({next,opt,events:events.splice(0)},next?[next.buffer]:[]);
  opt.air=0
 }
 let due=0;
 function present(t){
  // Avoid spending a full geometry upload on every refresh of 165/240 Hz panels.
  if(t+.72<due){requestAnimationFrame(present);return}
  due=(t-due>17?t:due)+1000/60;
  const dt=last<0?0:Math.min(.067,Math.max(0,(t-last)*.001));last=t;
  hidden=document.hidden||document.querySelector('dialog').open;
  if(!hidden){
   aim(t);
   const latest=q[q.length-1].s.time;
   if(!clock)clock=q[0].s.time;
   const head=latest-clock;
   // Small jitter buffer. Slow the interpolation clock briefly rather than
   // simulating several overdue steps on the rendering thread.
   const rate=head>period*3.9?1.006:head<period*.93?.79:1;
   clock+=dt*rate;
   if(clock>latest){clock=latest;track.under++}
   while(q.length>2&&q[1].s.time<=clock)pool.push(q.shift().pos);
   if(q.length<5)request();
   const a=q[0],b=q[1],u=Math.max(0,Math.min(1,(clock-a.s.time)/(b.s.time-a.s.time))),v=1-u;
   const x=a.pos,y=b.pos;
   for(let i=0;i<x.length;i++)pos[i]=v*x[i]+u*y[i];
   for(let i=0;i<9;i++)info[i]=a.info[i]*v+b.info[i]*u;
   const A=a.s,B=b.s;
   onScreen={...(u<.5?A:B),time:clock,root:A.root.map((z,k)=>v*z+u*B.root[k])};
   if(A.key===B.key&&B.frame>=A.frame){
    for(const k of ['frame','yaw','mix','progress'])onScreen[k]=v*A[k]+u*B[k]
   }
   paint(dt,b.ms);
   track.paint++;track.elapsed=clock;track.steps=q.length
  }
  requestAnimationFrame(present)
 }
 requestAnimationFrame(present)
}