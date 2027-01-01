const pi=Math.PI, tau=2*pi, sin=Math.sin, cos=Math.cos, clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
const ident=()=>[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1];
function mul(a,b){
    const r=Array(16);
    for(let k=0;k<16;k++){
        const i=k%4,j=k-i;
        r[k]=a[i]*b[j]+a[i+4]*b[j+1]+a[i+8]*b[j+2]+a[i+12]*b[j+3];
    }return r;
}
function rotate([x,y,z],rx=0,ry=0,rz=0,dz=0){
    let a=cos(rx),b=sin(rx),c=cos(ry),d=sin(ry),e=cos(rz),f=sin(rz);
    let m=[c*e,c*f,-d,0,e*d*b-f*a,f*d*b+e*a,c*b,0,e*d*a+f*b,f*d*a-e*b,c*a,0,0,0,0,1];
    m[12]=x-x*m[0]-y*m[4]-z*m[8];
    m[13]=y-x*m[1]-y*m[5]-z*m[9];
    m[14]=z-x*m[2]-y*m[6]-z*m[10]+dz;
    return m;
}
const ease=x=>.5-.5*cos(pi*clamp(x,0,1));

const mix=(a,b,t)=>a+(b-a)*t;
function track(t,...k){
    if(t<=k[0])return k[1];
    for(let i=2;i<k.length;i+=2){
        if(t>k[i])continue;
        let h=k[i]-k[i-2],u=(t-k[i-2])/h,a=k[i-1],b=k[i+1];
        // Monotone Hermite tangents allow a moving hold without overshoot at reversals.
        function tangent(j){
            if(j===0||j+2>=k.length)return 0;
            let v=(k[j+1]-k[j-1])/(k[j]-k[j-2]),w=(k[j+3]-k[j+1])/(k[j+2]-k[j]);
            return v*w<=0?0:2*v*w/(v+w);
        }
        return mix(a,b,u*u*(3-2*u))+h*u*(1-u)*((1-u)*tangent(i-2)-u*tangent(i));
    }
    return k[k.length-1];
}
function eyelids(t,events,relax){
    return [1,-1].map(s=>{
        let v=relax;
        for(const [start,down=.085,hold=.042,up=.167,amount=1] of events){
            let x=t-start-.004*s, bottom=down+hold;
            if(x<0||x>bottom+up)continue;
            let w=x<=down ? ease(x/down) : x<bottom ? 1 : 1-ease(Math.pow((x-bottom)/up,.79));
            v=Math.max(v,mix(relax,amount,w));
        }
        return clamp(v,0,1);
    });
}


export {pi,tau,cos,sin,clamp,ident,mul,rotate,ease,mix,track,eyelids}
