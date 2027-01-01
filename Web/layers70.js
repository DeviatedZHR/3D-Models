// Three-dimensional moving frames shared by adjacent layers. Translation and
// rigid rotation cost no energy. A smooth blend does not fuse different panels.
function makeLayers70(parts,rest,tri){
 const data=[];
 for(const [name,a,b] of parts){
  const k=name.split(' / ').pop().split('.')[0];
  const g=name.startsWith('B1 /')?1:k==='0940'?2:['Cascade','Middle','Turn'].includes(k)?3:name.startsWith('S1 /')?4:name.startsWith('V53.13')?5:k==='0973'?6:k==='0953'?7:0;
  if(!g)continue;
  for(let i=a*3;i<b*3;i+=3){
    const z=rest[i+2];if(z>=1.245)continue;
    let u=Math.max(0,Math.min(1,(1.245-z)/.110));
    data.push(i,u*u*(3-2*u),g)
  }
 }
 const stop=0,K=0;
 const S=x=>(x=Math.min(1,Math.max(0,x)),x*x*(3-2*x));
 const ids=(a,b,cond)=>{let l=[];for(let i=3*a;i<b*3;i+=3)if(cond(rest[i],rest[i+1],rest[i+2]))l.push(i);return l};
 const avg=(v,g,k)=>{let s=0;for(let j of g)s+=v[j+k];return s/g.length};
 const body=z=>ids(71186,80833,(x,y,h)=>Math.abs(x)<.125&&Math.abs(z-h)<.026);

 // Build a local pressure field around each arm. Hands, bones and skin are read only.
// The sleeve takes up the first part of the gap. The outer panels yield the rest.
 const ctrl=[.795,.858,.923,.982,1.045,1.104,1.167,1.226,1.282].map(z=>body(z));
 const pt=(v,g)=>[avg(v,g,0),avg(v,g,1),avg(v,g,2)];
 const lerp=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t);
 const empty=()=>true;
 const sides=[1,-1].map((sign,side)=>{
  const arm=(z,span=.019)=>ids(71186,80833,(x,y,h)=>x*sign>.174&&Math.abs(h-z)<span);
  const rings=[1.215,1.15,1.078,1.014,.966,.906,.855,.795].map(z=>arm(z));
  if(rings.some(g=>!g.length))throw Error('arm levels '+rings.map(g=>g.length));
  const sleeve=[];
  for(let k of (side?['0939','0936','0942','0956']:['0938','0935','0941','0955'])){
   const [,l,r]=parts.find(a=>a[0].startsWith('K2 / '+k));for(let i=3*l;i<3*r;i+=3){
    const w=S((1.243-rest[i+2])/.062);if(w>0)sleeve.push(i,w,k==='0941'||k==='0942'?1:0)
   }
  }
  return {sign,rings,sleeve:new Float64Array(sleeve)}
 });
 const outer=[],mobs=[];
 for(let it=stop;it<data.length;it+=3+2*K){
  const j=data[it],g=data[it+2];
  if(g===6||g===5)continue;
  if(data[it+1]>0){outer.push(j);mobs.push(S((1.205-rest[j+2])/.104))}
 }
 const compress=(u,w)=>u<=-w?0:u<w?(u+w)*(u+w)/4/w:u;
 function load(v){
  const C=ctrl.map(a=>pt(v,a));let peak=0;
  for(const {sign,rings,sleeve} of sides){
   const pts=rings.map(a=>pt(v,a)),M=new Float64Array(pts.length*9);
   let count=0;
   for(let i=0;i<pts.length;i++){
    const [x,y,z]=pts[i];let nx=0,ny=0,nz=0,r=100;
    for(let t=1;t<C.length;t++){
     const [a,b,c]=C[t-1],X=C[t][0]-a,Y=C[t][1]-b,Z=C[t][2]-c;
     const u=Math.min(1,Math.max(0,((x-a)*X+(y-b)*Y+(z-c)*Z)/(X*X+Y*Y+Z*Z+.000001)));
     const dx=x-a-X*u,dy=y-b-Y*u,dz=z-c-Z*u,d=dx*dx+dy*dy+dz*dz;
     if(d<r){r=d;nx=dx;ny=dy;nz=dz}
    }
    if(r>.38*.38)continue;
    r=Math.max(.001,Math.sqrt(r));nx/=r;ny/=r;nz/=r;
    const wide=[.047,.047,.042,.038,.035,.034,.033,.031][i];
    const j=count++*9;
    M[j]=x;M[j+1]=y;M[j+2]=z;M[j+3]=nx;M[j+4]=ny;M[j+5]=nz;M[j+6]=wide;
    M[j+7]=[.052,.054,.052,.042,.041,.037,.036,.031][i];
    M[j+8]=S((.308-r)/.085)
   }
   for(let type=0;type<2;type++){
    const moving=type===0,ls=moving?sleeve:outer;
    for(let n=0;n<ls.length;n+=moving?3:1){
     const k=ls[n],x=v[k],y=v[k+1],z=v[k+2];
     let gain=0,dx=0,dy=0,dz=0,ws=0;
     for(let j=0;j<count*9;j+=9){
      const a=x-M[j],b=y-M[j+1],c=z-M[j+2],d=a*a+b*b+c*c;
      if(d>.037)continue;
      const u=M[j+3],w=M[j+4],t=M[j+5],p=u*a+w*b+t*c;
      const l=d-p*p;
      let pressure=moving?compress(-M[j+6]-p-3.9*l,.013)*M[j+8]:compress(M[j+7]+p-2.4*l,.042)*S((.037-d)/.033);
      if(pressure<1e-7)continue;
      const f=pressure*pressure;
      gain=Math.max(gain,pressure);ws+=f;dx+=f*u;dy+=f*w;dz+=f*t
     }
     if(!ws)continue;
     const depth=moving?Math.min(.039,gain)*ls[n+1]:-(.034*(1-Math.exp(-gain*22)))*mobs[n];
     v[k]+=depth*dx/ws;v[k+1]+=depth*dy/ws;v[k+2]+=depth*dz/ws;
     peak=Math.max(peak,Math.abs(depth))
    }
   }
  }
  return peak
 }
