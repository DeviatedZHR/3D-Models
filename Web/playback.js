function player63(p,engine,order=[0,1,3,2,4]){
 const smooth=t=>(t=Math.max(0,Math.min(1,t)),t*t*t*(10+t*(6*t-15)));
 const actions=p.clips;
 let current=order[0],clock=0,link=null,queued=-1,started=false,at=0,time=0;
 const opts={enabled:true,wind:true,speed:1,paused:false,follow:true,look:[0,0,0],air:0};
 let yaw=0,pitch=0,vx=0,vy=0,ex=0,ey=0,prev=opts.enabled,breeze=0;
 function cue(next){
  link={from:actions[current].start+clock,to:actions[next].start,t:0,d:.56,key:next};
  queued=-1;
 }
 function play(i){
  opts.paused=false;
  if(!link&&current===0&&(clock<67||clock>226))cue(i);
  else if(!link&&(clock<1||clock>=actions[current].count-2))cue(i);
  else queued=queued===i?-1:i;
 }
 function simulate(dt){
  let elapsed=opts.paused?0:dt*opts.speed;
  let clip=actions[current];
  if(link){
   link.t+=elapsed;
   if(link.t>=link.d){
    current=link.key;at=order.indexOf(current);clock=Math.min(actions[current].count-1,(link.t-link.d)*24);
    clip=actions[current];link=null
   }
  }else{
   clock=Math.min(clock+elapsed*24,clip.count-1);
   if(clock===clip.count-1||(queued>=0&&current===0&&clock>=226))cue(queued>=0?queued:order[(at+1)%order.length])
  }
  if(link)engine.sample(link.from,link.to,smooth(link.t/link.d));else engine.sample(clip.start+clock);
  const hint=opts.look,info=engine.info;
  const look=opts.follow?hint[2]:0;
  const clamp=(x,l)=>Math.max(-l,Math.min(l,x));
  let y=clamp(.223*hint[0]-info[5]*.52,.226)*look,pt=clamp(.124*hint[1]-info[3]*.4,.11)*look;
  for(let i=0;i<3;i++){
   vx+=(110*(y-yaw)-18*vx)*dt/3;vy+=(110*(pt-pitch)-18*vy)*dt/3;
   yaw+=vx*dt/3;pitch+=vy*dt/3
  }
  ex+=(clamp(.52*hint[0]+(y-yaw)*1.4-info[6]*.8,.72)*look-ex)*(1-Math.exp(-26*dt));
  ey+=(clamp(-.48*hint[1]-(pt-pitch)*1.5-info[7]*.8,.61)*look-ey)*(1-Math.exp(-22*dt));
  engine.orient(yaw,pitch,ex,ey);
  time+=dt;breeze+=((opts.wind?.82:0)-breeze)*(1-Math.exp(-4*dt));
  const wind=gust63(time,breeze);wind[0]=clamp(wind[0]+opts.air,4);opts.air*=Math.exp(-4.2*dt);
  let result=engine.step(dt,wind,!started||prev!==opts.enabled,opts.enabled);
  started=true;prev=opts.enabled;return result
 }
 function seek(key,f){current=key;clock=f;at=order.indexOf(key);link=null;queued=-1;started=false}
 function state(){return {key:current,frame:clock,progress:clock/(actions[current].count-1),next:link?link.key:queued,blending:!!link,yaw,time}}
 return {play,opts,simulate,state,seek}
}
