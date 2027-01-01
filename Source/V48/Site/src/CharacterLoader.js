import {extendTurn} from './Turn.js'
// V42: retain the production signed corrective decoder, consume standard GLB accessors for the GPU.
// The authored FBX serves as reference only. No FBX or base64 payloads are required for playback.
const byType={5120:Int8Array,5121:Uint8Array,5122:Int16Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}
const lanes={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}
function requireData(ok,label){if(!ok)throw Error('Keystone shape or asset mismatch: '+label)}
async function inflate(file,stats,bytes){
  if(bytes[0]===31&&bytes[1]===139){
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
    return new Uint8Array(await new Response(stream).arrayBuffer())
  }
  return bytes
}
function restore(metadata,parts,mesh){
 const {raw,packed}=parts
 function un(key,stride){
  const [at,len]=metadata.segments[key],u=new Uint8Array(len),n=len/stride
  requireData(Number.isInteger(n)&&at+len<=raw.length,key)
  for(let j=0;j<stride;j++){
   let x=0
   for(let i=0;i<n;i++){x=(x+raw[at+j*n+i])&255;u[stride*i+j]=x}
  }
  return u.buffer
 }
 function floats(k){
  const [at,len]=metadata.segments[k]
  return new Float32Array(raw.slice(at,at+len).buffer)
 }
 const V=mesh?.V||new Uint8Array(un('vertices',36)),I=mesh?.I||new Uint32Array(un('triangles',4))
 requireData(V.length===36*metadata.n&&I.length===3*metadata.tri,'index or vertex count')
 const ids=new Uint32Array(un('morphIds',4)),del=new Int16Array(un('morphVec',6))
 const fitKeys=metadata.morphs.filter(q=>typeof q[0]==='number'),faceKeys=metadata.morphs.filter(q=>typeof q[0]==='string')
 const fit=new Float32Array(3*metadata.n),delta=new Float32Array(fit.length)
 const anim=floats('animation'),weights=floats('fitWeights'),frames=metadata.end-metadata.start+1
 requireData(weights.length===366*frames&&fitKeys.length===(mesh?366:362)&&metadata.bones===156&&anim.length===frames*156*7&&del.length===3*ids.length,'animation counts')
 // Preserve 366-row addressing for unchanged parts only. Never reassign legacy
 // skin, hand or pant indices to the new body.
 const replaced=/^Game_(0559|0844|0848|0849|0850)_/
 const retained=mesh?fitKeys.filter(row=>!replaced.test(metadata.fitNames[row[0]])):fitKeys
 if(mesh)requireData(retained.length===284,'V48 compatible Fit count')
 const rigData={ids,del,fitKeys:retained,faceKeys,fit,delta,anim,weights,last:null}
 return {metadata,rigData,V,I}
}
function readGlb(bytes,m){
 const file=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 requireData(file.getUint32(0,true)===0x46546c67&&file.getUint32(4,true)===2&&file.getUint32(8,true)===bytes.byteLength,'glTF 2 header')
 const jlength=file.getUint32(12,true),at=28+jlength
 requireData(file.getUint32(16,true)===0x4e4f534a&&file.getUint32(24+jlength,true)===0x004e4942,'glTF chunks')
 const gltf=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+jlength)))
 function accessor(id){
  const ac=gltf.accessors[id],v=gltf.bufferViews[ac.bufferView],Ctor=byType[ac.componentType]
  requireData(!ac.sparse&&!v.byteStride,'typed accessor')
  return new Ctor(bytes.buffer,bytes.byteOffset+at+(v.byteOffset||0)+(ac.byteOffset||0),ac.count*lanes[ac.type])
 }
 const mesh=gltf.meshes[0],skin=gltf.skins[0],attrs=mesh.primitives[0].attributes
 requireData(mesh.primitives.length===m.draw.length&&skin.joints.length===m.bones,'draws and joints')
 const vertexView=gltf.bufferViews[gltf.accessors[attrs.POSITION].bufferView]
 requireData(vertexView.byteStride===36&&vertexView.byteLength===36*m.n,'interleaved chunks')
 const vertexStart=at+(vertexView.byteOffset||0)
 const V=bytes.slice(vertexStart,vertexStart+vertexView.byteLength),uv=new Float32Array(V.buffer)
 for(let i=4;i<uv.length;i+=9)uv[i]=1-uv[i]
 const I=new Uint32Array(m.tri*3)
 for(let i=0;i<m.draw.length;i++){
  const op=m.draw[i],part=mesh.primitives[i],range=accessor(part.indices)
  requireData(gltf.materials[part.material].name===op.name&&range.length===op.count,'slot '+op.name)
  I.set(range,op.start)
 }
 for(let b=0;b<m.bones;b++){
  const t=m.rig[b],j=skin.joints[b],n=gltf.nodes[j]
  requireData(t.name===n.name&&(t.parent<0?skin.skeleton===j:gltf.nodes[skin.joints[t.parent]].children.includes(j)),'bone '+b)
 }
 return {V,I}
}
export async function loadCharacter({legacy=false,base=new URL('../assets/',import.meta.url),full=false,signal}={}){
 const stats={files:{},mode:legacy?'V41 mesh.gz':(full?'V48 GLB full':'V48 GLB')}
 const start=performance.now()
 const url=new URL(base,globalThis.location?.href||import.meta.url)
 async function load(file){
  const t=performance.now()
  const res=await fetch(new URL(file,url),{signal})
  if(!res.ok)throw Error(file+' '+res.status)
  const data=new Uint8Array(await res.arrayBuffer())
  const read=performance.now()
  const raw=await inflate(file,stats,data)
  stats.files[file]={received:data.length,inflated:raw.length,readMs:read-t,inflateMs:performance.now()-read}
  return raw
 }
 const [text,raw,glb]=await Promise.all([load(legacy?'legacy.json':full?'full.json':'model.json'),load(legacy?'mesh.gz':full?'full.gz':'motion.gz'),legacy?null:load('character.glb.gz')])
 const begin=performance.now()
 const metadata=JSON.parse(new TextDecoder().decode(text))
 requireData(raw.length===metadata.bytes,'payload length')
 const out=restore(metadata,{raw},glb?readGlb(glb,metadata):null)
 if(full==='turn'&&!legacy)extendTurn(out,await load('turn.gz'),JSON.parse(new TextDecoder().decode(await load('turn.json'))))
 stats.decodeMs=performance.now()-begin;stats.elapsedMs=performance.now()-start
 stats.bytes=Object.values(stats.files).reduce((s,x)=>s+x.received,0)
 stats.retainedBytes=[out.V,out.I,...Object.values(out.rigData)].reduce((s,x)=>s+(x?.byteLength||0),0)
 return {...out,stats}
}
export default loadCharacter

// V48 laboratory never requests the older takes, their Fit weights or their contacts.
export async function loadLabModel(base,signal){
 const stats={files:{},mode:'V48 lab',bytes:0}
 async function get(name){
   const res=await fetch(new URL(name,base),{signal})
   if(!res.ok)throw Error(name+' '+res.status)
   const bytes=new Uint8Array(await res.arrayBuffer())
   stats.files[name]={received:bytes.length};stats.bytes+=bytes.length
   return inflate(name,stats,bytes)
 }
 const [json,glb]=await Promise.all([get('model.json'),get('character.glb.gz')])
 const metadata=JSON.parse(new TextDecoder().decode(json))
 const mesh=readGlb(glb,metadata)
 Object.assign(metadata,{start:0,end:0,faceAction:{},morphs:[],segments:{}})
 const rigData={anim:new Float32Array(7*metadata.bones),delta:new Float32Array(3*metadata.n),faceKeys:[],changed:false}
 return {metadata,rigData,...mesh,stats}
}

