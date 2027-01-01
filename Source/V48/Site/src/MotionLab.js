import {CharacterRenderer} from './CharacterRenderer.js'
import {loadLabModel} from './CharacterLoader.js'
import {LabLayers,parseLayers,sampleBones} from './LabTracks.js'
import {LabOverlay} from './LabOverlay.js'
import {clamp,ease} from './math.js'

export class MotionLab{
 constructor(canvas,opts={}){
   this.canvas=canvas;this.opts=opts;this.flags={pose:true,collision:true,plus:false,bones:false,colliders:false,support:false,wire:false,triangles:false,faceSide:false,layer:'full',joint:-1,v46:false,v47:false}
   this.life=new AbortController();this.serial=0;this.frame=0
   this.cam={x:0,y:0,yaw:0,pitch:.025,z:.83,span:2.03,trackRoot:true}
   this.folder=opts.moves?'moves':opts.cross?'cross':'lab'
   this.base=new URL('../assets/',import.meta.url)
   this.history=[];this.gpu=[];this.pending=[]
 }
 async read(name,folder=this.folder){
   const res=await fetch(new URL(folder+'/'+name,this.base),{signal:this.life.signal})
   if(!res.ok)throw Error('缺失文件 '+name)
   const buf=await res.arrayBuffer()
   if(name.endsWith('.json'))return JSON.parse(new TextDecoder().decode(buf))
   return new Uint8Array(buf)[0]===31?new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():buf
 }
 async load(){
   const k=this.k=new CharacterRenderer(this.canvas,{capture:this.opts.capture??!!this.opts.manual,aa:this.opts.aa!==false})
   const [clips,data]=await Promise.all([this.read('clips.json'),loadLabModel(this.base,this.life.signal)])
   this.clips=clips
   if(this.opts.catalog){
     const combined=await Promise.all(['cross','moves','trial'].map(async folder=>
       (await this.read('clips.json',folder)).map(c=>({...c,folder}))))
     this.clips=[...clips,...combined.flat()]
   }
   else if(this.folder==='lab'){
     const trial=await this.read('clips.json','trial')
     this.clips=[...clips,...trial.map(c=>({...c,folder:'trial'}))]
   }
   await k.attach(data,this.base,this.life.signal,'normal')
   // Lab always uses unmodified bind vertices and independent post-skin attributes.
   k.motion.deform=()=>data.rigData.delta
   this.layers=new LabLayers(k);this.debug=new LabOverlay(k)
   k.contact=()=>this.layerBytes
   this.rig=data.metadata.rig;this.anim=data.rigData.anim
   this.timer=k.gl.getExtension('EXT_disjoint_timer_query_webgl2')
   return this
 }
 async select(id,seconds=.42){
   const spec=this.clips.find(c=>c.id===id)
   if(!spec)throw Error('未知动作 '+id)
   const token=++this.serial
   const next={...spec}
   await Promise.all(['anim',...spec.parts].map(async key=>{
     const data=await this.read(id+(key==='anim'?'':'-'+key)+'.gz',spec.folder||this.folder)
     if(key==='anim'||key==='caps'){
       next[key]=new Float32Array(data)
       if(key==='anim'&&next[key].length!==this.anim.length*spec.frames)throw Error('骨骼帧长度不匹配')
       if(key==='caps'&&next[key].length%(spec.frames*7))throw Error('碰撞体长度不匹配')
     }else if(key==='body')next.body=this.k.support.decode(data,spec.frames)
     else next[key]=parseLayers(data,spec.frames,this.k.data.metadata.n,key)
   }))
   if(this.serial!==token)return false
   const frozen=async (version,list)=>{
     const data={pose:next.pose,collision:next.collision,caps:next.caps,body:version==='v47'?next.body:null}
     await Promise.all(list.map(async key=>{
       const buf=await this.read(id+'-'+key+'.gz',version)
       data[key]=key==='body'?this.k.support.decode(buf,spec.frames):key==='caps'?new Float32Array(buf):parseLayers(buf,spec.frames,this.k.data.metadata.n,key)
     }))
     return data
   }
   if(spec.before)next.previous=await frozen('v47',spec.before)
   if(spec.reference!==null){
     next.reference={pose:next.pose,collision:next.collision,caps:next.caps}
     await Promise.all((spec.reference||['pose','collision','caps']).map(async key=>{
       const buf=await this.read(id+'-'+key+'.gz','v46')
       next.reference[key]=key==='caps'?new Float32Array(buf):parseLayers(buf,spec.frames,this.k.data.metadata.n,key)
     }))
   }
   if(this.serial!==token)return false
   if(this.flags.v46&&!next.reference)this.flags.v46=false
   if(this.flags.v47&&!next.previous)this.flags.v47=false
   this.blend=this.take&&seconds>0?this.snapshot(seconds):null
   this.take=next;this.frame=0;this.resetStats()
   return this.render()
 }
 snapshot(duration){
   return {body:this.k.support.snapshot(),pose:this.anim.slice(),layers:this.layers.snapshot(),caps:this.debug.caps?.slice(),elapsed:0,duration}
 }
 resetStats(){
   this.history.length=this.gpu.length=0
   for(const q of this.pending)this.k.gl.deleteQuery(q)
   this.pending.length=0;this.last=0
 }
 camera(opts){Object.assign(this.cam,opts);return this.render()}
 overlay(opts){Object.assign(this.flags,opts);return this.render()}
 mode(name){
   if(!['raw','auto','plus','v46','v47'].includes(name))throw Error('未知模式 '+name)
   this.blend=null
   if(name==='v46'&&this.take&&!this.take.reference)throw Error('没有匹配的 V46 轨道')
   if(name==='v47'&&this.take&&!this.take.previous)throw Error('没有匹配的 V47 轨道')
   Object.assign(this.flags,{v46:name==='v46',v47:name==='v47',pose:name!=='raw',collision:name!=='raw',plus:name==='plus'})
   return this.render()
 }
 seek(f){
   if(!Number.isFinite(f))throw Error('帧号无效')
   this.frame=clamp(f,0,this.take.frames-1);this.blend=null
   return this.render()
 }
 step(seconds,loop=false){
   if(!Number.isFinite(seconds)||seconds<0)throw Error('时间步无效')
   if(this.blend&&(this.blend.elapsed+=seconds)>=this.blend.duration-1e-9)this.blend=null
   this.frame+=seconds*this.take.fps
   if(loop&&this.frame>=this.take.frames){
     this.blend=this.snapshot(Math.min(.34,.28*this.take.frames/this.take.fps));this.frame%=this.take.frames
   }else this.frame=Math.min(this.frame,this.take.frames-1)
   return this.render()
 }
 render(){
   const {take,flags,blend,canvas,k,opts}=this
   if(!take)return this
   const start=performance.now(),g=k.gl,ext=this.timer
   if(ext){
     if(g.getParameter(ext.GPU_DISJOINT_EXT))this.resetStats()
     while(this.pending.length&&g.getQueryParameter(this.pending[0],g.QUERY_RESULT_AVAILABLE)){
       const q=this.pending.shift();this.gpu.push(g.getQueryParameter(q,g.QUERY_RESULT)/1e6);g.deleteQuery(q)
       if(this.gpu.length>240)this.gpu.shift()
     }
   }
   const dpr=Math.min(window.devicePixelRatio||1,1.65)
   const W=opts.w||Math.max(1,Math.round(canvas.clientWidth*dpr)),H=opts.h||Math.max(1,Math.round(canvas.clientHeight*dpr))
   k.size(W,H)
   const a=Math.floor(this.frame),b=Math.min(a+1,take.frames-1),t=this.frame-a,u=blend?ease(blend.elapsed/blend.duration):1
   sampleBones(this.rig,take.anim,a,b,t,this.anim,blend?.pose,u)
   const current=flags.v46?take.reference:flags.v47?take.previous:take
   k.support.show(true,flags.support,flags.wire?(flags.triangles?2:1):0,flags.layer,flags.joint,flags.v46,flags.faceSide)
   k.support.apply(flags.pose?current.body:null,a,b,t,blend?.body,u)
   this.layerBytes=this.layers.apply(current,flags,a,b,t,blend?.layers,u)
   this.debug.update((flags.v46||flags.v47)?{...take,caps:current.caps}:take,a,b,t,blend?.caps,u,this.anim,flags.bones,flags.colliders)
   const m={raw:true,lab:true,take:[0,0,0],balance:[0,0],eyes:[0,0]}
   const q=ext&&this.pending.length<24?g.createQuery():null
   if(q)g.beginQuery(ext.TIME_ELAPSED_EXT,q)
   try{this.matrices=k.render(this.cam,m)}
   finally{if(q){g.endQuery(ext.TIME_ELAPSED_EXT);this.pending.push(q)}}
   const end=performance.now()
   this.cpuMs=end-start
   const interval=start-this.last
   if(this.last&&interval>0)this.history.push([interval,this.cpuMs,this.layers.cost.pose,this.layers.cost.collision])
   this.last=start;if(this.history.length>240)this.history.shift()
   this.onRender?.(this)
   return this
 }
 stats(){
   const hist=this.history,N=hist.length
   const mean=xs=>xs.length?xs.reduce((a,b)=>a+b,0)/xs.length:null
   const dt=hist.map(a=>a[0]).sort((a,b)=>a-b)
   return {fps:N?1000/mean(dt):0,p95:dt[Math.ceil(.95*N)-1],p99:dt[Math.ceil(.99*N)-1],
     cpu:mean(hist.map(a=>a[1])),gpu:mean(this.gpu),gpuSamples:this.gpu.length,frames:N,
     pose:mean(hist.map(a=>a[2])),collision:mean(hist.map(a=>a[3])),...this.k.stats()}
 }
 dispose(){
   this.serial++;this.life.abort();this.resetStats()
   this.debug?.dispose();this.k?.dispose();this.take=this.blend=null
 }
}



