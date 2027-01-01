import {mix,clamp} from './math.js'
// Shared eyelid ownership: authored blink, reflex and deliberate closure use max, never addition.
export class ExpressionController {
 constructor(){this.values={};this.set('neutral');this.speaking=false}
 set(name){
  const choices={neutral:{},smile:{smile:.63},happy:{happy:1,smile:.96,closure:1},thinking:{doubt:.93,brow:.48},surprised:{surprise:1,brow:.86},serious:{brow:-1},closed:{closure:1},left:{left:1},right:{right:1}}
  if(!Object.hasOwn(choices,name))throw RangeError(name)
  this.target=choices[name];this.name=name
 }
 step(dt,t,m){
   const v=this.values
   for(const k of ['smile','doubt','happy','surprise','brow','closure','left','right']){
    v[k]=mix(v[k]||0,this.target[k]||0,1-Math.exp(-dt*(['closure','left','right'].includes(k)?24:13)))
    if(Math.abs(v[k]-(this.target[k]||0))<.001)v[k]=this.target[k]||0
   }
   m.happy=Math.max(v.happy,m.happy);m.excited=Math.max(v.surprise,m.excited);m.curious=Math.max(m.curious,v.doubt)
   m.face[0]=Math.max(m.face[0],v.smile);m.face[1]=clamp(m.face[1]+v.brow,-1,1)
   m.eyes[0]=Math.max(m.eyes[0],v.closure,v.left);m.eyes[1]=Math.max(m.eyes[1],v.closure,v.right)
   // Settle the residue of the procedural spring after deliberate closure.
   for(let side=0;side<2;side++)if(m.eyes[side]<1e-5)m.eyes[side]=0
   const syllable=Math.max(0,.46+.44*Math.sin(t*16)+.12*Math.sin(t*27))
   const dev=this.speaking?{aa:syllable*.42,ee:Math.max(0,.25*Math.sin(t*7)),oh:(1-syllable)*.21}:{}
   const target=this.viseme||dev;m.visemes={}
   for(const k of ['aa','ee','oh'])m.visemes[k]=v[k]=mix(v[k]||0,clamp(+target[k]||0,0,1),1-Math.exp(-24*dt))
 }
}
