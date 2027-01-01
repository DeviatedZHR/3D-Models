async function go(lab){
 const out={tests:[],error:[],stats:lab.stats(),preview:{}}
 function check(title,ok,v){out.tests.push([title,!!ok,v]);if(!ok)out.error.push(title)}
 const render=name=>{out.preview[name]=lab.canvas.toDataURL();check(name+' gl',lab.k.gl.getError()===0)}
 lab.seek(80)
 lab.mode('v45')
 render('v45');check('v45 disabled',!lab.k.support.mesh.visible)
 lab.mode('raw')
 render('raw')
 lab.mode('auto')
 render('auto');check('attached',lab.k.support.mesh.visible)
 lab.overlay({support:true})
 render('support')
 lab.overlay({wire:true})
 render('both')
 lab.overlay({support:false})
 render('wire')
 lab.camera({span:.95,z:1.06,yaw:.59})
 render('close')
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
