"""Default compiles sources and lists commands. --run writes only to a fresh sibling."""
from pathlib import Path
import os,sys,subprocess,argparse,shutil,datetime
P=Path(__file__).resolve().parent
def sequence(render):
 tasks=['baseline.py seat','baseline.py rise','boundary/boundary.py --solve --seat --longer']
 for c in ['seat','rise']:
  tasks += [s+' '+c for s in ['initik.py','project.py']]
  tasks += [f'recloth.py {c} C',f'enhance.py {c}',f'recloth.py {c} C1',f'check/quant.py {c}']
  for tag in ['A','C','C1']:tasks.extend([f'check/audit.py {c} {tag}',f'transitions.py {c} {tag}'])
 tasks += ['timing.py --save','check/compare.py','check/phases.py','check/profile_arm.py','witness.py','report_data.py']
 if render:tasks+=['visual/render.py --play rise','visual/render.py --play seat','visual/render.py --capture rise 13','visual/render.py --capture seat 64','visual/verify_view.py']
 return tasks+['verify.py' if render else 'verify.py --numeric']
def run():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',action='store_true');ap.add_argument('--render',action='store_true')
 a=ap.parse_args();cmds=sequence(a.render)
 src=[f for d in ['.','visual','check','boundary']for f in (P/d).iterdir() if f.is_file()and f.suffix in ('.py','.js','.html')]
 for f in src:
  if f.suffix=='.py':compile(f.read_bytes(),str(f),'exec')
 for cmd in cmds:assert P/cmd.split()[0] in src,cmd
 if not a.run:
  print('DRY RUN. Add --run to start under PhysicsResearch/E31Replay_*');print(*cmds,sep='\n');return
 assert (P.parent/'surface.py').is_file() and (P.parent/'E3/check/audit/crop.csv').is_file()
 assert (P.parents[1]/'V49/Baseline.sha256').is_file()
 path=P.parent/('E31Replay_'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
 path.mkdir()
 print('Fresh output',path,flush=True)
 for f in src:
  q=path/f.relative_to(P);q.parent.mkdir(exist_ok=True);shutil.copyfile(f,q)
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',NUMBA_CACHE_DIR=str(path/'jit'))
 for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMBA_NUM_THREADS']:env[k]='1'
 for cmd in cmds:
  print(cmd,flush=True)
  subprocess.run([sys.executable,'-B','-X','utf8',*cmd.split()],check=True,cwd=path,env=env)
if __name__=='__main__':run()
