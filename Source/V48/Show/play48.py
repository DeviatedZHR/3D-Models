"""Reopen decoded full-clothing captures in Edge. Independent presentation counters for normal and half speed."""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from pathlib import Path
import threading,time,subprocess,sys,html,json,re
p=Path(__file__).resolve().parent
job=sys.argv[1]
assert job in ['Audit48','Legacy48','Seat48']
src=p/('基石少女-V48-'+dict(Seat48='坐起同帧',Raw48='基础蒙皮与自动',Low48='前后低机位',Wrist48='腕部试验与主线',Proof48='新录制独立验证',Extra48='袖身与肩部复查',Audit48='全部验证轨道四向',Legacy48='历史673帧四向')[job]+'.mp4')
meta=json.loads((p/(job+'.json')).read_bytes())
n=meta['count']
page="""<!doctype html><meta charset="utf-8"><body><script>
let done=false,start=performance.now()
function keep(){const s=document.createElement('script');s.src='/hold.js';s.onload=()=>s.remove();document.head.append(s)}
keep()
async function play(rate){
 const v=document.createElement('video')
 v.style='width:550px';v.muted=true;v.autoplay=true;v.playsInline=true
 document.body.append(v)
 const frames=[],times=[]
 const wait=new Promise((yes,no)=>{v.onended=yes;v.onerror=()=>no(Error('media error '+v.error?.message))})
 const tick=(now,s)=>{frames.push(Math.round(s.mediaTime*24));times.push(Math.round(now*10)/10);v.requestVideoFrameCallback(tick)}
 v.requestVideoFrameCallback(tick)
 v.src='/file.mp4?rate='+rate
 v.playbackRate=rate
 const begin=performance.now()
 await v.play()
 await wait
 const elapsed=(performance.now()-begin)/1000
 const playback=v.getVideoPlaybackQuality()
 return {rate,elapsed,frames,times,duration:v.duration,decoded:playback.totalVideoFrames,dropped:playback.droppedVideoFrames}
}
Promise.all([play(1),play(.5)]).then(r=>document.body.textContent='RESULT'+JSON.stringify(r)+'ENDRESULT').catch(e=>document.body.textContent='FAIL '+e.stack).finally(()=>done=true)
</script>"""
class Server(BaseHTTPRequestHandler):
 protocol_version='HTTP/1.1'
 def reply(self,mime,data):
  self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def do_GET(self):
  if self.path=='/':return self.reply('text/html; charset=utf-8',page.encode())
  if self.path=='/hold.js':time.sleep(.06);return self.reply('text/javascript',b'if(!done&&performance.now()-start<380000)keep()')
  if not self.path.startswith('/file.mp4?rate='):return self.send_error(404)
  m=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers.get('Range',''))
  size=src.stat().st_size
  start=int(m[1])if m else 0
  end=min(size-1,int(m[2])) if m and m[2]else size-1
  self.send_response(206 if m else 200)
  self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes')
  if m:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
  remain=end-start+1
  self.send_header('Content-Length',str(remain));self.end_headers()
  try:
   with src.open('rb')as f:
    f.seek(start)
    while remain:
     chunk=f.read(min(262144,remain))
     if not chunk:break
     self.wfile.write(chunk);remain-=len(chunk)
  except (ConnectionResetError,ConnectionAbortedError,BrokenPipeError):self.close_connection=True
 def log_message(self,*args):pass
key='Play'+job
with ThreadingHTTPServer(('127.0.0.1',0),Server)as server:
 threading.Thread(target=server.serve_forever,daemon=True).start()
 subprocess.run(['pwsh','-NoProfile','-File',str(p/'edge.ps1'),'-page',f'http://127.0.0.1:{server.server_port}/','-job',key,'-maxSeconds','390','-flags','--window-size=1280,900 --autoplay-policy=no-user-gesture-required --disable-background-timer-throttling'],check=True)
 server.shutdown()
s=(p/'Scratch'/(key+'.out')).read_text('utf8')
if 'ENDRESULT' not in s:print(s[-600:]);raise SystemExit(2)
result=json.loads(html.unescape(s.split('>RESULT')[1].split('ENDRESULT')[0]))
for v in result:
 assert abs(v['duration']*24-n)<.11
 missing=sorted(set(range(n))-set(v['frames']))
 v['missing']=[(meta['frames'][i]['id'],meta['frames'][i]['frame'])for i in missing]
 print(job,v['rate'],v['elapsed'],v['decoded'],v['dropped'],'not observed',len(missing))
(p/(key+'.json')).write_text(json.dumps(result,ensure_ascii=False),'utf8')

