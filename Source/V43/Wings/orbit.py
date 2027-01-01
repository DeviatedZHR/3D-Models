"""Bundle Site and collect Edge output from six bounded chunks."""
from pathlib import Path
import sys,html,json,base64,hashlib
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home.parent/'Work'))
import bundle
job=sys.argv[1] if len(sys.argv)>1 else None
(home/'Scratch').mkdir(exist_ok=True)
if not job:
 bundle.p=home
 bundle.qa('Scratch/orbit',(home/'orbit.js').read_text('utf8'))
 print('generated Scratch/orbit.html')
elif job=='merge':
 d=home/'Scratch/wing43orbit'
 batches=[json.loads((d/('wing43part%d.json'%n)).read_text()) for n in range(6)]
 raw=dict(batches[0])
 for key in ['frames','orderTests']:raw[key]=sum((b[key] for b in batches),[])
 assert len(set(b['page_sha256'] for b in batches))==1
 assert [a[0] for a in raw['frames']]==list(range(288))
 raw['uniqueFrames']=len({hashlib.sha256(f.read_bytes()).digest() for f in d.glob('frame*.jpg')})
 assert raw['uniqueFrames']==288
 (home/'Orbit.json').write_text(json.dumps(raw,indent=2),'utf8')
 print('merged',raw['uniqueFrames'])
else:
 s=(home.parent/'Work/Scratch'/(job+'.out')).read_text('utf8',errors='ignore')
 if '<body>RESULT' not in s:raise ValueError(s[-1200:])
 raw=json.loads(html.unescape(s.split('RESULT',1)[1].split('ENDRESULT')[0]))
 shots=raw.pop('shots')
 d=home/'Scratch'/('wing43orbit' if job.startswith('wing43part') else job);d.mkdir(exist_ok=True)
 unique=set()
 for k,v in shots.items():
  jpeg=base64.b64decode(v.split(',')[1])
  unique.add(hashlib.sha256(jpeg).digest())
  (d/(k+'.jpg')).write_bytes(jpeg)
 assert len(unique)==len(shots) and len(shots) in [48,7]
 raw['uniqueFrames']=len(unique)
 raw['page_sha256']=hashlib.sha256((home/'Scratch/orbit.html').read_bytes()).hexdigest()
 print(raw['uniqueFrames'],raw['device'],raw['stats']['calls'])
 (d/(job+'.json')).write_text(json.dumps(raw,indent=2),'utf8')
