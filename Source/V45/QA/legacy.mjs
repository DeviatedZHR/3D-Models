// Exact decoded legacy inputs. Node 22+. Reference is taken from the unmodified V44 workspace.
import { createHash } from 'node:crypto'
import fs from 'node:fs'
import { gunzipSync } from 'node:zlib'
import assert from 'node:assert/strict'
const sha=(...parts)=>parts.reduce((h,p)=>h.update(p),createHash('sha256')).digest('hex')
globalThis.fetch=async u=>new Response(fs.readFileSync(u))
async function read(version){
 const f=s=>new URL((version===45?'../Site/':'../../V44/Site/')+s,import.meta.url)
 const {default:T}=await import(f('vendor/three.js'))
 const {contactLayers}=await import(f('src/Contact.js'))
 const {loadCharacter}=await import(f('src/CharacterLoader.js'))
 const {createMotion}=await import(f('src/AnimationController.js'))
 const x=await loadCharacter({full:'turn',base:f('assets/')}),mo=createMotion(x)
 const packets=['full-contact','turn-contact'].map(s=>new Uint8Array(gunzipSync(fs.readFileSync(f('assets/'+s+'.gz')))).buffer)
 const geo=new T.BufferGeometry()
 const apply=contactLayers(T,geo,x.metadata.n,packets)
 const frames={}
 for(let i=701;i<=1397;i++){
  if(i>1276&&i<1301) continue
  const m=mo.raw(i)
  apply(m.take,{neck:true,lapel:true,skirt:true,sleeve:true})
  frames[i]=sha(mo.poseMatrices(m),mo.deform(m),geo.attributes.response.array,geo.attributes.dnWorld.array)
 }
 assert.equal(Object.keys(frames).length,673)
 const assets=['FaceNeutral.png','FaceSDF.png','Iris.png','surface.gz','wings.bin','Material_upper_body.webp','Material_lower_body.webp','Material_lower_body-hd.webp','Material_upper_body-hd.webp']
 return {mesh:sha(x.V,x.I),assets:Object.fromEntries(assets.map(s=>[s,sha(fs.readFileSync(f('assets/'+s)))])),frames}
}
const baseline=new URL('legacy44.json',import.meta.url)
if(process.argv.includes('--reference')){
 fs.writeFileSync(baseline,JSON.stringify(await read(44),null,1),{flag:'wx'})
 console.log('V44 reference locked')
}else{
 const ref=JSON.parse(fs.readFileSync(baseline)),test=await read(45)
 const bad=Object.keys(ref.frames).filter(f=>test.frames[f]!==ref.frames[f])
 const summary={pass:!bad.length&&ref.mesh===test.mesh&&JSON.stringify(ref.assets)===JSON.stringify(test.assets),
 tested:673,identical:673-bad.length,different:bad,meshIdentical:ref.mesh===test.mesh,assetChecks:Object.keys(ref.assets).map(k=>[k,ref.assets[k]===test.assets[k]]),
 sha256V44:sha(JSON.stringify(ref)),sha256V45:sha(JSON.stringify(test))}
 fs.writeFileSync(new URL('legacy45.json',import.meta.url),JSON.stringify(summary,null,1))
 console.log(summary)
 assert.ok(summary.pass)
}
