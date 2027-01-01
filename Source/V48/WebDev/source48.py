"""Patch entrypoints in the V48 fork once. Does not touch the source version."""
from pathlib import Path
site=Path(__file__).resolve().parents[1]/'Site'
def modify(name,d):
 f=site/name
 t=f.read_text('utf8')
 for key,r in d.items():
  assert key in t,(name,key)
  t=t.replace(key,r)
 f.write_text(t,'utf8')
for n in ('index.html','mascot.html','lab.html','body.html'):
 if n in ['index.html','mascot.html']:modify(n,{'V47':'V48',**({'KEYSTONE 47':'KEYSTONE 48','>47</small>':'>48</small>'}if n=='index.html'else{})})
 else:
  modify(n,{'V47':'V48','>47</small>':'>48</small>',' / 47':' / 48','1 · 2 · 3 · 4':'1 — 6','<button data-mode="v46">V46 自动</button>':'<button data-mode="v46" title="1">V46 自动</button><button data-mode="v47" title="5">V47 自动</button>','<button data-mode="plus">自动＋专项</button>':'<button data-mode="plus" title="4">自动＋专项</button><button id="wrist" title="6 · 对比腕部 IK 和原动捕">腕部 IK</button>'})
modify('src/CharacterLoader.js',{'V47':'V48'})
modify('src/CharacterRenderer.js',{"'V47 lab'":"'V48 lab'",'     const r=await fetch(new URL(file,base)':"""     if((this.forcedReference??new URLSearchParams(location.search).has('v47'))&&/^(legacy|interactive)-(body|overlay)\.gz$/.test(file))file='v47/'+file
     const r=await fetch(new URL(file,base)"""})
modify('src/MotionLab.js',{
 'joint:-1,v46:false':'joint:-1,v46:false,v47:false',
 """     const combined=await Promise.all(['cross','moves'].map""":"""     const combined=await Promise.all(['cross','moves','trial'].map""",
 '   await k.attach(data':"""   else if(this.folder==='lab'){
     const trial=await this.read('clips.json','trial')
     this.clips=[...clips,...trial.map(c=>({...c,folder:'trial'}))]
   }
   await k.attach(data""",
 '   if(spec.reference!==null){':"""   const frozen=async (version,list)=>{
     const data={pose:next.pose,collision:next.collision,caps:next.caps,body:version==='v47'?next.body:null}
     await Promise.all(list.map(async key=>{
       const buf=await this.read(id+'-'+key+'.gz',version)
       data[key]=key==='body'?this.k.support.decode(buf,spec.frames):key==='caps'?new Float32Array(buf):parseLayers(buf,spec.frames,this.k.data.metadata.n,key)
     }))
     return data
   }
   if(spec.before)next.previous=await frozen('v47',spec.before)
   if(spec.reference!==null){""",
 '   if(this.flags.v46&&!next.reference)this.flags.v46=false':"""   if(this.flags.v46&&!next.reference)this.flags.v46=false
   if(this.flags.v47&&!next.previous)this.flags.v47=false""",
 "'auto','plus','v46'":"'auto','plus','v46','v47'",
 "   Object.assign(this.flags,{v46:name==='v46',pose:":"""   if(name==='v47'&&this.take&&!this.take.previous)throw Error('没有匹配的 V47 轨道')
   Object.assign(this.flags,{v46:name==='v46',v47:name==='v47',pose:""",
 'const current=flags.v46?take.reference:take':'const current=flags.v46?take.reference:flags.v47?take.previous:take',
 'this.debug.update(flags.v46?':'this.debug.update((flags.v46||flags.v47)?'
})
modify('src/lab.js',{
 'markerList=[5,16,64,87,106,107,117,125]':'markerList=[5,16,19,64,87,88,89,90,106,107,117,125]',
 "const name=()=>lab.flags.v46?'v46':":"const name=()=>lab.flags.v46?'v46':lab.flags.v47?'v47':",
 "const valid=take.pose&&take.collision":"""const valid=take.pose&&take.collision
   const swap=labEl('#wrist')
   swap.disabled=busy&&false||!['seat','wrist'].includes(take.id)||!lab.clips.some(c=>c.id==='wrist')
   swap.textContent=take.id==='wrist'?'返回动捕':'腕部 IK'
   swap.classList.toggle('active',take.id==='wrist');swap.setAttribute('aria-pressed',String(take.id==='wrist'))""",
 "extra:'另行导入":"blind:'V48 独立留出',wrist:'V48 腕部试验',overhead:'双臂高举测试',extra:'另行导入",
 "v46:'V46 历史对照',raw:'V47 基础蒙皮',auto:'V47 自动修正'":"v46:'V46 历史对照',v47:'V47 基线',raw:'V48 基础蒙皮',auto:'V48 自动修正'",
 "?!take.reference:!valid":"?!take.reference:b.dataset.mode==='v47'?!take.previous:!valid",
 "?v46||!valid":"?v46||lab.flags.v47||!valid",
 "markers.hidden=take.id!=='seat'":"""if(lab.flags.v47)labEl('#why').textContent='V47 同一帧，载入封存的身体与服装增量。'
   markers.hidden=!['seat','wrist'].includes(take.id)""",
 "'independent','extra']":"'independent','overhead','blind','wrist','extra']",
 ' function seekTo(f)':""" labEl('#wrist').onclick=async()=>{
   if(busy||!['seat','wrist'].includes(lab.take.id))return
   const frame=lab.frame,target=lab.take.id==='seat'?'wrist':'seat'
   play(false);busy=choose.disabled=true;notice.hidden=false;notice.textContent='正在载入同帧对照…'
   try{await lab.select(target,0);lab.mode('auto').seek(frame);notice.hidden=true;controls();status()}
   catch(e){notice.textContent=e.message;console.error(e)}
   finally{busy=choose.disabled=false;last=0}
 }
 function seekTo(f)""",
 "   const viewMode={Digit1:":"   if(e.code==='Digit6'){labEl('#wrist').click();return}\n   const viewMode={Digit5:'v47',Digit1:",
 'busy&&false||':'',
 "if(labParams.has('frame')||(inspectBody&&start.id==='seat'))":"if(labParams.has('frame')||(inspectBody&&start.id==='seat'))"
})

