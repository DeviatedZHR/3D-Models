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
    vec3 beam=vec3(1.)*saturate(1.);
    vec3 reflectTint=vec3(.76,.86,1.);
    vec2 ux=dFdx(i.uv),uy=dFdy(i.uv);
    vec3 vDir=dFdy(i.pos)*ux.x-dFdx(i.pos)*uy.x;
    float flatness=fwidth(nv);
    float softBand=max(.02,params.z);
    float b=KBand(nl,-.07,softBand);
    float rim=KPow(1.-nv,3.25)*smoothstep(-.28,.65,nl+.17);
    vec3 color=baseColor;
    if (kind==11.) return vec4(baseColor,1.);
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
        lightColor=mix(vec3(1.,1.,1.),lightColor,.43);
    } else if(kind==3.) {
        color=KGlass(baseColor,H,L,i.uv);
        lightColor=mix(vec3(1.,1.,1.),lightColor,.20);
    } else if(kind==4.) {
        color=KHair(baseColor,i.pos,n,V,L,H,vDir,i.uv,b);
    } else if(kind==5. || kind==10.) {
        float factor=kind==10.?mix(.82,.99,KBand(nl,.0,.66)):mix(.89,1.,b);
        color*=factor;
        lightColor=mix(vec3(1.,1.,1.),lightColor,.34);
    } else if(kind==1.) {
        color*=mix(vec3(.645,.543,.63),vec3(.953,.904,.914),.42*b+.58*smoothstep(-.47,.93,nl));
        float wrap=smoothstep(-.8,.74,nl);
        color*=mix(vec3(1.),vec3(.94,.932,.96)+.088*wrap,tune.x);
        lightColor=mix(vec3(1.,1.,1.),lightColor,.62);
    } else if(kind==9.) {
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
        color+=mix(1.,kind==7.?.81:.96,tune.x)*effects.x*spec*reflectTint*(.25+.75*sqrt(max(baseColor,0.)));
    }
    if(kind==6. && (slot==33.||slot==37.))color*=mix(1.,.45+.6*KPow(nh,18.),tune.x);
    color*=lightColor*tune.y;
    float dark=1.-smoothstep(.022,.17+min(.11,flatness),nv);
    color*=1.-effects.y*dark*tune.w;
    color+=(params.w*mix(1.+(camera.w-1.)*.25,camera.w,tune.x))*rim*reflectTint*min(beam,1.);
    return vec4(saturate(color),a);
}

void main(){
    vec4 col=evaluate(KPixel(vP,vN,vUV));
    frag=vec4(srgb(col.rgb)*col.a,col.a);
}
