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
