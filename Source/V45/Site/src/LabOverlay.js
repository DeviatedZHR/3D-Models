import T from '../vendor/three.js'
import {mix} from './math.js'

// The same camera uniforms as the character. Visibility through cloth is intentional.
export class LabOverlay{
 constructor(k){
   const g=new T.BufferGeometry(),u=k.look.uniforms
   this.p=new T.BufferAttribute(new Float32Array(18000*3),3).setUsage(T.DynamicDrawUsage)
   this.c=new T.BufferAttribute(new Uint8Array(18000*3),3,true).setUsage(T.DynamicDrawUsage)
   g.setAttribute('position',this.p);g.setAttribute('tint',this.c)
   const mat=new T.RawShaderMaterial({
     glslVersion:T.GLSL3,depthTest:false,depthWrite:false,transparent:true,
     uniforms:{view:u.view,frame:u.frame,camera:u.camera,followXY:u.followXY},
     vertexShader:`precision highp float;
       in vec3 position, tint;
       uniform mat3 view;
       uniform vec2 followXY;
       uniform vec4 frame,camera;
       out vec3 rgb;
       void main(){
         vec3 v=view*(position+vec3(.017,0.,0.)-vec3(followXY,camera.x));
         float d=1.-v.z*.18;
         gl_Position=vec4(v.xy*frame.xy+frame.zw*d,-v.z*.35,d);
         rgb=tint;
       }`,
     fragmentShader:`precision highp float;
       in vec3 rgb;
       out vec4 col;
       void main(){col=vec4(rgb,.86);}`
   })
   this.lines=new T.LineSegments(g,mat);this.lines.frustumCulled=false
   k.scene.add(this.lines);this.lines.visible=false
   this.rig=k.data.metadata.rig;this.caps=null
 }
 update(take,a,b,t,previous,w,pose,bones,colliders){
   this.lines.visible=bones||colliders
   if(take.caps){
     const stride=take.caps.length/take.frames
     if(this.caps?.length!==stride)this.caps=new Float32Array(stride)
     for(let i=0;i<stride;i++){
       const v=mix(take.caps[stride*a+i],take.caps[stride*b+i],t)
       this.caps[i]=previous?mix(previous[i],v,w):v
     }
     // During a take transition a straight interpolation of endpoints cuts corners
     // when a limb rotates. Reattach today's bone-local offsets to the blended FK.
     // Engine/pose.py defines the order. Unblended integer frames use the packet.
     if(previous&&stride===16*7){
       const map=[[5,5],[3,3],[2,2],[1,1]]
       for(const [arm,leg] of [[37,101],[64,109]])
         map.push([arm,arm+2],[arm+2,arm+4],[arm+4,arm+8],[arm+8,arm+10],[leg,leg+2],[leg+2,leg+4])
       const offset=new T.Vector3(),pivot=new T.Vector3(),q=new T.Quaternion()
       for(let k=0;k<16;k++)for(let j=0;j<2;j++){
         const i=7*k+3*j,p=7*map[k][j]
         offset.fromArray(take.caps,i).sub(pivot.fromArray(take.anim,p+4))
          .applyQuaternion(q.fromArray(take.anim,p).normalize().invert())
          .applyQuaternion(q.fromArray(pose,p).normalize())
          .add(pivot.fromArray(pose,p+4)).toArray(this.caps,i)
       }
     }
   }else this.caps=null
   if(!this.lines.visible)return
   let n=0
   const P=this.p.array,C=this.c.array
   const append=(v,c)=>{v.toArray(P,n);C.set(c,n);n+=3}
   const a0=new T.Vector3(),a1=a0.clone(),temp=a0.clone()
   if(colliders&&this.caps){
     const yellow=[255,163,40],gold=[255,219,82]
     const axis=a0.clone(),e=a0.clone(),f=a0.clone(),cur=a0.clone(),prev=a0.clone()
     const point=(A,radius,phi,theta)=>{
       const h=radius*Math.cos(theta)
       return cur.copy(A).addScaledVector(e,h*Math.cos(phi)).addScaledVector(f,h*Math.sin(phi)).addScaledVector(axis,radius*Math.sin(theta))
     }
     for(let i=0;i<this.caps.length;i+=7){
       a0.fromArray(this.caps,i);a1.fromArray(this.caps,i+3)
       const r=this.caps[i+6]
       if(!(r>0))continue
       axis.copy(a1).sub(a0)
       if(axis.lengthSq()<1e-12)axis.set(0,0,1)
       else axis.normalize()
       e.crossVectors(axis,Math.abs(axis.z)<.9?temp.set(0,0,1):temp.set(1,0,0)).normalize()
       f.crossVectors(axis,e)
       const pi=Math.PI
       // End rings, longitudinal rails and two half-spheres per capsule.
       for(let end=0;end<2;end++){
         const A=end?a1:a0
         for(let j=0;j<=24;j++){
           point(A,r,j*pi/12,0)
           if(j){append(prev,yellow);append(cur,yellow)}
           prev.copy(cur)
         }
         for(let j=0;j<4;j++){
           const phi=j*pi/2
           for(let z=0;z<=8;z++){
             point(A,r,phi,z*pi/16*(end?1:-1))
             if(z){append(prev,yellow);append(cur,yellow)}
             prev.copy(cur)
           }
           if(!end){append(point(a0,r,phi,0),gold);append(point(a1,r,phi,0),gold)}
         }
       }
     }
   }
   if(bones){
     const teal=[25,249,231],blue=[87,186,255]
     this.rig.forEach(({name,parent},i)=>{
       if(parent<1)return
       const c=name.startsWith('DEF-')?teal:blue
       append(a0.fromArray(pose,parent*7+4),c);append(a1.fromArray(pose,i*7+4),c)
     })
   }
   if(n>P.length)throw Error('Overlay overflow')
   this.lines.geometry.setDrawRange(0,n/3)
   for(const attr of [this.p,this.c]){attr.clearUpdateRanges();attr.addUpdateRange(0,n);attr.needsUpdate=true}
 }
 dispose(){this.lines.geometry.dispose();this.lines.material.dispose()}
}

