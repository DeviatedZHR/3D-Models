async function encounter(){
const T=THREE,V=T.Vector3,cv=$('#stage'),p=meta,clip=(x,a,b)=>Math.max(a,Math.min(x,b)),smooth=x=>(x=clip(x,0,1),x*x*(3-2*x)),lerp=(x,y,k)=>x+(y-x)*k;
const gl=new T.WebGLRenderer({canvas:cv,preserveDrawingBuffer:location.hash.startsWith('#qa'),alpha:true,antialias:true,powerPreference:'high-performance'});
gl.setClearColor(0,0);gl.debug.onShaderError=(gc,pr,vs,fs)=>{throw Error(gc.getShaderInfoLog(vs)||gc.getShaderInfoLog(fs)||gc.getProgramInfoLog(pr))};
const scene=new T.Scene(),cam=new T.PerspectiveCamera(21,1,.025,34);cam.up.set(0,0,1);
const u={lag:{value:new T.Vector2()},faceBasis:{value:new T.Matrix3()},pivot:{value:new V()},aim:{value:new T.Matrix3()},gaze:{value:new T.Vector2()},key:{value:new V(-.33,-.8,.64)},glow:{value:1}};
const loader=new T.TextureLoader(),textures=Promise.all(Object.entries(texData).map(async ([name,uri])=>{
 let tex=await loader.loadAsync(uri);tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=Math.min(4,gl.capabilities.getMaxAnisotropy());u[name]={value:tex}
}));window.texData=null;
async function read(id){
 const el=document.getElementById(id),b=el.textContent;el.remove();
 const raw=Uint8Array.fromBase64?Uint8Array.fromBase64(b):Uint8Array.from(atob(b),v=>v.charCodeAt(0));
 const a=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 $('progress').value++;return a
}
const buf=await read('mesh'),get=(k,cls=Float32Array)=>new cls(buf,...p.arrays[k]);
const src=get('src',Uint32Array),ix=get('ix',Uint32Array),n=p.n*3,poses=new Int16Array(n*384);
for(const [lo,len] of p.blocks){
 const a=new Uint8Array(await read('b'+lo));if(a.length!==2*len)throw Error('动作数据不完整');
 for(let start=0;start<len;start+=n){
  let j=lo*n+start,x=0,y=0,z=0;
  for(let k=start;k<start+n;k+=3,j+=3){
   let r=a[k]|a[len+k]<<8,t=a[k+1]|a[len+k+1]<<8,w=a[k+2]|a[len+k+2]<<8;
   x+=(r>>>1)^-(r&1);y+=(t>>>1)^-(t&1);z+=(w>>>1)^-(w&1);
   poses[j]=x+(j>=n?poses[j-n]:0);poses[j+1]=y+(j>=n?poses[j+1-n]:0);poses[j+2]=z+(j>=n?poses[j+2-n]:0);
  }
 }
}
await textures;
const g=new T.BufferGeometry(),pos=new Float32Array(n),normal=new Float32Array(n),vert=new Float32Array(src.length*3),norm=new Float32Array(vert.length);
function attr(k,arr,dim,update=false){let a=new T.BufferAttribute(arr,dim);if(update)a.setUsage(T.DynamicDrawUsage);g.setAttribute(k,a)}
attr('position',vert,3,true);attr('normal',norm,3,true);attr('occlusion',get('ao',Uint8Array),1);attr('ink',get('color',Uint8Array),4);attr('coord',get('uv'),4);
for(const [name,k,d] of [['restPos','bind',3],['turn','weight',1],['rightEye','right',3],['upEye','up',3]]){
 const a=get(k),b=new Float32Array(src.length*d);
 for(let i=0;i<src.length;i++)for(let j=0;j<d;j++)b[i*d+j]=a[src[i]*d+j];attr(name,b,d)
}
const orig=new Uint32Array(ix.length);
for(let j=0;j<ix.length;j++)orig[j]=3*src[ix[j]];
g.setIndex(new T.BufferAttribute(ix,1));g.addGroup(0,p.prim,0);g.addGroup(p.prim,ix.length-p.prim,1);
const vertexShader=`
 attribute float turn,occlusion;attribute vec4 ink,coord;attribute vec3 restPos,rightEye,upEye;
 uniform mat3 aim,faceBasis;uniform vec3 pivot;uniform vec2 gaze,lag;
 varying vec3 Pw,Nw,original;varying vec4 tx,tone;varying float occ;
 void main(){
  vec3 q=position+faceBasis*(gaze.x*rightEye+gaze.y*upEye);
  if(ink.x>17.5 && ink.x<19.5){
    float k=1.-smoothstep(1.417,1.545,restPos.z);
    q+=k*k*cross(vec3(lag.y,0.,lag.x),q-pivot);
  }
  if(abs(ink.x-16.)<.5) q+=normalize(q-cameraPosition)*.00022;
  vec3 p=mix(q,aim*(q-pivot)+pivot,turn);
  Nw=mix(normal,aim*normal,turn);Pw=p;original=restPos;
  tx=coord;tone=vec4(ink.x,ink.yzw/255.);occ=occlusion/255.;
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
 }`;
const mat=opts=>new T.ShaderMaterial({uniforms:u,vertexShader,fragmentShader,side:T.DoubleSide,...opts});
const mesh=new T.Mesh(g,[mat({}),mat({transparent:true,depthWrite:false,forceSinglePass:true})]);
mesh.frustumCulled=false;scene.add(mesh);
const ground=new T.Mesh(new T.PlaneGeometry(4,4),new T.ShaderMaterial({
 transparent:true,depthWrite:false,side:T.DoubleSide,
 vertexShader:`varying vec2 q;void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec2 q;
 float foot(float c){vec2 v=(q-vec2(c,-.035))*vec2(18.,7.6);return exp(-dot(v,v));}
 void main(){float r=length(q);float s=.42*foot(.076)+.42*foot(-.076)+.24*exp(-dot(q,q)*19.);
 float rim=.3*exp(-abs(r-.535)*118.)+.21*exp(-abs(r-.574)*156.);
 gl_FragColor=vec4(mix(vec3(.08,.115,.20),vec3(1.,.949,.892),step(s,rim)),max(s,rim));}`
}));ground.position.z=-.0009;ground.renderOrder=-1;scene.add(ground);
const info=new Float32Array(9),rx=new T.Matrix4(),rot=new T.Euler();
function pose(frame,morph=0,other=0){
 const i=Math.floor(frame),t=frame-i,j=(i+1)%384,l=Math.floor(other),f=other-l,m=(l+1)%384;
 for(let a=0;a<9;a++)info[a]=lerp(lerp(p.pose[i][a],p.pose[j][a],t),lerp(p.pose[l][a],p.pose[m][a],f),morph);
 const A=i*n,B=j*n,C=l*n,D=m*n,a=(1-t)*(1-morph)/p.scale,b=t*(1-morph)/p.scale,c=(1-f)*morph/p.scale,d=f*morph/p.scale;
 if(morph>0){for(let r=0;r<n;r++)pos[r]=a*poses[A+r]+b*poses[B+r]+c*poses[C+r]+d*poses[D+r]}
 else{for(let r=0;r<n;r++)pos[r]=a*poses[A+r]+b*poses[B+r]}
 for(let r=2;r<n;r+=3)pos[r]+=p.offset;
 normal.fill(0);
 for(let r=0;r<orig.length;r+=3){
  const i=orig[r],j=orig[r+1],k=orig[r+2],ax=pos[j]-pos[i],ay=pos[j+1]-pos[i+1],az=pos[j+2]-pos[i+2],bx=pos[k]-pos[i],by=pos[k+1]-pos[i+1],bz=pos[k+2]-pos[i+2];
  const x=ay*bz-az*by,y=az*bx-ax*bz,z=ax*by-ay*bx;
  normal[i]+=x;normal[i+1]+=y;normal[i+2]+=z;normal[j]+=x;normal[j+1]+=y;normal[j+2]+=z;normal[k]+=x;normal[k+1]+=y;normal[k+2]+=z
 }
 for(let r=0;r<n;r+=3){
  const x=normal[r],y=normal[r+1],z=normal[r+2],w=1/Math.sqrt(x*x+y*y+z*z+1e-32);normal[r]=x*w;normal[r+1]=y*w;normal[r+2]=z*w
 }
 for(let r=0,k=0;r<src.length;r++,k+=3){
  const i=3*src[r];vert[k]=pos[i];vert[k+1]=pos[i+1];vert[k+2]=pos[i+2];
  norm[k]=normal[i];norm[k+1]=normal[i+1];norm[k+2]=normal[i+2];
 }
 g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true;
}
function resize(){
 let w=innerWidth,h=innerHeight;cam.aspect=w/h;cam.updateProjectionMatrix();gl.setPixelRatio(Math.min(devicePixelRatio,1.8));gl.setSize(w,h,false);
 const sky=$('#dust'),ctx=sky.getContext('2d');sky.width=w*2;sky.height=h*2;ctx.scale(2,2);
 let seed=9832;const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 for(let i=0;i<w*h/4000;i++){
  const x=w*rand(),y=h*rand()**1.3*.8,r=rand();ctx.fillStyle='rgba(249,241,219,'+(.10+r*.46)+')';
  ctx.beginPath();ctx.arc(x,y,.26+r*.88,0,Math.PI*2);ctx.fill();
  if(r>.92){let R=rand()*17+4,gr=ctx.createRadialGradient(x,y,0,x,y,R);gr.addColorStop(0,'#ffedc739');gr.addColorStop(1,'#e4edff00');ctx.fillStyle=gr;ctx.fillRect(x-R,y-R,2*R,2*R)}
  if(r>.975){ctx.beginPath();ctx.moveTo(x,y-6);ctx.lineTo(x+.72,y-.62);ctx.lineTo(x+4,y);ctx.lineTo(x+.72,y+.62);ctx.lineTo(x,y+6);ctx.lineTo(x-.72,y+.62);ctx.lineTo(x-4,y);ctx.lineTo(x-.72,y-.62);ctx.fillStyle='#fff4d6c9';ctx.fill()}
 }
}
addEventListener('resize',()=>{resize();draw(0,performance.now())});resize();
let phi=0,theta=.085,focus=0,zoom=1,orbit=0,elev=.085,close=0,mag=1,follow=true,paused=false,frame=0,playing=true,start=null,drag=null;
let nextWave=false,px=0,py=0,lookAt=-1e5,hx=0,hy=0,ex=0,ey=0,vx=0,vy=0;
const pressed=(id,b)=>$(id).setAttribute('aria-pressed',String(b));
function view(k){close=k;mag=1;elev=k?.036:.085;pressed('#face',!!k);pressed('#full',!k)}
$('#full').onclick=()=>view(0);$('#face').onclick=()=>view(1);
$('#home').onclick=cv.ondblclick=()=>{view(0);orbit=2*Math.PI*Math.round(phi/(2*Math.PI));lookAt=-1e5};
$('#follow').onclick=()=>{follow=!follow;pressed('#follow',follow)};
function pause(b){
 paused=b;$('#pause svg').innerHTML=b?'<path d="m7 4 12 8-12 8Z" fill="currentColor"/>':'<path d="M8 5v14M16 5v14" stroke-width="3.4"/>';
 $('#pause').title=(b?'继续':'暂停')+'（空格）';$('#pause').setAttribute('aria-label',b?'继续':'暂停')
}
$('#pause').onclick=()=>pause(!paused);
function greeting(){
 pause(false);if(start){nextWave=!playing;return}if(frame>=64&&frame<226)return;
 start={frame,to:48,t:0,duration:20};playing=true;lookAt=-1e5
}
$('#hand').onclick=greeting;
addEventListener('keydown',e=>{if(e.code==='Space'&&!e.repeat&&!$('dialog').open){e.preventDefault();pause(!paused)}});
cv.onwheel=e=>{e.preventDefault();mag=clip(mag*Math.exp(clip(e.deltaY,-200,200)*.001),.63,1.38) };
cv.onpointerdown=e=>{if(!drag){drag={x:e.clientX,y:e.clientY,id:e.pointerId,a:orbit,b:elev};cv.setPointerCapture(e.pointerId)}};
cv.onpointermove=e=>{
 if(drag){orbit=drag.a+(drag.x-e.clientX)*.008;elev=clip(drag.b+(e.clientY-drag.y)*.003,.003,.36)}
 else{const top=lerp(.16,.39,focus);px=clip((e.clientX/innerWidth-.5)*2.6,-1,1);py=clip((e.clientY/innerHeight-top)*2.1,-1,1);lookAt=performance.now()}
};
cv.onpointerup=e=>{if(drag&&drag.id===e.pointerId){if(Math.hypot(drag.x-e.clientX,drag.y-e.clientY)<5&&Math.abs(e.clientX-innerWidth*.5)<innerHeight*lerp(.23,.43,focus))greeting();drag=null}};
cv.onpointercancel=()=>drag=null;cv.onpointerleave=()=>{lookAt=-1e5};
function draw(dt,now){
 const smoothDt=1-Math.exp(-10*dt),change=paused?0:dt*24;
 if(start){
  start.t+=change;
  if(start.t>=start.duration){frame=(start.to+start.t)%384;start=null;if(nextWave){nextWave=false;greeting()}}
 }else{
  frame=(frame+change)%384;
  if(frame>=305)playing=false;
  if(frame>=45&&frame<63&&!playing)start={frame,to:292,t:0,duration:19};
 }
 if(start)pose((start.frame+start.t*.46)%384,smooth(start.t/start.duration),start.to+start.t);else pose(frame);
 const busy=Boolean(playing&&(start||frame>=64&&frame<226));
 if($('#hand').disabled!==busy){$('#hand').disabled=busy;$('#hand span').textContent=busy?'招手中':'打招呼'}
 phi=lerp(phi,orbit,smoothDt);theta=lerp(theta,elev,smoothDt);zoom=lerp(zoom,mag,smoothDt);focus=lerp(focus,close,1-Math.exp(-6*dt));
 let att=follow&&!drag?smooth((4700-(now-lookAt))/1100)*smooth((Math.cos(phi)-.52)/.4):0;
 let yaw=clip(Math.sin(phi)*.4+px*.235-info[5]*.60,-.245,.245)*att;
 let pitch=clip(py*.123-info[3]*.45,-.112,.125)*att;
 if(!paused){
  for(let j=0;j<5;j++){
   let step=dt/5;vx+=step*(110*(yaw-hx)-18*vx);vy+=step*(110*(pitch-hy)-18*vy);hx+=vx*step;hy+=vy*step
  }
  const open=(1-info[8])**2;
  ex=lerp(ex,att*clip(.52*px+(yaw-hx)*1.4-info[6]*.8,-.74,.74),1-Math.exp(-26*dt));
  ey=lerp(ey,att*clip(-.48*py-(pitch-hy)*1.5-info[7]*.8,-.63,.63),1-Math.exp(-22*dt));
  u.gaze.value.set(clip(ex*open+info[6],-.89,.89)-info[6],clip(ey*open+info[7],-.66,.66)-info[7]);
  u.lag.value.set(clip(-vx*.031,-.027,.027),clip(-vy*.026,-.021,.021))
 }
 u.faceBasis.value.setFromMatrix4(rx.makeRotationFromEuler(rot.set(info[3],info[4],info[5],'XYZ')));
 u.aim.value.setFromMatrix4(rx.makeRotationFromEuler(rot.set(hy,0,hx,'XYZ')));u.pivot.value.fromArray(info);
 const wave=playing?smooth((frame-67)/36)-smooth((frame-177)/41):0;
 const narrow=clip((.88-cam.aspect)/.49,0,1),margin=clip((760-innerHeight)/350,0,1);
 const span=lerp(Math.max(2.145+.20*narrow+.22*margin,.91/cam.aspect),Math.max(.575+.217*narrow+.21*wave+.09*margin,(.37+.30*wave)/cam.aspect),focus)*zoom;
 const radius=span/(2*Math.tan(cam.fov*Math.PI/360)),center=lerp(.745-.065*narrow-.064*margin,info[2]-.032-.045*wave,focus);
 const x=focus*(info[0]-.099*wave*Math.cos(phi)),y=focus*info[1];
 cam.position.set(x+radius*Math.sin(phi)*Math.cos(theta),y-radius*Math.cos(phi)*Math.cos(theta),center+radius*Math.sin(theta));
 cam.lookAt(x,y,center);gl.render(scene,cam);
}
draw(0,performance.now());$('#loading').hidden=true;$('#dock').hidden=$('#msg').hidden=false;
let time=performance.now();
function loop(now){
 let dt=Math.min(.1,Math.max(0,(now-time)/1000));time=now;
 if(!document.hidden&&!$('dialog').open&&(!paused||Math.abs(orbit-phi)+Math.abs(elev-theta)+Math.abs(zoom-mag)+Math.abs(focus-close)>.0001))draw(dt,now);
 requestAnimationFrame(loop)
}
if(location.hash==='#qa-events'){
 let checks={};
 function test(k,c){if(!c)throw Error('check '+k);checks[k]=true}
 frame=378;playing=false;draw(.07,100);
 $('#pause').click();let f0=frame;draw(.05,150);test('pause',frame===f0);$('#pause').click();
 $('#face').click();draw(.08,230);test('near',focus>0);
 $('#follow').click();test('disable',!follow);$('#follow').click();
 cv.dispatchEvent(new PointerEvent('pointermove',{clientX:.91*innerWidth,clientY:.59*innerHeight}));
 for(let i=0;i<4;i++)draw(.07,performance.now());
 test('turn',hx>.04&&u.gaze.value.x>.03);test('wrap',frame>=0&&frame<16);
 cv.dispatchEvent(new WheelEvent('wheel',{deltaY:-150}));test('zoom',mag<1);
 $('#home').click();test('reset',mag===1&&close===0);
 frame=44;playing=false;draw(.06,performance.now());test('idle',start&&start.to===292);
 $('#hand').click();test('queued',nextWave);
 for(let i=0;i<18;i++)draw(.1,performance.now());
 test('wave',playing&&frame>65&&frame<80&&!start&&$('#hand').disabled);
 frame=124;orbit=phi=.67;focus=close=0;theta=elev=.085;draw(.01,performance.now());
 test('webgl',gl.getContext().getError()===0&&gl.info.render.triangles===188476&&pos.every(Number.isFinite));
 console.log('EVENTS62',JSON.stringify(checks));
}else if(location.hash.startsWith('#qa')){
 const [_,ff,v,a]=location.hash.slice(1).split('-');frame=Number(ff);focus=Number(v);view(focus);theta=elev;orbit=phi=Number(a||0);draw(0,performance.now());console.log('QA62',JSON.stringify({p:Array.from(pos.slice(0,3)),cp:cam.position.toArray(),pp:cam.projectionMatrix.elements.slice(0,6),info:Array.from(info),draw:gl.info.render,err:gl.getContext().getError()}));
}else requestAnimationFrame(loop)
}
encounter().catch(fail);
