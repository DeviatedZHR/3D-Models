from pathlib import Path
import re,shutil
work=Path(__file__).resolve().parent
root=work.parent
old=root/'Rebuild/V42/Site'
out=root/'Site'
def patch(file,*pairs):
 s=(old/file).read_text('utf8')
 for a,b in pairs:
  assert a in s,(file,a)
  s=s.replace(a,b)
 (out/file).write_text(s,'utf8')
patch('index.html',('KEYSTONE 42','KEYSTONE 43'),('>42</small>','>43</small>'),('V42 分层','V43 分层'),('回到 V42','回到 V43'))
patch('src/main.js',(" ui('canvas').addEventListener('pointerdown',()=>{if(replay||character.frame!=null)interactive()})"," // Orbit, zoom and seek remain independent of the performance state."))
patch('src/InteractionController.js',
 ('const kind=y>.44?',"""const kind=api.frame!=null||!this.opaqueAt(e)?null:y>.44?"""),
 ("    if(kind==='head'){this.state.held=true;api.touch(kind,this.press.sign)}",""),
 ("if(e.type==='pointerup'&&!p.moved&&p.kind!=='head')","if(e.type==='pointerup'&&!p.moved&&p.kind&&api.frame==null)"),
 ("if(!pet&&press.kind==='head'&&", "if(!pet&&api.frame==null&&press.kind==='head'&&!a.dragging&&"),
 (" sample(){",""" // Only read on press. Repaint the last pose in the same task because preserveDrawingBuffer is normally false.
 opaqueAt(e){
  const {canvas:c,k,pose,lastView}=this.api
  if(!k||!pose||!lastView)return false
  const b=c.getBoundingClientRect(),x=Math.floor((e.clientX-b.left)*c.width/b.width),y=c.height-1-Math.floor((e.clientY-b.top)*c.height/b.height)
  if(x<0||x>=c.width||y<0||y>=c.height)return false
  k.render(lastView,pose)
  const gl=k.gl,px=this.pixel??=new Uint8Array(4)
  gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px)
  return px[3]>44
 }
 sample(){"""))
patch('src/AnimationController.js',
 ('const ranges=new Set();',"""// V42 stores horizontal gaze in bilateral sparse rows. Resolve side once from bind-space X.
 const eyeSide=new Uint8Array(metadata.n)
 if(arguments[0].V){
   const V=arguments[0].V,xyz=new Float32Array(V.buffer,V.byteOffset,V.byteLength/4)
   for(const [name,,at,count] of rigData.faceKeys)if(name==='LookRight'||name==='LookLeft'){
    for(let j=at;j<at+count;j++){const k=rigData.ids[j];eyeSide[k]=xyz[k*9]>=0?0:1}
   }
 }
 const ranges=new Set();"""),
 ('function add(target,row,amount){','function add(target,row,amount,gaze=false){'),
 ('target[k]+=del[j]*scale;target[k+1]+=del[j+1]*scale;target[k+2]+=del[j+2]*scale;',"""const a=gaze?scale*(1-m.eyes[eyeSide[ids[i]]]):scale;
            target[k]+=del[j]*a;target[k+1]+=del[j+1]*a;target[k+2]+=del[j+2]*a;"""),
 ('LookRight:Math.max(0,x)*open,LookLeft:Math.max(0,-x)*open','LookRight:Math.max(0,x),LookLeft:Math.max(0,-x)'),
 ('if(v)add(delta,key,v);',"if(v)add(delta,key,v,key[0]==='LookRight'||key[0]==='LookLeft');"),
 ('function createMotion({metadata,rigData}){','function createMotion({metadata,rigData,V:bind}){'),('if(arguments[0].V){','if(bind){'),('const V=arguments[0].V','const V=bind'))
patch('src/CharacterLoader.js',('V42 GLB','V43 GLB'))
shutil.copyfile(root/'Wings/WingFlow.js',out/'src/WingFlow.js')
patch('src/CharacterRenderer.js',("import T from","import {installWings} from './WingFlow.js'\nimport T from"),
 ('   await mat.init(quality)',"""   const part=async file=>{
     const r=await fetch(new URL(file,base),{signal});if(!r.ok)throw Error(file)
     const bytes=await r.arrayBuffer();data.stats.bytes+=bytes.byteLength
     data.stats.files[file]={received:bytes.byteLength}
     return file.endsWith('.gz')&&new Uint8Array(bytes)[0]===31 ? new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():bytes
   }
   const classic=data.stats.mode.startsWith('V41')
   const [,surface,wings]=await Promise.all([mat.init(quality),classic?null:part('surface.gz'),classic?null:part('wings.bin')])"""),
 ('   this.data.V=null',"""   if(surface&&surface.byteLength!==m.n*4+41340) throw Error('Invalid surface attribute')
   if(surface){
     // Only the K47–49 hair brush reads this float. The GLB retains the original UV.
     const along=new Int16Array(surface,m.n*4)
     for(let j=0;j<along.length;j++)uv[2*(27761+j)]=along[j]/128
   }
   attr('surface',4,surface?new Uint8Array(surface,0,m.n*4):new Uint8Array(m.n*4),true)
   this.baseBytes+=m.n*4
   if(wings)this.sortBundles=installWings(geo,m,wings)
   this.data.V=null"""),('   this.sortWings(m,M,c)','   if(this.sortBundles)this.bytes+=this.sortBundles(M,c,m);else this.sortWings(m,M,c)'),
 ('dispose(){this.scene.clear()', 'dispose(){this.sortBundles=null;this.scene.clear()'))
patch('src/CharacterMaterial.js',("'followXY'","'followXY','lids','v43'"),('    l.followXY=',"""    if(m.raw){
     const blink=this.meta.faceAction.Blink,[u,v,t]=m.take
     const amount=blink?blink[u-this.meta.start]*(1-t)+blink[v-this.meta.start]*t:0
     l.lids=[amount,amount]
    }else l.lids=m.eyes
    l.v43=this.meta.shapeSource?.startsWith('V43')?1:0
    l.followXY="""))
patch('src/character.vert.glsl',('uniform highp sampler2D palette;',"""layout(location=6) in vec4 surface;
out vec4 details;
out vec3 moved;
uniform highp sampler2D palette;"""),('    vec3 n=mat3(skin)*normalOS;',"""    vec3 n=mat3(skin)*normalOS;
    details=vec4((mat3(skin)*(2.*surface.rgb-1.)).xzy,surface.a);
    moved=src+delta;"""))
s=(work/'bundle.py').read_text()
if 'WingFlow' not in s:
 s=s.replace("'CharacterMaterial','CharacterRenderer'","'CharacterMaterial','WingFlow','CharacterRenderer'").replace("'model.json','character.glb.gz'","'model.json','character.glb.gz','surface.gz','wings.bin'")
 (work/'bundle.py').write_text(s)


patch('src/ExpressionController.js',('   const syllable=', '''   // Settle the residue of the procedural spring after deliberate closure.
   for(let side=0;side<2;side++)if(m.eyes[side]<1e-5)m.eyes[side]=0
   const syllable='''))
