// One continuously advancing pose clock per active clip. No recorded cloth state.
function player63(p,engine,order=[0,1,3,2,4,5]){
 const ease=x=>(x=Math.max(0,Math.min(1,x)),x*x*x*(10+x*(6*x-15)));
 const clamp=(x,l)=>Math.max(-l,Math.min(l,x)),clips=p.clips,idle=5;
 const opts={enabled:true,wind:true,speed:1,paused:false,follow:true,look:[0,0,0],air:0,auto:false};
 let current=order[0],clock=14,link=null,queued=-1,started=false,time=0,life=0;
 let yaw=0,pitch=0,vx=0,vy=0,ex=0,ey=0,prev=true,breeze=0,speed=1,engaged=false,nodAge=99,lastNod=-9;
 let fix=0,fixAge=2,dx=0,dy=0;
 const limit=k=>clips[k].count-1;
 const wrap=(k,t)=>k===idle?t%clips[k].count:Math.min(t,limit(k));
 function cue(next,length){
  // Match relaxed support poses while the two shoulders keep moving.
  link={key:next,t:0,d:length,start:next===0?51:0};
  queued=-1;
 }
 function play(i){
  opts.paused=false;
  if(!link&&(current===idle||current===0&&(clock<66||clock>=223))){
   if(current===0&&clock<66&&i===0)queued=-1;
   else cue(i,.45);
  }else queued=queued===i?-1:i
 }
 function advance(elapsed){
  // The overlap begins before the outgoing motion ends. No hold on the last pose.
  if(!link){
   const repeating=current===idle&&!opts.auto&&queued<0;
   if(repeating){clock=wrap(current,clock+elapsed*24);return}
   const k=queued>=0?queued:opts.auto?order[(order.indexOf(current)+1)%order.length]:idle;
   const end=current===0?(k===idle?304:226):current===idle?110:limit(current);
   const duration=(current===idle||k===idle?.49:.29);
   const remains=(end-clock)/24-duration;
   if(remains>elapsed){clock+=elapsed*24;return}
   if(remains>0){clock+=remains*24;elapsed-=remains}
   cue(k,duration);
  }
  link.t+=elapsed;
  clock=wrap(current,clock+elapsed*24);
  if(link.t>=link.d){current=link.key;clock=link.start+link.t*24;link=null}
 }
 function attention(dt){
  const hint=opts.look,info=engine.info;
  const facing=1-ease((Math.abs(info[3])-.25)/.62);
  const look=opts.follow?hint[2]*facing:0;
  life+=dt;fixAge+=dt;nodAge+=dt;
  if(look>.65&&!engaged){engaged=true;if(life-lastNod>4&&current===idle){nodAge=0;lastNod=life}}
  if(look<.22)engaged=false;
  // Alternate a brief refixation and steady eye contact, independent of the idle cycle.
  if(fixAge>1.04+.73*(1+Math.sin(fix*17.83))){
   fix++;fixAge=0;dx=.054*Math.sin(19.74*fix);dy=.024*Math.sin(8.432*fix);
  }
  const nod=.045*(ease((nodAge-.28)/.24)-ease((nodAge-.56)/.38));
  const y=clamp(.205*hint[0]-info[5]*.52,.197)*look;
  const pt=clamp(.104*hint[1]-info[3]*.38,.094)*look+nod;
  // The eyes acquire a new target first. Keep head velocity across changes in attention.
  for(let i=0;i<3;i++){
   vx+=(69*(y-yaw)-14.6*vx)*dt/3;vy+=(84*(pt-pitch)-15.4*vy)*dt/3;
   yaw+=vx*dt/3;pitch+=vy*dt/3
  }
  const shift=(1-.71*look)*(1-ease((fixAge-.41)/.26));
  const left=clamp(.42*hint[0]-info[6]*.86,.59)*look+clamp((y-yaw)*1.18,.24)+dx*shift;
  const up=clamp(-.36*hint[1]-info[7]*.82,.55)*look-clamp((pt-pitch)*1.3,.18)+dy*shift;
  ex+=(left-ex)*(1-Math.exp(-24*dt));ey+=(up-ey)*(1-Math.exp(-20*dt));
  engine.orient(yaw,pitch,ex,ey);
 }
 function simulate(dt){
  speed+=(opts.speed-speed)*(1-Math.exp(-7*dt));
  if(!opts.paused)advance(dt*speed);
  const f=clips[current].start+clock;
  if(link)engine.sample(f,clips[link.key].start+link.start+link.t*24,ease(link.t/link.d));
  else engine.sample(f);
  attention(dt);
  time+=dt;breeze+=((opts.wind?.82:0)-breeze)*(1-Math.exp(-4*dt));
  const wind=gust63(time,breeze);wind[0]=clamp(wind[0]+opts.air,4);opts.air*=Math.exp(-4.2*dt);
  const result=engine.step(dt,wind,!started||prev!==opts.enabled,opts.enabled);
  started=true;prev=opts.enabled;return result
 }
 function seek(key,f){current=key;clock=f;link=null;queued=-1;started=false;vx=vy=ex=ey=yaw=pitch=0}
 function state(){return {key:current,frame:clock,progress:clock/limit(current),next:link?link.key:queued,blending:!!link,mix:link?ease(link.t/link.d):0,yaw,time}}
 return {play,opts,simulate,state,seek}
}