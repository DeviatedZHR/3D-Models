'use strict';
const icons={
 help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 4 2.83q-1 .4-1 2.17 M12 17h.01',
 full:'M3 9V4h5 M16 4h5v5 M21 15v5h-5 M8 20H3v-5',
 hide:'M2 12Q12 -3 22 12Q12 27 2 12 M15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
 person:'M14.5 4a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0M6 14l2-5h8l2 5M10 10l-1 12M14 10l1 12',half:'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-2a8 6 0 0 1 16 0v2Z',
 face:'M3 8V3h5 M16 3h5v5 M3 16v5h5 M16 21h5v-5 M9 10v1 M15 10v1 M9 15q3 3 6 0',
 spin:'M9 7C-1 8-1 16 11 17C24 18 26 7 14 7 M7 14l4 3-4 3 M12 4v9',
 spark:'M12 2Q13 11 22 12Q13 13 12 22Q11 13 2 12Q11 11 12 2 M19 2v5M16.5 4.5h5',
 wave:'M6 13 3 9q-2 0-1 3l5 7c4 5 12 2 12-4V7q-1-2-3 0v4-7q-2-2-3 0v6-8q-2-1-3 0v8L8 5Q6 3 6 6L7 12M21 3l1 4',
 rise:'M14.5 7a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0 M8 21v-9L2 4 M16 21v-9l6-8M8 12h8',
 step:'M16 4a2 2 0 1 1-4 0 2 2 0 1 1 4 0M4 12l4-4h5l4 4h4M13 8l-3 6 5 3 2 5M10 14l-2 5-5 2',
 sit:'M11 4a2 2 0 1 1-4 0 2 2 0 1 1 4 0 M9 8l-1 6h8l3 7 M3 10v7h10 M5 17v5 M12 17v5',
 reset:'M3 4v6h6 M4 9a9 9 0 1 1 0 7',motion:'M5 3l15 9-15 9Z',play:'M6 4l13 8-13 8Z',pause:'M8 5v14M16 5v14',
 prev:'M6 5v14M19 5 9 12l10 7Z',next:'M18 5v14M5 5l10 7-10 7Z',loop:'M18 2l3 4-3 4M21 6H7Q3 6 3 11M6 22l-3-4 3-4M3 18h14q4 0 4-5',
 mouse:'M5 9a7 7 0 0 1 14 0v6a7 7 0 0 1-14 0Z M12 6v4',close:'M6 6l12 12M6 18 18 6',bow:'M17 11a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M3 19l3-10 7 10 M10 4q8-3 11 4 M18 7l3 1 1-4',
 cross:'M3 7l8 6 9-7 M4 12l6 5 10-6',level:'M15 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0 M2 11h20 M9 21v-9M15 21v-9'
};
const icon=k=>'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="'+icons[k]+'"/></svg>';
all('[data-i]').forEach(b=>b.insertAdjacentHTML('afterbegin',icon(b.dataset.i)));
const clips=[
 ['挥手',73,109,'wave'],['双臂上举',1,37,'rise'],['平举回落',37,73,'level'],['屈肘交臂',110,130,'cross'],['向前迈步',130,140,'step'],['坐下起身',140,171,'sit'],
 ['平举',1,13],['斜上举',13,25],['过头举',25,37],['单臂抬起',73,85],['坐下',140,160],['起身',160,171],['连续演示',0,171,'motion']
];
const moods=['自然','微笑','开心','好奇','专注','惊讶','眨眼','单眼眨'];
const options={'视线跟随':'gaze','自然眨眼':'blink','呼吸与微动':'idle','模拟说话':'talk','仅看定档姿态':'raw'};
const settings={gaze:true,blink:true,idle:true,talk:false,raw:false};
const buttons=(arr,attr)=>arr.map((name,i)=>'<button data-'+attr+'="'+i+'">'+name+'</button>').join('');
el('#list').innerHTML='<div class="label">定档动作</div><div class="grid">'+clips.map(([name,a,b,k],i)=>(i===6?'</div><div class="label">分段查看</div><div class="grid">':'')+'<button disabled data-clip="'+i+'" title="F'+a+' – F'+b+'" class="'+(i===12?'span':'')+'">'+(k?icon(k):'')+name+'</button>').join('')+'</div><div class="label">互动动作</div><div class="grid"><button id="bow">'+icon('bow')+'行礼</button><button id="pat">'+icon('spark')+'摸头</button></div>';
el('#moods .grid').innerHTML=buttons(moods,'mood');
el('#switches').innerHTML=Object.entries(options).map(([name,opt])=>'<button class="switch '+(settings[opt]?'on':'')+'" data-opt="'+opt+'">'+name+'<i></i></button>').join('');
el('#views').innerHTML=buttons(['正面','右侧','背面','左侧','俯视','仰视'],'angle');
const setOn=(attr,i)=>all('[data-'+attr+']').forEach(b=>{const on=+b.dataset[attr]===i;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))});
const bind=(attr,fn)=>all('[data-'+attr+']').forEach(b=>b.onclick=()=>fn(+b.dataset[attr],b));
const on=(name,fn)=>el('#'+name).onclick=fn;
const D=document.body,small=()=>matchMedia('(max-width:850px),(max-height:560px)').matches;
let msgTimer,failed=false;
function toast(msg){el('#toast').textContent=msg;el('#toast').classList.add('show');clearTimeout(msgTimer);msgTimer=setTimeout(()=>el('#toast').classList.remove('show'),1650)}
function fail(e){failed=true;console.error(e);el('#loader').removeAttribute('aria-hidden');el('#loader').style.opacity='1';el('#loading').textContent='预览载入失败，请用新版 Edge 或 Chrome 打开，并开启图形加速。\\n'+(e.message||e)}
let bg=0,shot=1,spin=false,ready=false,time=0,then=0,mood=0,playing=false,ci=-1,frame=171,loop=false,transition=0,waitLoop=0,autoShot=false,prevShot=1;
const PI=Math.PI,TAU=2*PI,T=THREE,V=(...p)=>new T.Vector3(...p);
const cam={yaw:0,pitch:.047,x:0,y:0,z:1.26,span:.99},want={...cam};
const center=()=>small()||D.classList.contains('clean')?innerWidth/2:innerWidth/2-88;
function sky(){
 const w=innerWidth,h=innerHeight,c=el('#sky'),r=Math.min(devicePixelRatio,2);c.width=w*r;c.height=h*r;
 const g=c.getContext('2d');g.scale(r,r);
 const x=center(),y=h*.52;
 const p=g.createRadialGradient(x,y,8,x,y,Math.max(w*.72,h*.84));
 let colors=[['#536fa3','#263b64','#101a35','#0b1229'],['#9bb5ce','#627e9f','#3b536e','#1b2c48'],['#f0f1f3','#dadee4','#c2cbd6','#a9b4c3'],['#30394d','#171d2d','#0d111e','#080a10']][bg];
 colors.forEach((v,i)=>p.addColorStop([0,.43,.82,1][i],v));g.fillStyle=p;g.fillRect(0,0,w,h);
 if(bg!==0)return;
 let seed=47;const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 g.save();g.translate(x,y);g.strokeStyle='#d3e7ff32';
 const rad=Math.min(w*.48,h*.447);
 const path=(a,b,k)=>{g.beginPath();g.arc(0,0,rad*k,a,b);g.stroke()};
 path(0,TAU,1);path(-2.7,-.01,1.023);path(.32,2.45,1.023);
 g.lineWidth=.7;
 for(let i=0;i<240;i++){g.rotate(TAU/240);g.beginPath();g.moveTo(0,rad*.988);g.lineTo(0,rad*(i%10===0?.937:i%5===0?.961:.977));g.stroke()}
 g.rotate(-.37);[.95,1.03].forEach(k=>{g.beginPath();g.ellipse(0,0,rad*2.55,rad*.45*k,0,0,TAU);g.stroke()});
 g.restore();
 for(let i=0;i<w*h/3600;i++){
  const xx=rand()*w,yy=rand()*h,sz=rand(),s=sz>.946?3+rand()*5:.35+sz*1.1;
  g.fillStyle='rgba(222,240,255,'+(.12+.66*rand())+')';
  g.beginPath();if(s>2){g.moveTo(xx-s*.8,yy);for(let j=0;j<4;j++){let a=(j+1)*PI/2;g.quadraticCurveTo(xx,yy,xx-s*.8*Math.cos(a),yy-s*Math.sin(a))}}else g.arc(xx,yy,s,0,TAU);g.fill()
 }
}
function resize(){
 sky();if(!actor?.gl)return;
 actor.gl.setPixelRatio(Math.min(2,devicePixelRatio,Math.sqrt(3300000/(innerWidth*innerHeight))));actor.gl.setSize(innerWidth,innerHeight,false);
}
function setShot(k,manual=true){
 if(manual)autoShot=false;shot=k;setOn('shot',k);
 const mobile=small()&&innerHeight>innerWidth;
 const z=[.846,1.268,1.521][k],width=[2.01,.991,.422][k];
 const arms=k===0&&[1,2,6,7,8,12].includes(ci);
 Object.assign(want,{x:0,y:k===2?-.019:0,z:arms?.94:z,span:Math.max(width*(mobile?1.14:1),k===0&&ci>=0?(arms?1.94:1.81)/(1-Math.min(.29,132/innerHeight)):0),pitch:[.04,.052,.015][k]});
}
function orbit(on){spin=on;el('#orbit').classList.toggle('on',spin)}
function angle(i){orbit(false);let target=[0,PI/2,PI,-PI/2][i]||0;want.yaw+=Math.atan2(Math.sin(target-want.yaw),Math.cos(target-want.yaw));want.pitch=i===4?1.42:i===5?-1.42:shot===2?.012:.035}
function reset(){setShot(1);angle(0)}
function inspectNeck(side){
 orbit(false);setShot(2);want.span=small()?.33:.296;want.y=.001;want.z=1.427;
 const a=side*75*PI/180;want.yaw+=Math.atan2(Math.sin(a-want.yaw),Math.cos(a-want.yaw));want.pitch=side?-.175:-.055;
 if(small())toggleMenu(false)
}
function updateCamera(dt){
 if(spin)want.yaw+=dt*.36;
 for(const k in want)cam[k]=mix(cam[k],want[k],1-Math.exp(-dt*(k==='yaw'||k==='pitch'?12:10)));
 const c=actor.cam;
 const room=shot===0&&!D.classList.contains('clean')?Math.min(.19,(ci<0?46:small()?75:94)/innerHeight):0;
 cam.lift=mix(cam.lift||0,room*.455,1-Math.exp(-dt*10));
 const dist=cam.span/(2*Math.tan(c.fov*PI/360)),d=dist*Math.cos(cam.pitch);
 const follow=clamp((1.6-cam.span)/.8,0,1),p=actor.u.pivot.value;
 const cx=cam.x+follow*p.x,cy=cam.y+follow*(p.y-profile.rest[1]),cz=cam.z+follow*(p.z-profile.rest[2]);
 c.position.set(cx+Math.sin(cam.yaw)*d,cy-Math.cos(cam.yaw)*d,cz+dist*Math.sin(cam.pitch));c.lookAt(cx,cy,cz);
 c.near=clamp(dist*.24,.025,.65);c.far=dist+4;c.setViewOffset(innerWidth,innerHeight,innerWidth/2-center(),cam.lift*innerHeight,innerWidth,innerHeight);c.updateMatrixWorld();
 el('.pointer svg').style.transform='rotate('+(-cam.yaw)+'rad)';
 let facing=cam.pitch>1.12?4:cam.pitch< -1.12?5:((Math.round(cam.yaw*2/PI)%4)+4)%4;
 if(facing!==updateCamera.last){setOn('angle',facing);updateCamera.last=facing}
}
function project(v){
 const q=v.clone().project(actor.cam);return {x:(q.x+1)*innerWidth/2,y:(1-q.y)*innerHeight/2}
}
function headPoint(z=1.522,x=0,y=-.06){
 let p=V(x,y,z).applyMatrix4(actor.head.mesh.matrix),pivot=actor.u.pivot.value;
 p.sub(pivot).applyMatrix3(actor.u.aim.value).add(pivot);
 p.z+=actor.u.breath.value*.0036;p.y-=actor.u.breath.value*.002;
 const bend=pivot.z-.56;p.z-=bend;p.applyAxisAngle(V(1,0,0),actor.u.lean.value);p.z+=bend;return project(p)
}
function changePlay(b){playing=b;el('#play').innerHTML=icon(b?'pause':'play')}
function title(){
 let tag=ci<0?'自由互动':clips[ci][0];
 el('#state').textContent=tag;el('#frame').textContent='F'+String(Math.round(frame)).padStart(3,'0');
 el('#player').hidden=ci<0;el('#guide').hidden=ci>=0;
 if(ci>=0){let [name,a,b]=clips[ci];el('#clipname').textContent=name;let s=el('#seek');s.min=a;s.max=b;s.value=Math.round(frame);el('#clock').textContent=el('#frame').textContent+' / '+String(b).padStart(3,'0')}
}
function cue(i){
 if(!ready)return toast('正在解压动作数据');
 if(i>=0&&!actor.data)return toast('动作载入中');
 const jump=Math.abs(frame-(i<0?171:clips[i][1]));
 if((frame>=118||(i>=0&&clips[i][1]>=118))&&jump>10){
  actor.snap=null;transition=0;actor.pose(i<0?171:clips[i][1]);
 }else{actor.capture();transition=.24;}waitLoop=0;ci=i;frame=i<0?171:clips[i][1];changePlay(i>=0);setOn('clip',i);title();
 if(i<0){
  if(autoShot)setShot(prevShot);autoShot=false;
 }else{
  if(!autoShot){prevShot=shot;autoShot=true}
  const full=[1,2,4,5,6,7,8,10,11,12].includes(i);
  setShot(full?0:1,false);
  if(i===0){want.span=Math.max(1.17,want.span);want.z=1.248}
  if(small()&&innerHeight>innerWidth&&i===0)want.span=Math.max(want.span,1.23*innerHeight/innerWidth);
  const usable=small()?innerWidth:Math.min(innerWidth-450,innerWidth*.65);
  if(!small()&&i===0)want.span=Math.max(want.span,1.48*innerHeight/usable);
  if(full&&[1,2,6,7,8,12].includes(i)){want.z=.94;want.span=Math.max(want.span,1.58*innerHeight/usable,1.94/(1-Math.min(.29,132/innerHeight)))}
  else if(full)want.span=Math.max(want.span,1.81/(1-Math.min(.28,118/innerHeight)));
 }
 if(small())toggleMenu(false)
}
function skip(f){
 if(ci<0)return;
 transition=0;frame=clamp(f,clips[ci][1],clips[ci][2]);changePlay(false);actor.pose(frame);title()
}
function togglePlay(){
 if(ci<0){cue(12);return}
 if(!playing&&frame>=clips[ci][2])return cue(ci);
 changePlay(!playing)
}
function animateClip(dt){
 if(transition>0){transition=Math.max(transition-dt,0);actor.pose(frame,ease(1-transition/.24));return}
 if(!playing||ci<0)return;
 const end=clips[ci][2];
 if(frame>=end){
  if(!loop){changePlay(false);return}
  waitLoop+=dt;if(waitLoop>.36)cue(ci);return
 }
 frame=Math.min(end,frame+dt*24*Number(el('#speed').value));actor.pose(frame);title();
}

