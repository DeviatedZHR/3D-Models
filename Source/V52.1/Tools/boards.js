const canvas=document.createElement("canvas"),g=canvas.getContext("2d"),M={};
const ink='#152e4a',light='#536e85',navy='#1e427d',milk='#f5f8fb',gold='#ffdb95';
function fill(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function txt(t,x,y,s=26,c=ink,b=500,align="left"){g.textBaseline="middle";g.textAlign=align;g.font=b+' '+s+'px "Microsoft YaHei UI",sans-serif';g.fillStyle=c;g.fillText(t,x,y)}
function back(x,y,w,h){
 let a=g.createLinearGradient(x,y,x,y+h);a.addColorStop(0,'#adbed1');a.addColorStop(.54,'#91a9c1');a.addColorStop(1,'#7f96b2');fill(x,y,w,h,a)
}
function header(h,cap,subtitle,page){
 canvas.width=2520;canvas.height=h;g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';
 fill(0,0,2520,h,milk);fill(0,0,2520,10,navy);fill(44,43,180,71,navy);
 txt("V52.1",134,77,39,"#fff",650,"center");txt('基石少女　/　'+cap,253,75,50,ink,650);txt("E2   自然舒展     ·     0"+page+"    /    03",2474,76,28,navy,550,"right");
 txt(subtitle,48,154,28,light);
 fill(48,h-77,2424,2,'#d4dde5');
 txt('原型  /  宁嗲我叫那路多　　　 '+(page===1?'《明日方舟：终末地》参考模型  /  茶叶味香皂':'静置服装研究  /  立领、露肩与裙摆'),48,h-39,22,light);
 txt('BLENDER     /     正交视图',2470,h-39,23,navy,600,'right')
}
function cap(x,y,w,label,note='',act=false){
 fill(x,y,w,64,act?navy:'#e1e9f1');txt(label,x+20,y+32,30,act?'#fff':ink,650);
 txt(note,x+w-20,y+33,24,act?'#e8f3ff':light,480,'right')
}
function show(k,x,y,w,h,crop){back(x,y,w,h);let im=M[k];g.drawImage(im,...(crop||[0,0,im.width,im.height]),x,y,w,h)}
const dx=i=>48+610*i;
function white(){
 header(2233,'白色露肩连衣裙','单独显示白裙，八个角度从左到右分两行排列。领口、侧腰和后背与裙摆连成一件，腰部保留整圈接缝。',2)
 const names=['正面','前侧 35°','侧面 90°','后侧 135°','背面','后侧 −135°','侧面 −90°','前侧 −35°']
 for(let i=0;i<8;i++){
  let x=dx(i%4),y=i>3?1180:201;
  cap(x,y,594,names[i],String(i+1).padStart(2,'0')+'   /   08',i===0||i===4)
  show('white-'+angles[i],x,y+64,594,895,[56,44,704,1061])
 }
}
function layers(){
 header(2160,'从白裙到外衣','每列为同一穿衣阶段。第一行看领口与前襟，第二行看腰侧叠片，第三行看背部与下摆。蓝外衣采用 S2 肩宽。',3)
 for(let i=0;i<4;i++){
  let x=dx(i),k=['white','side','coat','S2'][i]
  cap(x,204,594,'0'+(i+1)+'   /   '+['白色连衣裙','深色侧叠裙','蓝色外衣裙','完整穿衣'][i],['挂脖露肩','银扣与三层褶片','翻领与宽袖','领巾、链饰与飘带'][i],true)
  show(k+'-z0',x,268,594,661,[94,85,772,859])
  show(k+'-35',x,943,594,550,[177,216,462,428])
  show(k+'-180',x,1507,594,550,[177,216,462,428])
 }
}
function compare(){
 header(2104,'肩宽与穿衣轮廓','同一 E2 身体，袖口保持不变。第一行金色端点标出上臂根部高度的主袖外缘，不计金属挂饰。下方参考按颈高对齐，手臂张角各异。',1)
 for(let i=0;i<4;i++){
  let x=dx(i),k=['V52','S1','S2','S3'][i],sel=i===2;
  cap(x,204,594,k+'  /  '+['上版对照','轻度收肩','自然收肩','窄肩对照'][i],widths[k][2].toFixed(1)+' mm',sel)
  show(k+'-s0',x,268,594,448)
  for(let j=0;j<2;j++){
   let cx=x+297+widths[k][j]*1.8*594/1060,y=268+(400-(1340.5732138-1298)*1.8)*448/800
   g.beginPath();g.moveTo(cx,y);g.lineTo(j?x+568:x+26,y);g.strokeStyle='#283e59';g.lineWidth=5;g.stroke();g.strokeStyle=gold;g.lineWidth=2.5;g.stroke()
   g.beginPath();g.arc(cx,y,5.9,0,2*Math.PI);g.fillStyle=gold;g.fill();g.strokeStyle='#213249';g.lineWidth=1.6;g.stroke()
  }
  show(k+'-35',x,728,594,540,[177,190,462,420])
  cap(x,1296,594,['女管理员','E2   原版试衣','S2   新版试衣','小刻'][i],['主要参考','V51.2','V52.1','辅助参考'][i],sel)
  show(['ref-0','E2-0','S2-0','ref-0'][i],x,1360,594,642,[(i===3?816:0)+89,42,638,690])
 }
}
function inspect(){
 let keys=Object.keys(M);let w=550;canvas.width=keys.length*w;canvas.height=750
 keys.forEach((k,i)=>{let r=Math.min(w/M[k].width,750/M[k].height);show(k,w*i,0,M[k].width*r,M[k].height*r)})
}
Promise.all(Object.entries(pics).map(([k,v])=>new Promise((ok,no)=>{let im=new Image();im.onload=()=>{M[k]=im;ok()};im.onerror=()=>no(k);im.src=v}))).then(()=>{({white,layers,compare}[key]||inspect)();document.body.textContent=canvas.toDataURL('image/png')}).catch(e=>document.body.textContent=String(e.stack||e))

