'use strict';
const vertexShader=`
attribute float occlusion;
attribute vec4 ink;
attribute vec4 coord;
uniform mat3 aim;
uniform vec3 pivot;
uniform float isHead, breath, lean;
varying vec3 Pw,Nw,original;
varying vec4 tx,tone;
varying float occ;
void main(){
 vec3 p=(modelMatrix*vec4(position,1.)).xyz;
 vec3 n=mat3(modelMatrix)*normal;
 // In B1, the 0009 neck is the only head primitive with type 20.
 // The upper ring follows the jaw. Never rotate 0972 underneath its stationary collar.
 float wt=isHead;
 if(isHead>.5&&abs(ink.x-20.)<.5)wt=smoothstep(1.43390,1.44400,position.z);
 p=mix(p,aim*(p-pivot)+pivot,wt);n=mix(n,aim*n,wt);
 float k=smoothstep(pivot.z-.55,pivot.z-.285,p.z);
 p.z+=breath*k*.0036; p.y-=breath*.002*k;
 float bend=pivot.z-.56;float dz=p.z-bend;
 float a=lean*smoothstep(bend-.08,bend+.23,p.z);
 mat2 r=mat2(cos(a),sin(a),-sin(a),cos(a));
 p.yz=r*vec2(p.y,dz)+vec2(0.,bend);n.yz=r*n.yz;
 occ=occlusion/255.;original=position;Pw=p;Nw=n;tx=coord;tone=vec4(ink.x,ink.yzw/255.);
 gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
const fragmentShader=`
varying vec3 Pw,Nw,original;
varying vec4 tx,tone;
varying float occ;
uniform sampler2D faceMap,eyeMap,highMap,lowMap,blueY,whiteY,blueT,whiteT,blueN,whiteN;
uniform vec3 key;
uniform float glow;
float sat(float x){return clamp(x,0.,1.);}
float bell(float x,float s){return exp(-x*x*s);}
float shine(float u,float p){return pow(sat(u),p);}
void main(){
 vec3 n=normalize(Nw),v=normalize(cameraPosition-Pw);
 if(dot(n,v)<0.)n=-n;
 vec3 l=normalize(key),h=normalize(l+v);
 float nl=dot(n,l),nv=sat(dot(n,v)),nh=sat(dot(n,h)),rim=pow(1.-nv,3.);
 float lit=smoothstep(-.32,.38,nl),side=.5+.5*n.z;
 vec3 base=tone.yzw,c=base;
 int t=int(tone.x+.5);
 float alpha=1.;
 vec2 uv=tx.xy;
 vec3 sky=vec3(.68,.74,.98),shade=mix(vec3(.64,.64,.77),vec3(.99,.995,1.015),lit)*(.94+.095*side);
 if(t==1){
   vec3 skin=texture2D(faceMap,uv).rgb;
   c=skin*vec3(.776,.778,.785)+vec3(.239,.202,.185);
   float blush=bell((abs(original.x)-.047),2400.)*bell(original.z-1.499,3400.);
   float bangs=smoothstep(1.524,1.58,original.z);
   c*=mix(vec3(.855,.753,.805),vec3(1.01,1.,1.),smoothstep(-.55,.2,nl));
   c*=1.-vec3(.083,.123,.105)*bangs-vec3(.0,.046,.027)*blush;
   c+=rim*vec3(.024,.014,.026);
 }else if(t==2){
   vec2 q=vec2(original.x<0.?1.-uv.x:uv.x,uv.y);
   c=texture2D(eyeMap,q).rgb;
   vec2 dx=q-vec2(.36,.655);
   c=mix(c,vec3(1.,.998,1.),.89*bell(length(dx),490.));
   c+=vec3(.035,.036,.092)*bell(length(q-.5)-.34,144.)*smoothstep(.46,.8,1.-q.y);
   c*=mix(vec3(1.),vec3(.66,.65,.77),smoothstep(.66,.95,q.y));
 }else if(t<18){
   if(t==7)c*=mix(vec3(1.),vec3(.83,.79,.88),smoothstep(1.515,1.532,original.z));
   else if(t==17||t==3)c+=vec3(.052,.037,.079)*lit*shine(nh,6.);
 }else if(t<=19){
   float crown=smoothstep(1.388,1.64,original.z);
   float band=bell(original.z-1.615-.017*n.z+.004*sin(uv.x*26.),1480.);
   float flow=sin(uv.x*79.+.22*sin(uv.y*27.))*.5+.5;
   c=base*mix(vec3(.555,.568,.723),vec3(1.015,1.,1.01),.56*lit+.27*crown+.17*side);
   c+=vec3(.08,.069,.081)*band*(.68+.32*flow)*(.43+.57*lit);
   c+=vec3(.054,.047,.055)*shine(nh,17.)+.042*sky*rim;
   c*=1.-.044*(1.-flow)*(1.-nv);
   c=mix(c,vec3(.33,.35,.52),.26*(1.-smoothstep(.0,.11,nv)));
 }else if(t==20){
   c=base*mix(vec3(.837,.767,.812),vec3(1.,.987,.986),smoothstep(-.46,.4,nl));
   c*=mix(.948,1.,side);c+=rim*.03;
 }else if(t<=23){
   float a=sin(7.*Pw.z+30.*Pw.x+7.*n.y)*.5+.5;
   c=mix(base,vec3(.89,.94,1.),.24+.51*rim+.11*a)+.08*shine(nh,10.);
   if(t==21){alpha=.47+.27*rim+.12*a;c=mix(vec3(.46,.49,.9),c,.45+.43*a);}
 }else if(t<=28){
   bool blue=t==26||t==27;
   float sc=t==24?47.916:t==26?31.143:t==27?11.725:9.014;
   vec2 weave=tx.zw*sc;
   vec3 yarn=blue?texture2D(blueY,weave).rgb:texture2D(whiteY,weave).rgb;
   vec2 warp=blue?texture2D(blueN,weave).rg:texture2D(whiteN,weave).rg;
   vec3 tailor=vec3(0.);
   if(t==24)tailor=texture2D(whiteT,tx.zw).rgb;
   if(t==26)tailor=texture2D(blueT,tx.zw).rgb;
   if(t>=26)base=texture2D(highMap,uv).rgb;
   float thread=(yarn.r-.5)*.125+(warp.x+warp.y-1.)*.045;
   float satin=shine(nh,18.)*.07+shine(nh,84.)*.055;
   if(blue){
     float bright=smoothstep(.48,.83,base.g);
     base=mix(mix(vec3(.112,.165,.374),base,.79)*vec3(.928,.947,1.005),base,bright);
     c=base*shade*(.994+thread)+vec3(.67,.75,1.)*(satin*.68+.062*rim+.022*side);
   }else{
     if(t==28)base=mix(base,vec3(.992,.978,1.),.36*smoothstep(.46,.81,base.r));
     c=base*mix(shade,vec3(.95,.95,.995),.176)*(.967+thread*.84)+satin*.46+rim*.043;
   }
   c*=1.-.055*tailor.g+.026*tailor.b;
 }else if(t==29){
   c=texture2D(lowMap,uv).rgb*shade+.042*rim+.08*shine(nh,37.);
 }else if(t==30||t==31){
   vec3 r=reflect(-v,n);
   float edge=smoothstep(.32,.46,abs(r.z-.23));
   float gloss=.54*shine(nh,53.)+.39*shine(nh,15.)+.16*rim;
   if(t==30)base=mix(base,texture2D(highMap,uv).rgb,.46);
   c=base*(.61+.22*lit+.28*edge)+gloss*vec3(1.,.982,.941)+sky*.15*smoothstep(.4,.58,r.z);
 }else{
   c=base*shade+rim*sky*.045+.045*shine(nh,24.);
 }
 float fade=t==20?.14:t==18?.22:t>=30?.33:t==24?.23:.275;
 if(t>=18)c*=1.-vec3(1.,1.,.82)*(1.-occ)*fade;
 gl_FragColor=vec4(c*glow,alpha);
}`;
