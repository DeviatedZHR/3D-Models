"""Build V46 cross-test streams with the very same solver as the original motion set."""
import build,sys,numpy as np,json,time,shutil
p=build.root/'Check'
build.out=p/'lab'
build.out.mkdir(parents=True,exist_ok=True)
build.read=lambda id:np.fromfile(p/(id+'.bin'),'<f4').reshape(-1,156,7)
orig={r['id']for r in json.loads((build.root/'Motion/clips.json').read_bytes())}
for c in json.loads((p/'clips.json').read_bytes()):
 tag=c['id']
 if len(sys.argv)>1 and tag not in sys.argv:continue
 if tag in orig:
  assert (p/(tag+'.bin')).read_bytes()==(build.root/'Motion'/(tag+'.bin')).read_bytes()
  for u in ['pose','caps','collision']:
   n=tag+'-'+u+'.gz';shutil.copyfile(build.root/'Site/assets/lab'/n,build.out/n)
 else:build.bake(c)
