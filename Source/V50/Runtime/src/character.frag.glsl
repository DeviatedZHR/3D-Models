precision highp float;
precision highp int;
precision highp sampler2D;
uniform sampler2D paint,fieldMap;
uniform vec4 camera,headPivot,baseTint,params;
uniform vec3 headRight,headForward,headUp,sun;
uniform vec2 effects;
uniform float kind,slot;
uniform vec4 tune;
uniform vec3 viewEye;
in vec3 vP,vN;
in vec2 vUV;
in vec3 restPoint;
uniform vec2 lids;
uniform float v43,clothPaint;
in vec4 details;
in vec3 moved;
out vec4 frag;
struct KPixel {vec3 pos;vec3 N;vec2 uv;};
float saturate(float v){return clamp(v,0.,1.);}
vec3 saturate(vec3 v){return clamp(v,0.,1.);}
vec3 srgb(vec3 v){return mix(12.92*v,1.055*pow(max(v,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),v));}
vec3 KUnit(vec3 w) { return w*inversesqrt(max(dot(w,w),1e-16)); }
float KPow(float a, float n) { return pow(max(1e-5,saturate(a)),n); }
float KBand(float x,float c,float w) { return smoothstep(c-w,c+w,x); }
float KFace(vec2 uv,vec3 L,float localBase)
{
    float r=dot(headRight.xyz,L), f=dot(headForward.xyz,L);
    float u=atan(abs(r),f+1e-6)*0.3183098862;
    vec2 q0=texture(fieldMap,uv).rg;
    vec2 q1=texture(fieldMap,vec2(1.-uv.x,uv.y)).rg;
    float field=dot(mix(q0,q1,saturate(.5+11.*r)),vec2(.5,.5));
    float lit=1.-1./(1.+exp(clamp(21.*(field-u),-20.,20.)));
    float gate=smoothstep(.012,.11,abs(uv.x-.5))*smoothstep(.02,.18,r*r+f*f);
    return mix(localBase,lit,gate*.67);
}

vec3 KGlass(vec3 baseColor,vec3 H,vec3 L,vec2 uv)
{
    // Keep the authored gold core and small baked glints. Add one faint view-dependent reflection.
    vec2 hv=vec2(dot(headRight.xyz,H),dot(headUp.xyz,H));
    vec2 q=(uv-vec2(.34,.69)-hv*vec2(.17,.12))*vec2(.86,1.38);
    float catchLight=exp(-315.*dot(q,q)) * smoothstep(.03,.88,dot(L,headForward.xyz)*.5+.5);
    float upper=KBand(uv.y,.76,.2);
    vec3 body=baseColor*mix(vec3(1.01,1.02,1.04),vec3(.84,.84,.98),upper);
    return mix(body,vec3(.92,.97,1.),catchLight*.43);
}

