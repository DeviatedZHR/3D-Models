// Local same-shell contact. The bind pose builds a sparse neighbourhood
// of non-adjacent material triangles. For a true crossing, find the least
// translation along the two normals and nine edge-pair axes, then solve
// for a plane that separates only the contacting vertices.
function makeThickness66(parts,rest,tri){
 const ids=new Int8Array(rest.length/3),hip=[],leg=[],list=[];
 for(const [label,s,t]of parts){
  let key=label.startsWith('B1 / ')?1:label.startsWith('K2 / 0940')?2:label.startsWith('K2 / Cascade')?3:0;
  if(key)ids.fill(key,s,t);
  if(label.startsWith('K2 / 0972'))for(let j=3*s;j<3*t;j+=3){
   let z=rest[j+2];
   if(Math.abs(rest[j])<.16){
    if(z>.824&&z<.891)hip.push(j+1);
    if(z>.629&&z<.682)leg.push(j+1);
   }
  }
 }
 for(let k=0;k<tri.length;k+=3){
  const i=tri[k],id=ids[i];
  if(!id)continue;
  const a=i*3,b=tri[k+1]*3,c=tri[k+2]*3;
  const z=Math.min(rest[a+2],rest[b+2],rest[c+2]);
  // Exclude the lateral armhole. Preserve the fitted outer-body seams.
  
  if(id===2&&z>1.15&&Math.abs(rest[a]+rest[b]+rest[c])>.3)continue;
  if(z<(id===3?1.012:id===2?1.287:1.116))list.push(a,b,c);
 }
 const T=new Int32Array(list),n=T.length/3,bb=new Float32Array(6*n),F=new Float64Array(4*n);
 function bounds(v,i){
  const a=T[i*3],b=T[i*3+1],c=T[i*3+2],j=i*6;
  for(let k=0;k<3;k++){
   const x=v[a+k],y=v[b+k],z=v[c+k];
   bb[j+k]=Math.min(x,y,z);bb[j+k+3]=Math.max(x,y,z);
  }
  const ux=v[b]-v[a],uy=v[b+1]-v[a+1],uz=v[b+2]-v[a+2];
  const wx=v[c]-v[a],wy=v[c+1]-v[a+1],wz=v[c+2]-v[a+2];
  const x=uy*wz-uz*wy,y=uz*wx-ux*wz,z=ux*wy-uy*wx,len=1/Math.sqrt(x*x+y*y+z*z+1e-30);
  F[i*4]=x*len;F[i*4+1]=y*len;F[i*4+2]=z*len;F[i*4+3]=(v[a]*x+v[a+1]*y+v[a+2]*z)*len;
 }
 function apart(v,i,j,d){
  const x=F[4*i],y=F[4*i+1],z=F[4*i+2],w=F[4*i+3],a=T[3*j],b=T[3*j+1],c=T[3*j+2];
  const p=x*v[a]+y*v[a+1]+z*v[a+2]-w,q=x*v[b]+y*v[b+1]+z*v[b+2]-w,r=x*v[c]+y*v[c+1]+z*v[c+2]-w;
  return p>d&&q>d&&r>d||p< -d&&q< -d&&r< -d;
 }
 const chunks=[[],[],[],[]],link=new Int32Array(n+1),seen=[];
 for(let i=0;i<n;i++){bounds(rest,i);chunks[ids[T[i*3]/3]].push(i)}
 const pairs=Array.from({length:n},()=>[]);
 for(let key=1;key<=3;key++){
  const band=chunks[key].sort((i,j)=>bb[6*i]-bb[6*j]),gap=key===3?.00045:key===2?.011:.0058;
  for(let q=0;q<band.length;q++){
   const i=band[q],x=6*i,a=T[i*3],b=T[i*3+1],c=T[i*3+2];
   for(let r=q+1;r<band.length;r++){
    const j=band[r],y=j*6;
    if(bb[y]>bb[x+3]+gap)break;
    if(bb[x+1]>bb[y+4]+gap||bb[x+4]+gap<bb[y+1]||bb[x+2]>bb[y+5]+gap||bb[x+5]+gap<bb[y+2])continue;
    const d=T[j*3],e=T[j*3+1],f=T[j*3+2];
    if(a===d||a===e||a===f||b===d||b===e||b===f||c===d||c===e||c===f)continue;
    const lim=key===3?.0018:key===2?.016:.006;if(apart(rest,i,j,lim)||apart(rest,j,i,lim))continue;
    if(i<j)pairs[i].push(j);else pairs[j].push(i);
   }
  }
 }
 for(let i=0;i<n;i++){
  link[i]=seen.length;
  for(let j of pairs[i])seen.push(j);
 }
 link[n]=seen.length;
 const J=new Int32Array(seen),work=new Int32Array(seen.length*2),Q=new Int32Array(6),D=new Float64Array(6);

 let round=0;
 function project(v,i,j){
  const a=i*3,b=j*3;
  Q[0]=T[a];Q[1]=T[a+1];Q[2]=T[a+2];Q[3]=T[b];Q[4]=T[b+1];Q[5]=T[b+2];
  let score=Infinity,best=Infinity,nx=0,ny=0,nz=0;
  for(let s=0;s<11;s++){
   const e=s<=1?s*3:(s-2)/3|0,f=s<=1?e:(s-2)%3+3;
   const A=Q[e],B=Q[e===2?0:e===5?3:e+1],C=Q[f],E=Q[s<=1?f+2:f===5?3:f+1];
   const ux=v[B]-v[A],uy=v[B+1]-v[A+1],uz=v[B+2]-v[A+2];
   const wx=v[E]-v[C],wy=v[E+1]-v[C+1],wz=v[E+2]-v[C+2];
   const x=uy*wz-uz*wy,y=uz*wx-ux*wz,z=ux*wy-uy*wx,len=x*x+y*y+z*z;
   if(len<1e-26)continue;
   for(let m=0;m<6;m++){
    let t=Q[m];D[m]=v[t]*x+v[t+1]*y+v[t+2]*z;
   }
   const lo=Math.max(D[0],D[1],D[2])-Math.min(D[3],D[4],D[5]);
   const hi=Math.max(D[3],D[4],D[5])-Math.min(D[0],D[1],D[2]);
   if(lo<=0||hi<=0)return 0;
   const d=Math.min(lo,hi);
   if(d*d<score*score*len){
    const inv=(lo<hi?1:-1)/Math.sqrt(len);
    const ax=rest[B]-rest[A],ay=rest[B+1]-rest[A+1],az=rest[B+2]-rest[A+2];
    const bx=rest[E]-rest[C],by=rest[E+1]-rest[C+1],bz=rest[E+2]-rest[C+2];
    const xx=ay*bz-az*by,yy=az*bx-ax*bz,zz=ax*by-ay*bx;
    for(let m=0;m<6;m++){let t=Q[m];D[m]=rest[t]*xx+rest[t+1]*yy+rest[t+2]*zz}
    let sep=Math.max(D[0],D[1],D[2])-Math.min(D[3],D[4],D[5]);
    if(inv<0)sep=Math.max(D[3],D[4],D[5])-Math.min(D[0],D[1],D[2]);
    const other=Math.abs(d*inv);
    const w=other+(sep<=0?0:.00030+other*1.1);
    if(w<score){score=w;nx=x*inv;ny=y*inv;nz=z*inv;best=other}
   }
  }
  if(best>.0050||best<.0000001)return 0;
  for(let m=0;m<6;m++){let t=Q[m];D[m]=v[t]*nx+v[t+1]*ny+v[t+2]*nz}
  const gap=.00005;
  let lo=Math.min(D[3],D[4],D[5])-gap,hi=Math.max(D[0],D[1],D[2]);
  for(let k=0;k<5;k++){
   const m=.5*(lo+hi),r=m+gap;
   const u=Math.max(0,D[0]-m)+Math.max(0,D[1]-m)+Math.max(0,D[2]-m);
   const w=Math.max(0,r-D[3])+Math.max(0,r-D[4])+Math.max(0,r-D[5]);
   if(u>w)lo=m;else hi=m;
  }
  const p=.5*(lo+hi);
  for(let m=0;m<6;m++){
   const t=Q[m],d=m<3?Math.min(0,p-D[m]):Math.max(0,p+gap-D[m]);
   
   v[t]+=nx*d*.79;v[t+1]+=ny*d*.79;v[t+2]+=nz*d*.79;
  }
  return best;
 }
 const avg=(v,g)=>{let a=0;for(let i of g)a+=v[i];return a/g.length};
// Only recalculate incidences with a changed endpoint. The vertex ring is
 // built in bind space. All collision tests use the current positions.
 const vcount=new Int32Array(rest.length+1),inc=new Int32Array(T.length);
 for(let i=0;i<T.length;i++)vcount[T[i]+1]++;
 for(let j=1;j<vcount.length;j++)vcount[j]+=vcount[j-1];
 const ptr=vcount.slice();
 for(let j=0;j<T.length;j++)inc[ptr[T[j]]++]=(j/3)|0;
 const bptr=new Int32Array(n+1),R=new Int32Array(J.length),batch=new Int32Array(n),touched=new Int32Array(n);
 for(let i=0;i<J.length;i++)bptr[J[i]+1]++;
 for(let j=1;j<=n;j++)bptr[j]+=bptr[j-1];
 const cursor=bptr.slice();
 for(let i=0;i<n;i++)for(let k=link[i];k<link[i+1];k++)R[cursor[J[k]]++]=i;
 let count=0,tick=0;
 function test(v,i,j){
  const x=6*i,y=6*j;
  if(bb[x]>bb[y+3]||bb[x+3]<bb[y]||bb[x+1]>bb[y+4]||bb[x+4]<bb[y+1]||bb[x+2]>bb[y+5]||bb[x+5]<bb[y+2])return;
  if(apart(v,i,j,0)||apart(v,j,i,0))return;
  work[count++]=i;work[count++]=j;
 }
 return (v,h,reset)=>{
  if(avg(v,hip)-avg(v,leg)<.02)return 0;
  for(let i=0;i<n;i++)bounds(v,i);
  count=0;
  let max=0;
  for(let i=0;i<n;i++){
   const x=6*i,end=link[i+1],b0=bb[x],b1=bb[x+1],b2=bb[x+2],b3=bb[x+3],b4=bb[x+4],b5=bb[x+5];
   for(let k=link[i];k<end;k++){
    const j=J[k],y=j*6;
    if(b0>bb[y+3]||b3<bb[y]||b1>bb[y+4]||b4<bb[y+1]||b2>bb[y+5]||b5<bb[y+2])continue;
    if(apart(v,i,j,0)||apart(v,j,i,0))continue;
    work[count++]=i;work[count++]=j;
   }
  }
  for(round=0;round<22&&count;round++){
   let tail=0;
   ++tick;
   for(let k=0;k<count;k+=2){
    const gap=project(v,work[k],work[k+1]);
    if(!gap)continue;
    if(gap>max)max=gap;
    for(let l=0;l<6;l++){
     const id=Q[l];
     for(let q=vcount[id];q<vcount[id+1];q++){
      const i=inc[q];
      if(touched[i]!==tick){batch[tail++]=i;touched[i]=tick}
     }
    }
   }
   for(let k=0;k<tail;k++)bounds(v,batch[k]);
   count=0;
   for(let b=0;b<tail;b++){
    const i=batch[b];
    for(let k=link[i];k<link[i+1];k++)test(v,i,J[k]);
    for(let k=bptr[i];k<bptr[i+1];k++)if(touched[R[k]]!==tick)test(v,R[k],i);
   }
  }
  return 1000*max;
 }
}
