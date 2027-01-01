from pathlib import Path
import re,json,base64,sys
p=Path(__file__).resolve().parent
site=p.parent/'Site'
q=site/'src'
def code(names=None):
 body=[]
 for f in (['math','Light','AnimationController','Companion','Turn','Contact','CharacterLoader','CharacterMaterial','WingFlow','CharacterRenderer']+(names or [])):
  s=(q/(f+'.js')).read_text('utf-8-sig')
  s=re.sub(r'^import .+$|^export default .+$|^export \{[^}]+\}.*$', '',s,flags=re.M)
  body.append(s.replace('export ','').replace('import.meta.url','moduleUrl'))
 return '\n'.join(body)
def payload(other=[],small=False):
 names=['contacts.gz','model.json','character.glb.gz','surface.gz','wings.bin','motion.gz','FaceNeutral.png','FaceSDF.png','Iris.png','Material_lower_body.webp','Material_upper_body.webp']+other
 assets={f:base64.b64encode((site/'assets'/f).read_bytes()).decode() for f in names}
 for f in q.glob('*.glsl'):assets[f.name]=base64.b64encode(f.read_bytes()).decode()
 return assets
def wrap(files):return 'Object.assign(globalThis.KFiles??={},'+json.dumps(files)+')'
def script(app):return (site/'vendor/three.js').read_text().split('export default THREE')[0]+"""
;(async()=>{
const T=THREE,moduleUrl=new URL('./src/main.js',location.href)
const fetch=async (url,opt)=>{
 const n=decodeURI(new URL(url,location.href).pathname.split('/').at(-1))
 if(!globalThis.KFiles[n]){if(globalThis.KDownload)await KDownload(n);if(!KFiles[n])throw Error('No bundled '+n)}
 const raw=globalThis.KFiles[n];const b=Uint8Array.fromBase64?Uint8Array.fromBase64(raw):Uint8Array.from(atob(raw),c=>c.charCodeAt(0))
 return new Response(b,{headers:{'Content-Type':n.endsWith('webp')?'image/webp':n.endsWith('png')?'image/png':'application/octet-stream'}})
}
"""+app+"""
})().catch(e=>{if(typeof wait!=='undefined')clearInterval(wait);document.body.textContent='ERROR '+e+' '+e.stack;console.error(e)})"""
def qa(file,app,other=[],names=[],html='<canvas></canvas>'):
 s='<!DOCTYPE html><meta charset="utf-8"><style>body{background:#243448}</style><body>'+html+'<script>const begin=performance.now();const wait=setInterval(()=>{let m=performance.now(),acc=0;for(let i=0;i<65000;i++)acc+=Math.sin(i+m);window.__waiting=acc},1);'+wrap(payload(other))+';'+script(code(names)+'\n'+app).replace('</script>','<\\/script>')+'</script></body>'
 (p/(file+'.html')).write_text(s,'utf8')
if __name__=='__main__':
 qa('show',"""const c=document.querySelector('canvas'),ctl=new AbortController()
 const k=new CharacterRenderer(c,{capture:true}),base=new URL('./assets/',location.href)
 const r=await loadCharacter({base});await k.attach(r,base,ctl.signal,'normal')
 k.size(750,800);const m=k.motion.raw(719);k.render({yaw:0,pitch:.025,span:.45,x:0,y:0,z:1.49},m)
 const out=[k.stats(),c.toDataURL('image/png')];clearInterval(wait);document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
 """)
