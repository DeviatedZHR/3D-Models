import { Experiment,views,cam,names,levels,frameTag } from './render.js'
const $=s=>document.getElementById(s)
const menu=await (await fetch('/menu')).json()
const exp=new Experiment()
$('stage').appendChild(exp.screen)
for(const id of Object.keys(menu))$('clip').add(new Option(names[id]+'   /   '+id,id))
let current=0,view,busy=false,camera=0,active=null
const choose=(group,i)=>Array.from($(group).children).forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
const fps=24
const fixedCamera=()=>cam(exp.id==='rise'?18:-18,2.02,.81,0,4)
function draw(){
  if(!view||busy)return
  const d=Math.min(1.25,window.devicePixelRatio||1), s=$('stage')
  const W=Math.max(2,Math.round(s.clientWidth*d)),H=Math.max(2,Math.round(s.clientHeight*d))
  exp.draw(current,{...view,span:Math.max(view.span,.53*view.span*H/W)},W,H)
  $('readout').textContent=frameTag(exp.frame)
  $('label').textContent=exp.labels[current]+'  '+levels[current]+'    ·    '+frameTag(exp.frame)
  $('angle').textContent=Math.round(180*view.yaw/Math.PI)+'°'
  $('yaw').value=Math.round(180*view.yaw/Math.PI)
  choose('levels',current);choose('cameras',camera)
}
function seek(i){
  if(busy||!exp.frames)return
  $('frame').value=i
  const next=exp.frames[+$('frame').value]
  exp.seek(next);draw()
}
function buttons(group,labels,fn){
  $(group).replaceChildren()
  labels.forEach((txt,i)=>{const b=document.createElement('button');b.textContent=txt
    b.onclick=()=>{if(!busy){pause();fn(i);draw()}};$(group).appendChild(b)})
}
async function load(){
  pause()
  busy=true;$('clip').disabled=true;$('status').textContent='加载中…'
  try{
    const id=$('clip').value
    await exp.load(id)
    const f=exp.frames
    $('frame').max=f.length-1
    camera=0;view=fixedCamera()
    current=Math.min(current,exp.labels.length-1)
    buttons('levels',exp.labels.map((s,i)=>s+'  '+levels[i]),i=>current=i)
    busy=false
    seek(0)
    $('metrics').textContent='24 帧/秒　·　原速'
    $('status').textContent=frameTag(f[0])+' – '+frameTag(f[f.length-1])+'  ·  '+f.length+' 帧'
  }catch(e){$('status').textContent=String(e);console.error(e)}
  finally{$('clip').disabled=false}
}
function pause(){
  if(!active)return
  cancelAnimationFrame(active.raf);active.resolve(null);active=null
  $('play').textContent='播放'
}
// During an instrumented pass, inspect the fully clothed framebuffer after each draw.
// The viewport and camera are stationary while each clip advances. No images are stored.
function pixels(){
  const c=document.createElement('canvas')
  c.width=192;c.height=Math.round(c.width*exp.screen.height/exp.screen.width)
  const g=c.getContext('2d',{willReadFrequently:true})
  let prev=null
  return ()=>{
    g.fillStyle='#344c63';g.fillRect(0,0,c.width,c.height)
    g.drawImage(exp.screen,0,0,c.width,c.height)
    const cur=g.getImageData(0,0,c.width,c.height).data
    let n=0,sum=0
    if(prev)for(let j=0;j<cur.length;j+=4){
       const d=Math.abs(cur[j]-prev[j])+Math.abs(cur[j+1]-prev[j+1])+Math.abs(cur[j+2]-prev[j+2])
       sum+=d;if(d>=72)n++
    }
    const first=!prev
    prev=cur
    return first?{}:{rgb_mean_abs:sum*4/(3*cur.length),pct_delta_ge24:100*n*4/cur.length}
  }
}
function summarize(rows){
  const intervals=rows.slice(1).map((r,i)=>r.t_ms-rows[i].t_ms)
  const steps=rows.slice(1).filter((r,i)=>r.frame===rows[i].frame+1)
  const peak=steps.length?steps.reduce((a,b)=>a.rgb_mean_abs>b.rgb_mean_abs?a:b):null
  const p95=a=>a.slice().sort((x,y)=>x-y)[Math.ceil(.95*a.length)-1]
  return {adjacent_pairs:steps.length,peak_RGB_step_frame:peak?.frame,peak_RGB_MAE:peak?.rgb_mean_abs,
     peak_pct_delta_ge24:peak?.pct_delta_ge24,adjacent_p95_RGB_MAE:p95(steps.map(r=>r.rgb_mean_abs)),
     max_dispatch_interval_ms:Math.max(...intervals),p95_dispatch_interval_ms:p95(intervals),p95_draw_and_read_ms:p95(rows.map(r=>r.draw_ms))}
}
function play(probe=false){
  if(busy||!exp.frames)return
  if(active){pause();return}
  const n=exp.frames.length
  const first=exp.ix>=n-1?0:exp.ix
  const sample=probe?pixels():null
  const length=n-first,label=exp.labels[current]
  const rows=[]
  const ms=1000/fps
  $('play').textContent='暂停'
  $('metrics').textContent='原速播放中　·　24 帧/秒'
  return new Promise((resolve,reject)=>{
    const state=active={resolve,raf:null}
    let start=null,shown=first-1
    function tick(){
      if(active!==state)return
      try{
        const now=performance.now()
        if(start===null)start=now
        const elapsed=now-start
        const ix=Math.min(n-1,first+Math.floor(elapsed/ms))
        if(ix>shown){
          seek(ix)
          const vis=sample?sample():{}
          rows.push({frame:exp.frame,t_ms:elapsed,draw_ms:performance.now()-now,skip:ix-shown-1,...vis})
          shown=ix
        }
        if(elapsed>=length*ms){
          const total=performance.now()-start
          const skipped=length-rows.length
          $('play').textContent='重播'
          $('metrics').textContent=(total/1000).toFixed(3)+' 秒　·　显示 '+rows.length+' / '+length+' 帧　·　跳过 '+skipped+' 帧'
          active=null
          const summary={label,total:length,shown:rows.length,skipped,
            missing:exp.frames.slice(first).filter(f=>!rows.some(x=>x.frame===f)),
            nominal_ms:length*ms,actual_ms:total,shown_per_s:1000*rows.length/total,
            ...(probe?summarize(rows):{})}
          resolve({summary,rows})
          return
        }
        state.raf=requestAnimationFrame(tick)
      }catch(e){active=null;$('play').textContent='播放';$('metrics').textContent=String(e);reject(e)}
    }
    state.raf=requestAnimationFrame(tick)
  })
}
buttons('cameras',['全身','双手','单手近景'],i=>{camera=i;view=i?views(exp.id,exp.frame)[i]:fixedCamera()})
$('clip').onchange=load
$('frame').oninput=e=>{pause();seek(+e.target.value)}
$('prev').onclick=()=>{pause();seek(+$('frame').value-1)}
$('next').onclick=()=>{pause();seek(+$('frame').value+1)}
$('play').onclick=()=>play()
$('yaw').oninput=e=>{if(view){view.yaw=e.target.value*Math.PI/180;draw()}}
window.onkeydown=e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||busy)return
 if(['0','1','2'].includes(e.key)&&+e.key<exp.labels.length){pause();current=+e.key;draw()}
 if(e.code==='Space'&&!e.repeat){e.preventDefault();play()}
 if(['ArrowLeft','ArrowRight'].includes(e.key)&&!['yaw','clip'].includes(e.target.id)){e.preventDefault();pause();seek(+$('frame').value+(e.key==='ArrowLeft'?-1:1))}
}
let drag=null
exp.screen.onpointerdown=e=>{drag=e.clientX;exp.screen.setPointerCapture(e.pointerId)}
exp.screen.onpointerup=exp.screen.onpointercancel=()=>drag=null
exp.screen.onpointermove=e=>{
 if(drag==null||!view)return
 view.yaw+=.012*(e.clientX-drag);drag=e.clientX
 view.yaw=Math.atan2(Math.sin(view.yaw),Math.cos(view.yaw));draw()
}
exp.screen.onwheel=e=>{if(!view)return;e.preventDefault();view.span=Math.min(3,Math.max(.15,view.span*Math.exp(e.deltaY*.001)));draw()}
new ResizeObserver(draw).observe($('stage'))
await load()
function completeVisualScan(rec){
  const end=exp.ix,seen=new Map()
  for(const row of rec.rows)if(row.skip===0&&row.frame>1)seen.set(row.frame,row)
  // Only recover the affected pairs outside the clock. On-time coverage is never altered.
  const sample=pixels(),supplement=[]
  let last=null
  for(let f=2;f<=exp.frames.length;f++){
    if(seen.has(f))continue
    if(last!==f-1){seek(f-2);sample()}
    seek(f-1);last=f
    const row={frame:f,...sample()}
    supplement.push(row);seen.set(f,row)
  }
  if(end!==exp.ix)seek(end)
  const pairs=Array.from(seen.values()).sort((a,b)=>a.rgb_mean_abs-b.rgb_mean_abs)
  return {supplement,verified_pairs:pairs.length,peak_frame:pairs.at(-1).frame,peak_MAE:pairs.at(-1).rgb_mean_abs,
          p95_MAE:pairs[Math.ceil(.95*pairs.length)-1].rgb_mean_abs}
}
window.livePlayer={exp,play,view:()=>view,completeVisualScan}
