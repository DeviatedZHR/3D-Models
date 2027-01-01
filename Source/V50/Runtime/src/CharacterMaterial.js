import T from '../vendor/three.js'
import {lighting} from './Light.js'

export class CharacterMaterial {
 constructor(data,base,signal){
   this.meta=data.metadata;this.base=base;this.signal=signal;
   this.pool=new Map();this.sizes={};this.bytes=0;this.face='neutral';
   this.palette=new T.DataTexture(new Float32Array(this.meta.bones*16),4,this.meta.bones,T.RGBAFormat,T.FloatType);
   this.palette.needsUpdate=true;
   this.white=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);this.white.needsUpdate=true
   this.uniforms={};
   for(const name of ['view','frame','camera','headRight','headForward','headUp','headPivot','sun','tune','viewEye','followXY','lids','v43','clothPaint']) this.uniforms[name]={value:null};
   this.uniforms.palette={value:this.palette}
 }
 async image(file){
   if(this.pool.has(file))return this.pool.get(file);
   const r=await fetch(new URL(file,this.base),{signal:this.signal});
   if(!r.ok)throw Error('Missing '+file)
   const b=await r.blob();this.bytes+=b.size;const url=URL.createObjectURL(b),img=new Image()
   try{img.src=url;await img.decode();if(this.signal.aborted)throw new DOMException('Cancelled','AbortError')}
   finally{URL.revokeObjectURL(url)}
   const tex=new T.Texture(img);
   tex.name=file;tex.flipY=true;tex.colorSpace=file==='FaceSDF.png'?T.NoColorSpace:T.SRGBColorSpace;
   tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;tex.needsUpdate=true
   this.sizes[file]={w:img.width,h:img.height,bytes:b.size};
   if(this.pool.has(file)){tex.dispose();return this.pool.get(file)}
   this.pool.set(file,tex);return tex
 }
 async init(quality){
   const src=async name=>{const r=await fetch(new URL(name,import.meta.url),{signal:this.signal});if(!r.ok)throw Error(name);return r.text()}
   const [v,f,...tex]=await Promise.all([src('character.vert.glsl'),src('character.frag.glsl'),
    ...this.meta.tex.map(t=>this.image(t.replace('body.png',quality==='high'?'body-hd.webp':'body.webp')))])
   this.quality=quality;this.textures=tex;this.uniforms.fieldMap={value:tex[this.meta.tex.indexOf('FaceSDF.png')]}
   this.materials=this.meta.draw.map((d,j)=>{
    const tr=d.kind===9;
    // K54 is untextured. Its K19 neighbours keep their own UV paint, with the
    // highlight component matched to K10 rather than a change in exposure.
    if(d.slot===54)d={...d,base:[.0144438,.0307134,.1499598,1]}
    if(d.slot===19)d={...d,params:[...d.params.slice(0,3),.042],effects:[.028,d.effects[1]]}
    const mat=new T.RawShaderMaterial({name:d.name,glslVersion:T.GLSL3,vertexShader:v,fragmentShader:f,
      uniforms:{...this.uniforms,kind:{value:d.kind},slot:{value:d.slot},baseTint:{value:d.base},params:{value:d.params},effects:{value:d.effects},paint:{value:d.paint<0?this.white:tex[d.paint]}},
      side:d.kind===11?T.BackSide:T.DoubleSide,transparent:tr,depthWrite:!tr,depthTest:true,
      blending:tr?T.CustomBlending:T.NoBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,premultipliedAlpha:true,toneMapped:false});
    mat.forceSinglePass=true;return mat
   })
   return this
 }
 async setFace(k){
   const name={original:'FaceOriginal.png',temporary:'FaceTemp.png',neutral:'FaceNeutral.png'}[k]
   if(!name)throw Error(k)
   this.wantFace=k;const t=await this.image(name);if(this.wantFace!==k)return
   this.face=k;this.swap(this.meta.tex.indexOf('FaceNeutral.png'),t)
 }
 swap(i,t){this.textures[i]=t;this.meta.draw.forEach((d,j)=>{if(d.paint===i)this.materials[j].uniforms.paint.value=t})}
 async qualityTo(k){
   this.wantQuality=k
   const textures=await Promise.all([3,4].map(i=>this.image(this.meta.tex[i].replace('body.png',k==='high'?'body-hd.webp':'body.webp'))))
   if(this.wantQuality!==k)return
   this.swap(3,textures[0]);this.swap(4,textures[1]);this.quality=k
   for(const [file,t]of this.pool)if(file.endsWith('.webp')&&!textures.includes(t)){t.dispose();this.pool.delete(file)}
 }
 update(M,m,c,s,w,h){
    this.palette.image.data.set(M);this.palette.needsUpdate=true;
    const l=lighting(this.meta,M,m,c,s,w,h),a=c.yaw,b=c.pitch;
    // Long takes travel further than the fixed web portrait camera's near plane.
    // Follow Root in camera space without editing or cancelling world-space animation.
    if(m.raw){
     const blink=this.meta.faceAction.Blink,[u,v,t]=m.take
     const amount=blink?blink[u-this.meta.start]*(1-t)+blink[v-this.meta.start]*t:0
     l.lids=[amount,amount]
    }else l.lids=m.eyes
    l.v43=this.meta.shapeSource?.startsWith('V43')?1:0
    l.followXY=(this.meta.start===701||m.lab)&&c.trackRoot!==false?[M[12],M[13]]:[0,0]
    l.viewEye=[l.followXY[0]+Math.sin(a)*Math.cos(b)/.18,c.z+Math.sin(b)/.18,l.followXY[1]-Math.cos(a)*Math.cos(b)/.18]
    l.clothPaint=s.clothPaint?1:0
    l.tune=[s.retro?0:1,s.ambient,s.toon?1:0,s.line]
    for(const k of Object.keys(l)) this.uniforms[k].value=l[k]
 }
 dispose(){for(const m of this.materials||[])m.dispose();for(const t of this.pool.values())t.dispose();this.pool.clear();this.white.dispose();this.palette.dispose();this.textures=[]}
}
