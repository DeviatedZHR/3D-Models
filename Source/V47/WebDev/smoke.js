async function go(lab){
 const out={tests:[],error:[],stats:lab.stats(),preview:{}}
 function check(title,ok,v){out.tests.push([title,!!ok,v]);if(!ok)out.error.push(title)}
 const render=name=>{out.preview[name]=lab.canvas.toDataURL();check(name+' gl',lab.k.gl.getError()===0)}
 lab.seek(80)
 lab.mode('v46')
 render('v46');check('v46 disabled',!lab.k.support.mesh.visible)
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
 await lab.select('seat',0)
 lab.seek(63)
 lab.camera({span:1.67,yaw:0,z:.71})
 lab.mode('auto');lab.overlay({wire:false,support:false});render('seat')
 lab.overlay({layer:'body',wire:true,support:true});render('body')
 lab.mode('v46');render('old')
 lab.mode('auto');lab.overlay({layer:'under',wire:false,support:false});render('under')
 lab.overlay({layer:'body',joint:101,wire:true});render('joint')
 lab.overlay({layer:'body',joint:-1,wire:false,faceSide:true});render('normal')
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
