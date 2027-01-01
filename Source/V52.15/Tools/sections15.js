let plane='arm',sf=171,magnify=true,ink={skin:['人体','#be5144'],sleeve:['袖片','#1753a6'],coat:['外衣','#0a8071'],lining:['内袖与缝条','#b17b1d'],dress:['白裙','#8e61ad'],collar:['翻领','#3f2a7c']},mute=new Set();
function sections(ks){
 const op=$('opts'),g=$('grid');
 pick('opts',{arm:'上臂 · 垂轴 105 mm',z1240:'腋下 · Z1240 横剖',z1180:'腋下 · Z1180 横剖',shoulder:'肩峰 · 纵剖'},plane,z=>{plane=z;draw()});
 pick('opts',{171:'F171 垂臂',1:'F001 站立',13:'F013 抬臂',37:'F037 过顶',85:'F085 招手',120:'F120 屈肘',130:'F130 交臂'},sf,v=>{sf=+v;draw()});
 op.append(button(magnify?'切换全截面':'放大局部',false,()=>{magnify=!magnify;draw()}));
 let tools=document.createElement('div');tools.className='row';tools.style='grid-column:1/-1;padding:3px 0 6px';
 for(let [k,[label,col]] of Object.entries(ink)){let b=button(label,false,()=>{mute.has(k)?mute.delete(k):mute.add(k);draw()});b.style='font-weight:600;color:'+col+';border-bottom:3px solid '+col+';opacity:'+(mute.has(k)?.35:1);tools.append(b)}
 let hint=document.createElement('small');hint.textContent='点图例隐藏或显示衣层　·　网格单位 mm';tools.append(hint);g.append(tools);
 g.className=ks.length>2?'wide':'';g.style.setProperty('--n',ks.length);
 let [xl,xr,yl,yr,gap]=({arm:magnify?[-73,73,-62,62,10]:[-100,100,-100,100,20],z1240:magnify?[-15,305,-150,150,25]:[-660,660,-550,550,100],z1180:magnify?[-15,305,-150,150,25]:[-660,660,-550,550,100],shoulder:magnify?[-145,145,1140,1410,25]:[-220,220,1100,1480,50]})[plane];
 let w=xr-xl,h=yr-yl,mg=w*.083,fs=w*.027;
 for(let k of ks){
  let field=db.sections[k][sf],sl=field[plane],a=document.createElement('article');a.className=k==='B3'?'hot':'';
  let code='<svg style="width:100%;display:block;background:#fbfcfe" viewBox="'+[xl-mg,-yr-mg*.4,w+1.3*mg,h+mg*1.23].join(' ')+'"><defs><clipPath id="clip'+k+'"><rect x="'+xl+'" y="'+(-yr)+'" width="'+w+'" height="'+h+'"/></clipPath></defs>';
  let grid=(x,y,x1,y1,n,tx,ty,align)=>'<path d="M'+x+' '+(-y)+'L'+x1+' '+(-y1)+'" stroke="'+(n==0?'#91aabd':'#dfe8ef')+'" stroke-width="'+w*.0016+'"/><text font-family="Consolas,monospace" fill="#55718a" text-anchor="'+align+'" x="'+tx+'" y="'+(-ty)+'" font-size="'+fs+'">'+n+'</text>';
  for(let x=Math.ceil(xl/gap)*gap;x<=xr;x+=gap)code+=grid(x,yl,x,yr,x,x,yl-1.6*fs,'middle');
  for(let y=Math.ceil(yl/gap)*gap;y<=yr;y+=gap)code+=grid(xl,y,xr,y,y,xl-.5*fs,y-.32*fs,'end');
  code+='<g clip-path="url(#clip'+k+')">';
  for(let key of ['coat','lining','dress','sleeve','collar','skin']){
   if(mute.has(key)||!sl[key]?.length)continue;
   code+='<path d="'+sl[key].map(r=>'M'+r[0]+' '+(-r[1])+'L'+r[2]+' '+(-r[3])).join('')+'" fill="none" stroke="'+ink[key][1]+'" stroke-width="'+w*.0038+'" stroke-linecap="round"/>'
  }
  let desc=plane==='arm'?(field.width==null?'无完整上臂皮肤截面':'皮肤宽 '+fmt(field.width)+' · 厚 '+fmt(field.depth)+' mm'):plane==='shoulder'?'经左肩关节，右方为前方':'俯视，下方为角色正面';
  code+='</g></svg>';
  a.innerHTML='<header><b>'+k+' · '+names[k]+'</b><span>F'+String(field.sourceFrame).padStart(3,'0')+'</span></header>'+code+'<footer>'+desc+'</footer>';g.append(a)
 }
 $('remark').textContent='同一图组使用同一比例。垂轴剖面以左肩向肘部 105 mm 处为中心，右方为臂外侧，上方为身后。局部横剖显示角色左侧，举臂时可切至全截面。参考衣层按合并材质归为外衣，女管理员部分皮肤缺面。参考垂臂取 F001。';
 $('info').innerHTML=panel('左上臂皮肤宽度 · 毫米',table(['版本','垂臂','抬臂','过顶','招手','屈肘','交臂'],all.map(k=>[k+' · '+names[k],...[171,13,37,85,120,130].map(i=>fmt(db.sections[k][i].width))])))
}
function detailFace(){
 $('sel').innerHTML='<b>B3 · F171　同一镜头检查颏缘与眼睛</b>';let g=$('grid');g.style.setProperty('--n',4);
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
 if(mode==0)out+=panel('比较次序','<p><b>B0</b> 取 V52.14-A2 与 H2 作为对照。<b>B1</b> 恢复上臂体积，同时重裁腋下外衣侧片。<b>B2</b> 再适度调整内肩、袖山和翻领。<b>B3</b> 进一步收窄肩峰，使肩线更早下落。</p><p>先对照 B0 与 B3 的垂臂和上举，再查看 B2。建议以 B3 + H2 评估静态造型，B2 保留为更温和的动态对照。举臂和交臂时的局部拉伸仍需继续调整。</p>')
 if(mode==1)out+=panel('袖筒内外缘 · 毫米',table(['版本','Z1180 宽','Z1100 宽','Z1020 宽','对女管理员偏差','对小刻偏差'],ks.map(k=>[lbl(k),...[1180,1100,1020].map(z=>fmt(width(k,z))),...['D','X'].map(t=>k===t?'—':fmt(db.errors[k][t]))]))+'<p>沿主袖片与袖口每 5 mm 取样。偏差取 53 个高度内外缘绝对差的平均值。腋下连接的调整在外衣侧片上，单独观察袖筒时不会完全反映在这条线中。</p>')
 if(mode==3)out+=panel('头肩比例 · 毫米',table(['角色','中央头高','双耳外缘宽度','下巴高度'],[['女管理员',247.9,177.7,1441.5],...heads.map(k=>[k+' · '+names[k],...['height','width','chin'].map(t=>fmt(db.shoulders[headChoice][k][t]))]),['小刻',258.9,181.8,1435.2]] )+'<p>体表与肩轴不动，只替换头部姿态。H2 为 98%，H3 为 96%，两者均保留五官相对位置与眼型。中央头高排除兽耳。H2 的三项读数均在两位参考范围内。</p>')
 if([7,9].includes(mode))out+=panel('袖部网格 · F000',table(['版本','三角面','每 100 cm² 面数','最小角低于 10°','中位边长 mm'],all.map(k=>{let t=db.metrics[k].regions.sleeve;return [lbl(k),t.n,fmt(t.density),fmt(t.slim)+'%',fmt(t.edge)]}))+'<p>固定空间窗口内按面中心取样，内外层面积合计。窗口内面数随形体改变，四个候选总顶点数与连接关系一致。</p>')
 if([8,9].includes(mode)){
 out+=panel('原网格边拉伸 · 170 帧',table(['版本','腋区衣物 P95','上臂皮肤区 P95','袖山 P95','侧片 60 边最大值','上衣 P95'],orig.map(k=>[lbl(k),...['axilla','skinAxilla','sleeveCap','fold18','upper'].map(t=>fmt2(t==='fold18'?db.stretch[k][t].worst[0].multiplier:db.stretch[k][t].peak_p95))]))+'<p>表中 P95 为每帧伸长倍率第 95 百分位的最高值。统计原网格边，排除 F001 长度不超过 2 mm 的边。热图使用逐帧三角化边，包含四边面临时对角线，两种口径分开看。调整后腋区的衣物拉伸接近对照，袖山局部拉伸略增。</p>')
 out+=panel('检出相交的帧数 / 170',table(['版本','右袖 × 金属件','右袖 × 手臂','左袖 × 手臂','左袖自交','右袖自交'],orig.map(k=>[lbl(k),...['metalSleeve','skinR','skinL','armL','armR'].map(t=>db.hits[k][t][0])]))+'<p>检查 74 组表面。四版均存在右袖与金属件交叠，含安装区域，最高 44 对三角面。表面相交计数不能直接视为可见穿出或松脱。可跳至这些帧查看动作。</p><div id="jumps" class="row"></div>')
 }
 if(mode===9)out+=panel('基准保护','<p>F171 的 B0 与 V52.14-A2 的 F173 逐顶点一致。四版骨架变换在 F000–171 相同，282 对缝点在每帧的最大间隙均为 0 mm。原版 UV、连接关系及权重保留。腰裙指标按 F001 复核。</p>'+table(['版本','腰部宽深最大差 mm','裙摆高度差 mm','平面支撑距离差 mm'],orig.map(k=>[lbl(k),...['waistMax','hemMax','pointMax'].map(t=>fmt(db.metrics[k].garment[t]))])))
 $('info').innerHTML=out;
 if($('jumps'))for(let [d,j] of [['侧片',14],['上举',37],['袖饰',105],['屈肘',121],['交臂',130]])$('jumps').append(button(d+' · F'+j,false,()=>{sel=orig;f=j;setMode(8);window.scrollTo(0,0)}))
}

