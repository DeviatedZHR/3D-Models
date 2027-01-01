async function go(lab){
 const result={stats:lab.stats(),tests:[],error:[],preview:{}}
 const check=(title,ok,value)=>{result.tests.push([title,!!ok,value]);if(!ok)result.error.push(title)}
 const q=s=>document.querySelector(s),click=s=>q(s).click()
 const swap=(s,v)=>{const t=q(s);t.value=String(v);return t.onchange()}
 const state=key=>click('[data-state='+key+']'),mode=key=>click('[data-mode='+key+']')
 const mesh=lab.k.support
 check('17 tracks + V48 trials',lab.clips.length>=19&&lab.clips.filter(c=>c.before).length===17&&lab.clips.some(c=>c.id==='overhead')&&lab.clips.some(c=>c.id==='wrist')&&q('#clip').options.length===lab.clips.length,lab.clips.length)
 check('F064 default',lab.frame===63&&lab.flags.layer==='body'&&!lab.k.mesh.visible&&mesh.wire.visible)
 const testWire=()=>{
   const body=mesh.body
   const mask=body.wire.geometry.attributes.editEdge.array
   check('actual editable edges',mask.reduce((s,x)=>s+Number(!x),0)===6*body.quads&&body.quads>100&&mesh.shorts.quads>100,[body.quads,mesh.shorts.quads])
 }
 testWire()
 result.preview.body=lab.canvas.toDataURL()
 const frame=lab.frame
 for(const f of [5,16,19,64,87,88,89,90,106,107,117,125]){
   Array.from(q('#markers').children).find(e=>e.textContent.endsWith(String(f))).click()
   check('marker '+f,lab.frame===f-1&&!lab.flags.v46)
 }
 lab.seek(frame)
 click('[data-layer=triangles]');check('triangle mask',mesh.body.mat.uniforms.lines.value===2)
 click('[data-layer=faceSide]');check('face side',mesh.body.mat.uniforms.faceSide.value===1&&!mesh.colors)
 const ids=new Set()
 for(const part of [mesh.body,mesh.shorts])part.ids.forEach((id,i)=>{if(part.weights[i]>0)ids.add(id)})
 check('weighted joints',q('#joint').options.length===ids.size+1,ids.size)
 for(const id of [1,2,37,39,41,101,103,105,109]){
   if(!ids.has(id))continue
   swap('#joint',id)
   check('heat '+id,!q('#gradient').hidden&&mesh.joint===id&&mesh.body.mat.uniforms.joint.value===id)
 }
 const presets=[...q('#presets').children]
 for(const p of presets.slice(1)){p.click();check('zoom '+p.textContent,Number.isFinite(lab.cam.x+lab.cam.y+lab.cam.z)&&lab.cam.span<1)}
 presets[0].click()
 state('under');check('under',mesh.shorts.wire.visible&&!lab.k.mesh.visible)
 mode('v46');check('previous liner',mesh.lining.mesh.visible&&mesh.oldBody.wire.visible&&!mesh.wire.visible)
 state('body');check('no liner',!mesh.lining.mesh.visible&&mesh.oldBody.wire.visible)
 state('full');check('full V46',mesh.lining.mesh.visible&&!mesh.body.mesh.visible&&lab.k.mesh.visible)
 mode('auto');check('full V48',!mesh.lining.mesh.visible&&mesh.body.mesh.visible&&mesh.shorts.mesh.visible&&lab.k.mesh.visible&&mesh.joint===-1&&!lab.flags.wire&&!lab.flags.support&&lab.frame===frame)
 result.preview.full=lab.canvas.toDataURL()
 const seatAnim=lab.anim.slice(),delta=lab.layers.pos.array.slice(),normal=lab.layers.nor.array.slice()
 const same=(a,b)=>a.length===b.length&&a.every((x,j)=>x===b[j])
 check('IK not selected by default',!q('#wrist').disabled&&!lab.flags.v47&&lab.take.id==='seat')
 await q('#wrist').onclick()
 check('independent wrist IK same time',lab.take.id==='wrist'&&lab.frame===63&&!same(lab.anim,seatAnim)&&same(lab.anim.slice(0,7),seatAnim.slice(0,7))&&!same(lab.layers.pos.array,delta)&&!same(lab.layers.nor.array,normal))
 await q('#wrist').onclick()
 check('return from wrist without residual',lab.take.id==='seat'&&lab.frame===63&&same(lab.anim,seatAnim)&&same(lab.layers.pos.array,delta)&&same(lab.layers.nor.array,normal))
 mode('v47');check('V47 frozen',lab.flags.v47&&q('[data-layer=collision]').disabled&&!q('[data-mode=v47]').disabled&&same(lab.anim,seatAnim))
 mode('auto');check('V47 to V48',!lab.flags.v47&&!lab.flags.v46&&same(lab.layers.pos.array,delta))
 for(const c of lab.clips){
   await swap('#clip',c.id)
   check('selection '+c.id,lab.take.id===c.id&&q('[data-mode=v46]').disabled===!lab.take.reference)
   check('previous ref '+c.id,q('[data-mode=v47]').disabled===!lab.take.previous&&q('#wrist').disabled===!['seat','wrist'].includes(c.id))
   for(const stateName of ['body','under','full']){
     state(stateName)
     const s=lab.stats()
     check('layer '+stateName+' '+c.id,mesh.body.mesh.visible&&mesh.shorts.mesh.visible===(stateName!=='body')&&lab.k.mesh.visible===(stateName==='full')&&lab.k.gl.getError()===0,[s.triangles,s.calls])
   }
 }
 document.body.textContent='RESULT'+JSON.stringify(result)+'ENDRESULT'
}
