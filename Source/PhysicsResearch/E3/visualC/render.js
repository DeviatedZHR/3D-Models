import {MotionLab} from './src/MotionLab.js'

const TAU=2*Math.PI
const names={seat:'坐下',wrist:'坐下 · 旧腕部对照',rise:'起身'}
const levels=['原骨流重算','掌面与腕速约束']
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
function areaNormals(I,start,n,P){
  const o=new Float64Array(3*n)
  for(let i=0;i<I.length;i+=3){
    if(I[i]<start||I[i]>=start+n)continue
    let [a,b,c]=[I[i],I[i+1],I[i+2]].map(v=>(v-start)*3)
    for(let t=0;t<3;t++){
      let u=(t+1)%3,w=(t+2)%3
      const d=(P[b+u]-P[a+u])*(P[c+w]-P[a+w])-(P[c+u]-P[a+u])*(P[b+w]-P[a+w])
      o[a+t]+=d;o[b+t]+=d;o[c+t]+=d
    }
  }
  for(let i=0;i<o.length;i+=3){
    const r=Math.hypot(o[i],o[i+1],o[i+2])||1
    for(let t=i;t<i+3;t++)o[t]/=r
  }
  return o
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
   return (out,ix)=>{
     out.fill(0)
     let p=ix*n*3
     for(const i of ids){
       check(i<out.length/3,'invalid vertex id')
       for(let a=3*i;a<3*i+3;a++)out[a]=delta[p++]*.00001
     }
   }
 }
 const result=Array.from('AB',()=>({anim:read(Float32Array,t*156*7),cloth:layer(),body:layer(),shorts:layer()}))
 check(bytes.byteLength===i,'invalid packet size')
 return result
}
export class Experiment{
  constructor(){this.screen=canvas(100,100)}
  async load(id,preview=false){
    this.close()
    this.id=id
    this.frames=(await (await get('/menu')).json())[id]
    check(this.frames,'clip missing')
    const opts={manual:true,capture:true,aa:true,catalog:true,w:200,h:200}
    const lab=this.lab=await new MotionLab(this.screen,opts).load()
    this.k=lab.k;lab.timer=null
    await this.k.look.qualityTo('high')
    this.preview=preview
    if(preview)await lab.select(id,0)
    else {
      const counts=(await (await get('/counts')).json())[id]
      this.AB=unpack(await (await get('/packet/'+id)).arrayBuffer(),counts,this.frames.length)
      this.k.support.show(true,false,0,'full',-1,false,false)
    }
    return this
  }
  close(){if(this.lab)this.lab.dispose();this.lab=this.k=this.AB=null;this.last=null}
  seek(f){
    this.frame=f;this.ix=this.frames.indexOf(f);this.last=null
    check(this.ix>=0,'Frame outside experiment')
    if(this.preview)this.lab.seek(f-1)
  }
  update(level){
    if(this.last===level)return
    this.last=level
    const k=this.k
    this.m=m()
    if(this.preview)return
    const d=this.AB[level],i=this.ix
    // Replace the entire bone buffer, both anatomy deltas and all post-skin displacements.
    this.lab.anim.set(d.anim.subarray(i*1092,(i+1)*1092))
    d.body(k.support.body.delta,i);d.shorts(k.support.shorts.delta,i)
    const {response,dnWorld}=k.geo.attributes
    response.array.fill(0)
    const M=k.motion.poseMatrices(this.m),n=k.data.metadata.n,I=k.geo.index.array
    const X=skin(k,M,0,n),N=areaNormals(I,0,n,X)
    d.cloth(response.array,i)
    for(let q=0;q<X.length;q++)X[q]+=response.array[q]
    const N2=areaNormals(I,0,n,X)
    // Keep adjacent triangles. Add posed normal differences at the original GLB splits.
    for(let q=0;q<X.length;q++)dnWorld.array[q]=Math.max(-127,Math.min(127,Math.round(63*(N2[q]-N[q]))))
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
export async function capture({id,frame,preview}){
  const exp=await new Experiment().load(id,preview)
  exp.seek(frame)
  const k=exp.k,W=preview?1440:2600,H=preview?900:1440
  const board=canvas(W,H),g=board.getContext('2d'),tags=[]
  function text(t,x,y,size,color='#EEF5FE',weight=500,right=false){
    g.font=weight+' '+size+'px'+font;g.textAlign=right?'right':'left';g.fillStyle=color;g.fillText(t,x,y)
  }
  function block(level,v,x,y,w,h){
    const aa=preview?1:1.5
    exp.draw(level,v,Math.round(w*aa),Math.round(h*aa))
    backdrop(g,x,y,w,h)
    g.imageSmoothingQuality='high';g.drawImage(exp.screen,x,y,w,h)
    tags.push({level,view:v})
  }
  g.fillStyle='#101F31';g.fillRect(0,0,W,H)
  const [wide,mid,near]=views(id,frame)
  if(preview){
    block(0,wide,0,0,430,810)
    block(0,mid,437,0,488,410)
    block(0,near,931,0,488,410)
    const sign=id==='rise'?1:-1
    for(let i=0;i<2;i++)block(0,cam(sign*[27,95][i],.6,near.z,i===1?near.x:mid.x,32),437+i*494,415,488,410)
    text(id+' '+frameTag(frame),10,872,26)
  }else{
    text('基石少女   /   手腿接触对照',48,76,47,'#F2F8FF',700)
    text(names[id]+'    '+frameTag(frame),W-50,75,43,'#A8E9DF',600,true)
    text('PHYSICS RESEARCH     /     E3     /     V49     /     '+id.toUpperCase(),50,122,24,'#9CBCD5')
    text('WebGL 2 完整着装实渲     ·     同帧、同机位与光照',W-50,121,25,'#AFCCDC',500,true)
    g.fillStyle='#405570';g.fillRect(48,153,W-96,2)
    for(let i=0;i<2;i++){
      const x=48+i*1266
      text('AC'[i],x,221,38,clr[i],700)
      text(levels[i],x+50,218,32,'#EFF5FD',600)
      text('全身     /     双手     /     '+(id==='rise'?'左':'右')+'手近景',x+1238,217,26,'#ADC5DB',500,true)
      block(i,wide,x,250,576,1075)
      block(i,mid,x+590,250,648,539)
      block(i,near,x+590,803,648,522)
    }
    const angles=[wide,mid,near].map(c=>Math.round(c.yaw*360/TAU)+'°').join('    /    ')
    text('方位角     '+angles,49,1391,26,'#ACC4DB')
    text('局部窗口重算    ·    仅供接触诊断，不作服装验收',W-50,1391,26,'#ACC4DB',500,true)
  }
  const result={id,frame,W,H,preview,tags,device:k.device,revision:k.stats().revision}
  if(!preview){
    const positions=[]
    const pixels=level=>{
      exp.draw(level,near,640,480)
      if(positions.length<2)positions.push(exp.positions())
      const gl=k.gl,b=new Uint8Array(640*480*4)
      gl.readPixels(0,0,640,480,gl.RGBA,gl.UNSIGNED_BYTE,b)
      return b
    }
    const diff=(a,b)=>{let n=0;for(let i=0;i<a.length;i+=4)if(a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2]||a[i+3]!==b[i+3])n++;return n}
    const a=pixels(0),b=pixels(1),d=pixels(0)
    result.positions=positions
    result.near640x480={A_B:diff(a,b),A_return:diff(a,d)}
    check(result.near640x480.A_return===0,'reference toggle mismatch')
  }
  result.jpg=board.toDataURL('image/jpeg',preview?.85:.96).split(',')[1]
  exp.close()
  return result
}
export {views,cam,names,levels,frameTag}
// Verify the actual local, read-only viewer in an isolated page under the same host.
export async function checkUI(){
  const box=document.createElement('iframe')
  box.width=1024;box.height=800;box.src='/'
  document.body.appendChild(box)
  const wait=async pred=>{
    const t=performance.now()
    while(!pred()){
      if(performance.now()-t>15000)throw Error('viewer timeout '+(box.contentDocument?.getElementById('status')?.textContent||''))
      await new Promise(r=>setTimeout(r,95))
    }
  }
  const el=id=>box.contentDocument?.getElementById(id)
  const rows=await (await fetch('/menu')).json()
  const tests=[]
  const ready=()=>el('readout')?.textContent?.length>0&&!el('clip').disabled
  await wait(ready)
  for(const [id,f] of Object.entries(rows)){
    if(el('clip').value!==id){
      el('clip').value=id
      el('clip').dispatchEvent(new Event('change'))
      await wait(ready)
    }
    const at=f[Math.floor(f.length/2)]
    el('frame').value=f.indexOf(at);el('frame').dispatchEvent(new Event('input'))
    check(el('readout').textContent===frameTag(at),'seek '+id)
    el('cameras').children[2].click()
    const screenshots=[]
    for(const level of [0,1,0]){
      el('levels').children[level].click()
      check(el('label').textContent.startsWith('AC'[level]),'level '+id)
      const data=box.contentDocument.querySelector('canvas').toDataURL()
      check(data.length>10000,'empty renderer '+id)
      screenshots.push(data)
    }
    check(screenshots[0]===screenshots[2],'toggle did not restore A: '+id)
    el('next').click()
    check(el('readout').textContent===frameTag(at+1),'next '+id)
    el('prev').click()
    check(el('readout').textContent===frameTag(at),'prev '+id)
    tests.push({id,frame:at,prevNext:true,levels:[0,1,0],Arestored:true,distinct:new Set(screenshots).size})
  }
  return {pass:true,tests}
}


