import {Garments} from './Garments.js'
import {Anatomy} from './Anatomy.js'
import {contactLayers} from './Contact.js'
import {installWings} from './WingFlow.js'
import T from '../vendor/three.js'
import {CharacterMaterial} from './CharacterMaterial.js'
import {createMotion} from './AnimationController.js'
export class CharacterRenderer{
 constructor(canvas,opts){
   const gl=canvas.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:opts.aa!==false,powerPreference:'high-performance',preserveDrawingBuffer:!!opts.capture})
   if(!gl)throw Error('WebGL 2 unavailable')
   this.gl=gl;this.canvas=canvas;
   this.renderer=new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:opts.aa!==false})
   this.renderer.setClearColor(0,0);this.renderer.sortObjects=false
   this.renderer.debug.onShaderError=(g,p,v,f)=>{throw Error(g.getProgramInfoLog(p)+' '+g.getShaderInfoLog(v)+' '+g.getShaderInfoLog(f))}
   this.scene=new T.Scene();this.camera=new T.Camera();
   this.settings={light:-32*Math.PI/180,ambient:1,rim:1,line:1,toon:true,retro:false,sleeve:true,neck:true,lapel:true,skirt:true};
   const info=gl.getExtension('WEBGL_debug_renderer_info')
   this.device=info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER)
 }
 async attach(data,base,signal,quality){
   this.data=data;this.motion=createMotion(data)
   const {V,I,rigData,metadata:m}=data;
   const mat=this.look=new CharacterMaterial(data,base,signal);
   const part=async file=>{
     const r=await fetch(new URL(file,base),{signal});if(!r.ok)throw Error(file)
     const bytes=await r.arrayBuffer();data.stats.bytes+=bytes.byteLength
     data.stats.files[file]={received:bytes.byteLength}
     return file.endsWith('.gz')&&new Uint8Array(bytes)[0]===31 ? new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():bytes
   }
   const classic=data.stats.mode.startsWith('V41')
   const lab=data.stats.mode==='V50 lab'
   const [,surface,wings,body,oldBody,archive,overlay,panels,patch]=await Promise.all([mat.init(quality),classic?null:part('surface.gz'),classic?null:part('wings.bin'),classic?null:part('anatomy.gz'),null,classic||lab?null:part(m.start===719?'interactive-body.gz':'legacy-body.gz'),classic||lab?null:part(m.start===719?'interactive-overlay.gz':'legacy-overlay.gz'),classic?null:part('garments50.json'),classic||lab?null:Promise.all((m.end===1397?['full-contact.gz','turn-contact.gz']:m.end===1276?['full-contact.gz']:['contacts.gz']).map(part))])
   const geo=this.geo=new T.BufferGeometry()
   const attr=(key,n,A,norm=false)=>geo.setAttribute(key,new T.BufferAttribute(A,n,norm))
   const p=new Float32Array(3*m.n),uv=new Float32Array(2*m.n),normal=new Int8Array(3*m.n),ids=new Uint8Array(4*m.n),weights=new Uint16Array(4*m.n);
   const fl=new Float32Array(V.buffer,V.byteOffset,V.byteLength/4),si=new Int8Array(V.buffer,V.byteOffset,V.byteLength),w=new Uint16Array(V.buffer,V.byteOffset,V.byteLength/2)
   for(let i=0;i<m.n;i++){
    for(let j=0;j<3;j++){p[i*3+j]=fl[i*9+j];normal[i*3+j]=si[36*i+20+j]}
    uv[i*2]=fl[9*i+3];uv[i*2+1]=fl[9*i+4]
    for(let j=0;j<4;j++){ids[i*4+j]=V[i*36+24+j];weights[i*4+j]=w[i*18+14+j]}
   }
   attr('src',3,p);geo.setAttribute('position',geo.getAttribute('src'));attr('st',2,uv);attr('normalOS',3,normal,true);attr('ids',4,ids);attr('weights',4,weights,true)
   attr('delta',3,rigData.delta);geo.setIndex(new T.BufferAttribute(I,1));this.delta=geo.getAttribute('delta');this.delta.setUsage(T.DynamicDrawUsage)
   this.baseBytes=p.byteLength+uv.byteLength+normal.byteLength+ids.byteLength+weights.byteLength+I.byteLength+rigData.delta.byteLength+64*m.bones;
   this.mesh=new T.Mesh(geo,mat.materials);this.mesh.frustumCulled=false
   this.scene.add(this.mesh);this.wings=[];this.opaque=[];
   m.draw.forEach((d,i)=>{
    geo.addGroup(d.start,d.count,i)
    if(d.kind!==9)this.opaque.push(geo.groups[i])
    else{
      const a=[];for(let j=d.start;j<d.start+d.count;j+=Math.max(1,Math.floor(d.count/50)))a.push(I[j])
      this.wings.push({group:geo.groups[i],idx:a})
    }
   })
   if(surface&&surface.byteLength!==m.n*4+41340) throw Error('Invalid surface attribute')
   if(surface){
     // Only the K47–49 hair brush reads this float. The GLB retains the original UV.
     const along=new Int16Array(surface,m.n*4)
     for(let j=0;j<along.length;j++)uv[2*(27761+j)]=along[j]/128
   }
   attr('surface',4,surface?new Uint8Array(surface,0,m.n*4):new Uint8Array(m.n*4),true)
   this.baseBytes+=m.n*4
   if(wings)this.sortBundles=installWings(geo,m,wings)
   if(patch)this.contact=contactLayers(T,geo,m.n,patch,overlay)
   if(this.contact)this.baseBytes+=15*m.n
   if(body){this.support=new Anatomy(this,body,oldBody,archive);this.baseBytes+=this.support.bytes}
   if(panels){this.garments=new Garments(this,panels);this.baseBytes+=this.garments.bytes}
   this.data.V=null
 }
 sortWings(m,M,c){
   if(!this.wings.length)return
   const a=this.geo.attributes,P=a.src.array,w=a.weights.array,idx=a.ids.array,D=a.delta.array
   for(const wing of this.wings){
    let d=0
    for(const i of wing.idx){
     const x=P[3*i]+D[3*i],y=P[3*i+1]+D[3*i+1],z=P[3*i+2]+D[3*i+2]
     for(let j=4*i;j<4*i+4&&w[j];j++){
       const o=16*idx[j],v=w[j]/65535
       d+=v*((M[o]*x+M[o+4]*y+M[o+8]*z+M[o+12])*Math.sin(c.yaw)-(M[o+1]*x+M[o+5]*y+M[o+9]*z+M[o+13])*Math.cos(c.yaw))
     }
    }
    wing.depth=d/wing.idx.length
   }
   this.wings.sort((a,b)=>a.depth-b.depth);this.wings.forEach((v,i)=>{this.geo.groups[this.opaque.length+i]=v.group})
 }
 render(c,m){
   const g=this.gl;let before=performance.now()
   const M=this.motion.poseMatrices(m)
   if(m!==this.last){
    this.motion.deform(m);this.delta.clearUpdateRanges()
    let n=this.delta.array.length
    if(!this.data.rigData.changed){
     n=0;for(const [u,v] of this.motion.faceRanges){this.delta.addUpdateRange(u,v-u);n+=v-u}
    }
    this.bytes=4*n+M.byteLength+(this.garments?.stitch(this.delta,this.data.rigData.changed)||0);this.delta.needsUpdate=true;this.last=m
   }
   if(this.contact)this.bytes+=this.contact(m.take,this.settings)
   if(this.garments)this.bytes+=this.garments.stitch(this.geo.attributes.response)
   this.animMs=performance.now()-before
   this.look.update(M,m,c,this.settings,this.canvas.width,this.canvas.height)
   if(this.sortBundles)this.bytes+=this.sortBundles(M,c,m);else this.sortWings(m,M,c)
   if(this.support)this.bytes+=this.support.render(M,m)
   if(this.garments)this.bytes+=this.garments.render(M)
   this.renderer.render(this.scene,this.camera)
   this.cpuMs=performance.now()-before
   return M
 }
 size(w,h){if(w!==this.canvas.width||h!==this.canvas.height)this.renderer.setSize(w,h,false)}
 stats(){
   const i=this.renderer.info,look=this.look,sz=look.sizes;
   const textures=[...look.pool.keys()].reduce((x,n)=>x+sz[n].w*sz[n].h*4*4/3,0)
   return {garments:this.garments?.stats(),support:this.support?.stats()??null,revision:T.REVISION,device:this.device,calls:i.render.calls,triangles:i.render.triangles,textureCount:i.memory.textures,geometries:i.memory.geometries,programs:i.programs?.length,uploads:this.bytes,geometryBytes:this.baseBytes,textureBytes:Math.round(textures),textureTransfers:look.bytes,textureFiles:sz,antiAlias:this.gl.getContextAttributes().antialias}
 }
 dispose(){this.garments?.dispose();this.garments=null;this.support?.dispose();this.support=null;this.contact=null;this.sortBundles=null;this.scene.clear();this.geo?.dispose();this.look?.dispose();this.renderer.dispose();this.last=this.data=this.geo=this.mesh=this.look=this.motion=this.delta=null}
}
