/* Keep the two feather mounts on the outer coat. Fit the coat projection in the
   wearer's own lateral/back plane; all veins, outlines and vane share one field. */
function makeMount63(parts,rest,tri){
 let groups=[[],[]],supports=[[],[]],coat=[],L,H;
 const sampled=[],blend=new Float32Array(rest.length/3);
 const weight=new Float32Array(rest.length/3),side=new Int8Array(weight.length).fill(-1);
 for(let [name,i,j] of parts){
  let k=name.split(' / ')[1]?.split('.')[0];if(!k)continue;
  if(k=='0940'){L=i;H=j}
  if(+k<610||+k>843||!Number.isFinite(+k))continue;
  const a=+k<727?0:1,seat=[610,611,727,728].includes(+k);
  for(let r=i;r<j;r++){
   let dist=Math.hypot(Math.abs(rest[3*r])-.088,rest[3*r+1]-.063,rest[3*r+2]-1.093);
   if(seat)supports[a].push(r*3);
   const smooth=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
   const top=smooth((dist-.084)/.152);
   weight[r]=seat?.87:1-top;
   blend[r]=seat?0:top*(1-.7*smooth((dist-.32)/.26));
   groups[a].push(r);
   if(!seat&&dist<.44&&Math.abs(rest[r*3])<.315&&rest[r*3+2]>.689){
    const g=(+k-(a?729:612))%23;
    if(dist<.13||g===0||g===1||g===2||g>=21){sampled.push(r);side[r]=a}
   }
  }
 }

 for(let i=0;i<tri.length;i+=3){
  let r=tri[i];if(r<L||r>=H)continue;
  let j=r*3,k=tri[i+1]*3,l=tri[i+2]*3;
  if(rest[j+1]<-.019||rest[j+2]<.75||rest[j+2]>1.177)continue;
  coat.push(j,k,l)
 }
 // The lower shafts clear a different part of the rear panel during a step.
 // V65 resolves two smoothly blended degrees of freedom per side. The roots
 // follow the mount, the outer vane follows the local support of the skirt.
 const last=new Float64Array(4),speed=new Float64Array(4),pos=new Float32Array(rest.length);
 const links=[];
 for(let i=0;i<tri.length;i+=3){
  let a=tri[i],b=tri[i+1],c=tri[i+2];if(side[a]<0||side[b]<0||side[c]<0)continue;
  for(const [u,v] of [[a,b],[b,c],[c,a]]){
   if(u<v&&Math.hypot(rest[3*u+2]-rest[3*v+2],rest[3*u]-rest[3*v])>.014)links.push(u,v)
  }
 }
 const flat=Int32Array.from(new Set(coat)),capacity=sampled.length+links.length/2;
 const grid=new Int32Array(48*48),next=new Int32Array(capacity),cloud=new Float32Array(capacity*6);
 const target=new Float64Array(capacity);
 const cell=v=>Math.max(0,Math.min(47,Math.floor(v*42)+24));
 function step(x,h,wind,reset){
  let ax=0,ay=0;for(let s=0;s<2;s++){
   let q=supports[s],d=(2*s-1)/q.length;
   for(let j=0;j<q.length;j++){ax+=x[q[j]]*d;ay+=x[q[j]+1]*d}
  }
  let r=Math.hypot(ax,ay)||1;ax/=r;ay/=r;
  for(let i of flat){pos[i]=x[i]*ax+x[i+1]*ay;pos[i+1]=x[i+1]*ax-x[i]*ay;pos[i+2]=x[i+2]}
  grid.fill(-1);target.fill(0);
  let n=0,count=0,peak=0;
  function marker(i,j){
   const k=n*6,px=(x[i*3]+x[j*3])*.5,py=(x[i*3+1]+x[j*3+1])*.5;
   cloud[k]=px*ax+py*ay;cloud[k+1]=py*ax-px*ay;cloud[k+2]=(x[i*3+2]+x[j*3+2])*.5;
   cloud[k+3]=(weight[i]+weight[j])*.5;cloud[k+4]=(blend[i]+blend[j])*.5;cloud[k+5]=side[i];
   const slot=cell(cloud[k])*48+cell(cloud[k+2]-.915);
   next[n]=grid[slot];grid[slot]=n++;
  }
  for(const i of sampled)marker(i,i);
  for(let i=0;i<links.length;i+=2)marker(links[i],links[i+1]);
  for(let q=0;q<coat.length;q+=3){
   let i=coat[q],j=coat[q+1],k=coat[q+2];
   let a=pos[i],b=pos[i+1],c=pos[i+2],X=pos[j]-a,Z=pos[j+2]-c,Y=pos[k]-a,W=pos[k+2]-c,den=X*W-Y*Z;
   if(Math.abs(den)<1e-9)continue;
   let lo=cell(Math.min(a,pos[j],pos[k])),hi=cell(Math.max(a,pos[j],pos[k])),bottom=cell(Math.min(c,pos[j+2],pos[k+2])-.915),top=cell(Math.max(c,pos[j+2],pos[k+2])-.915);
   for(let r=lo;r<=hi;r++)for(let p=bottom;p<=top;p++)for(let f=grid[48*r+p];f>=0;f=next[f]){
    const w=6*f,t=cloud[w],v=cloud[w+2];
    let m=((t-a)*W-(v-c)*Y)/den,nn=(X*(v-c)-Z*(t-a))/den;
    if(m<0||nn<0||m+nn>1)continue;
    let shift=b+(pos[j+1]-b)*m+(pos[k+1]-b)*nn-cloud[w+1]+.0031+.0091*cloud[w+4];
    if(shift>target[f]){target[f]=shift;count++}
   }
  }
  const need=[0,0,0,0];
  function integrate(s){
   let d=Math.min(s<2?.048:.105,need[s]),w=d>last[s]?54:26;
   speed[s]=reset?0:(speed[s]+h*w*w*(d-last[s]))/(1+1.85*h*w+h*h*w*w);
   const trial=last[s]+h*speed[s],u=last[s]=reset?d:Math.max(0,d-.0011,trial);
   if(u>trial)speed[s]=Math.max(speed[s],0);
   peak=Math.max(peak,u)
  }
  for(let f=0;f<n;f++)if(target[f]>0){
   const k=f*6,s=cloud[k+5],a=cloud[k+3];
   if(a>=.84)need[s]=Math.max(need[s],target[f]/a)
  }
  integrate(0);integrate(1);
  for(let f=0;f<n;f++)if(target[f]>0){
   const k=f*6,s=cloud[k+5],b=cloud[k+4];
   if(b>.12)need[s+2]=Math.max(need[s+2],(target[f]-cloud[k+3]*last[s])/b)
  }
  integrate(2);integrate(3);
  for(let s=0;s<2;s++)for(let j of groups[s]){
   let d=weight[j]*last[s]+blend[j]*last[s+2];x[3*j]-=ay*d;x[3*j+1]+=ax*d
  }
  return {contacts:count,maxMM:1000*peak}
 }
 return {step}
}
