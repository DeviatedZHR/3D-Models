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
    float mainLine=wingThread(bend-.47,.011+.034*forkT);
    float fork=wingThread(bend-.47-.26*forkT,.013)*forkT;
    float fine=wingThread(s-.76+.10*sin(14.1*t+2.4),.014)*(.5+.5*blue);
    float edge=wingThread(e,.028);
    float ink=max(mainLine,max(fork,fine));
    // The optical image bends inside the ribbon. The fine ink remains attached.
    float band=13.4*(bend+.062*sin(23.1*t+5.8*s)+.025*sin(28.6*t+16.2*s))-7.1*t+2.02*shift;
    float film=smoothstep(.03,.87,.5+.5*cos(band));
    float facet=.5+.5*cos(22.6*s+13.9*t+.7*sin(34.7*t-12.3*s)+shift);
    float silver=clamp(.62*film+.42*blue+.13*facet+.2*(1.-facing),0.,1.);
    vec3 body=mix(vec3(.13,.074,.42),vec3(.65,.72,1.),silver);
    body*=.90+.10*key;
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
        opacity=layer<2.5?.85:.64;
    }
    opacity*=(.84+.16*smoothstep(0.,.09,t))*(1.-smoothstep(.90,1.,t));
    return vec4(body,clamp(opacity,0.,.97));
}
