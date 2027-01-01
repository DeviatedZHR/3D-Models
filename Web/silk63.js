/* V65 / fixed-root silk. SI units. Input is the fitted pose, without secondary motion.
   An implicit two-mass spring per ribbon responds to the accelerating clasp and wind.
   A moving contact frame separates overlapping ribbons and the hip chain. */
function makeSilk63(parts,rest,tri){
 const ids={};for(const [name,i,j] of parts){if(name.startsWith('K2 / '))ids[name.split(' / ')[1].split('.')[0]]=[i*3,j*3]}
 const clip=(x,l,h)=>Math.max(l,Math.min(h,x)),smooth=v=>(v=clip(v,0,1),v*v*(3-2*v));
 const vec=()=>[0,0,0],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>{let m=Math.sqrt(dot(a,a))||1;return a.map(v=>v/m)};
 function indices(keys,filter){
  const out=[];for(const key of keys){let [i,j]=ids[key];for(;i<j;i+=3)if(filter(rest[i],rest[i+1],rest[i+2]))out.push(i)}return new Int32Array(out)
 }
 function center(x,list){
  let a=0,b=0,c=0;for(let h=0;h<list.length;h++){const i=list[h];a+=x[i];b+=x[i+1];c+=x[i+2]}
  return [a/list.length,b/list.length,c/list.length]
 }
 // Three small patches lie on the non-free portion of the silk under the clasp.
 const a=indices(['0948'],(x,y,z)=>z>1.303),b=indices(['0949'],(x,y,z)=>z>1.303&&x<-.022);
 const c=indices(['0948','0949'],(x,y,z)=>z<1.286&&z>1.268);
 if(!a.length||!b.length||!c.length)throw Error('Silk root patch mismatch');
 function frame(x){
  let A=center(x,a),B=center(x,b),C=center(x,c);
  let l=unit(sub(A,B)),d=unit(cross(l,sub(A,C))),u=unit(cross(d,l));
  return [l,d,u,A]
 }
 const F=frame(rest);
 // Rotate the neutral world basis by the rigid change of clasp frame.
 function transport(A,k){
  const r=[];for(let j=0;j<3;j++)r[j]=F[0][k]*A[0][j]+F[1][k]*A[1][j]+F[2][k]*A[2][j];return r
 }
 const node=()=>({d:vec(),v:vec()});
 function strip(key,start,end,freq,gain){
  let [lo,hi]=ids[key],n=(hi-lo)/3;
  let m=new Float32Array(n),t=new Float32Array(n),bend=new Float32Array(n);
  for(let i=0;i<n;i++){
   let q=clip((start-rest[lo+3*i+2])/(start-end),0,1);
   m[i]=2*q*q*(1-q);t[i]=q*q*q;bend[i]=smooth(q)*(.5+.5*q)
  }
  return {lo,hi,n,m,t,bend,mid:node(),tip:node(),freq,gain,lift:0}
 }
 const silk=[strip('0950',1.246,1.103,15.2,.62),strip('0948',1.263,1.177,19.4,1),strip('0949',1.263,1.156,17.5,1)];
 const inner=indices(['0950'],(x,y,z)=>x>-.018&&z<1.266);
 const chain=indices(['0953'],(x,y,z)=>x>-.118&&z>1.115&&y<-.076);
 // Edge midpoints fill the wider gaps in the lining's collision samples.
 // Topology is fixed. Reconstruct each patch from the current folded surface.
 function supports(key,vertices,test){
  const [lo,hi]=ids[key],pairs=[],seen=new Set();
  if(tri)for(let t=0;t<tri.length;t+=3){
   if(3*tri[t]<lo||3*tri[t]>=hi)continue;
   for(let e=0;e<3;e++){
    let j=3*tri[t+e],k=3*tri[t+(e+1)%3];if(j>k){let o=j;j=k;k=o}
    let id=j*rest.length+k;if(seen.has(id))continue;seen.add(id);
    const cx=(rest[j]+rest[k])*.5,cy=(rest[j+1]+rest[k+1])*.5,cz=(rest[j+2]+rest[k+2])*.5;
    if(!test(cx,cy,cz))continue;
    const dx=rest[j]-rest[k],dy=rest[j+1]-rest[k+1],dz=rest[j+2]-rest[k+2];
    if(dx*dx+dy*dy+dz*dz>.000049)pairs.push(j,k)
   }
  }
  const edges=new Int32Array(pairs),pos=new Float32Array(3*(vertices.length+pairs.length/2));
  return function(x){
   let k=0;for(let w=0;w<vertices.length;w++,k+=3){const j=vertices[w];pos[k]=x[j];pos[k+1]=x[j+1];pos[k+2]=x[j+2]}
   for(let w=0;w<edges.length;w+=2,k+=3){
    const i=edges[w],j=edges[w+1];pos[k]=.5*(x[i]+x[j]);pos[k+1]=.5*(x[i+1]+x[j+1]);pos[k+2]=.5*(x[i+2]+x[j+2])
   }
   return pos
  }
 }
 const silkBack=supports('0950',inner,(x,y,z)=>x>-.018&&z<1.266&&z>1.123);
 const chainBack=supports('0953',chain,(x,y,z)=>x>-.118&&z>1.115&&y<-.076);
 const past=vec(),speed=vec(),force=vec(),spinForce=vec();
 let initialized=false;
 function advance(n,g,h,k,reset){
  for(let j=0;j<3;j++){
   if(reset){n.v[j]=n.d[j]=0;continue}
   const w=g.freq*(k<1?1.32:1),f=force[j]*g.gain*k;
   let limit=k*[.009,.011,.0024][j]*g.gain;
   const e=Math.max(0,(Math.abs(n.d[j])/limit-.64)/.36);
   // Mild progressive tension preserves a free low-force response.
   const kv=w*w*(1+.85*e*e);
   n.v[j]=(n.v[j]+h*(f-kv*n.d[j]))/(1+h*(1.18+e*.81)*w+h*h*kv);
   n.d[j]=clip(n.d[j]+h*n.v[j],j===1?-.00036*k:-limit,limit);
   if(Math.abs(n.d[j])>=limit&&n.d[j]*n.v[j]>0)n.v[j]=0;
  }
 }
 function step(x,dt,wind,reset){
  reset=!!reset||!initialized||dt>.12;initialized=true;
  const h=clip(dt,1/240,1/24),A=frame(x),l=transport(A,0),d=transport(A,1).map(q=>-q),u=transport(A,2),driver=vec();
  for(let j=0;j<3;j++){
   const raw=reset?0:(A[3][j]-past[j])/h,v=reset?0:speed[j]+(raw-speed[j])*(1-Math.exp(-21*h));
   const acc=reset?0:clip((v-speed[j])/h,-10,10);past[j]=A[3][j];speed[j]=v;
   driver[j]=(wind?wind[j]:0)-.49*acc-.35*v
  }
  rotatingFrame65(spinForce,wind,A[3][0],A[3][1],speed[0],speed[1]);
  for(let j=0;j<2;j++)driver[j]+=.49*spinForce[j];
  force[0]=dot(l,driver)*.68;force[1]=dot(d,driver)*.67;force[2]=dot(u,driver)*.23;
  let contacts=0,maxMM=0;
  for(let index=0;index<3;index++){
   const g=silk[index],m=g.mid.d,t=g.tip.d;
   advance(g.mid,g,h,.5,reset);advance(g.tip,g,h,1,reset);
   let lift=0,cloud=index===1?silkBack(x):index===2?chainBack(x):null;
   for(let i=0;i<g.n;i++){
    const id=g.lo+3*i;const a=g.m[i],b=g.t[i],w=g.bend[i];if(w<1e-6)continue;
    let dx=a*m[0]+b*t[0],dy=a*m[1]+b*t[1],dz=a*m[2]+b*t[2];
    let X=x[id]+dx*l[0]+dy*d[0]+dz*u[0],Y=x[id+1]+dx*l[1]+dy*d[1]+dz*u[1],Z=x[id+2]+dx*l[2]+dy*d[2]+dz*u[2];
    // Directional contact support, refitted to current underlayer vertices.
    if(index>0&&w>.13){
     for(let j=0;j<cloud.length;j+=3){
      const r=cloud[j]-X;if(r>.025||r<-.025)continue;
      const s=cloud[j+1]-Y,q=cloud[j+2]-Z,dep=r*d[0]+s*d[1]+q*d[2];
      if(dep<-.0024||dep>.024)continue;
      const rad=r*r+s*s+q*q-dep*dep;
      if(rad>.000144)continue;
      let v=(dep+.0024-46*rad)/w;if(v>lift)lift=v
     }
    }
   }
   if(lift>0)contacts++;
   g.lift=clip(Math.max(lift,reset?0:g.lift+(lift-g.lift)*(1-Math.exp(-h*13))),0,.024);
   for(let i=0;i<g.n;i++){
    const id=g.lo+3*i;const a=g.m[i],b=g.t[i],w=g.bend[i];if(w<1e-6)continue;
    let dx=a*m[0]+b*t[0],dy=a*m[1]+b*t[1]+w*g.lift,dz=a*m[2]+b*t[2];
    x[id]+=dx*l[0]+dy*d[0]+dz*u[0];x[id+1]+=dx*l[1]+dy*d[1]+dz*u[1];x[id+2]+=dx*l[2]+dy*d[2]+dz*u[2];
    maxMM=Math.max(maxMM,dx*dx+dy*dy+dz*dz)
   }
  }
  return {contacts,maxMM:Math.sqrt(maxMM)*1000}
 }
 return {step}
}
