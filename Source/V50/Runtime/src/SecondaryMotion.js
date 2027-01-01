import {advanceAxis} from './Companion.js'
// Only the residual at take-over is propagated; a playing take admits no fresh idle forcing.
export class SecondaryMotion{
 constructor(meta){
   this.chains={}
   for(const [k,r]of Object.entries({hair:/^Hair_/,skirt:/Drape_|clothes_yifu/,fabric:/Silk_|Scarf|Ribbon|Wing/,sleeve:/Sleeve|Cuff/i}))
    this.chains[k]=meta.rig.filter(b=>r.test(b.name)).map(b=>b.name)
   this.mode='idle'
   this.tipIndex=meta.rig.findIndex(b=>b.name==='Hair_TempleL_0_3')
   this.tip={q:0,v:0}
   this.channels=Array.from({length:3},()=>({q:0,v:0,p:0,u:0}))
   this.idle=true
   this.elapsed=1
 }
 step(m,calm,h=1/60){
   const idle=m.take[0]===719&&m.take[1]===719
   const allow=!calm&&!m.raw&&this.mode!=='off'
   const dt=Math.min(.05,Math.max(1e-5,h))
   if(idle!==this.idle){
     for(const a of this.channels){a.p=a.q;a.u=a.v}
     this.elapsed=0;this.idle=idle
   }
   this.elapsed+=dt
   const t=this.elapsed,fall=.31,rise=.38
   const u=Math.min(1,t/(idle?rise:fall)),z=u*u*u*(10+u*(-15+6*u))
   const omega=18,decay=Math.exp(-omega*t)*(1-z)
   const axis=m.p.Head?.[2]||0
   const trial=this.mode==='tip-test'&&idle&&allow&&this.tipIndex>=0
   if(trial){
     const lag=advanceAxis(this.tip,axis,dt,15,.77)-axis
     m.tip={index:this.tipIndex,angle:.035*Math.tanh(4.3*lag)}
   }else{this.tip.q=axis;this.tip.v=0}
   const drive=[m.flow,m.balance[1],m.tip?.angle||0]
   for(let j=0;j<3;j++){
     const a=this.channels[j]
     // V44: preserve pose and velocity at the switch, then converge to zero with zero end slope.
     const x=allow?((a.p+(a.u+omega*a.p)*t)*decay+(idle?z*drive[j]:0)):0
     a.v=(x-a.q)/dt;a.q=x
   }
   m.flow=this.channels[0].q
   m.balance[1]=this.channels[1].q
   if(this.channels[2].q)m.tip={index:this.tipIndex,angle:this.channels[2].q}
   m.disableSecondary=!allow||(!idle&&u>=1)
 }
}