vec3 KHair(vec3 albedo,vec3 P,vec3 N,vec3 V,vec3 L,vec3 H,vec3 uvFlow,vec2 uv,float band)
{
    float h=dot(P-headPivot.xyz,headUp.xyz)*headPivot.w;
    vec3 gravity=-headUp.xyz;
    // The V tangent is reconstructed on the deformed surface; the lining has no UV.
    vec3 fallback=gravity-dot(N,gravity)*N;
    if(dot(fallback,fallback)<.003) fallback=headForward.xyz;
    vec3 t=KUnit(uvFlow-N*dot(uvFlow,N));
    if(dot(t,t)<.2 || slot==49.) t=KUnit(fallback);
    t*=dot(t,gravity)<0.?-1.:1.;
    vec3 strand=KUnit(t*.73+KUnit(fallback)*.27);
    float under=smoothstep(-.02,.15,h);
    float coverage=mix(.70,1.,under);
    float specCoord=dot(strand,H)+.115*dot(N,headRight.xyz)+.025;
    float spec=exp(-48.*specCoord*specCoord)+.25*exp(-105.*(specCoord-.21)*(specCoord-.21));
    float soft=smoothstep(-.35,.65,dot(N,L));
    vec3 shade=mix(vec3(.32,.35,.54),vec3(.885,.872,.925),.48*band+.52*smoothstep(-.27,.89,dot(N,L)));
    shade*=coverage*mix(.90,1.,smoothstep(-.06,.012,h));
    float crown=1.-.052*smoothstep(.188,.225,h);
    // Only a small tint shift in shadow. Never rely on anonymous UV islands to determine root height.
    vec3 a=albedo*shade*crown;
    // Silver shift in the midtones. Retain the blue occluded underlayer.
    float tone=dot(a,vec3(.22,.69,.09));
    a=mix(a,vec3(tone)*vec3(1.004,1.009,1.018),tune.x*(.40+.30*under));
    // The optical band follows strand tangents. Avoid gloss across the whole crown.
    float gather=smoothstep(-.22,.72,dot(N,L));
    float ribbon=exp(-89.*(specCoord-.06)*(specCoord-.06));
    a*=mix(1.,.81+.15*gather+.03*smoothstep(.01,.08,h),tune.x);
    spec=mix(spec,spec*.95+ribbon*.48,tune.x);
    a+=effects.x*spec*soft*vec3(.92,.91,1.)*(1.-.47*saturate(a));
    return a;
}

// KFW1. Aligned root-to-tip UV, with the trim layer packed into uv.y.
// Returns linear, unpremultiplied RGB. The viewer handles compositing.
float wingThread(float x,float halfW) {
    float aa=max(.0008,.52*fwidth(x));
    return (1.-smoothstep(max(0.,halfW-aa),halfW+aa,abs(x)))*min(1.,halfW/aa);
}
vec4 wingFlow(vec2 uv,vec3 n,vec3 V,vec3 L){
    float t=clamp(uv.x,0.,1.);
    float layer=floor(.5*(uv.y+.4));
    float w=clamp(uv.y-2.*layer,0.,1.);
    float s=clamp(.5+(w-.5)*inversesqrt(pow(max(.0001,4.*t*(1.-t)),.6666667)),0.,1.);
    float facing=clamp(dot(n,V),0.,1.);
    float oblique=(1.-facing)*(1.-facing);
    float key=smoothstep(-.68,.94,dot(n,L));
    vec3 r=reflect(-V,n);
    float shift=dot(r,vec3(.21,.59,.37));
    float curve=.127*sin(10.6*t+.8)+.087*sin(20.8*t-1.6);
    float blue=.5+.5*cos(8.4*t+3.4*s+.64*shift);
    float bend=s+curve;
    float forkT=smoothstep(.15,.51,t)*(1.-smoothstep(.51,.77,t));
    float e=min(s,1.-s);
    // Taper the veins geometrically in chart space, fade below pixel coverage.
    float plume=1.-smoothstep(.32,.987,t);
    float spine=.0038+.012*plume+.017*forkT;
    float mainLine=wingThread(bend-.47,spine)*(.14+.86*plume);
    float fork=wingThread(bend-.47-.26*forkT,.004+.009*plume)*forkT*plume;
    float fine=wingThread(s-.76+.10*sin(14.1*t+2.4),.004+.009*plume)*(.5+.5*blue)*(.18+.82*plume);
    float edge=wingThread(e,.028);
    float ink=max(mainLine,max(fork,fine));
    // The optical image bends inside the ribbon. The fine ink remains attached.
    float band=13.4*(bend+.062*sin(23.1*t+5.8*s)+.025*sin(28.6*t+16.2*s))-7.1*t+2.02*shift;
    float film=smoothstep(.03,.87,.5+.5*cos(band));
    float facet=.5+.5*cos(22.6*s+13.9*t+.7*sin(34.7*t-12.3*s)+shift);
    float silver=clamp(.62*film+.42*blue+.13*facet+.2*(1.-facing),0.,1.);
    vec3 body=mix(vec3(.13,.074,.42),vec3(.65,.72,1.),silver);
    body*=.90+.10*key;
    body=mix(body,mix(vec3(.16,.19,.585),vec3(.42,.31,.77),t),.17*(1.-ink));
    float channel=wingThread(bend-.34+.13*cos(12.7*t)+.047*shift,.027);
    body*=1.-channel*(.29+.37*blue);
    body=mix(body,vec3(.71,.81,1.),.63*fine);
    body=mix(body,vec3(.17,.83,1.),(.68+.30*forkT)*max(mainLine,fork));
    body=mix(body,vec3(.76,.88,1.),edge*(.56+.27*blue));
    float opacity=.76+.07*film+.15*ink+.09*oblique+.10*edge;
    if(layer>.5){
        float cool=layer<1.5?.15:(layer<2.5?.38:.13);
        body=mix(vec3(.79,.85,1.),vec3(.23,.84,1.),cool);
        body*=.86+.14*key+.04*oblique;
        opacity=(layer<2.5?.77:.59)*(.32+.68*plume);
    }
    opacity*=(.84+.16*smoothstep(0.,.09,t))*(1.-smoothstep(.846,.998,t));
    return vec4(body,clamp(opacity,0.,.97));
}

