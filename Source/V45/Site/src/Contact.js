// Sparse post-skin displacement + change of one-ring, area-weighted normals.
// No changes to measured palettes, rest geometry, Fit curves or hand trajectories.
export function contactLayers(T,geo,count,packets){
 const list=[]
 for(const buf of packets){
 const at=new DataView(buf).getUint32(0,true)
 const [lo,hi,blocks]=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,at)))
 let pos=4+at
 function read(type,n){
   let end=pos+n*type.BYTES_PER_ELEMENT
   const data=new type(buf.slice(pos,end));pos=end
   if(data.length!==n)throw Error('Contact data truncated')
   return data
 }
 list.push(...blocks.map(([group,name,rows,n])=>{
   const indices=read(Uint32Array,n),len=rows.length*n*3,dx=read(Int16Array,len),dn=read(Int8Array,len)
   const table=new Int32Array(hi-lo+1);table.fill(-1)
   rows.forEach((i,j)=>table[i]=j*n*3)
   return {group,indices,n,table,dx,dn,active:false,lo}
 }))
 if(pos!==buf.byteLength)throw Error('Contact data size')}
 // Only spend GPU bandwidth on active runs. Shader ignores the constants when absent.
 if(!list.length)return null
 const A=new T.BufferAttribute(new Float32Array(3*count),3).setUsage(T.DynamicDrawUsage)
 const N=new T.BufferAttribute(new Int8Array(3*count),3,true).setUsage(T.DynamicDrawUsage)
 geo.setAttribute('response',A);geo.setAttribute('dnWorld',N)
 let lastA,lastB,lastW,lastMask
 return function apply(take,settings){
   const [a,b,w]=take,mask=(settings.lapel?1:0)|(settings.neck?2:0)|(settings.skirt?4:0)|(settings.sleeve?8:0)
   if(a===lastA&&b===lastB&&w===lastW&&mask===lastMask)return 0
   lastA=a;lastB=b;lastW=w;lastMask=mask
   let bytes=0;A.clearUpdateRanges();N.clearUpdateRanges()
   // Clear previous-take spans first, then scatter the active take.
   let passes=packets.length;while(passes-- >0)for(const r of list){
     if(packets.length>1&&Number(a>=r.lo&&a<r.lo+r.table.length)===passes)continue
     const {dx,dn,indices,n,table,lo}=r
     const x=settings[r.group]?(table[a-lo]??-1):-1,y=settings[r.group]?(table[b-lo]??-1):-1
     const active=(x>=0&&w<1)||(y>=0&&w>0)
     if(!active&&!r.active)continue
     r.active=active
     for(let k=0,u=0;k<n;k++){
       const j=3*indices[k]
       for(let i=j;i<j+3;i++,u++){
         A.array[i]=.00001*((x<0?0:(1-w)*dx[x+u])+(y<0?0:w*dx[y+u]))
         N.array[i]=Math.round((x<0?0:(1-w)*dn[x+u])+(y<0?0:w*dn[y+u]))
       }
     }
     const s=indices[0]*3,l=3*(indices[n-1]+1)-s;A.addUpdateRange(s,l);N.addUpdateRange(s,l);bytes+=5*l
   }
   if(bytes){A.needsUpdate=true;N.needsUpdate=true}
   return bytes
 }
}