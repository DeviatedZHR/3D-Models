// Standalone offline check. Run with node >=22. Outputs are not a browser benchmark.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const url=n=>new URL(n,import.meta.url),json=(n,d)=>fs.writeFileSync(url(n),JSON.stringify(d,null,1))
const hash=a=>createHash('sha256').update(a).digest('hex')
globalThis.fetch=async u=>new Response(fs.readFileSync(u))
async function open(v,full){
 const base=url('../../V'+v+'/Site/assets/'),src=new URL('../src/',base)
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
const [B,C,b,c]=await Promise.all([open(42,true),open(43,true),open(42,false),open(43,false)])
const obj=B.metadata.objs,n=B.metadata.n
for(const x of [C,b,c]){
 for(const k of ['fitNames','objs','rig','morphs'])assert.deepEqual(B.metadata[k],x.metadata[k])
 for(const k of ['vertices','ids','del'])assert.equal(B.hashes[k],x.hashes[k])
}
assert.deepEqual(B.metadata.faceAction,C.metadata.faceAction)
assert.deepEqual(b.metadata.faceAction,c.metadata.faceAction)
assert.equal(B.hashes.triangles,b.hashes.triangles);assert.equal(C.hashes.triangles,c.hashes.triangles)
assert.equal(B.metadata.start,701);assert.equal(B.metadata.end,1276);assert.equal(B.metadata.bones,156);assert.equal(C.rigData.fitKeys.length,366)
const gone=['Game_0560','Game_0561']
const filtered=B.I.filter(i=>!gone.some(k=>i>=obj[k][0]&&i<obj[k][0]+obj[k][1]))
assert.deepEqual(filtered,C.I)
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
const rg=B.metadata.rig.map(b=>b.name)
const fmin=701,fmax=1276,F=576
const val=(x,k,f)=>x.rigData.weights[k*(x.metadata.end-x.metadata.start+1)+f-x.metadata.start]
function joint(x,name,f){
 let t=((f-x.metadata.start)*156+rg.indexOf(name))*7+4
 assert(rg.includes(name));return Array.from(x.rigData.anim.subarray(t,t+3))
}
const delta=(x,y)=>x.map((v,i)=>v-y[i])
function peak(x,y){let z=0;for(let i=0;i<x.length;i++)z=Math.max(z,Math.abs(x[i]-y[i]));return z}
const r={frames:F,range:[fmin,fmax],vertices:n,vertexFramePairs:F*n,triangles:[B.I.length/3,C.I.length/3],removed:gone,hashes:{v42:B.hashes,v43:C.hashes,v42_common:b.hashes,v43_common:c.hashes},
 rawDeltaPeakM:0,rawMatrixPeak:0,commonVsFullDeltaPeakM:0,commonVsFullMatrixPeak:0,fitDeltaPeak:0,fitCommonPeak:0,vertexPeakMM:0,vertexRmsMM:0,
 negative:0,positive:0,zero:0,negativeCommon:0,positiveCommon:0,fitCount:366,fitSamples:366*F,checkFit:{},rootPeakMM:0,rawAnimPeak:peak(B.rigData.anim,C.rigData.anim),waveHeightM:-1,waveHeightFrame:0}
const lines=['frame,negative_fit,positive_fit,fit_min,fit_max,root_x_m,root_y_m,root_z_m,wrist_L_z_m,wrist_R_z_m,skin_RMS_mm,skin_peak_mm']
const moving=process.argv.includes('--contacts'),w=moving?fs.openSync(url('motion.tmp'),'w'):null
const start=obj.Game_0844[0],end=obj.Game_0964[0]+obj.Game_0964[1]
if(moving){json('ranges.tmp',{start,end,obj,pivots:B.metadata.rig});fs.writeFileSync(url('tri.tmp'),C.I);fs.writeFileSync(url('vert.tmp'),C.V)}
let sum=0
const trace={}
for(let f=fmin;f<=fmax;f++){
 const common=f>=719&&f<=883
 let neg=0,pos=0,min=Infinity,max=-Infinity
 for(let k=0;k<366;k++){
   const e=val(C,k,f)
   assert(Number.isFinite(e))
   if(e<0)neg++;if(e>0)pos++;min=Math.min(min,e);max=Math.max(max,e)
   r.fitDeltaPeak=Math.max(r.fitDeltaPeak,Math.abs(e-val(B,k,f)))
   if(common)r.fitCommonPeak=Math.max(r.fitCommonPeak,Math.abs(e-val(b,k,f)),Math.abs(e-val(c,k,f)))
 }
 r.negative+=neg;r.positive+=pos;r.zero+=366-pos-neg;if(common){r.negativeCommon+=neg;r.positiveCommon+=pos}
 const t=sample(B,f),u=sample(C,f)
 r.rawMatrixPeak=Math.max(r.rawMatrixPeak,peak(t.M,u.M))
 r.rawDeltaPeakM=Math.max(r.rawDeltaPeakM,peak(t.d,u.d))
 if(common)for(const aux of [b,c]){
   const q=sample(aux,f)
   r.commonVsFullMatrixPeak=Math.max(r.commonVsFullMatrixPeak,peak(q.M,u.M))
   r.commonVsFullDeltaPeakM=Math.max(r.commonVsFullDeltaPeakM,peak(q.d,u.d))
 }
 const a=skin(B,t),d=skin(C,u)
 let err=0,worst=0
 for(let j=0;j<d.length;j+=3){
  const dist2=(a[j]-d[j])**2+(a[j+1]-d[j+1])**2+(a[j+2]-d[j+2])**2
  worst=Math.max(worst,dist2);err+=dist2
 }
 assert(Number.isFinite(err))
 r.vertexPeakMM=Math.max(r.vertexPeakMM,1000*Math.sqrt(worst));sum+=err
 const root=joint(C,'Root',f),L=joint(C,'DEF-Wrist.L',f),R=joint(C,'DEF-Wrist.R',f),s=joint(C,'DEF-Shoulder.L',f),h=L[2]-s[2]
 r.rootPeakMM=Math.max(r.rootPeakMM,1000*Math.hypot(...delta(root,joint(B,'Root',f))))
 if(f>=719&&f<=784&&h>r.waveHeightM){r.waveHeightM=h;r.waveHeightFrame=f}
 lines.push([f,neg,pos,min,max,...root,L[2],R[2],1000*Math.sqrt(err/n),1000*Math.sqrt(worst)].join(','))
 if(moving)fs.writeSync(w,d.subarray(3*start,3*end))
 if([701,719,736,750,758,784,813,844,883,915,928,1000,1057,1058,1065,1082,1192,1276].includes(f))trace[f]={root,L,R,active:neg+pos,negative:neg}
}
if(moving)fs.closeSync(w)
for(const [f,k]of [[736,'Fit_0938_01'],[758,'Fit_0538_01'],[1057,'Fit_0946_00'],[1058,'Fit_0538_00']]){
 const i=C.metadata.fitNames.indexOf('Game_'+k.substring(4,8)+'_'+k);assert(i>=0)
 r.checkFit[f]={name:k,percent:val(C,i,f)*100}
}
for(const [name,a,e]of [['full',701,1276],['walk',1092,1246]]){
 const shift=delta(joint(C,'Root',e),joint(C,'Root',a))
 r[name]={start:a,end:e,displacement:shift,xyM:Math.hypot(...shift.slice(0,2))}
}
r.vertexRmsMM=1000*Math.sqrt(sum/(n*F))
r.trace=trace
json('../Review/motion.json',r)
fs.writeFileSync(url('../Review/motion.csv'),lines.join('\n'))
console.log(JSON.stringify({...r,trace:null,hashes:null}))


