const $=s=>document.getElementById(s),ctx=c=>c.getContext('2d'),keys=['S2','F1','F2','F3'],tags={S2:'V52.1 · S2',F1:'F1',F2:'F2',F3:'F3'},nick={S2:'原版对照',F1:'贴合修正',F2:'自然塑形',F3:'轮廓适配'},layers={coat:'完整穿衣',dress:'白裙单穿',gray:'量体灰模'},views={'0':'正面','35':'前侧 35°','90':'侧面 90°','135':'后侧 135°','180':'背面','-135':'后侧 −135°','-90':'侧面 −90°','-35':'前侧 −35°',high:'肩颈俯视',front:'正面近景',side:'侧面近景',back:'后肩近景'},angles=['0','35','90','135','180','-135','-90','-35'],local=['high','front','side','back'],tabs={set:'四版同看',layer:'逐层试衣',close:'局部特写',gallery:'八向总览',swipe:'滑动对照',cut:'衣层剖面'}
let state={mode:'set',layer:'coat',a:'0',l:'high',trial:'F2',left:'S2',right:'F2',split:50,outline:false,tone:0,detail:false},epoch=0,cache={},imgName=(k,p,v)=>(k=='F1'&&p=='gray'?'S2':k)+'-'+p+'-'+v
function pic(k,p,v){
 let key=imgName(k,p,v)
 if(!archive[key])throw Error('缺少图像 '+key)
 if(!cache[key])cache[key]=new Promise((yes,no)=>{let im=new Image();im.onload=()=>yes(im);im.onerror=()=>no(Error(key));im.src=archive[key]})
 return cache[key]
}
function back(g,w,h){let f=g.createLinearGradient(0,0,0,h);const col=[['#bacbda','#7591ad'],['#7f93a7','#415970'],['#e4e9ed','#bacbd7']][state.tone]
 f.addColorStop(0,col[0]);f.addColorStop(1,col[1]);g.fillStyle=f;g.fillRect(0,0,w,h)}
