/* Keep the two feather mounts on the outer coat. Fit the coat projection in the
   wearer's own lateral/back plane; all veins, outlines and vane share one field. */
function makeMount63(parts,rest,tri){
 let ids={},metal=[],groups=[[],[]],samples=[[],[]],supports=[[],[]],spans=[],coat=[];
 const weight=new Float32Array(rest.length/3),side=new Int8Array(weight.length).fill(-1);
 for(let [name,i,j] of parts){
  let k=name.split(' / ')[1]?.split('.')[0];if(!k)continue;
  ids[k]=[i,j];
  if(+k<610||+k>843||!Number.isFinite(+k))continue;
  const a=+k<727?0:1,seat=[610,611,727,728].includes(+k);
  for(let r=i;r<j;r++){
   let dist=Math.hypot(Math.abs(rest[3*r])-.088,rest[3*r+1]-.063,rest[3*r+2]-1.093);
   if(seat)supports[a].push(r*3);
   let t=Math.min(1,Math.max(0,(.245-dist)/.155));
   if(t===0)continue;
   weight[r]=seat?.87:t*t*(3-2*t);
   groups[a].push(r);
   if(!seat&&dist<.13){samples[a].push(r*3);side[r]=a}
  }
 }
 const [L,H]=ids['0940'];
 for(let i=0;i<tri.length;i+=3){
  let r=tri[i];if(r<L||r>=H)continue;
  let j=r*3,k=tri[i+1]*3,l=tri[i+2]*3;
  if(rest[j+1]<-.019||rest[j+2]<.909||rest[j+2]>1.177)continue;
  coat.push(j,k,l)
 }
 let last=[0,0],velocity=[0,0],pos=new Float32Array(rest.length),wires=[];
 for(let i=0;i<tri.length;i+=3){
  let a=tri[i],b=tri[i+1],c=tri[i+2];if(side[a]<0||side[b]<0||side[c]<0)continue;
  wires.push([a*3,b*3,c*3,side[a]])
 }
 const flat=Array.from(new Set(coat));
 function step(x,h,wind,reset){
  let ax=0,ay=0;for(let s=0;s<2;s++){
   let q=supports[s],d=(2*s-1)/q.length;
   for(let j=0;j<q.length;j++){ax+=x[q[j]]*d;ay+=x[q[j]+1]*d}
  }
  let r=Math.hypot(ax,ay)||1;ax/=r;ay/=r;
  for(let i of flat){pos[i]=x[i]*ax+x[i+1]*ay;pos[i+1]=x[i+1]*ax-x[i]*ay;pos[i+2]=x[i+2]}
  let total=[0,0],count=0;
  const refs=[[],[]];
  for(let s=0;s<2;s++){
   const q=samples[s];for(let i of q){
    pos[i]=x[i]*ax+x[i+1]*ay;pos[i+1]=x[i+1]*ax-x[i]*ay;pos[i+2]=x[i+2];
    refs[s].push(pos[i],pos[i+1],pos[i+2])
   }
  }
  for(let i=0;i<wires.length;i++){
   const u=wires[i],j=u[0],k=u[1],l=u[2],f=refs[u[3]];
   if(Math.abs(pos[j+2]-pos[k+2])<.012&&Math.abs(pos[j]-pos[k])<.012)continue;
   f.push(.5*(pos[j]+pos[k]),.5*(pos[j+1]+pos[k+1]),.5*(pos[j+2]+pos[k+2]))
  }
  for(let q=0;q<coat.length;q+=3){
   let i=coat[q],j=coat[q+1],k=coat[q+2];
   let a=pos[i],b=pos[i+1],c=pos[i+2],X=pos[j]-a,Z=pos[j+2]-c,Y=pos[k]-a,W=pos[k+2]-c,den=X*W-Y*Z;
   if(Math.abs(den)<1e-9)continue;
   let lo=Math.min(a,pos[j],pos[k]),hi=Math.max(a,pos[j],pos[k]),bottom=Math.min(c,pos[j+2],pos[k+2]),top=Math.max(c,pos[j+2],pos[k+2]);
   for(let s=0;s<2;s++){
    let f=refs[s];for(let z=0;z<f.length;z+=3){
     let t=f[z],v=f[z+2];if(t<lo||t>hi||v<bottom||v>top)continue;
     let m=((t-a)*W-(v-c)*Y)/den,n=(X*(v-c)-Z*(t-a))/den;
     if(m<0||n<0||m+n>1)continue;
     let shift=b+(pos[j+1]-b)*m+(pos[k+1]-b)*n-f[z+1]+.0023;
     if(shift>0){count++;total[s]=Math.max(total[s],shift)}
    }
   }
  }
  for(let s=0;s<2;s++){
   // Track the surface rather than responding to each switch of the
   // extremal triangle. Keep the projection floor inside the 2.3 mm reserve.
   const need=Math.min(.036,total[s]),w=need>last[s]?54:26;
   velocity[s]=reset?0:(velocity[s]+h*w*w*(need-last[s]))/(1+1.85*h*w+h*h*w*w);
   const trial=last[s]+h*velocity[s],u=last[s]=reset?need:Math.min(.036,Math.max(0,need-.0013,trial));
   if(u>trial)velocity[s]=Math.max(velocity[s],0)
   for(let j of groups[s]){let d=weight[j]*u;x[3*j]-=ay*d;x[3*j+1]+=ax*d}
  }
  return {contacts:count,maxMM:1000*Math.max(...last)}
 }
 return {step}
}
