#ifndef KEYSTONE41_RADIANCE_INCLUDED
#define KEYSTONE41_RADIANCE_INCLUDED
// The same pass and input maps are used in both modes. All math operates in linear space.
TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
TEXTURE2D(_FaceMap); SAMPLER(sampler_FaceMap);
CBUFFER_START(UnityPerMaterial)
float4 _BaseMap_ST, _BaseColor;
float4 _HeadRight, _HeadForward, _HeadUp, _HeadPivot;
float _FaceMix, _Roughness, _Metallic, _Band;
float _Rim, _Sheen, _OutlinePx, _Edge;
float _Style, _Family, _Slot, _Cull;
float _Write, _Source, _Destination;
CBUFFER_END

struct KIn { float4 vertex : POSITION; float3 normalOS : NORMAL; float2 uv : TEXCOORD0; };
struct KPixel { float4 positionCS : SV_POSITION; float3 pos : TEXCOORD0; float3 N : TEXCOORD1; float2 uv : TEXCOORD2; };

float3 KUnit(float3 w) { return w*rsqrt(max(dot(w,w),1e-16)); }
float KPow(float a, float n) { return pow(max(1e-5,saturate(a)),n); }
float KBand(float x,float c,float w) { return smoothstep(c-w,c+w,x); }
KPixel KVertex(KIn i)
{
    KPixel o;
    o.pos=TransformObjectToWorld(i.vertex.xyz);
    o.positionCS=TransformWorldToHClip(o.pos);
    o.N=TransformObjectToWorldNormal(i.normalOS);
    o.uv=i.uv*_BaseMap_ST.xy+_BaseMap_ST.zw;
    // Only the authored, masked jaw hull uses the back faces. No second outline on iris or hair cards.
    if(_Family==11.0 && _Style>.5) {
        float2 nv=mul((float3x3)UNITY_MATRIX_V,o.N).xy;
        o.positionCS.xy+=nv*_OutlinePx*(2./_ScaledScreenParams.xy)*o.positionCS.w;
    }
    return o;
}

float KFace(float2 uv,float3 L,float localBase)
{
    float r=dot(_HeadRight.xyz,L), f=dot(_HeadForward.xyz,L);
    float u=atan2(abs(r),f+1e-6)*0.3183098862;
    float2 q0=SAMPLE_TEXTURE2D(_FaceMap,sampler_FaceMap,uv).rg;
    float2 q1=SAMPLE_TEXTURE2D(_FaceMap,sampler_FaceMap,float2(1.-uv.x,uv.y)).rg;
    float field=dot(lerp(q0,q1,saturate(.5+11.*r)),float2(.5,.5));
    float lit=1.-rcp(1.+exp(clamp(21.*(field-u),-20.,20.)));
    float gate=smoothstep(.012,.11,abs(uv.x-.5))*smoothstep(.02,.18,r*r+f*f);
    return lerp(localBase,lit,gate*_FaceMix);
}

float3 KGlass(float3 baseColor,float3 H,float3 L,float2 uv)
{
    // Keep the authored gold core and small baked glints. Add one faint view-dependent reflection.
    float2 hv=float2(dot(_HeadRight.xyz,H),dot(_HeadUp.xyz,H));
    float2 q=(uv-float2(.34,.69)-hv*float2(.17,.12))*float2(.86,1.38);
    float catchLight=exp(-315.*dot(q,q)) * smoothstep(.03,.88,dot(L,_HeadForward.xyz)*.5+.5);
    float upper=KBand(uv.y,.76,.2);
    float3 body=baseColor*lerp(float3(1.01,1.02,1.04),float3(.84,.84,.98),upper);
    return lerp(body,float3(.92,.97,1.),catchLight*.43);
}

float3 KHair(float3 albedo,float3 P,float3 N,float3 V,float3 L,float3 H,float3 uvFlow,float2 uv,float band)
{
    float h=dot(P-_HeadPivot.xyz,_HeadUp.xyz)*_HeadPivot.w;
    float3 gravity=-_HeadUp.xyz;
    // The V tangent is reconstructed on the deformed surface; the lining has no UV.
    float3 fallback=gravity-dot(N,gravity)*N;
    if(dot(fallback,fallback)<.003) fallback=_HeadForward.xyz;
    float3 t=KUnit(uvFlow-N*dot(uvFlow,N));
    if(dot(t,t)<.2 || _Slot==49.) t=KUnit(fallback);
    t*=dot(t,gravity)<0.?-1.:1.;
    float3 strand=KUnit(t*.73+KUnit(fallback)*.27);
    float under=smoothstep(-.02,.15,h);
    float coverage=lerp(.70,1.,under);
    float specCoord=dot(strand,H)+.115*dot(N,_HeadRight.xyz)+.025;
    float spec=exp(-48.*specCoord*specCoord)+.25*exp(-105.*(specCoord-.21)*(specCoord-.21));
    float soft=smoothstep(-.35,.65,dot(N,L));
    float3 shade=lerp(float3(.32,.35,.54),float3(.885,.872,.925),.48*band+.52*smoothstep(-.27,.89,dot(N,L)));
    shade*=coverage*lerp(.90,1.,smoothstep(-.06,.012,h));
    float crown=1.-.052*smoothstep(.188,.225,h);
    // Only a small tint shift in shadow. Never rely on anonymous UV islands to determine root height.
    float3 a=albedo*shade*crown;
    a+=_Sheen*spec*soft*float3(.92,.91,1.)*(1.-.47*saturate(a));
    return a;
}

