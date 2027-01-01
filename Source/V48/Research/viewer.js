const $=s=>document.querySelector(s), stats=out.stats, S=stats.new, N=v=>v.toLocaleString('en-US')
function put(id,val){$('#'+id).textContent=val}
function tabs(id,cb){let buttons=[...document.querySelectorAll('#'+id+' button')]
 function choose(i){buttons.forEach((b,j)=>{b.classList.toggle('on',i===j);b.setAttribute('aria-pressed',i===j)});cb(i)}
 buttons.forEach((b,i)=>b.onclick=()=>choose(i));return choose}
function row(parts,hl=false){return '<tr'+(hl?' class=highlight':'')+'>'+parts.map(x=>'<td>'+x+'</td>').join('')+'</tr>'}
put('vertices',N(S.vertices));put('quads',N(S.quad));put('islands',S.components);put('borders',S.boundary)
const labels={'559':'0559　肩颈','844':'0844　右手与前臂','848':'0848　左手与前臂','849':'0849　双腿','850':'0850　安全裤','971':'0971　旧内衬','new':'V47　完整身体','newshorts':'V47　安全裤'}
$('#inventory').innerHTML=Object.entries(labels).map(([k,title])=>{const s=stats[k];return row([title,N(s.vertices),N(s.triangles),s.components,s.rims.join(' / ')||'无',s.height_mm.map(v=>v.toFixed(2)).join(' – '),s.opposing_fault],k.startsWith('new'))}).join('')
function raw(s,C=Uint16Array){const x=atob(s),a=new Uint8Array(x.length);for(let i=0;i<a.length;i++)a[i]=x.charCodeAt(i);return new C(a.buffer)}
const views=[],zones=[
 [0,0,756,1610,'关闭旧内衬、袜靴和安全裤，可直接看到 V46 皮肤在胸下、上臂和小腿处中断。右侧的双手、足踝、肩腋、腹部和两条腿使用同一个身体网格。'],
 [132,12,1306,305,'顶部封闭仅发生在颈根与足底。V47 肩头采用 32 边环口，将锁骨、胸廓和上臂的权重分布在连续曲面上。'],
 [349,27,1050,157,'勾选旧内衬，检查左前臂 35 边接口。静置边界到内衬面相距 1.34–3.97 mm。V47 以共边过渡连接原手与新前臂。'],
 [0,-5,900,444,'V46 双腿上端的 86 边开口与内衬搭接。V47 腰部 64 段，中央由 8 段共用边跨接，分流到两条 40 段大腿环。'],
 [0,-14,553,380,'V47 膝区缩短环间距。打开袜靴可检查 V46 皮肤下界与靴筒上口的相对位置。'],
 [74,0,118,274,'旧版在此处主要依靠袜靴给出轮廓。V47 补建连续脚踝与简化足部，按角色鞋内高度设置足底，非赤足地面校准。']]
