async function go(lab){
 const out={preview:{},tests:[],error:[]}
 await lab.select('seat',0)
 Object.assign(lab.opts,{w:720,h:870})
 lab.mode('auto')
 lab.camera({trackRoot:true,yaw:0,pitch:0,z:.825,span:1.92,x:0,y:0})
 out.camera=lab.cam
 for(const f of [16,64,107,117,125]){
   lab.seek(f-1)
   out.preview['-'+String(f).padStart(3,'0')]=lab.canvas.toDataURL('image/png')
   out.tests.push(['F'+f,lab.k.gl.getError()===0])
   if(!out.tests.at(-1)[1])out.error.push(f)
 }
 out.stats=lab.stats()
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