function stamp(g,img,w,h){g.imageSmoothingQuality='high';g.drawImage(img,0,0,w,h)}
function overlay(g,img,w,h){
 const mask=document.createElement('canvas');mask.width=w;mask.height=h;let m=ctx(mask)
 m.drawImage(img,0,0,w,h);let d=m.getImageData(0,0,w,h),z=m.createImageData(w,h),a=d.data,b=z.data
 for(let j=1;j<h-1;j++)for(let i=1;i<w-1;i++){let k=(j*w+i)*4+3;if(a[k]<115)continue
 if(a[k-4]<115||a[k+4]<115||a[k-w*4]<115||a[k+w*4]<115){b[k-3]=255;b[k-2]=210;b[k-1]=102;b[k]=230}}
 m.putImageData(z,0,0);g.drawImage(mask,0,0);g.globalAlpha=.55;g.drawImage(mask,1,0);g.globalAlpha=1
}
const btn=(label,action,on=false)=>'<button '+(on?'class="on" aria-pressed="true"':'')+' onclick="'+action+'">'+label+'</button>'
function choose(key,val){state[key]=val
 if(key=='mode'&&val=='close')state.detail=true
 if(key=='mode'&&val=='set')state.detail=false
 if(key=='a')state.detail=false
 if(key=='l')state.detail=true
 if(key=='mode'&&val=='cut')$('meter').open=true
 render()
}
function buttons(key,obj,list=Object.keys(obj)){return list.map(x=>btn(obj[x],"choose('"+key+"','"+x+"')",state[key]==x)).join('')}
function menu(key){return '<select aria-label="版本" onchange="choose(\''+key+'\',this.value)">'+keys.map(k=>'<option value="'+k+'" '+(k==state[key]?'selected':'')+'>'+tags[k]+' '+nick[k]+'</option>').join('')+'</select>'}
function ui(){
 let {mode,detail}=state
 $('tabs').innerHTML=buttons('mode',tabs)
 const div=t=>'<div class="flex">'+t+'</div>',row=(a,b)=>'<div class="line">'+div(a)+div(b)+'</div>'
 if(mode==='cut'){
 $('ctrl').innerHTML=row('选择候选 '+buttons('trial',tags,keys.slice(1)),'<span class="legend"><i class="mark" style="background:#ad503d"></i>皮肤<i class="mark" style="background:#008474"></i>白裙<i class="mark" style="background:#204fa0"></i>蓝衣<i class="mark" style="background:#9eabbd"></i>S2 虚线</span>');return}
 if(mode==='gallery'){$('ctrl').innerHTML=row(buttons('trial',tags),buttons('layer',layers)+btn('更换底色',"choose('tone',(state.tone+1)%3)"));return}
 let a=detail?buttons('l',views,local):buttons('a',views,angles)
 let toggle=mode==='swipe'||mode==='layer'?btn(detail?'切至全身':'切至特写',"choose('detail',!state.detail)"):''
 let layer=mode=='layer'?buttons('trial',tags):buttons('layer',layers)
 let opt=mode==='swipe'?('左 '+menu('left')+'　右 '+menu('right')):'<label><input type="checkbox" '+(state.outline?'checked':'')+' onchange="choose(\'outline\',this.checked)"> 叠加 S2 外轮廓</label>'
 if(mode==='layer')opt='量体灰模 → 白裙单穿 → 完整穿衣'
 $('ctrl').innerHTML=row(btn('‹','turn(-1)')+a+btn('›','turn(1)'),toggle)+row(layer,opt+btn('更换底色',"choose('tone',(state.tone+1)%3)"))
}
function turn(delta){if(state.mode==='cut')return;if(state.mode==='gallery'){choose('trial',keys[(keys.indexOf(state.trial)+4+delta)%4]);return}let a=state.detail?local:angles,k=state.detail?'l':'a';choose(k,a[(a.indexOf(state[k])+delta+a.length)%a.length])}
function card(t,sub,leg,act){return '<article><div class="cap"><strong>'+t+'</strong><span>'+sub+'</span></div><canvas role="img" aria-label="'+t+' '+sub+'"></canvas><div class="foot"><span>'+leg+'</span>'+act+'</div></article>'}
function wipe(k,p){state.layer=p;state.left='S2';state.right=k==='S2'?'F2':k;choose('mode','swipe')}
function zoom(c,t){let cc=$('zc');cc.width=c.width;cc.height=c.height;ctx(cc).drawImage(c,0,0);$('zt').textContent=t;$('zoom').showModal()}
async function cards(e,v){
 let {mode,layer,trial,outline}=state,trio=mode==='layer'
 let list=trio?['gray','dress','coat'].map(p=>[trial,p]):keys.map(k=>[k,layer])
 $('stage').innerHTML='<div class="group '+(trio?'trio':'')+'" style="--n:'+list.length+'">'+list.map(([k,p])=>{
 let d=metrics[k].values,leg=(p==='coat'?'翻领间距 '+d[0].toFixed(1):p==='dress'?'后片间距 '+d[3].toFixed(1):'背中相对两侧 '+(d[4]>0?'+':'')+d[4].toFixed(1))+' mm'
 return card(trio?layers[p]:tags[k],trio?tags[k]:nick[k],leg,btn('滑动 ›',"wipe('"+k+"','"+p+"')"))
 }).join('')+'</div>'
 let cs=[...$('stage').querySelectorAll('canvas')]
 await Promise.all(list.map(async([k,p],j)=>{
 let img=await pic(k,p,v),edge=outline&&k!=='S2'&&mode!=='layer'?await pic('S2',p,v):null
 if(e!=epoch)return
 let c=cs[j],w=c.width=img.width,h=c.height=img.height,g=ctx(c)
 back(g,w,h);stamp(g,img,w,h);if(edge)overlay(g,edge,w,h)
 c.onclick=()=>zoom(c,tags[k]+' · '+layers[p]+' · '+views[v])
 }))
}
async function gallery(e){
 const k=state.trial,p=state.layer
 $('stage').innerHTML='<div class="group" style="--n:4">'+angles.map(v=>card(views[v],tags[k],layers[p],btn('四版对照 ›',"state.a='"+v+"';choose('mode','set')"))).join('')+'</div>'
 let cs=[...$('stage').querySelectorAll('canvas')]
 await Promise.all(angles.map(async(v,j)=>{
  let img=await pic(k,p,v);if(epoch!==e)return
  let c=cs[j],w=c.width=img.width,h=c.height=img.height,g=ctx(c)
  back(g,w,h);stamp(g,img,w,h);c.onclick=()=>zoom(c,tags[k]+' · '+layers[p]+' · '+views[v])
 }))
}
async function slider(e,v){
 let {left,right,layer}=state
 let [a,b]=await Promise.all([pic(left,layer,v),pic(right,layer,v)])
 if(e!==epoch)return
 $('stage').innerHTML='<div class="swipe" style="max-width:'+(state.detail?930:560)+'px"><div class="cap"><strong>'+tags[left]+'　'+nick[left]+'</strong><strong>'+tags[right]+'　'+nick[right]+'</strong></div><canvas></canvas><input type=range min=0 max=100 aria-label="滑动比较"></div>'
 let c=$('stage').querySelector('canvas'),r=$('stage').querySelector('input'),g=ctx(c),w=c.width=a.width,h=c.height=a.height
 function show(p){state.split=Math.min(100,Math.max(0,p));r.value=state.split;let x=state.split*w/100
 back(g,w,h)
 ;[a,b].forEach((im,j)=>{g.save();g.beginPath();g.rect(j?x:0,0,j?w-x:x,h);g.clip();stamp(g,im,w,h);g.restore()})
 g.fillStyle='#fff';g.fillRect(x-1.3,0,2.6,h);g.fillStyle='#204a70';g.beginPath();g.arc(x,h*.72,23,0,Math.PI*2);g.fill();g.strokeStyle='white';g.stroke()
 g.font='bold 26px Arial';g.fillStyle='white';g.textAlign='center';g.fillText('↔',x,h*.72+8)}
 show(state.split);r.oninput=()=>show(+r.value)
 const change=ev=>{let b=c.getBoundingClientRect();show(100*(ev.clientX-b.x)/b.width)}
 c.onpointerdown=ev=>{c.setPointerCapture(ev.pointerId);change(ev)}
 c.onpointermove=ev=>{if(c.hasPointerCapture(ev.pointerId))change(ev)}
}