let zoneIndex=0,yaw=0,pitch=0,zoom=1
function draw(){
 const [x,y,z,h,desc]=zones[zoneIndex];put('zoneText',desc)
 put('legacyLabel',$('#lining').checked?'显示 V46 旧内衬':'仅原皮肤及选中层')
 for(let v of views){
  const {pane,renderer,camera,scene}=v;let w=pane.clientWidth,b=pane.clientHeight;if(!b||!w)continue
  if(v.w!==w||v.b!==b){renderer.setSize(w,b,false);v.w=w;v.b=b}
  let scale=h/2/zoom*Math.max(1,(zoneIndex===0?.66:1)*b/w)
  Object.assign(camera,{left:-scale*w/b,right:scale*w/b,top:scale,bottom:-scale})
  camera.position.set(x+2100*Math.sin(yaw)*Math.cos(pitch),y-2100*Math.cos(yaw)*Math.cos(pitch),z+2100*Math.sin(pitch));camera.up.set(0,0,1);camera.lookAt(x,y,z);camera.updateProjectionMatrix()
  for(let o of v.parts){
   let show=o.layer===''||$('#'+o.layer).checked
   o.base.visible=show;o.line.visible=show&&$('#wire').checked
   if(o.border)o.border.visible=show&&$('#rim').checked
  }
  renderer.render(scene,camera)
 }
}
function makeViewer(pane,ids){
 const canvas=pane.querySelector('canvas'),renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true})
 renderer.setPixelRatio(Math.min(2,devicePixelRatio))
 const scene=new THREE.Scene(),camera=new THREE.OrthographicCamera(-1,1,1,-1,5,6000),parts=[]
 const hemi=new THREE.HemisphereLight(0xffffff,0xe9f2fa,1.66),light=new THREE.DirectionalLight(0xfffefd,1.82)
 hemi.position.set(0,0,2);light.position.set(-.8,-1,1.5);scene.add(hemi,light)
 for(let k of ids){
  let m=M[k],p=raw(m.p,Float32Array);for(let i=0;i<p.length;i++)p[i]*=1000
  let geo=new THREE.BufferGeometry(),attr=new THREE.BufferAttribute(p,3)
  geo.setAttribute('position',attr);geo.setIndex(new THREE.BufferAttribute(raw(m.f),1));geo.computeVertexNormals()
  function lines(s,c,a,bool){
   const g=new THREE.BufferGeometry();g.setAttribute('position',attr);g.setIndex(new THREE.BufferAttribute(raw(s),1))
   const item=new THREE.LineSegments(g,new THREE.LineBasicMaterial({color:c,opacity:a,transparent:true,depthTest:bool,depthWrite:false}))
   if(!bool)item.renderOrder=10;scene.add(item);return item
  }
  let layer=k==='971'?'lining':k==='850'||k==='newshorts'?'shorts':(+k>=959?'shoes':'')
  let tone=layer==='lining'?0xa290cf:layer==='shorts'?0x557aa2:layer==='shoes'?0x7797bb:k==='new'?0x8cd1c0:0xb8d0e1
  let base=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:tone,side:THREE.DoubleSide,roughness:.98,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:1}));scene.add(base)
  parts.push({base,line:lines(m.e,k==='new'?0x06443e:0x132f48,k==='new'?.63:.45,true),border:m.b?lines(m.b,0xff4b0b,1,false):null,layer})
 }
 views.push({pane,renderer,camera,scene,parts})
 let drag=null
 canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,pitch];canvas.setPointerCapture(e.pointerId)}
 canvas.onpointermove=e=>{if(!drag)return;yaw=drag[2]-(e.clientX-drag[0])*.011;pitch=Math.min(1.48,Math.max(-1.48,drag[3]+(e.clientY-drag[1])*.009));draw()}
 canvas.onlostpointercapture=canvas.onpointerup=()=>{drag=null}
 canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=Math.max(.55,Math.min(7,zoom*Math.exp(-e.deltaY*.0013)));draw()},{passive:false})
 canvas.ondblclick=()=>reset()
}
function reset(){yaw=zoneIndex===5?1.25:0;pitch=0;zoom=1;draw()}
tabs('zone',i=>{zoneIndex=i;reset()})
$('#reset').onclick=()=>{yaw=pitch=0;zoom=1;draw()}
for(let input of document.querySelectorAll('#bodyview input'))input.onchange=draw
const cards=stats.reference
function diagram(a){
 const ends=a.part==='腰腿'?[[130,15],[63,140],[197,140]]:[[130,140],[130,15],[43,78],[217,78]]
 return '<svg viewBox="0 0 260 158"><g stroke="#79a5b2" stroke-width="2" fill="none">'+ends.map(([x,y])=>'<path d="M130,78 L'+x+','+y+'"/>').join('')+'</g><g fill="#eef6f9" stroke="#456a83">'+ends.map(([x,y])=>'<ellipse cx="'+x+'" cy="'+y+'" rx="24" ry="13"/>').join('')+'</g><g fill="#214865" font-size="13" text-anchor="middle">'+ends.map(([x,y],i)=>'<text x="'+x+'" y="'+(y+4)+'">'+(a.n===2820?[20,32,32]:a.rim)[i]+' 边</text>').join('')+'</g><rect x="82" y="57" width="96" height="43" rx="8" fill="#205c69"/><text x="130" y="83" font-size="14" text-anchor="middle" fill="white">1 个分量</text></svg>'
}
$('#referenceCards').innerHTML=cards.map(a=>'<article class=refcard><h3>'+a.label+'　'+a.part+'</h3><code>'+a.name+'</code>'+diagram(a)+'<p class=num>'+N(a.n)+' <span class=small>三角面</span></p><div class=mini>'+a.pieces.length+' 片原始索引片合为 1 个位置连通分量。开放边界 '+a.rim.length+' 组。</div></article>').join('')
$('#refTable').innerHTML=cards.map(a=>row([a.label+' '+a.part,a.pieces.join(' + '),N(a.rawVertices)+' → '+N(a.vertices),a.pairs,a.diff,a.multi+' / '+a.vertices])).join('')
const names=['Knee_1.L','Thigh_1.L','Foot.L','UpperArm_1.L','Forearm_1.L','Wrist.L'],txt=[
 ['膝关节','女管理员和佩丽卡局部同时使用大腿末段、小腿首段和两类膝辅助组。V47 的既有接口在此处主要混合大腿末段与小腿首段。图中只比较绑定权重。',[/Thigh/,/Knee_/ ,/corrective/],['大腿','小腿','关节辅助']],
 ['髋关节','髋附近逐步改变躯干与大腿的影响量。中线以外也可能分到少量对侧权重，需结合单腿抬高检查。',[/Spine|RibCage/,/Thigh_\d.L/,/Thigh_\d.R/],['躯干','同侧大腿','对侧大腿']],
 ['踝关节','参考件从小腿向足、趾过渡。V47 以鞋内简化足对齐现有足部骨。',[/Knee/,/Foot/,/Toes/],['小腿','足','趾']],
 ['肩关节','肩带附近同时出现胸廓、锁骨和上臂的影响。跨关节的多带混合能分配形变，不能自动保证抬臂不发生自交。',[/Chest|RibCage|Neck|Breast/,/Shoulder/,/UpperArm/],['胸颈','肩带','上臂']],
 ['肘关节','佩丽卡肘部存在专门的屈伸辅助组。V47 保留 156 骨映射，重新布置上臂与前臂的过渡。',[/UpperArm/,/Forearm/,/corrective/],['上臂','前臂','关节辅助']],
 ['腕关节','佩丽卡的胸肩手臂片到腕部附近结束。V47 的手掌与前臂已共边，仍需检查扭腕时的轮廓。',[/Forearm/,/Wrist/,/Finger/],['前臂','腕','指']]]
