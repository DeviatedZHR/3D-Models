const $=id=>document.getElementById(id),ctx=c=>c.getContext('2d')
const modes={set:'翻领对照',pose:'两种姿态',body:'体态白裙',clasp:'胸扣尺寸',cloth:'材质对照',cut:'翻领剖面',gallery:'八向总览',slider:'滑动比较'}
const keys=['F2','G0','G1','G2','G3'],titles={F2:'V52.2 对照',G0:'组合体态 · 旧领',G1:'轻薄修正',G2:'视频还原',G3:'轻盈强化',M:'原材质',B90:'90%',B85:'85%',DF:'F2 白裙',CF:'F2 灰模',C0:'G0 灰模',D0:'G0 白裙'}
const poses={A:'标准 A 字',R:'自然垂臂'},angles=['0','35','90','135','180','-135','-90','-35'],locals=['high','front','side','back'],all=[...locals,...angles]
const views={'0':'正面','35':'前侧 35°','90':'侧面 90°','135':'后侧 135°','180':'背面','-135':'后侧 −135°','-90':'侧面 −90°','-35':'前侧 −35°',high:'肩颈俯视',front:'正面近景',side:'侧面近景',back:'肩后近景',clasp:'胸扣特写',lapel:'斜俯特写'}
let state={mode:'set',pose:'R',view:'high',key:'G2',left:'G0',right:'G2',split:50,bg:0,tier:'D'},epoch=0
const cache={},make=()=>document.createElement('canvas')
const isBody=k=>['D0','DF','CF','C0'].includes(k)
function pic(p,k,v){let id=p+k+'-'+v
 if(!media[id])throw Error('缺少 '+id)
 return cache[id]??=new Promise((ok,err)=>{let img=new Image();img.onload=()=>ok(img);img.onerror=()=>err(Error('图像异常 '+id));img.src=media[id]})
}
const title=(k,m=state.mode)=>m==='clasp'?('G2 · '+({G2:'100%',B90:'90%',B85:'85%'}[k])):m==='cloth'?'G2 · '+(k==='M'?'原材质':'细缎折边'):isBody(k)?titles[k]:k
let info={set:['翻领同看','F2 与 G0 采用原翻领。G1、G2、G3 共用 G0 身体、白裙与原宽胸扣。'],pose:['同款换姿','对照肩端走势、袖子与裙侧的距离。两臂留有容纳蓬袖的空间。'],body:['体态与白裙','G0 保留 F2 肩颈与后背。侧面最容易看清前片的变化。'],clasp:['只变两翼','以 G2 为基准。中央圆环、上方星饰、下方飘带和蓝衣位置保持固定。'],cloth:['只变材质','同一 G2 网格与灯光。观察肩端的亮斑与内缘的细长高光。'],cut:['实测截面','浅灰虚线为 F2。蓝色为翻领或前襟，青色为袖山或白裙，棕色为皮肤。每图独立等比绘制。'],gallery:['同款八向','点击图片放大。通过每格右下方的按钮返回相同角度的五版对照。'],slider:['滑动对比','按住画面左右拖动，或拖动下方滑块。']}
const btn=(label,code,on=false)=>'<button type="button" '+(on?'class="on" aria-pressed="true" ':'')+'onclick="'+code+'">'+label+'</button>'
const pick=(key,val)=>"choose('"+key+"','"+val+"')"
const row=(a,b='')=>'<div class="line"><div class="choice">'+a+'</div><div class="choice">'+b+'</div></div>'
const opt=(t,obj)=>'<select aria-label="'+t+'" onchange="choose(\''+t+'\',this.value)">'+Object.keys(obj).map(k=>'<option value="'+k+'" '+(state[t]===k?'selected':'')+'>'+obj[k]+'</option>').join('')+'</select>'
function controls(t,list,labels={}){return list.map(k=>btn(labels[k]||k,pick(t,k),state[t]===k)).join('')}
function options(){
 let m=state.mode
 if(m==='cut'||m==='gallery')return []
 if(m==='slider'){
  let pair=[state.left,state.right]
  if(!pair.every(k=>keys.includes(k))){
   let available=['high','front']
   if(pair.every(k=>['G2','B90','B85'].includes(k)))available.push('clasp')
   if(pair.every(k=>['G2','M'].includes(k)))available.push('lapel')
   return available
  }
 }
 if(m==='clasp')return ['high','front','clasp']
 if(m==='cloth')return ['high','front','lapel']
 if(m==='body')return ['side','front','high','back','0','35','90','180']
 return all
}
function choose(t,x){
 if(t==='mode'&&x==='body')state.view='side'
 if(t==='mode'&&x==='pose')state.view='0'
 if(t==='mode'&&x==='slider'&&(state.mode==='clasp'||state.mode==='cloth')){state.left=state.mode==='clasp'?'G2':'M';state.right=state.mode==='clasp'?'B90':'G2'}
 if(t==='mode'&&x==='cut')$('stats').open=true
 if(t==='mode'&&x==='slider'&&state.mode==='set'){state.left='G0';state.right='G2'}
 state[t]=x;render()
}
function turn(d){let a=options(),t=a.length?'view':'key';if(!a.length)a=state.mode==='cut'?keys.slice(1):keys
 choose(t,a[(a.indexOf(state[t])+a.length+d)%a.length])}
