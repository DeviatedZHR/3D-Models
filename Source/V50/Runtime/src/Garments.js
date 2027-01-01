// V50. Additional panels use the same world palette, draw transforms, paint and lights.
// Verify static seam data before any animation packet runs.
import T from '../vendor/three.js'
import {areaNormals} from './Anatomy.js'
const check=(value,reason)=>{if(!value)throw Error('V50 garment · '+reason)}
const inRange=(n,i)=>Number.isInteger(i)&&i>=0&&i<n
const panelVertex=`precision highp float;
in vec3 src,position,normal;
uniform mat3 view;
uniform vec4 frame,camera;
uniform vec2 followXY;
out vec3 vP,vN,moved,restPoint;
out vec4 details;
out vec2 vUV;
void main(){
  vec3 p=position;
  p.x+=.017+camera.y*smoothstep(.65,1.25,p.z);
  vec3 v=view*(p-vec3(followXY,camera.x));
  float d=1.-v.z*.18;
  gl_Position=vec4(v.xy*frame.xy+frame.zw*d,-v.z*.35,d);
  vP=p.xzy; vN=normal.xzy; moved=src; restPoint=src;
  vUV=vec2(0.); details=vec4(0.);
}`

class Panel{
 constructor(k,d){
   const isFacing=this.isFacing=d.name==='Game_0974',n=this.count=d.pos.length/3
   const v=k.data.metadata.n
   check(n>0&&Number.isInteger(n)&&d.pos.every(Number.isFinite),'position')
   check(d.ids.length===4*n&&d.ids.every(i=>inRange(156,i)),'palette')
   check(d.weights.length===4*n&&d.weights.every(x=>Number.isFinite(x)&&x>=0),'weight')
   for(let i=0;i<4*n;i+=4)check(Math.abs(d.weights.slice(i,i+4).reduce((a,b)=>a+b,0)-1)<1e-4,'sum')
   check(d.faces.length%3===0&&d.faces.every(i=>inRange(n,i)),'faces')
   check(d.anchors.length===n&&d.anchors.every(i=>i===-1||inRange(v,i)),'facing map')
   this.anchors=Int32Array.from(d.anchors)
   if(d.body_index?.length){
     check(d.body_index.length===3*n&&d.body_index.every(i=>inRange(k.support.body.n,i)),'body map')
     check(d.body_weight.length===3*n&&d.body_weight.every(Number.isFinite),'body weights')
     this.bodyIndex=Uint32Array.from(d.body_index)
     this.bodyWeight=Float32Array.from(d.body_weight)
   }
   if(d.fade_index?.length){
     check(d.fade_index.length===3*n&&d.fade_index.every(i=>inRange(v,i)),'yoke map')
     check(d.fade_weight.length===3*n&&d.fade_weight.every(Number.isFinite),'yoke weights')
     this.fadeIndex=Uint32Array.from(d.fade_index)
     this.fadeWeight=Float32Array.from(d.fade_weight)
   }
   const g=this.geometry=new T.BufferGeometry()
   this.faces=Uint32Array.from(d.faces)
   g.setIndex(new T.BufferAttribute(this.faces,1))
   this.src=Float32Array.from(d.pos)
   this.ids=Uint8Array.from(d.ids)
   this.weights=Float32Array.from(d.weights)
   g.setAttribute('src',new T.BufferAttribute(this.src,3))
   for(const key of ['position','normal'])g.setAttribute(key,new T.BufferAttribute(new Float32Array(3*n),3).setUsage(T.DynamicDrawUsage))
   const ref=k.look.materials.find(m=>m.name===(isFacing?'K54_Cloth':'K11_Cloth'))
   const uniforms={...ref.uniforms,paint:{value:k.look.white}}
   if(!isFacing)uniforms.baseTint={value:[...new T.Color('#c5c7d1').toArray(),1]}
   this.material=new T.RawShaderMaterial({name:d.name,vertexShader:panelVertex,fragmentShader:ref.fragmentShader,
      uniforms,glslVersion:T.GLSL3,side:T.FrontSide,depthTest:true,depthWrite:true,blending:T.NoBlending,toneMapped:false})
   const mesh=this.mesh=new T.Mesh(g,this.material)
   mesh.name=d.name;mesh.frustumCulled=false;k.scene.add(mesh)
   this.bytes=this.src.byteLength*3+this.faces.byteLength+this.ids.byteLength+this.weights.byteLength+this.anchors.byteLength+(this.bodyIndex?.byteLength||0)+(this.bodyWeight?.byteLength||0)+(this.fadeIndex?.byteLength||0)+(this.fadeWeight?.byteLength||0)
 }
 pose(k,M,visible){
   this.mesh.visible=visible
   if(!visible)return 0
   const {ids,weights,anchors,src,bodyIndex,bodyWeight,fadeIndex,fadeWeight,faces}=this
   const {position:P,normal:N}=this.geometry.attributes
   const p=P.array,delta=k.geo.attributes.delta.array,response=k.geo.attributes.response?.array,b=k.support.body.delta
   for(let j=0,i=0;j<this.count;j++,i+=3){
     const ref=3*anchors[j]
     let x=src[i],y=src[i+1],z=src[i+2]
     let a=0,c=0,d=0
     if(ref>=0){
       x+=delta[ref];y+=delta[ref+1];z+=delta[ref+2]
       if(response){a=response[ref];c=response[ref+1];d=response[ref+2]}
     }else if(bodyIndex){
       for(let h=i;h<i+3;h++){
         const ix=3*bodyIndex[h],w=bodyWeight[h]
         a+=b[ix]*w;c+=b[ix+1]*w;d+=b[ix+2]*w
       }
     }
     if(ref<0&&fadeIndex){
       for(let h=i;h<i+3;h++){
         const ix=3*fadeIndex[h],w=fadeWeight[h]
         x+=delta[ix]*w;y+=delta[ix+1]*w;z+=delta[ix+2]*w
       }
     }
     for(let h=4*j;h<4*j+4;h++){
       const r=16*ids[h],w=weights[h]
       if(!w)continue
       a+=w*(M[r]*x+M[r+4]*y+M[r+8]*z+M[r+12])
       c+=w*(M[r+1]*x+M[r+5]*y+M[r+9]*z+M[r+13])
       d+=w*(M[r+2]*x+M[r+6]*y+M[r+10]*z+M[r+14])
     }
     p[i]=a;p[i+1]=c;p[i+2]=d
   }
   areaNormals(p,faces,N.array);N.needsUpdate=P.needsUpdate=true
   return 8*p.length
 }
 dispose(){this.geometry.dispose();this.material.dispose()}
}

