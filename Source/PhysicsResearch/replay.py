"""One-shot clean reconstruction from source. Run in a source-only lab adjacent to V49."""
import os,sys,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent
def main():
    if not P.name.startswith('PhysicsResearch') or not (P.parent/'V49/Baseline.sha256').is_file():
        raise SystemExit('Place source in a new PhysicsResearch* folder next to V49')
    if any(f.suffix not in ('.py','.html','.js') for f in P.iterdir()):
        raise SystemExit('Use an empty lab containing only .py, render.js and render.html. Existing evidence is kept.')
    env=os.environ.copy()
    env.update(PYTHONDONTWRITEBYTECODE='1',NUMBA_CACHE_DIR=str(P/'cache_jit'),OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',NUMBA_NUM_THREADS='1')
    for variant,steps in [
      ('',['reader.py','risk.py --e0','visible.py --e0','pilot.py','experiment.py','quality.py','risk.py','visible.py','anchors.py','render.py --check','render.py --capture legacy 749','render.py --capture guide 38']),
      ('relief',['guard.py','quality.py relief','risk.py','visible.py','render.py --check','render.py --capture legacy 749']),
      ('',['summarize.py','verify.py --record'])]:
        env['E2_VARIANT']=variant
        for step in steps:
            print('>',step,flush=True)
            subprocess.run([sys.executable,'-B','-X','utf8',*step.split()],env=env,cwd=P,check=True)
if __name__=='__main__':main()
