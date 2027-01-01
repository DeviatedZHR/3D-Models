"""Build a compact, self-checked handoff. No production meshes or motion libraries."""
from pathlib import Path
import zipfile,hashlib,subprocess,sys
P=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('assertions required')
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    subprocess.run([sys.executable,'-B','-X','utf8',str(P/'verify.py')],cwd=P,check=True)
    files={'surface.py':P.parent/'surface.py'}
    for folder in ['.','check','check/audit','check/tempo','check/first_metric','check/original','data','dataC','summary','ik','tempo','test1','v50','v50/data','v50/witness','visual','visualC']:
        for f in (P/folder).iterdir():
            if not f.is_file() or f.suffix not in ['.py','.md','.json','.js','.csv','.npz','.html','.jpg','.snapshot']:continue
            if f.stem=='E3-rise-F013':continue
            assert f.resolve().is_relative_to(P)
            files['E3/'+f.relative_to(P).as_posix()]=f
    jpg=[v for k,v in files.items() if k.endswith('.jpg')]
    assert len(jpg)==3 and sum(f.stat().st_size for f in jpg)<=3145728
    dst=P/'PhysicsResearch-E3.zip'
    digest={}
    with zipfile.ZipFile(dst,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for k,p in sorted(files.items()):
            d=p.read_bytes()
            digest[k]=sha(d)
            z.writestr(k,d,compress_type=zipfile.ZIP_STORED if p.suffix in ('.npz','.jpg') else zipfile.ZIP_DEFLATED)
        z.writestr('SHA256SUMS.txt',''.join(h+'  '+k+'\n' for k,h in digest.items()))
    with zipfile.ZipFile(dst) as z:
        assert z.testzip() is None and len(z.namelist())==len(files)+1
        for k,h in digest.items():assert sha(z.read(k))==h
    print('Verified',len(files),'files plus manifest;',dst.stat().st_size,'bytes;',sha(dst.read_bytes()))
if __name__=='__main__':main()
