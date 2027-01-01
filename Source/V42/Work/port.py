from pathlib import Path
import json,re
p=Path(__file__).resolve().parent
out=p.parent/'Site/src';src=p.parents[1]/'3D角色网页/_work/stone41'
s=(p/'source.js').read_text('utf8')
def part(a,b):return s[s.index(a):s.index(b,s.index(a))]
def save(n,u):(out/n).write_text(u.strip()+'\n',encoding='utf8')
save('math.js',part('const pi=Math.PI','// V41. Rest-space')+'\nexport {pi,tau,cos,sin,clamp,ident,mul,rotate,ease,mix,track,eyelids}')
intro="import {pi,tau,cos,sin,clamp,ident,mul,rotate,ease,mix,track,eyelids} from './math.js'\n"
m=part('function poseAt(f)','function lighting(M,')
m=m.replace("const {anim}=rigData,","const {anim}=rigData,").replace('M=new Float32Array(bones*16),chain=[]','M=palette,chain=chainCache')
m=m.replace("if(i>=6&&i<36){","if(m.action>.01 || m.disableSecondary)return null;\n    if(i>=6&&i<36){")
m=m.replace('const expressions={','const expressions={Aa:m.visemes?.aa||0,Ee:m.visemes?.ee||0,Oh:m.visemes?.oh||0,')
m=m.replace('if(m.raw||m.action>0){','if(m.raw||m.action>0){').replace('m.action*(m.authored??0)','m.action*(m.authored??0)')
m=m.replace('v=lid;break;','v=lid;break;')
m=m.replace('    if(!prev||a!==prev[0]||b!==prev[1]||t!==prev[2]){','''    const changed=!prev||a!==prev[0]||b!==prev[1]||t!==prev[2];
    rigData.changed=changed;
    if(changed){''').replace('    delta.set(fit);','''    if(changed)delta.set(fit);
    else for(const [u,v] of faceRanges)delta.set(fit.subarray(u,v),u);''')
save('AnimationController.js',intro+'''// The 156 world-space samples include root travel. Never add a second position track.
export function createMotion({metadata,rigData}){
 const palette=new Float32Array(16*metadata.bones),chainCache=new Array(metadata.bones);
 const ranges=new Set();
 for(const k of rigData.faceKeys)for(let n=k[2];n<k[2]+k[3];n++)ranges.add(rigData.ids[n]>>8);
 const faceRanges=[];
 for(const b of [...ranges].sort((a,b)=>a-b)){
   const a=768*b,c=Math.min(768*(b+1),metadata.n*3),r=faceRanges.at(-1);
   if(r&&r[1]===a)r[1]=c;else faceRanges.push([a,c]);
 }
 '''+m+'''
 function raw(f){if(f<metadata.start||f>metadata.end)throw RangeError("Frame "+f);
  return {...frameBase(null),take:poseAt(f),eyes:[0,0],face:[0,0,0,0],flow:0,raw:true}
 }
 return {frameBase,poseMatrices,deform,faceRanges,raw};
}''')
r=part('function advanceAxis','async function makeStage')
r=r.replace("let m=frameBase(arm)","let m=this.frameBase(arm)").replace("constructor(calm=false) {","constructor(frameBase,calm=false) {this.frameBase=frameBase;")
r=re.sub(r'const relaxed=clamp\(.*?;', 'const relaxed=0; // V34 unoccluded rest is authored directly in the base positions.',r)
r=r.replace('const calmBlink=clamp(.95-.1*near,0,1);','')
r=r.replace('m.flow=clamp','m.flow=clamp').replace('        const rest=1-.85*orient;','        const rest=1-.85*orient;')
save("Companion.js",intro+r+'\nexport {Companion,advanceAxis}')
r=part("function lighting(M,","function advanceAxis")
r=r.replace("function lighting(M,","export function lighting(metadata,M,").replace('.44/H,settings.rim?1:0','.44/H*settings.line,settings.rim')
save("Light.js",intro+r)
vs=(src/'vs.txt').read_text('utf8').split('\n',1)[1]
fs=(src/'fs.txt').read_text('utf8').split('\n',1)[1]
fs=fs.replace('uniform float kind,slot;', 'uniform float kind,slot;\nuniform vec4 tune;\nuniform vec3 viewEye;')
fs=fs.replace('KUnit(vec3(0.,camera.x+.13889,-5.5538)-i.pos)','KUnit(mix(vec3(0.,camera.x+.13889,-5.5538),viewEye,tune.x)-i.pos)')
fs=fs.replace('vec3 a=albedo*shade*crown;', '''vec3 a=albedo*shade*crown;
    // Silver shift in the midtones. Retain the blue occluded underlayer.
    float tone=dot(a,vec3(.22,.69,.09));
    a=mix(a,vec3(tone)*vec3(1.004,1.009,1.018),tune.x*(.40+.30*under));
    spec*=mix(1.,.84+.12*smoothstep(-.1,.18,h),tune.x);''')
fs=fs.replace('if(1.<.5)', 'if(tune.z<.5)').replace('color*=mix(vec3(.645,.543,.63)','color*=mix(vec3(.645,.543,.63)').replace('lightColor=mix(vec3(1.,1.,1.),lightColor,.62);','''float wrap=smoothstep(-.8,.74,nl);
        color*=mix(vec3(1.),vec3(.94,.932,.96)+.088*wrap,tune.x);
        lightColor=mix(vec3(1.,1.,1.),lightColor,.62);''')
fs=fs.replace('color+=effects.x*spec*reflectTint','color+=mix(1.,kind==7.?.81:.96,tune.x)*effects.x*spec*reflectTint').replace('color*=lightColor;', 'color*=lightColor*tune.y;')
fs=fs.replace('color*=1.-effects.y*dark;', 'color*=1.-effects.y*dark*tune.w;')
fs=fs.replace('lightColor=mix(vec3(1.,1.,1.),lightColor,.30);','''// Translucent streamers use rest UV when available and head-independent world angles.
        float edge=KPow(1.-nv,2.4);
        float vein=abs(sin(i.uv.x*9.4+i.uv.y*3.1+2.2*pulse));
        float streak=smoothstep(.80,1.,vein);
        vec3 crystal=mix(vec3(.24,.29,.83),vec3(.36,.90,1.),smoothstep(.15,.87,pulse));
        crystal+=vec3(.34,.29,.54)*streak*.46+edge*vec3(.47,.49,.58);
        color=mix(color,crystal,tune.x*.65);
        a*=mix(1.,.72+.17*streak+.11*edge,tune.x);
        lightColor=mix(vec3(1.,1.,1.),lightColor,.30);''')
save('character.vert.glsl',vs)
save('character.frag.glsl',fs)
print(len(m),len(r),len(fs))