const gaze={x:0,y:0,at:-6},eyes={x:0,y:0,yaw:0,pitch:0,roll:0,smile:.11,joy:0,doubt:0,focus:0,wow:0,talk:0};
let blinkStart=-1,nextBlink=2.85,dbl=false,reaction='',started=-10,sign=1;
function react(kind,s=1){
 if(!ready)return;
 if(settings.raw){toast('请先关闭「仅看定档姿态」');return}
 if(kind==='bow'&&ci!==-1)cue(-1);
 reaction=kind;started=time;sign=s;
 if(kind==='pat'||kind==='bow'||kind==='ear')blinkStart=time+.07;
 if(small())toggleMenu(false)
}
function emote(i){if(settings.raw&&i){toast('请先关闭「仅看定档姿态」');return}if(i===6||i===7){react(i===6?'close':'wink');return}mood=i;setOn('mood',i);if(small())toggleMenu(false)}
const pulse=(t,u,v,d)=>ease(t/u)*(1-ease((t-u-v)/d));
function face(dt){
 if(settings.raw){
  actor.u.aim.value.identity();actor.u.breath.value=0;actor.u.lean.value=0;
  if(!face.wasRaw){actor.head.work.set(actor.head.x);actor.head.update();face.wasRaw=true}
  return;
 }
 face.wasRaw=false;
 const e=eyes,t=time,age=t-started;
 const active=settings.gaze&&t-gaze.at<3.3&&Math.cos(cam.yaw)>.03&&Math.abs(cam.pitch)<1.14;
 const o=headPoint(),s=Math.max(105,Math.min(innerWidth*.34,innerHeight*.52)),idle=settings.idle?1:0;
 const rx=active?Math.tanh((gaze.x-o.x)/s):idle*.11*Math.sin(t*1.04),ry=active?Math.tanh((o.y-gaze.y)/s):idle*.042*Math.sin(t*.82);
 const r=reaction,bow=r==='bow'?pulse(age,.66,.19,.84):0,pat=r==='pat'?pulse(age,.28,.46,.48):0;
 const touch=pulse(age,.22,.23,.58),ear=r==='ear'?touch:0,cheek=r==='cheek'?touch:0,collar=r==='collar'?touch:0,shoulder=r==='shoulder'?touch:0;
 const curiosity=+(mood===3),joy=+(mood===2);
 const damp=(key,to,rate=7)=>e[key]=mix(e[key],to,1-Math.exp(-dt*rate));
 damp('yaw',rx*.18+idle*.018*Math.sin(t*.71)+sign*(.10*cheek+.12*shoulder-.11*ear),4.8);
 damp('pitch',-ry*.089+.085*pat+.082*bow+.134*collar+.009*idle*Math.sin(t*1.28),5);
 damp('roll',-.082*curiosity+sign*(ear*.115+.083*pat-.062*cheek)-rx*.025+idle*.017*Math.sin(.99*t),4.3);
 damp('x',rx*.92-e.yaw*2.18+sign*.22*ear,14);damp('y',ry*.68+e.pitch*1.45-.46*collar,13);
 damp('joy',Math.min(1,joy+.85*pat+.52*cheek),8);damp('smile',Math.min(1,[.085,.81,.91,.16,.0,.08][mood]+.62*pat+.42*cheek+.25*bow+(ci===0?.46:0)));
 damp('focus',+(mood===4));damp('wow',Math.min(1,+(mood===5)+ear*.85));damp('doubt',Math.min(1,curiosity+.52*collar+.45*shoulder));
 if(t>nextBlink){
  blinkStart=t;
  if(!dbl&&Math.random()<.13){dbl=true;nextBlink=t+.32}
  else {dbl=false;nextBlink=t+2.9+Math.random()*3.7}
 }
 let lid=settings.blink?pulse(t-blinkStart,.092,.032,.149):0;
 if(r==='close')lid=Math.max(lid,pulse(age,.118,.29,.206));
 lid=Math.max(lid,pat*.99,bow*.89);
 const wink=r==='wink'?pulse(age,.122,.29,.256):r==='ear'?pulse(age,.103,.11,.224):0;
 e.eyes=[Math.max(lid,sign>0?wink:0),Math.max(lid,sign<0?wink:0)];
 const talk=damp('talk',+settings.talk),w=.51+.45*Math.sin(t*16+.73*Math.sin(3*t));
 e.aa=talk*w*(.43+.25*Math.cos(8*t));e.ee=talk*(1-w)*.32;e.oh=talk*w*(.23-.23*Math.cos(8*t));
 actor.u.aim.value.setFromMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(clamp(e.pitch,-.103,.103),clamp(e.roll,-.108,.108),clamp(e.yaw,-.22,.22),'ZXY')));
 actor.u.breath.value=idle*(.75*Math.sin(t*1.78)+.25*Math.sin(t*2.16));
 actor.u.lean.value=.33*bow+.003*idle*Math.sin(t*1.55);
 actor.expression(e)
}
const pointers=new Map();let drag,gesture,mode;
function touch(x,y){
 const o=headPoint(),u=innerHeight/cam.span;
 let dx=(x-o.x)/u,dy=(y-o.y)/u;
 const s=Math.sign(dx)||1;
 if(Math.abs(dx)<.16&&dy>-.185&&dy<.095){
  if(dy<-.043)react('pat',s);
  else if(Math.abs(dx)>.076)react('ear',s);
  else react('cheek',s);
 }else if(Math.abs(dx)<.27&&dy<.39&&dy>.073)react(Math.abs(dx)<.098?'collar':'shoulder',s);
}
function interact(){
 const c=el('#stage'),mouse=p=>{gaze.at=time;gaze.x=p.clientX;gaze.y=p.clientY};
 const group=()=>{let [a,b]=pointers.values();return b?[(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])]:[...a,0]};
 const pan=(dx,dy)=>{
  const m=actor.cam.matrixWorld.elements,k=want.span/innerHeight;
  want.x+=(-m[0]*dx+m[4]*dy)*k;want.y+=(-m[1]*dx+m[5]*dy)*k;want.z+=(-m[2]*dx+m[6]*dy)*k;
 };
 c.oncontextmenu=e=>e.preventDefault();
 c.onpointerdown=e=>{
  if(!ready)return;if(D.classList.contains('open')){toggleMenu(false);return}
  c.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);drag=group();gesture=pointers.size>1;mode=e.button===2||e.shiftKey;orbit(false);mouse(e)
 };
 c.onpointermove=e=>{
  if(!ready)return;
  if(!pointers.has(e.pointerId)){if(e.pointerType==='mouse')mouse(e);return}
  pointers.set(e.pointerId,[e.clientX,e.clientY]);const pos=group(),dx=pos[0]-drag[0],dy=pos[1]-drag[1];
  if(!gesture&&Math.hypot(dx,dy)<4)return;
  gesture=true;gaze.at=-10;
  if(pointers.size>=2){
   pan(dx,dy);want.span=clamp(want.span*drag[2]/Math.max(1,pos[2]),.13,4)
  }else if(mode||e.shiftKey)pan(dx,dy);
  else{want.yaw-=dx*.008;want.pitch=clamp(want.pitch+dy*.006,-1.554,1.554)}
  drag=pos
 };
 c.onpointerup=c.onpointercancel=e=>{
  if(!pointers.has(e.pointerId))return;
  pointers.delete(e.pointerId);
  if(!gesture&&e.type==='pointerup'&&!mode)touch(e.clientX,e.clientY);
  if(pointers.size)drag=group()
 };
 c.addEventListener('wheel',e=>{
  e.preventDefault();let old=want.span;want.span=clamp(want.span*Math.exp(clamp(e.deltaY*.001,-.35,.35)),.13,4);
  const gain=(old-want.span)/want.span;pan((center()-e.clientX)*gain,(innerHeight/2-e.clientY)*gain)
 },{passive:false});
}
function toggleMenu(b){D.classList.toggle('open',b);el('#mobile').innerHTML=b?icon('close')+'收起':icon('motion')+'动作库'}
function light(){
 if(!actor?.u)return;
 const a=el('#direction').value*PI/180;
 actor.u.key.value.set(Math.sin(a),-Math.cos(a),.72);actor.u.glow.value=el('#light').value/100;
}
function ui(){
 bind('shot',i=>setShot(i));bind('angle',i=>{angle(i);if(small())toggleMenu(false)});
 bind('tab',i=>{setOn('tab',i);all('.pane').forEach((p,k)=>p.hidden=i!==k)});
 bind('clip',cue);bind('mood',emote);setOn('mood',0);bind('bg',i=>{bg=i;setOn('bg',i);D.classList.toggle('light',bg===2);sky()});
 all('[data-opt]').forEach(b=>b.onclick=()=>{let key=b.dataset.opt;b.classList.toggle('on',settings[key]=!settings[key]);if(key==='raw'){reaction='';toast(settings.raw?'已暂停网页表情和微动':'已恢复面部互动')}});
 on('mobile',()=>toggleMenu(!D.classList.contains('open')));
 on('help',()=>el('dialog').showModal());on('full',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('当前浏览器不支持全屏')}});
 on('hide',()=>{D.classList.toggle('clean');toggleMenu(false);sky()});
 on('home',()=>{settings.raw=false;el('[data-opt="raw"]').classList.remove('on');emote(0);settings.talk=false;el('[data-opt="talk"]').classList.remove('on');reaction='';cue(-1)});
 on('reset',reset);on('orbit',()=>orbit(!spin));on('bow',()=>react('bow'));on('pat',()=>react('pat'));
 on('frontNeck',()=>inspectNeck(0));on('sideNeck',()=>inspectNeck(1));on('restore',()=>{reset();el('#light').value=100;el('#direction').value=-27;light()});el('#light').oninput=el('#direction').oninput=light;
 on('play',togglePlay);on('prev',()=>skip(Math.round(frame)-1));on('next',()=>skip(Math.round(frame)+1));on('loop',()=>{loop=!loop;el('#loop').classList.toggle('on',loop)});
 el('#seek').oninput=e=>skip(+e.target.value);
 addEventListener('keydown',e=>{
  if(!ready||e.metaKey||e.ctrlKey||e.altKey||el('dialog').open)return;
  const k=e.key.toLowerCase();
  if(e.target.matches('select')&&['arrowdown','arrowup',' '].includes(k))return;
  const acts={' ':togglePlay,'escape':()=>el('#home').click(),arrowleft:()=>skip(Math.round(frame)-1),arrowright:()=>skip(Math.round(frame)+1),a:()=>orbit(!spin),h:()=>el('#hide').click(),w:()=>cue(0),b:()=>react('bow'),r:reset,1:()=>setShot(0),2:()=>setShot(1),3:()=>setShot(2)};
  if(acts[k]){e.preventDefault();acts[k]()}
 });
 interact();addEventListener('resize',resize);resize();setShot(1);Object.assign(cam,want);title()
}
function tick(now){
 if(failed)return;
 const dt=then?Math.min((now-then)*.001,.12):.016;then=now;time+=dt;
 animateClip(dt);updateCamera(dt);face(dt);actor.gl.render(actor.scene,actor.cam);
 requestAnimationFrame(tick)
}
async function main(){
 ui();await Promise.all([script('body'),script('silk')]);
 el('#loading').textContent='正在准备材质与表情…';
 actor=new Model();await actor.init();resize();light();ready=true;
 tick(performance.now());if(failed)return;
 el('#loader').style.opacity=0;el('#loader').setAttribute('aria-hidden','true');
 await actor.motions();all('[data-clip]').forEach(b=>b.disabled=false);
}
main().catch(fail);
