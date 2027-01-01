// Standalone offline check. Run with node >=22. Outputs are not a browser benchmark.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const url=n=>new URL(n,import.meta.url),json=(n,d)=>fs.writeFileSync(url(n),JSON.stringify(d,null,1))
const hash=a=>createHash('sha256').update(a).digest('hex')
globalThis.fetch=async u=>new Response(fs.readFileSync(u))
async function open(v,full){
 const base=url(v===44?'../Site/assets/':'../../V'+v+'/Site/assets/'),src=new URL('../src/',base)
 const {loadCharacter}=await import(new URL('CharacterLoader.js',src))
 const {createMotion}=await import(new URL('AnimationController.js',src))
 const obj=await loadCharacter({base,full})
 const glb=gunzipSync(fs.readFileSync(new URL('character.glb.gz',base)))
 const check=hash(glb)
 assert.equal(check,obj.metadata.assetHash)
 const V=obj.V
 return {...obj,mo:createMotion(obj),f32:new Float32Array(V.buffer),u16:new Uint16Array(V.buffer),pos:new Float32Array(obj.metadata.n*3),
    hashes:{decoder:hash(fs.readFileSync(new URL('CharacterLoader.js',src))),controller:hash(fs.readFileSync(new URL('AnimationController.js',src))),glb:check,vertices:hash(V),triangles:hash(obj.I),...Object.fromEntries(['animation','fitWeights','ids','del'].map((name,i)=>[name,hash(obj.rigData[['anim','weights','ids','del'][i]])]))}}
}
const B=await open(44,'turn'),n=B.metadata.n
function sample(x,f){
 const m=x.mo.raw(f),M=x.mo.poseMatrices(m),d=x.mo.deform(m)
 return {M,d}
}
function skin(x,{M,d}){
 const {V,f32,u16,pos}=x
 for(let i=0,j=0,r=0;i<n;i++,j+=3,r+=9){
   const a=f32[r]+d[j],b=f32[r+1]+d[j+1],c=f32[r+2]+d[j+2]
   let w1=0,w2=0,w3=0
   for(let k=0;k<4;k++){
     const wt=u16[2*r+14+k]/65535
     if(!wt)continue
     const z=V[4*r+24+k]*16
     w1+=wt*(M[z]*a+M[z+4]*b+M[z+8]*c+M[z+12])
     w2+=wt*(M[z+1]*a+M[z+5]*b+M[z+9]*c+M[z+13])
     w3+=wt*(M[z+2]*a+M[z+6]*b+M[z+10]*c+M[z+14])
   }
   pos[j]=w1;pos[j+1]=w2;pos[j+2]=w3
 }
 return pos
}

fs.mkdirSync(url('Scratch/'),{recursive:true})
const A=fs.existsSync(url('../../V43/Site/assets/full.json'))?await open(43,true):null,C=await open(44,true)
if(A)for(let k of ['glb','vertices','triangles','animation','fitWeights','ids','del'])assert.equal(A.hashes[k],C.hashes[k])
const fd=fs.openSync(url('Scratch/cloth.bin'),'w')
let ss=[]
fs.writeFileSync(url('Scratch/indices.bin'),B.I)
for(let i=701;i<=1397;i++){
 if(i>1276&&i<1301)continue
 const x=sample(B,i)
 if(A&&i<=1276){const y=sample(A,i);assert.deepEqual(x.M,y.M);assert.deepEqual(x.d,y.d)}
 const pos=skin(B,x)
 fs.writeSync(fd,pos.subarray(3*84000,3*104000))
 ss.push([i,x.M[12],x.M[13],x.M[14]])
}
fs.closeSync(fd)
if(A)json('../Review/trajectories.json',{root:ss,main576:{maxBone:0,maxFitFace:0},hashes:C.hashes})
