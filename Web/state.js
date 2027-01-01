/* Same decoder, motion blend and solver pipeline in the live WebGL view and in QA. */
function unpack63(target,at,stride,bytes,anchor){
 let len=bytes.length>>1;if(len%stride)throw Error("invalid stream");
 for(let start=0;start<len;start+=stride){
  let j=at*stride+start,x=0,y=0,z=0,prev=anchor||start>0;
  for(let k=start;k<start+stride;k+=3,j+=3){
   let r=bytes[k]|bytes[len+k]<<8,t=bytes[k+1]|bytes[len+k+1]<<8,w=bytes[k+2]|bytes[len+k+2]<<8;
   x+=(r>>>1)^-(r&1);y+=(t>>>1)^-(t&1);z+=(w>>>1)^-(w&1);
   target[j]=x+(prev?target[j-stride]:0);target[j+1]=y+(prev?target[j+1-stride]:0);target[j+2]=z+(prev?target[j+2-stride]:0);
  }
 }
}
function makeState63(meta,mesh,poses){
 const p=meta,parts=p.parts,n=p.n*3,get=(k,cls=Float32Array)=>new cls(mesh,...p.arrays[k]);
 const src=get('src',Uint32Array),ix=get('ix',Uint32Array),rest=get('bind'),weight=get('weight'),right=get('right'),up=get('up');
 const tri=ix.map(i=>src[i]),pos=new Float32Array(n),raw=new Float32Array(n),info=new Float32Array(9);
 const mount=makeMount63(parts,rest,tri),secondary=makeSecondary63(parts,rest),dress=makeDress63(parts,rest,tri),arm=typeof makeArm63==='function'?makeArm63(parts,rest,tri):null,silk=typeof makeSilk63==='function'?makeSilk63(parts,rest,tri):null;
 const heads=[],irises=[];
 for(let i=0;i<p.n;i++){
  if(weight[i])heads.push(3*i);
  if(right[3*i]||right[3*i+1]||up[3*i+2])irises.push(3*i)
 }
 function sample(f0,f1=f0,mix=0){
  let i=Math.floor(f0),j=i+1===p.pose.length?i:i+1,t=f0-i,l=Math.floor(f1),m=Math.min(p.pose.length-1,l+1),z=f1-l;
  const idle=p.clips[6];if(idle&&idle.count>2){const end=idle.start+idle.count;if(i===end-1)j=idle.start;if(l===end-1)m=idle.start}
  const A=i*n,B=j*n,C=l*n,D=m*n,a=(1-t)*(1-mix),b=t*(1-mix),c=(1-z)*mix,d=z*mix;
  for(let k=0;k<9;k++)info[k]=p.pose[i][k]*a+p.pose[j][k]*b+p.pose[l][k]*c+p.pose[m][k]*d;
  let ia=a/p.scale,ib=b/p.scale,ic=c/p.scale,id=d/p.scale;
  if(!mix){for(let k=0;k<n;k++)raw[k]=ia*poses[A+k]+ib*poses[B+k]}
  else{for(let k=0;k<n;k++)raw[k]=ia*poses[A+k]+ib*poses[B+k]+ic*poses[C+k]+id*poses[D+k]}
  for(let k=2;k<n;k+=3)raw[k]+=p.offset
 }
 function orient(yaw,pitch,h,v){
  const open=(1-info[8])**2;
  h=Math.min(.89,Math.max(-.89,h*open+info[6]))-info[6];v=Math.min(.66,Math.max(-.66,v*open+info[7]))-info[7];
  if(h||v){
   const ax=Math.cos(info[3]),bx=Math.sin(info[3]),ay=Math.cos(info[4]),by=Math.sin(info[4]),az=Math.cos(info[5]),bz=Math.sin(info[5]);
   for(let a=0;a<irises.length;a++){
    const k=irises[a],x=h*right[k]+v*up[k],y=h*right[k+1]+v*up[k+1],z=h*right[k+2]+v*up[k+2];
    let X=az*x-bz*y,Y=bz*x+az*y,Z=ay*z-by*X;
    raw[k]+=ay*X+by*z;raw[k+1]+=ax*Y-bx*Z;raw[k+2]+=bx*Y+ax*Z
   }
  }
  if(yaw||pitch){
   const a=Math.cos(yaw),b=Math.sin(yaw),c=Math.cos(pitch),d=Math.sin(pitch);
   for(let i=0;i<heads.length;i++){
    let k=heads[i],x=raw[k]-info[0],y=raw[k+1]-info[1],z=raw[k+2]-info[2],v=b*x+a*y,t=weight[k/3];
    raw[k]+=(a*x-b*y-x)*t;raw[k+1]+=(c*v-d*z-y)*t;raw[k+2]+=(d*v+c*z-z)*t
   }
  }
 }
 const panels=makePanels66(parts,rest,tri);
 const hand=makeHand67();
 const palm=makePalm65(parts,rest,tri);
 const inner=makeInner65(parts,rest);
 const drape=makeFabric66(parts,rest,tri);
 // One final self-contact pass, after all compression and handling forces.
 const tipContact=makeTip65(parts,rest);
 const support68=makeSupport68(parts,rest);
 const fall68=makeFall68(parts,rest,tri);
 const contact68=makeContact68(parts,rest,tri);
 const sleeve68=makeSleeve68(parts,rest,tri);
 const fold69=makeFold69(parts,rest,tri),finalContact=makeRestore69(parts,rest,tri);
 const body70=makeBody70(parts,rest,tri);const wrist70=makeWrist70(parts,rest,tri);const layers70=makeLayers70(parts,rest,tri);
 const contact71=makeContact71(parts,rest,tri),strain71=makeStrain71(parts,rest,tri),separate71=makeSeparate71(parts,rest,tri);
 let report;
 function step(h,wind,reset=false,enabled=true){
  pos.set(raw);if(!enabled)return {};
  const t=performance.now(),bodyContact=body70(pos,h,reset),palmAngle=wrist70(pos,h,reset),gravity=fall68(pos,h,reset),g=arm?arm.step(pos,h,wind,reset):null;
  const tA=performance.now(),sk=dress.step(pos,h,wind,reset),tD=performance.now();
  report=secondary.step(pos,h,wind,reset);report.dress=sk;report.mount=mount.step(pos,h,wind,reset);
  const tH=performance.now();if(g)report.arm=g;
  if(silk)report.silk=silk.step(pos,h,wind,reset);
  report.drapeMM=1000*drape(pos,h,reset,gravity);report.thighMM=support68(pos,gravity);inner(pos);report.thicknessMM=0;report.panelMM=panels(pos,h,reset);report.settleDeg=0;report.tipMM=tipContact(pos,h,reset);report.flexRad=hand(pos,h,reset);report.contactMM=contact68(pos,h,reset);report.sleeveMM=sleeve68(pos,h,reset);report.foldMM=fold69(pos,h,reset);report.layerMM=layers70(pos,h,reset);report.hand71=contact71(pos,h,reset);report.stretch71=strain71(pos,h,reset);report.layer71=separate71(pos,h,reset);report.finishMM=finalContact(pos,h,reset);
  const tS=performance.now();report.ms=tS-t;report.armMS=tA-t;report.dressMS=tD-tA;report.secondaryMS=tH-tD;report.silkMS=tS-tH;
  return report
 }
 return {sample,orient,step,pos,raw,info,get,src,ix,tri,secondary}
}
function gust63(t,a=1){
 return [a*(2.8*Math.sin(t*1.87)+1.1*Math.sin(3.3*t+.6)),a*(-1.65+1.8*Math.sin(4.3*t)),a*(.32+.91*Math.sin(t*2.6))]
}

