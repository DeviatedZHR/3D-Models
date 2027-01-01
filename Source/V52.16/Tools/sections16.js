let plane='arm',sf=171,magnify=true,ink={hardware:['袖饰','#aa720b'],skin:['人体','#be5144'],sleeve:['袖片','#1753a6'],coat:['外衣','#0a8071'],lining:['内袖与缝条','#b17b1d'],dress:['白裙','#8e61ad'],collar:['翻领','#3f2a7c']},mute=new Set();
function sections(ks){
 const op=$('opts'),g=$('grid');
 pick('opts',{arm:'上臂 · 垂轴 105 mm',neck:'颈部 · Z1425',cuff:'右袖饰 · 腕上 93 mm',cuffL:'左袖饰 · 腕上 70 mm',z1240:'腋下 · Z1240 横剖',z1180:'腋下 · Z1180 横剖',shoulder:'肩峰 · 纵剖'},plane,z=>{plane=z;draw()});
 pick('opts',{171:'F171 垂臂',1:'F001 站立',13:'F013 抬臂',37:'F037 过顶',85:'F085 招手',120:'F120 屈肘',130:'F130 交臂'},sf,v=>{sf=+v;draw()});
 op.append(button(magnify?'切换全截面':'放大局部',false,()=>{magnify=!magnify;draw()}));
 let tools=document.createElement('div');tools.className='row';tools.style='grid-column:1/-1;padding:3px 0 6px';
 for(let [k,[label,col]] of Object.entries(ink)){let b=button(label,false,()=>{mute.has(k)?mute.delete(k):mute.add(k);draw()});b.style='font-weight:600;color:'+col+';border-bottom:3px solid '+col+';opacity:'+(mute.has(k)?.35:1);tools.append(b)}
 let hint=document.createElement('small');hint.textContent='点图例隐藏或显示衣层　·　网格单位 mm';tools.append(hint);g.append(tools);
 g.className=ks.length>2?'wide':'';g.style.setProperty('--n',ks.length);
 let [xl,xr,yl,yr,gap]=({neck:magnify?[-60,60,-50,63,10]:[-130,130,-130,130,20],cuff:magnify?[-97,97,-97,97,20]:[-155,155,-155,155,25],cuffL:magnify?[-97,97,-97,97,20]:[-155,155,-155,155,25],arm:magnify?[-73,73,-62,62,10]:[-100,100,-100,100,20],z1240:magnify?[-15,305,-150,150,25]:[-660,660,-550,550,100],z1180:magnify?[-15,305,-150,150,25]:[-660,660,-550,550,100],shoulder:magnify?[-145,145,1140,1410,25]:[-220,220,1100,1480,50]})[plane];
 let w=xr-xl,h=yr-yl,mg=w*.083,fs=w*.027;
 for(let k of ks){
  let field=db.sections[k][sf],sl=field[plane],a=document.createElement('article');a.className=k==='C3'?'hot':'';
  let code='<svg style="width:100%;display:block;background:#fbfcfe" viewBox="'+[xl-mg,-yr-mg*.4,w+1.3*mg,h+mg*1.23].join(' ')+'"><defs><clipPath id="clip'+k+'"><rect x="'+xl+'" y="'+(-yr)+'" width="'+w+'" height="'+h+'"/></clipPath></defs>';
  let grid=(x,y,x1,y1,n,tx,ty,align)=>'<path d="M'+x+' '+(-y)+'L'+x1+' '+(-y1)+'" stroke="'+(n==0?'#91aabd':'#dfe8ef')+'" stroke-width="'+w*.0016+'"/><text font-family="Consolas,monospace" fill="#55718a" text-anchor="'+align+'" x="'+tx+'" y="'+(-ty)+'" font-size="'+fs+'">'+n+'</text>';
  for(let x=Math.ceil(xl/gap)*gap;x<=xr;x+=gap)code+=grid(x,yl,x,yr,x,x,yl-1.6*fs,'middle');
  for(let y=Math.ceil(yl/gap)*gap;y<=yr;y+=gap)code+=grid(xl,y,xr,y,y,xl-.5*fs,y-.32*fs,'end');
  code+='<g clip-path="url(#clip'+k+')">';
  for(let key of ['coat','lining','dress','sleeve','collar','skin','hardware']){
   if(mute.has(key)||!sl[key]?.length)continue;
   code+='<path d="'+sl[key].map(r=>'M'+r[0]+' '+(-r[1])+'L'+r[2]+' '+(-r[3])).join('')+'" fill="none" stroke="'+ink[key][1]+'" stroke-width="'+w*.0038+'" stroke-linecap="round"/>'
  }
  let desc=plane==='neck'?'世界坐标 Z1425 横剖，角色移动时截面会离开颈部':plane.startsWith('cuff')?(k.length===1?'参考模型衣饰合并显示':'垂直前臂轴剖切，金色为实际切过的金属件'):plane==='arm'?(field.width==null?'无完整上臂皮肤截面':'皮肤宽 '+fmt(field.width)+' · 厚 '+fmt(field.depth)+' mm'):plane==='shoulder'?'经左肩关节，右方为前方':'俯视，下方为角色正面';
  code+='</g></svg>';
  a.innerHTML='<header><b>'+k+' · '+names[k]+'</b><span>F'+String(field.sourceFrame).padStart(3,'0')+'</span></header>'+code+'<footer>'+desc+'</footer>';g.append(a)
 }
 $('remark').textContent='同一图组使用同一比例。垂轴剖面以左肩向肘部 105 mm 处为中心，右方为臂外侧，上方为身后。局部横剖显示角色左侧，举臂时可切至全截面。参考衣层按合并材质归为外衣，女管理员部分皮肤缺面。参考垂臂取 F001。';
 $('info').innerHTML=panel('左上臂皮肤宽度 · 毫米',table(['版本','垂臂','抬臂','过顶','招手','屈肘','交臂'],all.map(k=>[k+' · '+names[k],...[171,13,37,85,120,130].map(i=>fmt(db.sections[k][i].width))])))
}
function detailFace(){
 $('sel').innerHTML='<b>C3 · F171　同一镜头检查颏缘与眼睛</b>';let g=$('grid');g.style.setProperty('--n',4);
 for(let [tag,cap] of [['Old','旧实体显示 · 描边遮脸'],['Gray','新版灰模 · 隐藏轮廓层'],['EV','EEVEE · 材质着色'],['Cycles','Cycles · 材质着色']]){
  let a=document.createElement('article');a.innerHTML='<header>'+cap+'</header><figure><img src="'+src(tag+'Preview')+'"></figure>';a.onclick=()=>{let z=$('zoom');z.querySelector('div').textContent=cap;z.querySelector('img').src=a.querySelector('img').src;z.showModal()};g.append(a)
 }
 $('info').innerHTML=panel('预览方式','<p>工程默认使用材质预览。配套启动工具在灰模下隐藏 0012 颏缘轮廓层，切回材质时恢复。眼睛的高光与虹膜由着色节点生成，只在完整材质模式中判断。这里的灰模样图用 Workbench 隐藏该层后渲染，右侧是两种渲染引擎的验证图。</p>')
}
function stats(ks){
 let out='',lbl=k=>k+' · '+names[k],fmt2=x=>x==null?'—':x.toFixed(3);
 if([0,1,2,4,5,9].includes(mode)){
  let group=mode==9?all:ks;
  out+=panel('肩宽、上臂截宽与衣袖开口　<small>毫米</small>',table(['版本','裸肩总宽','左上臂截宽','右开口高度','左开口高度','上袖外移量'],group.map(k=>[lbl(k),fmt(db.shoulders[k].width),fmt(db.sections[k]['171'].width),db.opening[k].R??'未见直通缝',db.opening[k].L??'未见直通缝',fmt(jump(k))]))+'<p>裸肩在 F000 肩轴上方 20 mm 取水平截宽。上臂沿左肩肘轴 105 mm 取皮肤宽度。开口按正面自 Z1140 向上连续可见的 3 mm 净缝统计。上袖外移量为右袖 Z1260 到 Z1220 外缘的变化。空白项表示参考皮肤缺面。</p>')
 }
 if(mode==0)out+=panel('比较次序','<p><b>C0</b> 取 V52.15-B3 + H2 原版。<b>C1</b> 只改袖山松量、腋下搭接、左右袖饰。<b>C2</b> 叠加温和抬肩、收肩。<b>C3</b> 进一步提高白色立领上沿，按小刻的外形收颈。四版的头、脸、眼睛和头发位置一致。</p><p>先看“肩颈同距”，再到“局部剖面”切换左右袖饰和颈部。“连续形变”可在全身热图、肩袖灰模、右袖饰三种观察方式之间切换。</p>')
 if(mode==1)out+=panel('袖筒内外缘 · 毫米',table(['版本','Z1180 宽','Z1100 宽','Z1020 宽','对女管理员偏差','对小刻偏差'],ks.map(k=>[lbl(k),...[1180,1100,1020].map(z=>fmt(width(k,z))),...['D','X'].map(t=>k===t?'—':fmt(db.errors[k][t]))]))+'<p>沿主袖片与袖口每 5 mm 取样。偏差取 53 个高度内外缘绝对差的平均值。腋下连接的调整在外衣侧片上，单独观察袖筒时不会完全反映在这条线中。</p>')
 if(mode===3||mode===9){
 const row=k=>{let n=db.neck[k],w=n.neck_by_Z[1425];return [lbl(k),fmt(n.chin),fmt(n.skin_top_Z_by_X[90]),fmt(n.chin_to_x90),w.closed?fmt(w.span):'缺面',fmt(n.front.chin_to_front_collar)]};
 out+=panel('头部固定 · 正交测量　<small>毫米</small>',table(['版本','下巴 Z','肩面 Z · X90','下巴至肩面','颈宽 · Z1425','下巴至前领'],['D',...orig,'X'].map(row))+'<p>前领按下巴下方中央 40 mm 窗口的可见衣物上沿中位数测量，女管理员的竖领高于裸肩。C3 的白色锯齿领仍与下巴留有间距。女管理员未保留可用的完整颈部截面。</p>');
 out+=panel('裸肩曲线 · 垂臂　<small>横坐标为距中线的横向距离，纵坐标为高度，单位均为 mm</small>',drawShoulders());
 out+=panel('原始参考网格','<p>两份 PMX 的肌肤和服装均没有共用顶点索引。合并几何同位的拆点后，女管理员的主袖与衣身相连，衣下上臂皮肤缺失。小刻保留上臂皮肤，左右袖与衣身分别成片。母版继续保留完整人体与独立衣层，当前版本不删面。</p>');
 }
 if([7,9].includes(mode))out+=panel('袖部网格 · F000',table(['版本','三角面','每 100 cm² 面数','最小角低于 10°','中位边长 mm'],all.map(k=>{let t=db.metrics[k].regions.sleeve;return [lbl(k),t.n,fmt(t.density),fmt(t.slim)+'%',fmt(t.edge)]}))+'<p>固定空间窗口内按面中心取样，内外层面积合计。窗口内面数随形体改变，四个候选总顶点数与连接关系一致。</p>')
 if([8,9].includes(mode)){
 out+=panel('原网格边拉伸 · 170 帧',table(['版本','腋区衣物 P95','上臂皮肤区 P95','袖山 P95','侧片 60 边最大值','上衣 P95'],orig.map(k=>[lbl(k),...['axilla','skinAxilla','sleeveCap','fold18','upper'].map(t=>fmt2(t==='fold18'?db.stretch[k][t].worst[0].multiplier:db.stretch[k][t].peak_p95))]))+'<p>表中 P95 为每帧伸长倍率第 95 百分位的最高值。统计原网格边，排除 F001 长度不超过 2 mm 的边。热图使用逐帧三角化边，包含四边面临时对角线，两种口径分开看。袖山和腋区在三个修正版中的原边最大值分别为 1.948 和 1.996，仍有其他区域的短边超过 2 倍。F137 的上衣最高 2.819 倍。</p>')
 out+=panel('连续动作中超过两倍拉伸的次数',table(['版本','袖山累计','腋区累计','上衣累计','上衣单帧最多','上衣最大倍率'],orig.map(k=>{let u=db.stretch[k];return [lbl(k),...['sleeveCap','axilla','upper'].map(t=>u[t].frames.reduce((sum,row)=>sum+row[1],0)),u.upper.peak_over2,fmt2(u.upper.worst[0].multiplier)]}))+'<p>同一条边在不同帧超限分别计数。区域范围有重叠，不作加总。热图下方的百分比使用三角化边，不能和这张表直接相减。</p>')
 out+=panel('检出相交的帧数 / 170',table(['版本','右主袖 × 右饰','右袖口 × 右饰','左袖口 × 左饰','右袖 × 手臂','右饰内部','左饰内部'],orig.map(k=>[lbl(k),...['metalSleeve','metalCuff','metalCuffL','skinR','metalSelf','metalSelfL'].map(t=>db.hits[k][t][0])]))+'<p>84 组表面检测。双侧袖饰与各自袖口、右饰与主袖的交叠已消除，左右主袖与手臂均为 0 帧。C1 至 C3 各有右饰 4 帧、左饰 3 帧的金属内部接触，点到对边距离小于 0.001 mm，位于星饰接缝，保留原始结果。右侧回勾按原有十二个截面重排。</p><div id="jumps" class="row"></div>')
 }
 if(mode===9)out+=panel('基准保护','<p>F171 的 C0 与 V52.15-B3 的 F171 逐顶点一致。四版骨架变换在 F000–171 相同，282 对缝点在每帧的最大间隙均为 0 mm。原版 UV、连接关系及权重保留。腰裙指标按 F001 复核。外套在 Z1130 的宽度增加 1.65 mm，Z1040 至 Z1110 四个截面及裙摆最低点均不变。</p>'+table(['版本','腰部宽深最大差 mm','裙摆高度差 mm','平面支撑距离差 mm'],orig.map(k=>[lbl(k),...['waistMax','hemMax','pointMax'].map(t=>fmt(db.metrics[k].garment[t]))])))
 $('info').innerHTML=out;
 if($('jumps'))for(let [d,j] of [['侧片',14],['上举',37],['袖饰',105],['屈肘',121],['交臂',130]])$('jumps').append(button(d+' · F'+j,false,()=>{sel=orig;f=j;setMode(8);window.scrollTo(0,0)}))
}
function drawShoulders(){
 let x=q=>64+(q-55)*8.1,y=h=>36+(1408-h)*3.7;
 let output='<svg viewBox="0 0 900 328" style="max-width:1050px;display:block;margin:auto;width:100%;position:static;font:14px Segoe UI,Microsoft YaHei;fill:#23495e">';
 for(let h=1340;h<=1400;h+=10)output+='<path stroke="#d5e0ea" d="M64 '+y(h)+'H840"/><text x="16" y="'+(y(h)+5)+'">'+h+'</text>';
 for(let q=60;q<=150;q+=10)output+='<text x="'+x(q)+'" y="312" text-anchor="middle">'+q+'</text>';
 for(let [i,k,c] of [[0,'C0','#a05c37'],[1,'C2','#8071bf'],[2,'C3','#087d76'],[3,'X','#164161']]){
  let curve=Object.entries(db.neck[k].skin_top_Z_by_X).filter(([a,b])=>a>=55&&b!=null&&b>=1337).map(([a,b])=>x(a)+','+y(b)).join(' ');
  output+='<text x="'+(80+210*i)+'" y="22" fill="'+c+'">'+k+' '+names[k]+'</text><polyline fill="none" stroke="'+c+'" points="'+curve+'" stroke-width="3" '+(k==='X'?'stroke-dasharray="7 4"':'')+'/>';
 }
 return output+'</svg>'
}
