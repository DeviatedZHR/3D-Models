// Pose-driven clearances under the fitted white dress. Local anatomical basis
// from the CURRENT pelvis; no forces or offsets on any hand or arm.
function makeInner65(parts,rest){
 const base=[],waist=[],thigh=[[],[]],hip=[[],[]],inner=[],tuck=[];
 const smooth=(u)=>(u=Math.max(0,Math.min(1,u)),u*u*(3-2*u));
 const window=(z,a,b,c,d)=>smooth((z-a)/(b-a))*smooth((d-z)/(d-c));
 for(const [name,l,r] of parts){
  const body=name.startsWith('K2 / 0972'),layer=name.startsWith('K2 / 0973'),liner=name.startsWith('V53.13 / '),dress=name.startsWith('B1 / Dress')||name.startsWith('S1 / ');
  if(!(body||layer||liner||dress))continue;
  for(let j=3*l;j<3*r;j+=3){
   const x=rest[j],y=rest[j+1],z=rest[j+2],s=x>0?1:0;
   if(body&&Math.abs(x)<.171&&z>.53){
    if(Math.abs(z-1.007)<.019)base.push(j);
    if(z>.822&&z<.892)hip[s].push(j);
    if(z>.632&&z<.681)thigh[s].push(j);
    if(z>.99&&z<1.055)waist.push(j);
    const t=window(z,.615,.693,.798,.842)*smooth((Math.abs(x)-.035)/.056)*smooth((.024-y)/.043);
    if(t||z>.77&&z<1.16)inner.push([j,x,y,t,s]);
   }
   if(layer||liner){
    const g=window(z,.949,.995,1.057,1.129),h=window(z,.882,.92,.953,1.002)*smooth((y-.03)/.041);
    const back=layer?window(z,.776,.849,.915,1.037)*smooth((y+.093)/.139):0;
    if(g||h||back||liner)tuck.push([j,x,y,g,h,liner,back])
   }
  }
 }
 const mean=(v,g,k)=>{let q=0;for(let j of g)q+=v[j+k];return q/g.length};
 return (v)=>{
  const h=hip.map(g=>[mean(v,g,0),mean(v,g,1),mean(v,g,2)]),t=thigh.map(g=>[mean(v,g,0),mean(v,g,1),mean(v,g,2)]);
  const dx=h[1][0]-h[0][0],dy=h[1][1]-h[0][1],len=Math.hypot(dx,dy),co=dx/len,si=dy/len;
  const flex=[0,1].map(i=>(h[i][1]-t[i][1])*co-(h[i][0]-t[i][0])*si);
  const walk=smooth((Math.abs(flex[0]-flex[1])-.021)/.076),sit=smooth((Math.min(...flex)-.067)/.112);
  const hipLoad=smooth((Math.hypot(si,(mean(v,waist,1)-.5*(h[0][1]+h[1][1]))*4)-.038)/.113);
  const press=Math.max(walk,smooth((hipLoad+.6*walk)/.31),smooth((Math.abs(h[0][2]-h[1][2])-.001)/.006))*(1-sit);
  if(press+sit<.0001)return;
  const tx=mean(v,base,0),ty=mean(v,base,1),tz=mean(v,base,2)-1.007;
  const joint=(i,x,y)=>{
   const z=rest[i+2];
   const a=press*.8*window(z,.776,.849,.915,1.037)*smooth((y+.093)/.139);
   v[i]+=a*(tx+co*x-si*y-v[i]);
   v[i+1]+=a*(ty+si*x+co*y-v[i+1]);
   v[i+2]+=a*(tz+z-v[i+2]);
   const h=window(z,.874,.931,1.074,1.165)*press*.06;
   const u=window(z,.878,.927,.959,1.013)*smooth((y-.012)/.052)*sit*.048;
   const j=window(z,.816,.863,.907,.951)*smooth((y-.01)/.034)*smooth((.113-Math.abs(x))/.064)*press*.002;
   const X=-x*(h+u),Y=-y*(h+u)-j;
   v[i]+=co*X-si*Y;v[i+1]+=si*X+co*Y
  };
  for(const [i,x,y,f,k]of inner){
   joint(i,x,y);
   const g=walk*f*smooth((flex[k]+.018)/.071);
   const X=(x>0?-.011:.011)*g,Y=.017*g;
   v[i]+=co*X-si*Y;v[i+1]+=si*X+co*Y
  }
  for(const [i,x,y,g,h,liner,back]of tuck){
   if(liner){joint(i,x,y);continue}
   const z=rest[i+2],a=press*.8*back;
   v[i]+=a*(tx+co*x-si*y-v[i]);v[i+1]+=a*(ty+si*x+co*y-v[i+1]);v[i+2]+=a*(tz+z-v[i+2]);
   const u=g*.042*press+sit*h*.026;
   v[i]-=si*back*.001*press;v[i+1]+=co*back*.001*press;
   v[i]-=u*(co*x-si*y);v[i+1]-=u*(si*x+co*y)
  }
 }
}
// Thigh support projected in the standing frame. Only the front of the
// hanging apron can load the field. Relax into adjacent strips to avoid dents.
function makeSupport68(parts,rest){
 const legs=[],panels=[],white=[],W=55,H=47,pitch=.01;
 const grid=new Float32Array(W*H),push=new Float32Array(W*H);
 const S=t=>(t=Math.max(0,Math.min(1,t)),t*t*(3-2*t));
 for (const [k,a,b] of parts){
  if(k.startsWith('K2 / 0972'))for(let j=3*a;j<3*b;j+=3){
   const x=rest[j],z=rest[j+2];
   if(Math.abs(x)<.18&&z>.57&&z<.909)legs.push(j)
  }
  if(!/^(?:B1 |S1 |K2 \/ (?:0940|Cascade|Middle|Turn|0953))/.test(k))continue;
  for(let j=3*a;j<3*b;j+=3){
   const w=S((.989-rest[j+2])/.112)*S((-.015-rest[j+1])/.078);
   if(w>0){panels.push(j,w);if(k.startsWith('B1 ')&&w>.39)white.push(j)}
  }
 }
 const sample=(g,x,z)=>{
  const a=Math.floor(x),b=Math.floor(z),i=b*W+a,u=x-a,v=z-b;
  if(a<0||a>=W-1||b<0||b>=H-1)return 0;
  return (1-v)*((1-u)*g[i]+u*g[i+1])+v*((1-u)*g[i+W]+u*g[i+W+1])
 };
 function paint(g,x,y,z,R,c){
  for(let b=Math.max(0,Math.ceil(z-R));b<=Math.min(H-1,z+R);b++){
   const q=y-c*(b-z)**2;if(q<=0)continue;
   for(let a=Math.max(0,Math.ceil(x-R));a<=Math.min(W-1,x+R);a++){
    let n=b*W+a;
    g[n]=Math.max(g[n],q-c*(a-x)**2)
   }
  }
 }
 return (v,tilt)=>{
  let load=S(tilt/.089);
  if(load<.001)return 0;
  grid.fill(0);push.fill(0);
  for(const j of legs)paint(grid,v[j]/pitch+27,.36-v[j+1],(v[j+2]-.54)/pitch,4,.00115);
  let peak=0;
  for(const j of white){
   let x=v[j]/pitch+27,z=(v[j+2]-.54)/pitch;
   const gap=sample(grid,x,z)-.36+v[j+1]+.007;
   if(gap<.00003)continue;
   peak=Math.max(peak,gap);
   paint(push,x,Math.min(gap,.052),z,10,.00057)
  }
  if(peak)for(let k=0;k<panels.length;k+=2){
   let j=panels[k],x=v[j]/pitch+27,z=(v[j+2]-.54)/pitch;
   v[j+1]-=sample(push,x,z)*load*panels[k+1]
  }
  return peak*1000
 }
}


