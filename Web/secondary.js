/* V65. Each moving mass experiences its own acceleration in the
   avatar's yaw frame. wind[3:5] are smoothed angular velocity/acceleration.
   Combine the centrifugal, Euler and Coriolis terms, with smooth saturation
   only on extreme, discontinuous motion. The caller handles root translation. */
function rotatingFrame65(out,w,x,y,vx,vy){
 const spin=w&&w[3]||0,alpha=w&&w[4]||0;
 if(!spin&&!alpha){out[0]=out[1]=0;return}
 const r=spin*spin,dx=r*x+alpha*y+2*spin*vy,dy=r*y-alpha*x-2*spin*vx;
 const k=1/Math.sqrt(1+(dx*dx+dy*dy)/22.09);
 out[0]=dx*k;out[1]=dy*k
}
/* V65. All length and time computations are in m and s. No motion names or frame numbers.
   The moving reference is the dressed pose before secondary motion. The state lives
   in the moving root frame. Kinematic contact shapes are refitted after each pose update. */
function makeSecondary63(parts,rest) {
 const map={}, groups=[],bound=[],xyz=[0,1,2],vec=()=>[0,0,0];
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),s=(x)=>(x=clamp(x,0,1),x*x*(3-2*x));
 const len=x=>Math.hypot(x[0],x[1],x[2]),diff=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const norm=x=>{let l=len(x)||1;return x.map(q=>q/l)};
 function cap(d,l){let q=len(d);if(q>l)for(let k=0;k<3;k++)d[k]*=l/q}
 for(const [name,i,j]of parts){const k=name.split(' / ').pop().split('.')[0].split(' ')[0];if(!name.startsWith('P1'))map[k]=[3*i,3*j]}
 function each(keys,fn){for(const k of keys){const [l,h]=map[k];for(let i=l;i<h;i+=3)fn(i,rest[i],rest[i+1],rest[i+2],k)}}
 function select(keys,fn){let ids=[];each(keys,(i,x,y,z)=>{if(fn(x,y,z))ids.push(i)});if(!ids.length)throw Error('no anchor '+keys[0]);return new Int32Array(ids)}
 function center(x,ids,q){let a=0,b=0,c=0;for(let j=0;j<ids.length;j++){let i=ids[j];a+=x[i];b+=x[i+1];c+=x[i+2]}
  q[0]=a/ids.length;q[1]=b/ids.length;q[2]=c/ids.length;return q}
 function anchor(keys,fn){let q={ids:select(keys,fn),p:vec()};bound.push(q);return q.p}
 function node(ids){if(!ids.length)throw Error('empty free group');return {ids,p:vec(),last:vec(),v:vec(),moving:vec(),d:vec(),prev:vec(),reaction:vec(),lambda:0}}
 function chain(type,keys,progress,hz,ratio,limit,inertia,wind){
  const B=[[],[],[]],idx=[],a=[],b=[],weights=[];
  each(keys,(i,x,y,z,k)=>{
   let t=progress(x,y,z,k);if(t===null)return;
   t=clamp(t,0,1);
   if(t<.17)B[0].push(i);if(t>.35&&t<.7)B[1].push(i);if(t>.79)B[2].push(i);
   if(!t)return;
   idx.push(i);a.push(2*t*(1-t));b.push(t*t);weights.push(t)
  });
  if(!idx.length)return;
  for(let j=0;j<3;j++)if(!B[j].length){
   const target=[0,.5,1][j];let best=1e2;
   for(let k=0;k<idx.length;k++)if(Math.abs(weights[k]-target)<best){best=Math.abs(weights[k]-target);B[j]=[idx[k]]}
  }
  let nodes=B.map(node);
  let g={type,nodes,root:nodes[0],mid:nodes[1],tip:nodes[2],hz,ratio,limit,inertia,wind,idx:Int32Array.from(idx),a:Float32Array.from(a),b:Float32Array.from(b),contacts:0};
  groups.push(g);return g
 }
 const shoulders=[],arms=[],torso=[];
 for(const sign of [-1,1]){
  let keys=[sign<0?'0939':'0938'];
  let top=anchor(keys,(x,y,z)=>z>1.314),el=anchor(keys,(x,y,z)=>z>1.136&&z<1.169),w=anchor(keys,(x,y,z)=>z<1.045);
  shoulders.push([top,el,.057]);arms.push([top,el,.071],[el,w,.081]);
  let side=anchor(['Dress'],(x,y,z)=>z>1.30&&sign*x>.073);
  shoulders.push([side,top,.052]);
  let upper=anchor(['Dress'],(x,y,z)=>z>1.16&&z<1.207&&sign*x>.015);
  let lower=anchor(['Dress'],(x,y,z)=>z>.9&&z<.96&&sign*x>.024);
  torso.push([upper,lower,.105]);
 }
 const neck=anchor(['0009'],(x,y,z)=>z<1.448),chin=anchor(['0010'],(x,y,z)=>z<1.465&&Math.abs(x)<.04);
 shoulders.push([neck,chin,.053]);
 // Neighbouring hair sectors share motion at their boundaries. The crown,
 // fringe and clips are fixed. Bind weights are independent of the view.
 const hair=['0538','0539','F1'],num=10,cells=Array.from({length:num},()=>[[],[],[]]),hairMap=[];
 each(hair,(i,x,y,z)=>{
  let radial=Math.hypot(x,y-.016),phi=(Math.atan2(y-.016,x)/6.28318530718+1)*num;
  let t=s((1.568-z)/.153)*s((radial-.057)/.036);
  if(y<-.04&&Math.abs(x)<.066)t*=s((1.511-z)/.085);
  if(t<.002)return;
  let j=Math.floor(phi),a=j%num,b=(a+1)%num;
  cells[(Math.round(phi))%num][t<.24?0:t<.72?1:2].push(i);
  hairMap.push([i,a,b,phi-j,t])
 });
 let strands=cells.map((c,i)=>{
  if(c.some(l=>!l.length))return null;
  let [root,mid,tip]=c.map(node);
  let g={type:'hair',nodes:[root,mid,tip],root,mid,tip,hz:17.7+.65*(i%3),ratio:.58,limit:.0105,inertia:.53,wind:.49,contacts:0};
  groups.push(g);return g
 });
 const fallback={mid:{d:vec()},tip:{d:vec()}};
 for(const e of hairMap){e[1]=strands[e[1]]||fallback;e[2]=strands[e[2]]||fallback}
 for(const [lo,hi,up,side] of [[612,634,true,-1],[635,657,false,-1],[658,680,true,-1],[681,703,true,-1],[704,726,false,-1],[729,751,true,1],[752,774,false,1],[775,797,true,1],[798,820,true,1],[821,843,false,1]]){
  const keys=Object.keys(map).filter(k=>+k>=lo&&+k<=hi);
  const t=(x,y,z)=>Math.hypot(x-side*.088,y-.057,z-1.089);
  let L=0;each(keys,(i,x,y,z)=>L=Math.max(L,t(x,y,z)));
  let g=chain('wing',keys,(x,y,z)=>s((t(x,y,z)-.044)/(L-.044)),up?12.1:10.8,up?.55:.50,up?.032:.040,.59,.92);
  g.side=side;g.upper=up
 }
 const spinForce=vec();
 function predict(n,g,h,wind,reset,fraction){
  rotatingFrame65(spinForce,wind,n.p[0]+n.d[0],n.p[1]+n.d[1],n.moving[0]+n.v[0],n.moving[1]+n.v[1]);
  const w=g.hz*(fraction<1?1.32:1),d=n.d;
  // Increase resistance progressively before a range limit. This leaves
  // the first part of the response free without a flat plateau at full travel.
  const reach=len(d)/(g.limit*fraction),knee=Math.max(0,(reach-.58)/.42);
  const gain=knee*knee*.87,loss=knee*.46;
  for(let j=0;j<3;j++){
   const velocity=reset?0:(n.p[j]-n.last[j])/h;
   const smooth=reset?0:n.moving[j]+(velocity-n.moving[j])*(1-Math.exp(-21*h));
   const acc=clamp((smooth-n.moving[j])/h,-11,11);
   n.moving[j]=smooth;n.last[j]=n.p[j];n.prev[j]=d[j];
   if(reset){d[j]=n.v[j]=n.prev[j]=0;continue}
   // Damped implicit spring relative to its animated support.
   let F=wind[j]*g.wind+(spinForce[j]-acc-.82*smooth)*g.inertia;
   if(j===2)F*=.54;
   n.v[j]=(n.v[j]+h*(F*fraction-w*w*d[j]*(1+gain)))/(1+h*2*(g.ratio+loss)*w+h*h*w*w*(1+gain));
   d[j]+=n.v[j]*h;
  }
  n.lambda=0;cap(d,g.limit*fraction);
 }
 function lengthConstraint(a,b,w,h,compliance){
  let x=b.p[0]-a.p[0],y=b.p[1]-a.p[1],z=b.p[2]-a.p[2],L=Math.sqrt(x*x+y*y+z*z);
  x+=b.d[0]-a.d[0];y+=b.d[1]-a.d[1];z+=b.d[2]-a.d[2];
  let l=Math.sqrt(x*x+y*y+z*z);if(l<1e-6)return;
  let alpha=compliance/(h*h),dl=(L-l-alpha*b.lambda)/(1+w+alpha);
  b.lambda+=dl;dl/=l;
  b.d[0]+=dl*x;b.d[1]+=dl*y;b.d[2]+=dl*z;
  if(w){a.d[0]-=w*dl*x;a.d[1]-=w*dl*y;a.d[2]-=w*dl*z}
 }
 function project(g,n,shape,radius){
  let A=shape[0],B=shape[1],a=B[0]-A[0],b=B[1]-A[1],c=B[2]-A[2];
  let x=n.p[0]-A[0],y=n.p[1]-A[1],z=n.p[2]-A[2],D=a*a+b*b+c*c+1e-18;
  let t=clamp((x*a+y*b+z*c)/D,0,1);
  let safe=Math.min(shape[2]+radius,Math.hypot(x-t*a,y-t*b,z-t*c));
  x+=n.d[0];y+=n.d[1];z+=n.d[2];t=clamp((x*a+y*b+z*c)/D,0,1);
  x-=t*a;y-=t*b;z-=t*c;
  let l=Math.sqrt(x*x+y*y+z*z);
  if(l<safe-1e-7&&l>1e-8){let m=safe/l-1;g.contacts++;n.d[0]+=x*m;n.d[1]+=y*m;n.d[2]+=z*m}
 }
 // Refit an upper envelope of the moving collar and sleeve tops in the
 // head neighbourhood. It catches thin corners missed by a capsule.
 const surface=select(['0937','0938','0939','0943','0954','0958'],(x,y,z)=>z>1.256);
 const grid=new Int32Array(32*32),next=new Int32Array(surface.length),rise=new Float64Array(num),lift=new Float64Array(num);
 const release=new Float64Array(num),softLine=new Float64Array(num);
 const locks=[];each(hair,(i,x,y,z)=>{if(z<1.537)locks.push([i,(Math.atan2(y-.016,x)/6.28318530718+1)*num,s((1.537-z)/.104)])});
 const xi=q=>Math.floor(q*62.5)+16;
 function collar(x,stat,h,reset){
  grid.fill(-1);rise.fill(0);softLine.fill(0);
  let highest=-100;
  for(let k=0;k<surface.length;k++){
   let i=surface[k];if(x[i+2]<neck[2]-.12)continue;
   let a=xi(x[i]-neck[0]),b=xi(x[i+1]-neck[1]);
   if(a<0||b<0||a>=32||b>=32)continue;
   let c=a*32+b;next[k]=grid[c];grid[c]=k;highest=Math.max(highest,x[i+2])
  }
  for(let k=0;k<locks.length;k++){
   const e=locks[k],i=e[0],z=x[i+2];
   if(z>highest+.013)continue;
   const X=x[i],Y=x[i+1],a=xi(X-neck[0]),b=xi(Y-neck[1]);
   if(a<2||b<2||a>29||b>29)continue;
   let d=0,q=0;
   for(let j=a-2;j<=a+2;j++)for(let l=b-2;l<=b+2;l++){
    for(let m=grid[j*32+l];m>=0;m=next[m]){
     let v=surface[m],dx=x[v]-X,dy=x[v+1]-Y,r=dx*dx+dy*dy;
     if(r<.00024)d=Math.max(d,x[v+2]+.0065-z-48*r);
     if(r<.00081)q=Math.max(q,x[v+2]+.009-z-16*r)
    }
   }
   if(q>.000001){let a=Math.floor(e[1])%num;q=Math.min(.026,q/Math.max(.42,e[2]));
    softLine[a]=Math.max(softLine[a],q);softLine[(a+1)%num]=Math.max(softLine[(a+1)%num],q)}
   if(d>.000001){stat.contacts++;let a=Math.floor(e[1])%num;d=Math.min(.029,d/Math.max(.42,e[2]));
    rise[a]=Math.max(rise[a],d);rise[(a+1)%num]=Math.max(rise[(a+1)%num],d)}
  }
  for(let j=0;j<num;j++){
   const target=Math.max(rise[j],.47*rise[(j+1)%num],.47*rise[(j+num-1)%num]);
   // The wide field previews the approach of a shoulder. The narrow field
   // remains the geometric lower bound as the cloth reaches the strand.
   let guide=Math.max(target,.72*softLine[j],.33*softLine[(j+1)%num],.33*softLine[(j+num-1)%num]);
   if(reset){release[j]=0;lift[j]=target}
   else{
    const w=guide>lift[j]?54:24;
    release[j]=(release[j]+h*w*w*(guide-lift[j]))/(1+1.59*h*w+h*h*w*w);
    const low=Math.max(0,target-.0024),trial=lift[j]+h*release[j];
    if(trial<low)release[j]=Math.max(.24*release[j],0);
    lift[j]=Math.max(low,Math.min(.029,trial))
   }
   stat.maxMM=Math.max(stat.maxMM,1000*lift[j])
  }
  for(let e of locks){let a=Math.floor(e[1]),t=e[1]-a;
   x[e[0]+2]+=e[2]*(lift[a%num]*(1-t)+lift[(a+1)%num]*t)
  }
 }
 function step(x,h,wind,reset){
  for(let j=0;j<bound.length;j++){const b=bound[j];center(x,b.ids,b.p)}

  let report={hair:{contacts:0,maxMM:0},wing:{contacts:0,maxMM:0}};
  for(let g of groups){
   g.contacts=0;for(let n of g.nodes)center(x,n.ids,n.p);
   predict(g.mid,g,h,wind,reset,.48);predict(g.tip,g,h,wind,reset,1)
  }
  for(let g of groups){
   for(let j=0;j<3;j++){
    lengthConstraint(g.root,g.mid,0,h,.000046);
    lengthConstraint(g.mid,g.tip,.31,h,.000064);
    if(g.type==='hair'){
     for(let c of shoulders)project(g,g.tip,c,.027);
     for(let c of arms)project(g,g.tip,c,.027)
    }else if(g.type==='wing'){
     for(let c of torso){project(g,g.mid,c,.023);project(g,g.tip,c,.028)}
     for(let c of arms){project(g,g.mid,c,.032);project(g,g.tip,c,.038)}
    }
   }
   let stat=report[g.type];stat.contacts+=g.contacts;
   for(let n of [g.mid,g.tip]){
    cap(n.d,g.limit*(n===g.mid?.57:1));stat.maxMM=Math.max(stat.maxMM,len(n.d)*1000);
    for(let j=0;j<3;j++)n.v[j]=reset?0:clamp((n.d[j]-n.prev[j])/h,-1.4,1.4)
   }
   if(g.idx)for(let j=0;j<g.idx.length;j++){
    let i=g.idx[j],a=g.a[j],b=g.b[j],m=g.mid.d,t=g.tip.d;
    x[i]+=a*m[0]+b*t[0];x[i+1]+=a*m[1]+b*t[1];x[i+2]+=a*m[2]+b*t[2]
   }
  }
  for(let k=0;k<hairMap.length;k++){
   let e=hairMap[k],i=e[0],l=e[1],r=e[2],u=e[3],t=e[4],a=2*t*(1-t),b=t*t;
   for(let j=0;j<3;j++)x[i+j]+=(1-u)*(a*l.mid.d[j]+b*l.tip.d[j])+u*(a*r.mid.d[j]+b*r.tip.d[j])
  }
  collar(x,report.hair,h,reset);
  return report
 }
 return {step,groups}
}
