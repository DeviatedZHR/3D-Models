const sectionTitles=['肩侧 · 翻领与肩顶','外缘 · 折边放大','肩前 · 45° 斜截面','胸前 · 三层衣物']
function chart(c,p,k,i){
 const part=['angle0','angle0','angle45','chest'][i],d=metrics[p+k][part],f=metrics[p+'F2'][part]
 c.width=1440;c.height=760
 const g=ctx(c);g.scale(2,2);g.fillStyle='#f8fbfe';g.fillRect(0,0,720,380)
 const scale=[6.55,16,8.65,3.62][i],X=[92,142,83,-99][i],Y=[1391,p==='A'?1368:1355,1372,-163][i]
 const xy=pt=>[(pt[0]-X)*scale,(pt[1]-Y)*scale*(i===3?1:-1)]
 g.lineCap='round';g.lineJoin='round'
 function line(a,b,color,width=2,dash=[]){g.strokeStyle=color;g.lineWidth=width;g.setLineDash(dash);g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke();g.setLineDash([])}
 function label(t,a,b,align='center',col='#8b4a11'){
  g.font='bold 20px "Microsoft YaHei UI",sans-serif';g.textAlign=align;g.lineWidth=6;g.strokeStyle='#f8fbfe';g.strokeText(t,a,b);g.fillStyle=col;g.fillText(t,a,b)
 }
 function dim(a,b){line(a,b,'#b96621',2.4);for(let pt of [a,b]){g.fillStyle='#b96621';g.beginPath();g.arc(...pt,4.1,0,2*Math.PI);g.fill()}}
 let grid=i===1?5:i===3?20:10
 for(let j=0;j<720;j+=scale*grid){line([j,0],[j,380],'#e8eef4',.85);if(j<380)line([0,j],[720,j],'#e8eef4',.85)}
 for(let ref of [true,false]){
  let ds=ref?f:d
  for(let [type,col]of [['skin','#ae5543'],['white','#007e70'],['sleeve','#008177'],['blue','#184c98']]){
   if(!ds[type]||i===1&&type==='skin')continue
   g.lineWidth=ref?2.2:3.1;g.strokeStyle=ref?'#9dadc0':col;g.setLineDash(ref?[6,6]:[]);g.beginPath()
   for(let [a,b] of ds[type]){g.moveTo(...xy(a));g.lineTo(...xy(b))}
   g.stroke();g.setLineDash([])
  }
 }
 if(i===0||i===2){
  let [a,b]=d.bounds.map(x=>xy([x,0])[0])
  dim([a,40],[b,40]);label(d.width.toFixed(2)+' mm',(a+b)/2,29)
  for(let t of [a,b])line([t,46],[t,i===2?306:333],'#b3794b',1.2,[2,5])
 }
 if(i===0){
  let [a,b]=d.gends.map(z=>xy([135,z]));dim(a,b);let y=(a[1]+b[1])/2
  line([a[0]-4,y],[a[0]-65,y+38],'#b96621');label(d.gap.toFixed(2)+' mm',a[0]-68,y+46,'right')
 }
 if(i===1){
  let [x,lo,hi]=d.ends,a=xy([x,lo]),b=xy([x,hi]);dim(a,b)
  let y=(a[1]+b[1])/2
  line([a[0]+3,y],[a[0]+78,y-60],'#b96621')
  label(d.rim.toFixed(2)+' mm',a[0]+81,y-64,'left')
 }
 if(i===3){
  let pts=d.ends.map(y=>xy([35,y]));dim(pts[1],pts[2]);label(d.outside.toFixed(2)+' mm',pts[1][0]+14,(pts[1][1]+pts[2][1])/2+7,'left')
 }
 let mark=i===3?310:24;line([mark,351],[mark+scale*grid,351],'#456580',2.5)
 label(grid+' mm',mark+8+scale*grid,358,'left','#466582')
}
function cuttext(p,k,i){
 const d=metrics[p+k],s=d.angle0
 return ['领面跨度 '+s.width.toFixed(2)+' mm　·　肩距 '+s.gap.toFixed(2)+' mm','外缘向内 5 mm　·　截厚 '+s.rim.toFixed(2)+' mm','斜截面跨度 '+d.angle45.width.toFixed(2)+' mm','白裙至外衣 '+d.chest.outside.toFixed(2)+' mm　·　身体至白裙 '+d.chest.inside.toFixed(2)+' mm'][i]
}
function cuts(){
 let {pose:p,key:k}=state
 $('stage').innerHTML='<div class="plots">'+sectionTitles.map((x,i)=>'<article class="plot"><div class="head"><strong>'+x+'</strong><small>'+k+'　/　'+poses[p]+'</small></div><canvas></canvas><p>'+cuttext(p,k,i)+'</p></article>').join('')+'</div>'
 $('stage').querySelectorAll('canvas').forEach((c,i)=>{chart(c,p,k,i);c.onclick=()=>zoom(c,poses[p]+' · '+k+' · '+sectionTitles[i])})
}
