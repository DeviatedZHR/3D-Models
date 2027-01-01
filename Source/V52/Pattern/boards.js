const cv=document.createElement('canvas'),c=cv.getContext('2d'),S={};
function size(x,y){cv.width=x;cv.height=y;c.imageSmoothingEnabled=true;c.imageSmoothingQuality="high"}
function box(x,y,w,h,fill){c.fillStyle=fill;c.fillRect(x,y,w,h)}
const ink='#142842',light='#587188',blue='#255994',gold='#b77731',snow='#f5f8fa';
function text(t,x,y,s,col=ink,weight=500,align='left'){c.font=weight+' '+s+'px "Microsoft YaHei UI",sans-serif';c.textAlign=align;c.textBaseline='middle';c.fillStyle=col;c.fillText(t,x,y)}
function backdrop(x,y,w,h,pick=false){let g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,pick?'#acc3d6':'#bbcbd8');g.addColorStop(.64,pick?'#8daac4':'#a0b5c5');g.addColorStop(1,pick?'#778fae':'#889eb1');box(x,y,w,h,g)}
function plate(img,x,y,w,h,u=0,v=0,W=816,H=1116){c.drawImage(S[img],u,v,W,H,x,y,w,h)}
function render(){
 if(key.startsWith('layers-')){
  size(3264,1116);Object.values(data).forEach((s,i)=>c.drawImage(S[Object.keys(data)[i]],i*816,0));return;
 }
 if(key==='overview')return overview();
 if(key==='detail')return detail();
 const imgs=Object.keys(data),cell=imgs.length>2?500:730;
 size(cell*imgs.length,920);imgs.forEach((k,i)=>{let a=S[k];let r=Math.min(cell/a.width,910/a.height);backdrop(i*cell,0,cell,920);c.drawImage(a,i*cell+(cell-r*a.width)/2,0,r*a.width,r*a.height)})
}
Promise.all(Object.entries(data).map(([k,v])=>new Promise((ok,no)=>{const im=new Image;im.onload=()=>{S[k]=im;ok()};im.onerror=()=>no(k);im.src=v}))).then(()=>{render();document.body.textContent=cv.toDataURL(key.startsWith('layers-')?'image/webp':'image/png',.985)}).catch(e=>document.body.innerText=String(e.stack||e));

function topbar(title,desc,n){
 box(0,0,cv.width,cv.height,snow);box(0,0,cv.width,10,'#203c69');box(44,48,142,66,'#214477');text('V52',115,80,40,'#fff',700,'center');
 text(title,214,78,51,ink,700);text('E2  /  自然舒展     ·     '+n+'    /    02',2352,82,26,blue,600,'right');text(desc,48,157,28,light,400);
}
function cap(x,y,w,title,desc,pick=false){
 box(x,y,w,64,pick?'#214477':'#e5ecf2');text(title,x+20,y+32,29,pick?'white':ink,650);text(desc,x+w-20,y+33,23,pick?'#deefff':light,450,'right')
}
function footer(h){
 box(48,h-76,2304,2,'#cbd8e2');
 text('基石少女原型  /  宁嗲我叫那路多　　 《明日方舟：终末地》参考模型  /  茶叶味香皂',48,h-40,22,light,400);
 text('BLENDER     /     静置服装研究',2352,h-40,22,blue,550,'right')
}
function overview(){
 size(2400,1824);
 topbar('基石少女   /   服装重建','保持 E2 的肩腰与腿长。主外套收腰处仍宽 221.2 mm，前襟开口由 89.2 mm 增至 98.7 mm。两位参考按颈高对齐，保留各自的站姿与贴图。','01');
 const w=567,h=775;
 for(let i=0;i<4;i++){
  let x=48+i*579,v=i===2;
  cap(x,205,w,['女管理员','E2   自然舒展','V52   服装重建','小刻'][i],['主要参考','原版试衣','当前版本','辅助参考'][i],v);
  backdrop(x,269,w,h,v);plate(['ref-0','E2-0','V52-0','ref-0'][i],x,269,w,h,i===3?816:0);
  let id=['E2-z35','V52-z35','E2-z180','V52-z180'][i],b=i%2===1;
  cap(x,1070,w,(b?'V52':'E2')+(i<2?'   /   前侧 35°':'   /   背面'),['原版前襟','前摆上提 19.9 mm','原版后摆','后摆延长 32.5 mm'][i],b);
  backdrop(x,1134,w,588,b);plate(id,x,1134,w,588,75,98,810,840)
 }
 footer(cv.height)
}
function detail(){
 size(2400,1764);
 topbar('基石少女   /   衣层与织纹','从内裙到外套逐层查看。白裙保留原长度，外套采用前短后长的下摆。银蓝色包边沿衣缘收束，星纹从前襟延续到后背。','02');
 for(let i=0;i<4;i++){
  let x=48+579*i;
  cap(x,205,567,'0'+(i+1)+'   /   '+['内搭与内裙','叠加侧裙','叠加外套','完整穿衣'][i],['纵向腰省','腰侧星饰','前襟留白','嵌边与链饰'][i],i===3);
  backdrop(x,269,567,568);plate('layers-0',x,269,567,568,816*i+179,217,458,459);
 }
 for(let i=0;i<3;i++){
  let x=48+772*i;
  cap(x,866,760,['正面   /   内裙','前侧 −35°   /   外套','背面   /   后摆'][i],['月白暗纹与银蓝滚边','星饰与刺绣线','分片与星轨纹'][i],true);
  backdrop(x,930,760,730);plate(['V52-z0','V52-z-35','V52-z180'][i],x,930,760,730,100,220,760,730)
 }
 footer(cv.height)
}

