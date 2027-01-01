(async()=>{
 if(location.protocol!=='file:'){await import('./src/lab.js');return}
 const chunks=new Map()
 function load(name){
   if(!chunks.has(name))chunks.set(name,new Promise((resolve,reject)=>{
     const script=document.createElement('script')
     script.src='offline/'+name+'.js';script.onload=()=>{script.remove();resolve()};script.onerror=()=>reject(Error(name))
     document.head.append(script)
   }))
   return chunks.get(name)
 }
 window.KFiles={}
 window.KDownload=n=>load(n.includes('/')?n:'lab/'+n)
 await load('core')
 await load('lab')
})().catch(e=>{window.loadFailure=e.stack;document.querySelector('#notice').textContent='载入失败，请完整解压后再打开。'+e.message;console.error(e)})
