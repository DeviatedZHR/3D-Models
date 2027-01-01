// Sparse post-skin displacement + change of one-ring, area-weighted normals.
// No changes to measured palettes, rest geometry, Fit curves or hand trajectories.
export function contactLayers(T,geo,count,packets,overlay){
 const list=[]
 for(const buf of [...packets,...(overlay?[overlay]:[])]){
 const extra=buf===overlay
 const at=new DataView(buf).getUint32(0,true)
 const [lo,hi,blocks]=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,at)))
 if(extra&&(lo!==0||hi!==672))throw Error('V47 archive overlay range')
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
   if(extra&&(['Game_0559','Game_0844','Game_0848','Game_0849','Game_0850','Game_0971'].includes(name)||group!=='pose'||indices.some(i=>i>=count)))throw Error('V47 overlay object '+name)
   let start=3*count,end=0
   for(const i of indices){start=Math.min(start,i*3);end=Math.max(end,i*3+3)}
   return {group,indices,n,table,dx,dn,active:false,lo,start,end,extra}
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
   // Older packets use external frame labels. V47 overlay is densely numbered.
   const index=f=>f<1301?f-701:f-725
   const rows=[]
   for(const r of list){
     const {table,lo,extra,start,end}=r
     const enable=extra||settings[r.group]
     const x=enable?(table[extra?index(a):a-lo]??-1):-1,y=enable?(table[extra?index(b):b-lo]??-1):-1
     const active=(x>=0&&w<1)||(y>=0&&w>0)
     if(!active&&!r.active)continue
     r.active=active
     A.array.fill(0,start,end);N.array.fill(0,start,end)
     A.addUpdateRange(start,end-start);N.addUpdateRange(start,end-start);bytes+=5*(end-start)
     if(active)rows.push([r,x,y])
   }
   for(const [{dx,dn,indices,n},x,y]of rows){
     for(let k=0,u=0;k<n;k++){
       const j=3*indices[k]
       for(let i=j;i<j+3;i++,u++){
         A.array[i]+=.00001*((x<0?0:(1-w)*dx[x+u])+(y<0?0:w*dx[y+u]))
         const d=Math.round((x<0?0:(1-w)*dn[x+u])+(y<0?0:w*dn[y+u]))
         N.array[i]=Math.min(127,Math.max(-127,N.array[i]+d))
       }
     }
   }
   if(bytes){A.needsUpdate=true;N.needsUpdate=true}
   return bytes
 }
}