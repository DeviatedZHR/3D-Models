// Two straight-on viewports for each of two background colors. No alpha substitution or image effects.
const c=document.querySelector('canvas'),ctl=new AbortController()
const k=new CharacterRenderer(c,{capture:true}),base=new URL('/V44/Site/assets/',location.href)
const r=await loadCharacter({base});await k.attach(r,base,ctl.signal,'normal')
const f719=k.motion.raw(719)
const film=document.createElement('canvas'),p=film.getContext('2d',{alpha:false})
film.width=1920;film.height=1160
k.size(960,540)
const out={device:k.device,shots:{},frames:[]},N=288
const mode=new URL(location.href).searchParams.get('mode')
const chunk=Number(new URL(location.href).searchParams.get('chunk')||0),first=48*chunk;const samples=mode==='check'?[0,34,72,133,144,215,265]:Array.from({length:288},(_,i)=>first+i)
const Y=(i)=>i*2*Math.PI/N
const cams=[{span:.445,z:1.478},{span:.60,z:.835}]
const index=k.geo.index,beginWing=k.geo.groups.at(-1).start
const buffA=new Uint8Array(960*540*4),buffB=new Uint8Array(960*540*4)
let previousIndex=null
out.orderTests=[]
function orderQA(frame){
 const gl=k.gl
 const sorted=index.array.subarray(beginWing)
 if(previousIndex===null){previousIndex=sorted.slice();return}
 let changed=false
 for(let i=0;i<sorted.length;i++)if(sorted[i]!==previousIndex[i]){changed=true;break}
 if(!changed)return
 const keep=sorted.slice()
 function setOrder(a){
  sorted.set(a);index.clearUpdateRanges();index.addUpdateRange(beginWing,a.length);index.needsUpdate=true
 }
 // Off-record diagnostic pass only, same camera, previous order. Restore before recording next panel.
 gl.readPixels(0,0,960,540,gl.RGBA,gl.UNSIGNED_BYTE,buffA)
 setOrder(previousIndex)
 k.renderer.render(k.scene,k.camera)
 gl.readPixels(0,0,960,540,gl.RGBA,gl.UNSIGNED_BYTE,buffB)
 setOrder(keep)
 previousIndex=keep
 let eight=0,thirtyTwo=0,max=0,total=0
 for(let i=0;i<buffA.length;i+=4){
  const d=Math.max(Math.abs(buffA[i]-buffB[i]),Math.abs(buffA[i+1]-buffB[i+1]),Math.abs(buffA[i+2]-buffB[i+2]))
  if(d>8)eight++
  if(d>32)thirtyTwo++
  max=Math.max(max,d)
  total+=d
 }
 out.orderTests.push({frame,eight,thirtyTwo,max,total})
}
function faceLabel(t,x,y,color,font){
  p.font=font;p.fillStyle=color;p.fillText(t,x,y)
}
if(first>0){
 const M=k.motion.poseMatrices(f719)
 k.motion.deform(f719)
 for(let i=0;i<first;i++)k.sortBundles(M,{yaw:Y(i),pitch:.025+.182*Math.sin(Y(i)*2)},f719)
 previousIndex=index.array.slice(beginWing)
}
for(const i of samples){
  const yaw=Y(i),pitch=.025+.182*Math.sin(yaw*2)
  p.fillStyle='#131f31';p.fillRect(0,0,film.width,film.height)
  faceLabel('V44    银发与光羽',36,50,'#f0f4ff','600 29px "Microsoft YaHei"')
  faceLabel('深色背景',830,49,'#9ee1e3','500 21px "Microsoft YaHei"')
  faceLabel('浅色背景',998,49,'#dce9ff','500 21px "Microsoft YaHei"')
  faceLabel('F719     /     2K 贴图     /     24 fps',365,50,'#afc4db','22px "Segoe UI"')
  faceLabel('水平 '+(yaw*180/Math.PI).toFixed(1)+'°',1540,50,'#dce9ff','21px "Microsoft YaHei"')
  faceLabel('俯仰 '+(pitch*180/Math.PI).toFixed(1)+'°',1730,50,'#dce9ff','21px "Microsoft YaHei"')
  p.fillStyle='#9ee1e3';p.fillRect(0,77,(i+1)/N*film.width,3)
  for(let row=0;row<2;row++){
    for(let j=0;j<2;j++){
      k.renderer.setClearColor([0x202f45,0xe5ebf5][j],1)
      k.render({x:0,y:0,yaw,pitch,...cams[row]},f719)
      if(k.gl.getError())throw Error('WebGL '+i)
      p.drawImage(c,j*960,80+row*540);if(row===1&&j===0)orderQA(i)
    }
  }
  p.fillStyle='#131f31';p.fillRect(0,616,1920,8)
  await capture43(film,i)
  out.frames.push([i,yaw,pitch,k.geo.index.version])
}
out.stats=k.stats()
k.dispose()
document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'



