// Depth-tested surface visibility diagnostic. Not a collision detector.
const canvas=document.createElement('canvas'),k=new CharacterRenderer(canvas,{capture:true,aa:false})
const base=new URL('/V44/Site/assets/',location.href),r=await loadCharacter({base,full:'turn'})
await k.attach(r,base,new AbortController().signal,'normal')
const out={frames:[],description:'right/left visible pixels, before, after. Wrist + 15 mm in rest space. Same depth, no AA, no alpha thresholds on hand.'}
const rig=r.metadata.rig,cut=(name)=>rig.find(t=>t.name===name).pivot
for(const mat of k.look.materials){
 mat.vertexShader=mat.vertexShader.replace('void main()', 'out highp vec2 id44;void main()')
 let pass='id44=vec2(0.);'
 for(const [side,id,ch] of [['L','Game_0848','y'],['R','Game_0844','x']]){
  const p=cut('DEF-Wrist.'+side),a=cut('DEF-Finger_Middle1.'+side)
  const [j,n]=r.metadata.objs[id]
  pass+='if(gl_VertexID>='+j+'&&gl_VertexID<'+(j+n)+')id44.'+ch+'=step(.015,dot(src-vec3('+p+'),normalize(vec3('+a+')-vec3('+p+'))));'
 }
 mat.vertexShader=mat.vertexShader.replace('ivec4 bone=',pass+'ivec4 bone=')
 mat.fragmentShader='precision highp float;in highp vec2 id44;out vec4 frag;void main(){frag=vec4(id44,0.,1.);}'
}
const w=532,h=532,gl=k.gl,buf=new Uint8Array(w*h*4);k.size(w,h)
k.render({x:0,y:0,z:.81,yaw:0,pitch:.025,span:1.12},k.motion.raw(719))
for(const v of plans.filter(v=>v.cx!==undefined)){
 let row={id:v.id,frame:v.frame,counts:[]}
 for(const on of [false,true]){
   Object.assign(k.settings,{neck:on,lapel:on,sleeve:on,skirt:on})
   k.render({...v,x:0,y:0,span:v.id.startsWith('zoom')?.76:1.12,z:v.frame>=1057&&v.frame<=1065?.68:.81},k.motion.raw(v.frame))
   gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,buf)
   if(gl.getError())throw Error(v.id)
   let l=0,ri=0
   for(let i=0;i<buf.length;i+=4){ri+=buf[i]>127;l+=buf[i+1]>127}
   row.counts.push([ri,l])
 }
 out.frames.push(row)
}
k.dispose()
document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'