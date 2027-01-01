import {pi,tau,cos,sin,clamp,ident,mul,rotate,ease,mix,track,eyelids} from './math.js'
// The 156 world-space samples include root travel. Never add a second position track.
export function createMotion({metadata,rigData,V:bind}){
 const palette=new Float32Array(16*metadata.bones),chainCache=new Array(metadata.bones);
 // V42 stores horizontal gaze in bilateral sparse rows. Resolve side once from bind-space X.
 const eyeSide=new Uint8Array(metadata.n)
 if(bind){
   const V=bind,xyz=new Float32Array(V.buffer,V.byteOffset,V.byteLength/4)
   for(const [name,,at,count] of rigData.faceKeys)if(name==='LookRight'||name==='LookLeft'){
    for(let j=at;j<at+count;j++){const k=rigData.ids[j];eyeSide[k]=xyz[k*9]>=0?0:1}
   }
 }
 const ranges=new Set();
 for(const k of rigData.faceKeys)for(let n=k[2];n<k[2]+k[3];n++)ranges.add(rigData.ids[n]>>8);
 const faceRanges=[];
 for(const b of [...ranges].sort((a,b)=>a-b)){
   const a=768*b,c=Math.min(768*(b+1),metadata.n*3),r=faceRanges.at(-1);
   if(r&&r[1]===a)r[1]=c;else faceRanges.push([a,c]);
 }
 const fadeAt=(t,a,b)=>ease((t-a)/(b-a));
function poseAt(f){
    const i=Math.floor(f);
    return [i,Math.min(i+1,metadata.end),f-i];
}
function gesturePose(arm){
    if(!arm)return [719,719,0];
    const t=arm.time;
    if(arm.name==='wave'){
        if(t<=2.77)return poseAt(719+clamp((t-.06)*24,0,65));
        return [784,719,fadeAt(t,2.77,3.2)];
    }
    // Bring the hands together first, then release them along their original path.
    if(t<.14)return [719,784,fadeAt(t,0,.14)];
    if(t<.96)return poseAt(784+29*(t-.14)/.82);
    if(t<3.51)return poseAt(813+70*(t-.96)/2.55);
    if(t<3.65)return [883,813,fadeAt(t,3.51,3.65)];
    if(t<4.25)return poseAt(813-29*(t-3.65)/.6);
    return [784,719,fadeAt(t,4.25,4.35)];
}
function frameBase(arm){
    const p={Body:[0,0,0],Chest:[0,0,0]};
    for(const name of ['Shoulder.R','Shoulder.L','Arm.R','Arm.L'])p[name]=[0,0,0];
    return {p,balance:[0,0],take:gesturePose(arm),action:0,happy:0,curious:0,excited:0};
}
const extraMap={'DEF-RibCage':'Body','DEF-Chest':'Chest','DEF-Neck':'Neck','DEF-Head':'Head',
   'DEF-Shoulder.L':'Shoulder.L','DEF-Shoulder.R':'Shoulder.R','DEF-UpperArm_1.L':'Arm.L','DEF-UpperArm_1.R':'Arm.R'};
function anglesFor(m,b,i){
    const label=extraMap[b.name],idle=1-m.action;
    if(label){
        let [x,y,z]=m.p[label];
        if(label==='Head'){x-=.103*idle;y+=.081*idle;z-=.017*idle}
        if(i>=36){x*=idle;y*=idle;z*=idle}
        return [x,y,z];
    }
    if(m.disableSecondary)return null;
    if(i>=6&&i<36){
        const f=i<12?.55:i<24?.86:1;
        return [f*m.balance[1]*.56,f*m.flow*.009,f*m.flow*.013+(m.tip?.index===i?m.tip.angle:0)];
    }
    if(i===99||i===100)return [m.balance[1]*.55,0,.009*m.flow];
    if(i>=124&&i<=127)return [0,(i%2?1:-1)*.008*m.flow,.007*m.flow];
    return null;
}
function poseMatrices(m){
    if(m.skin)return m.skin;
    const {anim}=rigData,{bones,rig,start}=metadata;
    const [a,b,t]=m.take,M=palette,chain=chainCache;
    const unit=ident();
    for(let i=0;i<bones;i++){
        const bone=rig[i],root=bone.pivot, A=((a-start)*bones+i)*7,B=((b-start)*bones+i)*7;
        let dot=0;
        for(let k=0;k<4;k++)dot+=anim[A+k]*anim[B+k];
        const q=t*(dot<0?-1:1),r=1-t;
        let x=r*anim[A]+q*anim[B],y=r*anim[A+1]+q*anim[B+1],z=r*anim[A+2]+q*anim[B+2],w=r*anim[A+3]+q*anim[B+3];
        const s=2/(x*x+y*y+z*z+w*w);
        const base=[
            1-s*(y*y+z*z),s*(x*y+z*w),s*(x*z-y*w),0,
            s*(x*y-z*w),1-s*(x*x+z*z),s*(y*z+x*w),0,
            s*(x*z+y*w),s*(y*z-x*w),1-s*(x*x+y*y),0,
            0,0,0,1
        ];
        const pivot=[];
        for(let j=0;j<3;j++){
            pivot[j]=mix(anim[A+4+j],anim[B+4+j],t);
            base[12+j]=pivot[j]-base[j]*root[0]-base[4+j]*root[1]-base[8+j]*root[2];
        }
        let extra=bone.parent<0?unit:chain[bone.parent];
        const turns=m.raw?null:anglesFor(m,bone,i);
        if(turns)extra=mul(extra,rotate(pivot,...turns));
        chain[i]=extra;
        const mat=extra===unit?base:mul(extra,base);
        M.set(mat,16*i);
    }
    m.skin=M;
    return M;
}
function deform(m){
    const {fit,delta,del,ids,weights,fitKeys,faceKeys}=rigData;
    const {start,end}=metadata,frames=end-start+1;
    const [a,b,t]=m.take,prev=rigData.last;
    function add(target,row,amount,gaze=false){
        const [,side,at,n,unit]=row, scale=unit*amount;
        if(Math.abs(scale)<1e-13)return;
        for(let i=at,j=3*i;i<at+n;i++,j+=3){
            const k=ids[i]*3;
            const a=gaze?scale*(1-m.eyes[eyeSide[ids[i]]]):scale;
            target[k]+=del[j]*a;target[k+1]+=del[j+1]*a;target[k+2]+=del[j+2]*a;
        }
    }
    const changed=!prev||a!==prev[0]||b!==prev[1]||t!==prev[2];
    rigData.changed=changed;
    if(changed){
        fit.fill(0);
        for(const key of fitKeys){
            const at=key[0]*frames-start;
            add(fit,key,mix(weights[at+a],weights[at+b],t));
        }
        rigData.last=m.take;
    }
    if(changed)delta.set(fit);
    else for(const [u,v] of faceRanges)delta.set(fit.subarray(u,v),u);
    const native={};
    if(m.raw||m.action>0){
        for(const [name,curve] of Object.entries(metadata.faceAction)){
            native[name]=mix(curve[a-start],curve[b-start],t);
        }
    }
    if(m.raw){
        for(const key of faceKeys)if(native[key[0]])add(delta,key,native[key[0]]);
        return delta;
    }
    const shut=Math.max(...m.eyes),open=1-shut,br=m.face[1];
    const use=m.action*(m.authored??0);
    const x=clamp(m.face[2]+use*((native.LookRight||0)-(native.LookLeft||0)),-1,1);
    const y=clamp(m.face[3]-use*(native.LookDown||0),-1,1);
    const sm=mix(m.face[0],native.Smile||0,.45*use);
    const expressions={Aa:m.visemes?.aa||0,Ee:m.visemes?.ee||0,Oh:m.visemes?.oh||0,
        Smile:sm*(1-.39*shut)*(1-.32*m.happy),Joy:.26*m.happy,
        Surprise:.32*m.excited*open+.08*Math.max(br,0)*open,
        Doubt:.66*m.curious*open, Focus:Math.max(0,-br)*open*.42,
        LookRight:Math.max(0,x),LookLeft:Math.max(0,-x)
    };
    for(const key of faceKeys){
        let v=expressions[key[0]];
        const lid=m.eyes[key[1]===1?0:1];
        switch(key[0]){
            case 'Blink':v=lid;break;
            case 'HappyLid':v=m.happy*lid;break;
            case 'LidArc':v=1-Math.abs(2*lid-1);break;
            case 'LookUp':v=Math.max(0,y)*(1-lid);break;
            case 'LookDown':v=Math.max(0,-y)*(1-lid);break;
        }
        if(v)add(delta,key,v,key[0]==='LookRight'||key[0]==='LookLeft');
    }
    return delta;
}

 function raw(f){if(f<metadata.start||f>metadata.end)throw RangeError("Frame "+f);
  return {...frameBase(null),take:poseAt(f),eyes:[0,0],face:[0,0,0,0],flow:0,raw:true}
 }
 return {frameBase,poseMatrices,deform,faceRanges,raw};
}
