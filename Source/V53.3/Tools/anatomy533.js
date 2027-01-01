let zone=0,seeDelta=true,seeRef=true;
function anatomyView(){
 const a=db.anatomy[zone],g=$('grid'),o=$('opts');
 buttons('sel',db.anatomy.map(x=>x.name),zone,i=>{zone=i;draw()});
 o.append(button('局部位移',seeDelta,()=>{seeDelta=!seeDelta;draw()}),button('显示参考',seeRef,()=>{seeRef=!seeRef;draw()}),button('人体动作',false,()=>{localArm=4;setMode(8)}),button('滑动对比',false,()=>{wipeStyle=Math.max(0,wipes.findIndex(x=>x[1]=='an'+zone));setMode(19)}));
 let list=[...orig];if(seeRef&&a.ref)list.push(a.ref);if(seeDelta)list.push('M');
 g.className='';g.style.setProperty('--n',list.length)
 for(let k of list){
  const el=document.createElement('article');el.className=k==='S1'?'hot':'';
  const id=k+'-an'+zone,name=k==='M'?'同一顶点的移动距离':names[k];
  const sub=k==='M'?'灰蓝 0　青绿 1　黄 3　橙 ≥5 mm':k==='X'||k==='D'?'参考原网格 · 缺口保留':a.name+'　/　'+a.ang+'°';
  el.innerHTML='<header><b>'+(k=='M'?'Δ':k)+'</b>'+name+'</header><figure style="height:auto;aspect-ratio:830/656;background:#e9eef5"><img style="object-fit:contain;width:100%;height:100%" src="'+src(id)+'" alt="'+name+'"></figure><footer>'+sub+'</footer>';
  el.querySelector('figure').onclick=()=>{let z=$('zoom');z.querySelector('div').textContent=a.name+'　/　'+name;z.querySelector('img').src=src(id);z.showModal()};g.append(el)
 }
 $('remark').textContent='F000　·　正交画面高 '+a.size+' mm　　'+a.desc+' 参考角色仅展示现有皮肤网格，衣下缺面处会有开口。位移图显示改形的距离，与动作拉伸分开统计。';
 $('info').innerHTML=panel('静态形体对照　/　毫米',table(['项目','S0','S1','小刻'],[['肩关节上方 20 mm 截宽',...['S0','S1','X'].map(k=>db.shoulders[k].width.toFixed(2))],['距中线 90 mm 肩面高度',...['S0','S1','X'].map(k=>db.shoulders[k].curve[0][1].toFixed(2))],['前臂截宽平均绝对差','4.75','2.27','基准'],['背中线到外侧 20 mm 深差 · Z1120','−1.52','3.20','3.34'],['膝周与小腿截面形状平均差','1.34','0.93','基准']])+'<p>前臂沿骨轴每 5 mm 取样。腿部对比左腿 Z400–700，每个截面扣除各自椭圆轮廓后，比较 12 个方向的残余起伏。上述差值不代表整个人体的相似度。</p>')+
 panel('本次保留与变化','<p>沿用 R1 的身高、头部、骨架、腰裙与大臂内袖线。关节中心保持不动，肩峰、翻领与袖山在垂臂时向内收，过顶时逐步释放。左右开口上沿均保持在 Z1189。</p><p>170 帧动作里，肩胸衣片出现超过两倍拉伸的帧数由 23 降到 5。肩部皮肤峰值从 1.865 倍升到 1.932 倍。过顶时，计入遮挡的胸侧受拉比例从 30.33% 升到 31.54%。可在“分层受拉”查看各衣层。</p><p>查看近景时，关闭“局部位移”和“显示参考”可放大两版原图。点击任意单张图也可放大。</p>');
}
