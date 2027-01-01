const turns=['0','45','90','135','180','225','270','315'];
const azimuth=obj(turns,k=>k+'°');
function spin(d){return turns[(turns.indexOf(s.orient)+d+turns.length)%turns.length]}
function single(c,o,all=false){
 const key='I'+c+'-'+o,gray=o.startsWith('gray'),angle=o.replace('gray','')+'°';
 const info=(gray?'灰模':'金属')+' · '+angle;
 return '<figure class="card piece"><figcaption class="cap"><strong>'+(all?angle:nameOf(c))+'</strong><span class="sub">'+(all?nameOf(c):info)+'</span></figcaption>'+preview(key,nameOf(c)+'　'+info)+'</figure>'
}
function parts(){
 const pair=s.style!=='all',c=s.part,other=s.compare;
 const versions=obj(codes,nameOf);
 const choose=(v,w,tip)=>'<label>'+tip+select(v,versions,w,tip+'版本')+'</label>';
 const switcher=(pair?choose('compare',other,'左侧')+button('partSwap',0,'交换'):'')+choose('part',c,pair?'右侧':'版本');
 const options=buttons('style',{pair:'同步双图',slider:'滑动对比',all:'八向总览'},s.style);
 const toolbar='<div class="box inspector">'+line(switcher)+line(options)+'</div>';
 const intro=hint('各版统一校正约 43.6° 的佩戴角度，再向右旋转。星冠投影会随弧度变化，佩戴比例请看“正面与丝带”。'+(pair?'可按 ← → 切换角度。':'点开任意方向，按 ← → 切换。'),button('assembleFocus',0,'查看装配 →'));
 if(!pair)return toolbar+intro+'<div class="octet">'+turns.map(o=>single(c,o,true)).join('')+'</div>';
 const control='<div class="turns">'+button('step',-1,'←')+buttons('orient',azimuth,s.orient,turns)+button('step',1,'→')+'</div>';
 if(s.style==='slider'){
   return toolbar+intro+control+slider([other,c],v=>'I'+v+'-'+s.orient,v=>nameOf(v)+'　独立视图 · '+s.orient+'°','独立视图 · '+s.orient+'°')
 }
 return toolbar+intro+control+'<div class="twin">'+cards([single(other,s.orient),single(c,s.orient)])+'</div>'
}
function gray(){
 const subset=groups[s.grayGroup],gray=s.material==='gray';
 const angle=gray?s.grayAngle:s.grayAngle.replace('gray','');
 const control='<div class="box inspector">'+line(buttons('grayGroup',groupNames,s.grayGroup,['progress','fit','form','main']))+line(buttons('grayAngle',{gray0:'正面',gray90:'侧面'},s.grayAngle))+line(buttons('material',{gray:'灰模',metal:'金属'},s.material))+'</div>';
 const caption=gray?'灰模去掉金属反射的影响，可对比翼根、星冠与外圈的厚薄。':'切换回灰模，区分倒角造成的明暗和金属反光。';
 return control+hint(caption+'　各版本按同一角度摆放。',cfg.index.profile!==undefined?button('profile',0,'核对局部厚度 →'):'')+
 '<div class="grayGrid">'+cards(subset.map(c=>single(c,angle)))+'</div>'+profileTable(subset)
}
function assembly(){
 const layers=[['固定片与托梁','背部支撑'],['靛蓝衬底、下耳与金钩','衬色及下缘装饰'],['双槽主环与带环底座','主环及中心支座'],['星冠与左右翼','正面棱脊'],['H0 穿带环与垂尖','原版穿带结构']];
 return heading('D2 · 胸扣装配分解','从左至右依次由靠近衣物的一面移向外侧。')+
 '<section class="card piece assembly">'+preview('explode','D2　装配分解')+'<ol class="layers">'+
 layers.map(([u,v],i)=>'<li><b>0'+(i+1)+'</b><div><span>'+v+'</span><strong>'+u+'</strong></div></li>').join('')+
 '</ol></section>'+hint('为展示零件关系，各组沿前后方向拉开。实际佩戴间隙以剖面为准。',button('mode','cuts','查看纵横剖面 →'))
}
function profileTable(list){
 const rows=[['冠背倾角','°'],['冠脊前拱',''],['冠背最大偏移',''],['星冠厚度',''],['右翼厚度',''],['主环外圈厚度','']];
 if(!list.every(c=>cfg.sections[c]))return '';
 const values=Object.fromEntries(list.map(c=>[c,cfg.sections[c].slice()]));
 const measured=list.every(c=>cfg.stats[c]?.width>0);
 if(measured){
  rows.push(['总翼展',''],['翼厚占比','%']);
  list.forEach(c=>{
   const w=cfg.stats[c].width;
   values[c].push(w,100*values[c][4]/w)
  })
 }
 const th=(k,c)=>'<'+k+(c===cfg.form?' class="chosen"':'')+'>';
 return '<section class="ct">'+heading('金属曲面与厚度','单位为毫米，角度相对竖直方向。')+
 '<div class="stats card"><table><tbody><tr><th>测量位置</th>'+list.map(c=>th('th',c)+c+'</th>').join('')+'</tr>'+
 rows.map(([t,u],i)=>'<tr'+(u==='%'?' class="proportion"':'')+'><td>'+t+'</td>'+list.map(c=>{
  const v=values[c][i];
  return th('td',c)+(v===null?'—':v.toFixed(i===0?1:u==='%'?3:2)+u)+'</td>'
 }).join('')+'</tr>').join('')+'</tbody></table></div>'+
 (measured&&cfg.stats.H0?.width&&cfg.sections.H0?hint('H0 原版右翼厚度占总翼展 '+(100*cfg.sections.H0[4]/cfg.stats.H0.width).toFixed(3)+'%。按这一比例比较，可以排除两版整体尺寸的差异。'):'')+
 hint('厚度为局部法向测量的中位数。冠脊和冠背扣除各自倾角后测量。H0 没有对应的双槽外圈。')+'</section>'
}
function chips(c){
 const d=cfg.sections[c];
 if(!d||cfg.index.profile===undefined)return '';
 const metric=(t,n,u)=>'<span>'+t+' <b>'+n+u+'</b></span>';
 return '<button class="readings" data-a="profile" data-v="0" title="对照侧影与厚度">'+metric('冠背',d[0].toFixed(1),'°')+metric('右翼',d[4].toFixed(2),' mm')+'<span aria-hidden="true">↗</span></button>'
}
function extraAngles(c){
 const extras=cfg.extras[c];
 if(!extras||!extras.length)return '';
 return '<div class="ct">'+heading(c+' · 补充视角','自然垂臂，单独查看。')+cards(extras.map(a=>{
  const k=groupImage('R',c,a);
  return '<figure class="card"><figcaption class="cap"><strong>'+views[a]+'</strong><span class="sub">'+nameOf(c)+'</span></figcaption>'+preview(k,sourceTitle(c,'R',a))+'</figure>'
 }))+'</div>'
}
function poseMeasurements(list,c){
 if(!list.every(k=>cfg.posed[k+c]))return '';
 const rows=['星尖至白裙','环壁至白裙','环壁至衣层','左固定片至衣层','右固定片至衣层','托梁至衣层'];
 return '<section class="ct">'+heading(c+' · 姿态间距','测量三维最近距离，单位为毫米。')+
 '<div class="stats card"><table><tbody><tr><th>测量位置</th>'+list.map(k=>'<th>'+poses[k]+'</th>').join('')+'</tr>'+
 rows.map((t,i)=>'<tr><td>'+t+'</td>'+list.map(k=>'<td>'+cfg.posed[k+c][i].toFixed(i<2?2:3)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'+
 hint('星尖取近顶点。衣层包含白裙、外衣和翻领。部分零件的相对位置随姿态变化很小，读数取舍后可能相同。距离无法指示受力大小。')+'</section>'
}
