async function go(lab){
 const out={error:[],stats:[],preview:{}}
 const render=(name,camera,flags={})=>{
   Object.assign(lab.flags,{wire:false,support:false,layer:'full',joint:-1},flags)
   lab.camera(camera)
   out.preview[name]=lab.canvas.toDataURL()
   out.stats.push([name,lab.stats()])
   if(lab.k.gl.getError())out.error.push(name)
 }
 await lab.select('seat',0)
 lab.mode('auto')
 for(const f of [64,125]){
   const z=f===64?.64:.84
   lab.seek(f-1)
   render(f+'front',{span:1.9,yaw:0,z,pitch:.04})
   render(f+'rear',{span:1.9,yaw:Math.PI*.76,z,pitch:-.17})
   render(f+'feet',{span:.8,yaw:1.03,z:.28,pitch:.04})
   render(f+'joint',{span:1.65,yaw:.86,z,pitch:.1},{wire:true,support:true,layer:'body'})
 }
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
