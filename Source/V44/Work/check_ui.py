from pathlib import Path
p=Path(__file__).resolve().parent
s=(p.parent/'Rebuild/V42/ui-check.js').read_text('utf8')
s=s.replace(" if(p){", """ // Authoritative blank and solid hit tests, independent of bounding box.
 let calls=[]
 const touch=app.touch.bind(app)
 app.touch=(k,sign)=>{calls.push(k);return touch(k,sign)}
 const empty=(str)=>{
   const box=app.canvas.getBoundingClientRect()
   target.dispatchEvent(new PointerEvent('pointer'+str,{clientX:box.x+4,clientY:box.y+3,pointerId:12,button:0,bubbles:true}))
 }
 empty('down');empty('up');tick();check('transparent corner ignored',calls.length===0,calls.slice())
 if(p){""")
s=s.replace("  click('#mouth');tick(9)", """  const k=app.k,mo=k.motion,rc=k.data.rigData,pts=k.geo.attributes.src.array;
  function lookDX(eyes,v){
    const m={...app.pose,raw:false,face:[0,0,v,0],action:0,eyes}
    const saved=new Float32Array(mo.deform({...m,face:[0,0,0,0]})),diff=mo.deform(m)
    let result=[0,0]
    for(const row of rc.faceKeys)if(row[0]==='LookRight'){
      for(let j=row[2];j<row[2]+row[3];j++){
        let i=3*rc.ids[j],s=pts[i]>0?0:1
        result[s]=Math.max(result[s],Math.abs(diff[i]-saved[i])*1e3)
      }
    }
    return result
  }
  for(const x of [-.77,.77]){
    const base=lookDX([0,0],x),left=lookDX([1,0],x),right=lookDX([0,1],x)
    check('gaze survives wink '+x,Math.min(...base)>.1&&Math.abs(left[1]-base[1])<.001&&Math.abs(right[0]-base[0])<.001&&left[0]===0&&right[1]===0,[base,left,right])
  }
  click('#mouth');tick(9)""")
s=s.replace("  click('#run');tick(30);", """  const count=calls.length
  change('#seek',844,'input');tick();const yaw=app.cam.yaw
  pointer('down',0,.7);pointer('move',.54,.78);tick(3);pointer('up',.54,.78);tick(6)
  check('orbit while fixed F844',app.frame===844&&app.pose.raw&&Math.abs(app.cam.yaw-yaw)>.02&&calls.length===count,[app.frame,app.cam.yaw,calls.slice(count)])
  tick(3);tap(0,0);tick();check('touch cannot interrupt seek',app.frame===844&&calls.length===count)
  change('#seek',883,'input');tick();
  click('#run');tick(30);""")
(p/'ui-check.js').write_text(s,'utf8')

