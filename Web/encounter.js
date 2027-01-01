async function encounter(){
let src71=document.currentScript.textContent;
const source71=src71.slice(src71.indexOf('/*worker71:start*/'),src71.indexOf('/*worker71:end*/'));src71=null;
const T=THREE,V=T.Vector3,cv=$('#stage'),p=meta,clip=(x,a,b)=>Math.max(a,Math.min(x,b)),smooth=x=>(x=clip(x,0,1),x*x*(3-2*x)),lerp=(x,y,k)=>x+(y-x)*k;
const gl=new T.WebGLRenderer({canvas:cv,preserveDrawingBuffer:location.hash.startsWith('#qa')||location.hash==='#film',alpha:true,antialias:true,powerPreference:'high-performance'});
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
$('progress').max=meta.blocks.length+1;
const buf=await read('mesh'),n=p.n*3,poses=new Int16Array(n*p.pose.length);
for(const clip of p.clips)for(const [lo,len] of clip.blocks){
 const a=new Uint8Array(await read('b'+lo));if(a.length!==2*len)throw Error('动作数据不完整');
 unpack63(poses,lo,n,a,lo!==clip.start);
}
const engine=makeState63(meta,buf,poses),play=player63(meta,engine),opt=play.opts;
const {pos,info,src,ix,get,tri}=engine;
await textures;
const g=new T.BufferGeometry(),normal=new Float32Array(n),vert=new Float32Array(src.length*3),norm=new Float32Array(vert.length);
function attr(k,arr,dim,update=false){let a=new T.BufferAttribute(arr,dim);if(update)a.setUsage(T.DynamicDrawUsage);g.setAttribute(k,a)}
attr('position',vert,3,true);attr('normal',norm,3,true);attr('occlusion',get('ao',Uint8Array),1);attr('ink',get('color',Uint8Array),4);attr('coord',get('uv'),4);
const bind=get('bind'),orig=new Uint32Array(ix.length);
let bindUV=new Float32Array(src.length*3);
for(let i=0;i<src.length;i++)for(let j=0;j<3;j++)bindUV[i*3+j]=bind[src[i]*3+j];
attr('restPos',bindUV,3);
for(let j=0;j<ix.length;j++)orig[j]=3*src[ix[j]];
g.setIndex(new T.BufferAttribute(ix,1));g.addGroup(0,p.prim,0);g.addGroup(p.prim,ix.length-p.prim,1);
const vertexShader=`
 attribute float occlusion;attribute vec4 ink,coord;attribute vec3 restPos;
 varying vec3 Pw,Nw,original;varying vec4 tx,tone;varying float occ;
 void main(){
  vec3 p=position;
  if(abs(ink.x-16.)<.5)p+=normalize(p-cameraPosition)*.00022;
  Nw=normal;Pw=p;original=restPos;
  tx=coord;tone=vec4(ink.x,ink.yzw/255.);occ=occlusion/255.;
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
 }`;
// Single opaque pass in character coordinates. A narrow, soft penumbra anchors the
// hair, scarf, bodice and skirt to the actual posed mesh, including during turns.
const atlas67=gl.capabilities.maxTextureSize>=2048?2048:1024;
const map67=new T.WebGLRenderTarget(atlas67,atlas67,{minFilter:T.NearestFilter,magFilter:T.NearestFilter,generateMipmaps:false});
map67.depthTexture=new T.DepthTexture(atlas67,atlas67,T.UnsignedIntType);
const sun67=new T.OrthographicCamera(-.968,.968,.968,-.968,.1,4.25);
sun67.position.set(-.76,-1.63,2.16);sun67.up.set(0,0,1);sun67.lookAt(0,0,.84);sun67.updateMatrixWorld();
const lightM67=new T.Matrix4().multiplyMatrices(sun67.projectionMatrix,sun67.matrixWorldInverse);
u.shadeMap67={value:map67.depthTexture};u.lightM67={value:lightM67};u.step67={value:1/atlas67};
const pass67=new T.Scene();
const depth67=new T.MeshBasicMaterial({colorWrite:false,side:T.DoubleSide});
const caster67=new T.Mesh(g,[depth67]);caster67.frustumCulled=false;pass67.add(caster67);
function relight67(){
 const previous=gl.getRenderTarget();
 gl.setRenderTarget(map67);gl.render(pass67,sun67);gl.setRenderTarget(previous);
}

const mat=opts=>new T.ShaderMaterial({uniforms:u,vertexShader,fragmentShader,side:T.DoubleSide,...opts});
const mesh=new T.Mesh(g,[mat({}),mat({transparent:true,depthWrite:false,forceSinglePass:true})]);
mesh.frustumCulled=false;scene.add(mesh);
const stage=stage65(T,scene,play,engine,p);
function upload(){
 stage.update();normal.fill(0);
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
 g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true;relight67();
}
function resize(){
 let w=innerWidth,h=innerHeight;if(location.hash==='#film'){w=800;h=1000}cam.aspect=w/h;cam.updateProjectionMatrix();gl.setPixelRatio(location.hash==='#film'?1:Math.min(devicePixelRatio,1.6));gl.setSize(w,h,false);
 const sky=$('#dust'),ctx=sky.getContext('2d');sky.width=w*2;sky.height=h*2;ctx.scale(2,2);
 let seed=9832;const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
 for(let i=0;i<w*h/4000;i++){
  const x=w*rand(),y=h*rand()**1.3*.8,r=rand();ctx.fillStyle='rgba(249,241,219,'+(.10+r*.46)+')';
  ctx.beginPath();ctx.arc(x,y,.26+r*.88,0,Math.PI*2);ctx.fill();
  if(r>.92){let R=rand()*17+4,gr=ctx.createRadialGradient(x,y,0,x,y,R);gr.addColorStop(0,'#ffedc739');gr.addColorStop(1,'#e4edff00');ctx.fillStyle=gr;ctx.fillRect(x-R,y-R,2*R,2*R)}
  if(r>.975){ctx.beginPath();ctx.moveTo(x,y-6);ctx.lineTo(x+.72,y-.62);ctx.lineTo(x+4,y);ctx.lineTo(x+.72,y+.62);ctx.lineTo(x,y+6);ctx.lineTo(x-.72,y+.62);ctx.lineTo(x-4,y);ctx.lineTo(x-.72,y-.62);ctx.fillStyle='#fff4d6c9';ctx.fill()}
 }
}
resize();addEventListener('resize',()=>{resize();paint(0)});
let phi=0,theta=.085,focus=0,zoom=1,orbit=0,elev=.085,close=0,mag=1,drag=null;
let px=0,py=0,lookAt=-1e5;
const pressed=(id,b)=>$(id).setAttribute('aria-pressed',String(b));
function view(k){close=k;mag=1;elev=k?.036:.085;pressed('#face',!!k);pressed('#full',!k)}
$('#full').onclick=()=>view(0);$('#face').onclick=()=>view(1);
$('#home').onclick=cv.ondblclick=()=>{view(0);orbit=2*Math.PI*Math.round(phi/(2*Math.PI));lookAt=-1e5};
$('#follow').onclick=()=>{opt.follow=!opt.follow;pressed('#follow',opt.follow)};
function pause(b){
 opt.paused=b;$('#pause svg').innerHTML=b?'<path d="m7 4 12 8-12 8Z" fill="currentColor"/>':'<path d="M8 5v14M16 5v14" stroke-width="3.4"/>';
 $('#pause').title=(b?'继续':'暂停')+'（空格）';$('#pause').setAttribute('aria-label',b?'继续':'暂停')
}
$('#pause').onclick=()=>pause(!opt.paused);
function mode(auto){
 opt.auto=auto;pressed('#partner',!auto);pressed('#auto',auto);pause(false);
 if(auto&&play.state().key===6&&!play.state().blending)play.play(7)
}
$('#partner').onclick=()=>mode(false);$('#auto').onclick=()=>mode(true);
const buttons=[];
[7,2,1,3,5,4,8].forEach((k,i)=>{
 const b=document.createElement('button');b.innerHTML='<i>0'+(i+1)+'</i>'+p.clips[k].title+'<span></span>';b.onclick=()=>{pause(false);play.play(k);lookAt=-1e5};buttons[k]=b;$('#actions').appendChild(b)
});
$('#wind').onclick=()=>{opt.wind=!opt.wind;pressed('#wind',opt.wind)};
$('#enable').onclick=()=>{
 opt.enabled=!opt.enabled;pressed('#enable',opt.enabled);$('#wind').disabled=!opt.enabled;
 $('#mode').textContent=opt.enabled?'实时解算':'原始绑定';$('.status').classList.toggle('off',!opt.enabled)
};
$('#speed').onclick=()=>{opt.speed=opt.speed===1?.5:opt.speed===.5?1.5:1;$('#speed').textContent=opt.speed+'×'};
function greeting(){pause(false);play.play(0);lookAt=-1e5}
addEventListener('keydown',e=>{if(e.code==='Space'&&!e.repeat&&!$('dialog').open){e.preventDefault();pause(!opt.paused)}});
cv.onwheel=e=>{e.preventDefault();mag=clip(mag*Math.exp(clip(e.deltaY,-200,200)*.001),.63,1.38) };
cv.onpointerdown=e=>{if(!drag){drag={x:e.clientX,y:e.clientY,id:e.pointerId,a:orbit,b:elev};cv.setPointerCapture(e.pointerId)}};
cv.onpointermove=e=>{
 if(drag){orbit=drag.a+(drag.x-e.clientX)*.008;elev=clip(drag.b+(e.clientY-drag.y)*.003,.003,.36)}
 else{if(lookAt>0&&opt.wind)opt.air=clip(opt.air+e.movementX*.017,-2,2);const top=lerp(.16,.39,focus);px=clip((e.clientX/innerWidth-.5)*2.6,-1,1);py=clip((e.clientY/innerHeight-top)*2.1,-1,1);lookAt=performance.now()}
};
cv.onpointerup=e=>{if(drag&&drag.id===e.pointerId){if(Math.hypot(drag.x-e.clientX,drag.y-e.clientY)<5&&Math.abs(e.clientX-innerWidth*.5)<innerHeight*lerp(.23,.43,focus))greeting();drag=null}};
cv.onpointercancel=()=>drag=null;cv.onpointerleave=()=>{lookAt=-1e5};

function camera(angle,tilt,span,cx,cy,cz){
 const radius=span/(2*Math.tan(cam.fov*Math.PI/360));
 cam.position.set(cx+radius*Math.sin(angle)*Math.cos(tilt),cy-radius*Math.cos(angle)*Math.cos(tilt),cz+radius*Math.sin(tilt));
 cam.lookAt(cx,cy,cz);gl.render(scene,cam)
}
let heading=0;
let sh=info[2]||1.46,stats={},steps=0;
function paint(dt){
 const state=play.state(),f=state.frame;
 const msg=opt.enabled?(state.key===6?'倾听中':'实时解算'):'原始绑定';
 if($('#mode').textContent!==msg)$('#mode').textContent=msg;
 const smoothDt=1-Math.exp(-10*dt);
 phi=lerp(phi,orbit,smoothDt);theta=lerp(theta,elev,smoothDt);zoom=lerp(zoom,mag,smoothDt);focus=lerp(focus,close,1-Math.exp(-6*dt));
 const wave=state.key===0?smooth((f-67)/36)-smooth((f-177)/41):0;
 const narrow=clip((.94-cam.aspect)/.5,0,1),margin=clip((760-innerHeight)/350,0,1),mobile=innerWidth<=740?1:0;
 const span=lerp(Math.max(2.325+.235*mobile+.27*margin,1.17/cam.aspect),Math.max(.587+.27*narrow+.29*wave+.05*margin,(.37+.36*wave)/cam.aspect),focus)*zoom;
 sh=dt?lerp(sh,info[2],1-Math.exp(-16*dt)):info[2];
 const center=lerp(.829-.091*mobile-.066*margin,sh-.039-.049*wave-.04*mobile,focus);
 const yaw=state.root[2];
 heading=dt?lerp(heading,yaw,1-Math.exp(-2.35*dt)):yaw;
 const turn=clip((heading-yaw)*.85,-1.18,1.18);
 const easeIn=k=>state.key===k?smooth(state.progress*5)*smooth((1-state.progress)*5):0;
 const sitting=easeIn(5)*smooth((1.48-sh)/.34),carry=easeIn(3)+easeIn(2),arms=easeIn(8)+easeIn(1)*.58;
 const depth=.29*sitting+.45*carry+.27*arms;
 upload();camera(phi+turn*(1.-.62*focus),theta,span+focus*depth,
  focus*(info[0]-.099*wave*Math.cos(phi)),focus*info[1]-.138*sitting*(1-focus),center-depth*.221*focus-.084*sitting*(1-focus));
 for(let k=0;k<buttons.length;k++){
  const b=buttons[k];if(!b)continue;b.setAttribute('aria-pressed',String(state.key===k));b.dataset.next=state.next===k?'yes':'no';
  b.querySelector('span').style.transform='scaleX('+(state.key===k?state.progress:0)+')'
 }
}
function aim71(now){
 const weight=smooth((4300-(now-lookAt))/1100)*smooth((Math.cos(phi)-.6)/.35);
 opt.look=[px+.74*Math.sin(phi),py,drag?0:weight];
}
function sim(dt,now){
 aim71(now);stats=play.simulate(dt);steps++
}
sim(1/60,0);paint(0);$('#loading').hidden=true;$('#dock').hidden=$('#motion').hidden=$('#msg').hidden=false;
let time=performance.now(),accum=0;
function loop(now){
 const dt=Math.min(.084,Math.max(0,(now-time)/1000));time=now;
 if(!document.hidden&&!$('dialog').open){
  accum+=dt;let redraw=false;
  while(accum+1e-8>=1/60){sim(1/60,now);accum-=1/60;redraw=true}
  if(redraw)paint(dt)
 }
 requestAnimationFrame(loop)
}
if(location.hash==='#film'&&typeof record63==='function'){
 await record63({gl,cv,play,engine,meta,upload,camera,draw:paint,sky:$('#dust')})
}else if(location.hash.startsWith('#qa')){
 let [id,key,ff,v,a]=location.hash.slice(1).split('-'),report={};
 const test=(k,c)=>{report[k]=!!c;if(!c)throw Error(k)};
 if(key==='events'){
  $('#pause').click();let f=play.state().frame;sim(1/60,0);test('pause',opt.paused&&f===play.state().frame);
  $('#enable').click();sim(1/60,0);test('bypass',!opt.enabled&&pos.every((v,i)=>v===engine.raw[i]));
  $('#enable').click();$('#wind').click();sim(1/60,0);test('stillAir',!opt.wind&&opt.enabled);
  $('#wind').click();const held=pos.slice();for(let k=0;k<40;k++)sim(1/60,performance.now());
  test('liveResponse',pos.some((v,i)=>Math.abs(v-held[i])>.003)&&play.state().frame===f);
  $('#speed').click();test('speed',opt.speed===.5);$('#speed').click();$('#speed').click();
  $('#follow').click();test('eyes',!opt.follow);$('#follow').click();
  cv.dispatchEvent(new PointerEvent('pointermove',{clientX:.91*innerWidth,clientY:.55*innerHeight}));
  for(let k=0;k<16;k++)sim(1/60,performance.now());test('turn',play.state().yaw>.025);
  $('#face').click();test('near',close===1);$('#home').click();
  $('#auto').click();test('auto',opt.auto);$('#partner').click();test('companion',!opt.auto);
  play.seek(6,287.8);sim(1/60,performance.now());test('wrap',play.state().frame<1&&play.state().key===6);
  buttons[2].click();for(let k=0;k<39;k++)sim(1/60,performance.now());test('switch',play.state().key===2);
  buttons[3].click();test('queued',play.state().next===3);
  play.seek(5,p.clips[5].count*.46);opt.paused=true;
  sim(1/60,performance.now());paint(0);test('stool',gl.info.render.triangles>189000);
  opt.paused=false;play.seek(4,0);for(let i=0;i<260;i++)sim(1/60,performance.now());test('locomotion',Math.abs(play.state().root[2])>1.6);
  key='5';ff=String(Math.floor(p.clips[5].count*.49));v='0';a='.59'
 }
 play.seek(+key,+ff);opt.paused=true;lookAt=-1e5;focus=+v;view(focus);theta=elev;orbit=phi=Number(a||0);
 for(let i=0;i<16;i++)sim(1/60,performance.now());paint(0);
 test('webgl',gl.getContext().getError()===0&&gl.info.render.triangles>=188476&&pos.every(Number.isFinite));
 console.log('PAGE71',JSON.stringify({report,stats,frame:play.state()}))
}else if(typeof Worker==='function'){
 await live71(source71,buf,poses,p,play,engine,aim71,(dt,ms)=>{stats={ms};steps++;paint(dt)},fail)
}else requestAnimationFrame(loop)
}
encounter().catch(fail);
