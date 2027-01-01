import {MotionLab} from './src/MotionLab.js'

const TAU=2*Math.PI
const names={seat:'坐下',rise:'起身'}
const levels=['原骨流全段重算','腕速与掌面约束','全段优化']
const clr=['#C0D3E8','#82E6CE']
const canvas=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c}
const get=async url=>{let r=await fetch(url);if(!r.ok)throw Error(url+' '+r.status);return r}
const font=' "Segoe UI","Microsoft YaHei",sans-serif'
const cam=(yaw,span,z,x=0,pitch=0)=>({yaw:yaw/360*TAU,pitch:pitch/360*TAU,span,z,x,y:0,trackRoot:true})
const frameTag=f=>'F'+String(f).padStart(3,'0')
const check=(b,msg)=>{if(!b)throw Error(msg)}
// Evaluate exactly the V49 vertex shader's linear blend skin (before camera shift).
function skin(k,M,start,n){
  const {src,ids,weights,delta,response}=k.geo.attributes
  const x=new Float64Array(n*3)
  for(let a=0;a<n;a++){
    const i=start+a
    for(let j=0;j<3;j++){
      let v=response.array[3*i+j]
      for(let r=0;r<4;r++){
        const u=4*i+r,p=16*ids.array[u]+j,w=weights.array[u]/65535
        let y=M[p+12]
        if(!w)continue
        for(let b=0;b<3;b++)y+=M[p+b*4]*(src.array[i*3+b]+delta.array[i*3+b])
        v+=y*w
      }
      x[3*a+j]=v
    }
  }
  return x
}
// Select only triangles needed to reproduce the normal correction at moving
// vertices and their one-ring neighbours. The mesh itself remains complete.
function normalWork(k,variants){
  const I=k.geo.index.array,n=k.data.metadata.n
  const touch=new Uint8Array(n),active=new Uint8Array(n),use=new Uint8Array(n)
  for(const v of variants)for(const i of v.cloth.indices)touch[i]=1
  for(let z=0;z<I.length;z+=3){
    const a=I[z],b=I[z+1],c=I[z+2]
    if(touch[a]||touch[b]||touch[c])active[a]=active[b]=active[c]=1
  }
  const T=[]
  for(let z=0;z<I.length;z+=3){
    const a=I[z],b=I[z+1],c=I[z+2]
    if(active[a]||active[b]||active[c]){use[a]=use[b]=use[c]=1;T.push(a,b,c)}
  }
  const list=Uint32Array.from(use.keys()).filter(i=>use[i])
  const ids=Uint32Array.from(active.keys()).filter(i=>active[i])
  const tri=Uint32Array.from(T)
  const P=new Float64Array(n*3),N=new Float64Array(n*3),Q=new Float64Array(n*3)
  const {src,ids:boneIds,weights,delta,response,dnWorld}=k.geo.attributes
  function normals(out){
    out.fill(0)
    for(let j=0;j<tri.length;j+=3){
      const a=3*tri[j],b=3*tri[j+1],c=3*tri[j+2]
      const X=P[b]-P[a],Y=P[b+1]-P[a+1],Z=P[b+2]-P[a+2]
      const U=P[c]-P[a],V=P[c+1]-P[a+1],W=P[c+2]-P[a+2]
      const x=Y*W-Z*V,y=Z*U-X*W,z=X*V-Y*U
      out[a]+=x;out[b]+=x;out[c]+=x
      out[a+1]+=y;out[b+1]+=y;out[c+1]+=y
      out[a+2]+=z;out[b+2]+=z;out[c+2]+=z
    }
    for(let j=0;j<ids.length;j++){
      const a=3*ids[j],r=Math.sqrt(out[a]**2+out[a+1]**2+out[a+2]**2)||1
      out[a]/=r;out[a+1]/=r;out[a+2]/=r
    }
  }
  return {list,P,apply(M){
    for(let j=0;j<list.length;j++){
      const i=list[j],a=3*i,h=4*i
      const x=src.array[a]+delta.array[a],y=src.array[a+1]+delta.array[a+1],z=src.array[a+2]+delta.array[a+2]
      let A=0,B=0,C=0
      for(let u=h;u<h+4;u++){
        const w=weights.array[u]/65535
        if(!w)continue
        const m=boneIds.array[u]*16
        A+=w*(M[m+12]+x*M[m]+y*M[m+4]+z*M[m+8])
        B+=w*(M[m+13]+x*M[m+1]+y*M[m+5]+z*M[m+9])
        C+=w*(M[m+14]+x*M[m+2]+y*M[m+6]+z*M[m+10])
      }
      P[a]=A;P[a+1]=B;P[a+2]=C
    }
    normals(N)
    for(let q=0;q<P.length;q++)P[q]+=response.array[q]
    normals(Q)
    dnWorld.array.fill(0)
    for(let j=0;j<ids.length;j++)for(let q=3*ids[j];q<3*ids[j]+3;q++){
      dnWorld.array[q]=Math.max(-127,Math.min(127,Math.round(63*(Q[q]-N[q]))))
    }
  }}
}
const m=()=>({raw:true,lab:true,take:[0,0,0],balance:[0,0],eyes:[0,0]})
function unpack(bytes,counts,t){
 let i=0
 function read(Type,n){
   const end=i+n*Type.BYTES_PER_ELEMENT
   const arr=(i%Type.BYTES_PER_ELEMENT)?new Type(bytes.slice(i,end)):new Type(bytes,i,n)
   i=end;return arr
 }
 function layer(){
   const n=counts.shift(),ids=read(Uint32Array,n),delta=read(Int16Array,n*t*3)
   const apply=(out,ix)=>{
     out.fill(0)
     let p=ix*n*3
     for(const i of ids){
       check(i<out.length/3,'invalid vertex id')
       for(let a=3*i;a<3*i+3;a++)out[a]=delta[p++]*.00001
     }
   }
   apply.indices=ids;return apply
 }
 const result={anim:read(Float32Array,t*156*7),cloth:layer(),body:layer(),shorts:layer()}
 check(bytes.byteLength===i,'invalid packet size')
 return result
}
export class Experiment{
  constructor(){this.screen=canvas(100,100)}
  async load(id){
    this.id=id
    this.frames=this.AB=this.last=this.norm=null
    const meta=(await (await get('/menu')).json())[id]
    check(meta,'clip missing')
    this.frames=meta.frames;this.labels=Object.keys(meta.entries)
    if(!this.lab){
      const opts={manual:true,capture:true,aa:true,catalog:true,w:200,h:200}
      const lab=this.lab=await new MotionLab(this.screen,opts).load()
      this.k=lab.k;lab.timer=null
      await this.k.look.qualityTo('high')
      this.k.support.show(true,false,0,'full',-1,false,false)
    }
    const variants=[]
    for(const label of this.labels){
      const {length,counts}=meta.entries[label]
      const data=await (await get('/packet/'+id+'/'+label)).arrayBuffer()
      check(data.byteLength===length,'truncated packet '+label)
      variants.push(unpack(data,counts,this.frames.length))
    }
    this.AB=variants;this.norm=normalWork(this.k,variants)
    return this
  }
  close(){if(this.lab)this.lab.dispose();this.lab=this.k=this.AB=null;this.last=null}
  seek(f){
    this.frame=f;this.ix=this.frames.indexOf(f);this.last=null
    check(this.ix>=0,'Frame outside experiment')

  }
  update(level){
    if(this.last===level)return
    this.last=level
    const k=this.k
    this.m=m()

    const d=this.AB[level],i=this.ix
    // Replace the entire bone buffer, both anatomy deltas and all post-skin displacements.
    this.lab.anim.set(d.anim.subarray(i*1092,(i+1)*1092))
    d.body(k.support.body.delta,i);d.shorts(k.support.shorts.delta,i)
    const {response,dnWorld}=k.geo.attributes
    const M=k.motion.poseMatrices(this.m)
    d.cloth(response.array,i)
    this.norm.apply(M)
    for(const a of [response,dnWorld]){a.clearUpdateRanges();a.needsUpdate=true}
  }
  draw(level,view,w,h){
    this.update(level)
    const k=this.k
    k.size(w,h)
    k.render(view,this.m)
    check(k.gl.getError()===k.gl.NO_ERROR,'WebGL render failed')
  }
  positions(){
    const k=this.k,M=k.look.palette.image.data
    const take=(a)=>{let z=[];for(let i=0;i<a.length;i+=3*23)z.push(a[i],a[i+1],a[i+2]);return z}
    return {cloth:take(skin(k,M,0,k.data.metadata.n)),body:take(k.support.body.geometry.attributes.position.array),shorts:take(k.support.shorts.geometry.attributes.position.array)}
  }
}
function backdrop(g,x,y,w,h){
  const f=g.createLinearGradient(x,y,x+w*.35,y+h)
  f.addColorStop(0,'#506981'); f.addColorStop(.52,'#314B65'); f.addColorStop(1,'#253B52')
  g.fillStyle=f; g.fillRect(x,y,w,h)
}
const views=(id,f)=>id==='rise'?[cam(18,1.82,.79,-.04),cam(9,.69,.83,-.05,5),cam(62,.46,.81,-.22,7)]:f>=90?[cam(-18,1.66,.7,-.16,4),cam(-16,.66,.68,-.20,8),cam(-62,.435,.66,-.63,10)]:f>=40?[cam(-19,1.52,.612,-.02,3),cam(-14,.685,.59,-.1,12),cam(-65,.414,.58,-.52,11)]:[cam(-18,1.62,.58,-.14,5),cam(-10,.69,.56,-.06,10),cam(-55,.48,.57,-.32,15)]
export async function capture({id,frame}){
  const exp=await new Experiment().load(id)
  exp.seek(frame)
  const look=[0,exp.labels.length-1]
  const k=exp.k,W=2600,H=1440
  const board=canvas(W,H),g=board.getContext('2d'),tags=[]
  function text(t,x,y,size,color='#EEF5FE',weight=500,right=false){
    g.font=weight+' '+size+'px'+font;g.textAlign=right?'right':'left';g.fillStyle=color;g.fillText(t,x,y)
  }
  function block(level,v,x,y,w,h){
    const aa=1.5
    exp.draw(level,v,Math.round(w*aa),Math.round(h*aa))
    backdrop(g,x,y,w,h)
    g.imageSmoothingQuality='high';g.drawImage(exp.screen,x,y,w,h)
    tags.push({level,view:v})
  }
  g.fillStyle='#101F31';g.fillRect(0,0,W,H)
  const [wide,mid,near]=views(id,frame)
  {
    text('基石少女   /   整段重算对照',48,76,47,'#F2F8FF',700)
    text(names[id]+'    '+frameTag(frame),W-50,75,43,'#A8E9DF',600,true)
    text('PHYSICS RESEARCH     /     E3.1     /     V49     /     '+id.toUpperCase(),50,122,24,'#9CBCD5')
    text('WebGL 2 完整着装实渲     ·     同帧、同机位与光照',W-50,121,25,'#AFCCDC',500,true)
    g.fillStyle='#405570';g.fillRect(48,153,W-96,2)
    for(let i=0;i<2;i++){
      const x=48+i*1266
      text(exp.labels[look[i]],x,221,38,clr[i],700)
      text(levels[look[i]],x+76,218,32,'#EFF5FD',600)
      text('全身     /     双手     /     '+(id==='rise'?'左':'右')+'手近景',x+1238,217,26,'#ADC5DB',500,true)
      block(look[i],wide,x,250,576,1075)
      block(look[i],mid,x+590,250,648,539)
      block(look[i],near,x+590,803,648,522)
    }
    const angles=[wide,mid,near].map(c=>Math.round(c.yaw*360/TAU)+'°').join('    /    ')
    text('方位角     '+angles,49,1391,26,'#ACC4DB')
    text('完整动作重算    ·    仅供接触诊断',W-50,1391,26,'#ACC4DB',500,true)
  }
  const result={id,frame,W,H,tags,compared:look.map(i=>exp.labels[i]),device:k.device,revision:k.stats().revision}
  {
    const positions=[]
    const pixels=level=>{
      exp.draw(level,near,640,480)
      if(positions.length<2)positions.push(exp.positions())
      const gl=k.gl,b=new Uint8Array(640*480*4)
      gl.readPixels(0,0,640,480,gl.RGBA,gl.UNSIGNED_BYTE,b)
      return b
    }
    const diff=(a,b)=>{let n=0;for(let i=0;i<a.length;i+=4)if(a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2]||a[i+3]!==b[i+3])n++;return n}
    const a=pixels(0),b=pixels(look[1]),d=pixels(0)
    result.positions=positions
    result.near640x480={A_candidate:diff(a,b),A_return:diff(a,d)}
    check(result.near640x480.A_return===0,'reference toggle mismatch')
  }
  result.jpg=board.toDataURL('image/jpeg',.96).split(',')[1]
  exp.close()
  return result
}
export {views,cam,names,levels,frameTag}
// Verify the actual local, read-only viewer in an isolated page under the same host.
export async function checkUI({id}){
  const box=document.createElement('iframe')
  box.width=1060;box.height=805;box.src='/'
  document.body.appendChild(box)
  const wait=async pred=>{
    const t=performance.now()
    while(!pred()){
      if(performance.now()-t>23000)throw Error('viewer timeout '+(box.contentDocument?.getElementById('status')?.textContent||''))
      await new Promise(r=>setTimeout(r,40))
    }
  }
  const el=id=>box.contentDocument?.getElementById(id)
  await wait(()=>box.contentWindow.livePlayer&&el('clip').value===id&&!el('clip').disabled)
  const player=box.contentWindow.livePlayer, exp=player.exp
  const at=Math.floor(exp.frames.length/2)
  const seek=i=>{el('frame').value=i;el('frame').dispatchEvent(new Event('input'))}
  seek(at-1)
  el('next').click();check(exp.frame===at+1,'next');el('prev').click();check(exp.frame===at,'prev')
  const shots=[]
  for(const ix of [...exp.labels.keys(),0]){
    el('levels').children[ix].click()
    check(el('label').textContent.startsWith(exp.labels[ix]+' '),'level '+id)
    const pixels=exp.screen.toDataURL()
    check(pixels.length>10000,'empty renderer')
    shots.push(pixels)
  }
  check(shots[0]===shots.at(-1),'A not restored')
  const records=[]
  for(let i=0;i<exp.labels.length;i++){
    el('levels').children[i].click()
    // Exercise pause/resume via the actual player. Exclude the warm-up from the test clock.
    seek(0);el('play').click();await wait(()=>exp.frame>=4);el('play').click()
    const frozen=exp.frame
    await new Promise(r=>setTimeout(r,80))
    check(exp.frame===frozen,'pause')
    seek(0)
    const rec=await player.play(true)
    rec.offline=player.completeVisualScan(rec)
    records.push(rec)
  }
  return {id,device:exp.k.device,revision:exp.k.stats().revision,canvas:[exp.screen.width,exp.screen.height],camera:player.view(),controls:{nextPrev:true,pause:true,Arestored:true},summary:records.map(x=>x.summary),records}
}