const colors=['#4f74b5','#289c90','#de8a42','#c5d0db']
function shortName(k){return k.replace('DEF-','').replace('corrective_','额外 ').replace('.L',' 左').replace('.R',' 右')}
function joint(i){
 const d=stats.profile[names[i]], [name,info,types,titles]=txt[i]
 put('jointTitle',name+'的平均蒙皮权重');put('jointText',info)
 $('#palette').innerHTML=[...titles,'其他'].map((t,j)=>'<span><i class=swatch style="background:'+colors[j]+'"></i>'+t+'</span>').join('')
 $('#weightGrid').innerHTML=['女管理员','佩丽卡','V47'].filter(k=>d[k]).map(k=>'<article class=chart><h3>'+(k==='V47'?'基石少女 V47':k)+'</h3>'+Array.from({length:10},(_,j)=>{
  const a=-90+20*j,b=d[k].find(x=>x.offset_mm===a),t=[0,0,0,0]
  let title='该带无顶点'
  if(b){title=Object.entries(b.mean).map(([g,w])=>shortName(g)+' '+(100*w).toFixed(1)+'%').join(' / ')
   for(let [g,w] of Object.entries(b.mean)){let u=/corrective/.test(g)?2:types.findIndex(q=>q.test(g));t[u<0?3:u]+=w}}
  return '<div class="band '+(Math.abs(a)===10?'hot':'')+'" title="'+title+'"><span>'+(a>0?'+':'')+a+'</span><div class=block>'+t.map((w,j)=>'<div style="width:'+100*w+'%;background:'+colors[j]+'"></div>').join('')+'</div><span>'+(b?b.n:'—')+'</span></div>'
 }).join('')+'</article>').join('')
 const rings=S.rings[i<3?'leg0':'arm0'], start=[16,0,22,0,10,20][i],end=[26,6,27,6,20,25][i]
 $('#ringData').innerHTML='<table><thead><tr><th>环序</th><th>平均高度 mm</th><th>周长 mm</th><th>各骨平均权重，列出超过 1% 的组</th></tr></thead><tbody>'+rings.slice(start,end).map((r,j)=>row([start+j+1,r.z_mm.toFixed(1),r.perimeter_mm.toFixed(1),Object.entries(r.mean).filter(([k,v])=>v>.01).map(([k,v])=>shortName(k)+' '+(v*100).toFixed(1)+'%').join('　')])).join('')+'</tbody></table>'
}
tabs('joint',joint)(0)
const points=out.frames,px=i=>45+i*8.25,py=y=>203-.184*y,scaleY=1000
let html='<svg viewBox="0 0 1100 236"><g fill="#536f7f" font-size="12">'
for(let k=0;k<=scaleY;k+=250)html+='<path d="M45 '+py(k)+'H1068" stroke="#dce7ea"/><text x="37" y="'+(py(k)+5)+'" text-anchor="end">'+k+'</text>'
for(let i of [0,15,31,47,63,79,95,111,124])html+='<text x="'+px(i)+'" y="224" text-anchor="middle">F'+String(i+1).padStart(3,'0')+'</text>'
html+='</g>'
for(let [key,c] of [['p','#dd7047'],['b','#3367b4']])html+='<polyline points="'+points.map((o,i)=>px(i)+','+py(o[key])).join(' ')+'" stroke="'+c+'" stroke-width="2.4" fill="none"/>'
$('#oldPlot').innerHTML=html+'<path id=cursor stroke="#174763" stroke-dasharray="5 4" stroke-width="1.5"/><circle id=pt1 r="4.5" fill="#dd7047"/><circle id=pt2 r="4.5" fill="#3367b4"/></svg>'
const keyframes=[5,16,64,87,106,107,117,125]
function frame(i){
 i=Math.min(125,Math.max(i,1));let d=points[i-1],x=px(i-1);put('counter','F'+String(i).padStart(3,'0')+' / 125')
 $('#frame').value=i
 $('#cursor').setAttribute('d','M'+x+' 15 V203')
 for(let [e,k] of [['pt1','p'],['pt2','b']]){$('#'+e).setAttribute('cx',x);$('#'+e).setAttribute('cy',py(d[k]))}
 document.querySelectorAll('#shots button').forEach((b,j)=>b.classList.toggle('on',keyframes[j]===i))
 $('#oldFacts').innerHTML=[['内衬自交对',d.p],['内衬与安全裤相交对',d.b],['向外射线超 1 mm',d.a+' / 1,755'],['其中超过 5 mm',d.d]].map(([k,n])=>'<span>'+k+'<b>'+n+'</b></span>').join('')
}
$('#shots').innerHTML=keyframes.map(i=>'<button>F'+String(i).padStart(3,'0')+'</button>').join('')
tabs('shots',i=>frame(keyframes[i]))(3)
$('#frame').oninput=e=>frame(+e.target.value)
$('#oldPlot svg').onclick=e=>{let r=e.currentTarget.getBoundingClientRect();frame(1+Math.round(((e.clientX-r.left)/r.width*1100-45)/8.25))}
$('#gaps').innerHTML=['844','848'].map(k=>row(['0'+k+' → 0971',...out.old.arms[k].edge_mm.map(x=>x.toFixed(3)+' mm'),'开口顶点到最近三角面'])).join('')
let navigate=tabs('nav',i=>{document.querySelectorAll('.page').forEach((p,j)=>p.hidden=i!==j);if(i===0)draw()})
try{
 const panes=document.querySelectorAll('.world');makeViewer(panes[0],['559','844','848','849','971','850','959','960','961','962','963','964'])
 makeViewer(panes[1],['new','newshorts','959','960','961','962','963','964'])
 addEventListener('resize',draw);draw()
}catch(e){put('zoneText','当前浏览器未能启用 WebGL 2。参考结构、蒙皮统计与断面读数仍可使用。');console.error(e)}
const initial=Number(new URLSearchParams(location.search).get('tab'));if(initial>0&&initial<4)navigate(initial)
document.documentElement.dataset.ready='yes'

