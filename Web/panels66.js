// Contact allowance of the overlaid side panels. Segment lengths are unchanged:
// both narrow overlays slide as a unit along the current drape's outer normal.
function makePanels66(parts,rest,tri){
 const range={},tuck=[],base=[],leg=[],all=[],surface=[];
 const smooth=t=>(t=Math.max(0,Math.min(1,t)),t*t*(3-2*t));
 for(let [name,a,b] of parts){
  let k=name.split(" / ")[1]?.split(".")[0];
  if(k==='Cascade'||k==='Middle'||k==='Turn'){
   range[k]=[a,b];
   for(let i=a;i<b;i++)all.push(i);
  }
  if(k==='0972'||k==='0973')for(let i=a*3;i<b*3;i+=3){
   const x=rest[i],y=rest[i+1],z=rest[i+2];
   if(k==='0972'){
    if(x>.025&&x<.16){
     if(z>.825&&z<.892)base.push(i);
     if(z>.63&&z<.68)leg.push(i);
    }
   }else{
    const g=smooth((.094-Math.abs(Math.abs(x)-.08))/.072)*smooth((-.025-y)/.041)*smooth((1.016-z)/.053)*smooth((z-.872)/.054);
    if(g)tuck.push([i,g]);
   }
  }
 }
 const [a,b]=range.Cascade,[c,d]=range.Middle,[e,f]=range.Turn;
 for(let i=0;i<tri.length;i+=3)if(tri[i]>=a&&tri[i]<b)surface.push(tri[i],tri[i+1],tri[i+2]);
 const W=64,S=1/.009,U=new Float32Array(f-a),V=new Float32Array(f-a),Z=new Float32Array(f-a),cells=new Int32Array(W*W),next=new Int32Array(f-a);
 const mean=(v,g,k)=>{let s=0;for(let i of g)s+=v[i+k];return s/g.length};
 let offset=0;
 return (v,h,reset)=>{
  const lift=(mean(v,base,1)-mean(v,leg,1)),rise=(mean(v,base,2)-mean(v,leg,2));
  const flex=smooth(lift/Math.max(.0001,Math.hypot(lift,rise)));
  // Preserve the small allowance between the lining and outer shorts as the
  // hip crease turns upwards. This tuck is confined to the inside of the lining.
  const slack=.00055*smooth((flex-.75)/.23);
  if(slack>0)for(let [i,g] of tuck)v[i+2]+=g*slack;
  const nx=.45,ny=-.9,nz=.22+.68*flex,len=Math.hypot(nx,ny,nz),k=Math.hypot(nx,ny);
  const x=nx/len,y=ny/len,z=nz/len,ux=-ny/k,uy=nx/k,vx=-uy*z,vy=ux*z,vz=k/len;
  const ox=v[c*3],oy=v[c*3+1],oz=v[c*3+2];cells.fill(-1);
  for(let j=0;j<all.length;j++){
   const i=all[j],m=i-a,r=i*3,dx=v[r]-ox,dy=v[r+1]-oy,dz=v[r+2]-oz;
   const u=U[m]=16+S*(ux*dx+uy*dy),w=V[m]=54+S*(vx*dx+vy*dy+vz*dz);
   Z[m]=x*dx+y*dy+z*dz;
   if(i<c||u<0||u>=W||w<0||w>=W)continue;
   const index=(u|0)+W*(w|0);next[m]=cells[index];cells[index]=m;
  }
  let pressure=0;
  for(let j=0;j<surface.length;j+=3){
   const p=surface[j]-a,q=surface[j+1]-a,t=surface[j+2]-a;
   const u=U[p],w=V[p],minU=Math.max(0,Math.floor(Math.min(u,U[q],U[t]))),maxU=Math.min(W-1,Math.floor(Math.max(u,U[q],U[t])));
   const minV=Math.max(0,Math.floor(Math.min(w,V[q],V[t]))),maxV=Math.min(W-1,Math.floor(Math.max(w,V[q],V[t])));
   if(minU>maxU||minV>maxV)continue;
   const du=U[q]-u,dv=V[q]-w,eu=U[t]-u,ev=V[t]-w,det=du*ev-dv*eu;
   if(Math.abs(det)<1e-9)continue;
   for(let r=minV;r<=maxV;r++)for(let s=minU;s<=maxU;s++)for(let m=cells[r*W+s];m>=0;m=next[m]){
    const dx=U[m]-u,dy=V[m]-w,alpha=(dx*ev-dy*eu)/det;
    if(alpha<0||alpha>1)continue;
    const beta=(dy*du-dx*dv)/det;
    if(beta<0||alpha+beta>1)continue;
    pressure=Math.max(pressure,.0013+Z[p]+alpha*(Z[q]-Z[p])+beta*(Z[t]-Z[p])-Z[m]);
   }
  }
  offset=Math.min(.006,Math.max(pressure,reset?0:offset*Math.exp(-20*h)));
  if(offset<.000001){offset=0;return 0}
  for(const [lo,hi] of [range.Middle,range.Turn])for(let i=lo*3;i<hi*3;i+=3){v[i]+=x*offset;v[i+1]+=y*offset;v[i+2]+=z*offset}
  return offset*1000;
 }
}
