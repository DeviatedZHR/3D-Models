async function qa(){
 await Promise.all(Object.entries(archive).map(([k,url])=>cache[k]=new Promise((ok,err)=>{
  const p=new Image();p.onload=()=>{if(!p.width||!p.height)err(Error(k));else ok(p)};p.onerror=()=>err(Error(k));p.src=url
 })))
 let n=0
 for(let mode of ['set','close','layer','swipe','cut','gallery']){
  state.mode=mode
  for(let v of ((mode==='cut'||mode==='gallery')?['0']:[...angles,...local])){
   state.detail=local.includes(v);state[state.detail?'l':'a']=v
   for(let layer of Object.keys(layers)){
    state.layer=layer
    state.trial=keys[n%3+1];state.outline=n%2===0;await render()
    if(+$('stage').dataset.ready!==epoch)throw Error('render')
    if(!$('stage').querySelectorAll('canvas').length)throw Error('count')
    n++
   }
  }
 }
 document.body.innerHTML='PASS '+Object.keys(archive).length+' plates / '+n+' layouts'
}
function txt522(g,t,x,y,s,color='#163956',weight=500,al='left'){g.font=weight+' '+s+'px "Microsoft YaHei",sans-serif';g.fillStyle=color;g.textAlign=al;g.fillText(t,x,y)}
async function sheet(){
 let ss={form:['量体灰模','gray',['front','side','back']],dress:['白裙单穿','dress',['front','side','back']],coat:['穿衣与肩颈','coat',['high','front','side']],cut:['衣层剖面','',[]]}[job]
 let c=document.createElement('canvas'),g=ctx(c)
 let W=c.width=2480,H=c.height=job==='cut'?1640:1850
 g.fillStyle='#f3f7fa';g.fillRect(0,0,W,H);g.fillStyle='#1b456e';g.fillRect(0,0,W,10)
 txt522(g,'V52.2   /   基石少女   ·   '+ss[0],58,90,54,'#173958',750)
 txt522(g,job==='cut'?'S2 虚线  /  候选实线      棕 · 皮肤     绿 · 白裙     蓝 · 外套':'E2 自然舒展    /    静置试衣    /    同机位比较',W-59,84,30,'#465f77',500,'right')
 if(job==='cut'){
  for(let i=0;i<4;i++){
   let y=228+328*i;txt522(g,['翻领与肩顶','胸前三层','挂脖前缘','上背后片'][i],48,y+137,30,'#193a58',700)
   for(let j=0;j<3;j++){
    let k=keys[j+1],x=290+j*720,d=metrics[k].values
    if(!i)txt522(g,k+'  '+nick[k],x+326,187,36,'#1b456e',700,'center')
    let im=document.createElement('canvas');chart(im,k,i,true)
    g.fillStyle='#fff';g.fillRect(x,y,704,275);g.drawImage(im,x+16,y,672,275)
    let a=['翻领竖向间距 '+d[0].toFixed(1)+' mm','白裙至外衣 '+d[2].toFixed(1)+' mm','前侧袖窿 · 正面投影','白裙至上背 '+d[3].toFixed(1)+' mm'][i]
    txt522(g,a,x+352,y+308,24,'#405a73',500,'center')
   }
  }
 }else{
  for(let j=0;j<4;j++){
   let k=keys[j],x=49+j*599
   g.fillStyle='#20476c';g.fillRect(x,142,586,69);txt522(g,tags[k]+'    '+nick[k],x+24,189,32,'white',700)
   for(let i=0;i<3;i++){
    let a=ss[2][i],im=await pic(k,ss[1],a)
    let y=211+i*505;g.save();g.translate(x,y);back(g,586,491);stamp(g,im,586,491)
    g.fillStyle='#183f64d4';g.fillRect(0,447,150,44);txt522(g,views[a],75,477,23,'white',500,'center');g.restore()
   }
  }
 }
 txt522(g,job==='cut'?'截面仅反映指定测点。各图按自身比例绘制，完整量测口径见离线对照页。':job==='form'?'灰模为不透明量体配色。F1 与 S2 沿用相同的 E2 身体。':'身体、白裙与完整穿衣的八个方向均可在离线对照页切换。',52,H-48,27,'#4c637c')
 txt522(g,'原型 · 宁嗲我叫那路多     /     个人研究',W-52,H-48,25,'#4c637c',500,'right')
 document.body.textContent=c.toDataURL('image/png')
}
async function overview(){
 const c=document.createElement('canvas'),w=c.width=2270,h=c.height=2540,g=ctx(c)
 g.fillStyle='#f3f7fa';g.fillRect(0,0,w,h);g.fillStyle='#1b456e';g.fillRect(0,0,w,10)
 txt522(g,'V52.2   /   基石少女   ·   四版试衣',52,92,54,'#173958',750)
 txt522(g,'E2 自然舒展     /     全身比例与侧面轮廓',w-52,90,29,'#425e76',500,'right')
 for(let j=0;j<4;j++){
  let x=44+j*548,k=keys[j]
  g.fillStyle='#1c466f';g.fillRect(x,144,537,66);txt522(g,tags[k]+'   '+nick[k],x+25,187,31,'white',650)
  for(let i=0;i<3;i++){
   let p=['gray','dress','coat'][i],v=['35','90','0'][i],y=210+748*i,im=await pic(k,p,v)
   g.save();g.translate(x,y);back(g,537,735);stamp(g,im,537,735)
   g.fillStyle='#16395ed9';g.fillRect(0,0,175,45);txt522(g,['灰模  35°','白裙  90°','全装  正面'][i],87,31,23,'#fff',600,'center');g.restore()
  }
 }
 txt522(g,'F1 采用原版身体。各行固定视角，完整八向对照见离线试衣页。',48,h-40,25,'#4c637c')
 txt522(g,'原型 · 宁嗲我叫那路多     /     个人研究',w-48,h-40,25,'#4c637c',500,'right')
 document.body.textContent=c.toDataURL('image/png')
}
if(job==='overview')overview().catch(e=>document.body.textContent='ERROR '+e.stack)
else if(job==='test')qa().catch(e=>document.body.textContent='ERROR '+e.stack)
else if(job==='phone'||job==='desktop'){state.mode=job==='desktop'?'close':'cut';render()}
else sheet().catch(e=>document.body.textContent='ERROR '+e.stack)

