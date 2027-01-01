from pathlib import Path
p=Path('scene.frag');s=p.read_text(encoding='utf-8-sig')
s=s[:s.index('  float value=.78')]+'''  float field=light+.22*D.z;
  vec3 coat=mix(vec3(.231,.228,.296),vec3(.483,.467,.500),smoothstep(-.43,.20,field));
  coat=mix(coat,vec3(.728,.694,.699),smoothstep(.15,1.05,field));
  coat*=mix(vec3(.750,.754,.840),vec3(1.016,1.008,1.007),D.y);
  coat*=mix(vec3(1.),mix(vec3(.695,.708,.801),vec3(1.174,1.166,1.136),D.x),kind==11?.60:.84);
  coat*=mix(vec3(1.),vec3(.364,.366,.487),E.x*.51);
  coat*=mix(vec3(1.),vec3(.294,.272,.395),E.y*(kind==11?.44:.51));
  float wave=max(0.,1.-sq(dot(normalize(T+vec3(.00001)),h)-.152*(D.x-.42)));
  float flare=.68*pow(wave,22.)+.32*pow(wave,125.);
  float shield=D.y*(1.-E.y);
  coat=mix(coat,vec3(1.01,.999,1.036),flare*smoothstep(-.17,.53,light)*shield*D.x*(kind==11?.11:.38));
  float rimMask=max(1.-smoothstep(.035,.425,ndv),(1.-smoothstep(-.34,.50,light))*E.x*.25);
  coat=mix(coat,vec3(1.146,1.108,1.188),(.19+.81*rim)*shield*(kind==11?.18:.775)*rimMask);
  c=sRGB(coat*(.952+.079*light-.085*shade));
'''+s[s.index('  if(kind==2){'):]
s=s[:s.index('   c=c*vec3(1.05')]+'''   c=sRGB(lin(c)*vec3(1.07,1.04,.99)+vec3(.024,.048,.101)+vec3(.054,.095,.144)*pow(glossy,14.));
   a=mix(.78,.97,1.-ndv);
 }else if(kind==18){
   c=sRGB(lin(c)*mix(.325,.87,smoothstep(-.28,.32,light))*(1.-.078*shade));
 }else{
   vec3 pigment=lin(c);
   bool blue=(kind==0||kind==19);
   if(kind==19){
    pigment=mix(pigment,vec3(.031,.048,.122),smoothstep(-.034,.012,pigment.r-pigment.b));
    if(!gl_FrontFacing)pigment=vec3(.017,.032,.094);
   }
   float diff=.56*smoothstep(-.056,.332,light)+.44*smoothstep(-.08,.92,light);
   vec3 lo=vec3(.62,.61,.72),hi=vec3(1.06,.99,.985);
   vec4 pr=vec4(.85,.019,.061,.17);
   if(blue){lo=vec3(.266,.230,.442);hi=vec3(.52,.47,.63);pr=vec4(.8,.003,.017,.15);}
   if(kind==17){lo=vec3(.46,.42,.59);hi=vec3(.92,.88,.93);pr=vec4(.84,.008,.016,.15);}
   if(kind==14){lo=vec3(.63,.64,.78);hi=vec3(1.01,.985,1.03);pr=vec4(.82,.025,.056,.15);}
   if(kind==12){lo=vec3(.52,.54,.72);hi=vec3(1.04,.99,1.02);pr=vec4(.935,.092,.102,.18);}
   if(kind==9){lo=vec3(.21,.22,.30);hi=vec3(.739,.713,.756);pr=vec4(.983,.427,.195,.20);}
   if(kind==13){lo=vec3(.43,.42,.49);hi=vec3(.86,.83,.93);pr=vec4(.973,.14,.063,.18);}
   if(kind==15){lo=vec3(.4,.4,.52);hi=vec3(.78,.77,.83);pr=vec4(.94,.009,.012,.14);}
   vec3 tint=mix(lo,hi,diff);
   if(blue)tint=mix(tint,vec3(1.),.17*smoothstep(.09,.40,dot(pigment,vec3(.2126,.7152,.0722))));
   float key=pr.y*smoothstep(pr.x,1.,glossy);
   if(kind==9||kind==13){
    float sky=dot(reflect(-eye,n),vec3(.24,.03,.97));
    key+=(smoothstep(.23,.38,sky)-smoothstep(.39,.61,sky))*(kind==9?.135:.035);
   }
   vec3 woven=pigment*tint+vec3(1.,.977,.945)*key;
   woven*=1.-vec3(.145,.14,.113)*shade;
   woven+=pr.z*rim*(1.-smoothstep(.055,.48,ndv))*vec3(.78,.87,1.);
   woven*=1.-(1.-smoothstep(.008,.102,ndv))*vec3(.20,.21,.16);
   vec3 env=pigment*(.34+.58*max(light,0.))*(1.-.64*shade)+.015*pow(glossy,9.);
   c=sRGB(mix(woven,env,pr.w));
 }
 frag=vec4(clamp(c,0.,1.),a);
}
'''
s=s.replace('float diffuse=.38*mask+.62*(.5+.5*light);','float diffuse=.27*mask+.73*smoothstep(-.6,.80,light);').replace('vec3(.755,.562,.64),vec3(.978,.882,.89)','vec3(.785,.599,.67),vec3(.986,.898,.916)').replace('vec3(.782,.606,.669),vec3(.947,.842,.839)','vec3(.84,.653,.718),vec3(.958,.865,.85)')
p.write_text(s,'utf8')
