"""Run independent post-blind control validation. Rebuild exactly the locked shoulder and arm layers.
No writes into the frozen test directory. Garment shapes do not feed the skin-skin test."""
from pathlib import Path
import runpy,sys,json,bpy,numpy as np
root=Path(__file__).resolve().parent;held=root.parent/'held'
m=runpy.run_path(str(held/'measure.py'));frozen=held/'frozen396'
def module(n):return runpy.run_path(str(frozen/(n+'.py')))
def run(n):
 s=m['open_scene'](n);a,b=m['clips'][n]
 for key in ['shoulder','palm']:
  s.frame_set(a);bpy.context.view_layer.update()
  module(key+'/final')['apply'](s,a,b)
 result=runpy.run_path(str(root/'rescue.py'))['apply'](s,a,b)
 print(n,result,flush=True)
 (root/('follow_'+n+'.json')).write_text(json.dumps(result,indent=1),'utf8')
 if result['changes']:
  import subprocess,os
  x=root/(n+'_newx.npz');y=root/(n+'_newy.npz')
  module('collect')['sample'](s,a,b,x)
  host=os.environ.get('PALM_HOST_PYTHON','python')
  env={k:v for k,v in os.environ.items()if k not in ['PYTHONPATH','PYTHONHOME']}
  env.update(NUMBA_CACHE_DIR=str(root/'numba'),PYTHONDONTWRITEBYTECODE='1')
  subprocess.run([host,str(frozen/'final_cuff.py'),str(x),str(y)],check=True,cwd=root,env=env)
  if y.is_file() and (frozen/'apply.py').is_file():
   module('apply')['install'](s,y)
   audit=m['audit']
   import time
   audit.__globals__['zero']=time.monotonic()
   audit.__globals__['emit']=lambda tag,d:(root/(tag+'.json')).write_text(json.dumps(d,default=float,ensure_ascii=False),'utf8')
   audit(s,n,'followup')
for name in sys.argv[sys.argv.index('--')+1:]:run(name)