// A sliding waistband approximates the arclength between moving ribs and pelvis.
// Integrate the tangent field on a 5 mm lattice, blend back into fitted chest.
 const bind=(z)=>ids(71186,80833,(x,y,h)=>Math.abs(x)<.12&&Math.abs(h-z)<.027);
 const rib=bind(1.18),ch=bind(1.285),bb=bind(1.024);
 const ribR=pt(rest,rib),cR=pt(rest,ch),bbR=pt(rest,bb);
 const cols=Float64Array.from({length:450},()=>0);
 const angle=(a,b)=>Math.atan2(a[1]-b[1],b[2]-a[2]);
 const colX=ids(71186,80833,(x,y,h)=>x>.044&&x<.124&&h>1.11&&h<1.26),colY=ids(71186,80833,(x,y,h)=>x<-.044&&x>-.124&&h>1.11&&h<1.26);
 const yaw=v=>Math.atan2(avg(v,colX,1)-avg(v,colY,1),avg(v,colX,0)-avg(v,colY,0));
 const yaw0=yaw(rest);
 function drape(v){
   const A=pt(v,bb),B=pt(v,ch),R=pt(v,rib);
   const flex=Math.min(1.66,angle(A,B)-angle(bbR,cR)),gain=S((flex-.47)/.54);
   if(gain<1e-4)return 0;
   const ax=yaw(v)-yaw0,co=Math.cos(ax),si=Math.sin(ax);
   const X=R[0]-ribR[0]*co+ribR[1]*Math.cos(flex)*si;
   const Y=R[1]-ribR[0]*si-ribR[1]*Math.cos(flex)*co;
   const Z=R[2]-ribR[1]*Math.sin(flex);
   let sy=0,sz=0;
   for(let j=0;j<111;j++){
    const h=ribR[2]-.005*j,t=Math.min(1,Math.max(0,(1.135-h)/.346));
    let p=flex*(1-.99*t),u=Math.sin(p),w=Math.cos(p);
    cols[4*j]=sy;cols[4*j+1]=sz;cols[4*j+2]=u;cols[4*j+3]=w;
    const L=.005*(1-.064*flex/.346*(h<1.135&&h>.789?1:0));
    sy+=u*L;sz-=w*L
   }
   let peak=0;
   for(let t=stop;t<data.length;t+=3+K*2){
    const k=data[t]|0,g=data[t+2],x=rest[k],y=rest[k+1],z=rest[k+2];
    if(z>=1.243||g===6||g===5)continue;
    const l=Math.max(0,(ribR[2]-z)*200),i=(l|0)*4,d=l-(l|0);
    let u=cols[i+2]*(1-d)+d*cols[i+6],w=cols[i+3]*(1-d)+d*cols[i+7];
    let sy=cols[i]*(1-d)+d*cols[i+4]+w*y-u*Math.max(0,z-ribR[2]);
    let sz=cols[i+1]*(1-d)+d*cols[i+5]+u*y+w*Math.max(0,z-ribR[2]);
    let a=gain*S((1.243-z)/.145)*.978;
    const dx=(X+x*co-sy*si-v[k])*a,dy=(Y+x*si+sy*co-v[k+1])*a,dz=(Z+sz-v[k+2])*a;
    v[k]+=dx;v[k+1]+=dy;v[k+2]+=dz;peak=Math.max(peak,dx*dx+dy*dy+dz*dz)
   }
   return Math.sqrt(peak)
 }
