// Run the actual shipping controller and web skinning matrices at fixed simulation steps.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
const out={},here=s=>new URL(s,import.meta.url)
globalThis.fetch=async u=>new Response(fs.readFileSync(u))
for(const ver of [43,44]){
 const src=s=>import(here('../../V'+ver+'/Site/src/'+s+'.js'))
 const {loadCharacter}=await src('CharacterLoader'),obj=await loadCharacter({base:here('../../V'+ver+'/Site/assets/')})
 const {createMotion}=await src('AnimationController'), {Companion}=await src('Companion'),{SecondaryMotion}=await src('SecondaryMotion')
 const {metadata:meta,V,I}=obj, F=new Float32Array(V.buffer,V.byteOffset,V.byteLength/4),W=new Uint16Array(V.buffer,V.byteOffset,V.byteLength/2)
 const points=[...new Set(meta.draw.filter(x=>[30,38,32].includes(x.slot)).flatMap(x=>Array.from(I.subarray(x.start,x.start+x.count))))]
 const ring=(m,M,d,out)=>{
   for(let i=0;i<points.length;i++){
     const k=points[i],x=F[9*k]+d[k*3],y=F[9*k+1]+d[3*k+1],z=F[9*k+2]+d[3*k+2]
     for(let j=0;j<3;j++){
       let a=0;for(let b=0;b<4;b++){
         let q=16*V[36*k+24+b]+j
         a+=W[k*18+14+b]*(M[q]*x+M[q+4]*y+M[q+8]*z+M[q+12])
       }
       out[3*i+j]=a*1e3/65535
     }
   }
 }
 const diff=(x,y)=>{
  let max=0,who=-1
  for(let j=0;j<x.length;j+=3){const d=(x[j]-y[j])**2+(x[j+1]-y[j+1])**2+(x[j+2]-y[j+2])**2;if(d>max){who=points[j/3];max=d}}
  return {mm:Math.sqrt(max),who}
 }
 let seed=4422;Math.random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 function test(hz,arm,mode='idle'){
   const motion=createMotion(obj),actor=new Companion(motion.frameBase),sec=new SecondaryMotion(meta)
   const dt=1/hz,nsub=Math.ceil(dt*50),h=dt/nsub
   sec.mode=mode
   const pose=o=>actor.step(h,{x:o,y:o*.75,active:true,drag:0,pull:0,near:false})
   let maxTip=0,maxActiveTip=0,maxSwitch=0,maxVelocity=0,maxBody=0,prevIdle=true,last=null,peakVertex=-1
   const events=[],p=()=>new Float64Array(points.length*3)
   let old=p(),now=p(),oldRes=p(),res=p(),base=p()
   for(let frame=0;frame<hz*10;frame++){
      let t=frame*dt,m
      if(frame===hz)actor.arm(arm)
      if(frame===Math.round(hz*1.2))actor.arm(arm==='wave'?'bow':'wave')
      if(frame===Math.round(hz*1.4))actor.arm(arm)
      const tracking=t<.85?-1:t<2?1:t<7?-.8:t<8.5?1:-1
      for(let j=0;j<nsub;j++){
        m=pose(tracking);sec.step(m,false,h)
      }
      const idle=m.take[0]===719&&m.take[1]===719
      const tip=Math.abs(m.tip?.angle||0)
      maxTip=Math.max(maxTip,tip)
      if(m.action>.6)maxActiveTip=Math.max(maxActiveTip,tip)
      const d=motion.deform(m)
      ring(m,motion.poseMatrices(m),d,now)
      ring(m,motion.poseMatrices({...m,skin:null,disableSecondary:true}),d,base)
      for(let j=0;j<res.length;j++)res[j]=now[j]-base[j]
      const jump=diff(now,old),residual=diff(res,oldRes)
      if(idle!==prevIdle){
        events.push({frame,t,kind:actor.gesture?.name||'idle',...jump,residualMM:residual.mm,flow:m.flow,prevFlow:last?.flow})
        if(jump.mm>maxSwitch){maxSwitch=jump.mm;peakVertex=jump.who}
      }
      if(frame>0){maxVelocity=Math.max(maxVelocity,residual.mm);maxBody=Math.max(maxBody,jump.mm)}
      prevIdle=idle;last=m
      ;[old,now]=[now,old];[oldRes,res]=[res,oldRes]
   }
   return {arm,hz,mode,n:points.length,maxSwitch,peakVertex,maxVelocity,maxBody,maxTip,maxActiveTip,events}
 }
 const trials=out[ver]=[]
 for(const hz of [30,60,120])for(const arm of ['wave','bow'])trials.push(test(hz,arm))
 if(ver===44)for(const hz of [30,60,120])trials.push(test(hz,'wave','tip-test'))
}
fs.writeFileSync(here('Secondary.json'),JSON.stringify(out,null,1))
for(const ver of [43,44])for(const t of out[ver])console.log(ver,t.arm,t.hz,t.mode,t.maxSwitch.toFixed(3),t.events.map(x=>x.mm.toFixed(3)),t.maxTip.toFixed(4),t.maxActiveTip)
