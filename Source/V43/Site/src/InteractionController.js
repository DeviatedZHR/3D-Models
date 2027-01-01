import {clamp} from './math.js'
export class InteractionController{
 constructor(api,signal){
  this.api=api;const {canvas:c,mascot:pet}=api
  const hit=api.options.hit||c;const on=(el,k,fn,opt={})=>el.addEventListener(k,fn,{...opt,signal})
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
   const a=k.look.uniforms.headPivot.value,s=k.look.uniforms.view.value
   const [x,z,y]=a
   const v=(j)=>x*s[j]+y*s[3+j]+(z+.065-c.z)*s[6+j]
   const scale=1/c.span/(1-.18*v(2))
   this.head=[.5+.5*c.x+v(0)*scale*k.canvas.height/k.canvas.width,.5-.5*c.y-v(1)*scale,.144*scale]
 }
}
