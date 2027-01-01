// Headless execution of the live decoder. No DOM, no GPU timing and no optional trim.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import T from '../Site/vendor/three.js'
import { loadLabModel } from '../Site/src/CharacterLoader.js'
import { createMotion } from '../Site/src/AnimationController.js'
import { LabLayers,parseLayers,sampleBones } from '../Site/src/LabTracks.js'
globalThis.fetch=async u=>new Response(fs.readFileSync(u))
const at=s=>new URL(s,import.meta.url),base=at('../Site/assets/')
const data=await loadLabModel(base),motion=createMotion(data)
const k={data,geo:new T.BufferGeometry(),baseBytes:0},layers=new LabLayers(k)
const {rig,n,objs}=data.metadata
const {anim}=data.rigData
const un=s=>new Uint8Array(gunzipSync(fs.readFileSync(new URL('lab/'+s+'.gz',base)))).buffer
const clips=JSON.parse(fs.readFileSync(new URL('lab/clips.json',base)))
const witness={}
const scratch=at('Scratch/')
fs.mkdirSync(scratch,{recursive:true})
const raw={pose:false,collision:false,plus:false},auto={pose:true,collision:true,plus:false}
for(const c of clips) {
 if(process.argv[2] && c.split!==process.argv[2]) continue
 const src=new Float32Array(un(c.id))
 const b=fs.readFileSync(at('../Motion/'+c.id+'.bin'))
 assert.equal(b.compare(new Uint8Array(src.buffer)),0)
 const group={}
 for(const name of ['pose','collision']) {
   assert.ok(c.parts.includes(name))
   group[name]=parseLayers(un(c.id+'-'+name),c.frames,n,name)
 }
 const rec={frames:c.frames,sha256:createHash('sha256').update(b).digest('hex'),maxJointMatrixDifference:0,maxRawDelta:0,maxHandDeltaMM:0}
 const filename=new URL(c.id+'-js.bin',scratch)
 const out=fs.openSync(filename,'w')
 const kernel=createHash('sha256')
 for(let i=0;i<c.frames;i++) {
   const j=Math.min(i+1,c.frames-1)
   const pass=flags=>{
      sampleBones(rig,src,i,j,0,anim,null,1)
      layers.apply(group,flags,i,j,0,null,1)
      assert.deepEqual(anim,src.subarray(i*anim.length,(i+1)*anim.length))
      const m=motion.poseMatrices({raw:true,take:[0,0,0]})
      assert.ok(m.every(Number.isFinite))
      return m
   }
   const a=pass(raw).slice()
   const buf=layers.pos.array
   for(let index=0;index<buf.length;index++) if(buf[index]!==0) rec.maxRawDelta=Math.max(rec.maxRawDelta,Math.abs(buf[index]))
   const d=pass(auto)
   for(let index=0;index<a.length;index++) rec.maxJointMatrixDifference=Math.max(rec.maxJointMatrixDifference,Math.abs(a[index]-d[index]))
   for(const name of ['Game_0844','Game_0848']) {
     const [start,num]=objs[name]
     for(let x=3*start;x<3*(start+num);x+=3) {
       if(buf[x]||buf[x+1]||buf[x+2]) rec.maxHandDeltaMM=Math.max(rec.maxHandDeltaMM,1000*Math.hypot(buf[x],buf[x+1],buf[x+2]))
     }
   }
   kernel.update(d);kernel.update(buf)
   // Write matrix and the nonzero span, plus a record if a zero span is encountered.
   let lo=0,hi=buf.length
   while(lo<hi&&buf[lo]===0)lo++
   while(hi>lo&&buf[hi-1]===0)hi--
   fs.writeSync(out,d)
   fs.writeSync(out,new Uint32Array([lo,hi]))
   fs.writeSync(out,buf.subarray(lo,hi))
 }
 fs.closeSync(out)
 rec.traceSHA256=kernel.digest('hex')
 witness[c.id]=rec
 console.log(c.id,c.frames)
}
fs.writeFileSync(new URL('witness-'+(process.argv[2]||'all')+'.json',scratch),JSON.stringify(witness,null,1))
k.geo.dispose()