float lidState(){return clamp(restPoint.x>0.?lids.x:lids.y,0.,1.);}
float eyeShade(){
    // Bind-space millimetres. Follow the moving iris without moving the upper-lid shadow with it.
    float x=abs(moved.x)*1000.-42.5;
    float curve=1517.17-.0164*x*x;
    float y=moved.z*1000.;
    float reach=mix(curve,1498.6-.0069*x*x,lidState());
    return 1.-smoothstep(-1.8,13.85,reach-y);
}
vec3 iris43(vec2 uv,vec3 H,vec3 L){
    float x=restPoint.x>0.?uv.x:1.-uv.x;
    vec2 q=vec2(x,uv.y);
    vec3 c=texture(paint,q).rgb;
    // Reduce the painted catchlight locally. One common corneal reflection for both eyes.
    vec2 bright=(q-vec2(.34,.66))*vec2(.87,1.28);
    float hot=exp(-98.*dot(bright,bright))*smoothstep(.30,.78,c.g);
    c=mix(c,vec3(.23,.28,.60),.76*hot);
    c=mix(c,vec3(.48,.54,.83),.52*exp(-270.*dot(q-vec2(.78,.56),q-vec2(.78,.56))));
    float ring=length(q-.5);
    float bounce=smoothstep(.0,.35,.59-q.y)*smoothstep(.17,.40,ring);
    c=mix(c,vec3(.31,.29,.76),bounce*.195);
    c+=vec3(.043,.037,.093)*exp(-104.*(ring-.33)*(ring-.33))*smoothstep(.22,.66,1.-q.y);
    c*=mix(vec3(1.),vec3(.54,.51,.74),eyeShade());
    vec2 axis=vec2(dot(headRight,H),dot(headUp,H));
    vec2 h=q-vec2(.38,.615)-axis*vec2(.175,.122);
    h.y*=1.27;
    float aa=min(.072,.44*fwidth(x));
    float spot=1.-smoothstep(.026-aa,.047+aa,length(h));
    float secondary=1.-smoothstep(.007-aa*.5,.018+aa*.5,length(h+vec2(-.061,-.048)));
    float sunSide=smoothstep(-1.,.82,dot(headForward,L));
    return mix(c,vec3(.997,.997,1.),(.77+.22*sunSide)*(spot+.61*secondary));
}

