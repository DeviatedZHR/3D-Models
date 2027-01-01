// Fixed front camera. Keep comparison state out of the general motion player.
let areaFrame=37,areaMetric='boxPct',areaOutline=true;
function areaShift(d){
 const rail=$('area-seek');
 if(rail){rail.value=Math.max(1,Math.min(73,areaFrame+d));rail.oninput()}
}
function areaPanel(ks){
 const op=$('opts'),g=$('grid'),info=$('info'),data=db.area.models;
 const colors={R0:'#5b697c',P1:'#2c6abb',P2:'#af5723',R1:'#008074',D:'#8e4e9a',X:'#927006'};
 const num=v=>v.toLocaleString('zh-CN',{maximumFractionDigits:0}),pct=v=>v.toFixed(2)+'%',tag=i=>'F'+String(i).padStart(3,'0');
 const labels={boxPct:'占红框面积',clothPct:'占可见衣物',largest:'最大连片面积'};
 const value=x=>areaMetric==='largest'?num(x)+' mm²':pct(x);
 const title=k=>k.length>1?k:names[k];
 const badge=k=>'<b style="color:'+colors[k]+'">'+title(k)+'</b>';
 const count=ks.length,found=ks.every(k=>!!pics[k+'-hot37']);
 const multiplier=760/630,fullH=2070*multiplier,fullW=330*fullH/450;
 const boundary='x="'+(460-160*multiplier)+'" y="'+((1565-1320)*multiplier)+'" width="'+(320*multiplier)+'" height="'+(230*multiplier)+'"';
 const cards=[];
 g.className='';g.style.setProperty('--n',count);
 op.innerHTML='<span class="pill" id="area-no"></span><input id="area-seek" type="range" min="1" max="73" step="1" aria-label="举臂动作帧号">';
 const seek=$('area-seek'),no=$('area-no');
 for(let [i,label] of [[1,'起始'],[13,'平举'],[37,'过顶'],[73,'放下']]){
  let b=button(label,false,()=>show(i));b.dataset.frame=i;op.append(b)
 }
 const toggle=button('',false,()=>{areaOutline=!areaOutline;box()});op.append(toggle);
 const tools=document.createElement('div');tools.style='grid-column:1/-1;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap';
 tools.innerHTML='<div class="row">'+[['#407d98','< 1.12'],['#39b7a2','1.12–1.25'],['#fbd675','1.25–1.50'],['#f38d41','1.50–2.00'],['#df393d','≥ 2.00']].map(([col,txt])=>'<span style="font-size:13px;color:#526878"><i style="display:inline-block;vertical-align:-1px;background:'+col+';width:13px;height:13px;border-radius:3px;margin-right:5px"></i>'+txt+'</span>').join('')+'</div><small id="area-status"></small>';g.append(tools);
 const status=$('area-status');
 for(let k of ks){
  const a=document.createElement('article');a.className=k==='R1'?'hot':'';
  a.innerHTML='<header><b style="color:'+colors[k]+'">'+k+'</b>'+names[k]+'</header><figure style="max-width:720px" tabindex="0" role="button" aria-label="'+names[k]+'放大胸侧热图"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 760" width="920" height="760" style="position:static;display:block;width:100%;height:auto;background:#eff4f9;overflow:hidden"><image preserveAspectRatio="none"/><g fill="none"><rect '+boundary+' stroke="#fff" opacity=".94" stroke-width="8"/><rect '+boundary+' stroke="#c32946" stroke-width="4"/></g></svg></figure><footer></footer>';
  const fig=a.querySelector('figure'),svg=fig.querySelector('svg'),im=svg.querySelector('image'),outline=svg.querySelector('g'),foot=a.querySelector('footer');
  fig.onclick=()=>{
   const dlg=$('zoom'),large=dlg.querySelector('img'),z=svg.cloneNode(true);
   z.style.width='920px';z.style.height='760px';
   dlg.querySelector('div').textContent=names[k]+' · '+tag(areaFrame)+'　'+pct(data[k].frames[areaFrame].boxPct)+' 占框　·　单击关闭';
   large.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(z));
   dlg.showModal()
  };
  fig.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();fig.click()}};
  cards.push({k,im,outline,foot});g.append(a)
 }
 function box(){toggle.textContent=areaOutline?'隐藏红框':'显示红框';for(let c of cards)c.outline.style.display=areaOutline?'':'none'}
 box();
 $('remark').innerHTML='统计红框内达到 <b>1.25 倍</b> 的黄色、橙色和红色衣物。红框覆盖 320 × 230 mm，固定在胸侧至上腰。单击图片可放大，拖动下方曲线可定位到对应动作。';
 const chart=document.createElement('section');chart.className='panel';
 chart.innerHTML='<div class="row" style="justify-content:space-between"><h2 style="margin:0">举臂全过程　<span style="font:500 14px Consolas;color:#5d7488">F001 – F073</span></h2><div class="row" id="area-which"></div></div><div id="area-current" class="row" style="margin:9px 0;gap:8px 22px"></div><div style="overflow:auto"><svg id="area-graph" role="img" aria-label="连续受拉面积曲线" viewBox="0 0 980 185" style="display:block;min-width:575px;width:100%;max-width:1280px;cursor:crosshair;touch-action:pan-y;user-select:none"></svg></div>';
 info.append(chart);
 const graph=$('area-graph'),current=$('area-current');
 for(let [key,lbl] of Object.entries(labels))$('area-which').append(button(lbl,key===areaMetric,()=>{areaMetric=key;plot();cursor()}));
 const results=document.createElement('section');results.className='panel';info.append(results);
 const extra=document.createElement('details');
 extra.innerHTML='<summary style="cursor:pointer;color:#38607c;padding:12px 0 0">测量方法与参考范围</summary><p>每个三角面使用本帧的三条边，分别与 F001 的对应边比较，忽略基准长不超过 2 mm 的边。任一有效边达到基准的 1.25 倍，就计入该面的受拉区域。这个倍数表示几何伸长，无法直接推算布料应力。</p><p>正面正交投影，X 为 −160 至 160 mm，Z 为 1090 至 1320 mm。用深度缓冲在 73,600 个取样点判断最前方的三角面，每个点代表 1 mm² 投影。头发、皮肤和部分饰件会遮挡衣物。最大连片包含水平、垂直和斜向相邻的受拉像素。</p><p>红框占比反映画面中受拉区域的大小。可见衣物占比会受各角色领口、露肩范围与饰件覆盖影响。两位参考的裁片、衣层和动作重定向均有差别。建议结合热图位置和连续走势判断。均值按 73 帧等权计算。</p>';
 info.append(extra);
 let height,marker,marks;
 const sx=i=>70+(i-1)*892/72;
 function plot(){
  const key=areaMetric,linear=key!=='largest',high=Math.max(1,...ks.map(k=>data[k].peak[key]));
  const step=linear?(high<=10?2.5:high<=20?5:high<=40?10:high<=60?15:high<=80?20:25):Math.max(250,Math.ceil(high/4000)*1000);
  height=v=>150-134*v/(step*4);
  [...$('area-which').children].forEach((b,j)=>b.className=Object.keys(labels)[j]===key?'on':'');
  let line='<g font-size="12" font-family="Consolas, monospace" fill="#5d7488">';
  for(let n=0;n<=4;n++){
   const v=step*n,y=height(v);
   line+='<path d="M70 '+y+' H962" stroke="#dbe5ed"/><text x="57" y="'+(y+4)+'" text-anchor="end">'+(linear?v+'%':num(v))+'</text>'
  }
  for(let i=1;i<=73;i+=12)line+='<text x="'+sx(i)+'" y="173" text-anchor="middle">'+tag(i)+'</text>';
  line+='</g>';
  for(let k of ks){
   const path=Array.from({length:73},(_,j)=>sx(j+1)+','+height(data[k].frames[j+1][key])).join(' ');
   line+='<polyline points="'+path+'" fill="none" stroke="'+colors[k]+'" stroke-linejoin="round" stroke-width="'+(k==='R1'?3:2.2)+'" '+(k==='D'||k==='X'?'stroke-dasharray="6 3"':'')+'/>'
  }
  graph.innerHTML=line+'<line y1="9" y2="153" stroke="#355066" stroke-width="1.4" stroke-dasharray="3 3"/>'+ks.map(k=>'<circle r="4" fill="'+colors[k]+'" stroke="white" stroke-width="1.5"/>').join('');
  marker=graph.querySelector('line');marks=graph.querySelectorAll('circle')
 }
 function cursor(){
  const x=sx(areaFrame);marker.setAttribute('x1',x);marker.setAttribute('x2',x);
  current.innerHTML='<span class="pill">'+tag(areaFrame)+'</span>'+ks.map((k,i)=>{
   const v=data[k].frames[areaFrame][areaMetric];marks[i].setAttribute('cx',x);marks[i].setAttribute('cy',height(v));
   return '<span>'+badge(k)+'　'+value(v)+'</span>'
  }).join('')
 }
 function at(e){
  let r=graph.getBoundingClientRect();
  let i=Math.max(1,Math.min(73,1+Math.round(((e.clientX-r.left)*980/r.width-70)*72/892)));
  if(i!==areaFrame)show(i)
 }
 graph.onpointerdown=e=>{graph.setPointerCapture(e.pointerId);at(e)};
 graph.onpointermove=e=>{if(graph.hasPointerCapture(e.pointerId))at(e)};
 function show(i){
  areaFrame=i;seek.value=i;no.textContent=tag(i);
  op.querySelectorAll('button[data-frame]').forEach(b=>b.className=+b.dataset.frame===i?'on':'');
  const hd=i===37&&found;
  status.textContent=hd?'F037 高清正视 · 同尺度':'全身热图局部放大 · F037 可看高清正视';
  for(let {k,im,foot} of cards){
   const m=data[k].frames[i];
   const rect=hd?[0,0,920,760]:[460-fullW/2,(1565-1980)*multiplier,fullW,fullH];
   ['x','y','width','height'].forEach((v,j)=>im.setAttribute(v,rect[j]));
   im.setAttribute('href',src(k+(hd?'-hot37':'-'+i)));
   foot.innerHTML='<div class="row" style="justify-content:space-between"><span class="dim">占红框面积</span><b style="font-size:20px;color:'+colors[k]+'">'+pct(m.boxPct)+'</b></div><div style="height:5px;background:#eaf0f4;border-radius:5px;overflow:hidden;margin:4px 0 7px"><div style="height:100%;background:'+colors[k]+';width:'+m.boxPct+'%"></div></div><div class="row" style="justify-content:space-between"><span>占可见衣物</span><b>'+pct(m.clothPct)+'</b></div><div class="row" style="justify-content:space-between"><span>最大连片</span><b>'+num(m.largest)+' mm²</b></div>'
  }
  cursor();
  results.innerHTML='<h2>'+tag(i)+' 逐版数据与全程概览</h2>'+table(['版本','受拉投影 mm²','可见衣物 mm²','占红框','占可见衣物','最大连片 mm²','全程平均占框','全程峰值占框 · 帧号'],ks.map(k=>{
   const a=data[k],m=a.frames[i];return [badge(k),num(m.yellow),num(m.cloth),pct(m.boxPct),pct(m.clothPct),num(m.largest),pct(a.mean.boxPct),pct(a.peak.boxPct)+' · '+tag(a.peakFrame.boxPct)]
  }))
  results.innerHTML+='<h2 style="margin-top:20px">计入被遮挡的衣层</h2>'+table(['版本','本帧胸侧各层','73 帧均值','本帧蓝色外衣','蓝色外衣均值'],ks.map(k=>{const m=data[k].frames[i],a=data[k].mean;return [badge(k),pct(m.flankPct),pct(a.flankPct),m.coatPct==null?'—':pct(m.coatPct),a.coatPct==null?'—':pct(a.coatPct)]}))+'<p>按 F001 的三角面中心选取前侧、距中线 50–150 mm、高 1110–1340 mm 的衣片，按基准面积加权，含被遮挡的面。上表红框只统计最前层的投影。两表的区域、分母和遮挡处理均有差异，建议各自纵向对照。R1 的外观改善比衣层内部更明显。</p>'
 }
 seek.oninput=()=>show(+seek.value);
 plot();show(areaFrame)
}
