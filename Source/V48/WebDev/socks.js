async function go(lab){
 const {CharacterRenderer}=await import('./src/CharacterRenderer.js')
 const {loadCharacter}=await import('./src/CharacterLoader.js')
 const canvas=lab.canvas
 lab.dispose()
 const base=new URL('./assets/',location.href)
 const ctl=new AbortController(),k=new CharacterRenderer(canvas,{aa:true,capture:true})
 await k.attach(await loadCharacter({base,full:'turn',signal:ctl.signal}),base,ctl.signal,'normal')
 k.size(744,665)
 const out={error:[],preview:{},tests:[]},full={x:0,y:0,yaw:0,pitch:.02,z:.81,span:1.92,trackRoot:true}
 for(const f of [1174,1193]){
    const m=k.motion.raw(f),A=k.support.body
    k.render(full,m)
    out.preview[f+'all']=canvas.toDataURL()
    const a=k.data.rigData.anim,base=(f-701)*156*7,j=103*7+base,b=111*7+base
    const cx=(a[j+4]+a[b+4])*.5+.017-a[base+4],cy=(a[j+5]+a[b+5])*.5-a[base+5],z=(a[j+6]+a[b+6])*.5
    out.tests.push([f,cx,cy,z])
    for(const yaw of [0,90,180,-90,38,-134]){
      const cam={...full,yaw:yaw*Math.PI/180,span:.78,z,pitch:.1}
      k.render(cam,m)
      const v=k.look.uniforms.view.value,d=1-.18*(cx*v[2]+cy*v[5])
      cam.x=-(cx*v[0]+cy*v[3])*2*canvas.height/(cam.span*d*canvas.width)
      cam.y=-(cx*v[1]+cy*v[4])*2/(cam.span*d)
      k.render(cam,m)
      out.preview[f+'_'+yaw]=canvas.toDataURL()
      if(k.gl.getError())out.error.push(f)
    }
 }
 out.stats=k.stats()
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