vec3 silver43(vec3 albedo,vec3 n,vec3 V,vec3 L,vec3 H){
    vec3 t=KUnit(details.xyz-n*dot(n,details.xyz));
    float nl=dot(n,L),nv=max(0.,dot(n,V));
    float height=restPoint.z,root=smoothstep(1.60,1.685,height),tip=1.-smoothstep(1.398,1.506,height);
    float under=smoothstep(1.42,1.635,height);
    // Keep diffuse variation even below the cel terminator, especially at the nape.
    float ambient=saturate(.52+.48*dot(n,headUp));
    float wrap=smoothstep(-.96,.87,nl);
    float key=.44*wrap+.27*smoothstep(-.22,.64,nl)+.18*ambient+.11*under;
    float contact=sqrt(max(0.,details.a));
    float facing=KPow(1.-nv,2.);
    float opening=.667+.294*under+.019*tip;
    vec3 silver=mix(vec3(.253,.258,.375),vec3(.988,.965,1.005),key);
    vec3 c=mix(albedo,vec3(dot(albedo,vec3(.22,.67,.11))),.56)*silver*opening;
    // V42 K47/48 are charted in patches of different orientations.
    // Derive a continuous low-frequency width response from the actual chart direction.
    float widths=slot==49.?0.:1.;
    float u=vUV.x*.0017;
    float detailLOD=widths*(1.-smoothstep(.0018,.009,fwidth(u)));
    float flow=sin(31.*u+1.26*vUV.y);
    float tuft=cos(73.*u+1.9*flow);
    float strand=.34*cos(270.*u+4.3*tuft)+.14*sin(582.*u)+.29*sin(129.*u+2.1*vUV.y)+.23*tuft;
    c*=1.-.143*root-.43*contact+.044*detailLOD*strand;
    float occluded=1.-smoothstep(-.93,.61,nl);
    c*=1.-.112*occluded;

    float tx=dot(t,H);
    float q=tx-.036*dot(n,headRight)+.026*(1.-root)+.024*tuft*detailLOD;
    float filterWidth=min(.4,fwidth(q));
    float smoothness=.024+.005*flow*detailLOD+filterWidth*filterWidth;
    float lobe=exp(-q*q/smoothness)*sqrt(.021/smoothness);
    float second=.29*exp(-30.*(q-.234)*(q-.234));
    float skylight=KPow(saturate(dot(n,headUp)*.28+nv*.72),3.);
    float sheen=mix(.09,.78,smoothstep(-.48,.61,nl))+.2*skylight;
    c+=(1.-.72*contact)*vec3(.95,.924,1.)*(.81*lobe+second)*effects.x*sheen*(1.+.125*tuft*detailLOD);
    // A narrow transmission band at the silhouette, occluded between overlapping layers.
    c+=vec3(.09,.102,.147)*facing*(.44+.56*wrap)*(1.-.79*contact);
    c+=vec3(.046,.042,.055)*tip*(1.-contact)+vec3(.028,.021,.031)*skylight;
    return c;
}
float collarResponse(vec3 p){
    float u=clamp((abs(p.x)-.044)/.064,0.,1.);
    float h=1.3622-.00495*smoothstep(0.,.77,u)+.00045*u*u;
    float d=.66*(p.y+.042-.028*u)+.75*(p.z-h);
    float m=smoothstep(0.,.22,u)*(1.-smoothstep(.69,1.,u))*(1.-smoothstep(.012,.023,abs(p.z-h)));
    float gloss=m*exp(-pow(abs(d)/.0037,2.));
    float contact=m*exp(-pow(abs(d+.0049)/.0047,2.));
    return 1.+.038*gloss-.028*contact;
}
vec4 evaluate(KPixel i)
{
    vec3 V=KUnit(mix(vec3(0.,camera.x+.13889,-5.5538),viewEye,tune.x)-i.pos);
    vec3 N=KUnit(i.N);
    float side=dot(N,V)>=0.?1.:-1.;
    vec3 n=N*side;
    
    vec3 L=KUnit(sun);
    vec3 H=KUnit(V+L);
    float nl=dot(n,L), nv=saturate(dot(n,V)), nh=saturate(dot(n,H));
    vec3 baseColor=texture(paint,i.uv).rgb*baseTint.rgb;
    float a=baseTint.a;
    if(clothPaint>.5&&(slot==10.||slot==19.||slot==54.||slot==12.||slot==13.))return vec4(baseColor,a);
    vec3 beam=vec3(1.)*saturate(1.);
    vec3 reflectTint=vec3(.76,.86,1.);
    vec2 ux=dFdx(i.uv),uy=dFdy(i.uv);
    vec3 vDir=dFdy(i.pos)*ux.x-dFdx(i.pos)*uy.x;
    float flatness=fwidth(nv);
    float softBand=max(.02,params.z);
    float b=KBand(nl,-.07,softBand);
    float rim=KPow(1.-nv,3.25)*smoothstep(-.28,.65,nl+.17);
    vec3 color=baseColor;
    if (kind==11.) return vec4(v43>.5?mix(baseColor,vec3(.55,.285,.316),.25):baseColor,1.);
    if(tune.z<.5) {
        // Diagnostic material keeps the same color maps, light, culling and transparent layers.
        vec3 key=.47+.53*beam*saturate(nl);
        vec3 shine=effects.x*beam*KPow(nh,mix(94.,9.,params.x));
        return vec4(saturate(baseColor*key+shine),a);
    }

    vec3 lightColor=.62+.38*min(beam,1.55);
    if (kind==2.) {
        // FaceNeutral already contains the nose, lip and skin art. Replace the light split once.
        float key=dot(headForward.xyz,L)*.57+nl*.24+dot(headUp.xyz,L)*.09;
        float field=KFace(i.uv,L,KBand(key,-.13,.36));
        // Bring the baked shading into the same palette as the neck without flattening mouth or eye ink.
        float flesh=smoothstep(.15,.61,baseColor.r)*smoothstep(.04,.38,baseColor.g);
        color=mix(color,color*vec3(.77,.78,.78)+vec3(.281,.214,.195),flesh);
        color*=mix(vec3(.78,.686,.78),vec3(1.005,1.,.998),field);
        if(v43>.5){
            float loc=dot(headRight,L),lit=dot(headForward,L);
            float bangs=smoothstep(.01,.63,details.a)*smoothstep(1.471,1.528,restPoint.z);
            float edge=1.-smoothstep(1.415,1.486,restPoint.z);
            float cheek=smoothstep(.046,.091,abs(restPoint.x));
            float weight=.32*bangs*(.93-.18*loc*sign(restPoint.x)+.07*lit)+.105*edge+.108*cheek*(.65-.35*loc*sign(restPoint.x));
            float bridge=exp(-pow(abs(restPoint.x-.0025*loc)/.006,2.)-pow(abs(restPoint.z-1.478)/.0065,2.));
            color*=mix(vec3(1.),vec3(.68,.47,.61),saturate(weight*1.6+.20*bridge)*flesh);
        }
        lightColor=mix(vec3(1.,1.,1.),lightColor,.43);
    } else if(kind==3.) {
        color=v43>.5?iris43(i.uv,H,L):KGlass(baseColor,H,L,i.uv);
        lightColor=mix(vec3(1.,1.,1.),lightColor,.20);
    } else if(kind==4.) {
        color=v43>.5?silver43(baseColor,n,V,L,H):KHair(baseColor,i.pos,n,V,L,H,vDir,i.uv,b);
    } else if(kind==5. || kind==10.) {
        float factor=kind==10.?mix(.82,.99,KBand(nl,.0,.66)):mix(.89,1.,b);
        color*=factor;
        if(v43>.5){
            if(kind==10.)color*=mix(vec3(.995,.982,1.),vec3(.488,.47,.648),eyeShade());
            // Soften only the ink below the open aperture, never change its geometry.
            if(kind==5.&&slot<9.&&slot!=3.){
                float lower=(1.-smoothstep(1.491,1.502,restPoint.z))*smoothstep(1.481,1.486,restPoint.z);
                color=mix(color,vec3(.43,.218,.296),.33*lower*(1.-lidState()));
            }
            if(slot==3.||slot==9.||slot==62.){
                float blink=smoothstep(.23,.95,lidState());
                color=mix(color*.89,vec3(.106,.082,.201),blink);
            }
        }
        lightColor=mix(vec3(1.,1.,1.),lightColor,.34);
    } else if(kind==1.) {
        color*=mix(vec3(.645,.543,.63),vec3(.953,.904,.914),.42*b+.58*smoothstep(-.47,.93,nl));
        float wrap=smoothstep(-.8,.74,nl);
        color*=mix(vec3(1.),vec3(.94,.932,.96)+.088*wrap,tune.x);
        if(slot==43.&&v43>.5){
            float neck=smoothstep(1.322,1.389,restPoint.z);
            color*=collarResponse(restPoint);
            color*=vec3(1.)-vec3(.30,.405,.38)*((.68-.09*wrap)*neck+.45*details.a);
        }
        lightColor=mix(vec3(1.,1.,1.),lightColor,.62);
    } else if(kind==9.) {
        if(v43>.5){vec4 fw=wingFlow(i.uv,n,V,L);return vec4(saturate(fw.rgb*tune.y),fw.a);}
        float pulse=.5+.5*dot(reflect(-V,n),KUnit(vec3(.37,.9,.18)));
        vec3 opal=mix(vec3(.38,.23,.90),vec3(.24,.88,1.),smoothstep(.18,.9,pulse));
        color=mix(baseColor,opal,.67)+reflectTint*(.17+.29*KPow(1.-nv,2.));
        // Translucent streamers use rest UV when available and head-independent world angles.
        float edge=KPow(1.-nv,2.4);
        // K30 has a single UV value. Layer thin glints in the bind surface instead.
        vec2 u=slot==30.?vec2(3.5*(abs(restPoint.x)+restPoint.z*.72),restPoint.z*1.8):i.uv;
        float phase=(u.x+.093*sin(5.6*u.y+1.3*u.x)+.071*sin(u.y*7.6))*12.56;
        float vein=.5+.5*cos(phase+1.2*pulse);
        float streak=smoothstep(.74-fwidth(vein),1.01,vein);
        vec3 crystal=mix(vec3(.105,.105,.53),vec3(.41,.52,1.),smoothstep(.12,.98,pulse)*(.54+.46*vein));
        crystal+=vec3(.56,.57,.62)*streak+edge*vec3(.48,.46,.6);
        color=mix(color,crystal,tune.x*.94);
        a*=mix(1.,.82+.15*streak+.03*edge,tune.x);
        lightColor=mix(vec3(1.,1.,1.),lightColor,.30);
    } else if(kind==6.) {
        float refl=dot(reflect(-V,n),vec3(0.,1.,0.));
        float stripe=KBand(refl,.08,.13)*.50+.36*exp(-85.*(refl+.24)*(refl+.24));
        vec3 env=mix(baseColor*.35,baseColor*.68+.19*reflectTint,stripe);
        float spec=KPow(nh,mix(130.,44.,params.x));
        color=mix(baseColor*(.52+.46*b),env+baseColor*(.24*b+.16*stripe),params.y);
        color+=effects.x*(spec+.21*stripe)*(.55*reflectTint+.45*baseColor);
    } else {
        // PMX albedo includes seams, motifs and painted shading. No albedo-derived bumps or extra AO.
        float weight=.58*b+.30*smoothstep(-.54,.76,nl)+.12*KBand(nl,.56,.22);
        color*=mix(vec3(.51,.54,.68),vec3(1.01,1.,1.),weight);
        float power=mix(106.,8.,params.x);
        float spec=KPow(nh,power);
        if(kind==7.) {
            float silkFlow=dot(KUnit(vDir),H);
            spec=.38*spec+.62*exp(-12.*silkFlow*silkFlow)*smoothstep(.2,.8,nh);
        } else if (kind==8.) {
            spec=.74*spec+.26*KPow(1.-nv,2.);
        }
        if(v43>.5)spec*=kind==7.?.72:mix(.93,.49,saturate((baseColor.b-baseColor.r)*4.));
        color+=mix(1.,kind==7.?.81:.96,tune.x)*effects.x*spec*reflectTint*(.25+.75*sqrt(max(baseColor,0.)));
    }
    if(v43>.5 && kind==6.){
        vec3 refl=reflect(-V,n);
        float t=dot(refl,KUnit(vec3(.24,.88,.40)));
        float strip=smoothstep(.012,.165,abs(t-.35));
        float valley=1.-smoothstep(.04,.26,abs(t+.19));
        color=mix(color,color*vec3(.87,.89,.936),.78);
        color*=1.-.24*valley;
        color+=(.127*(1.-strip)+.085*KPow(1.-nv,2.))*reflectTint;
        if(slot==33.||slot==37.)color+=.046*reflectTint*KBand(t,.44,.22);
    }
    if(v43>.5 && (slot==26.||slot==27.||slot==29.)){
        // Precisely the planar silver star, independent of the soft interpolated cloth normals.
        vec3 facet=KUnit(cross(dFdx(i.pos)*1000.,dFdy(i.pos)*1000.));
        if(dot(facet,V)<0.)facet=-facet;
        float sunlit=saturate(dot(facet,L));
        float facetSky=dot(reflect(-V,facet),vec3(.4,.87,-.27));
        vec3 steel=vec3(.041,.039,.062)+vec3(.27,.254,.315)*pow(sunlit,2.35);
        steel+=vec3(.23,.234,.283)*smoothstep(.46,.76,facetSky);
        steel+=vec3(.23,.23,.26)*KPow(dot(facet,H),66.);
        color=mix(steel,color,.095);
    }
    if(v43>.5&&slot==16.){
        vec3 ray=reflect(-V,n);
        color*=.81+.105*smoothstep(-.32,.56,ray.y);
        color+=vec3(.066,.075,.103)*smoothstep(.54,.88,dot(ray,vec3(.5,.42,-.756)));
        color*=1.-.12*smoothstep(.28,.7,details.a);
    }
    if(v43>.5 && (kind==0.||kind==7.)){
        float cobalt=saturate((baseColor.b-baseColor.r)*3.);
        float weave=.985+.05*smoothstep(-.1,.49,nl)-.054*(1.-smoothstep(-.44,.21,nl));
        color*=weave*(1.-.162*cobalt);
        if(kind==7.)color=mix(color,baseColor*vec3(.83,.82,.87)*(.71+.26*b),.145);
        color+=vec3(.014,.016,.028)*KPow(1.-nv,2.5)*(.2+.8*b);
    }
    if(v43>.5 && slot>=10. && slot<=29.){
        color*=1.-.41*details.a;
        if(kind==6.)color*=.81+.205*smoothstep(.18,.88,nh);
        if(slot==11.||slot==14.)color*=1.-.21*smoothstep(1.333,1.393,restPoint.z);
    }
    if(kind==6. && (slot==33.||slot==37.))color*=mix(1.,.45+.6*KPow(nh,18.),tune.x);
    color*=lightColor*tune.y;
    float dark=1.-smoothstep(.022,.17+min(.11,flatness),nv);
    color*=1.-effects.y*dark*tune.w*(v43>.5&&kind==4.?.39:1.);
    color+=(v43>.5&&kind==4.?.36:1.)*(params.w*mix(1.+(camera.w-1.)*.25,camera.w,tune.x))*rim*reflectTint*min(beam,1.);
    return vec4(saturate(color),a);
}

void main(){
    vec4 col=evaluate(KPixel(vP,vN,vUV));
    frag=vec4(srgb(col.rgb)*col.a,col.a);
}
