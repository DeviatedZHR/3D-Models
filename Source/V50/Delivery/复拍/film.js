const rad=Math.PI/180,canvas=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})
const bg=(ctx,w,h)=>{const gr=ctx.createLinearGradient(0,0,0,h);gr.addColorStop(0,'#668097');gr.addColorStop(1,'#32485e');ctx.fillStyle=gr;ctx.fillRect(0,0,w,h)}
const camera=(yaw,pitch,z,span,x=0,y=0)=>({yaw:rad*yaw,pitch:rad*pitch,z,span,x,y,trackRoot:true})
const actor=async(base='',full='turn')=>{
 const {CharacterAPI}=await import(base+'/src/CharacterAPI.js')
 const o=await new CharacterAPI(canvas(840,900),{manual:true,capture:true,aa:true,quality:'high',width:840,height:900,full}).load()
 o.setView('eye')
 return o
}
const clips=async(base='')=>{
 const {MotionLab}=await import(base+'/src/MotionLab.js')
 const o=await new MotionLab(canvas(840,900),{catalog:true,manual:true,capture:true,aa:true,w:840,h:900}).load()
 await o.k.look.qualityTo('high');return o
}
function inner(k,on){
 const {filter}=k.support
 if(!filter.allGroups)filter.allGroups=filter.active
 if(!filter.inside){
   const objects=k.data.metadata.objs,F=k.geo.index.array
   const match=i=>['Game_0946','Game_0947'].some(name=>{const [s,n]=objects[name];return i>=s&&i<s+n})
   const inside=filter.inside=[]
   for(const {start,count,materialIndex} of filter.allGroups){
     let o=null
     for(let j=start;j<start+count;j+=3){
       if(!match(F[j]))continue
       if(!o||o.start+o.count!==j){o={start:j,count:0,materialIndex};inside.push(o)}
       o.count+=3
     }
   }
 }
 filter.active=k.geo.groups=on?filter.inside:filter.allGroups
 if(k.garments)k.garments.outer=!on
}
// Identical UV and texel sampling; only the cloth BRDF is bypassed for this calibration pair.
function albedo(k,on){
 if(k.garments){k.settings.clothPaint=on;return}
 for(const m of k.look.materials){
   if(![10,12,13,19,54].includes(m.uniforms.slot.value))continue
   if(!m.orig)m.orig=m.fragmentShader
   m.fragmentShader=on?m.orig.replace('vec4 col=evaluate(KPixel(vP,vN,vUV));','vec4 col=texture(paint,vUV)*baseTint;'):m.orig
   m.needsUpdate=true
 }
}
export async function run(job,path){
 const records=[]
 async function write(cv,key,quality=.96){
    const data=cv.toDataURL(key.endsWith('.png')?'image/png':'image/jpeg',quality).split(',')[1]
    const b=Uint8Array.fromBase64?Uint8Array.fromBase64(data):Uint8Array.from(atob(data),c=>c.charCodeAt(0))
    const out=await fetch(path+key,{method:'POST',body:b});if(!out.ok)throw Error('Cannot save '+key)
 }
 if(['ref','new','colors','sample'].includes(job)){
  const a=await actor(),k=a.k
  const shot=async(key,f,cam,w=864,h=864)=>{
   a.options.width=w;a.options.height=h
   Object.assign(a.cam,cam)
   a.sample(f).step(0)
   const img=canvas(w,h),ctx=img.getContext('2d');bg(ctx,w,h);ctx.drawImage(a.canvas,0,0)
   await write(img,job+'-'+key+'.jpg')
   const {calls,triangles,garments}=k.stats()
   records.push({key,f,cam:a.lastView,w,h,calls,triangles,garments})
  }
  await shot('front',719,camera(0,0,.836,1.89),788,1216)
  await shot('back',719,camera(180,0,.836,1.89),788,1216)
  await shot('wave-front',749,camera(0,0,1.281,.541,-.46),912,798)
  await shot('wave-side',749,camera(90,0,1.281,.541),912,798)
  await shot('wave-three',749,camera(45,0,1.281,.541,-.25),912,798)
  await shot('top',719,camera(0,57,1.276,.535),912,798)
  await shot('low',719,camera(58,-37,1.002,.653),912,798)
  await shot('high',719,camera(-32,3,1.16,1.035),980,900)
  albedo(k,true)
  await shot('albedo',719,camera(-32,3,1.16,1.035),980,900)
  albedo(k,false);await a.setQuality('normal')
  await shot('standard',719,camera(-32,3,1.16,1.035),980,900)
  await a.setQuality('high');inner(k,true)
  for(const [label,yaw]of [['front',0],['profile',90],['back',180]]){
    await shot('inner-'+label,719,camera(yaw,0,1.143,.505),694,777)
  }
  for(const [label,yaw]of [['front',0],['back',180]]){
    await shot('chest-'+label,1206,camera(yaw,0,1.15,.50),694,777)
  }
  if(job==='new'){
   inner(k,false);Object.assign(a.cam,camera(0,0,1.155,1.12))
   a.options.width=920;a.options.height=1120;a.sample(719).step(0)
   await write(a.canvas,'poster.png')
  }
  const report={device:k.device,settings:k.settings,records}
  a.dispose();return report
 }
 return capture(job,path,records,write)
}
function center(lab,frame,cam,w,h){
 // Centre the view on the animated ribcage. No change to the actor or root path.
 const a=lab.take.anim,start=frame*156*7,j=start+7*3
 const x=a[j+4]+.017-a[start+4],y=a[j+5]-a[start+5],z=a[j+6],c=Math.cos(cam.yaw),s=Math.sin(cam.yaw)
 const d=1-.18*(s*x-c*y)*Math.cos(cam.pitch)
 cam.z=z
 cam.x=-2*(c*x+s*y)*h/(w*cam.span*d)
 cam.y=-2*(-s*x+c*y)*Math.sin(cam.pitch)/(cam.span*d)
 return cam
}
async function capture(job,path,records,write){
 if(job==='focused'){
   const o=await clips('')
   for(const [id,f,yaw,pitch,span] of [['overhead',26,-90,0,.64],['young',10,20,0,.81],['guide',37,-10,18,.73],['seat',117,0,50,1.00],['rise',147,55,40,.9],['bend',77,50,22,.95],['happy',52,-30,2,.83],['squat',20,0,0,.86]]){
     await o.select(id,0)
     const dst=canvas(1460,662),g=dst.getContext('2d')
     bg(g,dst.width,dst.height)
     o.opts.w=730;o.opts.h=662
     const shot=center(o,f-1,camera(yaw,pitch,1.2,span),730,662)
     for(const [k,mode] of ['raw','auto'].entries()){
       o.mode(mode);Object.assign(o.cam,shot);o.seek(f-1)
       if(o.k.gl.getError())throw Error(id)
       g.drawImage(o.canvas,730*k,0)
     }
     await write(dst,'stress-'+id+'.jpg',.961)
     records.push({id,f,yaw,pitch,span})
   }
   o.dispose()
   return {records}
 }

 if(job==='peak'){
   const report=await (await fetch('/__peaks')).json()
   for(const [prefix,tag]of [['/ref','V49'],['','V50']]){
     const a=await actor(prefix)
     a.options.width=860;a.options.height=790
     const wave=report.wave.V50
     Object.assign(a.cam,camera(...wave.worst_angle,1.225,.727))
     a.sample(wave.worst).step(0)
     const dst=canvas(860,790),g=dst.getContext('2d')
     bg(g,860,790);g.drawImage(a.canvas,0,0);await write(dst,'peak-'+tag+'-wave.jpg',.953)
     a.dispose()
     const o=await clips(prefix)
     o.opts.w=860;o.opts.h=790
     for(const id of tests){
       await o.select(id,0)
       const {worst,worst_angle}=report[id].V50
       const shot=center(o,worst-1,camera(...worst_angle,1.2,.695),860,790)
       Object.assign(o.cam,shot);o.seek(worst-1)
       bg(g,860,790);g.drawImage(o.canvas,0,0);await write(dst,'peak-'+tag+'-'+id+'.jpg',.953)
       records.push({tag,id,frame:worst,view:worst_angle})
     }
     o.dispose()
   }
   return {records}
 }
 if(job==='detail'||job==='pilot'||job==='old'){
   const o=await clips(job==='old'?'/ref':'')
   for(const [id,i] of [['overhead',28],['guide',28],['left',40],['squat',35],['seat',63],['rise',139]]){
     await o.select(id,0)
     const dst=canvas(1440,810),g=dst.getContext('2d')
     bg(g,dst.width,dst.height)
     o.opts.w=480;o.opts.h=405
     let n=0
     for(const [yaw,pitch]of [[0,0],[90,0],[-90,0],[180,0],[45,40],[-120,-23]]){
       const shot=center(o,i,camera(yaw,pitch,1.2,.815),480,405)
       Object.assign(o.cam,shot);o.seek(i)
       g.drawImage(o.canvas,480*(n%3),405*Math.floor(n/3))
       n++
     }
     await write(dst,job+'-'+id+'.jpg',.947)
     records.push({id,frame:i+1,stats:o.k.stats()})
   }
   o.dispose()
   return {records}
 }
 if(['preview','mask','proof','priorA','priorB'].includes(job))return visibility(job,write)
 if(job==='sweep'||job==='dry')return sweep(write,job==='dry')
 return movie(job,write)
}

