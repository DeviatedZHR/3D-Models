// Anatomical self-contact. The conflict detector sees only the posed skin.
// React by shoulder rotation in the ribcage frame, never by spreading elbows.
function makeBody70(parts,rest,tri){
 const [,lo,hi]=parts.find(x=>x[0].startsWith('K2 / 0972'));
 if(hi-lo!==9647)throw Error('Unexpected X2 body');
 const G=[[[1272,3,1276,3,1280,2,1284,1,1286,1,1304,1,1314,1,1318,1,1404,1,1408,1,1412,1,1415,6,1422,1,1424,1,3201,3,3206,1,3208,1,3260,1,3262,1,3264,1],[1282,2,1287,2,1290,6,1298,3,1388,1,1390,1,1393,11,1405,3,1409,3,1413,2],[1296,2,1301,3,1305,7,1313,1,1315,1,1319,1,1327,1,1363,25,1389,1,1391,2],[7333,2,7341,1,7347,6,7358,13,7376,24,7405,22,7431,23,7458,23,7488,23,7518,25,7546,105,7657,11,7754,3,7761,5,7826,2,7834,2,7898,2],[844,12,884,2,887,9,897,35,953,6,962,3,968,30,999,2,1009,12,1042,6,1051,3,1057,30,1088,2,1097,12,1143,1,1148,2,1151,1,1153,32,3460,31,3493,3,3586,1,3591,37,3877,27],[844,365,1272,3,1276,3,1280,5,1286,3,1290,131,1422,1,1424,1,1773,76,2001,69,3201,3,3206,1,3208,1,3260,1,3262,1,3264,1,3331,297,3859,45,7221,821]],[[56,1,58,4,63,1,65,1,69,2,74,1,89,1,99,1,103,1,189,1,193,1,197,1,200,6,209,1,268,1,270,1,272,1,275,1,284,1,403,1,405,1],[66,2,71,2,75,6,83,3,173,1,175,1,178,11,190,3,194,3,198,2],[81,2,86,3,90,7,98,1,100,1,104,1,112,1,148,25,174,1,176,2],[6512,2,6520,1,6526,6,6537,13,6554,25,6584,22,6611,22,6637,23,6667,23,6697,25,6725,105,6836,11,6933,3,6941,4,7005,2,7013,2,7077,2],[486,12,526,1,529,1,531,1,533,5,539,35,595,6,604,3,610,30,641,2,651,24,1893,2,1899,3,1903,1,1905,43,1971,1,1973,3,1977,24,3691,31,3724,3,3817,1,3822,37,3922,27],[56,1,58,4,63,1,65,3,69,4,74,132,209,1,268,1,270,1,272,1,275,1,284,1,403,1,405,1,486,358,1849,152,3265,66,3628,231,3904,45,6400,821]],[0,56,57,1,62,1,64,1,68,1,73,1,206,3,210,30,241,1,243,6,251,17,269,1,274,1,276,3,285,37,333,2,355,48,404,1,406,2,411,1,415,71,1209,63,1275,1,1279,1,1285,1,1289,1,1421,1,1423,1,1425,42,1468,6,1475,5,1491,2,1509,62,1770,3,2883,318,3210,1,3213,3,3217,3,3221,3,3226,25,3252,5,3258,1,3949,2030,6039,1,6066,1,6076,2,6093,2,6101,4,6120,2,6125,13,6147,23,6171,30,6285,1,6300,1,6307,4,6325,1,6329,12,6350,21,6374,26],[2890,5,2896,4,2901,89,3016,1,3020,1,3023,14,3041,3,3045,2,3048,75,3124,2,3128,3,3136,2,3141,2,3147,2,3152,1,3155,3,3162,7,6039,1,6066,1,6076,2,6093,2,6101,4,6120,2,6125,13,6147,23,6171,30,6285,1,6300,1,6307,4,6325,1,6329,12,6350,21,6374,26]];
 function expand(r){let ids=[];for(let i=0;i<r.length;i+=2)for(let j=r[i];j<r[i]+r[i+1];j++)ids.push(3*(lo+j));return ids}
 const smooth=t=>(t=Math.min(1,Math.max(0,t)),t*t*(3-2*t));
 const body=expand(G[2]),spine=expand(G[3]),front=new Float32Array(body.length*3);
 const sides=G.slice(0,2).map((g,h)=>{
  const [shoulder,upper,elbow,wrist,digits,ids]=g.map(expand);
  const names=h?['0935','0938','0941','0955']:['0845','0846','0847','0936','0939','0942','0956'];
  for(let [n,i,j] of parts)if(names.includes(n.slice(5,9)))for(let k=i;k<j;k++)ids.push(3*k);
  const w=ids.map(i=>smooth((1.244-rest[i+2])/.104));
  return {shoulder,upper,elbow,wrist,digits,ids,w};
 });
 const mean=(v,g)=>{let x=0,y=0,z=0;for(let i of g){x+=v[i];y+=v[i+1];z+=v[i+2]}return [x/g.length,y/g.length,z/g.length]};
 const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],add=(a,b,t=1)=>[a[0]+b[0]*t,a[1]+b[1]*t,a[2]+b[2]*t];
 const unit=a=>{const r=1/Math.max(1e-6,Math.sqrt(dot(a,a)));return [a[0]*r,a[1]*r,a[2]*r]};
 const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const mix=(a,b,t)=>add(a,add(b,a,-1),t);
 const history=[0,0],loaded=[0,0];
 return (v,h,reset)=>{
  const [R,L]=sides.map(q=>mean(v,q.shoulder));
  const mid=mix(R,L,.5),X=unit(add(L,R,-1)),Y=unit(cross(add(mid,mean(v,spine),-1),X)),Z=cross(X,Y);
  const frame=a=>{let d=add(a,mid,-1);return [dot(d,X),dot(d,Y),dot(d,Z)]};
  let n=0;
  for(let i=0;i<body.length;i+=2){
   let j=body[i],x=v[j]-mid[0],y=v[j+1]-mid[1],z=v[j+2]-mid[2];
   let d=x*Y[0]+y*Y[1]+z*Y[2];if(d>-.018)continue;
   front[n++]=x*X[0]+y*X[1]+z*X[2];front[n++]=d;front[n++]=x*Z[0]+y*Z[1]+z*Z[2];
  }
  const chains=sides.map((q,j)=>{
   let E=frame(mean(v,q.elbow)),A=frame(mean(v,q.wrist)),B=frame(mean(v,q.digits));
   let points=[E,mix(E,A,.21),mix(E,A,.42),mix(E,A,.63),mix(E,A,.82),A,mix(A,B,.5),B];
   let axis=add(j?L:R,mean(v,q.upper),-1);
   let O=add(j?L:R,axis,.47),p=frame(O);
   return {points,O,p};
  });
  let peak=0;
  for(let j=0;j<2;j++){
   const {points,O,p}=chains[j];
   const A=points[5],B=chains[1-j].points[5];
   let turn=0;
   for(let it=0;it<3;it++){
    let correction=0;
    const C=Math.cos(turn),S=Math.sin(turn);
    for(let k=0;k<points.length;k++){
     const a=points[k],x=a[0],y=p[1]+C*(a[1]-p[1])+S*(a[2]-p[2]),z=p[2]-S*(a[1]-p[1])+C*(a[2]-p[2]);
     const gate=smooth((-.008-a[1])/.046)*smooth((p[2]-z-.015)/.11);
     if(!gate||Math.abs(x)>.19||z<-.483||y<-.24)continue;
     let radius=[.04,.039,.037,.034,.031,.037,.031,.021][k],rr=radius*radius;
     let d=0;
     for(let t=0;t<n;t+=3){
      const u=x-front[t],w=z-front[t+2],dd=rr-u*u-w*w;
      if(dd<=0)continue;
      const v=y-front[t+1]+Math.sqrt(dd);
      if(v>d)d=v*smooth(dd/(rr*.42));
     }
     if(d>0)correction=Math.max(correction,gate*d/Math.max(.122,p[2]-z));
    }
    if(correction<.001)break;
    turn+=.9*correction;
    if(turn>.54)break;
   }
   turn=.445*Math.tanh(turn/.445);
   const signed=j?1:-1,flex=smooth((signed*(A[0]-points[7][0])-.012)/.041);
   const reach=smooth((.237-Math.hypot(A[0]-B[0],A[1]-B[1],A[2]-B[2]))/.209)*smooth((-Math.max(A[1],B[1])-.012)/.054)*smooth((p[2]-A[2]-.015)/.09);
   const overlap=(j?1:0)*reach*(.135+.189*flex);
   if(reset){loaded[j]=overlap;history[j]=turn}
   loaded[j]+=(overlap-loaded[j])*(1-Math.exp(-h/.066));
   history[j]+=(turn-history[j])*(1-Math.exp(-h/.023));
   turn=history[j]+loaded[j];
   if(turn<1e-5)continue;
   peak=Math.max(peak,turn);
   const {ids,w}=sides[j],s=-Math.sin(turn),c=Math.cos(turn)-1;
   const [a,b,d]=X;
   for(let i=0;i<ids.length;i++){
    if(!w[i])continue;
    let k=ids[i],x=v[k]-O[0],y=v[k+1]-O[1],z=v[k+2]-O[2];
    let axis=x*a+y*b+z*d;
    let C=w[i]===1?c:Math.cos(w[i]*turn)-1,S=w[i]===1?s:-Math.sin(w[i]*turn);
    v[k]+=C*(x-a*axis)+S*(b*z-d*y);v[k+1]+=C*(y-b*axis)+S*(d*x-a*z);v[k+2]+=C*(z-d*axis)+S*(a*y-b*x);
   }
  }
  return peak;
 }
}
