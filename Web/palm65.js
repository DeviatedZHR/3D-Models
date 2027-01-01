// Gravity settles relaxed forearms towards a real support surface.
// One rigid rotation for the whole distal arm. The shoulder remains a hard attachment.
function makePalm65(parts,rest,tri){
 const arms=[[],[]],elbow=[[],[]],tip=[[],[]],knees=[[],[]],support=new Uint8Array(rest.length/3);
 const turn=[0,0],field=new Float32Array(144*106),faces=[];
 const sat=x=>(x=Math.max(0,Math.min(1,x)),x*x*(3-2*x));
 for(const [k,l,r] of parts){
  if(k.startsWith('B1 / ')||k.startsWith('S1 / ')||/^K2 \/ (0940|Cascade|Middle|Turn)/.test(k))support.fill(1,l,r);
  const skin=k.startsWith('K2 / 0972');
  if(!skin&&!/^K2 \/ 09(35|36|38|39|41|42|55|56)/.test(k))continue;
  for(let i=l*3;i<r*3;i+=3){
   const x=Math.abs(rest[i]),z=rest[i+2],k=rest[i]>0?1:0;
   if(skin&&x<.165&&Math.abs(z-.552)<.027)knees[k].push(i);
   if(skin&&(x<.168||z<.74))continue;
   const w=sat((1.204-z)/.119);
   if(!w)continue;
   if(skin&&Math.abs(z-1.14)<.039)elbow[k].push(i);
   if(skin&&z<.92)tip[k].push(i);
   arms[k].push(i,w)
  }
 }
 for(let k=0;k<tri.length;k+=3)if(support[tri[k]]&&rest[3*tri[k]+2]<1.04)faces.push(3*tri[k],3*tri[k+1],3*tri[k+2]);
 const mean=(v,g,j)=>{let total=0;for(let i of g)total+=v[i+j];return total/g.length};
 function raster(v){
  field.fill(0);
  for(let t=0;t<faces.length;t+=3){
   const i=faces[t],j=faces[t+1],k=faces[t+2];
   const ax=250*v[i]+72,ay=-250*v[i+1]-33,az=v[i+2],bx=250*v[j]+72,by=-250*v[j+1]-33,cx=250*v[k]+72,cy=-250*v[k+1]-33;
   const x0=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),x1=Math.min(143,Math.floor(Math.max(ax,bx,cx)));
   const y0=Math.max(0,Math.ceil(Math.min(ay,by,cy))),y1=Math.min(105,Math.floor(Math.max(ay,by,cy)));
   if(x1<x0||y1<y0)continue;
   const u=bx-ax,w=by-ay,q=cx-ax,r=cy-ay,d=u*r-w*q;
   if(Math.abs(d)<1e-6)continue;
   for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
    const a=((x-ax)*r-(y-ay)*q)/d,b=(u*(y-ay)-w*(x-ax))/d;
    if(a>=0&&b>=0&&a+b<=1){
     const h=az+(v[j+2]-az)*a+(v[k+2]-az)*b,m=y*144+x;
     field[m]=Math.max(field[m],h)
    }
   }
  }
 }
 function distance(v,side,a,py,pz){
  const c=Math.cos(a),d=Math.sin(a),list=arms[side];let gap=1;
  for(let j=0;j<list.length;j+=2){
   const i=list[j],y=v[i+1]-py,z=v[i+2]-pz;
   if(y>-.078)continue;
   const col=Math.round(v[i]*250+72),row=Math.round(-(py+c*y-d*z)*250-33);
   if(row<=0||row>=105||col<=0||col>=143)continue;
   const b=row*144+col,h=Math.max(field[b],field[b-1],field[b+1],field[b-144],field[b+144]);
   gap=Math.min(gap,pz+d*y+c*z-h);
  }
  return gap
 }
 return (v,dt,reset)=>{
  const seat=sat((Math.min(-mean(v,knees[0],1),-mean(v,knees[1],1))-.336)/.040);
  if(seat===0){turn[0]=turn[1]=0;return 0}
  raster(v);
  let peak=0;
  for(let k=0;k<2;k++){
   const py=mean(v,elbow[k],1),pz=mean(v,elbow[k],2);
   const initial=distance(v,k,0,py,pz);
   const centred=sat((.227-Math.abs(mean(v,tip[k],0)))/.096);
   const w=seat*centred*sat((.111-initial)/.059)*sat((-mean(v,tip[k],1)-.215)/.099);
   let lo=initial<.0035&&seat>.1?-.044:0,hi=.252;
   if(w>0||lo<0||Math.abs(turn[k])>.00001)for(let n=0;n<7;n++){
    const m=(lo+hi)*.5;
    if(distance(v,k,m,py,pz)>.0049)lo=m;else hi=m
   }
   const target=lo<0?lo:lo*w;
   const a=turn[k]=reset?target:Math.min(lo,turn[k]+(target-turn[k])*(1-Math.exp(-12*dt)));
   if(!a)continue;
   const c=Math.cos(a),d=Math.sin(a),list=arms[k];
   for(let j=0;j<list.length;j+=2){
    const i=list[j],y=v[i+1]-py,z=v[i+2]-pz,t=list[j+1];
    v[i+1]+=t*((c-1)*y-d*z);v[i+2]+=t*(d*y+(c-1)*z)
   }
   peak=Math.max(peak,a);
  }
  return peak*180/Math.PI
 }
}
