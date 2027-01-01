"""Every primary movement and every additional stress track runs through build.calc."""
import build, sys, shutil, json, pathlib, numpy as np
Q=build.root
def run(args):
 seen=set()
 for folder,dst in [('Motion','Site/assets/lab'),('Check','Check/lab'),('Research/moves','Research/moves/lab')]:
  for rec in json.loads((Q/folder/'clips.json').read_bytes()):
   key=rec['id']
   if key not in args and not ('--working'in args and rec['split']!='holdout47' and key!='pivot') and '--all'not in args:continue
   build.out=Q/dst;build.out.mkdir(parents=True,exist_ok=True)
   if key in seen:
    assert (Q/folder/(key+'.bin')).read_bytes()==(Q/'Motion'/(key+'.bin')).read_bytes()
    for part in ['pose','collision','caps']:
     fn=key+'-'+part+'.gz'
     shutil.copyfile(Q/'Site/assets/lab'/fn,build.out/fn)
   else:
    build.read=lambda key:np.fromfile(Q/folder/(key+'.bin'),'<f4').reshape(-1,156,7)
    build.bake(rec);seen.add(key)
if __name__=='__main__':run(sys.argv[1:])

