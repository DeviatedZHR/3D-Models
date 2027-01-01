import {clamp} from './math.js'
import {Companion} from './Companion.js'
import {loadCharacter} from './CharacterLoader.js'
import {CharacterRenderer} from './CharacterRenderer.js'
import {ExpressionController} from './ExpressionController.js'
import {InteractionController} from './InteractionController.js'
import {PerformanceManager} from './PerformanceManager.js'
import {SecondaryMotion} from './SecondaryMotion.js'
export class CharacterAPI{
 constructor(canvas,options={}){
   this.canvas=canvas;this.options=options;this.mascot=!!options.mascot;this.visible=true
   this.life=new AbortController();this.gaze=null;this.frame=null;this.cam={x:0,y:0,yaw:0,pitch:.025}
   this.expression=new ExpressionController();this.setView(this.mascot?'pet':'half')
 }
 async load(){
   if(this.startup)return this.startup
   return this.startup=this.build()
 }
 async build(){
   const {manual,quality='normal',base=new URL('../assets/',import.meta.url),legacy,full}=this.options
   const {signal}=this.life,t0=performance.now()
   try{
    this.k=new CharacterRenderer(this.canvas,this.options)
    const data=await loadCharacter({base,signal,legacy,full})
    signal.throwIfAborted()
    await this.k.attach(data,base,signal,quality==='high'?'high':'normal')
    signal.throwIfAborted()
    if(legacy){await this.k.look.setFace('temporary');this.k.settings.retro=true}
    this.secondary=new SecondaryMotion(data.metadata)
    this.perf=new PerformanceManager(this.canvas,signal,dt=>this.step(dt))
    this.perf.quality=quality;this.perf.manual=manual
    this.input=new InteractionController(this,signal)
    this.actor=new Companion(this.k.motion.frameBase,this.perf.reduced.matches)
    this.step(0);this.readyMs=performance.now()-t0
    this.perf.start();return this
   }catch(e){this.dispose();throw e}
 }
 setView(name){
   const [span,z]=({full:[2.14,.727],half:[1.06,1.216],face:[.466,1.483],eye:[.254,1.49],pet:[1.91,.844]})[name]
   Object.assign(this.cam,{span,z});this.view=name;return this
 }
 zoom(x){
   const c=this.cam;c.span=clamp(c.span*x,.18,2.6)
   c.z=clamp(1.684-.425*c.span,.78,1.50);return this
 }
 play(key){
   const name=key.toLowerCase();this.frame=null
   if(name==='wave'||name==='bow')this.actor.arm(name)
   else if(name==='idle'){this.actor.pending=null;this.setExpression('neutral');this.lookAt(null)}
   else if(name==='lookat')this.lookAt(null)
   else this.setExpression(name)
   return this
 }
 setExpression(k){this.expression.set(k.toLowerCase());this.frame=null;return this}
 lookAt(x,y){this.gaze=x==null?null:{x:clamp(x,-1,1),y:clamp(y,-1,1),active:true};return this}
 setSpeaking(b){this.expression.speaking=!!b;this.expression.viseme=null;return this}
 setViseme(v){this.expression.viseme=v;return this}
 touch(k,s=1){this.frame=null;this.actor.touch(k,s);return this}
 setVisible(b){
   this.canvas.hidden=!(this.visible=!!b)
   if(this.perf){this.perf.visible=this.visible;this.perf.wake()}return this
 }
 async setQuality(q){
   if(!['normal','high','low'].includes(q))throw RangeError(q)
   this.perf.quality=q
   await this.k.look.qualityTo(q==='high'?q:'normal');return this
 }
 sample(f){
   if(f!=null&&(!Number.isFinite(f)||f<this.k.data.metadata.start||f>this.k.data.metadata.end))throw RangeError('Frame '+f)
   this.frame=f;return this
 }
 step(dt=1/60){
   const {k,cam:c,perf,actor:a,canvas:cv,options:o}=this
   const dpr=perf.dpr(),w=o.width||Math.round(cv.clientWidth*dpr),h=o.height||Math.round(cv.clientHeight*dpr)
   if(!w||!h||!this.visible)return
   k.size(w,h)
   const state=this.input.sample();perf.busy=!!(state.active||a.gesture||a.reaction||this.expression.speaking)
   a.calm=perf.reduced.matches
   let m
   if(this.frame!=null)m=k.motion.raw(this.frame)
   else{
     const slices=Math.max(1,Math.ceil(dt*50))
     for(let i=0;i<slices;i++){
       m=a.step(dt/slices,state)
       this.expression.step(dt/slices,a.clock,m)
       this.secondary.step(m,a.calm,dt/slices)
     }
   }
   this.pose=m
   const lift=a.gesture?.name==='wave'&&this.frame==null?m.action:0
   const view={...c,span:Math.max(c.span,(this.mascot ? .50:this.view==='full'?1.01:this.view==='half'? .76:.32)*h/w)}
   // Keep the complete reach in frame; raw comparison and reference cameras stay fixed.
   if(!o.manual&&lift&&['half','full','pet'].includes(this.view)&&c.span>.85){
     view.z+=lift*(this.view==='half'? .11:.125)
     view.span+=lift*(this.view==='half'? .31:.16)
   }
   k.render(view,m);this.input.anchor(k,view)
   this.lastView=view
   if(o.onFrame)o.onFrame(this)
   return this
 }
 stats(){return {...this.k.stats(),assets:this.k.data.stats,readyMs:this.readyMs,fps:this.perf.fps,cpuMs:this.k.cpuMs,animMs:this.k.animMs}}
 dispose(){
   if(this.life.signal.aborted)return
   this.life.abort();this.k?.dispose()
   this.k=this.input=this.actor=this.pose=this.perf=this.startup=this.secondary=null
 }
}
