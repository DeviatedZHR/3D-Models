// Neutral hand alignment in the body frame. Topology from X2 skin groups.
// A relaxed hanging hand follows gravity with residual forearm momentum.
// Keep the recorded gestures and arm pose. No garment targets or clip keys.
function makeWrist70(parts,rest,tri){
 const [,lo,hi]=parts.find(x=>x[0].startsWith('K2 / 0972'));
 if(hi-lo!==9647)throw Error('X2 wrist groups changed');
 const expand=r=>{let a=[];for(let j=0;j<r.length;j+=2)for(let k=r[j];k<r[j]+r[j+1];k++)a.push(3*(lo+k));return a};
 const G=[[[1296,2,1301,3,1305,7,1313,1,1315,1,1319,1,1327,1,1363,25,1389,1,1391,2],[7303,2,7311,1,7317,6,7328,15,7346,17,7365,6,7375,2,7383,5],[7333,2,7341,1,7347,6,7358,13,7376,24,7405,22,7431,23,7458,23,7488,23,7518,25,7546,105,7657,11,7754,3,7761,5,7826,2,7834,2,7898,2],[844,12,884,2,887,9,897,35,953,6,962,3,968,30,999,2,1009,12,1042,6,1051,3,1057,30,1088,2,1097,12,1143,1,1148,2,1151,1,1153,32,3460,31,3493,3,3586,1,3591,37,3877,27],[-20594,624,844,365,1312,1,1316,2,1320,7,1328,35,1773,76,2001,69,3331,297,3859,45,7221,821]],[[81,2,86,3,90,7,98,1,100,1,104,1,112,1,148,25,174,1,176,2],[6482,2,6490,1,6496,6,6507,15,6524,18,6544,6,6553,3,6562,5],[6512,2,6520,1,6526,6,6537,13,6554,25,6584,22,6611,22,6637,23,6667,23,6697,25,6725,105,6836,11,6933,3,6941,4,7005,2,7013,2,7077,2],[486,12,526,1,529,1,531,1,533,5,539,35,595,6,604,3,610,30,641,2,651,24,1893,2,1899,3,1903,1,1905,43,1971,1,1973,3,1977,24,3691,31,3724,3,3817,1,3822,37,3922,27],[97,1,101,2,105,7,113,35,486,358,1849,152,3265,66,3628,231,3904,45,6400,821]],[2890,5,2896,4,2901,89,3016,1,3020,1,3023,14,3041,3,3045,2,3048,75,3124,2,3128,3,3136,2,3141,2,3147,2,3152,1,3155,3,3162,7,6039,1,6066,1,6076,2,6093,2,6101,4,6120,2,6125,13,6147,23,6171,30,6285,1,6300,1,6307,4,6325,1,6329,12,6350,21,6374,26]],spine=expand(G[2]);
 const mean=(v,g)=>{let x=0,y=0,z=0;for(const i of g){x+=v[i];y+=v[i+1];z+=v[i+2]}return [x/g.length,y/g.length,z/g.length]};
 const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b,t=1)=>[a[0]+b[0]*t,a[1]+b[1]*t,a[2]+b[2]*t];
 const unit=a=>{let u=1/Math.max(.00001,Math.sqrt(dot(a,a)));return [a[0]*u,a[1]*u,a[2]*u]};
 const diff=(a,b)=>unit(add(a,b,-1));
 const smooth=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x));
 const sides=G.slice(0,2).map((g,side)=>{
  const [bend,ring,palm,tips,raw]=g.map(expand),center=mean(rest,ring),axis=diff(center,mean(rest,bend));
  const ids=[],weight=[];
  for(const i of raw){
   let d=dot(axis,[rest[i]-center[0],rest[i+1]-center[1],rest[i+2]-center[2]]);
   let w=smooth((d+.032)/.055);
   if(w>0){ids.push(i);weight.push(w)}
  }
  return {bend,ring,palm,tips,ids,weight,sign:side?1:-1};
 });
 return (pos,dt,reset)=>{
  let peak=0;const chest=mean(pos,spine);
  for(const {bend,ring,palm,tips,ids,weight,sign} of sides){
   const origin=mean(pos,ring),fore=diff(origin,mean(pos,bend)),anchor=add(origin,fore,-.009);
   const distal=mean(pos,tips),dir=diff(distal,anchor);
   const low=smooth((-.32-fore[2])/.4)*smooth((-.195-dir[2])/.315);
   const side=smooth((sign*(origin[0]-chest[0])-.104)/.082);
   const hanging=low*side*smooth((chest[2]+.101-origin[2])/.138);
   if(hanging<1e-5)continue;
   const target=unit([.045*fore[0]+.016*sign,-.147+.32*fore[1],-1]);
   let a=dir[1]*target[2]-dir[2]*target[1],b=dir[2]*target[0]-dir[0]*target[2],c=dir[0]*target[1]-dir[1]*target[0];
   const L=Math.hypot(a,b,c);if(L<1e-7)continue;
   a/=L;b/=L;c/=L;
   const phi=Math.atan2(L,dot(dir,target)),r=hanging*Math.min(.86,phi)*.954;
   peak=Math.max(peak,r);
   const co=Math.cos(r),si=Math.sin(r);
   for(let j=0;j<ids.length;j++){
    const i=ids[j],w=weight[j],x=pos[i]-anchor[0],y=pos[i+1]-anchor[1],z=pos[i+2]-anchor[2],d=a*x+b*y+c*z;
    const C=(w===1?co:Math.cos(w*r))-1,S=w===1?si:Math.sin(w*r);
    pos[i]+=C*(x-a*d)+S*(b*z-c*y);
    pos[i+1]+=C*(y-b*d)+S*(c*x-a*z);
    pos[i+2]+=C*(z-c*d)+S*(a*y-b*x);
   }
  }
  return peak
 }
}