half4 KFragment(KPixel i) : SV_Target
{
    float3 V=KUnit(GetWorldSpaceNormalizeViewDir(i.pos));
    float3 N=KUnit(i.N);
    float side=dot(N,V)>=0.?1.:-1.;
    float3 n=N*side;
    Light mainLight=GetMainLight();
    float3 L=KUnit(mainLight.direction.xyz);
    float3 H=KUnit(V+L);
    float nl=dot(n,L), nv=saturate(dot(n,V)), nh=saturate(dot(n,H));
    float3 baseColor=SAMPLE_TEXTURE2D(_BaseMap,sampler_BaseMap,i.uv).rgb*_BaseColor.rgb;
    float a=_BaseColor.a;
    float3 beam=max(0.,mainLight.color.rgb)*saturate(mainLight.distanceAttenuation);
    float3 reflectTint=float3(.76,.86,1.);
    float2 ux=ddx(i.uv),uy=ddy(i.uv);
    float3 vDir=ddy(i.pos)*ux.x-ddx(i.pos)*uy.x;
    float flatness=fwidth(nv);
    float softBand=max(.02,_Band);
    float b=KBand(nl,-.07,softBand);
    float rim=KPow(1.-nv,3.25)*smoothstep(-.28,.65,nl+.17);
    float3 color=baseColor;
    if (_Family==11.) return half4(baseColor,1.);
    if(_Style<.5) {
        // Diagnostic material keeps the same color maps, light, culling and transparent layers.
        float3 key=.47+.53*beam*saturate(nl);
        float3 shine=_Sheen*beam*KPow(nh,lerp(94.,9.,_Roughness));
        return half4(saturate(baseColor*key+shine),a);
    }

    float3 lightColor=.62+.38*min(1.55,beam);
    if (_Family==2.) {
        // FaceNeutral already contains the nose, lip and skin art. Replace the light split once.
        float key=dot(_HeadForward.xyz,L)*.57+nl*.24+dot(_HeadUp.xyz,L)*.09;
        float field=KFace(i.uv,L,KBand(key,-.13,.36));
        // Bring the baked shading into the same palette as the neck without flattening mouth or eye ink.
        float flesh=smoothstep(.15,.61,baseColor.r)*smoothstep(.04,.38,baseColor.g);
        color=lerp(color,color*float3(.77,.78,.78)+float3(.281,.214,.195),flesh);
        color*=lerp(float3(.78,.686,.78),float3(1.005,1.,.998),field);
        lightColor=lerp(float3(1.,1.,1.),lightColor,.43);
    } else if(_Family==3.) {
        color=KGlass(baseColor,H,L,i.uv);
        lightColor=lerp(float3(1.,1.,1.),lightColor,.20);
    } else if(_Family==4.) {
        color=KHair(baseColor,i.pos,n,V,L,H,vDir,i.uv,b);
    } else if(_Family==5. || _Family==10.) {
        float factor=_Family==10.?lerp(.82,.99,KBand(nl,.0,.66)):lerp(.89,1.,b);
        color*=factor;
        lightColor=lerp(float3(1.,1.,1.),lightColor,.34);
    } else if(_Family==1.) {
        color*=lerp(float3(.645,.543,.63),float3(.953,.904,.914),.42*b+.58*smoothstep(-.47,.93,nl));
        lightColor=lerp(float3(1.,1.,1.),lightColor,.62);
    } else if(_Family==9.) {
        float pulse=.5+.5*dot(reflect(-V,n),KUnit(float3(.37,.9,.18)));
        float3 opal=lerp(float3(.38,.23,.90),float3(.24,.88,1.),smoothstep(.18,.9,pulse));
        color=lerp(baseColor,opal,.67)+reflectTint*(.17+.29*KPow(1.-nv,2.));
        lightColor=lerp(float3(1.,1.,1.),lightColor,.30);
    } else if(_Family==6.) {
        float refl=dot(reflect(-V,n),float3(0.,1.,0.));
        float stripe=KBand(refl,.08,.13)*.50+.36*exp(-85.*(refl+.24)*(refl+.24));
        float3 env=lerp(baseColor*.35,baseColor*.68+.19*reflectTint,stripe);
        float spec=KPow(nh,lerp(130.,44.,_Roughness));
        color=lerp(baseColor*(.52+.46*b),env+baseColor*(.24*b+.16*stripe),_Metallic);
        color+=_Sheen*(spec+.21*stripe)*(.55*reflectTint+.45*baseColor);
    } else {
        // PMX albedo includes seams, motifs and painted shading. No albedo-derived bumps or extra AO.
        float weight=.58*b+.30*smoothstep(-.54,.76,nl)+.12*KBand(nl,.56,.22);
        color*=lerp(float3(.51,.54,.68),float3(1.01,1.,1.),weight);
        float power=lerp(106.,8.,_Roughness);
        float spec=KPow(nh,power);
        if(_Family==7.) {
            float silkFlow=dot(KUnit(vDir),H);
            spec=.38*spec+.62*exp(-12.*silkFlow*silkFlow)*smoothstep(.2,.8,nh);
        } else if (_Family==8.) {
            spec=.74*spec+.26*KPow(1.-nv,2.);
        }
        color+=_Sheen*spec*reflectTint*(.25+.75*sqrt(max(0.,baseColor)));
    }
    color*=lightColor;
    float dark=1.-smoothstep(.022,.17+min(.11,flatness),nv);
    color*=1.-_Edge*dark;
    color+=_Rim*rim*reflectTint*min(1.,beam);
    return half4(saturate(color),a);
}
#endif