const tests=['overhead','guide','left','squat','seat','rise']
const views=[[0,0],[90,0],[-90,0],[180,0],[45,0],[-135,0],[0,50],[55,-32]]
function paintZone(o){
 const k=o.k,rig=k.data.metadata.rig,a=rig[37].pivot,d=rig[41].pivot.map((v,j)=>v-a[j]),unit=d.map(v=>v/Math.hypot(...d))
 const mat=k.support.body.mesh.material
 // Change only the body fragment colour. Geometry, blending, camera, clothing and depth testing stay fixed.
 mat.fragmentShader=mat.fragmentShader.replace('frag=vec4(col,1.);',`
    float s=dot(vec3(abs(restPoint.x),restPoint.yz)-vec3(${a}),vec3(${unit}));
    if(region>=4&&region<=7&&s>.045&&s<.25)col=restPoint.x>0.?vec3(0.,1.,0.):vec3(1.,0.,0.);
    else if(region>=4&&region<=7&&s>=.25&&s<.34)col=vec3(0.,0.,1.);
    frag=vec4(col,1.);`)
 if(!mat.fragmentShader.includes('s>.045'))throw Error('No ID hook')
 mat.needsUpdate=true
}
function measure(o,buf,w,h){
 const g=o.k.gl
 g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,buf)
 let left=0,right=0,fore=0
 for(let i=0;i<buf.length;i+=4){
   if(buf[i+1]>180&&buf[i]<75&&buf[i+2]<75)left++
   else if(buf[i]>180&&buf[i+1]<75&&buf[i+2]<75)right++
   else if(buf[i+2]>180&&buf[i]<75&&buf[i+1]<75)fore++
 }
 return [left,right,fore]
}
async function visibility(job,write){
 const w=368,h=368,logs=[],buf=new Uint8Array(w*h*4),latest={}
 const picks=[28,28,40,35,63,139]
 const layout=canvas(4*w,2*h),g=layout.getContext('2d')
 const mid=job==='preview'
 const baseline=job.startsWith('prior'),both=job==='preview'
 const group=baseline?(job==='priorA'?'mask':'proof'):job
 for(const [key,prefix] of [['V49','/ref'],['V50','']]){
   if(!both&&baseline!==(key==='V49'))continue
   const main=group!=='proof'
   if(main){
     const a=await actor(prefix)
     paintZone(a);a.options.width=w;a.options.height=h
     for(let f=719;f<=784;f++){
       if(mid&&f!==749)continue
       for(let j=0;j<views.length;j++){
         Object.assign(a.cam,camera(...views[j],1.225,.825))
         a.sample(f).step(0)
         logs.push([key,'wave',f,j,...measure(a,buf,w,h)])
         if(f===749)g.drawImage(a.canvas,w*(j%4),Math.floor(j/4)*h)
       }
       if(f===749)await write(layout,job+'-'+key+'-wave.jpg')
     }
     a.dispose()
   }
   const o=await clips(prefix)
   paintZone(o);o.opts.w=w;o.opts.h=h
   for(let i=0;i<tests.length;i++){
     const id=tests[i]
     if(group==='mask'&&i>=3)continue
     if(group==='proof'&&i<3)continue
     await o.select(id,0)
     for(let f=0;f<o.take.frames;f++){
       if(mid&&f!==picks[i])continue
       for(let j=0;j<views.length;j++){
         Object.assign(o.cam,center(o,f,camera(...views[j],1.18,.825),w,h));o.seek(f)
         logs.push([key,id,f+1,j,...measure(o,buf,w,h)])
         if(f===picks[i])g.drawImage(o.canvas,w*(j%4),Math.floor(j/4)*h)
       }
       if(f===picks[i])await write(layout,job+'-'+key+'-'+id+'.jpg')
       if(f%30===0)await new Promise(ok=>setTimeout(ok,0))
     }
   }
   o.dispose()
 }
 return {w,h,views,cols:['model','clip','frame','cameraIndex','L45_250','R45_250','LR250_340'],logs}
}

