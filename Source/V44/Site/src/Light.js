import {pi,tau,cos,sin,clamp,ident,mul,rotate,ease,mix,track,eyelids} from './math.js'
export function lighting(metadata,M,m,cam,settings,W,H){
    const a=cam.yaw,b=cam.pitch,theta=settings.light;
    const view=[cos(a),-sin(a)*sin(b),sin(a)*cos(b),sin(a),cos(a)*sin(b),-cos(a)*cos(b),0,cos(b),sin(b)];
    const frame=[2*H/W/cam.span,2/cam.span,cam.x,cam.y];
    const off=5*16,p=metadata.rig[5].pivot;
    const axis=(j,s=1)=>[M[off+j]*s,M[off+j+2]*s,M[off+j+1]*s];
    const right=axis(0),up=axis(8),forward=axis(4,-1);
    const pivot=axis(12).map((x,j)=>x+p[0]*right[j]+p[2]*up[j]-p[1]*forward[j]);
    pivot[0]+=.017+m.balance[0];
    return {view,frame,headRight:right,headUp:up,headForward:forward,headPivot:[...pivot,1],
        sun:[.76*sin(theta),.645,-.76*cos(theta)],camera:[cam.z,m.balance[0],.44/H*settings.line,settings.rim]};
}

// Attention, volitional responses, eyelid reflex and secondary movement share one clock.
// Use exact second-order integration; the tracker must not change feel at a low frame rate.
