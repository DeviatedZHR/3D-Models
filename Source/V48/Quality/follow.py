"""Queue the independent post-freeze replay as completed motion packs appear."""
import argparse,os,pathlib,subprocess,sys,time
P=pathlib.Path(__file__).resolve().parent;Q=P.parent
ap=argparse.ArgumentParser()
ap.add_argument('action',choices=['trace','check'])
ap.add_argument('clips',nargs='+')
ap.add_argument('--timeout',type=int,default=1200)
ap.add_argument('--workers',type=int,default=4)
args=ap.parse_args()
def ready(k):
 paths=[Q/'SolverOutput'/(k+'-'+name+'.gz')for name in ('pose','collision','caps')]
 paths.append(Q/'Anatomy/Delta'/(k+'.npz'))
 if k in ['seat','soft']:paths.append(Q/'Scratch'/('joint_'+k+'.npz'))
 return all(t.is_file()and t.stat().st_size>0 and time.time()-t.stat().st_mtime>.8 for t in paths)
def done(k):
 target=P/'Final'/('Layers'if args.action=='check'else'Trace')/(k+'.npz')
 return target.is_file()and all(target.stat().st_mtime>(Q/'SolverOutput'/(k+'-'+s+'.gz')).stat().st_mtime for s in ('pose','collision'))
start=time.perf_counter()
keys=list(args.clips)
while keys:
 now=[k for k in keys if ready(k)]
 if not now:
  if time.perf_counter()-start>args.timeout:raise RuntimeError(f'Not received {keys}')
  time.sleep(1);continue
 selected=[k for k in now if not done(k)]
 if selected:
  print(args.action,selected,flush=True)
  cmd=[sys.executable,'-B',str(P/(args.action+'.py')),*selected,'--force']
  if args.action=='check':cmd+=['--layers','--workers',str(args.workers)]
  subprocess.run(cmd,check=True)
 keys=[k for k in keys if k not in now]

