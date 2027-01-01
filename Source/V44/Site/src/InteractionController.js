import {clamp} from './math.js'
export class InteractionController{
 constructor(api,signal){
  this.api=api;const {canvas:c,mascot:pet}=api
  const hit=api.options.hit||c;const on=(el,k,fn,opt={})=>el.addEventListener(k,fn,{...opt,signal})
  if(pet&&hit!==c)this.mask=new PetHitMask(hit,signal)
  this.state={active:false,x:0,y:0,near:false};this.stamp=-1e6
  const aim=e=>{
    const b=c.getBoundingClientRect(),p=this.head||[.5,.34,.12],r=b.height*p[2]
    const dx=e.clientX-b.left-b.width*p[0],dy=b.top+b.height*p[1]-e.clientY
    return {x:dx/Math.max(1,r),y:dy/Math.max(1,r),dx,dy,r}
  }
  on(window,'pointermove',e=>{
    if(!api.visible)return
    const {x,y,dx,dy,r}=aim(e),a=this.state
    const press=this.press
    if(!press&&e.pointerType!=='mouse')return
    if(!pet&&!press&&e.target!==c)return
    this.stamp=performance.now()
    a.x=clamp(dx/Math.max(c.clientWidth*.34,r*1.6),-1,1)
    a.y=clamp(dy/Math.max(c.clientHeight*.33,r*1.5),-1,1)
    a.near=Math.hypot(x,y)<.78
    if(!press||e.pointerId!==press.id)return
    const u=e.clientX-press.x,v=e.clientY-press.y
    if(!press.moved&&Math.hypot(u,v)<6)return
    press.moved=true
    if(!pet&&api.frame==null&&press.kind==='head'&&!a.dragging&&Math.abs(x)<1.35&&y>.35){
     a.held=true;api.touch('pat',Math.sign(x));return
    }
    a.dragging=true
    a.drag=clamp((u-press.u)/15,-1,1);a.pull=clamp((v-press.v)/15,-1,1)
    press.u=u;press.v=v
    if(pet){
      const box=c.parentNode
      const left=clamp(press.left+u,-.14*box.offsetWidth,innerWidth-.84*box.offsetWidth)
      const top=clamp(press.top+v,0,Math.max(0,innerHeight-box.offsetHeight))
      Object.assign(box.style,{left:left+'px',top:top+'px',bottom:'auto',right:'auto'})
    }else{
      api.cam.yaw=press.a+u*.008;api.cam.pitch=clamp(press.b+v*.006,-1.1,1.1)
    }
  },{passive:true})
  on(hit,'pointerdown',e=>{
    if(this.press||e.button!==0)return
    const {x,y}=aim(e),b=c.parentNode.getBoundingClientRect()
    const kind=api.frame!=null||!this.opaqueAt(e)?null:y>.44?'head':y>-.62?(Math.abs(x)>.71?'ear':'side'):y>-1.2?'bow':'wave'
    if(pet&&!kind)return
    this.press={kind,sign:x>0?1:-1,id:e.pointerId,x:e.clientX,y:e.clientY,left:b.left,top:b.top,a:api.cam.yaw,b:api.cam.pitch,u:0,v:0}
    if(e.isTrusted)hit.setPointerCapture(e.pointerId)

  })
  const up=e=>{
   const p=this.press;if(!p||p.id!==e.pointerId)return
   if(e.type==='pointerup'&&!p.moved&&p.kind&&api.frame==null)api.touch(p.kind,p.sign)
   this.press=null;Object.assign(this.state,{drag:0,pull:0,held:false,dragging:false})
  }
  for(const e of ['pointercancel','pointerup','lostpointercapture'])on(hit,e,up)
  on(hit,'wheel',e=>{if(pet&&!e.shiftKey)return;e.preventDefault();api.zoom(Math.exp(clamp(e.deltaY,-150,150)*.0013))},{passive:false})
  if(pet)on(window,'resize',()=>Object.assign(c.parentNode.style,{left:'',top:'',bottom:'',right:''}))
 }
 // Only read on press. Repaint the last pose in the same task because preserveDrawingBuffer is normally false.
 opaqueAt(e){
  const {canvas:c,k,pose,lastView}=this.api
  if(!k||!pose||!lastView)return false
  const b=c.getBoundingClientRect(),x=Math.floor((e.clientX-b.left)*c.width/b.width),y=c.height-1-Math.floor((e.clientY-b.top)*c.height/b.height)
  if(x<0||x>=c.width||y<0||y>=c.height)return false
  k.render(lastView,pose)
  const gl=k.gl,px=this.pixel??=new Uint8Array(4)
  gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)
  return px[3]>44
 }
 sample(){
  this.state.active=performance.now()-this.stamp<2e3
  this.state.pull*=.7;this.state.drag*=.7
  return this.api.gaze||this.state
 }
 anchor(k,c){
   this.mask?.sample(k)
   const a=k.look.uniforms.headPivot.value,s=k.look.uniforms.view.value
   const [x,z,y]=a
   const v=(j)=>x*s[j]+y*s[3+j]+(z+.065-c.z)*s[6+j]
   const scale=1/c.span/(1-.18*v(2))
   this.head=[.5+.5*c.x+v(0)*scale*k.canvas.height/k.canvas.width,.5-.5*c.y-v(1)*scale,.144*scale]
 }
}

