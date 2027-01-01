async function test(){
 await Promise.all(Object.keys(media).map(id=>{let [key,v]=id.split(/-(.*)/);return pic(key[0],key.slice(1),v)}))
 let count=0
 for(let p of ['A','R'])for(let mode of Object.keys(modes)){
  state.pose=p;state.mode=mode
  for(let k of (['gallery','pose'].includes(mode)?keys:mode==='cut'?keys.slice(1):['G2'])){
   state.key=k
   for(let v of (options().length?options():['high'])){
    state.view=v
    await render();let cs=$('stage').querySelectorAll('canvas')
    if(!cs.length||+$('stage').dataset.ready!==epoch||[...cs].some(c=>!c.width||!c.height))throw Error('Empty '+[k,p,v,mode])
    if(mode==='slider'){let q=$('stage').querySelector('input');q.value=33;q.oninput();if(state.split!==33)throw Error('swipe')}
    count++
   }
  }
 }
 for(let p of ['A','R'])for(let [a,b] of [['G2','B90'],['B90','B85'],['G2','B85'],['G2','M'],['M','G0']]){
  Object.assign(state,{pose:p,mode:'slider',left:a,right:b})
  for(let v of options()){state.view=v;await render();if(+$('stage').dataset.ready!==epoch)throw Error('slider '+v);count++}
 }
 document.body.innerHTML='PASS '+Object.keys(media).length+' real views, '+count+' layouts'
}
function txt(g,s,x,y,sz,color='#173756',bold=500,align='left'){
 g.font=bold+' '+sz+'px "Microsoft YaHei UI",sans-serif';g.fillStyle=color;g.textAlign=align;g.fillText(s,x,y)
}
function box(g,x,y,w,h,fill){g.fillStyle=fill;g.fillRect(x,y,w,h)}
function drawModel(g,img,x,y,w,h){
 let f=g.createLinearGradient(x,y,x+w*.38,y+h);f.addColorStop(0,'#c8d8e6');f.addColorStop(1,'#839eba')
 box(g,x,y,w,h,f)
 let scale=Math.min(w/img.width,h/img.height);let iw=scale*img.width,ih=scale*img.height
 g.imageSmoothingQuality='high';g.drawImage(img,x+(w-iw)/2,y+(h-ih)/2,iw,ih)
}
function stamp(g,x,y,s){
 g.font='600 23px "Microsoft YaHei UI",sans-serif'
 box(g,x,y,Math.ceil(g.measureText(s).width)+34,42,'#173957e6')
 txt(g,s,x+17,y+30,23,'#f3f7fc',600)
}
async function plate(job){
 const pages={
  collars:['翻领与肩颈','G0 至 G3 采用同一身体、白裙与原宽胸扣',['G0','G1','G2','G3'],['Rhigh','Rfront','Ahigh'],610],
  pose:['双姿态全身','同一正面视角　/　第一行标准 A 字　·　第二行自然垂臂',keys,['A0','R0'],486],
  layers:['G0 体态与白裙','上身侧面与背面　/　灰模采用不透明量体配色',['CF','C0','DF','D0'],['Aside','Aback','Rhigh'],610],
  details:['G2 胸扣尺寸','仅改变两翼总宽　/　保留圆环、星饰与飘带',['G2','B90','B85'],['Rhigh','Rclasp','Afront'],708],
  material:['G2 翻领材质','造型、胸扣、姿态与灯光相同　/　对照折边反光',['M','G2'],['Rlapel','Ahigh'],914]
 }
 let c=make(),isCut=job==='sections'
 let [name,side,models,rows,cw]=isCut?['翻领剖面','标准 A 字　/　虚线为 F2　·　实线为各候选　/　单位 mm',['G1','G2','G3'],[0,1,2,3],720]:pages[job]
 let w=c.width=2*44+(cw+12)*models.length-12,rh=isCut?438:Math.round(cw*(job==='pose'?1116/816:768/920)),h=c.height=191+rows.length*(rh+13)+72
 let g=ctx(c)
 box(g,0,0,w,h,'#eef3f8');box(g,0,0,w,8,'#163859')
 txt(g,'V52.3    /    基石少女　·　'+name,44,84,46,'#163657',700);txt(g,side,w-45,80,26,'#425e78',500,'right')
 for(let j=0;j<models.length;j++){
  const k=models[j],x=44+(cw+12)*j
  let t=job==='details'?['100%　/　156.4 mm','90%　/　140.7 mm','85%　/　132.9 mm'][j]:job==='material'?(j?'细缎折边':'原材质'):job==='layers'?titles[k]:k+'    '+titles[k]
  box(g,x,122,cw,69,'#173d62');txt(g,t,x+23,169,31,'#f8fbff',700)
  for(let i=0;i<rows.length;i++){
   let r=rows[i],y=191+i*(rh+13)
   if(isCut){
    let a=make();chart(a,'A',k,r);box(g,x,y,cw,rh,'#f8fbfe');g.drawImage(a,x,y,cw,380);txt(g,sectionTitles[i],x+13,y+418,22,'#1f405f',700)
    let d=metrics['A'+k];let summary=['领面 '+d.angle0.width.toFixed(2)+'　/　肩距 '+d.angle0.gap.toFixed(2),'截厚 '+d.angle0.rim.toFixed(2),'斜向跨度 '+d.angle45.width.toFixed(2),'白裙至蓝衣 '+d.chest.outside.toFixed(2)][i]
    txt(g,summary,x+cw-15,y+418,22,'#4b647e',500,'right')
   }else{
    let p=r[0],v=r.slice(1),img=await pic(p,k,v)
    drawModel(g,img,x,y,cw,rh)
    let s=(p==='A'?'A 字':'垂臂')+'  /  '+views[v]
    stamp(g,x,y+rh-42,s)
   }
  }
 }
 const note={collars:'肩侧跨度（A 字）　G0  55.0 mm　/　G1  48.3 mm　/　G2  43.8 mm　/　G3  41.0 mm',layers:'G0 的胸前和白裙前片取自 F3，肩颈、锁骨与后背沿用 F2。',pose:'垂臂保留蓬袖与裙侧的活动空间。两姿态单独校正，仅用于静置试衣。',details:'宽度量自金属主扣左右翼尖，三档均使用 G2 细缎翻领。',material:'左侧保留原版着色，右侧收敛肩部高光并加强内缘细折线。',sections:'蓝 · 翻领或外衣　　青 · 袖子或白裙　　棕 · 皮肤　　折边取外缘向内 5 mm 处的竖向截厚。'}[job]
 txt(g,note,44,h-30,23,'#465f76');txt(g,'原型 · 宁嗲我叫那路多　/　个人研究',w-44,h-30,21,'#475f76',500,'right')
 return c
}
async function runJob(){
 if(job==='quiz')return test()
 if(['pc','compare','duo','mobile'].includes(job)){
  state.mode={pc:'set',compare:'cut',duo:'clasp',mobile:'cut'}[job]
  return render()
 }
 let sm=job.startsWith('small'),c=await plate(sm?job.slice(5):job)
 if(sm){let a=make();a.width=1110;a.height=Math.round(c.height*1110/c.width);ctx(a).imageSmoothingQuality='high';ctx(a).drawImage(c,0,0,a.width,a.height);c=a}
 document.body.textContent=c.toDataURL('image/png')
}
runJob().catch(err=>document.body.textContent='ERROR '+err.stack)
