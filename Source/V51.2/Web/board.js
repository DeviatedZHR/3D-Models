async function run(mode){
 const form=mode==='form',angle=form?90:35;
 const front=await Promise.all(all.map(k=>get(k,mode,0)));
 const sides=await Promise.all(models.map(k=>get(k,mode,angle,true)));
 const can=document.createElement('canvas');can.width=2400;can.height=1660;
 const c=can.getContext('2d'), ink='#172f43', dim='#496275', tide='#006f68', rule='#cbd7db', light='#f4f7f8', amb='#a95418';
 const box=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(x,y,w,h)};
 function t(s,x,y,sz,col=ink,weight=500,align='left'){
  c.font=weight+" "+sz+"px 'Microsoft YaHei UI','Microsoft YaHei',sans-serif";
  c.textBaseline='middle';c.textAlign=align;c.fillStyle=col;c.fillText(s,x,y)
 }
 box(0,0,2400,1660,'#fff');box(0,0,2400,10,tide);
 t("V51.2",54,78,45,tide,750);box(224,46,2,63,rule);
 t(form?"基石少女  /  灰模与髋位":"基石少女  /  收腰与衣摆",260,78,46,ink,700);
 t(form?"正面 · 绿色为髋位，橙色为身体最窄处":"正面 · 保留原型服饰和裙长，比较腰线与裙片展开位置",2340,53,26,ink,600,'right');
 t(form?"同颈高正交对照     /     参考角色保留原装     /     单位 mm":"同颈高正交对照     /     ↓ 为相对 D1 的下调量     /     单位 mm",2340,101,23,dim,450,'right');
 box(48,145,2304,2,ink);
 for(let j=0;j<6;j++){
  const x=48+j*384,k=all[j],m=stats[k],r=ref(k);
  box(x,147,384,719,r?'#edf2f4':k==="D1"?'#f1f7f6':'#fbfcfc');
  if(j)box(x,150,1,712,rule);
  t(info(k),x+192,190,31,r?ink:tide,700,'center');
  const caption=r?(j==0?'主参考  /  无面具':'辅助参考'):k==='D1'?"原始对照":(form?(k==='E1'?'与 D1 身体相同':'髋位 ↓ '+m.shift+' mm'):'髋 ↓ '+m.shift+'    衣腰 ↓ '+m.drop);
  t(caption,x+192,237,23,dim,450,'center');
  const crop=[38,0,740,1116],w=382,h=w*1116/740;
  c.save();c.beginPath();c.rect(x+1,250,382,581);c.clip();
  paint(c,front[j],x+1,251,w,h,crop);
  if(form)guides(c,front[j],x+1,251,w,h,crop,17.5);
  c.restore();
  let sub=form?'腿长占比  '+pct(k):r?'髋高  '+round(m.hip):'衣腰高度  '+round(m.coat.z);
  t(sub,x+192,833,24,r?dim:ink,600,'center');
 }
 box(48,867,2304,2,rule);
 t(form?"侧面 90°    /    腰背至大腿":"前侧 35°    /    领结至裙摆",52,919,32,ink,700);
 t(form?'对齐肩、膝、脚踝，观察腰背与髋部的过渡':'腰侧配件随收腰点移动，领结、袖型和裙摆底缘固定',2344,918,25,dim,450,'right');
 for(let j=0;j<4;j++){
  const x=48+j*576,k=models[j],s=stats[k];
  const reg=form?[177,257,462,455]:[168,228,480,473],w=570,h=w*reg[3]/reg[2];
  box(x+2,966,572,h+1,j===0?'#eff6f5':light);
  paint(c,sides[j],x+3,966,w,h,reg);
  t(k,x+26,1007,30,tide,700);
  if(form)guides(c,sides[j],x+3,966,w,h,reg,20,false);
 }
 box(48,1551,2304,2,rule);
 t(form?'腿长占比 = 髋至踝 / 肩至踝。基石少女取灰模定位点，两位参考取原模型骨骼中心。':'四组正面外衣最窄宽度均为 133 px。局部取自同尺寸的 Blender 正交渲染。',51,1604,21,dim,450);
 t('基石少女原型 · 宁嗲我叫那路多     /     终末地参考模型 · 茶叶味香皂',2348,1604,21,dim,450,'right');
 document.body.textContent=can.toDataURL('image/png');
}
