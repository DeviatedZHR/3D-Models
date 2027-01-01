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

 const records=[]
 const collect=(hz,arm,path,n)=>{
   const motion=createMotion(obj),actor=new Companion(motion.frameBase),sec=new SecondaryMotion(meta)
   actor.nextBlink=1e5
   const dt=1/hz,nsub=Math.ceil(dt*50),h=dt/nsub
   const step=t=>{
     let m
     const [x,y]=path(t)
     for(let i=0;i<nsub;i++){
       m=actor.step(h,{x,y,active:true,drag:0,pull:0,near:false})
       sec.step(m,false,h)
     }
     return m
   }
   const shot=(m,sw)=>{
     let x=new Float64Array(points.length*3)
     ring(m,motion.poseMatrices(sw?m:{...m,disableSecondary:true,skin:null}),motion.deform(m),x)
     return x
   }
   const f0=Math.round(hz*(.45+n*.025))
   let m
   for(let i=0;i<f0;i++)m=step(i*dt)
   const x0=shot(m,true),y0=shot(m,false),flow=m.flow
   actor.arm(arm);m=step(f0*dt)
   const x1=shot(m,true),y1=shot(m,false)
   const felt=diff(x0,x1)
   for(let k=0;k<x1.length;k++){x1[k]-=y1[k];x0[k]-=y0[k]}
   return {sec:f0/hz,before:flow,after:m.flow,delta:felt.mm,incr:diff(x0,x1).mm,id:felt.who}
 }
 for(const [name,path] of Object.entries({
  x:t=>[t<.45?-1:1,0],
  rising:t=>t<.45?[-1,-1]:[1,1],
  fall:t=>t<.45?[1,1]:[-1,-1],
  multi:t=>[Math.sin(23*t),Math.cos(18*t)],
  jitter:t=>[t<.25?0:t<.39?-1:t<.50?1:t<.65?-1:1,t<.35?1:-.3]
 })){
  for(const hz of [30,60,120]) for(const arm of ['wave','bow'])for(let n=0;n<=16;n++)records.push({name,hz,arm,n,...collect(hz,arm,path,n)})
 }
 out[ver]=records
}
for(const hz of [30,60,120])for(const v of [43,44]){
 const rr=out[v].filter(r=>r.hz===hz),n=rr.length
 const pct=(k,p)=>rr.map(x=>x[k]).sort((a,b)=>a-b)[Math.ceil(n*p)-1].toFixed(3)
 console.log(v,hz,n,pct('delta',.95),pct('delta',1),pct('incr',.95),pct('incr',1))
}
fs.writeFileSync(here('Sweep.json'),JSON.stringify(out))