async function go(app,p){
 const result={stats:app.stats(),tests:[],error:[],head:app.input.head},check=(test,ok,x)=>{result.tests.push([test,!!ok,x]);if(!ok)result.error.push(test)}
 check('V46 live support',app.k.support?.mesh.visible&&app.k.support.mesh.material.uniforms.palette===app.k.look.uniforms.palette,app.k.support?.stats())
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
 // Authoritative blank and solid hit tests, independent of bounding box.
 let calls=[]
 const touch=app.touch.bind(app)
 app.touch=(k,sign)=>{calls.push(k);return touch(k,sign)}
 const empty=(str)=>{
   const box=app.canvas.getBoundingClientRect()
   target.dispatchEvent(new PointerEvent('pointer'+str,{clientX:box.x+4,clientY:box.y+3,pointerId:12,button:0,bubbles:true}))
 }
 empty('down');empty('up');tick();check('transparent corner ignored',calls.length===0,calls.slice())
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
  const k=app.k,mo=k.motion,rc=k.data.rigData,pts=k.geo.attributes.src.array;
  function lookDX(eyes,v){
    const m={...app.pose,raw:false,face:[0,0,v,0],action:0,eyes}
    const saved=new Float32Array(mo.deform({...m,face:[0,0,0,0]})),diff=mo.deform(m)
    let result=[0,0]
    for(const row of rc.faceKeys)if(row[0]==='LookRight'){
      for(let j=row[2];j<row[2]+row[3];j++){
        let i=3*rc.ids[j],s=pts[i]>0?0:1
        result[s]=Math.max(result[s],Math.abs(diff[i]-saved[i])*1e3)
      }
    }
    return result
  }
  for(const x of [-.77,.77]){
    const base=lookDX([0,0],x),left=lookDX([1,0],x),right=lookDX([0,1],x)
    check('gaze survives wink '+x,Math.min(...base)>.1&&Math.abs(left[1]-base[1])<.001&&Math.abs(right[0]-base[0])<.001&&left[0]===0&&right[1]===0,[base,left,right])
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
  click('#show-support');tick();check('live support zones',app.k.support.stats().colors)
  click('#show-wire');tick();check('wire on',app.k.support.stats().wire&&app.k.support.wire.visible)
  click('#show-wire');click('#show-support');tick();check('back to opaque shell',app.k.support.mesh.visible&&!app.k.support.stats().wire&&!app.k.support.stats().colors)
  const change=(s,v,event='change')=>{el(s).value=v;el(s).dispatchEvent(new Event(event))}
  for(const id of ['original','temporary','neutral']){
   change('#skin',id);await wait(()=>app.k.look.face===id);tick();check(id+' map',app.k.look.face===id)
  }
  for(const v of ['high','normal']){change('#quality',v);await wait(()=>app.k.look.quality===v);tick();check(v,app.k.look.quality===v,app.stats().textureBytes)}
  for(const name of ['light','ambient','rim','line']){change('#'+name,name==='light'?89:.7,'input');tick();check(name,Math.abs(app.k.settings[name]-(name==='light'?89*Math.PI/180:.7))<.01)}
  for(const v of [719,736,750,758,784,813,844,883]){
   change('#seek',v,'input');tick();check('F'+v,app.pose.raw&&app.pose.take[0]===v)
  }
  const count=calls.length
  change('#seek',844,'input');tick();const yaw=app.cam.yaw
  pointer('down',0,.7);pointer('move',.54,.78);tick(3);pointer('up',.54,.78);tick(6)
  check('orbit while fixed F844',app.frame===844&&app.pose.raw&&Math.abs(app.cam.yaw-yaw)>.02&&calls.length===count,[app.frame,app.cam.yaw,calls.slice(count)])
  tick(3);tap(0,0);tick();check('touch cannot interrupt seek',app.frame===844&&calls.length===count)
  change('#seek',883,'input');tick();
  click('#run');tick(30);check('playback24',Math.abs(app.frame-743)<.001,app.frame);click('#run');tick(4)
  click('#back');tick();check('step',app.frame===742,app.frame)
  click('#live');tick();check('resume',app.frame==null)
  change('#quality','still');check('poster',!app.visible&&app.canvas.hidden);change('#quality','normal');tick()
 }
 check('graphics',app.k.gl.getError()===0)
 app.dispose();check('teardown',app.life.signal.aborted&&app.k===null)
 document.body.textContent='RESULT'+JSON.stringify(result)+'ENDRESULT'
}
