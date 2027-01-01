"""CLI smoke test for the self-contained interactive page. Only a throwaway profile is used."""
from pathlib import Path
import json,os,subprocess,time,shutil,sys
def test(f,job,tag,worker,env):
    exe=next((p for p in (os.getenv('EDGE_EXE'),shutil.which('msedge'),r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Microsoft\Edge\Application\msedge.exe') if p and Path(p).is_file()),None)
    if not exe:raise RuntimeError('请设置 EDGE_EXE 指向 msedge.exe')
    page=f
    label='EVENTS62' if tag=='V62' else 'PAGE'+tag[1:]
    if worker:
        probe=Path(__file__).with_name('worker.js').read_bytes()
        b=f.read_bytes()
        point=b'let time=performance.now(),accum=0;'
        assert b.count(point)==1
        page=job/'worker.html'
        page.write_bytes(b.replace(point,point+probe))
        del b
        label='PERF71'

    script=Path(__file__).with_name('edge.ps1')
    subprocess.run(['pwsh','-NoProfile','-File',str(script),exe,str(page.resolve()),str(job),label],env=env,check=True)
    log=job/'check.log'
    data=log.read_text('utf8',errors='replace')
    if label+' {' not in data:raise RuntimeError('Edge 未完成检查，见 '+str(log))
    report=json.JSONDecoder().raw_decode(data.split(label+' ',1)[1])[0]
    if tag=='V62':report={'report':report}
    checks=report['eventChecks' if worker else 'report']
    if len(checks)!=(13 if worker else {'V62':11,'V63':11,'V64':14}.get(tag,16)) or not all(checks.values()):raise RuntimeError(str(checks))
    return report
