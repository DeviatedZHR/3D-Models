uniform sampler2D shadeMap67;
uniform mat4 lightM67;
uniform float step67;
float filter67(vec3 p, vec3 normal, float strength) {
 vec3 light=normalize(vec3(-.76,-1.63,1.32));
 float cosine=abs(dot(light,normal));
 vec3 offset=normal*(dot(light,normal)>0.?1.:-1.)*(.00072+.00135*(1.-cosine));
 vec3 q=(lightM67*vec4(p+offset,1.)).xyz*.5+.5;
 if(any(lessThan(q.xy,vec2(.003)))||any(greaterThan(q.xy,vec2(.997))))return 0.;
 float sum=0.;
 float bias=.00024+.00035*(1.-cosine);
 for(int y=-1;y<=1;++y)for(int x=-1;x<=1;++x){
  vec2 t=vec2(float(x)*.94+float(y)*.38,float(y)*.94-float(x)*.38);
  float d=textureLod(shadeMap67,q.xy+step67*t*strength,0.).r;
  sum+=smoothstep(bias,bias+.00052,q.z-d);
 }
 return sum*(1./9.);
}
