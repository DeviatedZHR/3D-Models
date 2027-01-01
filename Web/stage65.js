// The body stays in its travelling coordinate frame. Fixed scenery uses the inverse SE(2).
function stage65(T,scene,play,engine,p){
 const {pos,info}=engine;
 const V=T.Vector3,TAU=Math.PI*2,cl=x=>Math.max(0,Math.min(1,x)),s=x=>(x=cl(x),x*x*(3-2*x));
 const groundData={soleL:{value:new V()},soleR:{value:new V()},travel:{value:new V()},seat:{value:new V()}};
 const shadow=new T.Mesh(new T.PlaneGeometry(7,7),new T.ShaderMaterial({
  transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:groundData,
  vertexShader:'varying vec2 q;void main(){q=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 q;
 uniform vec3 soleL,soleR,travel,seat;
 float sole(vec3 c){vec2 d=(q-c.xy)*vec2(17.,8.9);return .52*exp(-dot(d,d)-10.*max(0.,c.z));}
 void main(){
  float a=travel.z;vec2 w=mat2(cos(a),sin(a),-sin(a),cos(a))*q+travel.xy;
  float r=length(q),d=length(q-seat.xy);
  float sh=sole(soleL)+sole(soleR)+.24*exp(-18.*r*r)+.32*exp(-18.*d*d)*seat.z;
  vec2 grid=abs(fract(w/.42+.5)-.5);
  float line=.087*exp(-104.*min(grid.x,grid.y))+.32*exp(-175.*length(grid));
  vec2 t=mod(w+1.26,2.52)-1.26;
  float rr=length(t);
  float rim=.24*exp(-abs(rr-.56)*170.)+.145*exp(-abs(rr-.597)*180.);
  float k=(line+rim)*(1.-smoothstep(.35,1.5,r));
  gl_FragColor=vec4(mix(vec3(.075,.105,.19),vec3(.91,.904,.93),step(sh,k)),max(sh,k));
 }`
 }));
 shadow.position.z=-.0012;shadow.renderOrder=-2;scene.add(shadow);
 const parts=p.parts,soles=['0962','0964'].map(id=>parts.find(([name])=>name.startsWith('K2 / '+id)));
 function foot(key,part){
  let [name,l,r]=part,x=0,y=0,z=9;
  for(let k=3*l;k<3*r;k+=3){x+=pos[k];y+=pos[k+1];z=Math.min(z,pos[k+2])}
  groundData[key].value.set(x/(r-l),y/(r-l),z)
 }
 const chair=new T.Group();scene.add(chair);
 const mat=(c,metal=.03)=>new T.MeshStandardMaterial({color:c,roughness:.54,metalness:metal,transparent:true});
 const cloth=mat(0x39456c),gold=mat(0xdeb779,.26),trim=mat(0x647498),dark=mat(0x242842);
 const light=new T.DirectionalLight(0xffecdb,2.38);light.position.set(-2,-3,4);
 const rim=new T.DirectionalLight(0xbad8ff,1.84);rim.position.set(2,3,2);
 scene.add(new T.AmbientLight(0xecf0ff,1.18),light,rim);
 // P1 superellipse profiles from V55.6/Tools/stool.py, normalised to the measured seat.
 const seat=p.seat||{},height=seat.height||.511;
 function profile(rings,material,pow=4,sx=0,sy=0,N=64){
  const v=[],ix=[];
  rings.forEach(([z,w,d=w],j)=>{
   for(let i=0;i<N;i++){
    const a=TAU*i/N,x=Math.cos(a),y=Math.sin(a),r=Math.pow(Math.pow(Math.abs(x),pow)+Math.pow(Math.abs(y),pow),-1/pow);
    v.push(sx*(.194-.077*z)+x*w*r,sy*(.127-.069*z)+y*d*r,z*height/.51485);
    const k=j*N+i,h=j*N+(i+1)%N;
    if(j)ix.push(k-N,h-N,h,h,k,k-N);
   }
  });
  const end=v.length/3-N;
  for(let j=1;j<N-1;j++)ix.push(0,j+1,j,end,end+j,end+j+1);
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setIndex(ix);g.computeVertexNormals();
  const part=new T.Mesh(g,material);part.renderOrder=-1;chair.add(part)
 }
 profile([[.439,.20,.128],[.440,.215,.139],[.448,.221,.144],[.465,.224,.146],[.49,.224,.146],[.5,.222,.144],[.509,.213,.138],[.514,.20,.127],[.51485,.184,.115],[.51485,.165,.101]],cloth);
 profile([[.467,.224,.146],[.469,.225,.1475],[.471,.224,.146]],trim);
 profile([[.401,.189,.115],[.402,.198,.125],[.408,.201,.128],[.429,.206,.132],[.437,.209,.135],[.442,.207,.133]],dark);
 profile([[.429,.205,.131],[.43,.207,.133],[.434,.2084,.1344],[.435,.207,.133]],gold);
 for(let x of [-1,1])for(let y of [-1,1]){
  profile([[.024,.012],[.09,.013],[.38,.020],[.415,.022]],dark,2.65,x,y,24);
  profile([[0,.010],[.0015,.012],[.028,.0129],[.03,.012]],gold,2.65,x,y,24);
  profile([[.371,.0199],[.372,.0209],[.38,.021],[.381,.02]],gold,2.65,x,y,24)
 }
 // An intangible point of light indicates the reach. It follows the palm as the hand lifts.
 const wisp=new T.Group();scene.add(wisp);
 const spark=new T.Mesh(new T.OctahedronGeometry(.024),new T.MeshBasicMaterial({color:0xffe6a7,transparent:true}));spark.scale.z=1.62;wisp.add(spark);
 const tex=document.createElement('canvas');tex.width=tex.height=128;
 const ctx=tex.getContext('2d'),fade=ctx.createRadialGradient(64,64,0,64,64,63);
 fade.addColorStop(0,'#ffffee');fade.addColorStop(.17,'#ffeabac3');fade.addColorStop(.57,'#ffd88b30');fade.addColorStop(1,'#ffcc8800');ctx.fillStyle=fade;ctx.fillRect(0,0,128,128);
 const tex2=new T.CanvasTexture(tex);
 const glow=new T.Sprite(new T.SpriteMaterial({map:tex2,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));
 glow.scale.set(.212,.212,1);wisp.add(glow);
 const dots=[];
 for(let i=0;i<9;i++){const dot=new T.Sprite(glow.material.clone());dot.scale.setScalar(.012+.009*Math.cos(4*i)**2);dots.push(dot);wisp.add(dot)}
 const rel=(a,b,x,y)=>{
  const c=Math.cos(a[2]),d=Math.sin(a[2]),u=a[0]-b[0]+x*c-y*d,v=a[1]-b[1]+y*c+x*d;
  return [u*Math.cos(b[2])+v*Math.sin(b[2]),-u*Math.sin(b[2])+v*Math.cos(b[2])]
 };
 function update(){
  const u=play.state(),r=u.root;
  foot('soleL',soles[0]);foot('soleR',soles[1]);groundData.travel.value.set(...r);
  const h=u.key===5?1-u.mix:u.next===5?u.mix:0;
  chair.visible=h>.001;
  if(chair.visible){
   const a=u.key===5?u.anchor:u.inAnchor;
   const [x,y]=rel(a,r,seat.x||0,seat.y||.278);
   chair.position.set(x,y,0);chair.rotation.z=a[2]-r[2];
   for(const m of [gold,cloth,dark,trim])m.opacity=h
  }
  groundData.seat.value.set(chair.position.x,chair.position.y,h);
  const tar=p.focus;
  wisp.visible=u.key===3&&!!tar.xyz;
  if(wisp.visible){
   const t=u.frame,k=tar.at,b=s((t-k+6)/13),a=s((t-5)/9)*(1-s((u.progress-.82)/.14));
   const [x,y,z]=tar.xyz;
   let hand=new V();
   for(const i of tar.ids){hand.x+=pos[i*3];hand.y+=pos[i*3+1];hand.z+=pos[i*3+2]}
   hand.multiplyScalar(1/tar.ids.length);
   wisp.position.set(x,y,z).lerp(hand.add(new V(...tar.offset)),b);
   // The light hovers just beyond the open hand. Keep a moving visual focus on each reach.
   wisp.position.z+=b*(.052+.022*Math.sin(u.time*3.2));wisp.position.y-=b*(.039+.014*Math.cos(u.time*2.6));
   spark.material.opacity=a;glow.material.opacity=a;spark.rotation.z=u.time*2.8;
   for(let i=0;i<dots.length;i++){
    const q=i*2.4+u.time,rr=.026+.009*(i%4)+.019*s((t-k-12)/32);
    dots[i].position.set(rr*Math.cos(q),rr*Math.sin(q),rr*Math.cos(q*.7));
    dots[i].material.opacity=a
   }
  }
 }
 return {update}
}
