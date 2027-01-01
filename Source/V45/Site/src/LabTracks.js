import T from '../vendor/three.js'
import {mix,clamp} from './math.js'

// The displacement packets are additive, in the order pose, collision, optional trim.
// Decoding them never touches the armature, position track, or unmodified geometry.
export function parseLayers(buf,frames,count,group){
 const len=new DataView(buf).getUint32(0,true)
 const [lo,hi,blocks]=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,len)))
 if(lo!==0||hi!==frames-1)throw Error('Wrong frame range '+group)
 let pos=4+len
 function read(Type,n){
   const end=pos+n*Type.BYTES_PER_ELEMENT
   if(end>buf.byteLength)throw Error('Short '+group)
   const data=pos%Type.BYTES_PER_ELEMENT?new Type(buf.slice(pos,end)):new Type(buf,pos,n)
   pos=end
   return data
 }
 const out=blocks.map(([g,name,rows,n])=>{
   if(g!==group||!Number.isInteger(n)||n<1||n>count)throw Error('Invalid block '+group+' '+name)
   const idx=read(Uint32Array,n),len=rows.length*n*3
   const dx=read(Int16Array,len),dn=read(Int8Array,len)
   const table=new Int32Array(frames);table.fill(-1)
   rows.forEach((i,j)=>{
     if(i<0||i>=frames||table[i]!==-1)throw Error('Bad row '+name)
     table[i]=j*n*3
   })
   let min=count,max=0
   for(const v of idx){min=Math.min(v,min);max=Math.max(v,max)}
   if(max>=count)throw Error('Vertex range '+name)
   return {idx,n,dx,dn,table,min:3*min,end:3*(max+1)}
 })
 if(pos!==buf.byteLength)throw Error('Trailing data '+group)
 return out
}

export class LabLayers{
 constructor(k){
   const n=k.data.metadata.n*3
   const add=(name,Type,norm=false)=>{
     const a=new T.BufferAttribute(new Type(n),3,norm).setUsage(T.DynamicDrawUsage)
     k.geo.setAttribute(name,a)
     return a
   }
   this.pos=add('response',Float32Array);this.nor=add('dnWorld',Int8Array,true)
   this.min=n;this.end=0;k.baseBytes+=n*5
   this.cost={}
 }
 snapshot(){
   const {min,end}=this
   return {min,end,pos:this.pos.array.slice(min,end),nor:this.nor.array.slice(min,end)}
 }
 apply(layers,flags,a,b,t,old,u){
   const P=this.pos,N=this.nor,xyz=P.array,nrm=N.array
   let min=xyz.length,end=0
   const sets=[]
   for(const name of ['pose','collision','plus']){
     this.cost[name]=0
     if(!flags[name]||!layers[name])continue
     const list=[]
     for(const row of layers[name]){
       const x=row.table[a],y=row.table[b]
       if((x<0||t===1)&&(y<0||t===0))continue
       min=Math.min(min,row.min);end=Math.max(end,row.end)
       list.push({row,x,y})
     }
     sets.push([name,list])
   }
   if(old){min=Math.min(min,old.min);end=Math.max(end,old.end)}
   const first=Math.min(min,this.min),last=Math.max(end,this.end)
   this.min=min;this.end=end
   if(first>=last)return 0
   xyz.fill(0,first,last);nrm.fill(0,first,last)
   for(const [name,list] of sets){
     const start=performance.now()
     for(const {row:{idx,n,dx,dn},x,y} of list){
       for(let j=0,r=0;j<n;j++){
         const v=idx[j]*3
         for(let k=v;k<v+3;k++,r++){
           xyz[k]+=.00001*((x<0?0:(1-t)*dx[x+r])+(y<0?0:t*dx[y+r]))
           nrm[k]=Math.min(127,Math.max(-126,nrm[k]+Math.round((x<0?0:(1-t)*dn[x+r])+(y<0?0:t*dn[y+r]))))
         }
       }
     }
     this.cost[name]=performance.now()-start
   }
   if(old){
     for(let i=min;i<end;i++){
       const j=i-old.min
       const has=i>=old.min&&i<old.end
       xyz[i]=mix(has?old.pos[j]:0,xyz[i],u)
       nrm[i]=Math.round(mix(has?old.nor[j]:0,nrm[i],u))
     }
   }
   for(const a of [P,N]){a.clearUpdateRanges();a.addUpdateRange(first,last-first);a.needsUpdate=true}
   return 5*(last-first)
 }
}

// Preserve the world-space samples at integer frames. Use sign-corrected quaternion
// interpolation. During a crossfade blend offsets in parent space to preserve length.
export function sampleBones(rig,src,a,b,t,dst,old,u){
 const stride=rig.length*7,A=a*stride,B=b*stride
 if(old&&u===0){dst.set(old);return}
 if(!old&&t===0){dst.set(src.subarray(A,A+stride));return}
 const pose=old?new Float32Array(stride):dst
 const roto=(to,i,left,l,right,r,w)=>{
   let dot=0,n=0
   for(let j=0;j<4;j++)dot+=left[l+j]*right[r+j]
   const fac=dot<0?-w:w
   for(let j=0;j<4;j++){
     const v=to[i+j]=(1-w)*left[l+j]+fac*right[r+j];n+=v*v
   }
   const s=1/Math.sqrt(n)
   for(let j=0;j<4;j++)to[i+j]*=s
 }
 for(let i=0;i<stride;i+=7){
   roto(pose,i,src,A+i,src,B+i,t)
   for(let j=i+4;j<i+7;j++)pose[j]=mix(src[A+j],src[B+j],t)
 }
 if(!old)return
 const q=new T.Quaternion(),p=new T.Vector3(),r=new T.Vector3()
 const local=(buf,k,parent,v)=>v.set(buf[k+4]-buf[parent+4],buf[k+5]-buf[parent+5],buf[k+6]-buf[parent+6])
    .applyQuaternion(q.fromArray(buf,parent).normalize().invert())
 for(let i=0;i<stride;i+=7){
   const parent=rig[i/7].parent*7
   roto(dst,i,old,i,pose,i,u)
   if(parent<0||parent>=i){
     for(let k=i+4;k<i+7;k++)dst[k]=mix(old[k],pose[k],u)
   }else{
     local(old,i,parent,p);local(pose,i,parent,r)
     p.lerp(r,u).applyQuaternion(q.fromArray(dst,parent))
     dst[i+4]=dst[parent+4]+p.x;dst[i+5]=dst[parent+5]+p.y;dst[i+6]=dst[parent+6]+p.z
   }
 }
}

