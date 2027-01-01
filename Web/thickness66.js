// Local same-shell contact. The bind pose builds a sparse neighbourhood
// of non-adjacent material triangles. For a true crossing, find the least
// translation along the two normals and nine edge-pair axes, then solve
// for a plane that separates only the contacting vertices.
function makeThickness66(parts,rest,tri){
 // Topology-only fold regions calibrated in the bind mesh, plus a one-ring
 // halo. Indices are draw-stream triangles. No motion times or shape keys.
 const folds=[12487,12488,12489,12503,12504,12506,12507,12516,12518,12546,12548,12567,12583,12585,12604,12687,12695,12713,12726,12734,12750,12802,12817,12922,12927,12936,12959,12967,13023,13060,13069,13084,13086,13118,13136,13176,13191,13192,13197,13200,13234,13237,13239,13241,13242,13263,13287,13292,13316,13322,13344,13353,13359,13375,13398,13444,13453,13463,13469,13470,13471,13488,13492,13493,13495,13522,13525,13526,13527,13531,13533,13534,13558,13569,13570,13603,13636,13699,13746,13749,13782,13798,13810,13827,13830,13846,13875,13911,13920,13959,13970,13975,13977,13995,14018,14024,14114,14137,14147,14187,14206,14221,14227,14248,14266,14279,14331,14336,14337,14358,14392,14420,14465,14500,14512,14543,14593,14600,14611,14613,14621,14631,14634,14635,14636,14655,14689,14692,14715,14730,14737,14745,14771,14787,14797,14806,14807,14842,14844,14852,14854,14931,14939,14955,14976,14991,14997,15033,15054,15058,15066,15116,15117,15122,15130,15131,15135,15154,15161,15162,15248,15252,15260,15304,15306,15340,15393,15394,15417,15422,15443,15449,15457,15464,15480,15483,15496,15550,15559,15568,15569,15599,15602,15603,15618,15685,15710,15738,15749,15750,15751,15775,15791,15803,15836,15868,15905,15906,15983,15988,15989,16014,16026,16043,16086,16113,16156,16157,16188,16212,16240,16253,16285,16291,16320,16332,16335,16379,16413,16420,16431,16433,16441,16454,16455,16475,16478,16492,16509,16512,16535,16539,16555,16565,16573,16591,16605,16607,94026,94135,94136,94228,94322,94446,94449,94451,94456,94577,94581,94585,94626,94631,94645,94646,94647,94717,94820,94821,94823,94824,94825,94832,94833,94846,94847,94851,94855,94862,94874,94878,94881,94884,94886,94903,94946,94947,94949,94951,94952,94954,94958,94960,94962,94963,94969,94970,94971,94996,94998,94999,95001,95002,95004,95014,95017,95018,95020,95025,95028,95029,95038,95040,95041,95047,95048,95094,95095,95414,95415,95416,95798,95799,95804,95824,95825,95924,95927,96066,96067,96074,96160,96247,96248,96249,96251,96252,96255,96257,96258,96345,96346,96398,96399,96400,96401,96402,96403,96410,96411,96413,96428,96430,96431,96523,96614,96934,96937,97052,97054,97055,97064,97068,97217,97220,97281,97282,97284,97285,97904,98078,98079,98132,98133,98234,143704,143706,143771,143772,143773,143774,143776,143787,143788,143789,143790,143792,143797,143805,143806,143808,143837,143839,143840,143841,143842,143843,143844,143846,143857,143859,143860,143861,143862,143867,143869,143870,143872,143875,143877,143878,143880,143881,143882,143884,143886,143891,143893,143894,143896,143898,143901,143902,143903,143904,143905,143906,143907,143908,143909,143910,143911,143912,143913,143914,143916,143942,143945,143947,143949,143950,143952,143956,143961,143963,143965,143966,143968,143971,143973,143974,143975,143976,143977,143978,143979,143980,143981,143982,143983,143984,143986,144025,144027,144028,144030,144052,144053,144054,144056,144095,144097,144100,144121,144123,144124,144126,144191,144193,144194,144196,144261,144263,144264,144266,144331,144333,144334,144336,144401,144403,144404,144405,144406,144471,144473,144474,144476,144543,144544,144546,144613,144616,144724,144725,146510,146577,146578,146579,146580,146582,146593,146594,146595,146596,146597,146603,146605,146611,146612,146613,146643,146645,146646,146647,146648,146649,146650,146652,146664,146665,146666,146667,146668,146675,146676,146681,146682,146683,146684,146685,146686,146689,146690,146697,146699,146700,146701,146702,146707,146708,146709,146710,146711,146712,146713,146714,146715,146716,146717,146718,146719,146720,146722,146746,146748,146753,146754,146755,146756,146758,146760,146762,146769,146770,146771,146772,146774,146778,146779,146780,146781,146782,146783,146784,146785,146786,146788,146789,146790,146792,146831,146833,146834,146835,146836,146857,146859,146860,146862,146903,146904,146905,146906,146927,146928,146929,146930,146932,146997,146999,147000,147002,147069,147070,147072,147137,147138,147139,147140,147141,147142,147207,147209,147210,147211,147212,147279,147280,147282,147349,147350,147352,147419,147420,147422,147563],patch=new Uint8Array(rest.length/3);
 for(let f of folds)for(let k=0;k<3;k++)patch[tri[3*f+k]]=1;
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
  if(!id||patch[i]+patch[tri[k+1]]+patch[tri[k+2]]<2)continue;
  const a=i*3,b=tri[k+1]*3,c=tri[k+2]*3;
  const z=Math.min(rest[a+2],rest[b+2],rest[c+2]);
  // Exclude the upper bodice and sleeve seam, including every 0943 pin.
  if(id===2&&Math.max(rest[a+2],rest[b+2],rest[c+2])>1.147)continue;
  if(z<(id===3?1.012:1.116))list.push(a,b,c);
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
  const band=chunks[key].sort((i,j)=>bb[6*i]-bb[6*j]),gap=key===3?.0011:key===2?.011:.0045;
  for(let q=0;q<band.length;q++){
   const i=band[q],x=6*i,a=T[i*3],b=T[i*3+1],c=T[i*3+2];
   for(let r=q+1;r<band.length;r++){
    const j=band[r],y=j*6;
    if(bb[y]>bb[x+3]+gap)break;
    if(bb[x+1]>bb[y+4]+gap||bb[x+4]+gap<bb[y+1]||bb[x+2]>bb[y+5]+gap||bb[x+5]+gap<bb[y+2])continue;
    const d=T[j*3],e=T[j*3+1],f=T[j*3+2];
    if(a===d||a===e||a===f||b===d||b===e||b===f||c===d||c===e||c===f)continue;
    if(apart(rest,i,j,.006)||apart(rest,j,i,.006))continue;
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
 const changed=new Int8Array(rest.length);
 let round=0;
 function project(v,i,j){
  const a=i*3,b=j*3;
  Q[0]=T[a];Q[1]=T[a+1];Q[2]=T[a+2];Q[3]=T[b];Q[4]=T[b+1];Q[5]=T[b+2];
  let best=Infinity,nx=0,ny=0,nz=0;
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
   if(d*d<best*best*len){
    const inv=(lo<hi?1:-1)/Math.sqrt(len);
    nx=x*inv;ny=y*inv;nz=z*inv;best=Math.abs(d*inv);
   }
  }
  if(best>.0009||best<.0000001)return 0;
  for(let m=0;m<6;m++){let t=Q[m];D[m]=v[t]*nx+v[t+1]*ny+v[t+2]*nz}
  const gap=.000055;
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
   if(d!==0)changed[t]=round+1;
   v[t]+=nx*d*.79;v[t+1]+=ny*d*.79;v[t+2]+=nz*d*.79;
  }
  return best;
 }
 const avg=(v,g)=>{let a=0;for(let i of g)a+=v[i];return a/g.length};
 return (v,h,reset)=>{
  if(avg(v,hip)-avg(v,leg)<.02)return 0;
  changed.fill(0);
  for(let i=0;i<n;i++)bounds(v,i);
  let count=0,max=0;
  for(let i=0;i<n;i++){
   const x=6*i,end=link[i+1],b0=bb[x],b1=bb[x+1],b2=bb[x+2],b3=bb[x+3],b4=bb[x+4],b5=bb[x+5];
   for(let k=link[i];k<end;k++){
    const j=J[k],y=j*6;
    if(b0>bb[y+3]+.00055||b3+.00055<bb[y]||b1>bb[y+4]+.00055||b4+.00055<bb[y+1]||b2>bb[y+5]+.00055||b5+.00055<bb[y+2])continue;
    if(apart(v,i,j,.00038)||apart(v,j,i,.00038))continue;
    work[count++]=i;work[count++]=j;
   }
  }
  for(round=0;round<8;round++){
   let peak=0;
   for(let k=0;k<count;k+=2){
    const a=work[k],b=work[k+1],i=3*a,j=3*b;
    if(round&&changed[T[i]]<round&&changed[T[i+1]]<round&&changed[T[i+2]]<round&&changed[T[j]]<round&&changed[T[j+1]]<round&&changed[T[j+2]]<round)continue;
    peak=Math.max(peak,project(v,a,b));
   }
   if(!peak)break;
   max=Math.max(max,peak);
  }
  return 1000*max;
 }
}
