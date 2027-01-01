// Diagnostic only. First compare two ordinary character renders. Then classify
// affected pixels with nine one-hot ID channels through the exact depth buffer.
async function go(lab){
 const {CharacterRenderer}=await import('./src/CharacterRenderer.js')
 const {loadCharacter}=await import('./src/CharacterLoader.js')
 const canvas=lab.canvas,W=720,H=870,n=W*H
 const out={size:[W,H],error:[],tests:[],preview:{},views:[],peaks:{},device:lab.k.device,angles:[0,90,180,270]}
 Object.assign(lab.opts,{w:W,h:H})
 const A=new Uint8Array(n*4),B=A.slice(),zero=A.slice(),top=A.slice(),low=A.slice(),arm=A.slice()
 const view={x:0,y:0,z:.853,pitch:.025,span:1.91,trackRoot:true,yaw:0}
 function setup(k){
   const gl=k.gl
   const mesh=k.support.mesh
   const normal=mesh.material
   const mask=normal.clone()
   mask.uniforms={...normal.uniforms,channel:{value:0}}
   const rig=k.data.metadata.rig
   const shoulder=rig[37].pivot,axis=rig[41].pivot.map((v,i)=>v-shoulder[i])
   const norm=Math.hypot(...axis),unit=axis.map(v=>v/norm)
   const elbow=rig[39].pivot.reduce((v,x,j)=>v+unit[j]*(x-shoulder[j]),0)
   const xyz=k.geo.attributes.position.array,[first,count]=k.data.metadata.objs.Game_0941
   let cuff=Infinity
   for(let i=first;i<first+count;i++){
     let t=0
     for(let j=0;j<3;j++)t+=(xyz[i*3+j]-shoulder[j])*unit[j]
     cuff=Math.min(cuff,t)
   }
   out.armCut={elbow,cuff,shoulder,unit}
   mask.vertexShader=normal.vertexShader.replace('zone=int(part);',`zone=int(part);
      if(zone==2||zone==3){
        float t=dot(vec3(abs(position.x),position.yz)-vec3(${shoulder}),vec3(${unit}));
        if(t>=${cuff})zone+=5;
        else if(t>=${elbow})zone=9;
      }`)
   mask.fragmentShader=`precision highp float;
     precision highp int;
     uniform int channel;flat in int zone;out vec4 outputColor;
     void main(){
       int x=zone-channel;
       outputColor=vec4(x==1?1.:0.,x==2?1.:0.,x==3?1.:0.,1.);
     }`
   const read=buf=>gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,buf)
   const img=()=>canvas.toDataURL('image/png')
   const draw=(frame)=>{
     k.render(view,frame)
   }
   function measure(group,id,f,deg,pose){
     view.yaw=deg*Math.PI/180
     mesh.visible=true;mesh.material=normal;draw(pose);read(A)
     mesh.visible=false;draw(pose);read(B)
     mesh.visible=true;mesh.material=mask
     for(const [c,b] of [[99,zero],[0,top],[3,low],[6,arm]]){
       mask.uniforms.channel.value=c;draw(pose);read(b)
     }
     mesh.material=normal
     const rec={group,id,frame:f,yaw:deg,changed:0,alphaGain:0,subject:0,zones:Array(10).fill(0),envelope:[W,H,-1,-1]}
     let max=0
     for(let i=0;i<A.length;i+=4){
       if(A[i+3]>2)rec.subject++
       const e=Math.max(Math.abs(A[i]-B[i]),Math.abs(A[i+1]-B[i+1]),Math.abs(A[i+2]-B[i+2]),Math.abs(A[i+3]-B[i+3]))
       if(e<=2)continue
       rec.changed++;if(A[i+3]-B[i+3]>2)rec.alphaGain++
       const px=(i>>2)%W,py=H-1-Math.floor((i>>2)/W),bb=rec.envelope
       bb[0]=Math.min(bb[0],px);bb[1]=Math.min(bb[1],py);bb[2]=Math.max(bb[2],px);bb[3]=Math.max(bb[3],py)
       let zone=0,val=2
       for(let j=0;j<3;j++){
         const x=top[i+j]-zero[i+j],y=low[i+j]-zero[i+j]
         if(x>val){val=x;zone=1+j}
         if(y>val){val=y;zone=4+j}
         const z=arm[i+j]-zero[i+j]
         if(z>val){val=z;zone=7+j}
       }
       rec.zones[zone]++;max=Math.max(e,max)
     }
     if(!rec.changed)rec.envelope=null
     rec.cuff=rec.zones[7]+rec.zones[8];rec.sleeve=rec.zones[2]+rec.zones[3]+rec.cuff+rec.zones[9];rec.maxDiff=max
     out.views.push(rec)
     for(const metric of ['sleeve','cuff','changed']){
       for(const scope of [group,'all',...(deg===0?['front']:[])]){
         const key=scope+'_'+metric
         if((out.peaks[key]?.[metric]??-1)<rec[metric]){
           out.peaks[key]=rec
           if(scope==='all'||scope==='front'){
             mesh.visible=true;draw(pose);out.preview[key]=img()
             mesh.visible=false;draw(pose);out.preview[key+'_without']=img();mesh.visible=true
           }
         }
       }
     }
     const err=gl.getError()
     if(err)out.error.push([group,id,f,deg,err])
   }
   return {measure,dispose(){mask.dispose()}}
 }
 const current=setup(lab.k)
 lab.mode('auto').overlay({wire:false,support:false})
 for(const c of lab.clips){
   await lab.select(c.id,0)
   const samples=[...new Set(Array.from({length:7},(_,i)=>Math.round((c.frames-1)*i/6)))]
   for(const frame of samples){
     lab.seek(frame)
     for(const deg of out.angles)current.measure(c.split,c.id,frame,deg,lab.k.last)
   }
 }
 current.dispose();lab.dispose()
 const base=new URL('./assets/',location.href)
 const ctl=new AbortController(),k=new CharacterRenderer(canvas,{aa:true,capture:true})
 await k.attach(await loadCharacter({base,full:'turn',signal:ctl.signal}),base,ctl.signal,'normal')
 k.size(W,H)
 const earlier=setup(k)
 for(const frame of [719,750,793,844,893,1057,1065,1192,1344,1397]){
   const pose=k.motion.raw(frame)
   for(const deg of out.angles)earlier.measure('history',frame<1301?'main':'turn',frame,deg,pose)
 }
 earlier.dispose()
 out.tests.push(['view count',out.views.length===292],['no GL error',!out.error.length])
 document.body.textContent='RESULT'+JSON.stringify(out)+'ENDRESULT'
}
