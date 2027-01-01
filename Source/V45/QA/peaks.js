import {MotionLab} from '/Site/src/MotionLab.js'
try{
const w=630,h=454,caption=222,pad=16,header=104,stride=h+pad
const web=document.createElement('canvas'),lab=await new MotionLab(web,{manual:true,w,h}).load()
const page=document.createElement('canvas');page.width=caption+2*(w+pad);page.height=header+shots.length*stride+42
const g=page.getContext('2d',{alpha:false})
g.fillStyle='#17263e';g.fillRect(0,0,page.width,page.height)
function text(t,x,y,size,color='#e7effc',weight=500){
 g.fillStyle=color;g.font=weight+' '+size+'px "Segoe UI","Microsoft YaHei UI",sans-serif';g.fillText(t,x,y)
}
text('KEYSTONE    /    45',24,39,16,'#99c6f8',600)
text('接触峰值复核',24,76,24,'#f1f6fe',600)
text('01   原始重定向',caption+3,71,25,'#ffe0bf',600)
text('02   通用自动修正',caption+w+pad+3,71,25,'#9be6d4',600)
for(let i=0;i<shots.length;i++){
 const a=shots[i],y=header+i*stride
 await lab.select(a.id,0)
 lab.seek(a.frame)
 const yaw=a.angle*Math.PI/180,pitch=a.pitch*Math.PI/180
 const [cx,cy,z]=a.point
 const root=lab.anim,dx=cx+.017-root[4],dy=cy-root[5]
 const x0=Math.cos(yaw)*dx+Math.sin(yaw)*dy,depth=Math.sin(yaw)*dx-Math.cos(yaw)*dy
 const d=1-.18*Math.cos(pitch)*depth,span=.445
 const view={yaw,pitch,z,span,x:-2*h*x0/(w*span*d),y:2*Math.sin(pitch)*depth/(span*d),trackRoot:true}
 a.view=view
 lab.camera(view)
 for(const [j,mode]of ['raw','auto'].entries()){
   lab.mode(mode)
   if(lab.k.gl.getError())throw Error(a.id+' WebGL')
   const x=caption+j*(w+pad)
   g.fillStyle='#3b4e69';g.fillRect(x,y,w,h)
   g.drawImage(web,x,y)
 }
 text('0'+(i+1)+'　/　'+a.id.toUpperCase(),24,y+62,16,'#93b1d2',600)
 text(a.label,24,y+108,22,'#f0f6fe',600)
 text('F '+String(a.frame+1).padStart(3,'0'),24,y+148,25,'#e6eefa',600)
 text('方位 '+a.angle+'°　仰角 '+a.pitch+'°',24,y+186,16,'#bacbe3')
 text(a.region,24,y+258,18,'#b9cce7')
 text('自动模式可见线',24,y+314,16,'#b9cce7')
 text(a.score.toFixed(1)+' mm',24,y+352,27,'#a0e6d5',600)
}
text('每段取自动模式主组最大可见交线帧。两列采用相同机位、灯光和透视参数。线长为正交测量值，不能代表穿入深度。',24,page.height-21,17,'#bed0e6')
const data=await new Promise(resolve=>page.toBlob(resolve,'image/png'))
const r=await fetch('/'+token,{method:'POST',body:data})
if(!r.ok)throw Error('PNG sink')
document.body.textContent='RESULT'+JSON.stringify({device:lab.k.device,shots})+'ENDRESULT'
lab.dispose()
}catch(e){document.body.textContent='ERROR '+e.stack}
window.finished=true;finished=true

