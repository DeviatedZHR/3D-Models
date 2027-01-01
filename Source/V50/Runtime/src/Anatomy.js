import T from '../vendor/three.js'
import {SupportBody} from './SupportBody.js'

// V47 animated surfaces use new independent indices. Lower layers of the old GLB
// remain available only to the V46 reference pass and are never superimposed.
function bodyStream(buf,version){
 let cursor=0
 function read(Type,count){
   if(cursor+Type.BYTES_PER_ELEMENT*count>buf.byteLength)throw Error('Short '+version)
   const array=new Type(buf,cursor,count)
   cursor+=array.byteLength
   return array
 }
 if(String.fromCharCode(...read(Uint8Array,4))!==version)throw Error('Mesh version '+version)
 const next=n=>read(Uint32Array,n)
 return {read,next,pad(){cursor=(cursor+3)&~3},end(){if(cursor!==buf.byteLength)throw Error('Trailing '+version)}}
}
function viewMeshes(buf){
 const s=bodyStream(buf,'KFB7')
 if(s.next(1)[0]!==156)throw Error('KFB7 bones')
 const layout=s.next(4)
 function part(){
   const [n,t]=s.next(2)
   const xyz=s.read(Float32Array,3*n),faces=s.next(3*t)
   const ids=s.read(Uint8Array,4*n),weights=s.read(Float32Array,4*n),raw=s.read(Uint8Array,8*n)
   const region=new Uint8Array(n),tint=new Uint8Array(n*4)
   for(let i=0;i<n;i++){
     const j=8*i
     region[i]=raw[j+4]
     for(let q=0;q<4;q++)tint[4*i+q]=raw[j+q]
   }
   for(const id of faces)if(id>=n)throw Error('KFB7 vertex index')
   for(const id of ids)if(id>=156)throw Error('KFB7 joint ID')
   return {xyz,faces,ids,weights,tint,region,mask:s.read(Uint8Array,4*t)}
 }
 const body=part(),shorts=part()
 s.end()
 return {body,shorts,layout}
}

function separate(k){
 const archived=k.geo.groups,slots=k.geo.index.array,{n,objs}=k.data.metadata
 const owner=new Uint8Array(n)
 for(const [i,name] of ['0559','0844','0848','0849','0850'].entries()){
   const [a,m]=objs['Game_'+name]
   owner.fill(i+1,a,a+m)
 }
 const active=[]
 let removed=0
 for(const {start,count,materialIndex}of archived){
   let begin=start
   for(let r=start;r<start+count;r+=3){
     const src=owner[slots[r]]
     if(owner[slots[r+1]]!==src||owner[slots[r+2]]!==src)throw Error('Mixed body triangle')
     if(!src)continue
     if(r>begin)active.push({start:begin,count:r-begin,materialIndex})
     begin=r+3;removed++
   }
   if(start+count>begin)active.push({start:begin,count:start+count-begin,materialIndex})
 }
 if(!removed)throw Error('No original body indices')
 // Secondary review draw list. Preserve head, hair and face, collar and inner
 // dress. The independent body, shorts and fitted lining are rendered separately.
 const lining=[]
 const keep=new Uint8Array(n)
 for(const [name,[a,m]] of Object.entries(objs)){
   const id=Number(name.slice(-4))
   if(id<559||id===946||id===947)keep.fill(1,a,a+m)
 }
 for(const {start,count,materialIndex}of active){
   let group
   for(let i=start;i<start+count;i+=3){
     if(!keep[slots[i]])continue
     if(!group||group.start+group.count!==i){group={start:i,count:0,materialIndex};lining.push(group)}
     group.count+=3
   }
 }
 return {active,archived,removed,owner,lining}
}

// Diagnostic reference, on its original detached islands. Full V46 uses the actual old draw groups.
function legacyPart(k,owner,shorts){
 const {src:a,ids:b,weights:c}=k.geo.attributes
 const keep=id=>shorts?id===5:id>0&&id<5
 const n=owner.reduce((s,x)=>s+Number(keep(x)),0)
 const map=new Int32Array(owner.length)
 const xyz=new Float32Array(n*3),ids=new Uint8Array(n*4),weights=new Float32Array(n*4)
 const tint=new Uint8Array(n*4),region=new Uint8Array(n)
 for(let i=0,j=0;i<owner.length;i++){
   if(!keep(owner[i]))continue
   map[i]=j
   for(let q=0;q<3;q++)xyz[j*3+q]=a.array[i*3+q]
   for(let q=0;q<4;q++){
     ids[j*4+q]=b.array[i*4+q]
     weights[j*4+q]=c.array[i*4+q]/65535
   }
   tint.set(shorts?[32,40,84,0]:[255,226,220,0],4*j)
   region[j]=[0,1,7,6,xyz[j*3]>0?10:11,16][owner[i]]
   ++j
 }
 const faces=Uint32Array.from(k.geo.index.array.filter(i=>keep(owner[i])),i=>map[i])
 return {xyz,ids,weights,faces,tint,region}
}

