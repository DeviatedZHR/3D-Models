float occluded(vec3 n){
  if(hasShadow<.5)return 0.;
  float slope=1.-max(0.,dot(n,sun));
  float ref=lightPos.z-.00082-.00213*slope;
  vec2 stepUV=1./vec2(textureSize(lightZ,0));
  vec2 offset=fract(lightPos.xy/stepUV)-.5;
  float sum=0.;
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
    vec2 s=vec2(x,y);
    vec2 d=abs(s-offset);
    vec2 b=max(vec2(0.),1.5-d);
    vec2 weight=mix(.5*b*b,.75-d*d,lessThan(d,vec2(.5)));
    float depth=textureLod(lightZ,lightPos.xy+s*stepUV,0.).r;
    sum+=weight.x*weight.y*smoothstep(.0,.0012,ref-depth);
  }
  return sum;
}
