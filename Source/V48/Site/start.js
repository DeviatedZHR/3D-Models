// Only use the local data shim in a file: tab. Ordinary servers load native ES modules.
(async()=>{
 if(location.protocol!=='file:'){await import('./src/main.js');return}
 const chunks=new Map()
 function load(n){
    if(!chunks.has(n))chunks.set(n,new Promise((resolve,reject)=>{
     const el=document.createElement('script')
     el.src='offline/'+n+'.js';el.onload=()=>{el.remove();resolve()};el.onerror=()=>reject(Error(n))
     document.head.append(el)
    }))
    return chunks.get(n)
 }
 window.KFiles={}
 window.KDownload=n=>load(n.startsWith('v47/')?n:n.endsWith('hd.webp')?'hd':n.startsWith('Face')?'faces':(n.startsWith('full')||n.startsWith('turn')||n==='legacy-body.gz'||n==='legacy-overlay.gz')?'full':'legacy')
 await Promise.all([load('core'),load('interactive')])
 await load('boot')
})().catch(e=>{document.querySelector('.poster').src='poster.png';document.body.classList.add('still','failed');document.querySelector('.loading').textContent='请完整解压后再打开';console.error(e)})
