import T from '../vendor/three.js'

// V46 body support is independent geometry. The skin palette, camera and light
// are shared with the original character. Original expressive meshes are untouched.
export class SupportBody{
 constructor(k,buf){
   const [signature,n,m,joints]=new Uint32Array(buf,0,4)
   if(signature!==0x3653464b||joints!==k.data.metadata.bones||buf.byteLength!==16+33*n+12*m)
     throw Error('KFS6 身体支撑数据格式不匹配')
   const geo=this.geometry=new T.BufferGeometry()
   let at=16
   function attr(key,Type,size,count=n){
     const a=new T.BufferAttribute(new Type(buf,at,count*size),size)
     at+=a.array.byteLength
     if(key)geo.setAttribute(key,a)
     else geo.setIndex(a)
   }
   attr('position',Float32Array,3);attr(null,Uint32Array,1,3*m)
   attr('ids',Uint8Array,4);attr('weights',Float32Array,4);attr('part',Uint8Array,1)
   geo.computeVertexNormals()
   this.bytes=buf.byteLength-16+12*n;this.n=n;this.tris=m
   const u=k.look.uniforms
   const vertexShader=`precision highp float;
     precision highp int;
     in vec3 position,normal;
     in vec4 ids,weights;
     in float part;
     uniform highp sampler2D palette;
     uniform mat3 view;
     uniform vec4 frame,camera;
     uniform vec2 followXY;
     uniform float diagnostic;
     out vec3 worldNormal,bary;
     flat out int zone;
     mat4 bone(int i){
       return mat4(texelFetch(palette,ivec2(0,i),0),texelFetch(palette,ivec2(1,i),0),
                   texelFetch(palette,ivec2(2,i),0),texelFetch(palette,ivec2(3,i),0));
     }
     void main(){
       ivec4 j=ivec4(ids);
       mat4 M=weights.x*bone(j.x)+weights.y*bone(j.y)+weights.z*bone(j.z)+weights.w*bone(j.w);
       vec3 world=(M*vec4(position,1.)).xyz;
       world.x+=.017+camera.y*smoothstep(.65,1.25,world.z);
       vec3 v=view*(world-vec3(followXY,camera.x));
       float d=1.-v.z*.18;
       // Diagnostic view alone remaps depth, preserving the support's internal front/back relation.
       float depth=diagnostic>0.5?-.76*d-v.z*.08:-v.z*.35;
       gl_Position=vec4(v.xy*frame.xy+frame.zw*d,depth,d);
       worldNormal=mat3(M)*normal;zone=int(part);
       int k=gl_VertexID%3;
       bary=k==0?vec3(1.,0.,0.):(k==1?vec3(0.,1.,0.):vec3(0.,0.,1.));
     }`
   const fragmentShader=`precision highp float;
     precision highp int;
     in vec3 worldNormal,bary;
     flat in int zone;
     uniform vec3 sun;
     uniform vec4 tune;
     uniform float diagnostic;
     out vec4 outputColor;
     vec3 section(){
       if(zone==1)return vec3(.14,.70,.76);
       if(zone==2)return vec3(1.,.55,.22);
       if(zone==3)return vec3(.94,.37,.44);
       if(zone==4)return vec3(.45,.47,.95);
       if(zone==5)return vec3(.36,.80,.46);
       return vec3(.85,.75,.32);
     }
     void main(){

       vec3 N=normalize(worldNormal+vec3(0.,0.,1e-7));
       float ndl=dot(N.xzy,sun);
       float k=.68+.32*smoothstep(-.46,.76,ndl);
       // Matte, opaque navy. Values are in the same output space as character.frag.
       vec3 cloth=vec3(.137255,.207843,.309804)*k*clamp(tune.y,.72,1.18);
       vec3 color=diagnostic>.5?section()*k:cloth;
       if(diagnostic>1.5){
         // Barycentrics on the actual non-indexed triangle stream. Anti-alias a narrow
         // front edge and keep self occlusion; rear edges should not turn into solid cyan.
         vec3 dist=bary/max(fwidth(bary),vec3(.000001));
         float line=1.-smoothstep(.02,.53,min(min(dist.x,dist.y),dist.z));
         color=diagnostic<2.5?mix(cloth,vec3(.41,.90,.96),line*.85):mix(color,vec3(.05,.13,.22),line*.72);
       }
       outputColor=vec4(color,1.);
     }`
   const make=(debug,geometry)=>{
     const uniforms={diagnostic:{value:debug}}
     for(const key of ['palette','view','frame','camera','followXY','sun','tune'])uniforms[key]=u[key]
     const material=new T.RawShaderMaterial({
       glslVersion:T.GLSL3,uniforms,vertexShader,fragmentShader,side:T.DoubleSide,
       transparent:false,depthWrite:true,depthTest:true,blending:T.NoBlending,toneMapped:false
     })
     material.forceSinglePass=true
     const mesh=new T.Mesh(geometry,material)
     mesh.frustumCulled=false
     k.scene.add(mesh)
     return mesh
   }
   this.mesh=make(0,geo);this.mesh.name='V46_Support'
   this.wire=null;this.make=make
 }
 show(enabled=true,colors=false,wire=false){
   if(enabled&&wire&&!this.wire){
     this.wire=this.make(2,this.geometry.toNonIndexed());this.wire.name='V46_SupportEdges'
   }
   this.mesh.visible=enabled&&!wire
   this.mesh.material.uniforms.diagnostic.value=colors?1:0
   if(this.wire){
     this.wire.visible=enabled&&wire
     this.wire.material.uniforms.diagnostic.value=colors?3:2
   }
 }
 stats(){
   return {vertices:this.n,triangles:this.tris,enabled:this.mesh.visible||!!this.wire?.visible,colors:!!this.mesh.material.uniforms.diagnostic.value,wire:!!this.wire?.visible}
 }
 dispose(){this.mesh.material.dispose();this.wire?.geometry.dispose();this.wire?.material.dispose();this.geometry.dispose()}
}
