// Exact before/after comparisons of the submitted data at every frame.
// Rasterize additional full-frame samples, including a turn and a seated pose.
async function evaluate(original, revised, smoke) {
  const width=404, height=480
  const ref=await import(original+'src/MotionLab.js')
  const now=await import(revised+'src/MotionLab.js')
  const history=await Promise.all([original,revised].map(root=>import(root+'src/CharacterAPI.js')))
  const canvas=()=>document.body.appendChild(document.createElement('canvas'))
  const common={aa:false,manual:true,capture:true}
  const opts={...common,catalog:true,w:width,h:height}
  const report={width,height,aa:false,tested:0,images:0,unequalPixels:0,maxChannelDelta:0,framesCompared:[],mismatches:[],rawBuffers:{},smoke}
  const contact=document.createElement('canvas')
  contact.width=4*width+5*18
  contact.height=height*2+216
  const ctx=contact.getContext('2d')
  ctx.fillStyle='#102135';ctx.fillRect(0,0,contact.width,contact.height)
  ctx.fillStyle='#ecf6ff';ctx.font='bold 28px "Microsoft YaHei"';ctx.fillText('基石少女     /     V48 原始工程与 V49 分离工程',24,44)
  ctx.fillStyle='#9cdccc';ctx.font='17px "Microsoft YaHei"';ctx.fillText('上排  V48        下排  V49        同一相机与光照  ·  逐像素核对',25,76)
  const samples=['both','seat','overhead','guide']
  const palette=new Uint8Array(width*height*4), output=new Uint8Array(width*height*4)
  let stamp=''
  function assertEqual(a,b,tag) {
    if(a.byteLength!==b.byteLength || a.constructor!==b.constructor)throw Error('Different layout: '+tag)
    const n=a.byteLength
    const words=n%4===0 && !(a.byteOffset%4||b.byteOffset%4)
    const Size=words?Uint32Array:Uint8Array
    const left=new Size(a.buffer,a.byteOffset,n/Size.BYTES_PER_ELEMENT)
    const right=new Size(b.buffer,b.byteOffset,n/Size.BYTES_PER_ELEMENT)
    for(let i=0;i<left.length;i++)if(left[i]!==right[i]){
      if(report.mismatches.length<25)report.mismatches.push([stamp,tag,i])
      break
    }
    report.rawBuffers[tag]=(report.rawBuffers[tag]||0)+n
  }
  function compare(k,m,id,f,capture,board=false) {
    stamp=id+':'+f
    assertEqual(k.look.palette.image.data,m.look.palette.image.data,'matrix')
    for(const tag of ['delta','response','dnWorld'])
      assertEqual(k.geo.attributes[tag].array,m.geo.attributes[tag].array,tag)
    for(const part of ['body','shorts'])for(const a of ['position','normal'])
      assertEqual(k.support[part].geometry.attributes[a].array,m.support[part].geometry.attributes[a].array,part+'/'+a)
    report.tested++
    if(!capture)return
    k.gl.readPixels(0,0,width,height,k.gl.RGBA,k.gl.UNSIGNED_BYTE,palette)
    m.gl.readPixels(0,0,width,height,m.gl.RGBA,m.gl.UNSIGNED_BYTE,output)
    let different=0,visible=0,maxChannel=0
    for(let j=0;j<palette.length;j+=4){
      if(palette[j+3])visible++
      let max=0
      for(let p=j;p<j+4;p++)max=Math.max(max,Math.abs(palette[p]-output[p]))
      if(max)different++
      maxChannel=Math.max(max,maxChannel)
    }
    if(visible<width*height*.006)throw Error('Unexpected empty capture at '+stamp+' / '+visible)
    report.images++
    report.unequalPixels+=different
    report.maxChannelDelta=Math.max(report.maxChannelDelta,maxChannel)
    report.framesCompared.push({id,frame:f,visible,different,maxChannel})
    const col=samples.indexOf(id)
    if(col>=0&&board){
      const x=18+col*(width+18)
      ctx.fillStyle='#f1f7fd';ctx.font='20px "Microsoft YaHei"'
      const caption=['双手招呼','矮凳坐姿','双腕过头','侧移跨身'][col]+'     F'+String(f+1).padStart(3,'0')
      ctx.fillText(caption,x+6,117)
      for(const [j,o] of [k,m].entries()){
        const y=134+j*(height+14)
        const g=ctx.createLinearGradient(x,y,x,y+height)
        g.addColorStop(0,'#435d7a');g.addColorStop(1,'#273e59')
        ctx.fillStyle=g;ctx.fillRect(x,y,width,height)
        ctx.drawImage(o.canvas,x,y)
      }
    }
  }
  function interception(o){
    const draw=o.k.renderer.render.bind(o.k.renderer)
    o.perform=true
    o.k.renderer.render=(...args)=>{if(o.perform)draw(...args)}
  }
  const pair=await Promise.all([ref,now].map(mod=>new mod.MotionLab(canvas(),opts).load()))
  const [a,b]=pair
  report.device=b.k.device
  report.catalog=b.clips.map(c=>[c.id,c.frames])
  if(JSON.stringify(a.clips.map(c=>[c.id,c.frames]))!==JSON.stringify(report.catalog))throw Error('Catalog mismatch')
  for(const o of pair){o.timer=null;interception(o)}
  for(const spec of a.clips){
    if(smoke&&!samples.includes(spec.id))continue
    const yaw=({happy:.45,seat:.68,overhead:-.45,guide:-.35})[spec.id]??0
    for(const o of pair){o.cam.yaw=yaw;o.cam.span=spec.id==='overhead'?2.47:2.15}
    await Promise.all(pair.map(x=>x.select(spec.id,0)))
    const mid=spec.id==='seat'?63:Math.floor(spec.frames/2)
    for(let f=0;f<spec.frames;f++){
      const capture=f===0||f===mid||f===spec.frames-1
      if(smoke&&!capture)continue
      for(const o of pair){o.perform=capture;o.seek(f)}
      compare(a.k,b.k,spec.id,f,capture,f===mid)
    }
    await new Promise(r=>setTimeout(r,0))
  }
  for(const x of pair)x.dispose()
  const past=await Promise.all(history.map(async module=>{
    const o=await new module.CharacterAPI(canvas(),{...common,width,height,full:'turn'}).load()
    o.setView('full');interception(o);return o
  }))
  for(const [lo,hi] of [[701,1276],[1301,1397]]){
    for(let f=lo;f<=hi;f++){
      const capture=(f-lo)%64===0||f===hi||f===844
      if(smoke&&!capture)continue
      for(const o of past){o.perform=capture;o.sample(f).step(0)}
      compare(past[0].k,past[1].k,'history',f,capture)
      if(capture)await new Promise(r=>setTimeout(r,0))
    }
  }
  past.forEach(o=>o.dispose())
  report.totalPixels=report.images*width*height
  report.pass=!report.mismatches.length&&!report.unequalPixels&&(smoke||report.tested===2611)
  ctx.fillStyle='#99e1ce';ctx.font='18px "Microsoft YaHei"'
  ctx.fillText('WebGL 2    ·    '+report.images+' 组画面    ·    不同像素 '+report.unequalPixels.toLocaleString('en-US')+' / '+report.totalPixels.toLocaleString('en-US')+'    ·    数值检查 '+report.tested+' 帧',24,contact.height-22)
  report.contact=contact.toDataURL('image/png').split(',')[1]
  return report
}