// The posed surface, including its actual displaced triangle normals, is shared between
// inspection and the regular beauty pass. The viewing transform and depth are unchanged.
const bodyVertex=`precision highp float;
precision highp int;
in vec3 src, position, normal;
in vec4 ids, weights, tint;
in vec3 editEdge;
flat out vec3 edgeMask;
in float zone;
uniform mat3 view;
uniform vec4 frame,camera;
uniform vec2 followXY;
uniform float joint;
out vec3 vP,vN,restPoint,moved,bary,materialColor;
out vec4 details;
out vec2 vUV;
out float heat;
flat out int region;
void main(){
 vec3 world=position;
 world.x+=.017+camera.y*smoothstep(.65,1.25,world.z);
 vec3 v=view*(world-vec3(followXY,camera.x));
 float d=1.-v.z*.18;
 gl_Position=vec4(v.xy*frame.xy+frame.zw*d,-v.z*.35,d);
 edgeMask=editEdge;vN=normal.xzy;vP=world.xzy;restPoint=src;moved=src;vUV=vec2(0.);
 details=vec4(0.,0.,0.,tint.w);region=int(zone);
 vec3 a=tint.rgb;
 materialColor=mix(a/12.92,pow((a+.055)/1.055,vec3(2.4)),step(vec3(.04045),a));
 heat=dot(weights,1.-step(vec4(.5),abs(ids-vec4(joint))));
 int k=gl_VertexID%3;
 bary=k==0?vec3(1.,0.,0.):k==1?vec3(0.,1.,0.):vec3(0.,0.,1.);
}`
const inspectFragment=`
flat in vec3 edgeMask;
uniform float joint,layerTint,lines,technical,faceSide;
in vec3 bary;
flat in int region;
in float heat;
vec3 regionColor(int i){
 const vec3 palette[17]=vec3[17](vec3(.5),vec3(.24,.83,.88),vec3(.30,.58,.86),vec3(.62,.52,.94),
  vec3(.97,.68,.28),vec3(.96,.36,.44),vec3(.91,.46,.18),vec3(.73,.26,.42),vec3(1.,.84,.55),vec3(.96,.67,.84),
  vec3(.34,.81,.57),vec3(.97,.82,.34),vec3(.07,.64,.56),vec3(.86,.54,.14),vec3(.24,.74,.94),vec3(.91,.52,.56),vec3(.24,.29,.61));
 return palette[clamp(i,0,16)];
}
vec3 heatColor(float t){
 vec3 base=mix(vec3(.12,.20,.37),vec3(.11,.76,.88),smoothstep(0.,.25,t));
 base=mix(base,vec3(.29,.90,.65),smoothstep(.25,.5,t));
 base=mix(base,vec3(.99,.82,.22),smoothstep(.5,.75,t));
 return mix(base,vec3(1.,.31,.17),smoothstep(.75,1.,t));
}
void main(){
 vec3 N=normalize(vN+vec3(0.,0.,1e-9));
 float l=.73+.27*smoothstep(-.54,.95,dot(N,sun));
 vec3 col;
 if(joint>=0.)col=heatColor(heat)*(.58+.42*l);
 else if(faceSide>.5)col=(gl_FrontFacing?vec3(.26,.71,.89):vec3(1.,.37,.27))*l;
 else if(layerTint>.5)col=regionColor(region)*l;
 else if(technical>.5)col=(region==16?vec3(.29,.37,.66):vec3(.76,.83,.88))*l;
 else col=srgb(evaluate(KPixel(vP,vN,vUV)).rgb);
 if(lines>.5){
   vec3 dist=bary/max(fwidth(bary),vec3(.000001));
   if(lines<1.5)dist+=(vec3(1.)-edgeMask)*2.;
   float line=1.-smoothstep(.04,.63,min(min(dist.x,dist.y),dist.z));
   col=mix(col,region==16?vec3(.65,.85,.96):vec3(.03,.10,.19),line*.76);
 }
 frag=vec4(col,1.);
}`
export function areaNormals(p,f,n){
 n.fill(0)
 for(let h=0;h<f.length;h+=3){
   const a=f[h]*3,b=f[h+1]*3,c=f[h+2]*3
   const u=p[b]-p[a],v=p[b+1]-p[a+1],w=p[b+2]-p[a+2]
   const x=p[c]-p[a],y=p[c+1]-p[a+1],z=p[c+2]-p[a+2]
   const i=v*z-w*y,j=w*x-u*z,k=u*y-v*x
   n[a]+=i;n[a+1]+=j;n[a+2]+=k
   n[b]+=i;n[b+1]+=j;n[b+2]+=k
   n[c]+=i;n[c+1]+=j;n[c+2]+=k
 }
 for(let h=0;h<p.length;h+=3){
   const x=n[h],y=n[h+1],z=n[h+2]
   const scale=1/Math.sqrt(x*x+y*y+z*z+1e-34)
   n[h]=x*scale;n[h+1]=y*scale;n[h+2]=z*scale
 }
}
class BodyPart{
 constructor(k,s,shorts){
   this.k=k;this.short=shorts
   Object.assign(this,s)
   this.n=this.xyz.length/3;this.tris=this.faces.length/3
   const geometry=this.geometry=new T.BufferGeometry()
   geometry.setIndex(new T.BufferAttribute(this.faces,1))
   for(const [key,value,n,norm] of [['src',this.xyz,3],['ids',this.ids,4],['weights',this.weights,4],['zone',this.region,1],['tint',this.tint,4,true]])
     geometry.setAttribute(key,new T.BufferAttribute(value,n,!!norm))
   for(const key of ['position','normal'])geometry.setAttribute(key,new T.BufferAttribute(new Float32Array(3*this.n),3).setUsage(T.DynamicDrawUsage))
   this.bytes=Object.values(geometry.attributes).reduce((s,a)=>s+a.array.byteLength,this.faces.byteLength)
   this.quads=this.mask?.reduce((sum,x,i)=>sum+Number(i%4!==3&&!x),0)/2
   this.delta=new Float32Array(3*this.n)
   const m=k.look.materials.find(x=>x.name===(shorts?'K52_Cloth':'K43_Skin'))
   const uniforms={...m.uniforms,layerTint:{value:0},lines:{value:0},technical:{value:0},faceSide:{value:0},joint:{value:-1}}
   const frag=m.fragmentShader.split('void main()')[0].replace('uniform sampler2D paint','in vec3 materialColor;\nuniform sampler2D paint')
     .replace('texture(paint,i.uv).rgb*baseTint.rgb','materialColor')+inspectFragment
   const mat=this.mat=new T.RawShaderMaterial({glslVersion:T.GLSL3,uniforms,vertexShader:bodyVertex,fragmentShader:frag,
     side:T.DoubleSide,blending:T.NoBlending,depthWrite:true,depthTest:true,toneMapped:false})
   mat.defaultAttributeValues.editEdge=[1,1,1]
   this.mesh=new T.Mesh(geometry,mat)
   this.mesh.name=shorts?'Body_SafetyShorts':'Body_Continuous'
   this.mesh.frustumCulled=false;k.scene.add(this.mesh)
 }
 show(enabled,tech,colors,wire,joint,faceSide){
   if(enabled&&wire&&!this.wire){
     this.wire=new T.Mesh(this.geometry.toNonIndexed(),this.mat)
     const edge=new Uint8Array(this.faces.length*3)
     for(let i=0;i<this.faces.length;i++)for(let a=0;a<3;a++)edge[3*i+a]=this.mask?this.mask[4*Math.floor(i/3)+a]:1
     this.wire.geometry.setAttribute('editEdge',new T.BufferAttribute(edge,3))
     this.wire.name=this.mesh.name+'_triangles';this.wire.frustumCulled=false;this.k.scene.add(this.wire)
   }
   const u=this.mat.uniforms
   u.layerTint.value=+colors;u.lines.value=+wire;u.technical.value=+tech;u.joint.value=joint;u.faceSide.value=+faceSide
   this.mesh.visible=enabled&&!wire
   if(this.wire)this.wire.visible=Boolean(enabled&&wire)
 }
 apply(packet,a,b,t,old,u){
   const dst=this.delta
   dst.fill(0)
   if(packet){
     const {idx,x}=packet
     const n=3*idx.length,A=n*a,B=n*b
     for(let j=0,l=0;j<idx.length;j++){
       const k=3*idx[j]
       for(let r=0;r<3;r++,l++)dst[k+r]=.00001*((1-t)*x[A+l]+t*x[B+l])
     }
   }
   if(old)for(let j=0;j<dst.length;j++)dst[j]=(1-u)*old[j]+u*dst[j]
 }
 render(M){
   if(!this.mesh.visible&&!this.wire?.visible)return 0
   const {xyz:s,ids,weights:wt,delta,faces}=this
   const {position:P,normal:N}=this.geometry.attributes
   const p=P.array,n=N.array
   for(let i=0,j=0;i<p.length;i+=3,j+=4){
     const x=s[i],y=s[i+1],z=s[i+2]
     let a=delta[i],b=delta[i+1],c=delta[i+2]
     for(let h=j;h<j+4;h++){
       const k=16*ids[h],w=wt[h]
       if(!w)continue
       a+=w*(M[k]*x+M[k+4]*y+M[k+8]*z+M[k+12])
       b+=w*(M[k+1]*x+M[k+5]*y+M[k+9]*z+M[k+13])
       c+=w*(M[k+2]*x+M[k+6]*y+M[k+10]*z+M[k+14])
     }
     p[i]=a;p[i+1]=b;p[i+2]=c
   }
   areaNormals(p,faces,n)
   if(!this.wire?.visible){P.needsUpdate=N.needsUpdate=true;return 8*p.length}
   const a=this.wire.geometry.attributes,q=a.position.array,r=a.normal.array
   for(let i=0,j=0;i<faces.length;i++){
     const v=3*faces[i]
     for(let k=v;k<v+3;k++,j++){q[j]=p[k];r[j]=n[k]}
   }
   a.position.needsUpdate=a.normal.needsUpdate=true
   return 8*q.length
 }
 dispose(){this.mat.dispose();this.wire?.geometry.dispose();this.geometry.dispose()}
}
export class Anatomy{
 constructor(k,buf,old,archive){
   const {body,shorts,layout}=viewMeshes(buf)
   this.k=k;this.layout=layout
   this.body=new BodyPart(k,body,false);this.shorts=new BodyPart(k,shorts,true)
   this.mesh=this.body.mesh;this.n=this.body.n;this.tris=this.body.tris
   this.bytes=this.body.bytes+this.shorts.bytes
   this.filter=separate(k)
   this.lining=old?new SupportBody(k,old):null
   this.archive=archive?this.decode(archive,k.data.metadata.start===719?165:673):null
   this.show()
 }
 get wire(){return this.body.wire}
 decode(buf,count){
   const s=bodyStream(buf,'KFD7')
   const [frames,a,b]=s.next(3)
   if(count!==frames||!s.next(4).every((v,i)=>v===this.layout[i]))throw Error('KFD7 topology or frame mismatch')
   function data(n,mesh){
     const idx=s.next(n),x=s.read(Int16Array,3*n*frames)
     if(n>mesh.n||idx.some(v=>v>=mesh.n))throw Error('KFD7 index')
     s.pad()
     return {idx,x}
   }
   const packet=[data(a,this.body),data(b,this.shorts)]
   s.end()
   return packet
 }
 snapshot(){return [this.body.delta.slice(),this.shorts.delta.slice()]}
 apply(packet,a,b,t,old,u){
   this.body.apply(packet?.[0],a,b,t,old?.[0],u)
   this.shorts.apply(packet?.[1],a,b,t,old?.[1],u)
 }
 show(enabled=true,colors=false,wire=false,layer='full',joint=-1,reference=false,faceSide=false){
   if(!['body','under','lining','full'].includes(layer))throw Error('Unknown layer')
   if(!Number.isInteger(joint)||joint< -1||joint>=156)throw Error('Unknown joint')
   this.layer=layer;this.ref=reference;this.joint=joint;this.colors=colors
   const dressed=layer==='full'||layer==='lining'
   this.k.mesh.visible=dressed
   this.k.geo.groups=reference?this.filter.archived:layer==='lining'?this.filter.lining:this.filter.active
   this.lining?.show(reference&&layer!=='body')
   this.body.show(enabled&&!reference,!dressed,colors,wire,joint,faceSide)
   this.shorts.show(enabled&&!reference&&layer!=='body',!dressed,colors,wire,joint,faceSide)
   if(reference&&layer!=='full'&&!this.oldBody){
     this.oldBody=new BodyPart(this.k,legacyPart(this.k,this.filter.owner,false),false)
     this.oldShorts=new BodyPart(this.k,legacyPart(this.k,this.filter.owner,true),true)
   }
   this.oldBody?.show(reference&&layer!=='full',true,colors,wire,joint,faceSide)
   this.oldShorts?.show(reference&&layer==='under',true,colors,wire,joint,faceSide)
 }
 render(M,m){
   const start=performance.now()
   if(this.archive){
     const [a,b,t]=m.take
     const index=this.k.data.metadata.start===719?f=>f-719:f=>f<1301?f-701:f-725
     this.apply(this.archive,index(a),index(b),t)
   }
   const bytes=this.ref?((this.oldBody?.render(M)||0)+(this.oldShorts?.render(M)||0)):this.body.render(M)+this.shorts.render(M)
   this.cpu=performance.now()-start
   return bytes
 }
 stats(){
   return {vertices:this.n,triangles:this.tris,enabled:this.mesh.visible||!!this.wire?.visible,colors:this.colors,wire:!!this.wire?.visible,quads:this.body.quads,
    shortsVertices:this.shorts.n,shortsTriangles:this.shorts.tris,removed:this.filter.removed,layer:this.layer,reference:this.ref,joint:this.joint,bodyMs:this.cpu}
 }
 dispose(){for(const part of [this.body,this.shorts,this.oldBody,this.oldShorts,this.lining])part?.dispose()}
}

