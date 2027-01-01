async function go(lab){
 const result={stats:lab.stats(),tests:[],error:[],preview:{}}
 const check=(test,ok,x)=>{result.tests.push([test,!!ok,x]);if(!ok)result.error.push(test)}
 const q=s=>document.querySelector(s),click=s=>q(s).click()
 const same=(a,b)=>a.length===b.length&&a.every((v,j)=>v===b[j])
 const checkZero=()=>lab.layers.pos.array.every(v=>!v)&&lab.layers.nor.array.every(v=>!v)
 const stats=lab.stats()
 if(lab.folder==='cross'){
   check('separate cross-check list',lab.clips.length===4&&lab.clips.every(c=>c.split==='cross'&&c.reference!==null))
   check('recorded and synthetic source labels',lab.clips.filter(c=>c.kind==='mocap').length===2&&lab.clips.filter(c=>c.kind==='ik').length===2)
   check('v46 cross check',!q('[data-mode=v46]').disabled&&q('#other').getAttribute('href')==='lab.html')
 }
 if(lab.folder==='moves')check('stress and unseen only',lab.clips.length===4&&lab.clips.every(c=>c.reference===null)&&q('[data-mode=v46]').disabled)
 check('continuous skinned body in raw',!!stats.support?.enabled&&stats.support.triangles>0&&stats.support.vertices>0&&lab.k.support.mesh.material.depthWrite,stats.support)
 check('shared pose palette',lab.k.support.mesh.material.uniforms.palette===lab.k.look.uniforms.palette)
 const original=lab.take.anim.slice(0,lab.anim.length)
 check('bind track untouched',same(lab.anim,original))
 check('no historical Fit',!lab.k.data.rigData.fitKeys&&lab.k.data.rigData.delta.every(v=>v===0))
 click('#next');check('step +1',lab.frame===1);click('#prev');check('step −1',lab.frame===0)
 click('#theme');check('background',document.body.classList.contains('day'))
 click('#side');check('camera side',lab.cam.yaw===Math.PI/2);click('#reset')
 if(lab.take.reference){
   lab.seek(7)
   for(const code of ['Digit1','Digit2','Digit3','Digit4']){
     window.dispatchEvent(new KeyboardEvent('keydown',{bubbles:true,code}))
     const id={Digit1:'v46',Digit2:'raw',Digit3:'auto',Digit4:'plus'}[code]
     check('same frame '+id,lab.frame===7&&q('[data-mode="'+id+'"]').classList.contains('active'))
   }
   click('[data-layer=support]');click('[data-layer=wire]')
   check('debug checkboxes',lab.stats().support.colors&&lab.stats().support.wire)
   click('[data-layer=support]');click('[data-layer=wire]')
   click('[data-mode=auto]')
 }
 for(const clip of lab.clips){
    await lab.select(clip.id,0)
    lab.mode('raw').seek(Math.floor(clip.frames/2))
    const at=lab.frame*lab.anim.length
    check('no stale patch '+clip.id,checkZero()&&lab.k.support.snapshot().every(row=>row.every(x=>!x)))
    check('palette '+clip.id,same(lab.anim,lab.take.anim.subarray(at,at+lab.anim.length)))
    if(clip.id===lab.clips[0].id)result.preview.raw=lab.canvas.toDataURL()
    const M=lab.matrices.slice()
    lab.mode('auto')
    check('auto preserves skeleton '+clip.id,same(M,lab.matrices))
    if(clip.id===lab.clips[0].id)result.preview.auto=lab.canvas.toDataURL()
    const d=lab.layers.pos.array.slice()
    const normals=lab.layers.nor.array.slice()
    const auto=lab.stats()
    const body=lab.k.support
    for(const [i,s]of [body.body,body.shorts].entries()){
      const packet=lab.take.body?.[i]
      const dst=new Float32Array(3*s.n)
      if(packet)for(let v=0;v<packet.idx.length;v++)for(let axis=0;axis<3;axis++)
        dst[3*packet.idx[v]+axis]=.00001*packet.x[3*(lab.frame*packet.idx.length+v)+axis]
      check('body packet '+i+' '+clip.id,!!packet&&same(s.delta,dst)&&s.geometry.attributes.position.array.every(Number.isFinite),packet?.idx.length)
    }
    lab.overlay({support:true,wire:true})
    check('colored body wire '+clip.id,lab.k.support.wire.visible&&lab.k.support.wire.geometry.attributes.position.count===auto.support.triangles*3&&lab.stats().support.colors)
    if(lab.take.previous){
      lab.mode('v47')
      const ref=lab.stats(),k=lab.take.previous
      check('V47 geometry and track '+clip.id,ref.support.enabled&&same(M,lab.matrices)&&auto.triangles===ref.triangles&&lab.flags.v47)
      const expected=new Float32Array(d.length),dn=new Int8Array(d.length)
      for(const key of ['pose','collision'])for(const row of k[key]){
        const start=row.table[lab.frame];if(start<0)continue
        for(let i=0;i<row.n;i++)for(let j=0;j<3;j++){
          const dst=3*row.idx[i]+j,src=start+3*i+j
          expected[dst]+=.00001*row.dx[src];dn[dst]=Math.min(127,Math.max(-126,dn[dst]+row.dn[src]))
        }
      }
      check('V47 exact playback '+clip.id,same(lab.layers.pos.array,expected)&&same(lab.layers.nor.array,dn))
      lab.mode('auto')
      check('V47 clear previous '+clip.id,same(d,lab.layers.pos.array)&&same(normals,lab.layers.nor.array))
    }
    if(lab.take.reference){
      lab.mode('v46')
      const ref=lab.stats()
      check('v46 same frame '+clip.id,!ref.support.enabled&&same(M,lab.matrices)&&ref.triangles-lab.k.support.lining.tris-auto.support.removed+auto.support.triangles+auto.support.shortsTriangles===auto.triangles&&ref.calls>0&&auto.calls>0,[ref.calls,auto.calls,ref.triangles,auto.triangles])
      // Independent integer-frame reconstruction from the older layer streams.
      const expected=new Float32Array(d.length)
      const normal=new Int8Array(d.length)
      for(const key of ['pose','collision'])for(const row of lab.take.reference[key]){
        const k=row.table[lab.frame]
        if(k<0)continue
        for(let i=0;i<row.n;i++)for(let axis=0;axis<3;axis++){
          const offset=3*row.idx[i]+axis,src=k+i*3+axis
          expected[offset]+=row.dx[src]*.00001
          normal[offset]=Math.max(-126,Math.min(127,normal[offset]+row.dn[src]))
        }
      }
      check('v46 archived layers '+clip.id,same(expected,lab.layers.pos.array)&&same(normal,lab.layers.nor.array))
      lab.mode('raw')
      check('v46 to raw '+clip.id,checkZero()&&lab.stats().support.enabled&&same(M,lab.matrices))
      lab.mode('auto')
      check('clear v46 '+clip.id,same(d,lab.layers.pos.array)&&same(normals,lab.layers.nor.array))
    }
    lab.overlay({support:false,wire:false})
    lab.mode('plus')
    if(!clip.parts.includes('plus'))check('no invented special '+clip.id,same(d,lab.layers.pos.array))
    lab.overlay({bones:true,colliders:true})
    check('debug '+clip.id,lab.debug.lines.visible&&lab.debug.lines.geometry.drawRange.count>100)
    if(clip.id===lab.clips[0].id)result.preview.bones=lab.canvas.toDataURL()
    lab.overlay({bones:false,colliders:false})
    check('WebGL '+clip.id,lab.k.gl.getError()===0)
 }
 lab.mode('auto')
 const before=lab.matrices.slice(),d=lab.layers.pos.array.slice()
 await lab.select(lab.clips[0].id,.42)
 const err=Math.max(...before.map((x,i)=>Math.abs(x-lab.matrices[i])))
 check('switch start',err<1e-5&&same(d,lab.layers.pos.array),err)
 for(let j=0;j<12;j++)lab.step(1/24)
 const after=lab.matrices.slice(),post=lab.layers.pos.array.slice()
 lab.seek(12)
 check('switch finish',!lab.blend&&same(after,lab.matrices)&&same(post,lab.layers.pos.array))
 lab.mode('raw')
 check('clean raw',checkZero());check('last gl',lab.k.gl.getError()===0)
 // In-memory parser / summation test only. Does not create any production patches.
 const layers=lab.layers
 const offset=3*22
 const block=(x,y)=>[{idx:new Uint32Array([22]),n:1,dx:new Int16Array([x,0,0]),dn:new Int8Array([y,0,0]),table:[0],min:offset,end:offset+3}]
 const spec={pose:block(31,4),collision:block(23,6),plus:block(-12,-3)}
 for(const [name,pose,collision,plus,x,y] of [['all',true,true,true,42,7],['without plus',true,true,false,54,10],['collision',false,true,false,23,6],['pose',true,false,false,31,4],['none',false,false,false,0,0]]){
   layers.apply(spec,{pose,collision,plus},0,0,0,null,1)
   check('memory unit '+name,Math.abs(layers.pos.array[offset]-x*.00001)<1e-8&&layers.nor.array[offset]===y)
 }
 for(const clip of lab.clips){
   if(!clip.parts.includes('pose'))continue
   await lab.select(clip.id,0)
   lab.mode('auto').seek(clip.frames*.465)
   const A=lab.layers.pos.array.slice(),B=lab.matrices.slice()
   lab.overlay({pose:false,collision:true})
   const C=lab.layers.pos.array.slice()
   lab.overlay({pose:true,collision:false})
   const P=lab.layers.pos.array
   let maxErr=0,peak=0
   for(let i=0;i<A.length;i++){
     maxErr=Math.max(maxErr,Math.abs(A[i]-C[i]-P[i]))
     peak=Math.max(peak,Math.abs(A[i]))
   }
   check('layer addition '+clip.id,maxErr<1e-6&&peak>0&&same(B,lab.matrices),[maxErr,peak])
 }
 // Test switch boundaries, including consecutive interrupts. Cache must not leak
 // into the first nonblended frame or an arbitrary later backwards seek.
 for(const clip of lab.clips){
   lab.mode('auto')
   const before=lab.matrices.slice(),bodyBefore=lab.k.support.snapshot(),dx=lab.layers.pos.array.slice(),dn=lab.layers.nor.array.slice()
   await lab.select(clip.id,.5)
   check('same first '+clip.id,bodyBefore.every((a,i)=>same(a,lab.k.support.snapshot()[i]))&&same(before,lab.matrices)&&same(dx,lab.layers.pos.array)&&same(dn,lab.layers.nor.array))
   for(let j=0;j<14;j++)lab.step(1/24)
   const m=lab.matrices.slice(),bodyAfter=lab.k.support.snapshot(),p=lab.layers.pos.array.slice(),n=lab.layers.nor.array.slice()
   lab.seek(0);lab.seek(14)
   check('same fresh '+clip.id,!lab.blend&&bodyAfter.every((a,i)=>same(a,lab.k.support.snapshot()[i]))&&same(m,lab.matrices)&&same(p,lab.layers.pos.array)&&same(n,lab.layers.nor.array))
 }
 check('no error after tests',lab.k.gl.getError()===0)
 result.last=lab.stats()
 document.body.textContent='RESULT'+JSON.stringify(result)+'ENDRESULT'
}


