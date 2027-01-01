const c=document.querySelector('canvas'),app=new CharacterAPI(c,{capture:true,manual:true,width:1104,height:960})
await app.load()
const recording=document.createElement('canvas'),g=recording.getContext('2d',{alpha:false})
recording.width=1280;recording.height=960
let bg=g.createRadialGradient(790,330,39,740,375,850)
bg.addColorStop(0,'#3c526c');bg.addColorStop(1,'#101d32')
const shots={},out={shots,stats:app.stats(),frames:[]},ease01=u=>ease(u)
let label='视线跟随'
async function compose(i){
 g.fillStyle=bg;g.fillRect(0,0,1280,960)
 g.fillStyle='#90d9d9';g.font='bold 17px Segoe UI'
 g.fillText('K E Y S T O N E     /     4 3',62,86)
 g.fillRect(62,111,45,3);g.font='600 36px Microsoft YaHei';g.fillStyle='white'
 g.fillText(label,60,174)
 g.fillStyle='#b2c6dc';g.font='18px Segoe UI'
 g.fillText('Three.js  ·  WebGL 2',62,214)
 g.fillText((i/24).toFixed(2)+' s     /     15.00 s',62,883)
 g.fillStyle='#70869e';g.fillRect(62,902,192,2)
 g.fillStyle='#a2eeee';g.fillRect(62,902,(i+1)/360*192,2)
 g.drawImage(c,176,0)
 await capture43(recording,i)
}
function tapHere(dx,dy){
 const [x,y,r]=app.input.head,b=c.getBoundingClientRect()
 for(const event of ['pointerdown','pointerup'])c.dispatchEvent(new PointerEvent(event,{clientX:b.x+x*b.width+dx*r*b.height,clientY:b.y+y*b.height-dy*r*b.height,button:0,pointerId:1,bubbles:true,pointerType:'mouse'}))
}
for(let i=0;i<360;i++){
 const t=i/24
 if(i<40)app.lookAt(.71*sin(t*3.45),.64*sin(t*2.16+.27))
 if(i===40){app.lookAt(null);tapHere(.25,-.31);label='轻触脸颊'}
 if(i===69){tapHere(.01,.78);label='轻抚发顶'}
 if(i===113){app.play('wave');label='挥手问候'}
 if(i===195){app.play('bow');label='俯身行礼'}
 if(i===302){app.setExpression('smile').lookAt(.32,.15).setSpeaking(true);label='微笑与口型'}
 if(i===342)app.setSpeaking(false).lookAt(null)
 const z=ease01((i-85)/28)-ease01((i-294)/30)
 Object.assign(app.cam,{span:.54+1.18*z,z:1.466-.286*z,yaw:.33*ease01((i-180)/42)-.33*ease01((i-269)/44)-.14*sin(t*1.22)*(1-z)})
 app.step(1/24);await compose(i)
 const m=app.pose
 if(app.k.gl.getError())throw Error('frame '+i)
 out.frames.push([i,app.actor.mood,...m.eyes,...m.take,...m.face,...Object.values(m.visemes)])
}
app.dispose()
document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
