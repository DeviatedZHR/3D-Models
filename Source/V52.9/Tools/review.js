const $=s=>document.getElementById(s),names={C:'C3+D3 对照',E1:'E1 自然过渡',E2:'E2 均衡填充',E3:'E3 红线轮廓',D:'女管理员',X:'小刻'},keys=['C','E1','E2','E3'],presets=Object.fromEntries(keys.map(k=>[k,names[k]])),poses={0:'A 字',1:'垂臂',13:'平举',25:'斜上',37:'过顶',85:'招手'},pad=f=>String(f).padStart(3,'0'),nm=(k,f,v)=>k+'-'+pad(f)+'-'+v,near=(n,vals)=>vals.reduce((p,q)=>Math.abs(n-p)<=Math.abs(n-q)?p:q),val=i=>$(i).value;
function load(id,key){const el=typeof id=='string'?$(id):id;if(el.dataset.key===key)return;el.dataset.key=key;if(!img[key])throw Error('缺少画面 '+key);el.src=img[key]}
function select(id,opts,v,fn){let s=$(id);s.innerHTML=Object.entries(opts).map(([k,t])=>'<option value="'+k+'">'+t+'</option>').join('');s.value=v;s.onchange=fn}
function segments(id,opts,start,fn){let s=$(id);s.innerHTML='';for(const [v,t]of Object.entries(opts)){let b=document.createElement('button');b.textContent=t;b.dataset.key=v;s.append(b);b.classList.toggle('sel',v==start);b.onclick=()=>{Array.from(s.children).forEach(z=>z.classList.toggle('sel',z===b));fn(v)}}}
function table(h,r){return '<div class="table"><table class="stats"><thead><tr>'+h.map(a=>'<th>'+a+'</th>').join('')+'</tr></thead><tbody>'+r.map(a=>'<tr class="'+(String(a[0]).startsWith('E2')?'focus':'')+'">'+a.map(n=>'<td>'+n+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function card(k,c,id,foot=''){return '<figure class="card '+(k==='E2'?'hot':'')+'"><h4>'+names[k]+'<em>'+c+'</em></h4><div class="picture"><img alt="'+names[k]+'" id="'+id+'"><svg viewBox="0 0 440 600" id="sk'+id+'"></svg></div>'+(foot?'<figcaption>'+foot+'</figcaption>':'')+'</figure>'}
function grid(id,list,cap,imgs,extra=''){
 let g=$(id);g.className='grid '+extra+' '+(list.length==4?'four':list.length==3?'three':'');g.style.setProperty('--n',list.length);g.innerHTML=list.map((n,i)=>card(n,cap(n),id+i)).join('');if(imgs)list.forEach((n,i)=>load(id+i,imgs(n)))
}
function n2(v){return v.toFixed(2)}
document.addEventListener('click',e=>{let a=e.target.closest('.picture');if(a){stop();$('big').src=a.querySelector('img').src;$('zoom').showModal()}})
$('zoom').onclick=()=>$('zoom').close();
let page='wear',view='near',count='four',pf=37,frame=37,mode='four',playing=false,clock=0;
const pages={wear:'01　穿衣比较',anim:'02　连续动作',slice:'03　纵横剖面',screen:'04　原画叠图',info:'05　全身参考'};
function change(k){stop();page=k;Object.keys(pages).forEach(n=>$(n).hidden=k!==n);if(k=='anim')film();if(k=='slice')sections();if(k=='screen')video();if(k=='info')refs();if(k=='wear')gallery()}
segments('nav',pages,page,change)
const views={near:'正侧 90°',chest:'正面',r45:'斜前 45°',l45:'斜前 −45°',side2:'另一侧',tilt:'肩颈俯视',macro:'胸扣特写',rear:'背肩',frontfull:'全身正面',oblique:'全身 −46°',profile:'全身侧面',back:'全身背面',white:'白裙单穿 · 正侧',white45:'白裙单穿 · 斜前',whitefront:'白裙单穿 · 正面',cloth:'去扣与丝带 · 正侧',cloth45:'去扣与丝带 · 斜前'};
const add=k=>(D.metrics[k].sample[1314].rays.inner.at(-1)-D.metrics.C.sample[1314].rays.inner.at(-1)).toFixed(1);
function gallery(){
 let picks=count=='four'?keys:[val('pick1'),val('pick2')];$('picks').hidden=count=='four';grid('wardrobe',picks,k=>k=='C'?'原弧度':'白裙 +'+add(k)+' mm',k=>nm(k,1,view))
 let a=val('poseDir');grid('poses',picks,k=>'F'+pad(pf)+' · '+poses[pf],k=>nm(k,pf,a))
}
$('picks').innerHTML='<select id="pick1"></select>　与　<select id="pick2"></select>';
select('pick1',presets,'E2',gallery);select('pick2',presets,'E3',gallery)
const quick={near:views.near,white:'白裙单穿',cloth:'蓝衣去扣',chest:'正面',r45:'斜前 45°',frontfull:'全身'};
segments('angle',quick,view,v=>{view=v;$('detail').value=v;gallery()})
select('detail',views,view,()=>{view=val('detail');Array.from($('angle').children).forEach(b=>b.classList.toggle('sel',b.dataset.key==view));gallery()})
segments('layout',{four:'四版并列',two:'双版放大'},count,v=>{count=v;gallery()})
segments('poseBtns',{1:'垂臂',13:'平举',25:'斜上',37:'过顶',85:'招手'},pf,v=>{pf=+v;gallery()})
$('poseDir').onchange=gallery
$('numbers').innerHTML=table(['方案','人体前移','白裙前移','穿带环至白裙','星尖至白裙','环至翻领','左右支点至衣层'],keys.map(k=>{let g=D.metrics[k],m=g.measurements;return[names[k],n2(g.sample[1314].rays.body.at(-1)-D.metrics.C.sample[1314].rays.body.at(-1)),add(k),n2(m.ring.inner.mm),n2(m.tip.inner.mm),n2(m.ring.min_mm),n2(m.padL.min_mm)+' / '+n2(m.padR.min_mm)]}))
const snap=f=>1+3*Math.round((f-1)/3),reverse=f=>f>37&&f<=73?74-f:f;
function imgKey(k,f,angle){
 if(['X','D'].includes(k))return nm(k,snap(f),'f')
 if(k=='C'){let n=reverse(f);if(angle==='arms')n=n===74?75:(n%2?n:n-1);return nm('C',n,angle+'-m')}
 return k+'-'+angle+'-'+pad(f)
}
let shown=[];
function film(){stop();let selectVal=val('animPick');shown=mode=='four'?keys:mode=='ref'?[selectVal,'D','X']:mode=='pair'?['C',selectVal]:['C','E2'];$('animPick').disabled=!['pair','ref'].includes(mode);$('bones').disabled=mode=='tight';
 grid('filmGrid',shown,k=>k=='D'||k=='X'?'PMX 重放':mode=='tight'?'肩部 35°':'正面',null,'tall')
 $('movNote').textContent=mode=='ref'?'三者按每 3 帧同步取样，参考使用各自骨长。橙色为臂饰，青色为小刻衣身挂件。':mode=='tight'?'对照特写隔帧采样，E2 特写逐帧渲染。观测右肩领钩和手臂内侧。':'全身按 24 fps 的工程帧号播放。骨架仅标出主要关节链，黄色为角色右侧，绿色为左侧。'
 update()
}
function overlay(k,f){
 const paths=D.skel[k][f],colors=['#f8f8ff','#ffc852','#20eddc','#ffc852','#20eddc']
 return paths.map((ps,i)=>{let pts=ps.map(([x,y,z])=>[(220+x*600/2050).toFixed(2),(300-(z-940)*600/2050).toFixed(2)]);return '<polyline points="'+pts.map(p=>p.join(',')).join(' ')+'" fill="none" stroke="#132b45" stroke-width="4"/><polyline fill="none" points="'+pts.map(p=>p.join(',')).join(' ')+'" stroke="'+colors[i]+'" stroke-width="2.2"/>'+pts.map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="2.8" fill="'+colors[i]+'" stroke="#19324d" stroke-width="1"/>').join('')}).join('')
}
function update(){
 let f=mode=='ref'?snap(frame):frame;
 $('seek').value=frame;$('frame').textContent='F'+pad(f)+' / 109'
 shown.forEach((k,i)=>{load('filmGrid'+i,imgKey(k,f,mode=='tight'?'arms':'frontfull'));$('skfilmGrid'+i).innerHTML=$('bones').checked&&mode!='tight'?overlay(k,f):''})
 const m=D.links.E2[f],old=D.links.C[f];
 $('moveRead').innerHTML='F'+pad(f)+'　右肩钩至翻领最近顶点距离　对照 <b>'+n2(old[0][0])+' mm</b>　新版 <b>'+n2(m[0][0])+' mm</b>　　左白章至袖面　对照 '+n2(old[1][0])+' mm　新版 '+n2(m[1][0])+' mm'
 $('tracking').innerHTML=table(['跟踪对象 · mm','对照 F001','对照 F'+pad(f),'E2 F001','E2 F'+pad(f)],['右肩钩 / 翻领','左白章 / 左袖','右吊扣 / 右袖'].map((x,i)=>[x,...[D.links.C[1],old,D.links.E2[1],m].map(a=>n2(a[i][1]))]))
}
function stop(){playing=false;cancelAnimationFrame(clock);$('play').textContent='▶ 播放'}
function setF(f){frame=Math.max(1,Math.min(109,+f));update()}
function play(){if(playing){stop();return}playing=true;$('play').textContent='Ⅱ 暂停';let start=performance.now(),first=frame==109?1:frame
 function tick(t){if(!playing)return;let next=(first-1+Math.floor((t-start)*.024*(+val('rate'))))%109+1;if(next!=frame)setF(next);clock=requestAnimationFrame(tick)}clock=requestAnimationFrame(tick)}
segments('tracks',{four:'四版全身',pair:'对照与候选',tight:'肩部特写',ref:'参考模型'},mode,v=>{mode=v;film()})
select('animPick',{E1:names.E1,E2:names.E2,E3:names.E3},'E2',film)
$('seek').oninput=()=>{stop();setF(val('seek'))};$('bones').onchange=update;$('play').onclick=play
function step(i){stop();setF(frame+(mode=='ref'?3:1)*i)}
$('back1').onclick=()=>step(-1);$('next1').onclick=()=>step(1)
document.addEventListener('keydown',e=>{if(page!=='anim'||$('zoom').open||e.target.matches('input,select,button'))return;if(e.key=='ArrowLeft'||e.key=='ArrowRight'){e.preventDefault();step(e.key=='ArrowRight'?1:-1)}if(e.code=='Space'){e.preventDefault();play()}})
for(let [n,a] of Object.entries({...poses,49:'斜上回落',61:'平举回落',73:'回到垂臂',97:'挥手',109:'结束'})){if(n=='0')continue;let b=document.createElement('button');b.textContent=pad(n)+' '+a;b.onclick=()=>{stop();setF(n)};$('keys').appendChild(b)}
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
const planes={X0:'中央纵剖 · X 0','X-32':'角色右侧纵剖 · X −32',X32:'角色左侧纵剖 · X +32',X65:'翼根边缘纵剖 · X +65',X108:'肩侧纵剖 · X +108',Z1372:'肩峰横剖 · Z 1372',Z1350:'星冠横剖 · Z 1350',Z1338:'框缘横剖 · Z 1338',Z1323:'翼根横剖 · Z 1323',Z1314:'穿带环横剖 · Z 1314',Z1300:'内折横剖 · Z 1300',Z1277:'下缘横剖 · Z 1277',B:'穿支托斜剖'};
const groups={body:['人体','#bc5b74'],inner:['白裙','#00887a'],coat:['蓝衣','#4964be'],lapel:['翻领','#112969'],sash:['浅蓝带','#42a2c7'],silk:['白带','#8f6dbe'],metal:['胸扣','#985320'],ring:['穿带环','#e88b2b'],seat:['支托','#72913b'],'0943':['接条','#7253bb'],'0974':['袖缝','#c65b9a'],'0938':['袖子','#2b65bb'],'0939':['袖子','#2b65bb'],'0958':['肩饰','#95552f'],'0954':['肩饰','#95552f'],'0000':['白章','#778599']};
$('legend').innerHTML=Object.keys(groups).filter(k=>!['0939','0954'].includes(k)).map(k=>'<span><b style="background:'+groups[k][1]+'"></b>'+groups[k][0]+'</span>').join('')
function plot(k,f,plane){
 const vertical=plane.startsWith('X'),wide=$('whole').checked;
 let box=wide?(vertical?[-187,195,1150,1490]:[-260,260,-165,195]):(vertical?[20,183,1215,1395]:[-108,108,40,177])
 if(plane=='X108'&&!wide)box=[-118,130,1215,1445]
 if(plane=='Z1372'&&!wide)box=[-185,185,-122,132]
 const [x0,x1,y0,y1]=box,W=596,H=vertical?550:418,scale=Math.min((W-74)/(x1-x0),(H-72)/(y1-y0)),width=(x1-x0)*scale,height=(y1-y0)*scale,left=47+(W-74-width)/2,top=28+(H-72-height)/2;
 let X=x=>Math.round((left+(x-x0)*scale)*10)/10,Y=y=>Math.round((top+(y1-y)*scale)*10)/10;
 let a='',id='crop'+k+(Math.random()*1e6|0),t=(x,y,s,dir='middle',color='#586d86')=>'<text x="'+x+'" y="'+y+'" text-anchor="'+dir+'" font-size="13" fill="'+color+'">'+s+'</text>'
 a+='<defs><clipPath id="'+id+'"><rect x="'+left+'" y="'+top+'" width="'+width+'" height="'+height+'"/></clipPath></defs>';
 let st=wide||plane==='Z1372'?50:20;
 for(let x=Math.ceil(x0/st)*st;x<=x1;x+=st)a+='<path stroke="'+(x==0?'#acbed2':'#dbe3ed')+'" d="M'+X(x)+' '+top+'v'+height+'"/>'+t(X(x),top+height+18,x)
 for(let y=Math.ceil(y0/st)*st;y<=y1;y+=st)a+='<path stroke="#dbe3ed" d="M'+left+' '+Y(y)+'h'+width+'"/>'+t(left-7,Y(y)+5,y,'end')
 a+=t(left,top-12,vertical?'Z · 高度 ↑':'D · 前方 ↑','start')+t(left+width,top+height+36,vertical?'D · 前方 →　mm':'X · 横向 →　mm','end')
 a+='<g clip-path="url(#'+id+')" stroke-linecap="round" fill="none">'
 let g=D.cuts[k][f][plane]
 for(let [key,[tag,c]]of Object.entries(groups)){
  if(!$('outer').checked&&['coat','lapel','0938','0939','0943','0974'].includes(key))continue
  if(!$('showMetal').checked&&['metal','ring','seat','0954','0958','0000'].includes(key))continue
  if(!$('band').checked&&['sash','silk'].includes(key))continue
  let path=g[key].map(([x,y,u,v])=>'M'+X(x/100)+' '+Y(y/100)+'L'+X(u/100)+' '+Y(v/100)).join('')
  if(path)a+='<path stroke="'+c+'" stroke-width="'+(['body','inner','lapel','coat'].includes(key)?2.4:1.8)+'" d="'+path+'"/>'
 }
 if(plane==='X0'&&+f===1&&$('redline').checked)a+='<polyline fill="none" stroke="#eb393f" stroke-width="2.2" stroke-dasharray="5 4" points="'+D.red.map(([x,y])=>X(x)+','+Y(y)).join(' ')+'"/>'
 return '<figure class="card cut"><h4>'+names[k]+'<em>F'+pad(f)+' · '+planes[plane]+'</em></h4><svg viewBox="0 0 '+W+' '+H+'">'+a+'</g></svg></figure>'
}
function sections(){
 let a=val('lhs'),b=val('rhs'),f=val('cutFrame'),p=val('plane')
 $('cuts').innerHTML=plot(a,f,p)+plot(b,f,p)
 $('measure').innerHTML='<h3>垂臂 · 中央白裙前向深度</h3>'+table(['Z 高度','原 C3+D3',names[a],names[b],'手绘估读'],[1350,1340,1323,1314,1300,1280,1260].map((z,i)=>[z,...['C',a,b].map(k=>D.metrics[k].sample[z].rays.inner.at(-1).toFixed(1)),[78,92.9,109.7,115.1,122.7,128.9,130.9][i]]))
}
select('plane',planes,'X0',sections);select('lhs',presets,'C',sections);select('rhs',presets,'E2',sections);select('cutFrame',poses,1,sections)
for(let id of ['redline','whole','band','outer','showMetal'])$(id).onchange=sections
function video(){
 let k=val('overlayPick');load('source','ref');load('super',nm(k,1,'match'));load('projection',nm(k,1,'match'));$('super').style.opacity=val('opacity')/100
 $('ratio').innerHTML='按原图估算，两翼跨度占翻领跨度约 <b>36.7%</b>。当前模型为 <b>'+n2(100*D.metrics[k].ratio)+'%</b>，正面宽度接近。姿态、镜头与光照不同，不能把叠图差异直接换算成模型厚度。'
 if(!$('vRefs').children.length){$('vRefs').innerHTML=['4.17 s　领缘肩扣','4.50 s　翻领走向','5.35 s　俯视轮廓','6.02 s　同框比例'].map((t,i)=>'<figure class="card"><div class="picture"><img alt="'+t+'" id="v'+i+'"></div><figcaption>'+t+'</figcaption></figure>').join('');for(let i=0;i<4;i++)load('v'+i,'v'+i)}
}
$('opacity').oninput=video;$('orig').onclick=()=>{$('opacity').value=0;video()};$('mod').onclick=()=>{$('opacity').value=100;video()};select('overlayPick',presets,'E2',video)
function refs(){let f=+val('rfPose'),v=val('rfSide')
 grid('bodyRefs',['E2','D','X'],k=>'F'+pad(f),k=>k=='E2'?(v=='s'?nm('E2',f,'oblique'):imgKey(k,f,'frontfull')):nm(k,f,v))}
select('rfPose',{1:'垂臂',13:'平举',25:'斜上',37:'过顶',85:'招手'},37,refs);$('rfSide').onchange=refs;
$('audit').innerHTML=table(['方案','检测姿态','肩峰与翻领交叉帧','袖饰与衣片交叉帧','胸扣和丝带交叉帧','发梢与袖饰或袖子交叉帧'],keys.map(k=>[names[k],110,...D.check[k]]))
gallery()
