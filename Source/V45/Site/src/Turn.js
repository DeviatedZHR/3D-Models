// Extend the actual V43 track; frame ids 1277–1300 are a gap and not part of either play range.
export function extendTurn(data,bytes,info){
 const m=data.metadata,r=data.rigData,A=576,B=121,N=A+B;
 if(m.start!==701||m.end!==1276||info.start!==1301||bytes.byteLength!==B*(7*m.bones+366)*4)throw Error('Independent clip layout')
 const vals=new Float32Array(bytes.buffer,bytes.byteOffset),stop=7*m.bones*B
 const a=new Float32Array(N*7*m.bones);a.set(r.anim);a.set(vals.subarray(0,stop),r.anim.length)
 const w=new Float32Array(N*366)
 for(let i=0;i<366;i++){w.set(r.weights.subarray(i*A,i*A+A),i*N);w.set(vals.subarray(stop+i*B,stop+i*B+B),i*N+A)}
 for(const k of new Set([...Object.keys(m.faceAction),...Object.keys(info.faceAction)]))
   m.faceAction[k]=[...(m.faceAction[k]||Array(A).fill(0)),...(info.faceAction[k]||Array(B).fill(0))]
 r.anim=a;r.weights=w;m.end=1397
}