
const ASSETS=__ASSETS__;
const LINES=__CURVES__;
const $=id=>document.getElementById(id),H=['H0','H2','H21'],names=['H0','H2','H2.1'],note=['原版 · 原丝带','上版 · T3 纹样','新扣 · 原版纹样'];
const tabs=['局部特写','视频叠图','剖面读数','全身姿态','制作记录'];
const poses={R:'自然垂臂',A:'标准 A 字',U:'双臂举高'},local={front:'正面与丝带',macro:'胸扣正面',detail:'微俯 9°',l45:'左 45°',r45:'右 45°',l79:'左 79°',side:'右 79°',l90:'正左侧 90°',r90:'正右侧 90°',tilt:'斜俯视',crown:'俯视 35°',match:'原画角度'},body={'0':'正面','-35':'左 35°','35':'右 35°','90':'侧面','180':'背面'};
let tab=0,pose='R',angle='detail',full='0',idx=2,op=48,border=true,pages=[],curr=0;
function buttons(map,choice,action){return Object.keys(map).map(k=>'<button class="'+(k==choice?'active':'')+'" onclick="'+action+'(\''+k+'\')">'+map[k]+'</button>').join('')}
function change(t){tab=Number(t);paint()}function posture(t){pose=t;if(pose!='R'&&!['front','l45','r45'].includes(angle))angle='front';paint()}function view(t){if(tab==0)angle=t;else full=t;paint()}
function zoomImage(key,label,klass='photo'){let i=pages.push([key,label])-1;return '<img class="'+klass+'" alt="'+label+'" src="'+ASSETS[key]+'" data-image="'+i+'" onclick="show('+i+')">'}
function show(i){curr=(i+pages.length)%pages.length;let [key,title]=pages[curr];$('zoom').src=ASSETS[key];$('stamp').textContent=title;$('zoom').classList.remove('big');$('stage').scrollTo(0,0);if(!$('dialog').open)$('dialog').showModal()}
$('size').onclick=$('zoom').onclick=()=>$('zoom').classList.toggle('big');$('close').onclick=()=>$('dialog').close();$('prev').onclick=()=>show(curr-1);$('next').onclick=()=>show(curr+1);
document.addEventListener('keydown',e=>{if($('dialog').open&&['ArrowLeft','ArrowRight'].includes(e.key))show(curr+(e.key=='ArrowLeft'?-1:1))});
function sheet(){
 let cameras=tab===3?body:pose==='R'?local:{front:local.front,l45:local.l45,r45:local.r45},v=tab===3?full:angle;
 let meta=tab===3?'全身采用相同正交尺度，观察胸扣在整套服装中的比例。举臂为参考图启发的静帧，躯干保持正对镜头。':'先看正面星芒与原版穿带环，再切换到 79° 和 90°，比较上尖与翻领的距离。点击任意画面放大，方向键切换版本。';
 let out='<div class="row"><small>姿态</small>'+buttons(poses,pose,'posture')+'</div><div class="row"><small>镜头</small>'+buttons(cameras,v,'view')+'</div><div class="grid">';
 H.forEach((h,i)=>{out+='<article class="'+(i===2?'focus':'')+'"><div class="caption"><strong>'+names[i]+'</strong><span>'+note[i]+'</span></div>'+zoomImage(pose+h+'-'+v,names[i]+'　'+poses[pose]+' / '+cameras[v])+'</article>'});
 return out+'</div><aside><b>'+poses[pose]+'　 /　'+cameras[v]+'</b><div>'+meta+'</div></aside>'+(tab==0&&pose!='R'?'<p class="fine">切换到自然垂臂，查看严格侧面、微俯、斜俯视和原画机位。</p>':'')
}
function setVersion(i){idx=Number(i);paint()}
function blend(v){op=Number(v);$('over').style.opacity=op/100;$('amount').textContent=op+'%';$('mix').value=op}
function showOverlay(){
 return '<div class="flex"><div class="slab"><svg viewBox="0 0 1140 1050"><image x="-933" y="-3558" width="3840" height="5121" href="'+ASSETS.ref+'"/></svg><img id="over" style="opacity:'+op/100+'" src="'+ASSETS['R'+H[idx]+'-match']+'"><svg id="outline" style="opacity:'+(border?1:0)+'" viewBox="0 0 1140 1050"><path d="'+LINES[H[idx]]+'" fill="none" stroke="#67ffe4" stroke-width="3.25"/></svg></div><div><div class="card"><h2>《下载（6）》　5.48 秒</h2><div class="row">'+buttons(names,idx,'setVersion')+'</div><label>模型不透明度　<b id="amount">'+op+'%</b><input id="mix" type="range" value="'+op+'" oninput="blend(this.value)" min="0" max="100"></label><div class="both"><span>视频原画</span><span>模型实渲</span></div><div class="row"><button onclick="blend(0)">原画</button><button onclick="blend(50)">半透明</button><button onclick="blend(100)">模型</button></div><label class="check"><input type="checkbox" id="lineSwitch" '+(border?'checked':'')+' onchange="border=this.checked;$(\'outline\').style.opacity=border?1:0">青线显示可见胸扣轮廓</label></div><div class="card"><h2>对齐依据</h2><p>按画面中的翼尖与中心位置估算视角。三版共用正交机位，俯角 20.5°，画面内旋转约 5.9°。青线来自模型投影，已扣除丝带遮挡。</p><p>重点对照上尖、星肩、侧翼和外环。H2.1 中央保留 H0 穿带环，双耳、领口和布面褶皱仍可见差异。相机与照明为近似匹配。</p><div class="row"><button onclick="show(0)">查看完整参考帧</button><button onclick="show(1)">查看叠图图版</button></div></div></div></div>'
}
function paint(){
 $('tabs').innerHTML=buttons(tabs,tab,'change');pages=[];let content='';
 if(tab===0||tab===3)content=sheet();
 if(tab===1){pages=[['ref','《下载（6）》完整参考帧'],['overlay','原画与投影对照']];content=showOverlay()}
 if(tab===2)content='<div class="flex"><article>'+zoomImage('cut','胸扣剖面 · 点击原图查看读数','sheet')+'</article><div class="card"><h2>扣背至衣物的前后间距</h2><p>自然垂臂，沿角色前后方向量到最靠前的白裙、蓝外衣或翻领。单位为毫米。</p><table><tr><th>取样点</th><th>H0</th><th>H2</th><th>H2.1</th></tr><tr><td>上尖附近</td><td>53.2</td><td>67.6</td><td>42.8</td></tr><tr><td>中线 Z 1355</td><td>30.6</td><td>47.8</td><td>35.5</td></tr><tr><td>右侧环面</td><td>5.9</td><td>11.9</td><td>7.9</td></tr><tr><td>右侧翼尖</td><td>27.2</td><td>30.8</td><td>27.7</td></tr></table><p>三个版本的主翼跨度均为 156.36 mm。H2.1 让上尖向领口回收，右翼尖读数已接近 H0。</p><p class="fine">上尖与翼尖按各自高度取样，不能据此推算整件的最小净距。翻领两侧形状不同，左侧对称取样点仅约 3.6 mm。点击剖面图可放大。</p></div></div>';
 if(tab===4)content='<div class="flex"><div class="card"><h2>延续 H0 的细节</h2><p>保留 G0 身材、G2 翻领、细缎折边。H2.1 重建了尖顶中脊、分叉星肩、双槽外环、后掠侧翼和下耳。主要银面与原穿带环共用 H0 的金属材质，深蓝底、小金钩与暗槽保留独立材质。</p><p>原穿带环的 340 个顶点保留原形与 UV，安装位置前移 4 mm。白带收拢至环下，三条丝带从 H0 内嵌图集取色，按新版带宽微调位置和倾角。</p><div class="bullet"></div><h2>场景索引</h2><table><tr><th>姿态</th><th>H0</th><th>H2 · T3</th><th>H2.1</th></tr><tr><td>自然垂臂</td><td>01</td><td>02</td><td>03</td></tr><tr><td>标准 A 字</td><td>04</td><td>05</td><td>06</td></tr><tr><td>双臂举高</td><td>07</td><td>08</td><td>09</td></tr></table></div><div class="card"><h2>静态检查范围</h2><p>三种姿态下，H2.1 的胸扣、丝带与其余网格的指定相交检查均未发现交叉。金属组件内部嵌接不在此项检查内。H0 保留原有四组搭接。</p><p>举臂使用单独的手臂、肩饰、头发与翼尖修正。肩背和袖口仍有局部搭接。尚未验证连续动作、动力学和游戏运行版。</p><div class="row"><button onclick="show(0)">正侧面总图</button><button onclick="show(1)">三姿态总图</button></div></div></div>';
 if(tab===4)pages=[['detail','正侧面特写'],['full','三姿态全身']];
 $('view').innerHTML=content
}paint()