// Separate the freely hanging lower panels from rigid pelvis pitch.
// Measure hem tilt against gravity and legs, damp in the moving waist frame.
function makeFall68(parts,rest){
 const hip=[],knee=[],chest=[],hem=[[],[]],skirt=[],weights=[],rear=[];
 const sat=x=>Math.min(1,Math.max(0,x)),S=x=>(x=sat(x),x*x*(3-2*x));
 for(const [k,a,b] of parts){
  if(k.startsWith('K2 / 0972'))for(let j=3*a;j<b*3;j+=3){
   const z=rest[j+2];if(Math.abs(rest[j])>.144)continue;
   if(Math.abs(z-.86)<.025)hip.push(j);
   if(Math.abs(z-.57)<.025)knee.push(j);
   if(Math.abs(z-1.32)<.025)chest.push(j);
  }
  if(!/^(?:B1 |S1 |K2 \/ (?:0940|Cascade|Middle|Turn|0953))/.test(k))continue;
  for(let j=3*a;j<b*3;j+=3){
   const y=rest[j+1],z=rest[j+2];if(z>=1.039)continue;
   if(k.startsWith('B1 ')&&z<.821&&Math.abs(y)>.075)hem[y>0?1:0].push(j);
   skirt.push(j);weights.push(S((1.039-z)/.211));rear.push(S((y+.015)/.126))
  }
 }
 const avg=(v,a,h)=>{let r=0;for(let i of a)r+=v[i+h];return r/a.length};
 let smoothed=0;
 return function(v,dt,reset){
  const cy=avg(v,hip,1),cz=avg(v,hip,2),shank=cy-avg(v,knee,1);
  const lean=cy-avg(v,chest,1);
  const tilt=Math.atan2(avg(v,hem[1],2)-avg(v,hem[0],2),avg(v,hem[1],1)-avg(v,hem[0],1));
  const load=S((lean-.079)/.085)*(1-S((shank-.109)/.063));
  const target=load*Math.max(0,Math.min(.56,.96*tilt+.68*(shank-.012)));
  smoothed=reset?target:smoothed+(target-smoothed)*(1-Math.exp(-23*dt));
  const angle=target*.78+smoothed*.22;
  if(angle<.00001)return 0;
  const origin=cz+.138;
  for(let n=0;n<skirt.length;n++){
   const j=skirt[n],u=weights[n],w=rear[n],t=u*angle*(1-.13*w);
   const y=v[j+1]-cy,z=v[j+2]-origin,s=Math.sin(t),c=Math.cos(t)-1;
   v[j+1]+=c*y+s*z-.155*u*load*Math.min(.14,Math.max(0,shank-.012))*(1-w);
   v[j+2]+=(c*z-s*y)*(.17+.83*w)
  }
  return angle
 }
}


