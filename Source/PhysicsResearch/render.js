import {CharacterRenderer} from './src/CharacterRenderer.js'
import {loadCharacter} from './src/CharacterLoader.js'
import {MotionLab} from './src/MotionLab.js'

const TAU=2*Math.PI
const names={legacy:'单手挥手',soft:'轻柔步行',happy:'开心鞠躬',guide:'侧移跨身 · 合成',overhead:'双腕过头 · 合成'}
const levels=['原始回放','接条锚定','联合约束']
const clr=['#B8CAE1','#FFCF8F','#84E4D1']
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
export class Experiment{
  constructor(){this.screen=canvas(100,100)}
  async load(id,preview=false){
    this.close()
    this.id=id
    this.frames=(await (await get('/menu')).json())[id]
    check(this.frames,'clip missing')
    const opts={manual:true,capture:true,aa:true,catalog:true,w:200,h:200}
    if(id==='legacy'){
      const k=this.k=new CharacterRenderer(this.screen,opts)
      const base=new URL('/assets/',location.href),signal=new AbortController().signal
      const data=await loadCharacter({full:'turn',signal,base})
      await k.attach(data,base,signal,'high')
    }else{
      const lab=this.lab=await new MotionLab(this.screen,opts).load()
      this.k=lab.k;lab.timer=null
      await this.k.look.qualityTo('high')
      await lab.select(id,0)
    }
    const m=this.k.data.metadata
    this.parts=[m.objs.Game_0938,m.objs.Game_0939]
    this.stride=this.parts.reduce((s,[i,n])=>s+n*3,0)
    this.packet=new Int16Array(await (await get('/packet/'+id)).arrayBuffer())
    check(preview||this.packet.length===this.frames.length*this.stride*2,'wrong packet count')
    this.preview=preview
    return this
  }
  close(){
    if(this.lab)this.lab.dispose()
    else this.k?.dispose()
    this.lab=this.k=null;this.stash=null
  }
  restore(){
    if(!this.stash)return
    const A=this.k.geo.attributes
    for(const [j,part] of this.stash.entries()){
      A.response.array.set(part.P,part.off)
      A.dnWorld.array.set(part.N,part.off)
    }
    for(const row of [A.response,A.dnWorld]){row.clearUpdateRanges();row.needsUpdate=true}
  }
  seek(f){
    this.restore()
    const k=this.k
    this.frame=f
    const ix=this.frames.indexOf(f)
    check(ix>=0,'Frame out of range')
    if(this.lab){
      this.lab.seek(f-1)
      this.m={raw:true,lab:true,take:[0,0,0],balance:[0,0],eyes:[0,0]}
    }else{this.m=k.motion.raw(f)}
    const M=k.render(cam(0,2,.85),this.m)
    const {response,dnWorld}=k.geo.attributes
    this.stash=this.parts.map(([start,n])=>{
      const off=3*start,end=off+n*3
      const X=skin(k,M,start,n)
      return {off,P:response.array.slice(off,end),N:dnWorld.array.slice(off,end),X,N0:areaNormals(k.geo.index.array,start,n,X)}
    })
    this.first=ix*this.stride*2
  }
  draw(level,view,w,h){
    const k=this.k,{response,dnWorld}=k.geo.attributes
    this.restore()
    let peak=0,points=0
    if(level!==0){
      check(!this.preview,'unavailable in preview')
      let q=this.first+(level-1)*this.stride
      for(const [j,[start,n]] of this.parts.entries()){
        const S=this.stash[j],Q=S.X.slice()
        for(let p=0;p<Q.length;p+=3){
          const d=Math.hypot(this.packet[q+p],this.packet[q+p+1],this.packet[q+p+2])
          if(d>0)points++
          peak=Math.max(peak,d)
        }
        for(let p=0;p<Q.length;p++){
          const d=this.packet[q++]*1e-5
          Q[p]+=d;response.array[S.off+p]+=d
        }
        const N=areaNormals(k.geo.index.array,start,n,Q)
        for(let p=0;p<N.length;p++){
          const add=Math.round((N[p]-S.N0[p])*63)
          dnWorld.array[S.off+p]=Math.min(127,Math.max(-127,S.N[p]+add))
        }
      }
      check(q===this.first+level*this.stride,'vertex count')
    }
    k.size(w,h)
    k.render(view,this.m)
    check(k.gl.getError()===k.gl.NO_ERROR,'WebGL render failed')
    return {peak_add_mm:peak*.01,vertices:points}
  }
}
function backdrop(g,x,y,w,h){
  const f=g.createLinearGradient(x,y,x+w*.35,y+h)
  f.addColorStop(0,'#506981'); f.addColorStop(.52,'#314B65'); f.addColorStop(1,'#253B52')
  g.fillStyle=f; g.fillRect(x,y,w,h)
}
const views=id=>id==='legacy'?[cam(16,2.04,.923),cam(38,.842,1.386,-.025),cam(90,.387,1.337,-.141)]:[cam(18,1.99,.824,-.045),cam(14,.9,1.257),cam(70,.393,1.249,-.13)]
export async function capture({id,frame,preview}){
  const exp=await new Experiment().load(id,preview)
  exp.seek(frame)
  const k=exp.k, W=preview?1200:2480,H=preview?825:1430
  const board=canvas(W,H),g=board.getContext('2d')
  const tags=[]
  function text(t,x,y,size,color='#EEF5FE',weight=500,right=false){
    g.font=weight+' '+size+'px'+font;g.textAlign=right?'right':'left';g.fillStyle=color;g.fillText(t,x,y)
  }
  function block(level,v,x,y,w,h){
    const aa=preview?1:1.5
    const info=exp.draw(level,v,Math.round(w*aa),Math.round(h*aa))
    backdrop(g,x,y,w,h)
    g.imageSmoothingQuality='high';g.drawImage(exp.screen,x,y,w,h)
    tags.push({level,view:v,...info})
  }
  g.fillStyle='#101F31';g.fillRect(0,0,W,H)
  const [wide,mid,near]=views(id)
  if(preview){
    for(let i=0;i<4;i++){
      const angle=[0,38,70,90][i]
      block(0,cam(angle,wide.span,wide.z),i*300,0,295,425)
      block(0,cam(angle,.5,1.32,-.18),i*300,430,295,364)
      text(angle+'°',i*300+8,817,18)
    }
  }else{
    text('基石少女   /   袖根接缝对照',48,77,48,'#F2F8FF',700)
    text(names[id]+'    '+frameTag(frame),W-50,76,42,'#A8E9DF',600,true)
    text('PHYSICS RESEARCH     /     V49     /     '+id.toUpperCase(),50,122,24,'#9CBCD5',500)
    text('同一骨骼姿态、相机与光照     ·     WebGL 2 完整着装实渲',W-50,121,25,'#AFCCDC',500,true)
    g.fillStyle='#405570';g.fillRect(48,153,W-96,2)
    text('全身参考   /   E0',48,219,30,'#B8CAE1',600)
    block(0,wide,48,253,540,1064)
    for(let i=0;i<3;i++){
      const x=614+610*i
      text('E'+i,x,221,36,clr[i],700)
      text(levels[i],x+77,218,31,'#EFF5FD',600)
      block(i,mid,x,253,592,572)
      block(i,near,x,841,592,476)
    }
    text('上排  '+Math.round(mid.yaw/TAU*360)+'°     /     下排  '+Math.round(near.yaw/TAU*360)+'°',49,1383,26,'#ACC4DB')
    text('局部实验    ·    仅比较 V49 冻结模型',W-50,1383,26,'#ACC4DB',500,true)
  }
  const result={id,frame,W,H,preview,tags,device:k.device,revision:k.stats().revision}
  if(!preview){
    const positions=[]
    const pixels=level=>{
      exp.draw(level,near,640,480)
      const matrices=k.look.palette.image.data
      positions.push([938,939,943].map(key=>{
        const [offset,n]=k.data.metadata.objs['Game_0'+key]
        return Array.from(skin(k,matrices,offset,n))
      }))
      const gl=k.gl,b=new Uint8Array(640*480*4)
      gl.readPixels(0,0,640,480,gl.RGBA,gl.UNSIGNED_BYTE,b)
      return b
    }
    const diff=(a,b)=>{let n=0;for(let i=0;i<a.length;i+=4)if(a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2]||a[i+3]!==b[i+3])n++;return n}
    const a=pixels(0),b=pixels(1),c=pixels(2),d=pixels(0)
    result.positions=positions.slice(0,3)
    result.near640x480={E0_E1:diff(a,b),E0_E2:diff(a,c),E1_E2:diff(b,c),E0_return:diff(a,d)}
    check(result.near640x480.E0_return===0,'reference toggle mismatch')
  }
  result.jpg=board.toDataURL('image/jpeg',.955).split(',')[1]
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
    const at=(id==='legacy'?749:Math.floor((f[0]+f[f.length-1])/2))
    el('frame').value=f.indexOf(at);el('frame').dispatchEvent(new Event('input'))
    check(el('readout').textContent===frameTag(at),'seek '+id)
    el('cameras').children[2].click()
    const screenshots=[]
    for(const level of [0,1,2,0]){
      el('levels').children[level].click()
      check(el('label').textContent.startsWith('E'+level),'level '+id)
      const data=box.contentDocument.querySelector('canvas').toDataURL()
      check(data.length>10000,'empty renderer '+id)
      screenshots.push(data)
    }
    check(screenshots[0]===screenshots[3],'toggle did not restore E0: '+id)
    el('next').click()
    check(el('readout').textContent===frameTag(at+1),'next '+id)
    el('prev').click()
    check(el('readout').textContent===frameTag(at),'prev '+id)
    tests.push({id,frame:at,prevNext:true,levels:[0,1,2,0],E0restored:true,distinct:new Set(screenshots).size})
  }
  return {pass:true,tests}
}
