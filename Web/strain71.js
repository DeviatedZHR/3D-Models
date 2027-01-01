// Thin rolled hem and double-sided cloth share small material clusters.
// Bound extension of the neutral sheet first, then recover the local thickness.
function makeHemStrain71(parts,rest,tri){
 const [,start,stop]=parts.find(a=>a[0].startsWith('B1 /'));
 const smooth=x=>(x=x>1?1:x>0?x:0,x*x*(3-2*x));
 const cand=[],p=new Int32Array(stop);
 for(let i=start;i<stop;i++)if(rest[i*3+2]<1.050){cand.push(i);p[i]=i}
 const find=i=>{while(p[i]!==i){p[i]=p[p[i]];i=p[i]}return i};
 // In this mesh the rim offset is about 2 mm. Form clusters in the bind pose only.
 const bucket=new Map(),spacing=.0028;
 for(const i of cand){
  const a=i*3,x=rest[a],y=rest[a+1],z=rest[a+2],r=Math.floor(x/spacing)+Math.floor(y/spacing)*256+Math.floor(z/spacing)*65536;
  for(let j=-1;j<=1;j++)for(let k=-1;k<=1;k++)for(let f=-1;f<=1;f++){
   const item=bucket.get(r+j+256*k+65536*f);
   if(item)for(const v of item)if((rest[v*3]-x)**2+(rest[v*3+1]-y)**2+(rest[v*3+2]-z)**2<spacing*spacing)p[find(i)]=find(v)
  }
  if(!bucket.has(r))bucket.set(r,[]);
  bucket.get(r).push(i)
 }
 const id=new Int32Array(stop).fill(-1),groups=[],reg=new Map();
 for(const i of cand){
  const r=find(i);
  if(!reg.has(r)){reg.set(r,groups.length);groups.push([])}
  id[i]=reg.get(r);groups[id[i]].push(i*3)
 }
 const N=groups.length,n=3*N,mob=new Float32Array(n),q=new Float64Array(n),b=q.slice(),src=q.slice(),adj=groups.map(()=>[]);
 const links=[],pairs=new Set();
 function center(v,target){
  for(let s=0;s<N;s++){
   const group=groups[s],len=group.length;let x=0,y=0,z=0;
   for(let t=0;t<len;t++){let i=group[t];x+=v[i];y+=v[i+1];z+=v[i+2]}
   target[3*s]=x/len;target[3*s+1]=y/len;target[3*s+2]=z/len
  }
 }
 center(rest,b);
 for(let i=0;i<n;i+=3)mob[i]=smooth((.982-b[i+2])/.104);
 function edge(A,B){
  const l=id[A],r=id[B];if(l===undefined||r===undefined||l<0||r<0||l===r)return;
  const key=Math.min(l,r)*N+Math.max(l,r);
  if(pairs.has(key))return;pairs.add(key);
  const i=l*3,j=r*3;
  adj[l].push(j);adj[r].push(i);
  const L=Math.hypot(b[i]-b[j],b[i+1]-b[j+1],b[i+2]-b[j+2]);
  const den=mob[i]+mob[j];
  if(L<.0025||den<.001)return;
  links.push(i,j,(1.088*L+.00008)**2,.976*mob[i]/Math.max(1,den),.976*mob[j]/Math.max(1,den));
 }
 for(let i=0;i<tri.length;i+=3)if(tri[i]<stop){edge(tri[i],tri[i+1]);edge(tri[i+1],tri[i+2]);edge(tri[i+2],tri[i])}
 // The tangent pair with the largest bind-space cross product gives an orthonormal, corotating frame for the folded rim.
 const bars=Float64Array.from(links),patch=[];
 function frame(v,i,j,k){
  let a=v[j]-v[i],b=v[j+1]-v[i+1],c=v[j+2]-v[i+2];
  let u=v[k]-v[i],w=v[k+1]-v[i+1],t=v[k+2]-v[i+2];
  let x=b*t-c*w,y=c*u-a*t,z=a*w-b*u;
  let m=Math.sqrt(x*x+y*y+z*z),l=Math.sqrt(a*a+b*b+c*c);if(m<1e-11||l<1e-8)return null;
  x/=m;y/=m;z/=m;a/=l;b/=l;c/=l;
  return [a,b,c,y*c-z*b,z*a-x*c,x*b-y*a,x,y,z,m]
 }
 for(let s=0;s<N;s++){
  const i=s*3,ls=groups[s];if(mob[i]===0)continue;
  let j=0,k=0,e=null;
  if(ls.length>1)for(const x of adj[s])for(const y of adj[s])if(y>x){
   const candidate=frame(b,i,x,y);
   if(candidate&&(!e||candidate[9]>e[9])){j=x;k=y;e=candidate}
  }
  const d=[];
  for(const a of ls){
   const x=rest[a]-b[i],y=rest[a+1]-b[i+1],z=rest[a+2]-b[i+2];
   const dot=t=>e?x*e[t]+y*e[t+1]+z*e[t+2]:0;
   d.push(a,dot(0),dot(3),dot(6))
  }
  patch.push([i,j,k,d])
 }
 return function(pos,h,reset){
  center(pos,q);src.set(q);
  // Alternating traversal avoids persistent bias on the hem. Never resist compression.
  for(let pass=0;pass<20;pass++){
   let residual=0;
   for(let f=0;f<bars.length;f+=5){
    const a=(pass&1)?bars.length-f-5:f,i=bars[a],j=bars[a+1],x=q[j]-q[i],y=q[j+1]-q[i+1],z=q[j+2]-q[i+2],d=x*x+y*y+z*z;
    if(d<=bars[a+2])continue;
    const c=1-Math.sqrt(bars[a+2]/d),u=c*bars[a+3],w=c*bars[a+4];
    residual=Math.max(residual,d*(u*u+w*w));
    q[i]+=x*u;q[i+1]+=y*u;q[i+2]+=z*u;q[j]-=x*w;q[j+1]-=y*w;q[j+2]-=z*w;
   }
   if(residual<1e-10)break;
  }
  let peak=0;
  for(let s=0;s<patch.length;s++){
   const [i,j,k,ls]=patch[s];
   const dx=q[i]-src[i],dy=q[i+1]-src[i+1],dz=q[i+2]-src[i+2],dr=dx*dx+dy*dy+dz*dz;
   const e=j!==k?frame(q,i,j,k):null;
   for(let m=0;m<ls.length;m+=4){
    const a=ls[m],u=ls[m+1],v=ls[m+2],w=ls[m+3];
    let x=dx,y=dy,z=dz;
    if(e){
     const X=src[i]+u*e[0]+v*e[3]+w*e[6]-pos[a],Y=src[i+1]+u*e[1]+v*e[4]+w*e[7]-pos[a+1],Z=src[i+2]+u*e[2]+v*e[5]+w*e[8]-pos[a+2];
     const weight=mob[i]*smooth((X*X+Y*Y+Z*Z+dr*.08-3e-6)/.000020);
     x+=X*weight;y+=Y*weight;z+=Z*weight
    }
    pos[a]+=x;pos[a+1]+=y;pos[a+2]+=z;
    peak=Math.max(peak,x*x+y*y+z*z)
   }
  }
  return 1000*Math.sqrt(peak)
 }
}

