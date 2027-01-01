const A=__ARCHIVE__,stats=__STATS__;
const roles={M:"女管理员",D1:"原型收腰",E1:"舒展收腰",E2:"自然舒展",E3:"长腰对照",X:"小刻"}, models=['D1','E1','E2','E3'], all=['M',...models,'X'];
const angles=[0,35,90,135,180,-135,-90,-35], labels=["正面","前侧 35°","侧面 90°","后侧 135°","背面","后侧 −135°","侧面 −90°","前侧 −35°"];
const names={coat:"完整穿衣",form:"量体灰模",inner:"内搭与内裙"};
const ref=k=>k==="M"||k==="X", info=k=>ref(k)?roles[k]:k+" "+roles[k],round=x=>x.toFixed(1),pct=k=>stats[k].pct.toFixed(2)+"%";
const images=new Map();
async function get(k,layer,ang,detail=false){
  const type=ref(k)?"ref":layer, hd=detail&&!ref(k)&&!!A["detail-"+type+"-"+ang], file=(hd?"detail-":"")+type+"-"+ang, index=ref(k)?(k==="X"?5:0):models.indexOf(k);
  let promise=images.get(file);
  if(!promise){
    const img=new Image();
    promise=new Promise((ok,fail)=>{img.onload=()=>ok(img);img.onerror=()=>fail(new Error(file));img.src=A[file]});
    images.set(file,promise);
    if(images.size>7)images.delete(images.keys().next().value);
  }
  const im=await promise;
  if(im.naturalWidth!==(hd?6528:type==="ref"?4896:3264)||im.naturalHeight!==(hd?1084:1116))throw Error(file);
  return {im,index,k,layer:type,ang,hd};
}
function paint(ctx,src,x,y,w,h,region=[0,0,816,1116]){
  const [u,v,a,b]=region;
  ctx.imageSmoothingEnabled=true;
  ctx.imageSmoothingQuality='high';
  if(src.hd)ctx.drawImage(src.im,(816*src.index+u)*2,(v-218)*2,a*2,b*2,x,y,w,h);else ctx.drawImage(src.im,816*src.index+u,v,a,b,x,y,w,h)
}
const heightY=h=>1083.6-.6*h;
function guides(ctx,src,x,y,w,h,region,font,full=true) {
  const {k,layer}=src, s=stats[k];
  const v=z=>y+h*(heightY(z)-region[1])/region[3];
  ctx.save();ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip();
  function rule(z,color,tag,span){
    const line=v(z);
    if(line<y||line>y+h)return;
    ctx.save();ctx.strokeStyle=color;ctx.lineWidth=Math.max(1.4,font*.09);
    ctx.beginPath();ctx.moveTo(x+w*(.5-span),line);ctx.lineTo(x+w*(.5+span),line);ctx.stroke();
    ctx.fillStyle=color;
    ctx.font="600 "+font+"px 'Microsoft YaHei UI', sans-serif";ctx.textAlign='left';ctx.textBaseline='middle';
    const label=tag+(full?" "+round(z):"");
    const tw=ctx.measureText(label).width+font*.82;
    ctx.beginPath();ctx.roundRect(x+6,line-font*1.42,tw,font*1.26,4);ctx.fill();
    ctx.fillStyle="#fff";ctx.fillText(label,x+6+font*.41,line-font*.76);ctx.restore();
  }
  rule(s.hip,"#017b71","髋",.465);
  if(!ref(k)&&layer!=="inner")rule((layer==="coat"?s.coat:s.body).z,"#ac581c",layer==="coat"?"衣腰":"腰",.365);
  ctx.restore();
}