// Unilateral cloth-on-cloth clearance after the final support pose.
function makeTip65(parts,rest){
 const part=k=>parts.find(([id])=>id.startsWith('K2 / '+k));
 const [,lo,hi]=part('0950'),[,a,b]=part('0941'),hem=[];
 for(let i=3*lo;i<3*hi;i+=3){
  let s=Math.max(0,Math.min(1,(1.183-rest[i+2])/.065));
  if(s>0)hem.push(i,s*s*(3-2*s))
 }
 let d=0;
 return (x,dt,reset)=>{
  let tip=hem[0];
  for(let t=2;t<hem.length;t+=2)if(x[hem[t]]>x[tip])tip=hem[t];
  let gap=.008;
  for(let j=a*3;j<b*3;j+=3){
   const dx=x[j]-x[tip],dy=x[j+1]-x[tip+1],dz=x[j+2]-x[tip+2];
   gap=Math.min(gap,dx+6*(dy*dy+dz*dz));
  }
  const need=Math.min(.014,Math.max(0,.0045-gap));
  d=reset?need:Math.max(need,d*Math.exp(-22*dt));
  if(d<.000002){d=0;return 0}
  for(let t=0;t<hem.length;t+=2)x[hem[t]]-=d*hem[t+1];
  return 1000*d
 }
}