// Lower outer panels. Resist only excessive elongation and protect upper-body welds.
function makeOuterStrain71(parts,rest,tri){
 const mass=new Float32Array(rest.length/3),S=x=>(x=x<0?0:x>1?1:x,x*x*(3-2*x));
 for(const [name,a,b] of parts)if(/ \/ (0940|Cascade|Middle|Turn)/.test(name)){
  for(let i=a;i<b;i++)mass[i]=S((1.204-rest[i*3+2])/.092)
 }
 const seen=new Set(),links=[];
 function link(i,j){
  if(mass[i]===0&&mass[j]===0)return;
  const code=Math.min(i,j)*mass.length+Math.max(i,j);
  if(seen.has(code))return;seen.add(code);
  const a=3*i,b=3*j,L=Math.hypot(rest[a]-rest[b],rest[a+1]-rest[b+1],rest[a+2]-rest[b+2]);
  if(L<.00038)return;
  const inv=.87/Math.max(1,mass[i]+mass[j]);
  links.push(a,b,(1.069*L+.000074)**2,inv*mass[i],inv*mass[j]);
 }
 for(let i=0;i<tri.length;i+=3){
  const a=tri[i],b=tri[i+1],c=tri[i+2];
  if(!(mass[a]||mass[b]||mass[c]))continue;
  link(a,b);link(b,c);link(c,a)
 }
 const bars=Float64Array.from(links),order=new Int32Array(links.length/5);
 return function(v){
  let max=0,count=0;
  // Restrict high-frequency iterations to the strained region.
  for(let it=0;it<19;it++){
   const all=it===0||it===3||it===6||it===10||it===14;
   const n=all?bars.length/5:count;
   if(all)count=0;
   let peak=0;
   for(let j=0;j<n;j++){
    const k=it%2?n-j-1:j,t=all?5*k:order[k],a=bars[t]|0,b=bars[t+1]|0;
    const x=v[b]-v[a],y=v[b+1]-v[a+1],z=v[b+2]-v[a+2],d=x*x+y*y+z*z;
    const lim=bars[t+2];
    if(all&&d>lim*.971)order[count++]=t;
    if(d<=lim)continue;
    const p=1-Math.sqrt(lim/d),u=p*bars[t+3],w=p*bars[t+4];
    v[a]+=x*u;v[a+1]+=y*u;v[a+2]+=z*u;v[b]-=x*w;v[b+1]-=y*w;v[b+2]-=z*w;
    peak=Math.max(peak,d*p*p)
   }
   max=Math.max(max,peak);
   if(all&&peak<1e-10)break;
  }
  return 1000*Math.sqrt(max)
 }
}
function makeStrain71(parts,rest,tri){
 const hem=makeHemStrain71(parts,rest,tri),outer=makeOuterStrain71(parts,rest,tri);
 return (v,h,reset)=>Math.max(hem(v,h,reset),outer(v))
}
