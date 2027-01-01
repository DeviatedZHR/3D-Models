// Insert before tone mapping. Head axes in world space calibrated in bind pose.
// Feed a decoded RG pair at UV and at (1-U,V) from the LINEAR FaceSDF map.
#ifndef KEYSTONE_LIGHT_40
#define KEYSTONE_LIGHT_40
float KS40_Face(float2 uv,float2 frontRG,float2 mirroredRG,float3 towardLightWS,float3 rightWS,float3 forwardWS,float baseLit) {
 float r=dot(normalize(rightWS),towardLightWS), f=dot(normalize(forwardWS),towardLightWS);
 float q=dot(lerp(frontRG,mirroredRG,saturate(.5+11*r)),float2(.5,.5));
 float theta=atan2(abs(r),f+1e-6)*.318309886;
 float lit=1-rcp(1+exp(clamp(21*(q-theta),-20.,20.)));
 return lerp(baseLit,lit,.67*smoothstep(.012,.11,abs(uv.x-.5))*smoothstep(.02,.18,r*r+f*f));
}
#endif

