"""Replay only unreported timestamp ranges in a separate Edge pass, keeping the first pass intact."""
from pathlib import Path
import sys,json,time,subprocess,html,threading
p=Path(__file__).resolve().parent
out={}
for job in ['Audit48','Legacy48']:
 first=json.loads((p/('Play'+job+'.json')).read_bytes())
 n=json.loads((p/(job+'.json')).read_bytes())['count']
 gap=[]
 for a in first:
  missing=sorted(set(range(n))-set(a['frames']))
  ranges=[]
  for i in missing:
   if not ranges or ranges[-1][1]+13<i:ranges.append([i,i])
   else:ranges[-1][1]=i
  if ranges:gap.append([a['rate'],ranges,missing])
 if not gap:continue
 src=(p/'play48.py').read_text('utf8')
 env={'__file__':str(p/'play48.py')}
 sys.argv=['play48.py',job]
 exec(src.split("key='Play'+job")[0],env)
 page=env['page'].split('async function play(rate)')[0]+"""
const gaps=__GAPS__
async function replay(){
 const v=document.createElement('video')
 v.style='width:880px';v.muted=true;v.playsInline=true
 document.body.append(v)
 const ready=new Promise(resolve=>v.onloadedmetadata=resolve)
 v.src='/file.mp4?rate=1'
 await ready
 const results=[]
 for(const [rate,ranges,missing] of gaps){
  const r={rate,missing,present:[]}
  v.playbackRate=rate
  for(const [lo,hi] of ranges){
   const seek=new Promise(resolve=>v.onseeked=resolve)
   v.currentTime=Math.max(0,(lo-7)/24);await seek
   const target=Math.min(v.duration-.01,(hi+6)/24)
   let q
   const tick=(_,s)=>{r.present.push(Math.round(s.mediaTime*24));q=v.requestVideoFrameCallback(tick)}
   q=v.requestVideoFrameCallback(tick)
   await v.play()
   while(v.currentTime<target&&!v.ended)await new Promise(resolve=>setTimeout(resolve,8))
   await new Promise(resolve=>setTimeout(resolve,65))
   v.pause();v.cancelVideoFrameCallback(q)
  }
  r.unreported=missing.filter(i=>!r.present.includes(i));results.push(r)
 }
 return results
}
replay().then(r=>document.body.textContent='RESULT'+JSON.stringify(r)+'ENDRESULT').catch(e=>document.body.textContent='FAIL '+e.stack).finally(()=>done=true)
</script>"""
 env['page']=page.replace('__GAPS__',json.dumps(gap))
 code=src[src.index("key='Play'+job"):src.index('for v in result:')].replace("key='Play'","key='Repeat'")
 exec(code,env)
 out[job]=env['result']
 for r in out[job]:print(job,r['rate'],len(r['missing']),'not reported',r['unreported'],flush=True)
(p/'Repeated48.json').write_text(json.dumps(out,indent=1),'utf8')

