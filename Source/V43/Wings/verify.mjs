import fs from 'node:fs'
import assert from 'node:assert/strict'
import {loadCharacter} from '../Site/src/CharacterLoader.js'
import {createMotion} from '../Site/src/AnimationController.js'
import {installWings} from './WingFlow.js'
globalThis.fetch=async url=>new Response(fs.readFileSync(url))
const dat=await loadCharacter({full:true}),{metadata:m,V,I,rigData}=dat
const motion=createMotion(dat)
let fl=new Float32Array(V.buffer,V.byteOffset,V.byteLength/4),ws=new Uint16Array(V.buffer,V.byteOffset,V.byteLength/2)
let st=new Float32Array(2*m.n),src=new Float32Array(3*m.n),ids=new Uint8Array(4*m.n),weights=new Uint16Array(4*m.n)
for(let i=0;i<m.n;i++){
 for(let k=0;k<3;k++)src[3*i+k]=fl[i*9+k]
 st[2*i]=fl[i*9+3];st[2*i+1]=fl[i*9+4]
 for(let k=0;k<4;k++){ids[4*i+k]=V[i*36+24+k];weights[4*i+k]=ws[i*18+14+k]}
}
const attrs={st,src,ids,weights,delta:rigData.delta}
const geo={attributes:Object.fromEntries(Object.entries(attrs).map(([k,array])=>[k,{array}])),
 index:{array:I,setUsage(){},clearUpdateRanges(){},addUpdateRange(){}},
 groups:m.draw.map((d,j)=>({start:d.start,count:d.count,materialIndex:j}))}
const buf=fs.readFileSync(new URL('../Site/assets/wings.bin',import.meta.url))
const orig=I.slice(),origUV=st.slice()
const sort=installWings(geo,m,buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength))
const start=geo.groups.at(-1).start
const wingIds=new Set(I.slice(start))
for(let i=0;i<m.n;i++){
 if(wingIds.has(i))assert(st[2*i]>=0&&st[2*i]<=1&&st[2*i+1]>=0&&st[2*i+1]<=9)
 else assert(st[2*i]===origUV[2*i]&&st[2*i+1]===origUV[2*i+1])
}
const groups=JSON.parse(fs.readFileSync(new URL('./mesh.json',import.meta.url)))
const byFirst=new Map()
groups.forEach((parts,ix)=>{
 let run=[]
 for(let row of parts){
    const pos=m.draw.find(d=>d.slot===row.slot).start+3*row.firstTriangle
    run.push(...orig.subarray(pos,pos+3*row.triangles))
 }
 byFirst.set(run[0],{run,ix})
})
function check(){
 let p=start,s=''
 for(let j=0;j<10;j++){
  let {run,ix}=byFirst.get(I[p])
  assert(!s.includes(ix));s+=ix
  for(let k=0;k<run.length;k++)if(I[p++]!==run[k])throw Error('index mismatch')
 }
 assert.equal(p,I.length)
 return s
}
const result={webAsset:m.tri,drawingGroups:geo.groups.length,wingVertices:wingIds.size,wingTriangles:(I.length-start)/3}
for(let pitch of [-45,0,45,'motion']){
 const orders=new Set()
 let num=0,t=0,updates=0
 for(let f=0;f<(pitch==='motion'?576:361);f++){
   const q=motion.raw(pitch==='motion'?701+f:719),M=motion.poseMatrices(q)
   motion.deform(q)
   const c={yaw:pitch==='motion'?0:f*Math.PI/180,pitch:pitch==='motion'?0:pitch*Math.PI/180}
   const a=performance.now();let b=sort(M,c,q);t+=performance.now()-a;num++;if(b)updates++
   const order=check();orders.add(order)
   assert.equal(sort(M,c,q),0)
 }
 result[pitch]={samples:num,orders:orders.size,updates,meanSortCpuMsInNode:+(t/num).toFixed(5)}
}
assert.deepEqual(orig.subarray(0,start),I.subarray(0,start))
fs.writeFileSync(new URL('./checked.json',import.meta.url),JSON.stringify(result,null,2));console.log(result)

