"""Replay only E3 and the V50 probe in a new sibling branch. Default is a dry run."""
from pathlib import Path
import argparse, os, sys, subprocess, shutil, datetime
P=Path(__file__).resolve().parent
def plan(render):
    cmds=['v50/probe.py','v50/loadpath.py','bake.py A','solve.py test1','polish.py','bake.py B','intent.py','between.py','tempo.py','compareC.py','between.py dataC','check/readback.py --baseline --out original','check/crop.py --out original']
    for src,name in [('data','audit'),('dataC','tempo')]:
        for tool in ['readback','aggregate','detail']+(['crop'] if src=='data' else []):
            cmds.append('check/'+tool+'.py --input '+src+' --out '+name)
    if render:
        cmds += ['visual/render.py --capture seat 64','visual/render.py --check','visualC/render.py --capture seat 64','visualC/render.py --capture rise 13','visualC/render.py --check']
    return cmds+['verify.py --export'+('' if render else ' --numeric')]
def run():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--run',action='store_true',help='run in a new sibling, no overwrites')
    a.add_argument('--render',action='store_true',help='also render with Edge and pwsh')
    args=a.parse_args()
    cmds=plan(args.render)
    scripts=[x for k in ['.','check','v50','visual','visualC'] for x in (P/k).iterdir() if x.is_file() and x.suffix in ['.py','.js','.html']]
    assert all((P/line.split()[0]) in scripts for line in cmds)
    for s in scripts:
        if s.suffix=='.py':compile(s.read_bytes(),str(s),'exec')
    assert (P.parent/'surface.py').is_file()
    if not args.run:
        print('DRY RUN. No solver started. Use --run to replay.');print(*cmds,sep='\n');return
    if not __debug__:raise RuntimeError('enable assertions')
    out=P.parent/('E3Replay_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    out.mkdir()
    print('Replay path:',out,flush=True)
    for s in scripts:
        d=out/s.relative_to(P)
        d.parent.mkdir(exist_ok=True)
        shutil.copyfile(s,d)
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',NUMBA_CACHE_DIR=str(out/'jit'),PYTHONUTF8='1')
    for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMBA_NUM_THREADS']:env[k]='1'
    for cmd in cmds:
        print(cmd,flush=True)
        subprocess.run([sys.executable,'-B','-X','utf8',*cmd.split()],cwd=out,env=env,check=True)
if __name__=='__main__':run()
