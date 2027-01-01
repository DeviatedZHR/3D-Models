'use strict';
const el=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),mix=(x,y,t)=>x+(y-x)*t,ease=t=>(t=clamp(t,0,1),t*t*(3-2*t));
const script=file=>new Promise((ok,fail)=>{let s=document.createElement('script');s.onload=ok;s.onerror=()=>fail(new Error('缺少文件 '+file+'，请将整个文件夹解压后再打开'));s.src='data/'+file+'.js';document.head.append(s)});
async function unzip(b64){
 const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(b64):Uint8Array.from(atob(b64),v=>v.charCodeAt(0));
 return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
let actor;
class Model{
 async init(){
  const T=THREE;
  this.scene=new T.Scene();
  this.cam=new T.PerspectiveCamera(23,1,.018,40);this.cam.up.set(0,0,1);
  const gl=this.gl=new T.WebGLRenderer({canvas:el('#stage'),alpha:true,antialias:true,powerPreference:'high-performance',premultipliedAlpha:true});
  gl.setClearColor(0,0);gl.debug.onShaderError=(gc,p,vs,fs)=>{fail(new Error(gc.getShaderInfoLog(vs)||gc.getShaderInfoLog(fs)||gc.getProgramInfoLog(p)))};
  const raw=await unzip(baseBin);window.baseBin=null;
  const u=this.u={aim:{value:new T.Matrix3()},pivot:{value:new T.Vector3(...profile.rest)},lean:{value:0},breath:{value:0},key:{value:new T.Vector3(-.41,-.8,.71)},glow:{value:1}};
  const loader=new T.TextureLoader();
  await Promise.all(Object.entries(texData).map(async ([key,url])=>{
   const tex=await loader.loadAsync(url);tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=Math.min(4,gl.capabilities.getMaxAnisotropy());u[key]={value:tex}
  }));window.texData=null;
  const view=(type,r)=>new type(raw,...r),f=r=>view(Float32Array,r),i=r=>view(Uint32Array,r);
  this.delta=view(Int16Array,profile.delta);
  const build=(o,isHead)=>{
   let g=new T.BufferGeometry(),src=i(o.src),x=f(o.x),work=x.slice(),pos=new Float32Array(src.length*3),norm=Float32Array.from(view(Int16Array,o.nm),n=>n/32767);
   const set=(k,a,n,dynamic=false)=>{let z=new T.BufferAttribute(a,n);if(dynamic)z.setUsage(T.DynamicDrawUsage);g.setAttribute(k,z)};
   set('occlusion',view(Uint8Array,o.ao),1);set('position',pos,3,true);set('normal',norm.slice(),3,true);set('coord',f(o.uv),4);set('ink',view(Uint8Array,o.color),4);
   let ix=i(o.ix);g.setIndex(new T.BufferAttribute(ix,1));g.addGroup(0,o.prim,0);g.addGroup(o.prim,ix.length-o.prim,1);
   const mat=opts=>new T.ShaderMaterial({uniforms:{...u,isHead:{value:isHead?1:0}},vertexShader,fragmentShader,side:T.DoubleSide,...opts});
   const mesh=new T.Mesh(g,[mat({}),mat(isHead?{side:T.BackSide}:{transparent:true,depthWrite:false,forceSinglePass:true})]);
   mesh.matrixAutoUpdate=false;mesh.frustumCulled=false;this.scene.add(mesh);
   let calc;
   if(!isHead){
    calc=new T.BufferGeometry();calc.setAttribute('position',new T.BufferAttribute(work,3));calc.setIndex(new T.BufferAttribute(i(o.tri),1));
   }
   const update=(moving=false)=>{
    let n;
    if(moving){calc.computeVertexNormals();n=calc.attributes.normal.array}
    const nm=g.attributes.normal.array;
    for(let j=0,b=0;j<src.length;j++,b+=3){
     let a=src[j]*3;
     pos[b]=work[a];pos[b+1]=work[a+1];pos[b+2]=work[a+2];
     if(moving){nm[b]=n[a];nm[b+1]=n[a+1];nm[b+2]=n[a+2]}
    }
    if(!isHead){if(!moving)nm.set(norm);g.attributes.normal.needsUpdate=true}
    g.attributes.position.needsUpdate=true;
   };
   update();return {work,x,mesh,update,src,norm}
  };
  this.head=build(profile.headmesh,true);this.body=build(profile.body,false);this.n=this.body.x.length;
  this.H=profile.head.map(a=>new T.Matrix4().set(...a.flat(),0,0,0,1));
  this.f=171;this.pivot=new T.Vector3(...profile.rest);
  // Share the exact lower ring after decoding. The motion stream is quantized
  // while the rigid head is not. Include every render vertex on UV splits.
  const headRender=new Map(),bodyRender=new Map();
  this.head.src.forEach((n,i)=>headRender.set(n,i));
  for(const [,n] of profile.join.neck)bodyRender.set(n,[]);
  this.body.src.forEach((n,i)=>bodyRender.get(n)?.push(i));
  this.bindings=profile.join.neck.map(([a,b])=>[3*a,3*b,3*headRender.get(a),bodyRender.get(b)]);
  this.matchNeck(false);
 }
 matchNeck(moving){
  const h=this.head,b=this.body,m=h.mesh.matrix,vec=new THREE.Vector3();
  for(const [i,j] of this.bindings)vec.fromArray(h.x,i).applyMatrix4(m).toArray(b.work,j);
  b.update(moving);
  const normal=b.mesh.geometry.attributes.normal;
  for(const [i,j,k,group] of this.bindings){
   vec.fromArray(h.norm,k).transformDirection(m);
   for(const dst of group)normal.setXYZ(dst,vec.x,vec.y,vec.z);
  }
  normal.needsUpdate=true;
 }
 async motions(){
  await Promise.all([script('action'),script('surface')]);
  // Preserve B1's very small lining clearance. The byte planes are lossless
  // float32 XOR differences of the original evaluated upper torso positions.
  const exact=await unzip(window.surfaceBin);window.surfaceBin=null;
  const count=window.surfaceCount;
  const plane=new Uint8Array(exact,count*4),len32=plane.length/4;
  if(len32!==count*3*172)throw Error('头颈精度数据不完整');
  this.detailIds=new Uint32Array(exact,0,count);
  const bits=new Uint32Array(len32),step=count*3;
  for(let j=0;j<len32;j++)bits[j]=(plane[j]|plane[len32+j]<<8|plane[2*len32+j]<<16|plane[3*len32+j]<<24)^(j<step?0:bits[j-step]);
  this.detail=new Float32Array(bits.buffer);
  const a=new Uint8Array(await unzip(motionBin));window.motionBin=null;
  const stride=this.n/3,frames=172,len=stride*frames,buf=new Int16Array(a.length/2);
  if(buf.length!==frames*this.n)throw Error('动作数据不完整');
  for(let c=0;c<3;c++){
   let i=c*len;
   for(let f=0;f<frames;f++){
    let j=f*this.n+c;
    for(let p=0;p<stride;p++,i++,j+=3){
     let val=a[i]|a[i+len*3]<<8;
     if(f===1)val+=buf[j-this.n];
     if(f>=2)val+=2*buf[j-this.n]-buf[j-this.n*2];
     buf[j]=val;
    }
   }
  }
  this.data=buf;
 }
 capture(){
  this.snap=this.body.work.slice();this.rot=this.head.mesh.matrix.clone();
 }
 pose(frame,blend=1){
  if(!this.data||(frame===this.f&&blend===1&&!this.snap))return;
  this.f=frame;
  const l=Math.floor(frame),r=Math.min(171,l+1),t=frame-l,ar=this.data,z=this.body.work,n=this.n;
  const a=l*n,b=r*n,sk=profile.scale,snap=this.snap;
  const hold=frame===171;
  if(hold)z.set(this.body.x);
  else for(let i=0;i<n;i+=3){
   z[i]=(ar[a+i]*(1-t)+ar[b+i]*t)/sk;
   z[i+1]=(ar[a+i+1]*(1-t)+ar[b+i+1]*t)/sk;
   z[i+2]=(ar[a+i+2]*(1-t)+ar[b+i+2]*t)/sk+.95;
  }
  if(!hold){
   const exact=this.detail,ids=this.detailIds,offL=ids.length*3*l,offR=ids.length*3*r;
   for(let p=0;p<ids.length;p++){
    const s=ids[p]*3,li=offL+p*3,ri=offR+p*3;
    z[s]=mix(exact[li],exact[ri],t);z[s+1]=mix(exact[li+1],exact[ri+1],t);z[s+2]=mix(exact[li+2],exact[ri+2],t);
   }
  }
  if(snap&&blend<1)for(let i=0;i<n;i++)z[i]=snap[i]+(z[i]-snap[i])*blend;
  
  const head=this.head.mesh,H=head.matrix.elements,aa=this.H[l].elements,bb=this.H[r].elements;
  for(let i=0;i<16;i++){
   const x=mix(aa[i],bb[i],t);H[i]=(snap&&blend<1)?mix(this.rot.elements[i],x,blend):x;
  }
  this.matchNeck(!hold||blend<1);head.matrixWorldNeedsUpdate=true;this.u.pivot.value.copy(this.pivot).applyMatrix4(head.matrix);
  if(blend>=1)this.snap=null;
 }
 expression(m){
  const x=this.head.work,a=this.delta,shut=Math.max(...m.eyes),open=1-shut;
  x.set(this.head.x);
  const v={Smile:m.smile*(1-.39*shut)*(1-.32*m.joy),Joy:.26*m.joy,Surprise:.41*m.wow*open,Doubt:.66*m.doubt*open,Focus:m.focus*.47*open,Aa:m.aa,Ee:m.ee,Oh:m.oh};
  for(let r of profile.face){
   let lid=m.eyes[r.side===1?0:1],w;
   switch(r.name){
    case 'Blink': w=lid;break;
    case 'HappyLid':w=lid*m.joy;break;
    case 'LidArc':w=1-Math.abs(2*lid-1);break;
    case 'LookRight':w=Math.max(0,m.x)*(1-lid);break;
    case 'LookLeft':w=Math.max(0,-m.x)*(1-lid);break;
    case 'LookUp':w=Math.max(0,m.y)*(1-lid);break;
    case 'LookDown':w=Math.max(0,-m.y)*(1-lid);break;
    default:w=v[r.name]||0;
   }
   if(w<.0001)continue;
   w*=r.scale;
   for(let j=r.start*4,end=j+r.count*4;j<end;j+=4){
    const q=(a[j]+r.base)*3;
    x[q]+=a[j+1]*w;x[q+1]+=a[j+2]*w;x[q+2]+=a[j+3]*w;
   }
  }
  // Mirror the Blender seam constraint for each live expression.
  for(const list of [profile.join.ear,profile.join.jaw])for(const [a,b] of list){
   x[a*3]=x[b*3];x[a*3+1]=x[b*3+1];x[a*3+2]=x[b*3+2];
  }
  this.head.update();
 }
}
