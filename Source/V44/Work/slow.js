const layers=[]
for(const version of [0,1]){
 const {CharacterAPI}=await import('/V44/Site/src/CharacterAPI.js')
 const ca=document.createElement('canvas')
 const app=new CharacterAPI(ca,{width:720,height:960,manual:true,capture:true,full:'turn'})
 await app.load()
 const on=!!version
 Object.assign(app.k.settings,{neck:on,sleeve:on,skirt:on,lapel:on})
 app.setView('full')
 Object.assign(app.cam,{x:0,y:0,z:.839,yaw:0,pitch:.026,span:2.11})
 layers.push(app)
}
const recording=document.createElement('canvas'),g=recording.getContext('2d',{alpha:false})
recording.width=1440;recording.height=960
const bg=g.createLinearGradient(0,0,0,960)
bg.addColorStop(0,'#1b283d');bg.addColorStop(.5,'#364861');bg.addColorStop(1,'#233046')
const out={frames:[],stats:layers.map(a=>a.stats())}
const samples=[]
for(const [lo,hi] of [[787,798],[889,899],[1052,1071],[1178,1197],[1335,1353]])for(let f=lo;f<=hi;f+=.5)samples.push(f)
for(const [id,f] of samples.entries()){
 g.fillStyle=bg;g.fillRect(0,0,1440,960)
 const phase=f<784?'挥手':f<884?'行礼':f<958?'落座':f<1038?'坐稳':f<1092?'起身':f<1247?'行走':f<1301?'复位':'转身'
 const frame=[]
 for(const [j,a] of layers.entries()){
  const yaw=f<810?.31:f<1000?.22:f<1100?-.33:f<1300?-.81:-.65
  Object.assign(a.cam,{z:f>=1000&&f<1100?.69:.83,span:1.25,yaw,pitch:.11});a.view='eye'
  a.sample(f).step(1/48)
  if(a.k.gl.getError())throw Error('WebGL F'+f)
  g.drawImage(a.canvas,j*720,0)
  g.fillStyle=j?'#93e6dc':'#cfdbef';g.font='600 24px Segoe UI'
  g.fillText('V44    /    '+(j?'CONTACT ON':'CONTACT OFF'),42+720*j,54)
  g.fillStyle='#dce3ee';g.font='19px Microsoft YaHei'
  g.fillText(phase+'    ·    F'+f+'    /    0.5×',464+720*j,53)
  frame.push(...a.pose.take,...a.pose.skin.slice(12,15))
 }
 g.fillStyle='#ffffff33';g.fillRect(720,28,1,897);g.fillRect(46,931,1348,2)
 g.fillStyle='#93e6dc';g.fillRect(46,931,1348*(id+1)/samples.length,2)
 if(layers[0].pose.skin.some((v,i)=>v!==layers[1].pose.skin[i])) throw Error('bone '+f)
 out.frames.push(frame)
 await capture43(recording,id)
}
for(const a of layers)a.dispose()
document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
