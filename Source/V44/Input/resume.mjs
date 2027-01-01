// Reproducible scheduling test; synthetic visibility events, real production tick code. No GPU.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {PerformanceManager} from '../Site/src/PerformanceManager.js'
import {SecondaryMotion} from '../Site/src/SecondaryMotion.js'
import {createMotion} from '../Site/src/AnimationController.js'
import {Companion} from '../Site/src/Companion.js'
import {loadCharacter} from '../Site/src/CharacterLoader.js'
const here=n=>new URL(n,import.meta.url)
globalThis.fetch=async u=>new Response(fs.readFileSync(u))
const obj=await loadCharacter({base:here('../Site/assets/')}),res=[]
globalThis.matchMedia=()=>({matches:false})
globalThis.IntersectionObserver=class{observe(){}disconnect(){}}
globalThis.cancelAnimationFrame=()=>{}
globalThis.document=new EventTarget()
let tick
globalThis.requestAnimationFrame=fn=>{tick=fn;return 1}
for(const hz of [30,60,120]){
 const sec=new SecondaryMotion(obj.metadata),motion=createMotion(obj),actor=new Companion(motion.frameBase)
 const step=t=>{
   let m
   const n=Math.max(1,Math.ceil(t*50))
   for(let k=0;k<n;k++){
     m=actor.step(t/n,{x:actor.clock<.43?-1:1,y:-.5,active:true,drag:0,pull:0})
     sec.step(m,false,t/n)
   }
   return m
 }
 const abort=new AbortController()
 const perf=new PerformanceManager({},abort.signal,step)
 perf.start()
 for(let i=0;i<hz*.65;i++)tick(1e3+1e3*i/hz)
 actor.arm('wave');tick(1e3+1e3*Math.ceil(hz*.65)/hz)
 const before=actor.clock
 document.hidden=true;document.dispatchEvent(new Event('visibilitychange'))
 tick(2e3);const hidden=actor.clock
 document.hidden=false;document.dispatchEvent(new Event('visibilitychange'))
 tick(12e3);const resumed=actor.clock
 assert.equal(hidden,before);assert(Math.abs(resumed-before-1/60)<1e-8)
 abort.abort()
 // Inject a cancellation early for an isolated test of the residual solver.
 // The UI itself queues a second motion until the first is complete.
 actor.gesture=null;let m=step(1/hz)
 const interruptedFlow=m.flow
 actor.arm('bow');m=step(1/hz);const next=m.flow
 for(let j=0;j<hz*.6;j++)m=step(1/hz)
 assert.equal(m.flow,0)
 res.push({hz,clockBeforeHidden:before,hidden,firstResumedStep:resumed-before,interruptedFlow,nextFlow:next,flowAtBody:m.flow})
}
fs.writeFileSync(here('Resume.json'),JSON.stringify(res,null,2));console.log(res)