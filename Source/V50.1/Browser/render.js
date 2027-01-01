// World-space diagnostic replay. Only solved positions and corresponding garment normals
// replace skinned values; all V50 materials, draw groups, projection and HD resources remain.
import T from '/vendor/three.js'
import {MotionLab} from '/src/MotionLab.js'
import {areaNormals} from '/src/Anatomy.js'
const W=860,H=790,canvas=()=>Object.assign(document.createElement('canvas'),{width:W,height:H})
const principal={
 'guide-007':{points:[[310,358],[544,360]],rects:[[288,335,45,47],[522,337,45,47]]},
 'left-063':{points:[[260,539],[254,555]],rects:[[235,517,49,59]]}
}
function modes(k,native){
 const list=[k.mesh,k.support.body.mesh,k.support.shorts.mesh,...k.garments.parts.map(p=>p.mesh)]
 const g=k.geo
 const owner=new Float32Array(k.data.metadata.n)
 for(const [name,[lo,n]]of Object.entries(k.data.metadata.objs))owner.fill(Number(name.slice(-4)),lo,lo+n)
 g.setAttribute('objid',new T.BufferAttribute(owner,1))
 if(!native){
   g.setAttribute('sampleP',new T.BufferAttribute(new Float32Array(owner.length*3),3))
   g.setAttribute('sampleN',new T.BufferAttribute(new Float32Array(owner.length*3),3))
 }
 const alt=list.map((m,i)=>{
   function convert(mat){
     if(!native&&!i){
       mat.vertexShader=mat.vertexShader.replace('void main(){','in vec3 sampleP, sampleN; in float objid;\nvoid main(){').replace('world+=response;','world=sampleP;').replace('details=vec4(', 'if(objid>=937. && objid<=947.) n=sampleN; details=vec4(')
       if(!mat.vertexShader.includes('world=sampleP;'))throw Error('missing shader hook')
       mat.needsUpdate=true
     }
     const n=mat.clone();n.uniforms=mat.uniforms
     n.vertexShader=n.vertexShader.replace('void main(){',(i||!native?'':'in float objid; ')+'flat out float objectNumber;\nvoid main(){ objectNumber='+(i?String(971+i)+'.':'objid')+';')
     const a=k.data.metadata.rig[37].pivot, d=k.data.metadata.rig[41].pivot.map((x,j)=>x-a[j]),unit=d.map(x=>x/Math.hypot(...d))
     n.fragmentShader='precision highp float; flat in float objectNumber; out vec4 frag; '+(i===1?'in vec3 restPoint; flat in int region; ':'')+'void main(){ float zone=0.; '+(i===1?`float s=dot(vec3(abs(restPoint.x),restPoint.yz)-vec3(${a}),vec3(${unit})); if(region>=4&&region<=7&&s>.045&&s<.25)zone=restPoint.x>0.?1.:2.;`:'')+'frag=vec4(mod(objectNumber,256.),floor(objectNumber/256.),zone,255.)/255.;}'
     // Transparent light feathers have no depth writes. Preserve that rule for IDs.
     if(mat.transparent&&!mat.depthWrite)n.colorWrite=false
     return n
   }
   return [m,m.material,Array.isArray(m.material)?m.material.map(convert):convert(m.material)]
 })
 return {list,alt}
}
function pass(k,alt,target,key){
 const r=k.renderer
 for(const [m,b,a]of alt)m.material=a
 r.setRenderTarget(target);r.render(k.scene,k.camera)
 const out=new Uint8Array(W*H*4)
 r.readRenderTargetPixels(target,0,0,W,H,out)
 r.setRenderTarget(null)
 for(const [m,b,a]of alt)m.material=b
 const img=canvas(),ctx=img.getContext('2d'),buf=ctx.createImageData(W,H)
 const at=(x,y)=>4*((H-1-y)*W+x)
 const id=(x,y)=>out[at(x,y)]+256*out[at(x,y)+1]
 const conf=principal[key]||{points:[],rects:[]}
 const tests=conf.points.map(v=>id(...v)), broadRects=key==='guide-007'?[[180,278,246,263],[426,278,246,263]]:key==='left-063'?[[133,470,193,180]]:[],count=([x,y,w,h],slot=972)=>{
   let n=0;for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)n+=+(id(i,j)===slot)
   return n
 }, patch=conf.rects.map(box=>count(box)),broad=broadRects.map(box=>count(box)),lining=broadRects.map(box=>count(box,975)),shoulder=principal[key]?count([300,148,252,65]):null
 let left=0,right=0,sign=0
 const palette={972:[255,116,64],973:[37,34,69],974:[242,193,92],975:[98,202,207],938:[41,106,174],939:[47,121,192],940:[116,153,214],943:[144,113,183],937:[70,164,193],946:[196,223,231]}
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const v=id(x,y),z=out[at(x,y)+2]
  left+=+(z===1);right+=+(z===2);sign+=(v===972)
  if(!principal[key])continue
  const c=palette[v]||[25,35,51],i=4*(y*W+x)
  buf.data[i]=c[0];buf.data[i+1]=c[1];buf.data[i+2]=c[2];buf.data[i+3]=255
 }
 if(principal[key])ctx.putImageData(buf,0,0)
 const pixel={'seat-107':[452,427],'overhead-026':[325,240]}[key],nearby={}
 if(pixel){
  const [x,y]=pixel
  nearby.pixel=pixel;nearby.first=id(x,y)
  for(const size of [7,21,41]){
   const cc={},r=(size-1)/2
   for(let j=y-r;j<=y+r;j++)for(let i=x-r;i<=x+r;i++){
    const k=id(i,j);cc[k]=(cc[k]||0)+1
   }
   nearby[size]=cc
  }
 }
 return {test:{nearby,tests,patch,broad,lining,broadRects,shoulder,rects:conf.rects,xy:conf.points,left,right,body:sign},img}
}