export class Garments{
 constructor(k,buffer){
   const parts=JSON.parse(new TextDecoder().decode(buffer))
   check(parts.length===2&&parts[0].name==='Game_0974'&&parts[1].name==='Game_0975','objects')
   this.k=k;this.outer=true
   const pairs=parts[0].seamPairs,n=k.data.metadata.n
   check(pairs.length>0&&pairs.every(a=>a.length===2&&a.every(i=>inRange(n,i))),'seams')
   const slaves=new Set(pairs.map(a=>a[0]))
   check(!pairs.some(a=>slaves.has(a[1])),'recursive stitch')
   this.pairs=Uint32Array.from(pairs.flat())
   this.parts=parts.map(p=>new Panel(k,p))
   this.bytes=this.parts.reduce((s,r)=>s+r.bytes,this.pairs.byteLength)
 }
 // The sleeve seam is structural, including during fractional samples, raw passes
 // and cross-fades. Updating a local GPU range must never suppress a full Fit upload.
 stitch(attribute,full=false){
   if(!attribute)return 0
   const a=attribute.array,p=this.pairs
   let lo=a.length,hi=0
   for(let h=0;h<p.length;h+=2){
     const i=3*p[h],j=3*p[h+1]
     if(a[i]===a[j]&&a[i+1]===a[j+1]&&a[i+2]===a[j+2])continue
     a[i]=a[j];a[i+1]=a[j+1];a[i+2]=a[j+2]
     lo=Math.min(lo,i);hi=Math.max(hi,i+3)
   }
   if(!hi||full)return 0
   attribute.addUpdateRange(lo,hi-lo);attribute.needsUpdate=true
   return 4*(hi-lo)
 }
 render(M){
   const t=performance.now(),k=this.k,layer=k.support.layer
   let bytes=0
   for(const p of this.parts)bytes+=p.pose(k,M,!k.support.ref&&(p.isFacing?this.outer&&layer==='full':['lining','full'].includes(layer)))
   this.cpu=performance.now()-t
   return bytes
 }
 stats(){
   return {pairs:this.pairs.length/2,cpuMs:this.cpu,panels:this.parts.map(p=>({name:p.mesh.name,vertices:p.count,triangles:p.faces.length/3,visible:p.mesh.visible}))}
 }
 dispose(){for(const p of this.parts)p.dispose()}
}

