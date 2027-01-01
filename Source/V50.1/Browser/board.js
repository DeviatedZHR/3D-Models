const ink='#172e4a',silver='#577189',blue='#0d6282',white='#ffffff',slate='#eaf1f7',sea='#7ee3df'
const W=2000
function panel(h,title,desc,id){
 const c=Object.assign(document.createElement('canvas'),{width:W,height:h}),g=c.getContext('2d')
 g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high'
 const fill=(x,y,w,h,color)=>{g.fillStyle=color;g.fillRect(x,y,w,h)}
 const label=(s,x,y,size,style=ink,weight='400',align='left')=>{
  g.textAlign=align;g.fillStyle=style;g.font=weight+' '+size+'px "Microsoft YaHei","Noto Sans CJK SC",sans-serif'
  g.fillText(s,x,y)
 }
 fill(0,0,W,h,slate);fill(0,0,W,196,ink)
 label('KEYSTONE   /   V50.1     ·     服装基础几何与绑定',52,52,28,sea,'600')
 label('阶段样本    /    '+id,1948,52,26,'#c7d9ec','500','right')
 label(title,50,119,51,white,'700')
 label(desc,52,169,27,'#d1e2f4')
 function scene(img,x,y,w,h,clip){
  const gr=g.createLinearGradient(0,y,0,y+h);gr.addColorStop(0,'#668097');gr.addColorStop(1,'#32485e')
  fill(x,y,w,h,gr)
  if(clip)g.drawImage(img,...clip,x,y,w,h)
  else g.drawImage(img,x,y,w,h)
 }
 return {c,g,fill,label,scene}
}
async function image(name){
 const img=new Image()
 img.src='/img/'+name;await img.decode()
 if(img.width!==860||img.height!==790)throw Error('尺寸不匹配 '+name)
 return img
}
async function save(c,path){
 let b
 for(const quality of [.954,.915,.875]){
  b=Uint8Array.fromBase64(c.toDataURL('image/jpeg',quality).split(',')[1])
  if(b.length<3*1024*1024)break
 }
 if(b.length>=3*1024*1024||!(await fetch(path,{method:'POST',body:b})).ok)throw Error('JPEG write failed')
 return [c.width,c.height,b.length]
}
async function exposures(rows,route){
 const {c,g,fill,label,scene}=panel(2344,'后腋与袖内缘  ·  逐层检查','同一骨流、机位与照明。每段的两行分别为 V50 和 V50.1，保留设计露肩和身体。','01')
 const stages=['raw','pose','final'],phases=['基础蒙皮','姿态修正后','接触修正后']
 for(const [k,part,where,clip] of [
  ['guide-007','跨身引导  F007','背面 180°    ·    看后领下方两侧的袖根',[132,110,586,348]],
  ['left-063','左转  F063','侧面 −90°    ·    看银色腰饰上方的袖内缘',[32,336,512,304]]]){
   const y0=k==='guide-007'?196:1212
   label(part,52,y0+60,39,ink,'700');label(where,1948,y0+57,28,silver,'500','right')
   const rec=rows[k].samples
   for(let j=0;j<3;j++){
    const x=52+638*j,w=620
    label('0'+(j+1)+'   '+phases[j],x,y0+113,28,blue,'700')
    for(let i=0;i<2;i++){
     const y=y0+134+i*440,stage=(i?'':'old')+stages[j],s=rec.find(z=>z.stage===stage)
     const img=await image(k+'-'+stage+'.jpg')
     scene(img,x,y,w,368,clip)
     fill(x,y+368,w,58,white)
     label(i?'V50.1':'V50',x+14,y+407,27,i?blue:ink,'700')
     label('体表  '+s.broad.join(' / ')+'     里布  '+s.lining.join(' / '),x+w-15,y+407,25,[...s.broad,...s.lining].some(n=>n>0)?'#9b4625':'#126662','600','right')
    }
   }
 }
 label('数字取自未裁切的 860 × 790 物件 ID 通道。上组按画面从左到右分别统计 246 × 263 区域，下组统计 193 × 180 区域。',52,2282,25,silver,'500')
 label('图中局部等比放大。零像素只说明指定区域在该机位未见身体，不能证明衣层没有相交。',52,2320,25,silver,'500')
 return save(c,route+'layers.jpg')
}
async function three(route){
 const {c,g,fill,label,scene}=panel(2990,'完整着装  ·  三端同帧','Blender 母版和运行版使用 Cycles。网页端用原材质回放候选坐标。三列共用同一透视机位，渲染引擎与灯光不同。','02')
 for(let j=0;j<3;j++){
  const x=52+j*638
  label(['Blender  制作母版','Blender  游戏运行版','Three.js  网页回放'][j],x+310,263,32,blue,'700','center')
 }
 for(const [i,[key,name,angle]] of [
 ['guide-007','跨身引导   /   F007','背面 180°'],
 ['overhead-026','双腕过头   /   F026','侧面 −90°'],
 ['seat-107','坐起   /   F107','斜前 35°   ·   俯视 20°'],
 ['legacy-749','历史挥手   /   F749','侧面 +90°']].entries()){
   const y=284+655*i
   label(name,52,y+44,32,ink,'700');label(angle,1948,y+42,25,silver,'500','right')
   for(let j=0;j<3;j++){
    const imageName=j===2?key+'-final.jpg':(j===0?'master-':'game-')+key+'.png'
    const img=await image(imageName);scene(img,52+638*j,y+63,620,570)
   }
 }
 label('各列均保留原始画幅。仅 Blender 有原场景凳。本页核对代表帧的穿着轮廓与接缝，不覆盖全库、时序及独立动作验收。',52,2955,26,silver,'500')
 return save(c,route+'triplet.jpg')
}
export async function run(rows,route){
 const result={}
 if(rows['guide-007'])result.layers=await exposures(rows,route)
 if(rows.three)result.triplet=await three(route)
 return result
}