// Garment contact on the animated body. No pose name, frame, or time-specific key.
// Project closing distances on a co-rotating outward frame. Tangential displacement
// remains free. A compact pressure stencil shares the correction with the panel.
function makeContact68(parts,rest,tri){
 const span={},smooth=t=>(t=Math.max(0,Math.min(1,t)),t*t*(3-2*t));
 for(const [name,l,r]of parts){
  const key=name.startsWith('B1 /')?'Dress':name.startsWith('V53.13 /')?'Liner':name.startsWith('S1 /')?'Trim':name.split(' / ')[1]?.split('.')[0];
  span[key]=[l*3,r*3];
 }
 function collect(key,cond=()=>true){
  let arr=[];for(let i=span[key][0];i<span[key][1];i+=3)if(cond(rest[i],rest[i+1],rest[i+2]))arr.push(i);
  return arr;
 }
 const mean=(x,g,k)=>{let s=0;for(let i=0;i<g.length;i++)s+=x[g[i]+k];return s/g.length};
 function frame(z){
  const a=collect('0972',(x,y,h)=>h>z-.03&&h<z+.03&&x<-.04&&x>-.15);
  const b=collect('0972',(x,y,h)=>h>z-.03&&h<z+.03&&x>.04&&x<.15);
  const c=collect('0972',(x,y,h)=>h>z+.032&&h<z+.083&&Math.abs(x)<.105);
  const d=collect('0972',(x,y,h)=>h>z-.083&&h<z-.032&&Math.abs(x)<.105);
  const axes=new Float64Array(9);
  function set(v){
   let x=mean(v,b,0)-mean(v,a,0),y=mean(v,b,1)-mean(v,a,1),z=mean(v,b,2)-mean(v,a,2),q=1/Math.sqrt(x*x+y*y+z*z+1e-12);
   x*=q;y*=q;z*=q;
   let u=mean(v,c,0)-mean(v,d,0),w=mean(v,c,1)-mean(v,d,1),r=mean(v,c,2)-mean(v,d,2);
   let X=w*z-r*y,Y=r*x-u*z,Z=u*y-w*x;{q=1/Math.sqrt(X*X+Y*Y+Z*Z+1e-12);X*=q;Y*=q;Z*=q;}
   axes[0]=x;axes[1]=y;axes[2]=z;axes[3]=X;axes[4]=Y;axes[5]=Z;
   axes[6]=y*Z-z*Y;axes[7]=z*X-x*Z;axes[8]=x*Y-y*X;
  }
  set(rest);
  const B=axes.slice();
  return {set,axes,B}
 }
 const hip=frame(.922),mid=frame(1.06),chest=frame(1.194);
 function pressure(key,interior,F,weight,margin,spread,maxStep,normal){
  const list=collect(key,(x,y,z)=>weight(x,y,z)>0);
  const neigh=[].concat(...interior.map(k=>collect(k,(x,y,z)=>Math.abs(x)<.176&&z>.768&&z<1.312)));
  const K=[],N=[],Q=[],G=[],B=F.B,A=F.axes,faces=[];
  for(const i of list){
   const x=rest[i],y=rest[i+1],z=rest[i+2];
   let [nx,ny,nz]=normal(x,y,z);
   const d=1/Math.sqrt(nx*nx+ny*ny+nz*nz+1e-12);nx*=d;ny*=d;nz*=d;
   N.push(B[0]*nx+B[1]*ny+B[2]*nz,B[3]*nx+B[4]*ny+B[5]*nz,B[6]*nx+B[7]*ny+B[8]*nz);
   G.push(weight(x,y,z));
   let tmp=[];
   for(let j of neigh){
    let dx=x-rest[j],dy=y-rest[j+1],dz=z-rest[j+2],s=dx*dx+dy*dy+dz*dz;
    if(s>.0019)continue;
    const w=nx*dx+ny*dy+nz*dz;if(w<-.003)continue;
    tmp.push([j,w,s-.62*w*w])
   }
   tmp.sort((a,b)=>a[2]-b[2]);faces.push(K.length);
   for(let k=0;k<Math.min(36,tmp.length);k++){
    const [j,w,q]=tmp[k];K.push(j);Q.push(Math.min(margin,.004+.76*w));
   }
  }
  faces.push(K.length);
  const L=Int32Array.from(list),J=Int32Array.from(K),D=Float32Array.from(Q),M=Float32Array.from(N),W=Float32Array.from(G),U=Int32Array.from(faces);
  const P=new Float32Array(L.length),R=P.slice(),Y=new Float32Array(M.length),patch=[],coef=[],start=[];
  for(let a=0;a<L.length;a++){
   const i=L[a];start.push(patch.length);
   for(let t=0;t<L.length;t++){
    const j=L[t];const dx=rest[i]-rest[j],dy=rest[i+1]-rest[j+1],dz=rest[i+2]-rest[j+2],q=(dx*dx+dy*dy+dz*dz)/(spread*spread);
    if(q<1){patch.push(t);coef.push((1-q)**2)}
   }
  }
  start.push(patch.length);
  const T=Int32Array.from(start),V=Int32Array.from(patch),Bend=Float32Array.from(coef);
  return (v,decay,load)=>{
   let max=0;
   if(load<.0001){R.fill(0);return max}
   P.fill(0);
   for(let a=0;a<L.length;a++){
    const i=L[a],b=3*a,p=M[b],q=M[b+1],s=M[b+2];
    const x=Y[b]=p*A[0]+q*A[3]+s*A[6],y=Y[b+1]=p*A[1]+q*A[4]+s*A[7],z=Y[b+2]=p*A[2]+q*A[5]+s*A[8];
    let need=0;
    for(let t=U[a];t<U[a+1];t++){
     const j=J[t],dx=v[i]-v[j],dy=v[i+1]-v[j+1],dz=v[i+2]-v[j+2],r=x*dx+y*dy+z*dz;
     const lateral=dx*dx+dy*dy+dz*dz-r*r;
     need=Math.max(need,D[t]-r-12*lateral);
    }
    if(need<=0)continue;
    need=Math.min(maxStep,need)*W[a];
    for(let t=T[a];t<T[a+1];t++)P[V[t]]=Math.max(P[V[t]],need*Bend[t]);
   }
   for(let a=0;a<L.length;a++){
    const i=L[a],b=3*a,d=R[a]=Math.max(R[a]*decay,P[a]*W[a]*load);
    v[i]+=d*Y[b];v[i+1]+=d*Y[b+1];v[i+2]+=d*Y[b+2];max=Math.max(max,d);
   }
   return max
  }
 }
 const radial=(x,y,z)=>[x,y+.021,0];
 const liner=pressure('0973',['0972','Liner'],hip,(x,y,z)=>smooth((z-.83)/.048)*smooth((.97-z)/.052)*smooth((y-.016)/.046),.0045,.051,.013,()=>[0,1,0]);
 const belt=pressure('Dress',['0972','0973','Liner'],mid,(x,y,z)=>smooth((z-.907)/.04)*smooth((1.155-z)/.06)*(1-smooth((x-.048)/.053)*smooth((.008-y)/.056)*smooth((z-.923)/.055)),.006,.057,.017,radial);
 const under=pressure('0940',['Dress','0972'],chest,(x,y,z)=>smooth((z-.93)/.082)*smooth((1.245-z)/.014)*Math.max(smooth((.034-y)/.045),smooth((z-1.131)/.036))*(1-smooth((x-.028)/.052)*smooth((-.051-y)/.044)*smooth((1.172-z)/.074)),.009,.066,.015,radial);
 const ends=collect('0950',(x,y,z)=>z<1.204),lap=[...collect('Middle'),...collect('Cascade',(x,y,z)=>z>.87)];
 const upper=collect('0972',(x,y,z)=>Math.abs(x)<.157&&z>.823&&z<.894);
 const lower=collect('0972',(x,y,z)=>Math.abs(x)<.157&&z>.626&&z<.681);
 // The open cuff can fold towards the arm. Only the free material is movable.
 function cuff(sign){
  const rim=collect(sign>0?'0941':'0942'),sewn=[...collect(sign>0?'0938':'0939'),...collect(sign>0?'0935':'0936')];
  const shell=collect('0940',(x,y,z)=>x*sign>.048&&y<.058&&z>.905&&z<1.182);
  const rows=[];
  for(let i of rim){
   let dist=1;
   for(let j of sewn){
    let x=rest[j]-rest[i],y=rest[j+1]-rest[i+1],z=rest[j+2]-rest[i+2];
    dist=Math.min(dist,x*x+y*y+z*z)
   }
   const w=smooth((Math.sqrt(dist)-.008)/.015)*smooth((.272-sign*rest[i])/.048);
   if(w>0)rows.push([i,w]);
  }
  let previous=0;
  return (v,decay)=>{
   let pressure=0,nx=sign*.826,ny=-.564;
   for(let [i,w]of rows){
    const x=v[i],y=v[i+1],z=v[i+2];
    if(x*sign<.085||x*sign>.27||z<.74||z>1.23||y<-.23)continue;
    for(let j of shell){
     const dx=x-v[j],dy=y-v[j+1],dz=z-v[j+2];
     if(Math.abs(dx)>.032||Math.abs(dy)>.032||Math.abs(dz)>.028)continue;
     const g=dx*nx+dy*ny,u=dy*nx-dx*ny;
     if(g<-.02)continue;
     pressure=Math.max(pressure,(.0095-g-14*(u*u+dz*dz))*w)
    }
   }
   const d=previous=Math.max(previous*decay,Math.min(.016,pressure));
   if(d>.000001)for(let [i,w]of rows){v[i]+=nx*d*w;v[i+1]+=ny*d*w}
   return d
  }
 }
 const left=cuff(1),right=cuff(-1);
 // A forward flexion leaves more slack at the open lapel than the fitted midriff.
 // Use its own allowance and leave the welded shoulder ring untouched.
 const fallHem=collect('0940',(x,y,z)=>x<-.015&&y<-.04&&z<1.11);
 // retired: const lowerShell=pressure('0940',['Dress'],hip,(x,y,z)=>smooth((1.041-z)/.06)*smooth((y-.034)/.057),.007,.068,.013,radial);
 const scarves=['0948','0949','0950'].map(k=>{
   const list=collect(k);
   return [list,list.filter(i=>Math.abs(rest[i+2]-1.266)<.007)]
 });
 const shoulder=collect('0972',(x,y,z)=>Math.abs(z-1.255)<.032&&Math.abs(x)<.106&&Math.abs(y+.025)<.06);
 const waist=collect('0972',(x,y,z)=>Math.abs(z-1.10)<.032&&Math.abs(x)<.106&&Math.abs(y+.025)<.06);
 const pitch=v=>Math.atan2(mean(v,waist,1)-mean(v,shoulder,1),mean(v,shoulder,2)-mean(v,waist,2));
 const restPitch=pitch(rest);
 let rise=0,lag=0;
 return (v,dt,reset)=>{
  hip.set(v);mid.set(v);chest.set(v);
  const decay=reset?0:Math.exp(-32*dt),ls=mean(v,upper,1)-mean(v,lower,1),sit=smooth((ls-.053)/.096);
  const flex=Math.max(0,pitch(v)-restPitch),bodyLoad=smooth((flex-.08)/.19);
  let max=liner(v,decay,(1-sit)*bodyLoad);
  max=Math.max(max,belt(v,decay,(1-sit)*bodyLoad),under(v,decay,bodyLoad*(1-sit)));
  // Prefer bending at the knot under gravity to stretching the scarf tip.
  const target=1.41*Math.max(0,flex-.335)*smooth((flex-.349)/.20);
  
  const allowance=.012*smooth((flex-.35)/.26)*(1-sit);
  if(allowance>0)for(let i of fallHem){
   const x=rest[i],y=rest[i+1],z=rest[i+2];
   const d=allowance*smooth((-.015-x)/.065)*smooth((-.04-y)/.071)*smooth((1.11-z)/.121)*smooth((z-.781)/.080);
   v[i]-=.72*d;v[i+1]-=.69*d;max=Math.max(max,d);
  }
  lag=reset?target:Math.max(.86*target,lag+(target-lag)*(1-Math.exp(-30*dt)));
  if(lag>.00001){
   const c=Math.cos(lag),s=Math.sin(lag);
   const root=scarves[2][1];
   const y=mean(v,root,1),z=mean(v,root,2)+.011;
   for(let [g]of scarves){
    for(let i of g){
     const free=smooth((1.274-rest[i+2])/.037);if(!free)continue;
     const dy=(v[i+1]-y)*free,dz=(v[i+2]-z)*free;
     const Y=(c-1)*dy+s*dz,Z=-s*dy+(c-1)*dz;
     max=Math.max(max,Math.abs(Y),Math.abs(Z));v[i+1]+=Y;v[i+2]+=Z;
    }
   }
  }
  let need=0;
  if(sit>.01)for(let a of ends){
   if(rest[a+2]>1.152)continue;
   for(let b of lap){
    const x=v[b]-v[a],y=v[b+1]-v[a+1],d=x*x+y*y;
    if(d<.00059)need=Math.max(need,.004+v[b+2]-v[a+2]-22*d);
   }
  }
  rise=Math.max(decay*rise,Math.min(.023,need)*sit);
  if(rise>1e-6)for(let i of ends)v[i+2]+=rise*smooth((1.204-rest[i+2])/.083);
  return 1000*Math.max(max,rise,left(v,decay),right(v,decay))
 }
}


