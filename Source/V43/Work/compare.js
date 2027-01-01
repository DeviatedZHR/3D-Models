const layers=[]
for(const version of [42,43]){
 const {CharacterAPI}=await import('/V'+version+'/Site/src/CharacterAPI.js')
 const ca=document.createElement('canvas')
 const app=new CharacterAPI(ca,{width:720,height:960,manual:true,capture:true,full:true})
 await app.load()
 Object.assign(app.cam,{x:0,y:0,z:.935,yaw:0,pitch:.026,span:2.14})
 layers.push(app)
}
const recording=document.createElement('canvas'),g=recording.getContext('2d',{alpha:false})
recording.width=1440;recording.height=960
const bg=g.createLinearGradient(0,0,0,960)
bg.addColorStop(0,'#1b283d');bg.addColorStop(.5,'#364861');bg.addColorStop(1,'#233046')
const out={frames:[],stats:layers.map(a=>a.stats())}
for(let f=701;f<=1276;f++){
 g.fillStyle=bg;g.fillRect(0,0,1440,960)
 const phase=f<784?'挥手':f<884?'行礼':f<958?'落座':f<1038?'坐稳':f<1092?'起身':f<1247?'行走':'复位'
 const frame=[]
 for(const [j,a] of layers.entries()){
  a.sample(f).step(1/24)
  if(a.k.gl.getError())throw Error('WebGL F'+f)
  g.drawImage(a.canvas,j*720,0)
  g.fillStyle=j?'#93e6dc':'#cfdbef';g.font='600 24px Segoe UI'
  g.fillText('V'+(42+j)+'    /    WEBGL 2',42+720*j,54)
  g.fillStyle='#dce3ee';g.font='19px Microsoft YaHei'
  g.fillText(phase+'    ·    F'+f+'    /    24 fps',464+720*j,53)
  frame.push(...a.pose.take,...a.pose.skin.slice(12,15))
 }
 g.fillStyle='#ffffff33';g.fillRect(720,28,1,897);g.fillRect(46,931,1348,2)
 g.fillStyle='#93e6dc';g.fillRect(46,931,1348*(f-700)/576,2)
 out.frames.push(frame)
 await capture43(recording,f-701)
}
for(const a of layers)a.dispose()
document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
