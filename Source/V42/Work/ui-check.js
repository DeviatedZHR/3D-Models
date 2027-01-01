async function go(app,p){
 const result={stats:app.stats(),tests:[],error:[],head:app.input.head},check=(test,ok,x)=>{result.tests.push([test,!!ok,x]);if(!ok)result.error.push(test)}
 const el=s=>document.querySelector(s),click=s=>el(s).click()
 const tick=(n=1)=>{for(let i=0;i<n;i++)app.step(1/30)}
 const wait=async cb=>{for(let i=0;i<200&&!cb();i++)await new Promise(r=>setTimeout(r,20))}
 const target=p?el('#hit'):el('canvas')
 function pointer(name,x=0,y=0,type='mouse'){
  const [a,b,r]=app.input.head,rect=app.canvas.getBoundingClientRect()
  target.dispatchEvent(new PointerEvent('pointer'+name,{clientX:rect.x+rect.width*a+rect.height*x*r,clientY:rect.y+rect.height*b-rect.height*y*r,pointerType:type,pointerId:9,button:0,bubbles:true}))
 }
 const tap=(x,y)=>{pointer('down',x,y);pointer('up',x,y)}
 tick(4)
 pointer('move',1.3,1.2);tick(9);check('gaze+head',app.pose.face[2]>.05&&app.pose.p.Head[2]>.02,[...app.pose.face,...app.pose.p.Head])
 if(p){
   const j=el('summary');click('details summary');check('body details',j.parentNode.open)
   const h=el('#hello'),r=h.getBoundingClientRect();check('button uncovered',document.elementFromPoint(r.left+8,r.top+8)===h,r)
   const x=el('nav a');x.click();check('anchor',location.hash==='#work')
   scrollTo(0,300);check('scroll',scrollY>0,scrollY)
   click('#hello');tick(15);check('greeting',app.actor.gesture?.name==='wave')
   const b=p.getBoundingClientRect();pointer('down',0,0,'touch');pointer('move',-1,1,'touch');pointer('up',-1,1,'touch')
   check('drag touch',Math.abs(p.getBoundingClientRect().left-b.left)>5)
   const span=app.cam.span;click('#bigger');tick();check('scale',app.cam.span<span)
   click('#dismiss');check('hide',!app.visible&&p.hidden&&!app.perf.visible)
   click('#restore');tick();check('restore',app.visible&&!p.hidden)
 }else{
  for(const [x,y,name]of [[.79,0,'surprise'],[-.12,-.1,'wink'],[0,.9,'pat']]){
   tick(38);tap(x,y);tick(7);check('touch '+name,app.actor.reaction?.name===name,[app.actor.mood,...app.pose.eyes])
  }
  tick(60)
  pointer('down',0,0);pointer('move',1,1);pointer('up',1,1)
  check('rotate',Math.abs(app.cam.yaw)>.1,app.cam.yaw)
  const z=app.cam.span;target.dispatchEvent(new WheelEvent('wheel',{deltaY:-73}));check('zoom',app.cam.span<z,app.cam.span);click('#reset')
  for(const s of ['face','eye','full','half']){click('[data-cam="'+s+'"]');tick();check(s,app.view===s)}
  app.lookAt(.53,.12)
  for(const s of ['left','right','closed','smile','happy','thinking','surprised','serious','neutral']){
    click('[data-face="'+s+'"]');app.actor.nextBlink=Infinity;tick(12)
    const m=app.pose,[l,r]=m.eyes
    check(s,{left:l===1&&r===0,right:r===1&&l===0,closed:r===1&&l===1,smile:l===0&&r===0&&m.face[0]>.56&&m.face[2]>.1,happy:m.happy>.95,thinking:m.curious>.75,surprised:m.excited>.9,serious:m.face[1]<-.7,neutral:l===0&&r===0}[s],[l,r,...m.face])
  }
  click('#mouth');tick(9);check('speech',Object.values(app.pose.visemes).some(z=>z>.05),app.pose.visemes)
  click('#mouth');tick(16);check('speech release',Math.max(...Object.values(app.pose.visemes))<.001)
  app.lookAt(null);app.actor.nextBlink=app.actor.clock+.15;const closures=[]
  for(let i=0;i<23;i++){tick();closures.push(app.pose.eyes[0])}
  check('blink',Math.max(...closures)>.97&&closures.at(-1)<.01,closures)
  click('[data-move=wave]');tick(4);click('[data-move=bow]');click('[data-move=bow]');click('[data-move=wave]')
  let parts=[],max=0,old=0
  for(let i=0;i<242;i++){
    tick();const name=app.actor.gesture?.name||'idle'
    if(parts.at(-1)!==name)parts.push(name)
    const val=app.pose.skin[92];max=Math.max(max,i===0?0:Math.abs(val-old));old=val
  }
  check('interrupt+idle',parts.join('/')==='wave/bow/idle',[parts,max])
  click('#panel');check('panel',!el('.drawer').hidden)
  const change=(s,v,event='change')=>{el(s).value=v;el(s).dispatchEvent(new Event(event))}
  for(const id of ['original','temporary','neutral']){
   change('#skin',id);await wait(()=>app.k.look.face===id);tick();check(id+' map',app.k.look.face===id)
  }
  for(const v of ['high','normal']){change('#quality',v);await wait(()=>app.k.look.quality===v);tick();check(v,app.k.look.quality===v,app.stats().textureBytes)}
  for(const name of ['light','ambient','rim','line']){change('#'+name,name==='light'?89:.7,'input');tick();check(name,Math.abs(app.k.settings[name]-(name==='light'?89*Math.PI/180:.7))<.01)}
  for(const v of [719,736,750,758,784,813,844,883]){
   change('#seek',v,'input');tick();check('F'+v,app.pose.raw&&app.pose.take[0]===v)
  }
  click('#run');tick(30);check('playback24',Math.abs(app.frame-743)<.001,app.frame);click('#run');tick(4)
  click('#back');tick();check('step',app.frame===742,app.frame)
  click('#live');tick();check('resume',app.frame==null)
  change('#quality','still');check('poster',!app.visible&&app.canvas.hidden);change('#quality','normal');tick()
 }
 check('graphics',app.k.gl.getError()===0)
 app.dispose();check('teardown',app.life.signal.aborted&&app.k===null)
 document.body.textContent='RESULT'+JSON.stringify(result)+'ENDRESULT'
}
