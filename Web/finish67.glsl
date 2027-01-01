// Work in the same display colour space as the base textures.
 float penumbra67=filter67(Pw,n,t==1||t==20?1.97:1.14);
 float contour=1.-smoothstep(.0,.235,nv);
 if(t==1){
   c=mix(c,vec3(dot(c,vec3(.28,.57,.15))),.085);
   c*=vec3(.978,.969,.939);
   float brow=smoothstep(1.502,1.545,original.z);
   c*=1.-penumbra67*mix(vec3(.028,.055,.048),vec3(.080,.122,.094),brow);
   c+=vec3(.011,.012,.004)*bell(original.z-1.486,1640.);
 }else if(t==2){
   vec2 q=vec2(original.x<0.?1.-uv.x:uv.x,uv.y);
   vec2 p=q-vec2(.502,.556);
   float radius=length(q-.5);
   float gold=bell(length(p*vec2(.93,.99)),23.);
   float pupil=1.-smoothstep(.025,.059,length(p*vec2(1.16,.58)));
   float border=smoothstep(.334,.47,radius);
   float spark=bell(length(q-vec2(.36,.655)),530.);
   vec3 iris=(c-.52)*vec3(1.22,1.16,1.17)+vec3(.527,.505,.552);
   iris=mix(iris,vec3(.29,.245,.713),.23*smoothstep(.52,.74,q.y));
   iris=mix(iris,vec3(1.068,.954,.187),gold*.69);
   iris=mix(iris,vec3(.165,.158,.46),pupil*.88);
   iris*=mix(vec3(1.),vec3(.69,.61,.82),border);
   iris*=mix(vec3(1.),vec3(.68,.7,.98),smoothstep(.54,.80,q.y));
   iris+=vec3(.125,.093,.038)*bell(length(p*vec2(1.,.93))-.135,148.);
   float star=bell(p.x,1900.)*bell(p.y+.025,47.)+.68*bell(p.y-.006,3000.)*bell(p.x,44.);
   iris+=vec3( .37,.295,.157)*star*(1.-.76*pupil);
   c=mix(iris,vec3(1.),spark);
 }else if(t==3||t==17||t==10){
   c=mix(c,vec3(.197,.145,.384),t==17?.38:.095);
   c+=vec3(.08,.055,.17)*shine(nh,20.);
 }else if(t==7){
   c*=vec3(.985,.952,.981)*(1.-.085*penumbra67);
 }else if(t==18||t==19){
   float band=bell(original.z-1.61-.024*n.z-.005*sin(uv.x*31.),1680.);
   float glint=pow(.5+.5*cos(uv.x*85.+.65*sin(uv.y*13.)),4.);
   float locks=1.-smoothstep(.46,.91,occ);
   float low=1.-smoothstep(1.43,1.604,original.z);
   float value=dot(c,vec3(.31,.56,.13));
   c=mix(c,vec3(value),.52)*vec3(.962,.938,.931);
   c*=1.-.082*low-.137*locks;
   c-=vec3(.106,.099,.087)*smoothstep(.78,1.08,value)*smoothstep(1.60,1.688,original.z);
   c*=1.-penumbra67*vec3(.124,.136,.122);
   c+=vec3(1.,.95,.91)*(.052+.148*glint)*band*(.45+.55*lit);
   c+=vec3(.15,.143,.166)*rim*smoothstep(-.24,.5,n.z-.48*n.x);
   c*=1.-.101*contour;
 }else if(t==20){
   c*=vec3(.965,.925,.912)-penumbra67*vec3(.109,.163,.157);
   c+=vec3(.023,.016,.016)*rim;
 }else if(t>=21&&t<=23){
   float glint=sin(original.z*38.+original.y*13.+n.x*2.2);
   vec3 pearl=mix(vec3(.426,.374,.842),vec3(.565,.856,.997),.5+.5*glint);
   c=mix(c,pearl,t==21?.57:.21);
   c+=vec3(.34,.31,.31)*(pow(1.-nv,2.)+.45*shine(nh,9.));
   if(t==21){alpha=min(.944,alpha+.155);c+=.24*bell(glint-.33,7.);}
 }else if(t>=24&&t<=28){
   bool blue=t==26||t==27;
   float edge=1.-smoothstep(.02,.30,nv);
   float contact=1.-smoothstep(.46,.98,occ);
   c*=1.-penumbra67*(blue?vec3(.156,.16,.112):vec3(.132,.148,.12));
   if(blue){
    c*=vec3(.955,.955,.93)*(1.-.107*contact);
    c+=vec3(.048,.066,.102)*shine(nh,24.)+.052*sky*rim;
   }else{
    c*=vec3(.94,.903,.887)*(1.-.106*contact);
    c+=vec3(.015,.017,.032)*lit;
    c*=1.-.14*edge;
   }
   c*=1.-.084*contour;
 }else if(t==30||t==31){
   vec3 R=reflect(-v,n);
   float band=smoothstep(.45,.82,R.z)+bell(R.z+.33,78.);
   c=c*vec3(.92,.87,.84)*(.78+.128*lit+.17*band)+vec3(1.,.94,.903)*.215*band;
   c+=vec3(.128,.109,.085)*rim;
   c*=1.-.22*penumbra67;
 }else if(t==32){
   c*=1.-.166*penumbra67;
 }
 c=min(c,vec3(.953))+max(c-.953,0.)*.31;
