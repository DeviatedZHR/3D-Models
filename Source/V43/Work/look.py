from pathlib import Path
r=Path(__file__).resolve().parents[1]
src=(r/'Rebuild/V42/Site/src/character.frag.glsl').read_text()
def patch(a,b):
 global src
 assert a in src
 src=src.replace(a,b)
patch('in vec3 restPoint;','''in vec3 restPoint;
uniform vec2 lids;
uniform float v43;
in vec4 details;
in vec3 moved;''')
patch('vec4 evaluate(KPixel i)',(r/'Wings/WingFlow.glsl').read_text('utf8')+"""
float lidState(){return clamp(restPoint.x>0.?lids.x:lids.y,0.,1.);}
float eyeShade(){
    // Bind-space millimetres. Follow the moving iris without moving the upper-lid shadow with it.
    float x=abs(moved.x)*1000.-42.5;
    float curve=1517.17-.0164*x*x;
    float y=moved.z*1000.;
    float reach=mix(curve,1498.6-.0069*x*x,lidState());
    return 1.-smoothstep(-.7,12.8,reach-y);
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
    float strand=.49*cos(327.*u+1.83*cos(u*39.))+.22*sin(752.*u)+.29*sin(141.*u+3.*vUV.y);
    c*=1.-.123*root-.405*contact+.067*detailLOD*strand;
    float occluded=1.-smoothstep(-.93,.61,nl);
    c*=1.-.112*occluded;

    float tx=dot(t,H);
    float q=tx-.04*dot(n,headRight)+.026*(1.-root);
    float filterWidth=min(.4,fwidth(q));
    float smoothness=.021+filterWidth*filterWidth;
    float lobe=exp(-q*q/smoothness)*sqrt(.021/smoothness);
    float second=.29*exp(-30.*(q-.234)*(q-.234));
    float skylight=KPow(saturate(dot(n,headUp)*.28+nv*.72),3.);
    float sheen=mix(.09,.78,smoothstep(-.48,.61,nl))+.2*skylight;
    c+=(1.-.69*contact)*vec3(.95,.924,1.)*(lobe+second)*effects.x*sheen;
    // A narrow transmission band at the silhouette, occluded between overlapping layers.
    c+=vec3(.075,.084,.127)*facing*(.44+.56*wrap)*(1.-.79*contact);
    c+=vec3(.026,.022,.034)*tip*(1.-contact)+vec3(.028,.021,.031)*skylight;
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
vec4 evaluate(KPixel i)""")
patch('lightColor=mix(vec3(1.,1.,1.),lightColor,.43);',"""if(v43>.5){
            float loc=dot(headRight,L),lit=dot(headForward,L);
            float bangs=smoothstep(.01,.63,details.a)*smoothstep(1.471,1.528,restPoint.z);
            float edge=1.-smoothstep(1.415,1.486,restPoint.z);
            float cheek=smoothstep(.046,.091,abs(restPoint.x));
            float weight=.27*bangs*(.9+.10*lit)+.105*edge+.108*cheek*(.65-.35*loc*sign(restPoint.x));
            float bridge=exp(-pow(abs(restPoint.x-.0025*loc)/.006,2.)-pow(abs(restPoint.z-1.478)/.0065,2.));
            color*=mix(vec3(1.),vec3(.68,.47,.61),saturate(weight*1.6+.20*bridge)*flesh);
        }
        lightColor=mix(vec3(1.,1.,1.),lightColor,.43);""")
patch('color=KGlass(baseColor,H,L,i.uv);','color=v43>.5?iris43(i.uv,H,L):KGlass(baseColor,H,L,i.uv);')
patch('color=KHair(', 'color=v43>.5?silver43(baseColor,n,V,L,H):KHair(')
patch('color*=factor;',"""color*=factor;
        if(v43>.5){
            if(kind==10.)color*=mix(vec3(.995,.982,1.),vec3(.43,.42,.596),eyeShade());
            if(slot==3.||slot==9.||slot==62.){
                float blink=smoothstep(.23,.95,lidState());
                color=mix(color*.89,vec3(.106,.082,.201),blink);
            }
        }""")
patch('color*=mix(vec3(1.),vec3(.94,.932,.96)+.088*wrap,tune.x);',"""color*=mix(vec3(1.),vec3(.94,.932,.96)+.088*wrap,tune.x);
        if(slot==43.&&v43>.5){
            float neck=smoothstep(1.322,1.389,restPoint.z);
            color*=collarResponse(restPoint);
            color*=vec3(1.)-vec3(.30,.405,.38)*(.60*neck+.50*details.a);
        }""")
patch('float pulse=.5+',"""if(v43>.5){vec4 fw=wingFlow(i.uv,n,V,L);return vec4(saturate(fw.rgb*tune.y),fw.a);}
        float pulse=.5+""")
patch('if(kind==6. && (slot==33.',"""if(v43>.5 && kind==6.){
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
        vec3 steel=vec3(.053,.052,.076)+vec3(.27,.254,.315)*pow(sunlit,2.35);
        steel+=vec3(.23,.234,.283)*smoothstep(.46,.76,facetSky);
        steel+=vec3(.23,.23,.26)*KPow(dot(facet,H),66.);
        color=mix(steel,color,.105);
    }
    if(v43>.5 && (kind==0.||kind==7.)){
        float cobalt=saturate((baseColor.b-baseColor.r)*3.);
        float weave=.985+.05*smoothstep(-.1,.49,nl)-.054*(1.-smoothstep(-.44,.21,nl));
        color*=weave*(1.-.179*cobalt);
        color+=vec3(.014,.016,.028)*KPow(1.-nv,2.5)*(.2+.8*b);
    }
    if(v43>.5 && slot>=10. && slot<=29.){
        color*=1.-.41*details.a;
        if(kind==6.)color*=.81+.205*smoothstep(.18,.88,nh);
        if(slot==11.||slot==14.)color*=1.-.21*smoothstep(1.333,1.393,restPoint.z);
    }
    if(kind==6. && (slot==33.""")
patch('color*=1.-effects.y*dark*tune.w;', 'color*=1.-effects.y*dark*tune.w*(v43>.5&&kind==4.?.39:1.);')
patch('color+=(params.w*mix','color+=(v43>.5&&kind==4.?.36:1.)*(params.w*mix')
(r/'Site/src/character.frag.glsl').write_text(src,'utf8')

