"""Open a test copy of the V42 HTML, pointing at V42 site bundles directly; draw the fixed camera samples in WebGL2."""
import os,sys,subprocess,tempfile,json,base64,hashlib,html,re,time
from pathlib import Path
p=Path(__file__).resolve().parent
site=p.parents[1]/'V42/Site'
views=p.parent/'Work/views43.json'
target=p.parent/'Review/B';target.mkdir(parents=True,exist_ok=True)
plan=json.loads(views.read_text('utf-8-sig'))
edge=Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
receipt={'input':{n:sha(site/n)for n in ['index.html','start.js','offline/boot.js','offline/core.js']},'views_sha':sha(views),'frames':{}}
with tempfile.TemporaryDirectory(dir=p,prefix='edge43_',ignore_cleanup_errors=True)as folder:
 root=Path(folder)
 src=(site/'index.html').read_text('utf8')
 probe="""
<script>
 const timeout=setInterval(()=>{let m=performance.now(),acc=0;for(let i=0;i<66000;i++)acc+=Math.sin(i+m);window.__waiting=acc},1);
 function finish(answer){
   clearInterval(timeout);document.documentElement.innerHTML='<body><pre id="shot43"></pre></body>'
   document.querySelector('#shot43').textContent=JSON.stringify(answer)
 }
 window.addEventListener('keystoneready',()=>{
   try{
     const app=window.character,k=app.k,canvas=app.canvas;
     const result={frames:{},version:navigator.userAgent,quality:k.look.quality};
     for(const v of __VIEWS__){
       k.size(v.w,v.h);k.settings.light=v.light;
       const m=k.motion.raw(v.frame);
       k.render({x:0,y:0,...v},m)
       if(k.gl.getError()) throw Error('WebGL: '+v.id)
       result.frames[v.id]=canvas.toDataURL('image/png').split(',')[1]
     }
     result.stats=app.stats();app.dispose();finish(result)
   }catch(e){finish({error:String(e.stack||e)})}
 })
</script>""".replace('__VIEWS__',json.dumps(plan))
 test=root/'B.html'
 test.write_text(src.replace('<head>',f'<head><base href="{site.as_uri()}/">').replace('</body>',probe+'</body>'),'utf8')
 stdout=root/'shot.txt'
 args=['--headless=new','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-extensions','--use-angle=d3d11','--dump-dom','--virtual-time-budget=85000','--user-data-dir='+str(root/'data'),test.as_uri()+'?probe=1']
 ps="$process=Start-Process -FilePath '"+str(edge)+"' -ArgumentList @('"+"','".join(args)+"') -WindowStyle Hidden -PassThru -RedirectStandardOutput '"+str(stdout)+"' -RedirectStandardError '"+str(root/'stderr.log')+"'; if(-not $process.WaitForExit(105000)){exit 1};Start-Sleep -Milliseconds 450"
 out=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',ps],check=True,timeout=130)
 text=stdout.read_text('utf-8',errors='ignore')
 m=re.search('<pre id="shot43">(.*?)</pre>',text,re.S)
 if not m: raise ValueError(str(len(text))+' '+text[-460:]+' '+(root/'stderr.log').read_text(errors='ignore')[-340:])
 result=json.loads(html.unescape(m[1]))
 if 'error'in result:raise RuntimeError(result['error'])
 frames=result.pop('frames');assert result['quality']=='normal' and len(frames)==len(plan)
 receipt.update(result)
 for v in plan:
  k=v['id'];data=base64.b64decode(frames[k],validate=True);assert data.startswith(b'\x89PNG')
  f=target/(k+'.png');f.write_bytes(data)
  receipt['frames'][k]={**v,'png_sha':sha(f)}
 (p/'B_receipt.json').write_text(json.dumps(receipt,indent=1,ensure_ascii=False),'utf8')
 print(len(plan),result['stats']['device'],result['stats']['calls'],result['stats']['triangles'])