// Unilateral strain limiting on the physical mesh. Respect seam welds, and allow
// shortening: a folded edge must not excite its neighbours like a rigid strut.
 const groups=new Uint8Array(rest.length/3);
 const mobility=new Float32Array(groups.length),edge=[],em=new Set();
 for(let t=stop;t<data.length;t+=3+2*K){
  const i=data[t]/3,k=data[t+2];if(k===5||k===6||k===7||k===4)continue;
  groups[i]=k;mobility[i]=data[t+1]
 }
 for(let k=0;k<tri.length;k+=3){
  if(!groups[tri[k]])continue;
  for(let h=0;h<3;h++){
   const a=tri[k+h],b=tri[k+(h+1)%3],l=Math.min(a,b),r=Math.max(a,b);
   if(!groups[b]||!groups[a]||!mobility[a]&&!mobility[b])continue;
   const code=l*groups.length+r;if(em.has(code))continue;em.add(code);
   const i=l*3,j=r*3;
   const x=rest[j]-rest[i],y=rest[j+1]-rest[i+1],z=rest[j+2]-rest[i+2],len=Math.sqrt(x*x+y*y+z*z);
   if(len<.00035)continue;
   const limit=len*(groups[l]===1?1.159:1.037)+.000084;
   const mass=mobility[l]+mobility[r];
   edge.push(i,j,limit*limit,.92*mobility[l]/mass,.92*mobility[r]/mass)
  }
 }
 const E=Float32Array.from(edge);
 function limit(v){
  let peak=0;
  for(let pass=0;pass<7;pass++){
   for(let a=0;a<E.length;a+=5){
    const t=pass%2?E.length-a-5:a;
    const i=E[t],j=E[t+1],x=v[j]-v[i],y=v[j+1]-v[i+1],z=v[j+2]-v[i+2];
    const d=x*x+y*y+z*z;
    if(d<=E[t+2])continue;
    const g=1-Math.sqrt(E[t+2]/d),u=g*E[t+3],w=g*E[t+4];
    v[i]+=x*u;v[i+1]+=y*u;v[i+2]+=z*u;v[j]-=x*w;v[j+1]-=y*w;v[j+2]-=z*w;
    peak=Math.max(peak,g*g*d)
   }
  }
  return Math.sqrt(peak)
 }
 // Expand the inner fabric surface over the live limb. The instantaneous
 // centreline follows the elbow and the wrist separately. Leave the split cuff free.
 const sticks=sides.map(({sign},j)=>{
  const group=[];
  const nodes=[1.247,1.198,1.151,1.108,1.071,1.031,.984,.94].map((z,i)=>ids(71186,80833,(x,y,h)=>x*sign>(i<2?.122:.154)&&Math.abs(h-z)<.019));
  const [,a,b]=parts.find(([name])=>name.startsWith(j?'K2 / 0939':'K2 / 0938'));
  for(let i=3*a;i<b*3;i+=3){
    const z=rest[i+2],u=S((1.24-z)/.062);
    if(u>0)group.push(i,u)
  }
  return {group,nodes}
 });
 function elbow(v){
  const radii=[.041,.042,.039,.039,.038,.033,.028,.027];
  for(const {nodes,group} of sticks){
   const p=nodes.map(g=>pt(v,g));
   for(let t=0;t<group.length;t+=2){
    let i=group[t],dx=0,dy=0,dz=0,rc=0,d=2;
    for(let m=1;m<p.length;m++){
     const a=p[m-1],b=p[m],x=v[i]-a[0],y=v[i+1]-a[1],z=v[i+2]-a[2];
     const u=b[0]-a[0],w=b[1]-a[1],s=b[2]-a[2],l=Math.min(1,Math.max(0,(u*x+w*y+s*z)/(u*u+w*w+s*s+.0000001)));
     let X=x-l*u,Y=y-l*w,Z=z-l*s,f=X*X+Y*Y+Z*Z;
     if(f<d){dx=X;dy=Y;dz=Z;rc=radii[m-1]+l*(radii[m]-radii[m-1]);d=f}
    }
    const len=Math.sqrt(d+.0000001);
    if(len>=rc+.008)continue;
    const w=group[t+1]*Math.min(.029,compress(rc-len,.008))/len;
    v[i]+=dx*w;v[i+1]+=dy*w;v[i+2]+=dz*w
   }
  }
 }
 const scapula70=makeBack70(parts,rest,tri);
 return function(v,h,reset){
  let peak=drape(v);
  
  peak=Math.max(peak,load(v),limit(v)); elbow(v);scapula70(v,h,reset);
  return 1000*peak
 }
}
// Contact across the scapulae. Construct the outward axis from two material
// tangents on the fitted inner dress, independent of world axes or animation time.
function makeBack70(parts,rest,tri){
 const white=[],blue=[],upper=[],lower=[],left=[],right=[];
 const S=x=>(x=Math.min(1,Math.max(0,x)),x*x*(3-2*x));
 const locked=new Set([165504, 165495, 164991, 164997, 165006, 165012, 165492, 165498, 165027, 165513, 169548, 165525, 165531, 165537, 165588, 165591, 166209, 166206, 165684, 165711, 165714, 165720, 165723, 167937, 167934, 165729, 167949, 165738, 171489, 171750, 171492, 171747, 171687, 171699, 171684, 171708, 171711, 171675, 171669, 171717, 171726, 171732, 171480, 171471, 171483, 171666, 171735, 171465, 171474, 171504, 171510, 171522, 171534, 171543, 171570, 171486, 171741, 171612, 171573, 171582, 171594, 165510, 165507, 165372, 164985, 165366, 165201, 165195, 165210, 165183, 165162, 165222, 165225, 165126, 164982, 165363, 165123, 165117, 165108, 165090, 165087, 165030, 164994, 165009, 165354, 165237, 165336, 165321, 165297, 165300, 165318, 165309, 165024, 165054, 167895, 167898, 167904]);
 for(const [name,a,b]of parts){
  const shell=name.startsWith('K2 / 0940');
  if(!shell&&!name.startsWith('B1 /'))continue;
  for(let i=a*3;i<b*3;i+=3){
   const x=rest[i],y=rest[i+1],z=rest[i+2];
   if(y<-.008||z<1.119||z>1.356||Math.abs(x)>.126)continue;
   if(shell){
    const w=S((z-1.136)/.06)*S((1.335-z)/.063)*S((y+.008)/.04)*S((.122-Math.abs(x))/.04);
    if(w>0&&!locked.has(i))blue.push([i,w])
   }else{
    white.push(i);
    if(y<.013||Math.abs(x)>.076)continue;
    if(z>1.266&&z<1.30)upper.push(i);
    if(z>1.17&&z<1.203)lower.push(i);
    if(z>1.19&&z<1.269&&Math.abs(x)>.044)(x<0?left:right).push(i)
   }
  }
 }
 const avg=(x,g,j)=>{let v=0;for(const i of g)v+=x[i+j];return v/g.length};
 const diff=(v,a,b)=>[0,1,2].map(k=>avg(v,a,k)-avg(v,b,k));
 const prev=new Float32Array(blue.length),press=prev.slice();
 const groups=blue.map(([i])=>white.filter(j=>(rest[i]-rest[j])**2+(rest[i+2]-rest[j+2])**2<.0048));
 const blend=blue.map(([i])=>blue.map(([j],a)=>[a,Math.max(0,1-((rest[j]-rest[i])**2+(rest[j+2]-rest[i+2])**2)/.0024)**2]).filter(x=>x[1]>0));
 return (v,dt,reset)=>{
  const [a,b,c]=diff(v,upper,lower),[x,y,z]=diff(v,right,left);
  let X=b*z-c*y,Y=c*x-a*z,Z=a*y-b*x,q=1/Math.max(1e-7,Math.sqrt(X*X+Y*Y+Z*Z));X*=q;Y*=q;Z*=q;
  let peak=0;
  for(let k=0;k<blue.length;k++){
   const i=blue[k][0];let p=0;
   for(const j of groups[k]){
    const dx=v[j]-v[i],dy=v[j+1]-v[i+1],dz=v[j+2]-v[i+2];
    const gap=X*dx+Y*dy+Z*dz,l=dx*dx+dy*dy+dz*dz-gap*gap;
    if(l<.00093)p=Math.max(p,.0027+gap-14*l)
   }
   press[k]=Math.min(.020,p)*blue[k][1]
  }
  const decay=reset?0:Math.exp(-36*dt);
  for(let k=0;k<blue.length;k++){
   let d=0;for(const [id,w] of blend[k])d=Math.max(d,w*press[id]);
   const [i,s]=blue[k],f=prev[k]=Math.max(prev[k]*decay,d*s);
   v[i]+=f*X;v[i+1]+=f*Y;v[i+2]+=f*Z;peak=Math.max(peak,f)
  }
  return peak*1000
 }
}