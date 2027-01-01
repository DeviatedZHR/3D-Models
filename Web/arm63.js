/* Refit local seam, armpit and cuff contact patches in world space.
   Rest AABBs select potential neighbours on the same bound limb. Current
   positions make the contact decision, with 2 face + 9 edge SAT directions.
   Distances are metres. No action, time or baked correction input. */
function makeArm63(parts,rest,tri){
 const spans={},owner=new Int16Array(rest.length/3).fill(-1),faces={},names=[];
 const labels=['0935','0936','0938','0939','0940','0941','0942','0943','0972'];
 for(const [name,a,b] of parts){
  const key=name.replace(/^K2 \/ /,'').replace(/\.\d{3}$/,'');
  if(!labels.includes(key))continue;
  spans[key]=[a*3,b*3];faces[key]=[];owner.fill(names.length,a,b);names.push(key);
 }
 const eq=(a,b)=>Math.abs(rest[a]-rest[b])<1e-6&&Math.abs(rest[a+1]-rest[b+1])<1e-6&&Math.abs(rest[a+2]-rest[b+2])<1e-6;
 // Bind the two representations of each weld, including displacements accrued
 // during a previous sweep. The incident triangles are intentional neighbours.
 const mate=new Int32Array(rest.length);
 for(const key of ['0938','0939','0940']){
  let [start,stop]=spans[key], [p,q]=spans['0943'];
  for(let i=p;i<q;i+=3)for(let j=start;j<stop;j+=3)if(eq(i,j)){mate[i]=j;mate[j]=i;break}
 }
 const bb=new Float32Array(tri.length*2);
 function bounds(x,i){
  const a=3*tri[i],b=3*tri[i+1],c=3*tri[i+2],o=i*2;
  for(let k=0;k<3;k++){const u=x[a+k],v=x[b+k],w=x[c+k];bb[o+k]=Math.min(u,v,w);bb[o+3+k]=Math.max(u,v,w)}
 }
 for(let i=0;i<tri.length;i+=3)if(owner[tri[i]]>=0){
  bounds(rest,i);faces[names[owner[tri[i]]]].push(i);
 }
 function apart(i,j,h){
  const a=i*2,b=j*2;
  return bb[a]>bb[b+3]+h||bb[b]>bb[a+3]+h||bb[a+1]>bb[b+4]+h||bb[b+1]>bb[a+4]+h||bb[a+2]>bb[b+5]+h||bb[b+2]>bb[a+5]+h
 }
 const pair=[],touch=new Set();
 function patch(source,target,lo,hi,gap,joined=false){
  let A=faces[source].filter(i=>bb[i*2+5]>=lo&&bb[i*2+2]<=hi),B=faces[target].filter(i=>bb[i*2+5]>=lo-gap&&bb[i*2+2]<=hi+gap);
  for(let i of A)for(let j of B){
   if(apart(i,j,gap))continue;
   if(joined){
    let connected=false;
    for(let s=0;s<3;s++)for(let t=0;t<3;t++)if(mate[tri[i+s]*3]===tri[j+t]*3)connected=true;
    if(connected)continue;
   }
   pair.push(i,j);touch.add(i);touch.add(j)
  }
 }
 for(const [inner,rim,shell] of [['0935','0941','0938'],['0936','0942','0939']]){
  patch(inner,rim,.89,1.10,.004);
  patch(inner,shell,.89,1.10,.004);
  patch(shell,'0972',1.19,1.41,.006);
  patch(shell,'0943',1.18,1.42,.011,true);
 }
 // Keep the narrow connecting strip uncompressed. Push the surrounding panel
 // instead, with its matching weld carried along the same correction.
 patch('0940','0943',1.18,1.42,.008,true);
 const pairs=new Int32Array(pair),active=new Int32Array(touch);
 // At the narrow bridge competing normals can trap an inversion. Precompute
 // which separating directions agree with the untwisted garment.
 function restMask(i,j){
  const t=[tri[i]*3,tri[i+1]*3,tri[i+2]*3,tri[j]*3,tri[j+1]*3,tri[j+2]*3],e=[];
  for(let l=0;l<6;l++){const a=t[l],b=t[l===2?0:l===5?3:l+1];e.push(rest[b]-rest[a],rest[b+1]-rest[a+1],rest[b+2]-rest[a+2])}
  let mask=0;
  for(let q=0;q<11;q++){
   const a=q===0?9:q===1?0:3*Math.floor((q-2)/3),b=q===0?12:q===1?3:9+3*((q-2)%3);
   const nx=e[a+1]*e[b+2]-e[a+2]*e[b+1],ny=e[a+2]*e[b]-e[a]*e[b+2],nz=e[a]*e[b+1]-e[a+1]*e[b];
   const dot=k=>nx*rest[k]+ny*rest[k+1]+nz*rest[k+2];
   const x=dot(t[0]),y=dot(t[1]),z=dot(t[2]),r=dot(t[3]),s=dot(t[4]),u=dot(t[5]);
   if(Math.min(x,y,z)>Math.max(r,s,u))mask|=1<<q;
   if(Math.min(r,s,u)>Math.max(x,y,z))mask|=1<<(q+11)
  }
  return mask;
 }
 const masks=new Int32Array(pairs.length/2);
 for(let k=0;k<pairs.length;k+=2){
  const d=3*tri[pairs[k+1]];
  if(d>=spans['0943'][0]&&d<spans['0943'][1])masks[k/2]=restMask(pairs[k],pairs[k+1]);
 }
 const edges=new Float64Array(18);
 const old=new Float32Array(rest.length),changed=[],dirty=new Uint8Array(rest.length);
 let x,contacts,maxMM;
 function move(a,dx,dy,dz){
  if(!dirty[a]){dirty[a]=1;changed.push(a)}
  const tx=old[a]+dx,ty=old[a+1]+dy,tz=old[a+2]+dz;
  const norm=tx*tx+ty*ty+tz*tz,cap=.0018;
  if(norm>cap*cap){const r=cap/Math.sqrt(norm);dx=tx*r-old[a];dy=ty*r-old[a+1];dz=tz*r-old[a+2]}
  x[a]+=dx;x[a+1]+=dy;x[a+2]+=dz;old[a]+=dx;old[a+1]+=dy;old[a+2]+=dz;
 }
 function resolve(i,j,mask){
  const a=tri[i]*3,b=tri[i+1]*3,c=tri[i+2]*3,d=tri[j]*3,e=tri[j+1]*3,f=tri[j+2]*3;
  const s=edges;
  for(let k=0;k<3;k++){
   s[k]=x[b+k]-x[a+k];s[3+k]=x[c+k]-x[b+k];s[6+k]=x[a+k]-x[c+k];
   s[9+k]=x[e+k]-x[d+k];s[12+k]=x[f+k]-x[e+k];s[15+k]=x[d+k]-x[f+k];
  }
  let nx=0,ny=0,nz=0,best=1,sx=0,sy=0,sz=0,sbest=1;
  const margin=mask ? .00010 : .000045;
  for(let q=0;q<11;q++){
   const iw=q===0?9:q===1?0:3*Math.floor((q-2)/3),jw=q===0?12:q===1?3:9+3*((q-2)%3);
   const X=s[iw+1]*s[jw+2]-s[iw+2]*s[jw+1],Y=s[iw+2]*s[jw]-s[iw]*s[jw+2],Z=s[iw]*s[jw+1]-s[iw+1]*s[jw];
   const len=X*X+Y*Y+Z*Z;
   if(len<1e-23)continue;
   const A=x[a]*X+x[a+1]*Y+x[a+2]*Z,B=x[b]*X+x[b+1]*Y+x[b+2]*Z,C=x[c]*X+x[c+1]*Y+x[c+2]*Z;
   const D=x[d]*X+x[d+1]*Y+x[d+2]*Z,E=x[e]*X+x[e+1]*Y+x[e+2]*Z,F=x[f]*X+x[f+1]*Y+x[f+2]*Z;
   const p=Math.max(D,E,F)-Math.min(A,B,C),n=Math.max(A,B,C)-Math.min(D,E,F);
   const w=Math.sqrt(len),depth=Math.min(p,n);
   if(depth<=-margin*w)return;
   if(mask){
    const pos=(mask&(1<<q))?p:10,neg=(mask&(1<<(q+11)))?n:10,m=Math.min(pos,neg);
    if(m<sbest*w){
     sbest=m/w;const sign=(pos<=neg?1:-1)/w;sx=X*sign;sy=Y*sign;sz=Z*sign;
    }
   }
   if(depth<best*w){
    best=depth/w;const sign=(p<=n?1:-1)/w;nx=X*sign;ny=Y*sign;nz=Z*sign;
   }
  }
  if(mask&&best>0&&sbest<best+Math.min(.0007,best*2)){best=sbest;nx=sx;ny=sy;nz=sz}
  if(best>=1)return;
  const delta=Math.min(best+margin+.000016,.00175);
  if(delta<=0)return;
  const dx=delta*nx,dy=delta*ny,dz=delta*nz;
  for(let t=0;t<3;t++){
   const k=tri[i+t]*3;move(k,dx,dy,dz);if(mate[k])move(mate[k],dx,dy,dz)
  }
  ++contacts;
 }
 function step(xyz,dt,wind,reset){
  x=xyz;contacts=0;maxMM=0;
  const decay=reset?0:Math.exp(-Math.min(.1,Math.max(0,dt))/.032);
  // A sewn bridge is constrained on both sides. Replaying last step's offset
  // can hold a fold against a surface which has already moved away. Refit
  // those vertices from the skinned input, keeping warm starts on free cloth.
  const bridge=spans['0943'];
  let left=0;
  for(let a of changed){
   let mag=0;
   const release=mate[a]||(a>=bridge[0]&&a<bridge[1])?0:decay;
   for(let k=a;k<a+3;k++){old[k]*=release;mag+=old[k]*old[k]}
   if(mag<1e-14){dirty[a]=0;old[a]=old[a+1]=old[a+2]=0;continue}
   changed[left++]=a;x[a]+=old[a];x[a+1]+=old[a+1];x[a+2]+=old[a+2]
  }
  changed.length=left;
  for(let pass=0;pass<10;pass++){
   const before=contacts;
   for(let k=0;k<active.length;k++)bounds(x,active[k]);
   for(let q=0;q<pairs.length;q+=2){
    const i=pairs[q],j=pairs[q+1];if(!apart(i,j,.00011))resolve(i,j,masks[q/2]);
   }
   if(before===contacts)break;
  }
  for(let a of changed)maxMM=Math.max(maxMM,Math.sqrt(old[a]*old[a]+old[a+1]*old[a+1]+old[a+2]*old[a+2])*1000);
  return {contacts,maxMM}
 }
 return {step,candidates:pairs.length/2}
}