// Re-evaluate the skinning equation with the live shader attributes after all layers.
// The control uses V49's own modules, textures and packets.
function world(k,i,out){
 const m=k.look.palette.image.data,a=k.geo.attributes
 const delta=a.delta.array,p=a.src.array,off=a.response.array,ids=a.ids.array,weights=a.weights.array
 const x=p[3*i]+delta[3*i],y=p[3*i+1]+delta[3*i+1],z=p[3*i+2]+delta[3*i+2]
 for(let d=0;d<3;d++){
   let u=off[3*i+d]
   for(let j=4*i;j<4*i+4;j++){
      const n=ids[j]*16+d
      u+=weights[j]*(m[n]*x+m[n+4]*y+m[n+8]*z+m[n+12])/65535
   }
   out[d]=u
 }
}
function metrics(k,pairs){
 let all=0,left=0,right=0,anchors=0
 const p=[0,0,0],r=[0,0,0]
 const [[a,l],[b,m]]=[k.data.metadata.objs.Game_0938,k.data.metadata.objs.Game_0939]
 for(let j=0;j<pairs.length;j+=2){
    const v=pairs[j]
    world(k,v,p);world(k,pairs[j+1],r)
    const d=1000*Math.hypot(p[0]-r[0],p[1]-r[1],p[2]-r[2])
    if(v>=a&&v<a+l)left=Math.max(left,d)
    if(v>=b&&v<b+m)right=Math.max(right,d)
    all=Math.max(all,d)
 }
 if(k.garments)for(const panel of k.garments.parts){
   const pts=panel.mesh.geometry.attributes.position.array
   for(let j=0;j<panel.anchors.length;j++){
     const v=panel.anchors[j];if(v<0)continue
     world(k,v,p)
     anchors=Math.max(anchors,1000*Math.hypot(p[0]-pts[3*j],p[1]-pts[3*j+1],p[2]-pts[3*j+2]))
   }
 }
 if(!Number.isFinite(all+anchors))throw Error('Invalid seam data')
 return [left,right,all,anchors]
}
function same(a,b){
 if(a.length!==b.length)return false
 for(let i=0;i<a.length;i++)if(a[i]!==b[i])return false
 return true
}
async function sweep(write,dry){
 const start=performance.now()
 let checked=0,first=null,interactive=0,subframes=0,disagreements=[],interpolated=[],records=[],gpuChecks=0
 const audit=(o,r,id,f)=>{
    const k=o.k,ref=r?.k,pairs=k.garments.pairs
    const err=k.gl.getError()
    if(err!==0)throw Error('WebGL '+err+' '+id+'/'+f)
    gpuChecks++
    let baseline=null
    const fresh=metrics(k,pairs)
    if(ref){
      baseline=metrics(ref,pairs)
      if(!same(k.look.palette.image.data,ref.look.palette.image.data))disagreements.push([id,f,'palette'])
      for(const part of ['body','shorts'])if(!same(k.support[part].geometry.attributes.position.array,ref.support[part].geometry.attributes.position.array))disagreements.push([id,f,part])
      checked++
      if(!first)first={device:k.device,native:k.stats(),prior:r.initial}
      records.push([id,f,...fresh,...baseline])
    }else interpolated.push([id,f,...fresh])
 }
 // The V49 comparison needs the exact palette and body buffers but no extra beauty frames.
 const disableDraw=o=>{o.initial=o.k.stats();o.k.renderer.render=()=>{}}
 const a=await actor(),b=await actor('/ref')
 disableDraw(b)
 const dims={width:320,height:450}
 Object.assign(a.options,dims);Object.assign(b.options,dims)
 Object.assign(a.cam,camera(0,0,.9,2.18));Object.assign(b.cam,a.cam)
 for(const [lo,hi]of [[719,784],[701,718],[785,1276],[1301,1397]]){
   for(let f=lo;f<=hi;f++){
      if(dry&&f!==749&&(f-lo)%20)continue
      a.sample(f).step(0);b.sample(f).step(0);audit(a,b,'history',f)
      if(lo===719&&f<784){a.sample(f+.5).step(0);audit(a,null,'half',f+.5);subframes++}
      if(f%42===0)await new Promise(ok=>setTimeout(ok,0))
   }
 }
 a.dispose();b.dispose()
 const arm=await actor('',false)
 Object.assign(arm.options,dims)
 for(let f=719;f<=883;f++){
    arm.sample(f).step(0);audit(arm,null,'interactive',f);interactive++
 }
 for(const s of [false,true]){
    arm.k.settings.sleeve=s
    arm.sample(749).step(0);audit(arm,null,'toggle'+s,749)
 }
 arm.dispose()
 const labs=await Promise.all([clips(),clips('/ref')])
 const [u,v]=labs
 disableDraw(v)
 for(const lab of labs){lab.opts.w=dims.width;lab.opts.h=dims.height;lab.timer=null;Object.assign(lab.cam,camera(0,0,.85,2.20))}
 for(const spec of u.clips){
   await Promise.all(labs.map(l=>l.select(spec.id,0)))
   for(let f=0;f<spec.frames;f++){
      if(dry&&f%20)continue
      u.seek(f);v.seek(f);audit(u,v,spec.id,f+1)
   }
   await new Promise(ok=>setTimeout(ok,0))
 }
 for(const id of tests){
   await u.select(id,.4)
   for(let i=0;i<12;i++){u.step(1/24);audit(u,null,'blend-'+id,i)}
   u.mode('raw')
   for(let i=0;i<u.take.frames;i++){
      u.seek(i);audit(u,null,'raw-'+id,i+1)
   }
   u.mode('auto')
 }
 u.k.gl.finish();u.dispose();v.dispose()
 const report={checked,interactive,subframes,disagreements,first,gpuChecks,
   columns:['clip','frame','L_mm','R_mm','all_mm','panels_mm','V49_L_mm','V49_R_mm','V49_all_mm','V49_panels_mm'],
   elapsedMs:performance.now()-start,records,interpolated}
 if(!dry&&report.checked!==2611)throw Error('Incomplete data '+checked)
 return report
}

