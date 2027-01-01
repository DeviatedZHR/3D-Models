precision highp float;
precision highp int;
layout(location=0) in vec3 src;
layout(location=1) in vec2 st;
layout(location=2) in vec3 normalOS;
layout(location=3) in vec4 ids;
layout(location=4) in vec4 weights;
layout(location=5) in vec3 delta;
layout(location=6) in vec4 surface;
layout(location=7) in vec3 response;
layout(location=8) in vec3 dnWorld;
out vec4 details;
out vec3 moved;
uniform highp sampler2D palette;
mat4 readBone(int index){
    return mat4(texelFetch(palette,ivec2(0,index),0),texelFetch(palette,ivec2(1,index),0),
                texelFetch(palette,ivec2(2,index),0),texelFetch(palette,ivec2(3,index),0));
}
uniform mat3 view;
uniform vec2 followXY;
uniform vec4 frame,camera;
uniform float kind;
out vec3 vP,vN;
out vec2 vUV;
out vec3 restPoint;
void main(){
    ivec4 bone=ivec4(ids);
    mat4 skin=weights.x*readBone(bone.x)+weights.y*readBone(bone.y)+weights.z*readBone(bone.z)+weights.w*readBone(bone.w);
    vec3 world=(skin*vec4(src+delta,1.)).xyz;
    world+=response;
    vec3 n=mat3(skin)*normalOS+dnWorld*(127./63.);
    details=vec4((mat3(skin)*(2.*surface.rgb-1.)).xzy,surface.a);
    moved=src+delta;
    world.x+=.017+camera.y*smoothstep(.65,1.25,world.z);
    restPoint=src;vUV=st;vP=world.xzy;vN=n.xzy;
    vec3 v=view*(world-vec3(followXY,camera.x));
    float d=1.-v.z*.18;
    gl_Position=vec4(v.xy*frame.xy+frame.zw*d,-v.z*.35,d);
    if(kind==11.)gl_Position.xy+=(view*n).xy*camera.z*vec2(frame.x/frame.y,1.)*d;
}