const extraViews=[[0,0],[90,0],[-90,0],[180,0],[45,0],[-135,0],[0,50],[55,-32]]
function sweep(k,alt,small,task){
 const r=k.renderer,u=k.look.uniforms,history={view:u.view.value,camera:u.camera.value,frame:u.frame.value}
 const size=368,buf=new Uint8Array(size*size*4),ans=[],a=task.pose,x=a[25]+.017-a[4],y=a[26]-a[5],z=a[27],span=.825
 for(const [m,b,p] of alt)m.material=p
 r.setRenderTarget(small)
 for(const [az,el] of extraViews){
   const ca=Math.cos(az*Math.PI/180),sa=Math.sin(az*Math.PI/180),cb=Math.cos(el*Math.PI/180),sb=Math.sin(el*Math.PI/180)
   const fixed=task.key.startsWith('legacy'),d=1-.18*(sa*x-ca*y)*cb
   u.view.value=[ca,-sa*sb,sa*cb,sa,ca*sb,-ca*cb,0,cb,sb]
   u.camera.value=[fixed?1.225:z,0,.44/size,1]
   u.frame.value=[2/span,2/span,fixed?0:-2*(ca*x+sa*y)/(span*d),fixed?0:-2*(-sa*x+ca*y)*sb/(span*d)]
   r.render(k.scene,k.camera);r.readRenderTargetPixels(small,0,0,size,size,buf)
   let l=0,h=0
   for(let i=2;i<buf.length;i+=4){l+=+(buf[i]===1);h+=+(buf[i]===2)}
   ans.push([az,el,l,h])
 }
 r.setRenderTarget(null)
 for(const [m,b,p] of alt)m.material=b
 for(const [key,v] of Object.entries(history))u[key].value=v
 return ans
}
async function install(k,list,key,stage){
 const result=await fetch('/__sample/'+key+'/'+stage)
 if(!result.ok)throw Error(result.status)
 const values=new Float32Array(await result.arrayBuffer())
 let p=0
 for(const [i,m] of list.entries()){
   const g=m.geometry,a=g.attributes,P=i?a.position:a.sampleP,N=i?a.normal:a.sampleN
   const len=P.array.length
   P.array.set(values.subarray(p,p+len));p+=len
   areaNormals(P.array,g.index.array,N.array)
   P.needsUpdate=N.needsUpdate=true
 }
 if(p!==values.length)throw Error('wrong packet size')
 const z=k.garments.pairs,v=k.geo.attributes.sampleP.array
 let maxgap=0
 for(let i=0;i<z.length;i+=2){
   const a=z[i]*3,b=z[i+1]*3
   maxgap=Math.max(maxgap,1000*Math.hypot(v[a]-v[b],v[a+1]-v[b+1],v[a+2]-v[b+2]))
 }
 return maxgap
}
export async function run(tasks,path,native){
 async function save(c,name){
   const blob=Uint8Array.fromBase64(c.toDataURL(name.endsWith('.png')?'image/png':'image/jpeg',.952).split(',')[1])
   if(!(await fetch(path+name,{method:'POST',body:blob})).ok)throw Error(name)
 }
 const cv=canvas(),o=await new MotionLab(cv,{catalog:true,manual:true,capture:true,aa:true,w:W,h:H}).load(),k=o.k
 await k.look.qualityTo('high')
 const {list,alt}=modes(k,native),target=new T.WebGLRenderTarget(W,H,{depthBuffer:true,samples:0})
 const samples={},small=new T.WebGLRenderTarget(368,368,{depthBuffer:true,samples:0})
 for(const task of tasks){
   const {key,cam,pose}=task
   const [name,f]=key.split('-')
   Object.assign(o.cam,cam)
   if(native)await o.select(name,0)
   else{
     // No previous garment tracks are selected here. Use incoming coordinates directly.
     k.size(W,H);k.support.show(true);o.anim.set(pose)
     const m={raw:true,lab:true,take:[0,0,0],balance:[0,0],eyes:[0,0]}
     const M=k.motion.poseMatrices(m)
     k.look.update(M,m,o.cam,k.settings,W,H)
     if(k.sortBundles)k.sortBundles(M,o.cam,m)
   }
   samples[key]=[]
   for(const stage of native?['oldraw','oldpose','oldfinal']:['oldraw','oldpose','oldfinal','raw','pose','final']){
     let gap=null
     if(native){o.flags.pose=stage!=='oldraw';o.flags.collision=stage==='oldfinal';o.seek(+f-1)}
     else{gap=await install(k,list,key,stage);k.renderer.render(k.scene,k.camera)}
     const stats=k.stats(),img=canvas(),ctx=img.getContext('2d'),gr=ctx.createLinearGradient(0,0,0,H)
     gr.addColorStop(0,'#668097');gr.addColorStop(1,'#32485e');ctx.fillStyle=gr;ctx.fillRect(0,0,W,H);ctx.drawImage(cv,0,0)
     await save(img,key+'-'+stage+'.jpg')
     const test=pass(k,alt,target,key);test.test.eight=sweep(k,alt,small,task)
     if(principal[key])await save(test.img,key+'-'+stage+'-id.png')
     if(k.gl.getError())throw Error('WebGL error on '+key+'/'+stage)
     samples[key].push({stage,gap,triangles:stats.triangles,calls:stats.calls,...test.test})
   }
 }
 const device=k.device;target.dispose();small.dispose();o.dispose();return {device,samples}
}