// Only a mascot has this hit layer. The browser itself routes presses/scrolls
// through alpha holes to the page. Recheck fresh alpha on pointerdown to
// prevent a stale silhouette during movement from starting an empty drag.
class PetHitMask{
 constructor(el,signal){
   this.el=el;this.last=-1e6;this.path=''
   signal.addEventListener('abort',()=>{this.cleanup();el.style.clipPath=''},{once:true})
 }
 cleanup(){
   const gl=this.gl
   if(this.fence)gl.deleteSync(this.fence)
   if(this.buffer)gl.deleteBuffer(this.buffer)
   this.fence=this.buffer=null
 }
 apply(){
   const {w,h,cw,ch,pixels:a}=this
   let path=''
   const n=Math.ceil(ch/2)
   // Horizontal runs preserve disconnected strands and gaps between limbs.
   for(let i=0;i<n;i++){
     const y=Math.floor(i*ch/n),z=Math.floor((i+1)*ch/n)
     const row=4*w*(h-1-Math.min(h-1,Math.floor((i+.5)*h/n)))+3
     for(let x=0;x<w;){
       if(a[row+4*x]<=44){x++;continue}
       const start=x++
       while(x<w&&a[row+4*x]>44)x++
       const l=Math.round(cw*start/w),r=Math.round(cw*x/w)
       if(r>l)path+='M'+l+' '+y+'H'+r+'V'+z+'H'+l+'Z'
     }
   }
   if(path!==this.path){
     this.el.style.clipPath=path?'path("'+path+'")':'inset(50%)'
     this.path=path
   }
 }
 sample(k){
   const gl=this.gl=k.gl,c=k.canvas,w=c.width,h=c.height,cw=c.clientWidth,ch=c.clientHeight
   if(!cw||!ch||gl.isContextLost())return
   const now=performance.now()
   if(this.w!==w||this.h!==h||this.cw!==cw||this.ch!==ch){
     this.cleanup()
     const pixels=new Uint8Array(w*h*4)
     Object.assign(this,{w,h,cw,ch,pixels,last:now})
     gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels)
     this.apply()
     return
   }
   const target=gl.PIXEL_PACK_BUFFER
   if(this.fence){
     const status=gl.clientWaitSync(this.fence,0,0)
     if(status===gl.TIMEOUT_EXPIRED)return
     gl.deleteSync(this.fence);this.fence=null
     if(status===gl.WAIT_FAILED){this.cleanup();return}
     gl.bindBuffer(target,this.buffer)
     gl.getBufferSubData(target,0,this.pixels)
     gl.bindBuffer(target,null)
     this.apply()
   }
   if(now-this.last<96)return
   this.last=now
   // Nonblocking WebGL2 readback; one outstanding transfer per pet.
   if(!this.buffer){
     this.buffer=gl.createBuffer()
     gl.bindBuffer(target,this.buffer)
     gl.bufferData(target,this.pixels.byteLength,gl.STREAM_READ)
   }else gl.bindBuffer(target,this.buffer)
   gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,0)
   this.fence=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0)
   gl.bindBuffer(target,null)
 }
}
