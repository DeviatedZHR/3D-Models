from pathlib import Path
p=Path('scene.frag')
s=p.read_text(encoding='utf8')
s=s.replace('vec3(.785,.599,.67),vec3(.986,.898,.916)','vec3(.829,.718,.763),vec3(.982,.868,.885)').replace('float diffuse=.27*mask+.73*smoothstep(-.6,.80,light);','float diffuse=.18*mask+.82*smoothstep(-.53,.646,light+.097);')
s=s.replace('float tc=.47*smoothstep(-.30,.13,key)+.53*smoothstep(-.49,.97,key);','float tc=.52*smoothstep(-.43,.41,key)+.48*smoothstep(-.79,.86,key);').replace('vec3(.84,.653,.718),vec3(.958,.865,.85)','vec3(.898,.765,.77),vec3(.949,.841,.817)').replace('vec3(.012,-.058,-.018)*cheek','vec3(-.022,-.082,-.059)*cheek').replace('   c*=1.-.081*smoothstep(1.369,1.446,P.z);','   c*=1.-.178*smoothstep(1.33,1.448,P.z);')
s=s.replace('c=sRGB(lin(c)*mix(vec3(.87,.77,.82),vec3(1.045,1.052,1.051),m));','c=sRGB(lin(c)*mix(vec3(.87,.77,.82),vec3(1.045,1.052,1.051),kind==3?mix(.57,m,.49):m));')
s=s.replace('c=sRGB(coat*(.952+.079*light-.085*shade));','c=sRGB(coat*(.952+.079*light-.085*shade));\\n  c+=vec3(.046,.064,.075)*(1.-smoothstep(-.767,.125,light))*(.3+.7*D.y);\\n  c+=vec3(.0,.003,.012)*rim*D.y;')
s=s.replace('vec3(1.07,1.04,.99)','vec3(1.136,1.109,1.074)').replace('vec3(.024,.048,.101)','vec3(.044,.069,.138)').replace('a=mix(.78,.97,1.-ndv);','a=mix(.79,.969,1.-ndv);')
s=s.replace('vec3 env=pigment*(.34+.58*max(light,0.))*(1.-.64*shade)+.015*pow(glossy,9.);','vec3 env=pigment*(.45+.53*max(light,0.))*(1.-.51*shade)+.014*pow(glossy,9.);').replace('c=sRGB(mix(woven,env,pr.w));','c=sRGB(mix(woven,env,pr.w));\\n   float indirect=clamp((.19+.55*max(n.y,0.)+.26*rim)*(1.-diff),0.,1.);\\n   c+=mix(vec3(.046,.059,.075),vec3(.057,.084,.12),float(blue))*indirect;\\n   if(kind==14)c*=.971;')
p.write_text(s,'utf8')
p=Path('screen.html')
s=p.read_text(encoding='utf8').replace('ready=true;draw();',"""const preset=location.hash.slice(1).split('-');
 const lens=['full','torso','face','socks','wing'].indexOf(preset[0]);
 if(lens>=0)$('pick').children[lens].click();
 if(preset.includes('side'))$('lamp').children[1].click();
 if(preset.includes('neutral'))$('lamp').children[2].click();
 if(preset.includes('grey'))$('finish').children[1].click();
 if(preset.includes('shape'))$('finish').children[2].click();
 if(preset.includes('left'))yaw=-45;
 if(preset.includes('right'))yaw=45;
 if(preset.includes('back'))yaw=180;
 ready=true;draw();""")
p.write_text(s,'utf8')
p=Path('smoke.ps1')
s=p.read_text(encoding='utf-8-sig').replace('="1080,810")','="1080,810",[string]$fragment="")').replace('.AbsoluteUri','.AbsoluteUri + $fragment')
p.write_text(s,'utf-8-sig')