// Refitted triangle contacts along the sewn armhole. Positions are projected
// on cloth only. Welded neighbors share each correction, with no frame memory.
function makeSleeve68(parts,rest,tri){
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
  let A=faces[source].filter(i=>bb[i*2+5]>=lo&&bb[i*2+2]<=hi&&(joined||bb[i*2+4]>.012)&&Math.max(-bb[i*2],bb[i*2+3])>.056),B=faces[target].filter(i=>bb[i*2+5]>=lo-gap&&bb[i*2+2]<=hi+gap&&(joined||bb[i*2+4]>.001)&&Math.max(-bb[i*2],bb[i*2+3])>.051);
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
 for(let k of ['0940','0943'])patch(k,'0972',1.241,1.36,.022);
 for(let k of ['0938','0939'])patch(k,'0972',1.237,1.27,.006);
 const contactLength=pair.length;
 for(let k of ['0940','0938','0939'])patch(k,'0943',1.223,1.37,.017,true);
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
  if(k<contactLength||d>=spans['0943'][0]&&d<spans['0943'][1])masks[k/2]=restMask(pairs[k],pairs[k+1]);
 }
 const edges=new Float64Array(18);
 const old=new Float32Array(rest.length),changed=[],dirty=new Uint8Array(rest.length);
 let x,contacts,maxMM;
 function move(a,dx,dy,dz){
  if(!dirty[a]){dirty[a]=1;changed.push(a)}
  const tx=old[a]+dx,ty=old[a+1]+dy,tz=old[a+2]+dz;
  const norm=tx*tx+ty*ty+tz*tz,cap=.0045;
  if(norm>cap*cap){const r=cap/Math.sqrt(norm);dx=tx*r-old[a];dy=ty*r-old[a+1];dz=tz*r-old[a+2]}
  x[a]+=dx;x[a+1]+=dy;x[a+2]+=dz;old[a]+=dx;old[a+1]+=dy;old[a+2]+=dz;
 }
 function resolve(i,j,mask,seam){
  const a=tri[i]*3,b=tri[i+1]*3,c=tri[i+2]*3,d=tri[j]*3,e=tri[j+1]*3,f=tri[j+2]*3;
  const s=edges;
  for(let k=0;k<3;k++){
   s[k]=x[b+k]-x[a+k];s[3+k]=x[c+k]-x[b+k];s[6+k]=x[a+k]-x[c+k];
   s[9+k]=x[e+k]-x[d+k];s[12+k]=x[f+k]-x[e+k];s[15+k]=x[d+k]-x[f+k];
  }
  let nx=0,ny=0,nz=0,best=1,sx=0,sy=0,sz=0,sbest=1;
  const margin=seam?.00032:(mask?.00010:.000045);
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
  if(!seam&&mask&&best>0&&sbest<best+Math.min(.001,best*2)){best=sbest;nx=sx;ny=sy;nz=sz}
  if(best>=1)return;
  const delta=Math.min(best+margin+.000016,.00175);
  if(delta<=0)return;
  const amount=seam?1.12*delta:delta,dx=amount*nx,dy=amount*ny,dz=amount*nz;
  for(let t=0;t<3;t++){
   const k=tri[i+t]*3;move(k,dx,dy,dz);if(mate[k])move(mate[k],dx,dy,dz)
  }
  ++contacts;
 }
 function step(xyz,dt,reset){
  x=xyz;contacts=0;maxMM=0;
  for(const a of changed){dirty[a]=0;old[a]=old[a+1]=old[a+2]=0}
  changed.length=0;
  for(let pass=0;pass<16;pass++){
   const before=contacts;
   for(let k=0;k<active.length;k++)bounds(x,active[k]);
   for(let q=0;q<pairs.length;q+=2){
    const i=pairs[q],j=pairs[q+1];if(!apart(i,j,.00011))resolve(i,j,masks[q/2],q>=contactLength&&i>=0&&tri[i]*3>=spans['0940'][0]);
   }
   if(before===contacts)break;
  }
  for(let a of changed)maxMM=Math.max(maxMM,Math.sqrt(old[a]*old[a]+old[a+1]*old[a+1]+old[a+2]*old[a+2])*1000);
  return maxMM
 }
 return step
}

