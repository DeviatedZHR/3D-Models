/* V65: constrained displacement field for the layered skirt. SI units.
 * Posed stretch and bend, XPBD compliance (Macklin et al.) and unilateral
 * contact. Adapted from the project's adapt_proxy61 and B1 body topology.
 * Anchors and collision geometry are reconstructed at each call. No clip ids.
 */
function makeDress63(parts,rest,tri=null){
  const M=16,N=M*3,D=N*3,rate=120,tau=Math.PI*2;
  const vec=n=>new Float64Array(n), sat=v=>v<0?0:v>1?1:v;
  const ids={};
  for (let [n,i,j] of parts) {
    let k=n.startsWith("B1 / Dress")?"Dress":n.startsWith("S1 / ")?"Trim":n.split(" / ")[1]?.split(".")[0];
    if(k)ids[k]=[i*3,j*3];
  }
  const cloth=["Dress","Trim","0940","Cascade","Middle","Turn","0953"];
  // The inner lining is already flush with the torso. Give the outer
  // white cloth a thin symmetric allowance at the waist transition.
  const waist=[],allow=[];
  for(let i=ids.Dress[0];i<ids.Dress[1];i+=3){
    const u=(rest[i+2]-1.13)/.051;
    if(Math.abs(u)<1){waist.push(i);allow.push(.00032/.104*(1-u*u)**2)}
  }
  const near=(name,x,y,z)=>{
    const [a,b]=ids[name]; let d=1e8,j=-1;
    for(let i=a;i<b;i+=3){
      const r=(rest[i]-x)**2+(rest[i+1]-y)**2+(rest[i+2]-z)**2;
      if(r<d){d=r;j=i}
    }
    return j;
  };
  // The inner contact surface is only 22 microns under the thin upper
  // bodice in places. Quantisation of both meshes can exhaust that gap.
  // Add a sub-pixel inward skin allowance following current area-weighted
  // normals. The shared 0009/0972 neck ring remains exactly welded.
  const skin=[],offset=[],tris=[],origin=ids["0972"][0],top=ids["0972"][1];
  const norm=vec(top-origin);
  if(tri){
    for(let i=origin;i<top;i+=3){
      const x=rest[i],y=rest[i+1],z=rest[i+2];
      if(z<=1.20||Math.abs(x)>=.131)continue;
      if(z>1.41){
        const j=near("0009",x,y,z);
        if((rest[j]-x)**2+(rest[j+1]-y)**2+(rest[j+2]-z)**2<4.e-8)continue;
      }
      skin.push(i);offset.push(.000095*Math.min(1,(z-1.2)/.035,(.131-Math.abs(x))/.024));
    }
    for(let k=0;k<tri.length;k+=3){
      const i=3*tri[k],j=3*tri[k+1],l=3*tri[k+2];
      if(i<origin||i>=top||Math.max(rest[i+2],rest[j+2],rest[l+2])<1.2)continue;
      tris.push(i,j,l);
    }
  }
  function liningSkin(v){
    norm.fill(0);
    for(let k=0;k<tris.length;k+=3){
      const i=tris[k],j=tris[k+1],l=tris[k+2];
      const ax=v[j]-v[i],ay=v[j+1]-v[i+1],az=v[j+2]-v[i+2];
      const bx=v[l]-v[i],by=v[l+1]-v[i+1],bz=v[l+2]-v[i+2];
      const x=ay*bz-az*by,y=az*bx-ax*bz,z=ax*by-ay*bx;
      for(let p=k;p<k+3;p++){
        const h=tris[p]-origin;norm[h]+=x;norm[h+1]+=y;norm[h+2]+=z;
      }
    }
    for(let k=0;k<skin.length;k++){
      const i=skin[k],j=i-origin,x=norm[j],y=norm[j+1],z=norm[j+2];
      const d=offset[k]/Math.sqrt(x*x+y*y+z*z+1.e-27);
      v[i]-=d*x;v[i+1]-=d*y;v[i+2]-=d*z;
    }
  }
  // 12 landmarks per thigh section. Include the posterior leg surface,
  // excluding hands, whose Z range overlaps the thigh in the bind pose.
  const marks=[];
  for(let s of [1,-1])for(let [x,y,z,w,h] of [[.084,-.003,.67,.055,.056],[.085,.001,.864,.073,.089]]){
    for(let k=0;k<12;k++){
      let a=k*tau/12;marks.push(near("0972",s*x+w*Math.cos(a),y+h*Math.sin(a),z));
    }
  }
  const limbs=vec(12),axis=vec(14);
  function legs(x){
    limbs.fill(0);
    for(let i=0;i<48;i++)for(let j=0;j<3;j++)limbs[3*(i/12|0)+j]+=x[marks[i]+j]/12;
    const a=limbs[3]-limbs[9],b=limbs[4]-limbs[10],c=limbs[5]-limbs[11];
    for(let u=0;u<2;u++){
      let i=u*6,j=u*7;
      let l=limbs[i+3]-limbs[i],m=limbs[i+4]-limbs[i+1],n=limbs[i+5]-limbs[i+2];
      let ox=m*c-n*b,oy=n*a-l*c,oz=l*b-m*a;
      let inv=1/Math.sqrt(ox*ox+oy*oy+oz*oz+1e-10);
      axis[j]=l;axis[j+1]=m;axis[j+2]=n;axis[j+3]=1/(l*l+m*m+n*n+1e-10);
      axis[j+4]=ox*inv;axis[j+5]=oy*inv;axis[j+6]=oz*inv;
    }
  }
  // Coordinates on a common skirt chart. A smooth warp is shared at
  // physically adjacent seams, including the trim, pleats and blue overcoat.
  const vid=[],left=[],right=[],wa=[],wb=[],wc=[],wd=[],iw=[];
  let inside=0;
  const anchors=new Int32Array(N),best=vec(N);best.fill(1e5);
  for(const name of cloth){
    const [a,b]=ids[name];
    for(let i=a;i<b;i+=3){
      let z=rest[i+2];if(z>1.01)continue;
      let x=rest[i],y=(rest[i+1]+.03)*1.45;
      const t=(Math.atan2(y,x)/tau+1)*M%M;
      if(name==="Dress"){
        for(let k=0;k<N;k++){
          let an=Math.abs(t-k%M);an=Math.min(an,M-an);
          let d=(an*.08)**2+(z-(k<M?.966:k<2*M?.876:.794))**2;
          if(d<best[k]){best[k]=d;anchors[k]=i}
        }
      }
      if(z>=.965)continue;
      let f=t%1,s=sat((.965-z)/.181);
      // Quadratic Bezier along each gore. The first row follows the authored waist.
      let mid=2*s*(1-s),hem=s*s;
      vid.push(i);left.push(3*(M+Math.floor(t)));right.push(3*(M+(Math.floor(t)+1)%M));
      wa.push(mid*(1-f));wb.push(mid*f);wc.push(hem*(1-f));wd.push(hem*f);
      iw.push(1/(1e-9+(.60*mid*mid+hem*hem)*((1-f)**2+f*f)));
    }
    if(name==="Dress")inside=vid.length;
  }
  // Nearest lining samples in material coordinates. The clearance reserve
  // covers coarser triangulation between neighboring sample locations.
  const lining=new Int32Array(inside),stuck=vec(vid.length),free=vec(vid.length);
  for(let k=0;k<vid.length;k++){
    let w=sat((rest[vid[k]+2]-.798)/.079);
    // The trailing edge also loses free travel when supported from below.
    // Use one continuous posterior field for both the lining and coat.
    let rear=sat((rest[vid[k]+1]-.009)/.083);
    stuck[k]=1-(1-w*w*(3-2*w))*(1-.91*rear*rear*(3-2*rear));
  }
  for(let k=0;k<inside;k++){
    const i=vid[k];
    if(rest[i+2]>.815)lining[k]=near("0973",rest[i],rest[i+1],rest[i+2]);
  }
  const nodes=vec(D),src=vec(D),old=vec(D),delta=vec(D),vel=vec(D),prev=vec(D),anchorVel=vec(D),anchorAcc=vec(D),force=vec(D),mass=vec(N);
  const ei=[],ej=[],comp=[];
  for(let i=M;i<N;i++){
    let k=(i/M|0)*M;mass[i]=i<2*M?.60:1.;
    for(let [off,layer,C] of [[1,k,.00034],[2,k,.0018],[0,k-M,.00023],[1,k-M,.00080],[-1,k-M,.00080]]){
      ei.push(i);ej.push(layer+(i+off+M)%M);comp.push(C);
    }
  }
  const edges=ei.length,lambda=vec(edges),length=vec(edges),bend=vec(3*M);
  const stats={contacts:0,maxMM:0,penetrationMM:0,preMM:0,correctionMM:0,particles:N,links:edges,samples:inside};
  let init=false;
  const row=3*M;
  function contact(x,project){
    let maxGap=0;
    for(let k=0;k<inside;k++){
      const i=vid[k],a=left[k],b=right[k],f=free[k],A=wa[k]*f,B=wb[k]*f,C=wc[k]*f,E=wd[k]*f;
      if(A+B+C+E<.12)continue;
      let px=x[i]+A*delta[a]+B*delta[b]+C*delta[a+row]+E*delta[b+row],
          py=x[i+1]+A*delta[a+1]+B*delta[b+1]+C*delta[a+row+1]+E*delta[b+row+1],
          pz=x[i+2]+A*delta[a+2]+B*delta[b+2]+C*delta[a+row+2]+E*delta[b+row+2];
      const line=lining[k];
      if(line){
        const j=rest[i]>0?3:9;
        const qx=x[line]-limbs[j],qy=x[line+1]-limbs[j+1],qz=x[line+2]-limbs[j+2];
        const d=1/Math.sqrt(qx*qx+qy*qy+qz*qz+1e-12);
        const signed=((x[i]-x[line])*qx+(x[i+1]-x[line+1])*qy+(x[i+2]-x[line+2])*qz)*d;
        const gap=-((px-x[i])*qx+(py-x[i+1])*qy+(pz-x[i+2])*qz)*d-Math.max(.00022,.46*signed);
        if(gap>maxGap)maxGap=gap;
        if(project&&gap>.000005){
          const amount=gap*1.04*iw[k]*d/(f*f);stats.contacts++;
          for(let g=0;g<3;g++){
            let c=amount*(g===0?qx:g===1?qy:qz);
            delta[a+g]+=.60*A*c;delta[b+g]+=.60*B*c;delta[a+row+g]+=C*c;delta[b+row+g]+=E*c;
          }
        }
      }
      for(let u=0;u<2;u++){
        const h=6*u,j=7*u,x0=px-limbs[h],y0=py-limbs[h+1],z0=pz-limbs[h+2];
        const l=axis[j],m=axis[j+1],n=axis[j+2],t=sat((x0*l+y0*m+z0*n)*axis[j+3]);
        let rx=x0-l*t,ry=y0-m*t,rz=z0-n*t;
        const sq=rx*rx+ry*ry+rz*rz;
        if(sq>.0108)continue;
        // Dynamic elliptic cross-section, including the extra depth over the hips.
        const X=axis[j+4],Y=axis[j+5],Z=axis[j+6],w=1+.16*t;
        const d=rx*X+ry*Y+rz*Z,grad=d*(1-1/(w*w)),radius=.058+.022*t;
        const q=sq-d*grad;
        if(q>=radius*radius)continue;
        const gap=radius-Math.sqrt(Math.max(0,q));
        if(gap>maxGap)maxGap=gap;
        if(!project||gap<.000005)continue;
        rx-=grad*X;ry-=grad*Y;rz-=grad*Z;
        const amount=Math.min(.012,gap*1.04)*iw[k]/((f*f)*Math.sqrt(rx*rx+ry*ry+rz*rz+1e-12));
        stats.contacts++;
        for(let g=0;g<3;g++){
          let c=amount*(g===0?rx:g===1?ry:rz);
          delta[a+g]+=.60*A*c;delta[b+g]+=.60*B*c;delta[a+row+g]+=C*c;delta[b+row+g]+=E*c;
        }
      }
    }
    return 1000*maxGap;
  }
  // Keep the blue outer panel outside both dark side pleats as they
  // spread over bent legs. Weights live on the material chart; the
  // direction follows the current bilateral thigh axis. Free the
  // overlapping cascade tab from the main dress at its upper fold.
  const stagger=[],tab=[];
  const smooth=t=>(t=sat(t),t*t*(3-2*t));
  for(let i=ids['0940'][0];i<ids['0940'][1];i+=3){
    const w=smooth((rest[i]-.090)/.062)*smooth((.024-rest[i+1])/.083)*smooth((1.052-rest[i+2])/.100);
    if(w>0)stagger.push(i,w);
  }
  for(let i=ids.Cascade[0];i<ids.Cascade[1];i+=3){
    const w=smooth((rest[i+2]-.995)/.06)*smooth((1.127-rest[i+2])/.04)*smooth((.135-rest[i])/.056);
    if(w>0)tab.push(i,w);
  }
  function separateLaps(x,load){
    if(load<1e-6)return;
    const dx=limbs[3]-limbs[9],dy=limbs[4]-limbs[10],r=Math.hypot(dx,dy)||1;
    const ax=dx/r,ay=dy/r;
    for(let k=0;k<stagger.length;k+=2){
      const j=stagger[k],w=load*stagger[k+1];
      x[j]+=.016*w*ax;x[j+1]+=.016*w*ay;x[j+2]+=.003*w;
    }
    for(let k=0;k<tab.length;k+=2){
      const j=tab[k],w=load*tab[k+1];
      x[j]+=.002*w*ay;x[j+1]-=.002*w*ax;x[j+2]+=.002*w;
    }
    peakLap=.0163*load;
  }
  let peakLap=0;
  function limits(){
    for(let k=M;k<N;k++){
      let j=k*3,r=delta[j]**2+delta[j+1]**2+delta[j+2]**2,R=k<2*M?.017:.030;
      if(r>R*R){
        let q=R/Math.sqrt(r);delta[j]*=q;delta[j+1]*=q;delta[j+2]*=q;
      }
    }
  }
  // Apply inertial damping to the render cage in displacement space.
  // Retain the complete contact projection afterwards. The independent
  // state avoids feeding pose quantization back into the elastic links.
  const render=vec(D),midpoint=vec(D),prediction=vec(D);
  const zero=[0,0,0],spinForce=vec(3);
  function step(x,dt,wind=zero,reset=false){
    stats.contacts=stats.preMM=stats.maxMM=stats.penetrationMM=stats.correctionMM=0;
    for(let i=0;i<N;i++){
      const j=anchors[i];src[i*3]=x[j];src[i*3+1]=x[j+1];src[i*3+2]=x[j+2];
    }
    if(reset||!init||dt>.15||!(dt>=0)){
      init=true;old.set(src);delta.fill(0);vel.fill(0);anchorVel.fill(0);anchorAcc.fill(0);render.fill(0);midpoint.fill(0);dt=0;
    }
    legs(x);
    // Bilateral thigh support immobilises the yoke progressively, keeping
    // the free edge responsive while the seat carries the compressed panels.
    const vertical=Math.max(axis[2]*Math.sqrt(axis[3]),axis[9]*Math.sqrt(axis[10]));
    let load=sat((.87-vertical)/.36);load=load*load*(3-2*load);
    for(let k=0;k<vid.length;k++)free[k]=1-load*stuck[k];
    if(dt>1e-6){
      const steps=Math.ceil(dt*rate),h=dt/steps,invh2=1/(h*h),drag=Math.exp(-11*h);
      // Filter root motion before differentiating; inertia is driven by the
      // actual animated surface, including rotation and user-retimed movement.
      const mix=1-Math.exp(-25*dt);
      for(let i=row;i<D;i++){
        if(i%3===0)rotatingFrame65(spinForce,wind,src[i]+delta[i],src[i+1]+delta[i+1],anchorVel[i]+vel[i],anchorVel[i+1]+vel[i+1]);
        const v=(src[i]-old[i])/dt,a=(v-anchorVel[i])/dt;
        anchorVel[i]=v;
        anchorAcc[i]+=mix*(Math.max(-22,Math.min(22,a))-anchorAcc[i]);
        const mr=mass[(i/3)|0];
        const air=3.4*Math.max(-.23,Math.min(.23,v));
        force[i]=mr*(wind[i%3]*(i%3===2?.52:.81)+(spinForce[i%3]-anchorAcc[i])*(i%3===2?.32:.72)-air);
      }
      for(let s=0;s<steps;s++){
        const r=(s+1)/steps;
        for(let i=0;i<D;i++)nodes[i]=old[i]+r*(src[i]-old[i]);
        prev.set(delta);
        for(let i=row;i<D;i++){
          const f=i<2*row?238:125;
          vel[i]=vel[i]*drag+h*(force[i]-f*delta[i]);delta[i]+=h*vel[i];
        }
        for(let e=0;e<edges;e++){
          const i=3*ei[e],j=3*ej[e];
          const l=nodes[i]-nodes[j],m=nodes[i+1]-nodes[j+1],n=nodes[i+2]-nodes[j+2];
          length[e]=Math.sqrt(l*l+m*m+n*n+1e-13);
        }
        lambda.fill(0);bend.fill(0);
        const ab=.00046*invh2;
        for(let iter=0;iter<3;iter++){
          for(let e=0;e<edges;e++){
            const a=ei[e],b=ej[e],i=3*a,j=3*b;
            const dx=nodes[i]-nodes[j]+delta[i]-delta[j],dy=nodes[i+1]-nodes[j+1]+delta[i+1]-delta[j+1],dz=nodes[i+2]-nodes[j+2]+delta[i+2]-delta[j+2];
            const len=Math.sqrt(dx*dx+dy*dy+dz*dz+1e-13),alpha=comp[e]*invh2;
            const l=(length[e]-len-alpha*lambda[e])/(mass[a]+mass[b]+alpha);
            lambda[e]+=l;
            const p=l*mass[a]/len,q=l*mass[b]/len;
            delta[i]+=dx*p;delta[i+1]+=dy*p;delta[i+2]+=dz*p;
            delta[j]-=dx*q;delta[j+1]-=dy*q;delta[j+2]-=dz*q;
          }
          for(let i=0;i<row;i++){
            const v=delta[i+2*row]-2*delta[i+row];
            const l=-(v+ab*bend[i])/(3.4+ab);
            bend[i]+=l;delta[i+2*row]+=l;delta[i+row]-=1.2*l;
          }
        }
        limits();
        for(let i=row;i<D;i++)vel[i]=(delta[i]-prev[i])/h;
      }
    }
    old.set(src);
    prediction.set(delta);
    const blend=1-Math.exp(-45*dt);
    for(let k=row;k<D;k++){
      midpoint[k]+=blend*(delta[k]-midpoint[k]);
      delta[k]=render[k]+blend*(midpoint[k]-render[k]);
    }
    prev.set(delta);
    stats.preMM=contact(x,false);
    if(stats.preMM>.005){
      for(let j=0;j<5;j++){
        const gap=contact(x,true);limits();
        if(gap<.008)break;
      }
      stats.penetrationMM=contact(x,false);
      for(let i=row;i<D;i+=3){
        let a=delta[i]-prev[i],b=delta[i+1]-prev[i+1],c=delta[i+2]-prev[i+2],r=a*a+b*b+c*c;
        if(r>1e-13){
          const dn=Math.min(0,(vel[i]*a+vel[i+1]*b+vel[i+2]*c)/r);
          vel[i]-=a*dn;vel[i+1]-=b*dn;vel[i+2]-=c*dn;
          stats.correctionMM=Math.max(stats.correctionMM,Math.sqrt(r)*1000);
        }
      }
    }else stats.penetrationMM=stats.preMM;
    let peak=0;
    for(let k=0;k<vid.length;k++){
      let i=vid[k],a=left[k],b=right[k],A=wa[k],B=wb[k],C=wc[k],E=wd[k],r=0;
      for(let g=0;g<3;g++){
        let shift=free[k]*(A*delta[a+g]+B*delta[b+g]+C*delta[a+row+g]+E*delta[b+row+g]);
        x[i+g]+=shift;r+=shift*shift;
      }
      if(r>peak)peak=r;
    }
    let cx=0,cy=0;
    for(let k=0;k<waist.length;k++){let i=waist[k];cx+=x[i];cy+=x[i+1]}
    cx/=waist.length;cy/=waist.length;
    for(let k=0;k<waist.length;k++){
      let i=waist[k],a=allow[k]*(x[i]-cx),b=allow[k]*(x[i+1]-cy);
      x[i]+=a;x[i+1]+=b;peak=Math.max(peak,a*a+b*b);
    }
    peakLap=0;separateLaps(x,load);peak=Math.max(peak,peakLap*peakLap);
    if(tri)liningSkin(x);
    stats.maxMM=1000*Math.sqrt(peak);
    render.set(delta);
    for(let i=row;i<D;i++)delta[i]=prediction[i]+(render[i]-prev[i]);
    limits();
    return stats;
  }
  return {step};
}