async function movie(job,write){
 const wave=job==='wave'||job==='beta',width=1664,height=1000,ncols=wave?2:4,w=(width-32)/ncols-8,h=420
 const stage=canvas(width,height),g=stage.getContext('2d')
 const mint='#7ee8d4',paper='#f2f7fb',muted='#a0b7cb',ink='#0e1d2c'
 const line=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)}
 const txt=(s,x,y,size,color=paper,align='left')=>{
   g.font='600 '+size+'px "Segoe UI","Microsoft YaHei",sans-serif'
   g.textAlign=align;g.fillStyle=color;g.fillText(s,x,y)
 }
 const panel=(j,o,t)=>{
   const x=20+j%ncols*(w+8),y=70+Math.floor(j/ncols)*(h+8)
   g.save();g.translate(x,y);bg(g,w,h);g.drawImage(o.canvas,0,0)
   const size=wave?19:17
   g.font='600 '+size+'px "Segoe UI","Microsoft YaHei",sans-serif'
   const tw=g.measureText(t).width
   line(0,0,tw+24,38,'#12253cce')
   txt(t,12,26,size,wave&&j%2?mint:paper)
   g.restore()
 }
 const log=[],labels=['正面','左侧','右侧','背面','斜前','斜后','俯视','仰视']
 const pair=wave?await Promise.all([actor('/ref'),actor()]):null
 const lab=wave?null:await clips(),solo=wave?null:await actor()
 let count=0,gpu=0
 for(const id of wave?['wave']:['wave',...tests]){
   if(id!=='wave')await lab.select(id,0)
   const n=id==='wave'?66:lab.take.frames,first=id==='wave'?719:1
   const title=id==='wave'?'单手挥手':lab.take.label
   for(let f=0;f<n;f++){
     if(job==='beta'&&f!==30)continue
     if(job==='cell'&&f!==Math.floor(n/2))continue
     const frame=f+first
     line(0,0,width,height,ink);txt('KEYSTONE   /   50',23,46,24,mint)
     txt(wave?'袖根接缝    ·    同帧对照':'完整着装    ·    八向检查',320,46,26)
     txt(title+'      /      F'+String(frame).padStart(3,'0'),width-22,46,24,paper,'right')
     if(wave){
       for(let j=0;j<4;j++){
         const o=pair[j%2]
         Object.assign(o.options,{width:w,height:h})
         Object.assign(o.cam,j<2?camera(0,0,1.298,.689,-.15):camera(90,0,1.298,.675))
         o.sample(frame).step(0)
         panel(j,o,(j%2?'V50':'V49')+'    /    '+(j<2?'正面':'左侧'))
       }
     }else{
       Object.assign(lab.opts,{w,h})
       for(let j=0;j<views.length;j++){
         const [yaw,pitch]=views[j]
         if(id==='wave'){
           Object.assign(solo.options,{width:w,height:h})
           Object.assign(solo.cam,camera(yaw,pitch,1.224,j===0||j===3?1.418:1.015))
           solo.sample(frame).step(0);panel(j,solo,labels[j]+'   '+yaw+'°'+(pitch?' / '+pitch+'°':''));continue
         }
         const cam=center(lab,f,camera(yaw,pitch,1.15,j===0||j===3?1.418:1.015),w,h)
         cam.z+=j===0||j===3?.03:.063
         Object.assign(lab.cam,cam);lab.seek(f)
         panel(j,lab,labels[j]+'   '+yaw+'°'+(pitch?' / '+pitch+'°':''))
       }
     }
     const k=(wave?pair[1]:id==='wave'?solo:lab).k
     if(k.gl.getError())throw Error('WebGL draw '+id+'/'+frame)
     const m=metrics(k,k.garments.pairs)
     log.push([id,frame,...m])
     line(21,937,width-42,2,'#354a5f');line(21,937,(width-42)*(f+1)/n,2,mint)
     txt('THREE.JS    /    WEBGL 2     ·     24 FPS',23,976,18,muted)
     txt(wave?'历史合辑    /    F719 – F784    ·    原速回放':'离线求解    /    原速回放    ·    无座具渲染',width-22,976,19,muted,'right')
     await write(stage,'movie-'+job+'-'+String(count).padStart(4,'0')+'.jpg',.915)
     count++
   }
 }
 for(const o of wave?pair:[lab,solo])o.dispose()
 return {width,height,fps:24,count,log}
}