const desc=['肩上 · 翻领与皮肤','胸前 · 固定外衣轮廓','白裙 · 前侧挂脖边缘','后背 · 肩胛与中线']
function chart(c,k,i,ref){
 c.width=1440;c.height=592;let g=ctx(c);g.scale(2,2)
 const labels=['shoulder','chest','edge','back'],cc={'972':'#ad503d','1':'#008474','940':'#204fa0','937':'#204fa0','938':'#204fa0','974':'#204fa0','943':'#204fa0'}
 const transform=[([x,z])=>[(x-53)*4.8,(1399-z)*4.8],([x,y])=>[360+x*3.7,(y+163)*3.7],([x,z])=>[355+(x+72)*5.92,(1365-z)*5.92],([x,y])=>[360+x*4.48,(106-y)*4.48]][i]
 g.lineJoin=g.lineCap='round'
 function path(arr,col,w,dash=[]){g.strokeStyle=col;g.lineWidth=w;g.setLineDash(dash);g.beginPath();for(let pt of arr)g.lineTo(...pt);g.stroke();g.setLineDash([])}
 function label(t,x,y,col='#4a6278',align='left'){g.fillStyle=col;g.font='600 18px "Microsoft YaHei UI",sans-serif';g.textAlign=align;g.fillText(t,x,y)}
 function draw(model,dotted){
 let a=metrics[model][labels[i]]
 if(i==2){path(a.map(transform),dotted?'#899bb2':cc[1],dotted?2:3.4,dotted?[6,4]:[]);return}
 for(let nm in a){if(nm==='m')continue
 for(let seg of a[nm])path(seg.map(transform),dotted?'#9aabba':cc[nm],dotted?2:3.4,dotted?[5,5]:[])}
 }
 if(ref&&k!='S2')draw('S2',true);draw(k,false)
 let a=metrics[k][labels[i]]
 if(i==2){label('肩侧',96,58);label('白裙边线',505,225,cc[1]);return}
 let x=[135,35,null,40][i],ys=a.m.map(y=>transform([x,y]))
 path(ys,'#ae7111',2.3)
 for(let [x,y]of ys){g.fillStyle='#ae7111';g.beginPath();g.arc(x,y,4.6,0,2*Math.PI);g.fill()}
 let t=metrics[k].values[[0,2,0,3][i]].toFixed(1)+' mm'
 if(i===0)label(t,ys[0][0]+15,ys[0][1]-12,'#9a5b08')
 if(i===1)label(t,ys[0][0]+12,(ys[1][1]+ys[2][1])/2+9,'#9a5b08')
 if(i===3)label(t,ys[0][0]+15,ys[1][1]-17,'#9a5b08')
}
function cuts(){
 let k=state.trial,to=n=>Number(n).toFixed(1),d=metrics[k].values,s=metrics.S2.values
 let texts=['肩关节正面截面，横向 135 mm 处的竖向距离由 '+to(s[0])+' 变为 '+to(d[0])+' mm。','高 1260 mm，距中线 35 mm。白裙至蓝衣 '+to(d[2])+' mm，白裙至皮肤 '+to(d[1])+' mm。','正面投影放大，观察旧接缝形成的转角是否顺滑。','高 1340 mm，距中线 40 mm。后片至皮肤由 '+to(s[3])+' 变为 '+to(d[3])+' mm。']
 $('stage').innerHTML='<div class="matrix">'+desc.map((x,i)=>'<div class="section"><h3>'+x+'</h3><canvas></canvas><p>'+texts[i]+'</p></div>').join('')+'</div>'
 $('stage').querySelectorAll('canvas').forEach((c,i)=>chart(c,k,i,true))
}
function table(){let rows=['翻领至肩顶 · 竖向','皮肤至白裙 · 胸前','白裙至蓝衣 · 胸前','皮肤至白裙 · 后肩','背中相对两侧 · 高差']
 $('nums').innerHTML='<table><tr><th>静置测点 · mm</th>'+keys.map(k=>'<td><b>'+tags[k]+'</b></td>').join('')+'</tr>'+rows.map((s,i)=>'<tr><th>'+s+'</th>'+keys.map(k=>'<td>'+metrics[k].values[i].toFixed(1)+'</td>').join('')+'</tr>').join('')+'</table>'}
async function render(){
 let e=++epoch;ui();let v=state.detail?state.l:state.a
 $('status').textContent='载入中'
 try{
 if(state.mode==='cut'){cuts()}
 else if(state.mode==='gallery')await gallery(e)
 else if(state.mode==='swipe')await slider(e,v)
 else await cards(e,v)
 if(e!==epoch)return
 $('info').textContent=state.mode==='gallery'?'八向总览　/　← → 切换版本　/　点击图像放大':state.mode==='cut'?'每格独立等比绘制 · 虚线为 V52.1-S2，实线为 '+state.trial:'当前视角　'+views[v]+'　 /　 ← → 切换　'+(state.mode==='swipe'?'拖动分界线比较':'点击图像放大')
 $('status').textContent='';$('stage').dataset.ready=e
 }catch(err){$('status').textContent=err.message;$('status').className='bad';throw err}}
document.addEventListener('keydown',ev=>{if($('zoom').open||/INPUT|SELECT/.test(ev.target.tagName))return;if(ev.key==='ArrowLeft')turn(-1);if(ev.key==='ArrowRight')turn(1)})
table();/*START*/render()

