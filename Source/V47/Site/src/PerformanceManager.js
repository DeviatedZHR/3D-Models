export class PerformanceManager{
 constructor(canvas,signal,step){
   this.visible=this.inView=true;this.quality='normal';this.frames=0;this.fps=0;this.scale=1
   this.reduced=matchMedia('(prefers-reduced-motion: reduce)')
   this.phone=matchMedia('(pointer:coarse)');this.canvas=canvas
   const run=(t)=>{
     this.req=0
     if(!this.visible||!this.inView||document.hidden||signal.aborted){this.prev=0;return}
     const diff=t-this.prev,floor=this.reduced.matches&&!this.busy?12:this.phone.matches||this.quality==='low'?30:60
     if(!this.prev||diff>=1000/floor-.95){
       const dt=this.prev?Math.min(diff*.001,.1):1/60;this.prev=t
       if(!this.mark)this.mark=t
       if(t-this.mark>960){
        this.fps=1000*this.frames/(t-this.mark);this.frames=0;this.mark=t
        if(this.quality==='normal'&&floor>=30){
          if(this.fps<floor*.72)this.scale=Math.max(.63,this.scale-.08)
          else if(this.fps>floor*.946)this.scale=Math.min(1,this.scale+.035)
        }
       }
       step(dt);this.frames++
     }
     this.start()
   }
   this.start=()=>{if(!this.req&&!signal.aborted&&!this.manual)this.req=requestAnimationFrame(run)}
   this.io=new IntersectionObserver(([x])=>{this.inView=x.isIntersecting;this.wake()})
   this.io.observe(canvas)
   document.addEventListener('visibilitychange',()=>this.wake(),{signal})
   signal.addEventListener('abort',()=>{cancelAnimationFrame(this.req);this.io.disconnect()},{once:true})
 }
 wake(){this.prev=0;this.mark=0;this.frames=0;this.start()}
 dpr(){
  const hi=this.quality==='high',lo=this.quality==='low'
  return Math.min(window.devicePixelRatio||1,hi?2:this.phone.matches?1.35:1.6)*(hi?1:lo?.68:this.scale)
 }
}