function compare(k){state.left=k==='F2'?'F2':'G0';state.right=k==='F2'||k==='G0'?'G2':k;state.mode='slider';render()}
function ui(){
 const m=state.mode,a=options(),p=state.pose
 if(a.length&&!a.includes(state.view))state.view=a[0]
 if(m==='cut'&&state.key==='F2')state.key='G2'
 $('nav').innerHTML=controls('mode',Object.keys(modes),modes)
 let bar=controls('pose',['A','R'],poses)
 if(m==='pose')bar=controls('key',keys)
 if(m==='cut'||m==='gallery')bar+='<span class="minor">　版本</span>'+controls('key',m==='cut'?keys.slice(1):keys)
 if(m==='slider'){
  const list={...Object.fromEntries(keys.map(k=>[k,k+' '+titles[k]])),B90:'G2 胸扣 90%',B85:'G2 胸扣 85%',M:'G2 原材质'}
  bar+='　左 '+opt('left',list)+'　右 '+opt('right',list)
 }
 const other=m==='cut'?'<span class="minor">单位　mm　/　实线为当前版本</span>':btn('更换底色','tone()')
 $('tools').innerHTML=row(bar,other)+(a.length?row(btn('‹','turn(-1)')+controls('view',a,views)+btn('›','turn(1)')):'')
 $('tip').innerHTML='<b>'+info[m][0]+'</b><span>'+info[m][1]+'</span>'
 $('info').textContent=(m==='pose'?'两种姿态':poses[p])+'　/　'+(a.length?views[state.view]:modes[m])+'　·　← → 切换'+(m==='slider'?'':'　/　点图放大')
 let rows=[['肩侧跨度',d=>d.angle0.width],['肩顶间距',d=>d.angle0.gap],['外侧折边截厚',d=>d.angle0.rim],['肩前 45° 跨度',d=>d.angle45.width],['胸前身体至白裙',d=>d.chest.inside],['胸前白裙至外衣',d=>d.chest.outside]]
 let cells=keys.map(k=>'<th>'+k+'</th>').join('')
 $('numbers').innerHTML='<table><tr><th>'+poses[p]+'</th>'+cells+'</tr>'+rows.map(([t,f])=>'<tr><td>'+t+'</td>'+keys.map(k=>'<td>'+f(metrics[p+k]).toFixed(2)+'</td>').join('')+'</tr>').join('')+'</table>'
}
function tone(){state.bg=(state.bg+1)%3;document.documentElement.style.setProperty('--ground',['linear-gradient(155deg,#c5d4e2,#829db8 95%)','linear-gradient(155deg,#647990,#1b324d)','linear-gradient(#fff,#d8e1e9)'][state.bg])}
function zoom(c,t){let z=$('big');z.width=c.width;z.height=c.height;ctx(z).drawImage(c,0,0);$('label').textContent=t;$('modal').showModal()}
function legend(p,k,m){
 let d=metrics[p+k]
 if(m==='clasp')return '两翼总宽　'+({G2:'156.4',B90:'140.7',B85:'132.9'}[k])+' mm'
 if(m==='cloth')return k==='M'?'原翻领的明暗与反射':'收敛肩端高光，保留折边亮带'
 if(m==='body')return k.endsWith('F')?'V52.2 对照':'F2 肩背 · F3 胸前'
 if(m==='gallery')return titles[k]
 return '领宽 '+d.angle0.width.toFixed(1)+'　/　肩距 '+d.angle0.gap.toFixed(1)+' mm'
}
function listing(){
 const {mode:m,pose:p,view:v,key:k}=state
 if(m==='gallery')return angles.map(a=>[p,k,a])
 if(m==='pose')return ['A','R'].map(t=>[t,k,v])
 return ({set:keys,body:['CF','C0','DF','D0'],clasp:['G2','B90','B85'],cloth:['M','G2']}[m]).map(t=>[p,t,v])
}
async function cards(epoch0){
 const list=listing(),m=state.mode,n=list.length===8?4:list.length
 let str=list.map(([p,k,v])=>{
  let t=m==='pose'?poses[p]:m==='gallery'?views[v]:title(k)
  let note=m==='pose'||m==='gallery'?k:m==='set'?titles[k]:poses[p]
  let action=m==='gallery'?btn('对照 ›',"state.view='"+v+"';choose('mode','set')"):m==='set'?btn('滑动 ›',"compare('"+k+"')"):''
  return '<article><div class="head"><strong>'+t+'</strong><small>'+note+'</small></div><canvas class="pic" aria-label="'+t+' '+note+'"></canvas><div class="sub"><span>'+legend(p,k,m)+'</span>'+action+'</div></article>'
 }).join('')
 $('stage').innerHTML='<div class="group '+['','','pair','trio','quad','five'][n]+'" style="--num:'+n+'">'+str+'</div>'
 const cc=[...$('stage').querySelectorAll('canvas')]
 await Promise.all(list.map(async([p,k,v],i)=>{
  let img=await pic(p,k,v)
  if(epoch0!==epoch)return
  let c=cc[i];c.width=img.width;c.height=img.height;ctx(c).drawImage(img,0,0)
  c.onclick=()=>zoom(c,poses[p]+'　/　'+title(k,m)+'　/　'+views[v])
 }))
}
async function slider(e){
 let {left:l,right:r,pose:p,view:v}=state
 const [a,b]=await Promise.all([pic(p,l,v),pic(p,r,v)]);if(epoch!==e)return
 $('stage').innerHTML='<div class="drag '+(angles.includes(v)?'full':'')+'"><div class="head"><strong>'+l+' '+titles[l]+'</strong><strong>'+r+' '+titles[r]+'</strong></div><canvas></canvas><input type="range" aria-label="分界位置" min="0" max="100"></div>'
 let c=$('stage').querySelector('canvas'),s=$('stage').querySelector('input'),g=ctx(c),w=c.width=a.width,h=c.height=a.height
 function set(x){state.split=Math.min(100,Math.max(0,x));s.value=state.split;let t=state.split*w/100
  g.clearRect(0,0,w,h)
  for(let i of [0,1]){g.save();g.beginPath();g.rect(i?t:0,0,i?w-t:t,h);g.clip();g.drawImage(i?b:a,0,0);g.restore()}
  g.fillStyle='white';g.fillRect(t-1.6,0,3.2,h);g.beginPath();g.arc(t,h*.76,24,0,2*Math.PI);g.fillStyle='#153b61';g.fill();g.strokeStyle='#fff';g.lineWidth=2;g.stroke()
  g.font='bold 27px Arial';g.fillStyle='#fff';g.textAlign='center';g.fillText('↔',t,h*.76+9)}
 set(state.split);s.oninput=()=>set(Number(s.value))
 const move=x=>{let b=c.getBoundingClientRect();set((x.clientX-b.left)/b.width*100)}
 c.onpointerdown=x=>{c.setPointerCapture(x.pointerId);move(x)};c.onpointermove=x=>{if(c.hasPointerCapture(x.pointerId))move(x)}
}
async function render(){
 let e=++epoch;ui();$('status').textContent='载入中'
 try{
 if(state.mode==='slider')await slider(e)
 else if(state.mode==='cut')cuts()
 else await cards(e)
 if(e===epoch){$('status').textContent='';$('stage').dataset.ready=e}
 }catch(err){$('status').className='err';$('status').textContent=err.message;throw err}
}
document.addEventListener('keydown',ev=>{if($('modal').open||/INPUT|SELECT/.test(ev.target.tagName))return;if(ev.key==='ArrowLeft')turn(-1);if(ev.key==='ArrowRight')turn(1)})
