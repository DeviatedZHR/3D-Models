import {pi,tau,cos,sin,clamp,ident,mul,rotate,ease,mix,track,eyelids} from './math.js'
function advanceAxis(s,target,h,w,z=1){
    const x=s.q-target,v=s.v,a=w*z,b=v+a*x,c=Math.exp(-a*h);
    let m=1,n=h;
    if(z<1){
        const f=w*Math.sqrt(1-z*z);
        m=cos(f*h);n=sin(f*h)/f;
    }
    s.q=target+c*(x*m+b*n);
    s.v=c*(v*m-(a*v+w*w*x)*n);
    return s.q;
}
const R=(a,b)=>a+Math.random()*(b-a);
const fadeAt=(t,start,end)=>ease((t-start)/(end-start));
const envelope=(t,a,b,c,d)=>fadeAt(t,a,b)*(1-fadeAt(t,c,d));
// Keep small gestures unchanged. Gradually limit the sum of a bow, gaze and drag.
const softAngle=(q,knee,max)=>Math.abs(q)<=knee?q:
    Math.sign(q)*(knee+(max-knee)*Math.tanh((Math.abs(q)-knee)/(max-knee)));
class Companion{
    constructor(frameBase,calm=false) {this.frameBase=frameBase;
        this.calm=calm;
        this.axes={};
        this.clock=0;
        this.idleTime=0;
        this.flick=0;this.mx=0;this.my=0;
        this.nextBlink=R(1.45,2.1);this.blinks=[];
        this.nextIdle=R(6.7,9.4);
        this.lastIdle=-1;
        this.gesture=null;
        this.reaction=null;this.idle=null;
        this.lastTouch=-20;this.taps=0;
        this.lastPat=-20;this.welcome=-20;
        this.lastArm='wave';this.mood='待机';
    }
    move(k,target,h,w,z=1){
        const s=this.axes[k]??={q:0,v:0};
        return advanceAxis(s,target,h,w,z);
    }
    arm(name){
        const d=name==='wave'?3.2:4.35;
        if(this.gesture){
            // Finish the reach through its own path before starting another.
            if(this.gesture.name!==name)this.pending=name;
            return;
        }
        this.lastArm=name;
        this.gesture={name,time:0,d};
    }
    touch(kind,sign=1){
        const t=this.clock;
        if(this.reaction?.name==='puzzle'&&this.reaction.time<.58)return;
        this.idleTime=0;this.idle=null;this.nextIdle=R(7,11);
        if(kind==='pat'){
            this.lastPat=t;
            if(this.reaction?.name==='pat')return;
            kind='head';
        }else{
            if(t-this.lastTouch<.11)return;
            this.taps=t-this.lastTouch<1.05?this.taps+1:1;
            this.lastTouch=t;
            if(this.taps>=3){
                this.taps=0;this.pending=null;
                this.reaction={name:'puzzle',time:0,sign,d:2.2};return;
            }
        }
        if(kind==='head'){
            if(this.reaction?.name==='pat'&&this.reaction.time<.7){
                this.lastPat=t;return;
            }
            this.reaction={name:'pat',time:0,sign,d:1.85};
            this.lastPat=t;
        }else if(kind==='side'){
            if(this.reaction?.name==='wink'&&this.reaction.sign===sign&&this.reaction.time<.365)return;
            this.reaction={name:'wink',time:0,sign,d:1.58};
        }else if(kind==='wave'||kind==='bow'){
            this.arm(kind);
            this.reaction={name:'ack',time:0,sign,d:.8};
        }else if(kind==='ear'){
            this.reaction={name:'surprise',time:0,sign,d:1.63};
        }else if(kind==='point'){
            this.reaction={name:'glance',time:0,sign,d:.88};
        }
    }
    eyelids(dt,L,Rt,relax,block,turning){
        const t=this.clock;
        if(block){
            // Suppress the complete reflex when a smile or touch owns the lids.
            if(this.blinks.length||this.nextBlink<t+.22)this.nextBlink=t+R(1.15,2.65);
            this.blinks=[];
        }else{
            if(turning&&this.nextBlink-t<.86)this.nextBlink=t;
            if(t>=this.nextBlink){
                const scale=R(.87,1.19);
                this.blinks=[[t-.014,.078*scale,.066*scale,.163*scale,1]];
                if(Math.random()<.143)this.blinks.push([t+R(.265,.34),.064,.024,.146,R(.72,.96)]);
                this.nextBlink=t+R(2.55,5.35);
            }
            if(this.blinks.length&&t>this.blinks[this.blinks.length-1][0]+.39)this.blinks=[];
        }
        const blink=eyelids(t,this.blinks,relax);
        return [L,Rt].map((x,j)=>{
            let k='lid'+j;
            let goal=Math.max(x,blink[j]);
            // Smooth both takeover and release without hiding the brief fully closed frame.
            const lid=this.move(k,goal,dt,goal>(this.axes[k]?.q||0)?100:75);
            // End the exponentially decaying tail at true neutral. Do not bias open lids.
            if(goal===0 && Math.abs(lid)<1e-6){this.axes[k].q=this.axes[k].v=0;return 0}
            return clamp((lid-.955)*.9*Math.max(0,(lid-.955)/.045)+lid,0,1);
        });
    }
    step(dt,a){
        dt=clamp(dt,.00001,.09);
        const t=this.clock+=dt, S=(key,q,w,z)=>this.move(key,q,dt,w,z);
        const calm=this.calm,abs=Math.abs;
        const activity=a.active||a.held||a.dragging;
        if(activity){
            if(this.idleTime>10&&!this.reaction&&!this.gesture)this.welcome=t;
            if(this.idleTime>0)this.nextIdle=R(6.7,9.4);
            this.idleTime=0;this.idle=null;
        }else this.idleTime+=dt;
        if(!calm&&this.idleTime>this.nextIdle&&!this.gesture&&!this.reaction&&!this.idle){
            const choice=(this.lastIdle+1+Math.floor(Math.random()*2))%3;
            this.lastIdle=choice;
            this.idle={name:['watch','hush','wonder'][choice],sign:Math.random()>.5?1:-1,time:0,d:[4.25,3.7,3.85][choice]};
            this.nextIdle=this.idleTime+R(9.7,15.4);
        }
        if(this.reaction?.name==='pat'&&(a.held||t-this.lastPat<.17))
            this.reaction.time=Math.min(.49,this.reaction.time);
        for(const k of ['gesture','reaction','idle']){
            const part=this[k];if(part&&(part.time+=dt)>=part.d)this[k]=null;
        }
        if(!this.gesture&&this.pending){
            const name=this.pending;this.pending=null;this.arm(name);
        }
        const arm=this.gesture,r=this.reaction||this.idle;
        const wave=arm?.name==='wave',bow=arm?.name==='bow';
        let m=this.frameBase(arm),p=m.p;
        let yaw=0,tip=0,roll=0,bend=0,twist=0,l=0,rr=0,lock=false;
        m.wave=wave;
        let smile=.165+.054*sin(t*.84+1.2),brow=0,trackWeight=1;
        let gx=0,gy=0,spread=0,bodyShift=0;
        const orient=S('attend',activity?1:0,activity?38:5);
        const near=S('curious',a.near&&activity&&!arm&&!r&&!a.dragging?1:0,6.8);
        const fidget=calm?.15:1;
        const rest=1-.85*orient;
        yaw+=(.026*sin(t*.707)+.013*sin(t*.397+.3))*rest*fidget;
        tip+=(.014*sin(t*.95+.3)+.008*sin(t*1.69))*rest*fidget;
        roll+=(.017*sin(t*.758)+.018*sin(t*.42+1.35))*fidget;
        bend+=.012*near;roll+=.071*near;tip-=.024*near;brow+=.42*near;smile+=.24*near;
        const again=envelope(t-this.welcome,.01,.43,.58,1.16);
        tip+=.079*again;smile+=.36*again;brow+=.24*again;
        if(wave){
            const v=arm.time,w=envelope(v,.05,.61,2.26,3.17);
            m.action=w;trackWeight*=1-.64*w;
            smile+=.63*w;brow+=.29*envelope(v,.15,.46,.76,1.48)+.1*w;
            m.happy=.56*w;
        }
        if(bow){
            const v=arm.time,w=envelope(v,0,.74,3.73,4.35);
            m.action=w;trackWeight*=1-.98*w;
            l=rr=envelope(v,1.32,1.50,2.83,3.21);
            lock=v>1.13&&v<3.34;smile+=.48*w;gy-=.36*envelope(v,1.18,1.4,2.88,3.38);
        }
        if(r){
            const v=r.time,s=r.sign,F=(...k)=>track(v,...k),E=(...k)=>envelope(v,...k);
            if(r.name==='pat'){
                m.happy=E(.063,.37,.74,1.3);
                const q=E(0,.3,.7,1.76);
                trackWeight*=1-q;
                const hold=clamp((t-this.lastPat)*1.4,0,1);
                l=rr=E(.025,.147,.702,1.014);
                lock=true;
                tip+=F(0,0,.36,.147,.68,.122,1.16,-.021,1.48,.008,1.8,0);
                roll+=s*(.092*q+.024*sin(4*t)*q*(1-hold));
                bend+=.034*E(.1,.45,.68,1.36);
                bodyShift+=.007*q*s;
                smile+=.86*E(.046,.373,1.02,1.77);brow-=.16*q;
                gy-=.36*E(0,.12,.48,.79);gy+=.42*E(.74,.95,1.12,1.56);
                spread+=.022*q;
            }else if(r.name==='wink'){
                m.happy=.68*E(.067,.27,.46,.95);
                const q=E(.01,.235,.37,1.09);
                const eye=E(.024,.115,.365,.624);
                l=s>0?eye:.15*eye;rr=s<0?eye:.15*eye;lock=true;
                roll-=s*.146*q; yaw-=s*.057*q;tip-=.038*q;
                bend-=.023*q;bodyShift-=.012*q*s;
                smile+=.89*E(.046,.301,.7,1.57);brow+=.37*q;
                gx+=s*.23*q;gy+=.064*q;
            }else if(r.name==='puzzle'){
                m.curious=E(.12,.55,1.13,2.16);
                const q=E(.12,.55,1.13,2.16);
                l=rr=E(.009,.11,.16,.32);lock=v<.55;
                brow+=.87*q;smile-=.13*q;
                tip-=.063*q;roll+=s*.2*q;
                yaw+=s*F(0,0,.3,-.117,.709,.13,1.33,.052,2.15,0);bend-=.041*q;
                gx+=s*.39*E(.2,.42,.68,1.14);gy+=.27*q;spread+=.047*q;
            }else if(r.name==='surprise'){
                m.excited=E(.105,.26,.57,1.19);
                const q=E(.005,.195,.265,.84);
                l=rr=E(.002,.082,.107,.267);lock=v<.52;
                tip-=.079*q;roll-=s*.136*q; yaw+=s*.114*E(.08,.46,.72,1.55);
                brow+=.92*E(.104,.27,.56,1.35);bend-=.029*q;smile+=.43*E(.34,.67,1.04,1.59);
                gx+=s*.51*E(.13,.25,.67,1.02);gy+=.57*E(.08,.25,.46,.91);spread+=.102*q;
            }else if(r.name==='watch'){
                gx+=s*F(0,0,.139,.94,.96,.35,1.714,.36,1.86,-.38,2.91,-.18,3.15,.37,3.96,0);
                gy+=.58*E(0,.2,.771,1.74)-.27*E(1.74,1.95,2.55,3.38);
                yaw+=s*(.254*E(.154,.82,1.63,2.60)-.097*E(1.91,2.58,3.05,4.192));
                twist+=s*.078*E(.28,1.16,1.71,3.1);
                tip-=.092*E(.15,.69,1.55,2.58);roll-=s*.086*E(.3,.96,1.44,2.6);brow+=.55*E(0,.5,1.34,2.43);
            }else if(r.name==='hush'){
                const q=E(.14,1.03,1.65,3.41);
                tip+=.14*q;roll-=.104*q*s;smile+=.45*q;
                l=rr=E(.68,.88,1.58,1.994);lock=v>.47&&v<2.17;
                gy-=.54*E(0,.338,.946,1.38);gy+=.39*E(1.478,1.91,2.21,2.88);
                bend+=.027*q;spread+=.012*q;bodyShift+=.009*s*q;
            }else if(r.name==='wonder'){
                const q=E(.27,1.1,1.81,3.735);
                tip-=.051*q;roll+=.146*q*s;smile+=.32*q;
                gx-=.47*s*E(.02,.2,.89,1.31);gy+=.4*E(.21,.451,1.25,1.76);
                bend+=.037*q;twist+=s*.064*q;bodyShift-=.018*s*q;brow+=.45*q;
            }else{
                const q=E(.014,.25,.32,.798);smile+=q*.29;brow+=q*.48;
                tip+=q*(r.name==='ack'?.059:-.016);roll+=q*s*.032;
            }
        }
        const d=S('drag',a.drag||0,13,.65),up=S('pull',a.pull||0,13,.72);
        roll-=.119*d;twist-=.051*d;tip-=.092*up;bodyShift-=.015*d;spread+=.026*abs(d);
        // Input is a normalized angular target. The eyes move first, then the
        // head, then the torso. As the skull catches up, unload the eye rotation.
        const moving=activity&&!a.dragging;
        if(t>this.flick){
            this.flick=t+R(.58,1.86);this.mx=R(-.096,.096);this.my=R(-.061,.066);
        }
        const ax=S('x',moving?a.x*trackWeight:0,moving?56:10);
        const ay=S('y',moving?a.y*trackWeight:0,moving?55:11);
        const amt=calm?.56:1;
        const neckYaw=S('nyaw',.264*ax*amt,12.75,.91);
        const neckPitch=S('npitch',-(ay<0?.117:.158)*ay*amt,13,.94);
        const upper=S('upper',.072*ax*amt,7.9);
        
        const micro=calm?0:(.79-.37*orient)*(1-.86*(lock?1:0));
        // Positive screen Y is up, while positive local X rotation pitches the nose down.
        gx+=1.16*ax-1.25*neckYaw-.87*upper+this.mx*micro;
        gy+=1.012*ay+2.1*neckPitch+this.my*micro;
        const h=softAngle(S('headYaw',yaw,17,.89)+neckYaw,.324,.425);
        const b=softAngle(S('headTip',tip,19.2,.92)+neckPitch,.185,.261);
        const z=softAngle(S('headRoll',roll-.048*ax*amt,16.7,.86),.20,.293);
        const lean=S('bend',bend,14.1,.9), chest=upper+S('twist',twist,11.2);
        const breath=sin(1.63*t+.32*sin(.51*t))+.128*sin(t*3.41);
        p.Body[0]+=lean*.37;p.Chest[0]+=lean*.63-.007*breath*(1-m.action);
        p.Body[2]=chest*.34+.009*sin(.942*t);
        p.Chest[2]=chest*.66+.013*sin(.69*t+.5);
        p.Neck=[b*.3+.0042*breath,z*.26,h*.29];
        p.Head=[b*.7+.003*breath,z*.74,h*.71];
        const lift=S('shoulders',spread,19,.88);
        for(const s of [-1,1]){
            const ext=s<0?'.R':'.L';
            p['Shoulder'+ext][1]-=lift*s;
            p['Arm'+ext][1]-=.043*d+.032*up*s;
        }
        const shift=S('shift',bodyShift,14.5,.94);
        m.balance[0]=shift+.0046*sin(.903*t+.7)+.0023*sin(1.43*t);
        const follow=S('hair',h+z+chest+d*.39,10.3,.53);
        const delayed=S('fringe',b+up*.26,11.1,.61);
        m.flow=clamp(4.6*(follow-h-z-chest-d*.39)+.17*sin(1.6*t-.68),-1.8,1.8);
        m.balance[1]=clamp(-.024*b+.062*(delayed-b-.26*up),-.017,.018);
        const sm=S('smile',clamp(smile,.012,1),18);
        const br=S('brows',clamp(brow,-.35,.93),23.7);
        let eyeX=S('eyeX',clamp(gx,-.99,.99),moving?83:38);
        let eyeY=S('eyeY',clamp(gy,-.915,.94),moving?79:35);
        const norm=Math.max(1,Math.hypot(eyeX,eyeY)/1.072);
        eyeX/=norm;eyeY/=norm;
        m.face=[sm,br,eyeX,eyeY];m.authored=(1-orient*.92)*(r?0:1);
        const relaxed=0; // V34 unoccluded rest is authored directly in the base positions.
        m.eyes=this.eyelids(dt,l,rr,relaxed,lock,abs(ax-neckYaw/.264)>.62);
        this.mood=r?r.name:arm?arm.name:near>.55?'near':orient>.4?'look':'idle';
        return m;
    }
}


export {Companion,advanceAxis}
